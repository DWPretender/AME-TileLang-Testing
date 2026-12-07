#!/usr/bin/env python3
"""Phase 2 data products from the design + the official run.

  data/test_case_manifest.jsonl   one JSON object per case:
                                  §4 required fields (case_id ... status) from the design
                                  + §18 dual-backend evidence fields from result.json / backend_compare.json
                                  + the Phase-2 execution status vocabulary (D-035)
  data/coverage_matrix.csv        coverpoint x (cases hitting it, count, instructions, execution status)
                                  one row per coverpoint of the catalogue (design_base.COVERPOINTS);
                                  rows with 0 cases are marked NOT_COVERED (a gap, never hidden)
  data/coverage_matrix.md         the same, human-readable (instruction -> coverpoints -> #cases)

Usage:  python3 scripts/build_phase2_data.py --cases tests/phase2 --run results/phase2_runs/<run_id>
Exit status is non-zero if any coverpoint is uncovered or any case lacks evidence fields.
"""
import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "generators"))
import design_base as B                       # noqa: E402

REQUIRED_18 = ["mlir_sha256", "llvm_ir_sha256", "buddy_toolchain_id", "ruyi_toolchain_id", "buddy_compile_status", "ruyi_compile_status",
               "buddy_object_sha256", "ruyi_object_sha256", "backend_compare_verdict", "profile", "march", "mattr", "abi", "opt_level",
               "gem5_backend", "gem5_status", "owner_acquire_status", "owner_release_status"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=os.path.join(ROOT, "tests/phase2"))
    ap.add_argument("--run", required=True)
    a = ap.parse_args()
    run = a.run if os.path.isabs(a.run) else os.path.join(ROOT, a.run)
    meta = json.load(open(os.path.join(run, "run_meta.json")))
    cmp = json.load(open(os.path.join(run, "backend_compare.json")))
    cmp_by = {e[0]: e for e in cmp["entries"]}
    index = json.load(open(os.path.join(a.cases, "case_index.json")))

    manifest, problems = [], []
    cp_hits = collections.defaultdict(list)             # coverpoint_id -> [(case_id, phase2_status, legality, instruction)]
    by_id = {}
    for e in index:
        cdir = os.path.join(a.cases, "cases", e["rel_dir"])
        c = json.load(open(os.path.join(cdir, "case.json")))
        rp = os.path.join(run, c["case_id"], "result.json")
        if not os.path.exists(rp):
            problems.append("%s: no result.json" % c["case_id"])
            continue
        r = json.load(open(rp))
        ce = cmp_by.get(c["case_id"])
        # §6 case-status vocabulary is PASS/FAIL/INCONCLUSIVE/UNSUPPORTED/NOT_RUN.  Phase 2 builds no oracle
        # (D-030) and no case may be PASS before Phase 3 (D-035), so the §6 status of every executed case is
        # INCONCLUSIVE ("oracle ... 无法判定"); the Phase-2 execution vocabulary lives in phase2_status.
        p2 = r.get("status")
        rec = dict(
            case_id=c["case_id"], instruction=c["instruction"], spec_section=c["spec_section"], operand_contract=c["operand_contract"],
            dtype=c["dtype"], index_dtype=c["index_dtype"], shape=c["shape"], layout=c["layout"],
            input_generation_policy=c["input_generation_policy"], seed=c["seed"], boundary_category=c["boundary_category"],
            expected_behavior=c["expected_behavior"], oracle_method=c["oracle_method"], coverpoints=c["coverpoints"],
            legality=c["legality"], priority=c["priority"],
            status=("INCONCLUSIVE" if p2 in ("COMPILED_RUN", "UN_OBSERVED") else
                    ("NOT_RUN" if p2 in ("NOT_RUN", "COMPILE_FAIL_BUDDY", "COMPILE_FAIL_RUYI", "LINK_FAIL", "LINK_FAIL_BOTH") else "INCONCLUSIVE")),
            status_reason=("oracle not built yet (Phase 3); executed on gem5, Phase-2 status %s" % p2),
            design_status=c["status"],
            category=c["category"], family=c["family"], note=c.get("note", ""),
            # §18 binding
            mlir_sha256=r.get("mlir_sha256"), llvm_ir_sha256=r.get("llvm_ir_sha256"),
            buddy_toolchain_id=meta["buddy_toolchain_id"], ruyi_toolchain_id=meta["ruyi_toolchain_id"],
            buddy_compile_status=r.get("buddy_compile_status"), ruyi_compile_status=r.get("ruyi_compile_status"),
            buddy_object_sha256=r.get("buddy_object_sha256"), ruyi_object_sha256=r.get("ruyi_object_sha256"),
            backend_compare_verdict=(ce[1] if ce else None), backend_compare_func_verdict=(ce[3] if ce and len(ce) > 4 else None),
            backend_compare_detail=(ce[2] if ce else None), backend_compare_func_detail=(ce[4] if ce and len(ce) > 4 else None),
            profile=meta["profile"], march=dict(buddy=meta["march_buddy"], ruyi=meta["march_ruyi"]), mattr=meta["mattr"], abi=meta["abi"],
            opt_level=meta["opt_level"],
            gem5_backend=r.get("gem5_backend"), gem5_status=r.get("gem5_status"), gem5_rc=r.get("gem5_rc"), gem5_app_exit=r.get("gem5_app_exit"),
            owner_acquire_status=r.get("owner_acquire_status"), owner_release_status=r.get("owner_release_status"),
            owner_clear_after_release=r.get("owner_clear_after_release"),
            # execution evidence
            phase2_status=r.get("status"), amestatus=r.get("amestatus"), trap=r.get("trap"),
            trace_dut_hits=r.get("trace_dut_hits"), trace_dut_pcs=r.get("trace_dut_pcs"), trace_pc_matches_static=r.get("trace_pc_matches_static"),
            exec_log_sha256=r.get("exec_log_sha256"), exec_log_bytes=r.get("exec_log_bytes"),
            elf_sha256=r.get("elf_buddy_sha256") or r.get("elf_ruyi_sha256"), elf_backend=("Buddy-LLVM" if r.get("elf_buddy_sha256") else "Ruyi-LLVM"),
            buddy_link_status=r.get("buddy_link_status"), ruyi_link_status=r.get("ruyi_link_status"), link_error_buddy=r.get("link_error_buddy"),
            probe_dis_sha256_buddy=r.get("probe_dis_sha256_buddy"), probe_dis_sha256_ruyi=r.get("probe_dis_sha256_ruyi"),
            check_c_sha256=r.get("check_c_sha256"), inputs_json_sha256=r.get("inputs_json_sha256"), input_integrity=r.get("input_integrity"),
            outs=r.get("outs"), ins_after=r.get("ins_after"),
            run_id=meta["run_id"], run_dir=os.path.relpath(run, ROOT), case_dir=os.path.relpath(cdir, ROOT),
            runtime_glue_sha256=meta["runtime_glue"], gem5_sha256=meta["gem5"]["sha256"], gem5_config_sha256=meta["gem5"]["config_sha256"],
        )
        # keep the manifest one line per case; 'outs'/'ins_after' are the gem5 actuals Phase 3 compares against
        manifest.append(rec)
        by_id[c["case_id"]] = c["instruction"]
        for k in REQUIRED_18:
            if rec.get(k) in (None, "", []):
                problems.append("%s: §18 field %s missing" % (c["case_id"], k))
        if rec["phase2_status"] in ("PASS", "FAIL"):
            problems.append("%s: Phase-2 status must never be PASS/FAIL (D-035)" % c["case_id"])
        for cp in c["coverpoints"]:
            cp_hits[cp].append((c["case_id"], rec["phase2_status"], c["legality"]))

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "test_case_manifest.jsonl"), "w") as f:
        for rec in manifest:
            f.write(json.dumps(rec, sort_keys=True) + "\n")

    # ---- coverage matrix: every coverpoint of the catalogue is a row -------------------
    rows = []
    for fam, lst in B.COVERPOINTS.items():
        for name, desc in lst:
            cp = B.cp_id(fam, name)
            hits = cp_hits.get(cp, [])
            ops = sorted({by_id[h[0]] for h in hits})
            legal = sum(1 for h in hits if h[2] == "LEGAL")
            illegal = sum(1 for h in hits if h[2] == "ILLEGAL")
            executed = sum(1 for h in hits if h[1] in ("COMPILED_RUN", "UN_OBSERVED"))
            rows.append(dict(coverpoint_id=cp, family=fam, name=name, description=desc, cases=len(hits), cases_legal=legal, cases_illegal=illegal,
                             cases_executed=executed, instructions=";".join(ops),
                             status=("COVERED" if hits and executed == len(hits) else ("PARTIAL" if hits else "NOT_COVERED")),
                             example_cases=";".join(h[0] for h in hits[:4])))
    keys = list(rows[0].keys())
    with open(os.path.join(ROOT, "data", "coverage_matrix.csv"), "w", newline="") as f:
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join('"%s"' % str(r[k]).replace('"', '""') for k in keys) + "\n")
    with open(os.path.join(ROOT, "data", "coverage_matrix.md"), "w") as f:
        f.write("# Phase 2 coverage matrix (coverpoint x cases)\n\n")
        f.write("Source: `%s`, run `%s`.  COVERED = >=1 case and every hitting case executed on gem5; "
                "PARTIAL = some hitting case not executed; NOT_COVERED = no case (gap).\n\n" % (os.path.relpath(a.cases, ROOT), meta["run_id"]))
        for fam in B.COVERPOINTS:
            fr = [r for r in rows if r["family"] == fam]
            f.write("## %s (%d coverpoints)\n\n| coverpoint | description | cases (legal/illegal) | executed | status |\n|---|---|---|---|---|\n"
                    % (fam, len(fr)))
            for r in fr:
                f.write("| `%s` | %s | %d (%d/%d) | %d | %s |\n" % (r["coverpoint_id"], r["description"], r["cases"], r["cases_legal"],
                                                                    r["cases_illegal"], r["cases_executed"], r["status"]))
            f.write("\n")

    nc = [r["coverpoint_id"] for r in rows if r["status"] == "NOT_COVERED"]
    pa = [r["coverpoint_id"] for r in rows if r["status"] == "PARTIAL"]
    print("manifest records: %d  -> data/test_case_manifest.jsonl" % len(manifest))
    print("coverage: %d coverpoints, COVERED %d, PARTIAL %d, NOT_COVERED %d" % (len(rows), len(rows) - len(nc) - len(pa), len(pa), len(nc)))
    for cp in nc:
        print("  NOT_COVERED", cp)
    for cp in pa:
        print("  PARTIAL     ", cp)
    st = collections.Counter(m["phase2_status"] for m in manifest)
    print("phase-2 status:", dict(st))
    print("gem5_backend :", dict(collections.Counter(m["gem5_backend"] for m in manifest)))
    print("function-level backend compare:", dict(collections.Counter(m["backend_compare_func_verdict"] for m in manifest)))
    for p in problems:
        print("PROBLEM", p)
    return 1 if (problems or nc or pa) else 0


if __name__ == "__main__":
    sys.exit(main())
