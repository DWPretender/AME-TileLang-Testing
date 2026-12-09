#!/usr/bin/env python3
"""Ruyi full gem5 acceptance runner.

For every frozen R7 case: shared buddy.ll -> Ruyi clang -> Ruyi object -> ONE driver
invocation (glue + object) -> Ruyi ELF -> gem5 (Exec trace) -> independent Oracle.

Never falls back to a Buddy ELF.  Never treats gem5 exit 0 as PASS: the PASS decision
is made here from the guest evidence + trace + the unchanged Oracle (compare_case).

Output layout (one directory per case):
    <run>/<case_id>/ruyi.s ruyi.o probe_ruyi.elf m5out/exec.log
                    stage.<name>.{cmd,json,stdout,stderr}
                    run.log (gem5 console)  trace_extract.txt  probe_ruyi.dis
                    result.json             (same field names as the Buddy batch)
    <run>/run_meta.json  cases.jsonl  run_summary.json
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruyi_acceptance_config as C

ROOT = C.ROOT
sys.path[:0] = [str(ROOT / "src" / p) for p in ("runner", "reference")]
from compare_oracle import compare_case            # unchanged independent Oracle
from run_phase2 import extract_trace, parse_guest  # unchanged guest / trace parsers
from check_gem5_acceptance import guest_checks     # unchanged input-readback / guest-contract rule

# Old-Ruyi objdump is the only disassembler that was ever verified against these ELFs (checker smoke_case).
OBJDUMP = [str(C.OLD_BIN / "llvm-objdump"), "-d", "--mattr=+boscztt,+boscztt-ame-gem5"]
TOOL_FILES = {
    "A": {"probe_clang": C.CONFIGS["A"]["probe_clang"], "driver": C.CONFIGS["A"]["driver"], "ld.lld": C.CONFIGS["A"]["ld_path"],
          "llvm-objdump": C.OLD_BIN / "llvm-objdump", "gem5.opt": C.GEM5},
    "B": {"probe_clang": C.CONFIGS["B"]["probe_clang"], "driver": C.CONFIGS["B"]["driver"], "ld.lld": C.CONFIGS["B"]["ld_path"],
          "llvm-objdump": C.OLD_BIN / "llvm-objdump", "gem5.opt": C.GEM5},
}


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def first_version_line(binpath):
    p = subprocess.run([str(binpath), "--version"], capture_output=True, text=True, timeout=60)
    lines = [l.strip() for l in (p.stdout + p.stderr).splitlines() if l.strip()]
    return lines[1] if p.returncode == 0 and len(lines) > 1 else (lines[0] if lines else "UNKNOWN")


def exec_stage(directory, name, argv, timeout, env=None):
    """Run argv, record everything.  Returns (rc, stdout, stderr); never raises on nonzero rc.

    Children run with cwd = the case directory and TMPDIR = the case directory, so parallel cases never
    share a scratch location (the compiler driver writes temporary objects to TMPDIR / cwd).
    """
    event = {"stage": name, "argv": [str(a) for a in argv], "cwd": str(directory), "timeout_s": timeout}
    (directory / f"stage.{name}.cmd").write_text(shlex.join(event["argv"]) + "\n")
    env = {**os.environ, "TMPDIR": str(directory), **(env or {})}
    try:
        p = subprocess.run(event["argv"], cwd=directory, capture_output=True, text=True, timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout or "", p.stderr or ""
    except subprocess.TimeoutExpired:
        rc, out, err = 124, "", f"TIMEOUT after {timeout}s\n"
    except OSError as exc:
        rc, out, err = 127, "", f"NOT FOUND / cannot exec: {exc}\n"
    (directory / f"stage.{name}.stdout").write_text(out)
    (directory / f"stage.{name}.stderr").write_text(err)
    event.update(returncode=rc, stdout_bytes=len(out), stderr_bytes=len(err))
    (directory / f"stage.{name}.json").write_text(json.dumps(event, indent=1) + "\n")
    return rc, out, err


GLUE_KEEP = {"crt0.o": "crt0.S", "runtime.o": "runtime.c", "main.o": "main.c", "trap.o": "trap.S", "check.o": "check.c"}
LINK_LINE = re.compile(r'^\s*"([^"]*/ld\.lld)"(.*)$', re.M)
# Inputs on the echoed ld.lld line: the glue objects appear unquoted ("crt0.o runtime.o ..."), the
# absolute-path probe object appears quoted.


def collect_link_provenance(d, case_dir, obj, rc, driver_stderr, config):
    """Keep the glue objects the driver compiled, and record exactly which objects ld.lld consumed.

    Returns a dict with: every kept object (name -> sha256, built-from source), the ld.lld
    invocation, the input objects named on it, and whether that set is exactly {glue objects + ruyi.o}.
    """
    cfg = C.CONFIGS[config]
    sources = C.source_paths(case_dir)
    prov = {"driver_returncode": rc, "driver": str(cfg["driver"]), "driver_sha256": digest(cfg["driver"]),
            "ld_path": str(cfg["ld_path"]), "ld_sha256": digest(cfg["ld_path"]), "glue_sources": {}, "objects": {},
            "linker_inputs": None, "linker_inputs_exactly_expected": None, "unexpected_linker_inputs": None}
    for (name, _src), src in zip(GLUE_KEEP.items(), sources):
        prov["glue_sources"][str(src)] = digest(src)
        path = d / name
        if path.is_file():
            keep = d / "objects" / name
            keep.parent.mkdir(exist_ok=True)
            shutil.move(str(path), str(keep))
            prov["objects"][name] = {"sha256": digest(keep), "built_from": str(src), "built_by": str(cfg["driver"])}
    prov["objects"]["ruyi.o"] = {"sha256": digest(obj) if obj.is_file() else None,
                                 "built_from": "shared buddy.ll", "built_by": str(cfg["probe_clang"])}
    for h in sorted((C.GLUE / "include").glob("*.h")):
        prov["glue_sources"][str(h)] = digest(h)
    m = LINK_LINE.search(driver_stderr or "")
    if m:
        prov["ld_lld"] = m.group(1)
        # glue objects appear as bare names, the probe object as an unquoted absolute path
        inputs = [Path(t).name for t in m.group(2).split() if t.endswith(".o") and not t.startswith("-")]
        prov["linker_inputs"] = inputs
        expected = set(GLUE_KEEP) | {"ruyi.o"}
        prov["linker_inputs_exactly_expected"] = set(inputs) == expected
        prov["unexpected_linker_inputs"] = sorted(set(inputs) - expected)
    return prov


def run_case(entry, group, case_dir, run_root, config, frozen_suite, timeout_scale=1.0):
    cid = entry["case_id"]
    case_dir, run_root = Path(case_dir).resolve(), Path(run_root).resolve()   # children run with cwd=<case>; never rely on relative inputs
    d = run_root / cid
    d.mkdir()
    cfg = C.CONFIGS[config]
    T = lambda s: int(s * timeout_scale)
    res = dict(case_id=cid, instruction=entry["instruction"], dtype=entry["dtype"], index_dtype=entry["index_dtype"],
               legality=entry["legality"], build_config=config, build_config_name=cfg["name"],
               gem5_backend="Ruyi-LLVM", stages={})
    st = res["stages"]
    for fn in C.INPUT_FILES:
        shutil.copyfile(case_dir / fn, d / fn)
    res["input_sha256"] = {fn: digest(d / fn) for fn in C.INPUT_FILES}

    llvm_ir = frozen_suite / group / cid / "buddy.ll"
    res["llvm_ir_sha256"] = digest(llvm_ir)                 # shared IR, as frozen in the Buddy batch
    res["llvm_ir_source"] = str(llvm_ir.relative_to(ROOT)) if ROOT in llvm_ir.parents else str(llvm_ir)
    steps, obj, elf = C.commands(config, llvm_ir, case_dir, d)

    # 1-2  Ruyi clang: IR -> asm -> object
    for name, argv in steps[:2]:
        rc, _, _ = exec_stage(d, name, argv, T(C.TOOL_TIMEOUT_S))
        st[name] = rc
        if rc:
            break
    if st.get("ruyi_asm") == 0:
        res["ruyi_object_sha256"] = digest(obj)
    res["ruyi_compile_status"] = "OK" if st.get("ruyi_asm") == 0 else "FAIL@%s" % ("ruyi_ir" if st.get("ruyi_ir") else "ruyi_asm")

    # 3  link: ONE driver invocation (-save-temps -v keep the glue objects and print the ld.lld line).
    #    No fallback of any kind: a Ruyi link failure is a FAIL, the Buddy ELF is never touched.
    if st.get("ruyi_asm") == 0:
        name, argv = steps[2]
        rc, out, err = exec_stage(d, "link", argv, T(C.TOOL_TIMEOUT_S))
        st["link_ruyi"] = rc
        res["link_provenance"] = collect_link_provenance(d, case_dir, obj, rc, err, config)
        if rc:
            res["link_error"] = " | ".join(l.strip()[:200] for l in err.splitlines() if " error" in l or "undefined" in l)[:800]
    else:
        res["link_error"] = "not attempted: Ruyi object missing"

    # 4-6  gem5 -> guest evidence -> trace
    g = None
    if st.get("link_ruyi") == 0:
        res["elf_sha256"] = digest(elf)
        m5out = d / "m5out"
        argv = C.gem5_command(elf, m5out)
        rc, out, err = exec_stage(d, "gem5", argv, T(C.GEM5_TIMEOUT_S))
        st["gem5_ruyi"] = rc
        res["gem5_rc"] = rc
        (d / "run.log").write_text("$ " + " ".join(str(x) for x in argv) + "\n\n" + out + err)
        g = parse_guest(out + err)
        res.update(gem5_app_exit=g["app_exit"], gem5_profile_line=g["n4uds"], amestatus=g["amestatus"],
                   acquire_owner=g["acquire"], ameown_after_release=g["own_after"], release_done=g["release_done"],
                   trap=g["trap"], outs=g["outs"], ins_after=g["ins"])
        exec_log = m5out / "exec.log"
        if exec_log.is_file():
            res["exec_log_sha256"] = digest(exec_log)
            res["exec_log_bytes"] = exec_log.stat().st_size
            hits, pcs, counts, tick = extract_trace(exec_log, d / "trace_extract.txt", entry["instruction"])
            res.update(trace_dut_hits=hits, trace_dut_pcs=pcs, trace_ame_counts=counts, trace_first_tick=tick)
        # static side: disassemble the ELF we actually ran
        rc2, dis, _ = exec_stage(d, "objdump", OBJDUMP + [elf], T(C.TOOL_TIMEOUT_S))
        (d / "probe_ruyi.dis").write_text(dis)
        res["probe_dis_sha256"] = rc2 if rc2 else digest(d / "probe_ruyi.dis")
        fn = re.search(r"^\s*[0-9a-f]+ <probe_[a-z0-9_]+>:\n(?:.*\n)*?(?:\n|\Z)", dis, re.M)
        (d / "probe_fn_ruyi.dis").write_text(fn.group(0) if fn else "(probe function not found in disassembly)\n")
        res["dut_pc_static"] = ["0x" + x for x in re.findall(r"^\s*([0-9a-f]+):\s+[0-9a-f]+\s+%s\s" % re.escape(entry["instruction"]), dis, re.M)]
        res["trace_pc_matches_static"] = (sorted(set(res["dut_pc_static"])) == res.get("trace_dut_pcs", []))

    # ownership, exactly as the Buddy runner computes it
    own = _hex(res.get("acquire_owner"))
    res["owner_acquire_status"] = "OK" if (own is not None and (own & 1)) else ("FAIL" if own is not None else "NOT_RUN")
    res["owner_release_status"] = "OK" if res.get("release_done") else "NOT_RUN"
    oa = _hex(res.get("ameown_after_release"))
    res["owner_clear_after_release"] = (oa is not None and (oa & 1) == 0)
    # input integrity + guest contract: reuse the acceptance checker's guest_checks unchanged.  It is the
    # STRICTER rule (every role that check.c prints must be present and equal case.inputs; a lost readback
    # cannot become N/A), and it is exactly what the Buddy acceptance applied.
    if st.get("gem5_ruyi") == 0 and g:
        try:
            res["input_integrity"] = guest_checks(g, json.loads((d / "case.json").read_text()), case_dir)
        except (ValueError, KeyError, LookupError) as exc:
            res["input_integrity"] = False
            res["guest_contract_error"] = str(exc)
    # 7  independent Oracle on the actual guest output.  compare_case reads the actual result from disk
    #    (run_dir/<cid>/result.json), so the evidence is written first, judged second, then finalised.
    res["status"] = "FAIL"
    res["oracle"] = None
    write_result(d, res)
    if st.get("gem5_ruyi") == 0:
        oracle = compare_case({"case_dir": str(case_dir), "run_dir": str(run_root), "case_id": cid,
                               "gem5_backend": "Ruyi-LLVM", "phase2_status": None})
        res["oracle"] = oracle
        ok = (oracle["status"] == "PASS" and res.get("trace_dut_hits") == 1 and res["trace_pc_matches_static"] is True
              and res["owner_acquire_status"] == "OK" and res["owner_release_status"] == "OK"
              and res["owner_clear_after_release"] is True and res.get("gem5_app_exit") == "ADP_Stopped_ApplicationExit"
              and res.get("trap") is None and res.get("guest_contract_error") is None
              and res.get("input_integrity") in (True, "N/A_NO_INPUTS")
              and res["link_provenance"].get("linker_inputs_exactly_expected") is True)   # no object of unknown origin linked
        res["status"] = "PASS" if ok else "FAIL"
        res["failure_stage"] = None if ok else ("oracle" if oracle["status"] != "PASS" else
                                                "object_provenance" if res["link_provenance"].get("linker_inputs_exactly_expected") is not True else
                                                "execution_evidence")
    else:
        first = next((k for k in ("ruyi_ir", "ruyi_asm", "link_ruyi", "gem5_ruyi") if st.get(k) != 0), "not_run")
        res["failure_stage"] = {"ruyi_ir": "compile", "ruyi_asm": "compile", "link_ruyi": "link", "gem5_ruyi": "gem5"}.get(first, first)
    write_result(d, res)
    return res


def write_result(d, res):
    (d / "result.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


def _hex(v):
    try:
        return int(v, 16)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", required=True, type=Path, help="new run directory (must not exist)")
    ap.add_argument("--config", required=True, choices=("A", "B"))
    ap.add_argument("--group", required=True, choices=("phase2", "phase4"))
    ap.add_argument("--only", default="", help="comma-separated case_ids (smoke / triage)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=1, help="parallel cases (each case has its own directory, cwd and TMPDIR)")
    ap.add_argument("--timeout-scale", type=float, default=1.0)
    args = ap.parse_args()
    run = args.run.resolve()
    if run.exists():
        sys.exit(f"run directory already exists: {run}")
    if run.parent not in (ROOT / "results",) and not (run.parent.parent == ROOT / "results" and run.parent.name.startswith("ruyi_gem5_e2e_")):
        sys.exit("run directory must be a direct child of results/ or of a results/ruyi_gem5_e2e_*/ suite")
    cfg = C.CONFIGS[args.config]
    cases = ROOT / ("tests/phase2" if args.group == "phase2" else "tests/dtype/stress_v1")
    index = json.loads((cases / "case_index.json").read_text())
    only = {x for x in args.only.split(",") if x}
    if only:
        index = [e for e in index if e["case_id"] in only]
        missing = only - {e["case_id"] for e in index}
        if missing:
            sys.exit(f"case ids not in the {args.group} index: {sorted(missing)}")
    if args.limit:
        index = index[:args.limit]
    run.mkdir(parents=True)
    tools = {k: {"path": str(p), "sha256": digest(p), "version": first_version_line(p)} for k, p in TOOL_FILES[args.config].items()}
    meta = {"runner": "scripts/run_ruyi_gem5_acceptance.py", "config": args.config, "config_name": cfg["name"],
            "group": args.group, "n_cases": len(index),
            "selection": {"only": sorted(only), "limit": args.limit} if (only or args.limit) else "ALL",
            "argv": sys.argv, "cwd": os.getcwd(), "python": sys.version, "start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tools": tools, "frozen_suite": str(C.FROZEN_SUITE.relative_to(ROOT)),
            "commands": {"ruyi_ir": [str(a) for a in C.commands(args.config, "LL", "CASE", "OUT")[0][0][1]],
                         "ruyi_asm": [str(a) for a in C.commands(args.config, "LL", "CASE", "OUT")[0][1][1]],
                         "link": [str(a) for a in C.commands(args.config, "LL", "CASE", "OUT")[0][2][1]]},
            "gem5_cmd": [str(a) for a in C.gem5_command("ELF", "M5OUT")],
            "opt_level": "-O2 (probe) / -O2 (glue+link)", "march_ruyi": "rv64gc_xame", "profile": "ame-gem5 (+xame-gem5)", "abi": "lp64d",
            "code_model": "medany", "linker_fallback": "NONE (Ruyi link failure = FAIL; Buddy ELF never used)",
            "oracle": "src/reference/compare_oracle.py compare_case (unchanged)", "expected": "case.json / inputs.json as frozen (never regenerated)"}
    (run / "run_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"[{cfg['name']}] {len(index)} case(s) from {args.group}; jobs={args.jobs}; run={run}", flush=True)
    rows, t0 = [], time.time()
    done, seen = [0], Counter()

    def one(entry):
        case_dir = (cases / "cases" / entry["rel_dir"]).resolve()
        try:
            res = run_case(entry, args.group, case_dir, run, args.config, C.FROZEN_SUITE, args.timeout_scale)
        except Exception as exc:                     # keep collecting; the case is recorded as failed
            traceback.print_exc()
            res = {"case_id": entry["case_id"], "instruction": entry["instruction"], "dtype": entry["dtype"],
                   "index_dtype": entry["index_dtype"], "legality": entry["legality"], "build_config": args.config,
                   "gem5_backend": "Ruyi-LLVM", "stages": {}, "status": "FAIL", "reason": f"runner exception: {exc!r}"}
            (run / entry["case_id"]).mkdir(exist_ok=True)
            (run / entry["case_id"] / "result.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        done[0] += 1
        seen[res["status"]] += 1
        if done[0] % 100 == 0 or done[0] == len(index):
            print(f"  {done[0]}/{len(index)}  {dict(seen)}  {time.time() - t0:.0f}s", flush=True)
        return res

    if args.jobs > 1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=args.jobs) as ex:
            rows = list(ex.map(one, index))
    else:
        rows = [one(e) for e in index]
    (run / "cases.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    counts = Counter(r["status"] for r in rows)
    summary = {"config": args.config, "config_name": cfg["name"], "group": args.group, "n_cases": len(rows),
               "status": dict(counts), "wall_s": round(time.time() - t0, 1),
               "stages": {k: dict(Counter(str(r["stages"].get(k)) for r in rows)) for k in ("ruyi_ir", "ruyi_asm", "link_ruyi", "gem5_ruyi")},
               "oracle": dict(Counter((r.get("oracle") or {}).get("status", "NOT_RUN") for r in rows))}
    (run / "run_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1), flush=True)
    return int(counts.get("FAIL", 0) > 0)


if __name__ == "__main__":
    sys.exit(main())
