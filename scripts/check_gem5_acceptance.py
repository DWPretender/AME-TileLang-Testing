#!/usr/bin/env python3
"""Check a fresh full R7 batch and the separate real Ruyi smoke runs.

Reads recorded outputs without running or changing any test. Produces a new
evidence directory under records/; the raw simulator artifacts remain local.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from compare_backends import OD_MATTR, compare_functions

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src" / p) for p in ("runner", "reference")]
from compare_oracle import compare_case
from run_phase2 import OLD_RUYI, extract_trace, parse_guest

GROUPS = {"phase2": ("tests/phase2", 1258), "phase4": ("tests/dtype/stress_v1", 2322)}
INPUT_FILES = ("input.with-ownership.mlir", "case.json", "inputs.json", "check.c")
COMPILE_STAGES = ("lower", "translate", "llc", "assemble", "ruyi_ir", "ruyi_asm")
ATTEMPTS = ("link_buddy", "link_ruyi", "gem5_buddy", "gem5_ruyi")


def load(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def as_relative(path):
    return str(path.relative_to(ROOT))


def write_json(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def guest_checks(guest, case, case_dir):
    # Require every expected input role, so lost readback cannot become N/A.
    harness = (case_dir / "check.c").read_text()
    roles = re.findall(r'\bfprintf\(stderr,\s*"IN_([A-Z_0-9]+)="\)', harness)
    expected = {role.lower(): case["inputs"][role.lower()] for role in roles}
    found = {role.lower(): words for role, words in guest["ins"]}
    require(len(found) == len(guest["ins"]) and found == expected, "guest input readback missing or changed")
    require(guest["trap"] is None and guest["app_exit"] == "ADP_Stopped_ApplicationExit", "unexpected guest exit or trap")
    require(guest["n4uds"] == "N=4 UDS=32 owner=0 MS=1", "unexpected gem5 guest profile")
    require(int(guest["acquire"], 16) & 1 and int(guest["own_after"], 16) & 1 == 0 and guest["release_done"],
            "ownership acquire/release contract not met")
    require(guest["amestatus"] is not None and guest["outs"] and all(guest["outs"]), "missing AMESTATUS or output")
    return True if expected else "N/A_NO_INPUTS"


def judge(source, result_root, cid, result):
    return compare_case({"case_dir": str(source), "run_dir": str(result_root), "case_id": cid,
                         "gem5_backend": result["gem5_backend"], "phase2_status": result.get("status")})


def batch_case(group, entry, suite, cases):
    cid = entry["case_id"]
    case_dir = cases / "cases" / entry["rel_dir"]
    run = suite / group
    directory = run / cid
    result_path = directory / "result.json"
    row = {"group": group, "case_id": cid, "instruction": entry["instruction"], "dtype": entry["dtype"],
           "legality": entry["legality"], "source": as_relative(case_dir), "log_dir": as_relative(directory),
           "status": "SKIP", "reason": "runner result missing", "gem5_attempted": False, "dut_executed": False,
           "gem5_backend": None, "stages": {}}
    if not result_path.is_file():
        return row
    failure_stage = "execution_evidence"
    try:
        result = load(result_path)
        stages = result["stages"]
        row.update(status="FAIL", stages=stages, runner_status=result["status"],
                   gem5_attempted=any(s in stages for s in ("gem5_buddy", "gem5_ruyi")),
                   dut_executed=bool(result.get("trace_dut_hits")), gem5_backend=result["gem5_backend"],
                   reason=None)
        case = load(case_dir / "case.json")
        require(result["case_id"] == cid, "wrong case ID in result")
        row["input_sha256"] = {name: digest(case_dir / name) for name in INPUT_FILES}
        require(all(digest(directory / name) == h for name, h in row["input_sha256"].items()), "copied input hash mismatch")
        failure_stage = "compile"
        require(all(stages.get(s) == 0 for s in COMPILE_STAGES), "nonzero or missing compilation stage")
        for filename, field in (("buddy.ll", "llvm_ir_sha256"), ("buddy.o", "buddy_object_sha256"), ("ruyi.o", "ruyi_object_sha256")):
            require(digest(directory / filename) == result[field], f"{filename} hash mismatch")
            row[field] = result[field]
        verdict, detail = compare_functions(directory / "buddy.o", directory / "ruyi.o")
        row.update(function_verdict=verdict, function_detail=detail)
        failure_stage = "link"
        selected = {"Buddy-LLVM": "buddy", "Ruyi-LLVM": "ruyi"}.get(result["gem5_backend"])
        require(selected and stages.get(f"link_{selected}") == 0, "no successfully linked selected ELF")
        suffix = "" if selected == "buddy" else "_ruyi"
        elf = directory / f"probe{suffix}.elf"
        row["elf_sha256"] = digest(elf)
        require(row["elf_sha256"] == result[f"elf_{selected}_sha256"], "selected ELF hash mismatch")
        failure_stage = "gem5"
        log = directory / f"run{suffix}.log"
        expect_zero = result["gem5_rc"] == stages.get(f"gem5_{selected}") == 0
        require(expect_zero, "selected gem5 process returned nonzero")
        text = log.read_text()
        require(str(elf) in text.splitlines()[0], "gem5 command did not select the recorded ELF")
        guest = parse_guest(text)
        integrity = guest_checks(guest, case, case_dir)
        require(guest["outs"] == result["outs"] and guest["amestatus"] == result["amestatus"]
                and integrity == result["input_integrity"], "result JSON differs from guest output or input readback")
        require(result["trace_dut_hits"] == 1 and result["trace_pc_matches_static"] is True, "DUT trace and static PC disagree")
        trace = directory / "m5out" / "exec.log"
        row["exec_log_sha256"] = digest(trace)
        require(row["exec_log_sha256"] == result["exec_log_sha256"], "full Exec trace hash mismatch")
        require(result.get("owner_acquire_status") == result.get("owner_release_status") == "OK"
                and result.get("owner_clear_after_release") is True, "runner ownership record disagrees with guest log")
        row.update(guest_log=as_relative(log), trace=as_relative(trace), amestatus=result["amestatus"],
                   trace_pc=result["trace_dut_pcs"], input_integrity=integrity, guest_log_sha256=digest(log),
                   ownership="acquire/release/clear", actual=guest["outs"])
        failure_stage = "oracle"
        row["oracle"] = oracle = judge(case_dir, run, cid, result)
        require(oracle["status"] == "PASS", f"oracle {oracle['status']}: {oracle['reason']}")
        row["status"] = "PASS"
    except (OSError, LookupError, ValueError, TypeError) as exc:
        row.update(status="FAIL", failure_stage=failure_stage, reason=str(exc))
    return row


def smoke_case(suite, evidence, cid, case_dir):
    dual = suite.with_name(suite.name + "-smoke-dual") / "cases" / cid
    run = suite.with_name(suite.name + "-smoke-ruyi-" + cid)
    target = evidence / "smoke" / cid
    target.mkdir(parents=True)
    row = {"case_id": cid, "status": "FAIL", "source": as_relative(case_dir), "log_dir": as_relative(run)}
    try:
        case = load(case_dir / "case.json")
        require(digest(suite / "smoke" / "mlir" / (cid + ".mlir")) == digest(case_dir / INPUT_FILES[0]),
                "smoke MLIR differs from source")
        comparison = load(dual / "backend_compare.json")
        require(comparison["ll_sha256"] == digest(dual / "buddy.ll"), "smoke IR hash mismatch")
        shutil.copyfile(dual / "backend_compare.json", target / "backend_compare.json")
        for side in ("buddy", "ruyi"):
            require(comparison[f"{side}_object_sha256"] == digest(dual / f"{side}.o"), f"smoke {side} object hash mismatch")
        row["function_verdict"] = comparison["verdict"]
        meta = load(run / "run.json")
        require(meta["status"] == "GEM5_EXIT_0" and meta["gem5_backend"] == "Ruyi-LLVM", "Ruyi wrapper did not complete")
        commands = [json.loads(line) for line in (run / "commands.jsonl").read_text().splitlines()]
        require(all(x.get("returncode") == 0 for x in commands) and commands[-1]["stage"] == "gem5", "bad Ruyi smoke stages")
        elf = run / "probe_ruyi.elf"
        require(("--cmd", str(elf)) == tuple(commands[-1]["argv"][-2:]), "wrong Ruyi smoke ELF")
        require(load(run / "inputs.sha256.json")[str(dual / "buddy.ll")] == comparison["ll_sha256"],
                "smoke wrapper did not consume the recorded shared IR")
        objdump = [str(Path(OLD_RUYI) / "bin" / "llvm-objdump"), "-d", f"--mattr={OD_MATTR}", str(elf)]
        with (target / "objdump.log").open("x") as output, (target / "objdump.stderr").open("x") as errors:
            subprocess.run(objdump, cwd=run, stdout=output, stderr=errors, timeout=180, check=True)
        write_json(target / "objdump-command.json", objdump)
        mnemonic = re.escape(case["instruction"])
        static = re.findall(r"^\s*([0-9a-f]+):\s+[0-9a-f]+\s+" + mnemonic + r"\s", (target / "objdump.log").read_text(), re.M)
        trace = run / "m5out" / "exec.log"
        hits, pcs, counts, tick = extract_trace(trace, target / "trace_extract.txt", case["instruction"])
        require(hits == 1 and pcs == sorted({"0x" + pc for pc in static}), "Ruyi smoke target PC mismatch")
        for name in ("gem5.stdout", "gem5.stderr", "commands.jsonl", "run.json", "environment.json", "inputs.sha256.json", "outputs.sha256.json"):
            shutil.copyfile(run / name, target / name)
        guest = parse_guest((run / "gem5.stdout").read_text() + "\n" + (run / "gem5.stderr").read_text())
        result = dict(case_id=cid, gem5_backend="Ruyi-LLVM", gem5_rc=0, outs=guest["outs"], ins_after=guest["ins"],
                      amestatus=guest["amestatus"], trap=guest["trap"], input_integrity=guest_checks(guest, case, case_dir),
                      owner_acquire_status="OK", owner_release_status="OK", owner_clear_after_release=True,
                      trace_dut_hits=hits, trace_dut_pcs=pcs, trace_ame_counts=counts, trace_first_tick=tick,
                      elf_sha256=digest(elf), exec_log_sha256=digest(trace))
        write_json(target / "result.json", result)
        row["oracle"] = oracle = judge(case_dir, target.parent, cid, result)
        require(oracle["status"] == "PASS", f"oracle {oracle['status']}: {oracle['reason']}")
        row["status"] = "PASS"
    except (OSError, LookupError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        row["reason"] = str(exc)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    suite = args.suite.resolve(strict=True)
    out = args.out.resolve()
    require(suite.parent == ROOT / "results" and suite.name.startswith("r7-e2e-"), "invalid fresh acceptance suite")
    require(not args.out.is_symlink() and out.parent == ROOT / "records" and out.name.startswith("gem5_e2e_"),
            "output must be a new records/gem5_e2e_* directory")
    out.mkdir()
    rows = []
    for group, (relative, expected) in GROUPS.items():
        cases = ROOT / relative
        index = load(cases / "case_index.json")
        require(len(index) == expected and len({e["case_id"] for e in index}) == expected, f"bad {group} frozen index")
        require(load(suite / group / "run_meta.json")["n_cases"] == expected, f"wrong {group} run size")
        rows.extend(batch_case(group, entry, suite, cases) for entry in index)
        for name in ("run_summary.json", "run_meta.json", "stages.tsv"):
            shutil.copyfile(suite / group / name, out / f"{group}.{name}")
    require(len({r["case_id"] for r in rows}) == len(rows), "cases overlap between groups")
    with (out / "cases.jsonl").open("x") as dst:
        for row in rows:
            dst.write(json.dumps(row, sort_keys=True) + "\n")
    failures = [r for r in rows if r["status"] != "PASS"]
    fields = ("group", "case_id", "status", "failure_stage", "reason", "log_dir")
    with (out / "failures.tsv").open("x") as file:
        writer = csv.DictWriter(file, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(failures)
    smoke = [smoke_case(suite, out, cid, Path(source))
             for cid, source in load(suite / "smoke" / "cases.json").items()]
    write_json(out / "smoke.json", smoke)
    for path in ("full-commands.sh", "preflight-environment.log", "preflight-old-project.log"):
        shutil.copyfile(suite / path, out / path)
    for group in GROUPS:
        shutil.copyfile(suite / (group + ".runner.log"), out / (group + ".runner.log"))
    shutil.copyfile(suite / "smoke" / "commands.sh", out / "smoke-commands.sh")
    for tag in ("dual", "compare"):
        source = suite.with_name(suite.name + "-smoke-" + tag)
        for name in ("run.json", "commands.jsonl", "comparator_selftest.json", "backend_compare.json"):
            if (source / name).is_file():
                shutil.copyfile(source / name, out / f"smoke-{tag}.{name}")
    standalone = suite.with_name(suite.name + "-smoke-compare")
    standalone_ok = (load(standalone / "run.json")["status"] == "COMPARED"
                     and all(load(standalone / "comparator_selftest.json").values()))
    summary = {
        "suite": as_relative(suite), "n_cases": len(rows),
        "status": {k: sum(r["status"] == k for r in rows) for k in ("PASS", "FAIL", "SKIP")},
        "by_group": {g: dict(Counter(r["status"] for r in rows if r["group"] == g)) for g in GROUPS},
        "pass_by_legality": dict(Counter(r["legality"] for r in rows if r["status"] == "PASS")),
        "failure_stage": dict(Counter(r.get("failure_stage", "not_run") for r in failures)),
        "compile_failed_cases": sum(any(r["stages"].get(s) not in (None, 0) for s in COMPILE_STAGES) for r in rows),
        # A stage key that is absent was never attempted (e.g. the Ruyi link while the Buddy ELF ran);
        # only a recorded nonzero return code counts as a failed attempt.
        "attempted": {key: sum(r["stages"].get(key) is not None for r in rows) for key in ATTEMPTS},
        "failed_attempts": {key: sum(r["stages"].get(key) not in (None, 0) for r in rows) for key in ATTEMPTS},
        "timeouts": sum(rc == 124 for r in rows for rc in r["stages"].values()),
        "gem5_attempted": sum(r["gem5_attempted"] for r in rows),
        "gem5_process_failures": sum(any(r["stages"].get(k) not in (None, 0) for k in ("gem5_buddy", "gem5_ruyi")) for r in rows),
        "dut_executed": sum(r["dut_executed"] for r in rows),
        "elf_backend_for_attempts": dict(Counter(r["gem5_backend"] for r in rows if r["gem5_attempted"])),
        "functions": dict(Counter(r.get("function_verdict", "NOT_RUN") for r in rows)),
        "smoke_ruyi": dict(Counter(r["status"] for r in smoke)),
        "standalone_object_comparison_ok": standalone_ok,
    }
    write_json(out / "summary.json", summary)
    print(json.dumps(summary, indent=2))
    return int(bool(failures) or not standalone_ok or len(smoke) != 3 or any(r["status"] != "PASS" for r in smoke))


if __name__ == "__main__":
    sys.exit(main())
