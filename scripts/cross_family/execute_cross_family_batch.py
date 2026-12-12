#!/usr/bin/env python3
"""Execute generated R7 cross-family probes on Buddy and full-new-Ruyi gem5.

The generator writes Phase-2-compatible case directories. This runner reuses
src/runner/run_phase2.py for the established Buddy compile/link/gem5 route and
scripts/ruyi_acceptance_config.py CONFIG_B for the independent full-new-Ruyi
compile/link/gem5 route. It then performs sequence-level trace checks, Oracle
comparisons, ownership/input-integrity checks, and function-level object
comparison from the same Buddy-translated LLVM IR.

Run the five pilots first:
  python3 execute_cross_family_batch.py \
    --repo-root ~/gem5_verification \
    --cases-root ~/gem5_verification/results/r7_cross_family/<design-run> \
    --run-root ~/gem5_verification/results/r7_cross_family_runs/<pilot-run> \
    --pilot-only

Only run the full 720-case batch after reviewing the pilot evidence.
Run output must be a new directory under <repo>/results/.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_preconditions(repo_root: Path) -> dict:
    """Enforce AGENTS.md's read-only toolchain / historical-project hashes."""
    env_manifest = repo_root / "records" / "environment_snapshot.sha256"
    oracle_manifest = repo_root / "records" / "phase3_files.sha256"
    old_manifest = repo_root / "baseline_snapshot" / "old_project_full.sha256"
    if not env_manifest.is_file() or not oracle_manifest.is_file() or not old_manifest.is_file():
        raise FileNotFoundError("required hash manifests are missing; refusing to run")
    env = subprocess.run(["sha256sum", "--check", str(env_manifest)], cwd=repo_root,
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if env.returncode != 0:
        raise RuntimeError("environment/toolchain hash verification failed:\n" + env.stdout)
    oracle = subprocess.run(["sha256sum", "--check", str(oracle_manifest)], cwd=repo_root,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if oracle.returncode != 0:
        raise RuntimeError("Phase-3 Oracle/source hash verification failed:\n" + oracle.stdout)
    # Paths in old_project_full.sha256 are relative to /home/dw (see baseline_snapshot/README.md).
    old = subprocess.run(["sha256sum", "--check", "--quiet", str(old_manifest)], cwd="/home/dw",
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if old.returncode != 0:
        raise RuntimeError("historical /home/dw/AME_Dialect_testing hash verification failed:\n" + old.stdout)
    return {"environment_hash_check": "PASS", "phase3_oracle_source_hash_check": "PASS",
            "historical_project_hash_check": "PASS"}


def load_runners(repo_root: Path):
    for p in (repo_root / "src/runner", repo_root / "scripts", repo_root / "src/generators", repo_root / "src/reference"):
        sys.path.insert(0, str(p))
    RP = importlib.import_module("run_phase2")
    RC = importlib.import_module("ruyi_acceptance_config")
    CB = importlib.import_module("compare_backends")
    return RP, RC, CB


def expected_flat(case: dict) -> list[list[int]]:
    flat = []
    for step in case["oracle"]["step_outputs"]:
        for out in step["outputs"]:
            flat.append([int(x) & 0xffffffff for x in out])
    return flat


def compare_outputs(actual, expected):
    if actual is None:
        return {"status": "FAIL", "reason": "guest produced no OUT records"}
    if len(actual) != len(expected):
        return {"status": "FAIL", "reason": f"output_count actual={len(actual)} expected={len(expected)}"}
    mismatches = []
    for oi, (a, e) in enumerate(zip(actual, expected)):
        if a is None:
            mismatches.append({"output": oi, "reason": "missing output"})
            continue
        aa = [int(x) & 0xffffffff for x in a]
        ee = [int(x) & 0xffffffff for x in e]
        if aa != ee:
            diff = [i for i, (x, y) in enumerate(zip(aa, ee)) if x != y]
            mismatches.append({
                "output": oi,
                "mismatch_elements": diff,
                "actual_hex": [f"0x{x:08x}" for x in aa],
                "expected_hex": [f"0x{x:08x}" for x in ee],
            })
    return {"status": "PASS" if not mismatches else "FAIL", "mismatches": mismatches}


def check_trace(RP, exec_log: Path, case_run: Path, instruction_sequence: list[str], tag: str) -> list[dict]:
    if not exec_log.is_file():
        return [{"instruction": op, "hits": 0, "status": "FAIL", "reason": "missing exec.log"}
                for op in instruction_sequence]
    checks = []
    for idx, op in enumerate(instruction_sequence):
        extract_path = case_run / f"trace_{tag}_{idx}.txt"
        hits, pcs, counts, tick = RP.extract_trace(str(exec_log), str(extract_path), op)
        checks.append({"instruction": op, "hits": hits, "pcs": pcs, "counts": counts,
                       "first_tick": tick, "status": "PASS" if hits > 0 else "FAIL"})
    return checks


def guest_checks(RP, guest: dict, designed_inputs: dict) -> dict:
    amestatus = RP._hex(guest.get("amestatus"))
    owner = RP._hex(guest.get("acquire"))
    own_after = RP._hex(guest.get("own_after"))
    if not designed_inputs:
        input_integrity = "N/A_NO_INPUTS"
    else:
        readback = {k.lower(): v for k, v in guest.get("ins", [])}
        inputs_ok = all(
            k.lower() in readback and readback[k.lower()] == v
            for k, v in designed_inputs.items()
        )
        input_integrity = "PASS" if inputs_ok else "FAIL"
    return {
        "amestatus_un": "PASS" if amestatus is not None and (amestatus & 1) == 0 else "FAIL",
        "amestatus_hex": guest.get("amestatus"),
        "ownership": {
            "acquire": "PASS" if owner is not None and (owner & 1) else "FAIL",
            "release": "PASS" if guest.get("release_done") else "FAIL",
            "clear_after_release": "PASS" if own_after is not None and (own_after & 1) == 0 else "FAIL",
        },
        "input_integrity": input_integrity,
    }


def run_full_new_ruyi(RP, RC, case_run: Path, case: dict, timeout: dict) -> dict:
    """Compile, link, and execute the CONFIG_B full-new-Ruyi route."""
    result = {"status": "FAIL", "stages": {}, "configuration": "B_FULL_NEW_RUYI_XAME"}
    buddy_ll = case_run / "buddy.ll"
    check_c = case_run / "check.c"
    if not buddy_ll.is_file() or not check_c.is_file():
        result.update(status="NOT_RUN", failed_stage="MISSING_SHARED_LL_OR_CHECK_C")
        return result

    out_dir = case_run / "ruyi_full_new"
    out_dir.mkdir(parents=True, exist_ok=False)
    commands, obj, elf = RC.commands("B", buddy_ll, case_run, out_dir)
    for stage, argv in commands:
        rc, stdout, stderr = RP.run(list(map(str, argv)), out_dir / f"{stage}.log", timeout["tool"])
        result["stages"][stage] = rc
        if rc != 0:
            result.update(failed_stage=stage, error=f"{stage} exited {rc}")
            return result

    result["ruyi_object_sha256"] = sha256(obj)
    result["shared_llvm_ir_sha256"] = sha256(buddy_ll)
    result["elf_sha256"] = sha256(elf)
    m5out = out_dir / "m5out"
    log_path = out_dir / "gem5.log"
    rc, stdout, stderr = RP.run(list(map(str, RC.gem5_command(elf, m5out))), log_path, timeout["gem5"])
    result["stages"]["gem5"] = rc
    result["gem5_rc"] = rc
    log_text = (stdout or "") + (stderr or "")
    guest = RP.parse_guest(log_text)
    result["guest"] = guest
    # The guest check.c does not emit a literal "PASS case".
    # Verify guest completion using parsed execution records instead.
    result["console_pass_marker"] = "PASS case" in log_text
    result["console_complete"] = (
        guest.get("app_exit") == "ADP_Stopped_ApplicationExit"
        and guest.get("outs") is not None
        and guest.get("ins") is not None
    )
    result["profile_ok"] = ("ADP_Stopped_ApplicationExit" in log_text and "N=4 UDS=32 owner=0 MS=1" in log_text)
    result["trace_checks"] = check_trace(RP, m5out / "exec.log", out_dir, case["instruction_sequence"], "ruyi")
    result["guest_checks"] = guest_checks(RP, guest, case["inputs"])
    result["oracle_comparison"] = compare_outputs(guest.get("outs"), expected_flat(case))
    result["trap"] = guest.get("trap")

    checks_ok = (
        rc == 0 and result["console_complete"] and result["profile_ok"] and
        result["trap"] is None and all(x["status"] == "PASS" for x in result["trace_checks"]) and
        result["guest_checks"]["amestatus_un"] == "PASS" and
        all(v == "PASS" for v in result["guest_checks"]["ownership"].values()) and
        result["guest_checks"]["input_integrity"] in ("PASS", "N/A_NO_INPUTS") and
        result["oracle_comparison"]["status"] == "PASS"
    )
    result["status"] = "PASS" if checks_ok else "FAIL"
    return result


def run_one(RP, RC, CB, cases_root: Path, run_root: Path, entry: dict, timeouts: dict):
    cid = entry["case_id"]
    case_dir = cases_root / "cases" / entry.get("rel_dir", cid)
    case = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    case_run = run_root / cid

    # Established Buddy route. Keep the full Exec trace so the second op can
    # be independently checked below (process_case's legacy check sees op 1).
    buddy = RP.process_case(
        str(case_dir), case, str(run_root), timeouts, True,
        RP.BUDDY_LLC_BASE + ["--code-model=medium"],
    )
    buddy_backend = buddy.get("gem5_backend")
    buddy_exec = case_run / "m5out" / "exec.log"
    buddy_trace = check_trace(RP, buddy_exec, case_run, case["instruction_sequence"], "buddy") if buddy_backend == "Buddy-LLVM" else [
        {"instruction": op, "hits": 0, "status": "FAIL", "reason": f"Buddy ELF did not run; actual gem5_backend={buddy_backend}"}
        for op in case["instruction_sequence"]
    ]
    buddy_expected = expected_flat(case)
    buddy_oracle = compare_outputs(buddy.get("outs") if buddy_backend == "Buddy-LLVM" else None, buddy_expected)
    buddy_guest_checks = {
        "amestatus_un": "PASS" if RP._hex(buddy.get("amestatus")) is not None and (RP._hex(buddy.get("amestatus")) & 1) == 0 and buddy_backend == "Buddy-LLVM" else "FAIL",
        "ownership": {
            "acquire": "PASS" if buddy.get("owner_acquire_status") == "OK" and buddy_backend == "Buddy-LLVM" else "FAIL",
            "release": "PASS" if buddy.get("owner_release_status") == "OK" and buddy_backend == "Buddy-LLVM" else "FAIL",
            "clear_after_release": "PASS" if buddy.get("owner_clear_after_release") is True and buddy_backend == "Buddy-LLVM" else "FAIL",
        },
        "input_integrity": (
            "PASS" if buddy_backend == "Buddy-LLVM" and buddy.get("phase2_result", {}).get("input_integrity") is True
            else "N/A_NO_INPUTS" if buddy_backend == "Buddy-LLVM" and buddy.get("phase2_result", {}).get("input_integrity") == "N/A_NO_INPUTS"
            else "FAIL"
        ),
    }
    buddy_pass = (
        buddy_backend == "Buddy-LLVM" and buddy.get("status") == "COMPILED_RUN" and
        buddy.get("gem5_status") == "EXECUTED_DUT_HIT" and buddy.get("gem5_app_exit") == "ADP_Stopped_ApplicationExit" and
        str(buddy.get("gem5_profile_line", "")).startswith("N=4 UDS=32 owner=0 MS=1") and buddy.get("trap") is None and
        all(x["status"] == "PASS" for x in buddy_trace) and buddy_oracle["status"] == "PASS" and
        buddy_guest_checks["amestatus_un"] == "PASS" and
        all(v == "PASS" for v in buddy_guest_checks["ownership"].values()) and
        buddy_guest_checks["input_integrity"] in ("PASS", "N/A_NO_INPUTS")
    )

    # Independent full-new-Ruyi CONFIG_B route. It consumes the SAME buddy.ll
    # that was produced by buddy-translate; no separately generated LLVM IR.
    ruyi = run_full_new_ruyi(RP, RC, case_run, case, timeouts)

    buddy_obj = case_run / "buddy.o"
    ruyi_obj = case_run / "ruyi_full_new" / "ruyi.o"
    code_cmp = {"verdict": "NOT_AVAILABLE", "detail": "one or both objects missing"}
    if buddy_obj.is_file() and ruyi_obj.is_file():
        try:
            verdict, detail = CB.compare_functions(buddy_obj, ruyi_obj)
            code_cmp = {
                "verdict": verdict,
                "detail": detail,
                "buddy_object_sha256": sha256(buddy_obj),
                "ruyi_object_sha256": sha256(ruyi_obj),
                "shared_llvm_ir_sha256": sha256(case_run / "buddy.ll"),
            }
        except Exception as exc:
            code_cmp = {"verdict": "ERROR", "detail": str(exc)}

    compile_ok = buddy.get("buddy_compile_status") == "OK" and ruyi.get("stages", {}).get("ruyi_ir") == 0 and ruyi.get("stages", {}).get("ruyi_asm") == 0 and ruyi.get("stages", {}).get("link") == 0
    functional_ok = compile_ok and buddy_pass and ruyi.get("status") == "PASS"
    enriched = {
        "case_id": cid,
        "instruction_sequence": case["instruction_sequence"],
        "bindings": case["bindings"],
        "buddy": {
            "phase2_result": buddy,
            "gem5_backend": buddy_backend,
            "sequence_trace_checks": buddy_trace,
            "oracle_comparison": buddy_oracle,
            "guest_checks": buddy_guest_checks,
            "functional_status": "PASS" if buddy_pass else "FAIL_OR_INCOMPLETE",
        },
        "ruyi_full_new": ruyi,
        "backend_comparison": code_cmp,
        "functional_status": "PASS" if functional_ok else "FAIL_OR_INCOMPLETE",
    }
    (case_run / "cross_family_result.json").write_text(json.dumps(enriched, indent=2) + "\n", encoding="utf-8")
    return enriched


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-root", required=True)
    ap.add_argument("--cases-root", required=True, help="directory generated by run_cross_family_batch.py")
    ap.add_argument("--run-root", required=True, help="new unique results directory under repo/results")
    ap.add_argument("--pilot-only", action="store_true", help="run the five representative pilot cases")
    ap.add_argument("--limit", type=int, default=0, help="optional debug cap")
    a = ap.parse_args()

    repo_root = Path(a.repo_root).expanduser().resolve()
    cases_root = Path(a.cases_root).expanduser().resolve()
    run_root = Path(a.run_root).expanduser().resolve()
    if run_root.exists():
        ap.error(f"run directory already exists; refusing to overwrite: {run_root}")
    results_root = (repo_root / "results").resolve()
    if not run_root.is_relative_to(results_root):
        ap.error(f"run output must stay under {results_root}; got {run_root}")
    forbidden_roots = [Path("/home/dw/AME_Dialect_testing"), Path("/home/dw/AME_Dialect_env"),
                       Path("/home/dw/AME_gem5-ztt"), Path("/tmp/opencode")]
    if any(run_root == x or x in run_root.parents for x in forbidden_roots):
        ap.error(f"refusing to write into a protected historical/toolchain directory: {run_root}")
    for p in (cases_root / "case_index.json", cases_root / "manifest.json"):
        if not p.is_file():
            ap.error(f"missing generated suite file: {p}")

    hash_pre = verify_preconditions(repo_root)
    RP, RC, CB = load_runners(repo_root)
    index = json.loads((cases_root / "case_index.json").read_text(encoding="utf-8"))
    manifest = json.loads((cases_root / "manifest.json").read_text(encoding="utf-8"))
    if a.pilot_only:
        pilots = set(manifest.get("pilot_case_ids", []))
        index = [x for x in index if x["case_id"] in pilots]
        if len(index) != 5:
            ap.error(f"expected exactly five pilots, found {len(index)}; regenerate the complete suite")
    if a.limit:
        index = index[:a.limit]
    if not index:
        ap.error("no cases selected")

    run_root.mkdir(parents=True)
    timeouts = dict(tool=180, link=240, gem5=240)
    run_meta = {
        "run_id": run_root.name,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "cases_root": str(cases_root),
        "n_cases": len(index),
        "buddy_toolchain": "imported from src/runner/run_phase2.py; Buddy-LLVM v0.1.9",
        "ruyi_toolchain": "scripts/ruyi_acceptance_config.py CONFIG_B FULL_NEW_RUYI_XAME",
        "gem5": str(RP.GEM5),
        "gem5_config": str(RP.GEM5_CONFIG),
        "buddy_code_model": "medium",
        "timeouts_seconds": timeouts,
        "exec_log_retained": True,
        "oracle": "src/reference/ame_model.py:evaluate, sequential composition",
        **hash_pre,
    }
    (run_root / "run_meta.json").write_text(json.dumps(run_meta, indent=2) + "\n", encoding="utf-8")

    rows = []
    start = time.monotonic()
    for i, entry in enumerate(index, 1):
        print(f"[{i}/{len(index)}] {entry['case_id']}", flush=True)
        try:
            res = run_one(RP, RC, CB, cases_root, run_root, entry, timeouts)
        except Exception as exc:
            res = {"case_id": entry["case_id"], "functional_status": "FAIL_OR_INCOMPLETE", "error": repr(exc)}
            (run_root / entry["case_id"]).mkdir(parents=True, exist_ok=True)
            (run_root / entry["case_id"] / "cross_family_result.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        rows.append(res)
        elapsed = time.monotonic() - start
        eta = (len(index) - i) * (elapsed / i)
        print(f"  status={res.get('functional_status')} ETA~{eta/60:.1f} min", flush=True)

    summary_rows = []
    for r in rows:
        b = r.get("buddy", {})
        bres = b.get("phase2_result", {})
        ruy = r.get("ruyi_full_new", {})
        cmp = r.get("backend_comparison", {})
        summary_rows.append({
            "case_id": r["case_id"],
            "instruction_sequence": " -> ".join(r.get("instruction_sequence", [])),
            "buddy_gem5": b.get("functional_status", "NOT_RUN"),
            "ruyi_gem5": ruy.get("status", "NOT_RUN"),
            "buddy_oracle": b.get("oracle_comparison", {}).get("status", "NOT_RUN"),
            "ruyi_oracle": ruy.get("oracle_comparison", {}).get("status", "NOT_RUN"),
            "buddy_trace": "PASS" if b.get("sequence_trace_checks") and all(x.get("status") == "PASS" for x in b["sequence_trace_checks"]) else "FAIL",
            "ruyi_trace": "PASS" if ruy.get("trace_checks") and all(x.get("status") == "PASS" for x in ruy["trace_checks"]) else "FAIL",
            "code_verdict": cmp.get("verdict", "NOT_AVAILABLE"),
            "functional_status": r.get("functional_status"),
        })
    (run_root / "summary.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    with (run_root / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0]))
        w.writeheader()
        w.writerows(summary_rows)
    hash_post = verify_preconditions(repo_root)
    stats = {
        "total": len(rows),
        **hash_pre,
        "post_run_environment_hash_check": hash_post["environment_hash_check"],
        "post_run_historical_project_hash_check": hash_post["historical_project_hash_check"],
        "functional_pass": sum(x.get("functional_status") == "PASS" for x in rows),
        "functional_fail_or_incomplete": sum(x.get("functional_status") != "PASS" for x in rows),
        "buddy_gem5_pass": sum(x.get("buddy", {}).get("functional_status") == "PASS" for x in rows),
        "ruyi_gem5_pass": sum(x.get("ruyi_full_new", {}).get("status") == "PASS" for x in rows),
        "buddy_oracle_pass": sum(x.get("buddy", {}).get("oracle_comparison", {}).get("status") == "PASS" for x in rows),
        "ruyi_oracle_pass": sum(x.get("ruyi_full_new", {}).get("oracle_comparison", {}).get("status") == "PASS" for x in rows),
        "code_identical": sum(x.get("backend_comparison", {}).get("verdict") == "IDENTICAL" for x in rows),
        "code_diff_or_other": sum(x.get("backend_comparison", {}).get("verdict") not in ("IDENTICAL", "NOT_AVAILABLE", "ERROR") for x in rows),
        "comparison_errors": sum(x.get("backend_comparison", {}).get("verdict") == "ERROR" for x in rows),
        "elapsed_seconds": round(time.monotonic() - start, 2),
        "run_root": str(run_root),
    }
    (run_root / "summary_stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print("\nFINAL SUMMARY\n" + json.dumps(stats, indent=2), flush=True)
    return 0 if stats["functional_pass"] == stats["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
