#!/usr/bin/env python3
"""Phase 4 data products: stress/dtype manifest, per-stage dtype matrix, run record.

  data/stress_case_manifest.phase4.jsonl      one JSON object per Phase-4 case
                                              (design fields + §18 dual-backend evidence +
                                              per-stage statuses + Phase-3 oracle verdict)
  data/datatype_support_matrix.phase4.csv     the Phase-4 dtype matrix: the 106 Phase-1 rows
                                              inherited (spec_support NOT re-judged) with the
                                              Phase-4 per-stage / per-dtype columns filled in.
                                              Row semantics inherited from Phase 1: DATA rows
                                              describe the element dtype -> sum(phase4_cases)
                                              over DATA rows == number of cases; INDEX (ms2)
                                              rows are a cross view of the same cases by index
                                              dtype, NOT additional cases.
  data/stress_policy_coverage.phase4.csv      (instruction, dtype, policy) -> cases / status
  records/04_stress_and_dtype_runs.md         human-readable run record

The Phase-1 matrix data/datatype_support_matrix.csv is READ, never written.

Usage:
  python3 scripts/build_phase4_data.py --cases tests/dtype/stress_v1 \
      --run results/phase4_runs/<run_id> [--smoke-run results/phase4_runs/smoke_v1]
Exit status is non-zero if a case lacks evidence, a stage failed without being
classified, or the oracle could not decide a legal case.
"""
import argparse
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "reference"))
sys.path.insert(0, os.path.join(ROOT, "src", "generators"))
import compare_oracle as CO          # noqa: E402  (Phase-3 oracle harness; read-only use)
import stress_policies as S          # noqa: E402

REQUIRED_18 = ["mlir_sha256", "llvm_ir_sha256", "buddy_toolchain_id", "ruyi_toolchain_id", "buddy_compile_status", "ruyi_compile_status",
               "buddy_object_sha256", "ruyi_object_sha256", "backend_compare_verdict", "profile", "march", "mattr", "abi", "opt_level",
               "gem5_backend", "gem5_status", "owner_acquire_status", "owner_release_status"]

# Phase-1 matrix column names -> how Phase 4 fills them
P1_COLS = ["instruction", "operand_role", "matrix_element_dtype", "index_element_dtype", "scalar_shift_dtype", "descriptor_encoding",
           "result_dtype", "mlir_element_type", "spec_support", "dialect_verifier", "lowering_intrinsic", "buddy_backend", "ruyi_backend",
           "assembler", "gem5_runtime", "gem5_amestatus", "backend_compare", "oracle_status", "observation", "evidence"]
P4_COLS = ["phase4_cases", "phase4_policies", "phase4_stage_lower", "phase4_stage_translate", "phase4_stage_llc_buddy", "phase4_stage_assemble_buddy",
           "phase4_stage_ruyi_ir", "phase4_stage_ruyi_asm", "phase4_stage_link", "phase4_stage_gem5", "phase4_gem5_backend", "phase4_backend_func_verdict",
           "phase4_oracle_status", "phase4_oracle_method", "phase4_oracle_method_split", "phase4_fp_format", "phase4_run_dir", "phase4_evidence"]


def stage_word(rcs):
    """A list of stage return codes -> one word (all 0 -> OK; any None -> NOT_RUN; else FAIL)."""
    rcs = [r for r in rcs if r is not None]
    if not rcs:
        return "NOT_RUN"
    return "OK" if all(r == 0 for r in rcs) else "FAIL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=os.path.join(ROOT, "tests/dtype/stress_v1"))
    ap.add_argument("--run", required=True, help="official Phase-4 run dir (relative to ROOT or absolute)")
    ap.add_argument("--smoke-run", default=None, help="earlier smoke run; recorded, excluded from the matrix counts")
    a = ap.parse_args()
    run = a.run if os.path.isabs(a.run) else os.path.join(ROOT, a.run)
    meta = json.load(open(os.path.join(run, "run_meta.json")))
    cmp_path = os.path.join(run, "backend_compare.json")
    cmp_by = {}
    cmp_available = os.path.exists(cmp_path)
    if cmp_available:
        for e in json.load(open(cmp_path))["entries"]:
            cmp_by[e[0]] = e
    index = json.load(open(os.path.join(a.cases, "case_index.json")))

    manifest, problems = [], []
    for e in index:
        cdir = os.path.join(a.cases, "cases", e["rel_dir"])
        c = json.load(open(os.path.join(cdir, "case.json")))
        rp = os.path.join(run, c["case_id"], "result.json")
        if not os.path.exists(rp):
            problems.append("%s: no result.json in %s" % (c["case_id"], run))
            continue
        r = json.load(open(rp))
        ce = cmp_by.get(c["case_id"])
        row = dict(
            case_id=c["case_id"], instruction=c["instruction"], spec_section=c["spec_section"], dtype=c["dtype"],
            index_dtype=c["index_dtype"], shape=c["shape"], layout=c["layout"], input_generation_policy=c["input_generation_policy"],
            stress_policy=c["stress_policy"], stress_policy2=c.get("stress_policy2") or None, index_policy=c.get("index_policy") or None,
            seed=c["seed"], boundary_category=c["boundary_category"], expected_behavior=c["expected_behavior"],
            oracle_method=c["oracle_method"], legality=c["legality"], priority=c["priority"], category=c["category"], family=c["family"],
            note=c.get("note", ""), phase=4,
            # task-spec Phase 4 item 6: FP16 / BF16 / FP32 descriptors and encodings recorded
            # SEPARATELY per datatype (never borrowed from one another)
            descriptor_encoding="0x%08x" % S.DTYPES[c["dtype"]]["desc"], mlir_element_type=S.DTYPES[c["dtype"]]["mlir"],
            spec_dtype_name=S.DTYPES[c["dtype"]]["spec"], element_bits=S.DTYPES[c["dtype"]]["bits"],
            packed_16bit=(c["dtype"] in S.PACKED), fp_format=("E%dM%d" % (S.DTYPES[c["dtype"]]["e"], S.DTYPES[c["dtype"]]["m"])) if c["dtype"] in S.FP_DTYPES else "n/a",
            # §18 binding (same runner as Phase 2 -> same evidence fields)
            mlir_sha256=r.get("mlir_sha256"), llvm_ir_sha256=r.get("llvm_ir_sha256"),
            buddy_toolchain_id=meta["buddy_toolchain_id"], ruyi_toolchain_id=meta["ruyi_toolchain_id"],
            buddy_compile_status=r.get("buddy_compile_status"), ruyi_compile_status=r.get("ruyi_compile_status"),
            buddy_object_sha256=r.get("buddy_object_sha256"), ruyi_object_sha256=r.get("ruyi_object_sha256"),
            backend_compare_verdict=(ce[1] if ce else None), backend_compare_func_verdict=(ce[3] if ce and len(ce) > 4 else None),
            backend_compare_detail=(ce[2] if ce else None), backend_compare_func_detail=(ce[4] if ce and len(ce) > 4 else None),
            profile=meta["profile"], march=dict(buddy=meta["march_buddy"], ruyi=meta["march_ruyi"]), mattr=meta["mattr"], abi=meta["abi"],
            opt_level=meta["opt_level"], gem5_backend=r.get("gem5_backend"), gem5_status=r.get("gem5_status"), gem5_rc=r.get("gem5_rc"),
            gem5_app_exit=r.get("gem5_app_exit"), owner_acquire_status=r.get("owner_acquire_status"),
            owner_release_status=r.get("owner_release_status"), owner_clear_after_release=r.get("owner_clear_after_release"),
            # per-stage (task spec Phase 4 item 5: record each stage separately per dtype)
            stage_lower=r["stages"].get("lower"), stage_translate=r["stages"].get("translate"),
            stage_llc_buddy=r["stages"].get("llc"), stage_assemble_buddy=r["stages"].get("assemble"),
            stage_ruyi_ir=r["stages"].get("ruyi_ir"), stage_ruyi_asm=r["stages"].get("ruyi_asm"),
            stage_link=r["stages"].get("link"), stage_gem5=r["stages"].get("gem5"),
            phase2_status=r.get("status"), amestatus=r.get("amestatus"), trap=r.get("trap"),
            trace_dut_hits=r.get("trace_dut_hits"), trace_dut_pcs=r.get("trace_dut_pcs"), trace_pc_matches_static=r.get("trace_pc_matches_static"),
            exec_log_sha256=r.get("exec_log_sha256"), elf_sha256=r.get("elf_buddy_sha256") or r.get("elf_ruyi_sha256"),
            elf_backend=("Buddy-LLVM" if r.get("elf_buddy_sha256") else "Ruyi-LLVM"),
            buddy_link_status=r.get("buddy_link_status"), ruyi_link_status=r.get("ruyi_link_status"),
            check_c_sha256=r.get("check_c_sha256"), inputs_json_sha256=r.get("inputs_json_sha256"), input_integrity=r.get("input_integrity"),
            outs=r.get("outs"), ins_after=r.get("ins_after"),
            run_id=meta["run_id"], run_dir=os.path.relpath(run, ROOT), case_dir=os.path.relpath(cdir, ROOT),
            runtime_glue_sha256=meta["runtime_glue"], gem5_sha256=meta["gem5"]["sha256"], gem5_config_sha256=meta["gem5"]["config_sha256"],
        )
        for k in REQUIRED_18:
            if row.get(k) in (None, "", []):
                problems.append("%s: §18 field %s missing" % (c["case_id"], k))
        # oracle verdict (Phase-3 harness, read-only use)
        try:
            o = CO.compare_case(row)
        except Exception as ex:  # noqa: BLE001
            o = {"status": "INCONCLUSIVE", "reason": "oracle exception: %s" % ex, "comparison_method": None}
        row["oracle"] = {k: o.get(k) for k in ("input_hash", "oracle_version", "oracle_output_hash", "gem5_actual_match",
                                                "comparison_method", "tolerance_policy", "status", "reason")}
        row["oracle_output"] = o.get("oracle_output")
        row["oracle_detail"] = o.get("detail")
        row["status"] = o.get("status")
        row["status_reason"] = o.get("reason")
        if o.get("status") == "INCONCLUSIVE":
            problems.append("%s: INCONCLUSIVE -- %s" % (c["case_id"], o.get("reason")))
        manifest.append(row)

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "stress_case_manifest.phase4.jsonl"), "w") as f:
        for rec in manifest:
            f.write(json.dumps(rec, sort_keys=True) + "\n")

    # ---- policy coverage table -----------------------------------------------
    with open(os.path.join(ROOT, "data", "stress_policy_coverage.phase4.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["instruction", "dtype", "stress_policy", "index_policy", "cases", "PASS", "FAIL", "INCONCLUSIVE", "UNSUPPORTED", "NOT_RUN"])
        agg = collections.OrderedDict()
        for rec in manifest:
            k = (rec["instruction"], rec["dtype"], rec["stress_policy"], rec.get("index_policy") or "")
            d = agg.setdefault(k, collections.Counter())
            d["cases"] += 1
            d[rec["status"]] += 1
        for k, d in sorted(agg.items()):
            w.writerow(list(k) + [d["cases"], d["PASS"], d["FAIL"], d["INCONCLUSIVE"], d["UNSUPPORTED"], d["NOT_RUN"]])

    # ---- dtype matrix: inherit the Phase-1 rows, add Phase-4 columns ---------------
    p1 = list(csv.DictReader(open(os.path.join(ROOT, "data", "datatype_support_matrix.csv"))))
    by_cell = collections.defaultdict(list)
    for rec in manifest:
        idt = rec["index_dtype"] if rec["index_dtype"] != "n/a" else None
        by_cell[(rec["instruction"], rec["dtype"])].append(rec)
        if idt:
            by_cell[(rec["instruction"], rec["dtype"], idt)].append(rec)
    out_rows = []
    for r1 in p1:
        key = (r1["instruction"], r1["matrix_element_dtype"])
        recs = by_cell.get(key, [])
        if r1["operand_role"] == "INDEX (ms2)":
            # index-dtype breadth rows: Phase 4 has i32 and u32 index cases for gather/scatter
            recs = [x for x in recs if x["index_dtype"] == r1["index_element_dtype"]]
        st = collections.Counter(x["status"] for x in recs)
        is_index_row = r1["operand_role"] == "INDEX (ms2)"
        new = dict(r1)
        new["oracle_status"] = "PENDING (Phase 3 reference model)"      # inherited verbatim; Phase-4 column below carries the verdict
        # Row semantics (inherited from Phase 1): DATA rows describe the element dtype of the
        # data operands -> sum(phase4_cases) over DATA rows == number of Phase-4 cases.
        # INDEX (ms2) rows describe the INDEX operand's dtype for the same data dtype; they are a
        # cross view of the cases that use that index dtype, NOT additional cases.
        new.update({
            "phase4_cases": len(recs),
            "phase4_policies": (";".join(sorted({x["index_policy"] or "" for x in recs})) if is_index_row
                                else ";".join(sorted({x["stress_policy"] for x in recs}))),
            "phase4_stage_lower": stage_word([x["stage_lower"] for x in recs]),
            "phase4_stage_translate": stage_word([x["stage_translate"] for x in recs]),
            "phase4_stage_llc_buddy": stage_word([x["stage_llc_buddy"] for x in recs]),
            "phase4_stage_assemble_buddy": stage_word([x["stage_assemble_buddy"] for x in recs]),
            "phase4_stage_ruyi_ir": stage_word([x["stage_ruyi_ir"] for x in recs]),
            "phase4_stage_ruyi_asm": stage_word([x["stage_ruyi_asm"] for x in recs]),
            "phase4_stage_link": stage_word([x["stage_link"] for x in recs]),
            "phase4_stage_gem5": stage_word([x["stage_gem5"] for x in recs]),
            "phase4_gem5_backend": ";".join(sorted({str(x["gem5_backend"]) for x in recs})) or "n/a",
            "phase4_backend_func_verdict": ";".join(sorted({str(x["backend_compare_func_verdict"]) for x in recs})) or "n/a",
            "phase4_oracle_status": (";".join("%s=%d" % (k, v) for k, v in sorted(st.items())) if recs else
                                     ("NOT_RUN_PHASE4 (SPEC_UNSUPPORTED: limited negative check only, Phase 1 UN=1 evidence)" if r1["spec_support"] == "SPEC_UNSUPPORTED" else "NOT_RUN_PHASE4")),
            "phase4_oracle_method": ";".join(sorted({str(x["oracle"]["comparison_method"]) for x in recs})) or "n/a",
            # per-dtype oracle-method split (task-spec item 6: FP16 / BF16 / FP32 never interchanged)
            "phase4_oracle_method_split": ";".join("%s=%d" % (k, v) for k, v in sorted(collections.Counter(
                "%s:%s" % (x["dtype"], x["oracle"]["comparison_method"]) for x in recs).items())) or "n/a",
            "phase4_fp_format": (S.DTYPES[r1["matrix_element_dtype"]]["spec"] + " " +
                                 ("E%dM%d" % (S.DTYPES[r1["matrix_element_dtype"]]["e"], S.DTYPES[r1["matrix_element_dtype"]]["m"])
                                  if r1["matrix_element_dtype"] in S.FP_DTYPES else "integer") +
                                 (" packed" if r1["matrix_element_dtype"] in S.PACKED else "")),
            "phase4_run_dir": os.path.relpath(run, ROOT) if recs else "n/a",
            "phase4_evidence": ";".join(sorted({x["case_dir"] for x in recs}))[:2000] if recs else "n/a",
        })
        out_rows.append(new)
    with open(os.path.join(ROOT, "data", "datatype_support_matrix.phase4.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=P1_COLS + P4_COLS)
        w.writeheader()
        for r in out_rows:
            w.writerow(r)

    # ---- summary for the run record -----------------------------------------
    summ = dict(
        run_dir=os.path.relpath(run, ROOT), run_id=meta["run_id"], n_cases=len(manifest),
        status=dict(collections.Counter(r["status"] for r in manifest)),
        status_by_dtype={dt: dict(collections.Counter(r["status"] for r in manifest if r["dtype"] == dt)) for dt in ("i32", "u32", "f16", "bf16", "f32")},
        status_by_instruction={op: dict(collections.Counter(r["status"] for r in manifest if r["instruction"] == op))
                               for op in sorted({r["instruction"] for r in manifest})},
        oracle_method=dict(collections.Counter(r["oracle"]["comparison_method"] for r in manifest)),
        gem5_backend=dict(collections.Counter(r["gem5_backend"] for r in manifest)),
        backend_compare_available=cmp_available,
        backend_func_verdict=dict(collections.Counter(r["backend_compare_func_verdict"] for r in manifest)) if cmp_available else "run scripts/compare_backends.py on a COPY of the run dir",
        stage_failures={k: [r["case_id"] for r in manifest if r["stage_" + k] not in (0, None)]
                        for k in ("lower", "translate", "llc_buddy", "assemble_buddy", "ruyi_ir", "ruyi_asm", "link", "gem5")},
        phase2_status=dict(collections.Counter(r["phase2_status"] for r in manifest)),
        nonpass=[(r["case_id"], r["status"], r["status_reason"]) for r in manifest if r["status"] != "PASS"],
        problems=problems,
        smoke_run=(a.smoke_run or None),
    )
    json.dump(summ, open(os.path.join(run, "phase4_summary.json"), "w"), indent=1)
    print(json.dumps({k: summ[k] for k in ("run_dir", "n_cases", "status", "oracle_method", "gem5_backend", "phase2_status")}, indent=1))
    print("stage failures:", {k: len(v) for k, v in summ["stage_failures"].items() if v})
    print("non-PASS:", len(summ["nonpass"]))
    for x in summ["nonpass"][:40]:
        print("   ", x)
    print("problems:", len(problems))
    for p in problems[:40]:
        print("   ", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
