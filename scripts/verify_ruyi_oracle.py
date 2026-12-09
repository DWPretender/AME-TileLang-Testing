#!/usr/bin/env python3
"""Independent judgement of a CONFIG_B Ruyi full run.  Does NOT trust the runner's PASS.

Re-derives every verdict from what is on disk, using the UNCHANGED Oracle and the same evidence
rules the Buddy acceptance applied (scripts/check_gem5_acceptance.py):

  input      the four frozen input files in the case dir equal the frozen tests/ copies, and their
             hashes equal what the runner recorded
  ir         buddy.ll consumed == the frozen Buddy-batch .ll (sha256 recorded by the runner and equal
             to the Buddy acceptance record for the same case)
  object     ruyi.o on disk == recorded hash
  link       link rc 0; the ELF on disk == recorded hash; the recorded ld.lld inputs are exactly the
             6 kept objects; the kept glue objects' hashes equal the recorded ones (chain of custody)
  gem5       gem5 rc 0; the first line of run.log names the ELF that was hashed; the full Exec trace
             on disk == recorded hash
  guest      AMESTATUS / OUT / IN_ / ACQUIRE / RELEASE lines parsed again from run.log equal result.json;
             every role check.c prints is present and equals case.inputs (guest_checks, unchanged)
  trace      exactly one DUT hit; trace PC == static PC in probe_ruyi.dis (re-found here)
  ownership  acquire OK / release OK / owner cleared after release
  oracle     compare_case (unchanged) re-run here on the on-disk result.json -> PASS
  provenance provenance.json all_pass (T1..T9 of verify_ruyi_elf.py)

A case is PASS only if every applicable check passes.  Any exception is a FAIL with the stage named.
Outputs: cases.jsonl, summary.json, summary.csv, failures.tsv, and the §9 breakdowns.
"""
import argparse
from collections import Counter, OrderedDict
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src" / p) for p in ("runner", "reference")]
from compare_oracle import compare_case
from run_phase2 import parse_guest
from check_gem5_acceptance import guest_checks, INPUT_FILES

GROUPS = {"phase2": ("tests/phase2", 1258), "phase4": ("tests/dtype/stress_v1", 2322)}
GLUE_KEEP = ("crt0.o", "runtime.o", "main.o", "trap.o", "check.o")
BUDDY_RECORD = ROOT / "records" / "gem5_e2e_20261208T041023Z" / "cases.jsonl"


def load(p):
    return json.loads(Path(p).read_text())


def digest(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(c, m):
    if not c:
        raise ValueError(m)


def judge(run, group, entry, buddy_rows):
    cid = entry["case_id"]
    cases = ROOT / GROUPS[group][0]
    case_dir = cases / "cases" / entry["rel_dir"]
    d = run / cid
    row = OrderedDict(group=group, case_id=cid, instruction=entry["instruction"], dtype=entry["dtype"],
                      index_dtype=entry["index_dtype"], legality=entry["legality"], source=str(case_dir.relative_to(ROOT)),
                      log_dir=str(d.relative_to(ROOT)), status="FAIL", failure_stage=None, reason=None,
                      runtime_eligible=True, runtime_eligibility_basis="status=DESIGNED, inputs frozen & hash-verified, Oracle defined",
                      build_config="B", build_config_name="FULL_NEW_RUYI_XAME", gem5_backend="Ruyi-LLVM",
                      ruyi_compile=None, ruyi_link=None, gem5_executed=None, guest_result=None, oracle=None,
                      dut_trace=None, ownership_acquire=None, ownership_release=None, input_integrity=None,
                      linker_fallback=0, buddy_elf_used=False)
    stage = "input"
    try:
        result = load(d / "result.json")
        require(result["case_id"] == cid and result["build_config"] == "B", "wrong case / config in result.json")
        case = load(case_dir / "case.json")
        row["input_sha256"] = {n: digest(case_dir / n) for n in INPUT_FILES}
        require(all(digest(d / n) == h == result["input_sha256"][n] for n, h in row["input_sha256"].items()),
                "copied input hash mismatch (case dir, frozen copy, runner record)")
        require(result["legality"] == entry["legality"] and result["instruction"] == entry["instruction"], "legality/instruction differ from frozen index")
        stage = "ir"
        frozen_ll = ROOT / "results" / "r7-e2e-20261208T041023Z" / group / cid / "buddy.ll"
        require(result["llvm_ir_sha256"] == digest(frozen_ll) == buddy_rows[cid]["llvm_ir_sha256"],
                "shared .ll hash differs from frozen batch / Buddy acceptance record")
        row["llvm_ir_sha256"] = result["llvm_ir_sha256"]
        stage = "compile"
        require(result["stages"].get("ruyi_ir") == 0 and result["stages"].get("ruyi_asm") == 0, "Ruyi compile stage nonzero/missing")
        require(digest(d / "ruyi.o") == result["ruyi_object_sha256"], "ruyi.o hash mismatch")
        row["ruyi_compile"] = "OK"
        row["ruyi_object_sha256"] = result["ruyi_object_sha256"]
        stage = "link"
        require(result["stages"].get("link_ruyi") == 0, "Ruyi link failed")
        require(digest(d / "probe_ruyi.elf") == result["elf_sha256"], "ELF hash mismatch")
        prov = result["link_provenance"]
        require(prov.get("linker_inputs_exactly_expected") is True and sorted(prov["linker_inputs"]) == sorted([*GLUE_KEEP, "ruyi.o"]),
                "linker inputs are not exactly the 6 kept objects")
        require(all(digest(d / "objects" / n) == prov["objects"][n]["sha256"] for n in GLUE_KEEP), "kept glue object hash mismatch")
        require(prov["driver"].endswith("ruyi-xame/build/bin/clang") and "/ruyi-xame/" in prov["ld_path"], "driver/linker not the new Ruyi")
        row["ruyi_link"] = "OK"
        row["elf_sha256"] = result["elf_sha256"]
        stage = "gem5"
        require(result["stages"].get("gem5_ruyi") == 0 and result["gem5_rc"] == 0, "gem5 process nonzero")
        log = d / "run.log"
        require(str((d / "probe_ruyi.elf").resolve()) in log.read_text().splitlines()[0], "gem5 command line did not run the hashed ELF")
        require(digest(d / "m5out" / "exec.log") == result["exec_log_sha256"], "full Exec trace hash mismatch")
        row["gem5_executed"] = "OK"
        row["exec_log_sha256"] = result["exec_log_sha256"]
        row["guest_log_sha256"] = digest(log)
        stage = "guest"
        guest = parse_guest(log.read_text())
        require(guest["outs"] == result["outs"] and guest["amestatus"] == result["amestatus"] and guest["ins"] == result["ins_after"],
                "result.json differs from the gem5 console log")
        integrity = guest_checks(guest, case, case_dir)
        require(integrity == result["input_integrity"], "input integrity re-derivation differs from runner")
        row["input_integrity"] = integrity
        stage = "trace"
        require(result["trace_dut_hits"] == 1, f"DUT hits = {result.get('trace_dut_hits')}, expected 1")
        dis = (d / "probe_ruyi.dis").read_text()
        static = sorted({"0x" + x for x in re.findall(r"^\s*([0-9a-f]+):\s+[0-9a-f]+\s+" + re.escape(entry["instruction"]) + r"\s", dis, re.M)})
        require(static == result["trace_dut_pcs"] and result["trace_pc_matches_static"] is True, "trace PC != static PC in the ELF disassembly")
        hits, pcs, counts, _ = __import__("run_phase2").extract_trace(d / "m5out" / "exec.log", d / "trace_extract.recheck.txt", entry["instruction"])
        require(hits == 1 and pcs == static, "trace re-extraction disagrees")
        row["dut_trace"] = {"hits": hits, "pcs": pcs, "ame_counts": counts}
        stage = "ownership"
        acq = int(guest["acquire"], 16) & 1
        own_after = int(guest["own_after"], 16) & 1
        require(acq and guest["release_done"] and own_after == 0, "ownership acquire/release contract not met")
        require(result["owner_acquire_status"] == result["owner_release_status"] == "OK" and result["owner_clear_after_release"] is True,
                "runner ownership record disagrees with guest log")
        row["ownership_acquire"] = row["ownership_release"] = "OK"
        require(guest["trap"] is None and guest["app_exit"] == "ADP_Stopped_ApplicationExit", "trap or unexpected exit")
        row["guest_result"] = {"amestatus": result["amestatus"], "app_exit": guest["app_exit"], "trap": None, "outs": result["outs"]}
        stage = "oracle"
        oracle = compare_case({"case_dir": str(case_dir), "run_dir": str(run), "case_id": cid, "gem5_backend": "Ruyi-LLVM", "phase2_status": None})
        require(oracle["status"] == "PASS", f"oracle {oracle['status']}: {oracle['reason']}")
        require(result["oracle"]["status"] == "PASS", "runner oracle record differs")
        row["oracle"] = oracle
        row["comparison_method"] = oracle["comparison_method"]
        stage = "provenance"
        pv = load(d / "provenance.json")
        require(pv.get("all_pass") is True and pv["config"] == "B", f"provenance failed: {pv.get('failed_checks')}")
        # cross-check with the Buddy acceptance of the same case: same inputs, same actual outputs / contract
        b = buddy_rows[cid]
        row["buddy_actual_equals_ruyi_actual"] = (b.get("actual") == result["outs"])
        require(row["buddy_actual_equals_ruyi_actual"], "Ruyi actual output differs from Buddy acceptance actual for the same case")
        row["status"] = "PASS"
    except (OSError, LookupError, ValueError, TypeError, KeyError) as exc:
        row.update(status="FAIL", failure_stage=stage, reason=str(exc))
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suite", type=Path, required=True, help="results/ruyi_gem5_e2e_B_<ts>/ containing phase2/ and phase4/")
    ap.add_argument("--out", type=Path, required=True, help="new directory for cases.jsonl / summary.*")
    args = ap.parse_args()
    suite, out = args.suite.resolve(strict=True), args.out.resolve()
    require(not out.exists(), "output directory already exists")
    out.mkdir(parents=True)
    buddy_rows = {}
    for line in BUDDY_RECORD.read_text().splitlines():
        r = json.loads(line)
        buddy_rows[r["case_id"]] = r
    rows = []
    for group, (relative, expected) in GROUPS.items():
        index = load(ROOT / relative / "case_index.json")
        require(len(index) == expected and len({e["case_id"] for e in index}) == expected, f"bad {group} frozen index")
        meta = load(suite / group / "run_meta.json")
        require(meta["n_cases"] == expected and meta["config"] == "B", f"{group} run is not a full CONFIG_B run")
        rows.extend(judge(suite / group, group, e, buddy_rows) for e in index)
    require(len({r["case_id"] for r in rows}) == len(rows) == 3580, "case set is not the 3580 frozen cases")
    with (out / "cases.jsonl").open("x") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    fails = [r for r in rows if r["status"] != "PASS"]
    with (out / "failures.tsv").open("x") as f:
        w = csv.writer(f, delimiter="\t", extrasaction="ignore")
        w.writerow(["group", "case_id", "legality", "failure_stage", "reason", "log_dir"])
        for r in fails:
            w.writerow([r["group"], r["case_id"], r["legality"], r["failure_stage"], r["reason"], r["log_dir"]])
    st = Counter(r["status"] for r in rows)
    by = lambda key: dict(Counter(key(r) for r in rows))
    illeg = [r for r in rows if r["legality"] == "ILLEGAL"]
    summary = OrderedDict(
        suite=str(suite.relative_to(ROOT)), config="B", config_name="FULL_NEW_RUYI_XAME",
        n_cases=len(rows), status={k: st.get(k, 0) for k in ("PASS", "FAIL", "INCONCLUSIVE", "UNSUPPORTED", "SKIP")},
        pass_by_legality={k: sum(r["status"] == "PASS" and r["legality"] == k for r in rows) for k in ("LEGAL", "ILLEGAL")},
        fail_by_legality={k: sum(r["status"] != "PASS" and r["legality"] == k for r in rows) for k in ("LEGAL", "ILLEGAL")},
        n_illegal=len(illeg), illegal_kept_as_illegal=all(r["legality"] == "ILLEGAL" for r in illeg),
        targets={"n_cases": 3580, "ruyi_compile": 3580, "ruyi_link": 3580, "ruyi_elf_gem5": 3580, "oracle_judged": 3580,
                 "LEGAL": 3560, "ILLEGAL": 20, "FAIL": 0, "SKIP": 0, "ruyi_linker_fallback": 0},
        ruyi_compile_ok=sum(r["ruyi_compile"] == "OK" for r in rows),
        ruyi_link_ok=sum(r["ruyi_link"] == "OK" for r in rows),
        gem5_executed_ok=sum(r["gem5_executed"] == "OK" for r in rows),
        oracle_judged=sum(r["oracle"] is not None for r in rows),
        oracle_pass=sum((r["oracle"] or {}).get("status") == "PASS" for r in rows),
        failure_stage=dict(Counter(r["failure_stage"] for r in fails if r["failure_stage"])),
        compile_failed=sum(r["failure_stage"] == "compile" for r in rows),
        link_failed=sum(r["failure_stage"] == "link" for r in rows),
        gem5_failed=sum(r["failure_stage"] == "gem5" for r in rows),
        oracle_failed=sum(r["failure_stage"] == "oracle" for r in rows),
        ruyi_linker_fallback=sum(r["linker_fallback"] for r in rows),
        buddy_elf_used=sum(r["buddy_elf_used"] for r in rows),
        ownership_acquire_ok=sum(r["ownership_acquire"] == "OK" for r in rows),
        ownership_release_ok=sum(r["ownership_release"] == "OK" for r in rows),
        ownership_acquire_rate=round(sum(r["ownership_acquire"] == "OK" for r in rows) / len(rows), 6),
        ownership_release_rate=round(sum(r["ownership_release"] == "OK" for r in rows) / len(rows), 6),
        dut_trace_hit_rate=round(sum((r["dut_trace"] or {}).get("hits") == 1 for r in rows) / len(rows), 6),
        input_integrity_consistent=sum(r["input_integrity"] in (True, "N/A_NO_INPUTS") for r in rows),
        input_integrity_rate=round(sum(r["input_integrity"] in (True, "N/A_NO_INPUTS") for r in rows) / len(rows), 6),
        input_integrity_detail=dict(Counter(str(r["input_integrity"]) for r in rows)),
        by_instruction={i: dict(Counter(r["status"] for r in rows if r["instruction"] == i)) for i in sorted({r["instruction"] for r in rows})},
        by_dtype={d_: dict(Counter(r["status"] for r in rows if r["dtype"] == d_)) for d_ in sorted({r["dtype"] for r in rows})},
        by_index_dtype={d_: dict(Counter(r["status"] for r in rows if r["index_dtype"] == d_)) for d_ in sorted({r["index_dtype"] for r in rows})},
        by_profile={"ame-gem5 (+xame-gem5), rv64gc_xame, lp64d": dict(st)},
        comparison_method=dict(Counter(r.get("comparison_method", "NOT_JUDGED") for r in rows)),
        buddy_actual_equals_ruyi_actual=sum(r.get("buddy_actual_equals_ruyi_actual") is True for r in rows),
        runtime_eligible=sum(r["runtime_eligible"] for r in rows),
    )
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=False) + "\n")
    cols = ["group", "case_id", "instruction", "dtype", "index_dtype", "legality", "status", "failure_stage", "ruyi_compile", "ruyi_link",
            "gem5_executed", "comparison_method", "ownership_acquire", "ownership_release", "input_integrity", "linker_fallback",
            "buddy_actual_equals_ruyi_actual", "log_dir"]
    with (out / "summary.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(summary, indent=1))
    return int(bool(fails))


if __name__ == "__main__":
    sys.exit(main())
