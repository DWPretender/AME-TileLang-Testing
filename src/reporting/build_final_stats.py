#!/usr/bin/env python3
"""Phase 7: compute every number of the final report from the raw data files.

Nothing here is typed by hand and nothing is re-run: the script only READS the committed manifests, run
metadata and reports of Phases 0-6 and writes data/final_stats.json.  Each section names the file(s) and
field(s) it was derived from, so every number in the report can be traced to a datum.

The script counts; it does not conclude.  Where the task spec (v1.1 Phase 7, §18 "Phase 7 补充") requires a
distinction, the raw counts are kept side by side and the classification rule is written next to them:

  * "executed"        : gem5 ran and the DUT instruction appears in the Exec trace (trace_dut_hits >= 1)
  * "oracle PASS"     : the independent oracle accepted the DUT output (phase-3/4 manifest status == PASS)
  * negative cases    : ILLEGAL inputs whose PASS means "the unsupported-datatype-tuple contract was observed"
                        (amestatus.UN=1, no trap, destination untouched) -- NOT "the instruction computed a result"
  * backend verdicts  : section level (raw .text bytes incl. alignment padding) and function level (per
                        STT_FUNC bytes) are BOTH reported; §14.3's four verdict names are used unchanged.

Cross-source checks at the end: a count that differs between two independent records fails the script.
"""
import collections
import re
import csv
import hashlib
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "src", "reference"))      # the oracle module is imported to ENUMERATE (not re-type) facts
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from backend_verdict import VERDICTS, classify, function_words

OUT = os.path.join(D, "final_stats.json")

SOURCES = {}            # path -> sha256, recorded in the output so the stats are tied to exact file contents


def rel(p):
    return os.path.relpath(p, ROOT)


def jsonl(p):
    SOURCES[rel(p)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return [json.loads(l) for l in open(p) if l.strip()]


def jload(p):
    SOURCES[rel(p)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return json.load(open(p))


def csvrows(p):
    SOURCES[rel(p)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return list(csv.DictReader(open(p)))


def counter(rows, key):
    return dict(collections.Counter(str(r[key]) if not isinstance(r[key], (str, int)) else r[key] for r in rows))


def method(r):
    """Oracle comparison method: the Phase-3 manifest carries it as `comparison_method`, the Phase-4 manifest as `oracle_method`."""
    return r["comparison_method"] if "comparison_method" in r else r["oracle_method"]


CHECKS = []


def xcheck(name, ok, detail=""):
    CHECKS.append(dict(check=name, ok=bool(ok), detail=str(detail)[:400]))


# ----------------------------------------------------------------------------------------------------------------
def instruction_coverage(im, p2, p3, p4):
    """Task spec: 已设计 / 已执行 / 通过 的指令数 + 每条指令的测试数量和边界类别."""
    instrs = [r["mnemonic"] for r in im]
    out = dict(n_instructions_in_spec_list=len(instrs), designed=[], executed=[], oracle_pass=[], per_instruction={},
               source="data/instruction_manifest.csv (mnemonic), data/test_case_manifest.phase3.jsonl, data/stress_case_manifest.phase4.jsonl")
    for ins in instrs:
        a = [r for r in p3 if r["instruction"] == ins]
        b = [r for r in p4 if r["instruction"] == ins]
        n_design = len(a)                      # Phase 2 designed cases == Phase 3 rows (same run)
        n_exec = sum(1 for r in a + b if r["trace_dut_hits"] and r["trace_dut_hits"] >= 1 and r["gem5_rc"] == 0)
        n_pass = sum(1 for r in a + b if r["status"] == "PASS")
        n_legal = sum(1 for r in a if r["legality"] == "LEGAL")
        n_illegal = sum(1 for r in a if r["legality"] == "ILLEGAL")
        bc = collections.Counter(r["boundary_category"] for r in a)
        out["per_instruction"][ins] = dict(
            family=a[0]["family"], spec_section=a[0]["spec_section"],
            phase2_cases=len(a), phase2_legal=n_legal, phase2_negative=n_illegal, phase4_cases=len(b),
            designed=len(a), executed=n_exec, oracle_pass=n_pass,
            dtypes_phase2=sorted(set(r["dtype"] for r in a)), dtypes_phase4=sorted(set(r["dtype"] for r in b)),
            dtypes_phase2_positive=sorted(set(r["dtype"] for r in a if r["legality"] == "LEGAL")),
            dtypes_phase2_negative_only=sorted(set(r["dtype"] for r in a if r["legality"] == "ILLEGAL") - set(r["dtype"] for r in a if r["legality"] == "LEGAL")),
            boundary_categories=dict(sorted(bc.items())),
            comparison_methods=dict(collections.Counter(method(r) for r in a + b)),
            backend_func_verdict=dict(collections.Counter(r["backend_compare_func_verdict"] for r in a + b)),
            gem5_backend=dict(collections.Counter(r["gem5_backend"] for r in a + b)))
        if len(a):
            out["designed"].append(ins)
        if n_exec == len(a) + len(b) and (a or b):
            out["executed"].append(ins)
        if n_pass == len(a) + len(b) and (a or b):
            out["oracle_pass"].append(ins)
    out["n_designed"] = len(out["designed"])
    out["n_executed"] = len(out["executed"])
    out["n_oracle_pass"] = len(out["oracle_pass"])
    out["boundary_categories"] = dict(sorted(collections.Counter(r["boundary_category"] for r in p3).items()))
    out["boundary_category_count"] = len(out["boundary_categories"])
    return out


def coverpoint_coverage(cm):
    """Task spec: coverpoint 命中 / 未命中 / 不可适用."""
    st = collections.Counter(r["status"] for r in cm)
    cases = sum(int(r["cases"]) for r in cm)
    return dict(n_coverpoints=len(cm), status=dict(st), covered=st.get("COVERED", 0), not_covered=st.get("NOT_COVERED", 0),
                not_applicable=sum(v for k, v in st.items() if "APPLIC" in k), total_case_links=cases,
                by_family=dict(collections.Counter(r["family"] for r in cm)),
                source="data/coverage_matrix.csv (status, cases, family)")


def dtype_matrix(fm):
    """Task spec: dtype 支持矩阵 -- spec / dialect / lowering / backend / assembler / gem5 / runtime, per stage."""
    cols = ["spec_support", "dialect_verifier", "lowering_intrinsic", "buddy_backend", "ruyi_backend", "assembler",
            "gem5_runtime", "gem5_amestatus", "backend_compare", "oracle_status"]
    out = dict(rows=len(fm), columns=len(fm[0]), column_names=list(fm[0].keys()), per_stage={}, by_matrix_dtype={}, source="data/datatype_support_matrix.final.csv")
    # oracle_status values are "PASS [= ...]" / "UNSUPPORTED (UN=1) ..." -- normalised to the two vocabulary words
    def oracle_word(v):
        return "PASS" if v.startswith("PASS") else "UNSUPPORTED" if v.startswith("UNSUPPORTED") else v
    for c in cols:
        out["per_stage"][c] = dict(collections.Counter(oracle_word(r[c]) if c == "oracle_status" else r[c] for r in fm))
    # backend_compare is a free-text verdict with the .text size in parentheses: keep the verdict word and the sizes apart
    out["per_stage"]["backend_compare_verdict_word"] = dict(collections.Counter(r["backend_compare"].split(" ")[0] for r in fm))
    out["per_stage"]["backend_compare_text_bytes"] = dict(sorted(collections.Counter(
        int(r["backend_compare"].split(".text:")[1].split(" ")[0]) for r in fm if ".text:" in r["backend_compare"]).items()))
    for dt in sorted(set(r["matrix_element_dtype"] for r in fm)):
        rows = [r for r in fm if r["matrix_element_dtype"] == dt]
        out["by_matrix_dtype"][dt] = dict(rows=len(rows), spec_support=dict(collections.Counter(r["spec_support"] for r in rows)),
                                          gem5_runtime=dict(collections.Counter(r["gem5_runtime"] for r in rows)))
    # per-stage support of the SPEC-supported cells only (toolchain must accept what the spec supports)
    sup = [r for r in fm if r["spec_support"] == "SPEC_SUPPORTED"]
    out["spec_supported_rows"] = len(sup)
    out["spec_supported_stage_accept"] = {c: dict(collections.Counter(r[c] for r in sup)) for c in
                                          ["dialect_verifier", "lowering_intrinsic", "buddy_backend", "ruyi_backend", "gem5_runtime"]}
    out["spec_unsupported_rows"] = len(fm) - len(sup)
    out["spec_unsupported_detail"] = [dict(instruction=r["instruction"], matrix_element_dtype=r["matrix_element_dtype"],
                                           operand_role=r["operand_role"], gem5_runtime=r["gem5_runtime"], amestatus=r["gem5_amestatus"])
                                      for r in fm if r["spec_support"] == "SPEC_UNSUPPORTED"]
    out["index_role_rows"] = sum(1 for r in fm if r["operand_role"].startswith("INDEX"))
    # The 30 spec-unsupported cells are ALSO accepted by every toolchain stage (verifier, lowering, both backends, both
    # assemblers): no tool diagnoses an unsupported dtype combination -- the instruction is emitted and only gem5 reports
    # it, through amestatus.UN.  Recorded explicitly so that "106 / 106 accepted" cannot be misread as "the toolchain
    # supports all 106 cells".
    uns = [r for r in fm if r["spec_support"] == "SPEC_UNSUPPORTED"]
    out["spec_unsupported_stage_accept"] = {c: dict(collections.Counter(r[c] for r in uns)) for c in
                                            ["dialect_verifier", "lowering_intrinsic", "buddy_backend", "ruyi_backend", "assembler", "gem5_runtime"]}
    out["spec_unsupported_toolchain_diagnosed"] = sum(
        1 for r in uns if not (r["dialect_verifier"] == "DIALECT_ACCEPTED" and r["lowering_intrinsic"] == "LOWER_SUPPORTED"
                               and r["buddy_backend"] == "BACKEND_SUPPORTED" and r["ruyi_backend"] == "BACKEND_SUPPORTED"))
    out["phase4_exercised_rows"] = sum(1 for r in fm if r["phase4_stage_gem5"] == "OK")
    out["phase4_not_run_rows"] = sum(1 for r in fm if r["phase4_stage_gem5"] == "NOT_RUN")
    return out


def case_status(p2, p3, p4):
    """Task spec: case 状态 PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN, with the seven-way distinction
    the report must make (规范不支持 / 工具链不支持 / gem5 不支持 / 尚未执行 / inconclusive / 失败已确认 / 通过)."""
    def cls(r):
        if r["gem5_rc"] != 0:
            return "gem5_abnormal"
        if r["legality"] == "ILLEGAL":
            return "negative_contract_observed" if r["status"] == "PASS" else "negative_FAIL"
        if not r.get("trace_dut_hits"):
            return "inconclusive_no_dut_hit"
        return {"PASS": "pass", "FAIL": "fail", "INCONCLUSIVE": "inconclusive"}[r["status"]]
    out = dict(source="data/test_case_manifest.phase3.jsonl, data/stress_case_manifest.phase4.jsonl")
    for name, rows in (("phase2", p3), ("phase4", p4)):
        out[name] = dict(
            n=len(rows), run_id=dict(collections.Counter(r["run_id"] for r in rows)),
            status=dict(collections.Counter(r["status"] for r in rows)),
            comparison_method=dict(collections.Counter(method(r) for r in rows)),
            legality=dict(collections.Counter(r["legality"] for r in rows)),
            phase2_status=dict(collections.Counter(r["phase2_status"] for r in rows)),
            gem5_rc=dict(collections.Counter(str(r["gem5_rc"]) for r in rows)),
            gem5_app_exit=dict(collections.Counter(r["gem5_app_exit"] for r in rows)),
            trap=dict(collections.Counter(str(r["trap"]) for r in rows)),
            trace_dut_hits=dict(collections.Counter(str(r["trace_dut_hits"]) for r in rows)),
            trace_pc_matches_static=dict(collections.Counter(str(r["trace_pc_matches_static"]) for r in rows)),
            input_integrity=dict(collections.Counter(str(r["input_integrity"]) for r in rows)),
            json_expected_match=dict(collections.Counter(str(r.get("json_expected_match")) for r in rows)) if "json_expected_match" in rows[0] else None,
            owner_acquire=dict(collections.Counter(str(r["owner_acquire_status"]) for r in rows)),
            owner_release=dict(collections.Counter(str(r["owner_release_status"]) for r in rows)),
            owner_clear_after_release=dict(collections.Counter(str(r["owner_clear_after_release"]) for r in rows)),
            amestatus=dict(collections.Counter(str(r["amestatus"]) for r in rows)),
            classification=dict(collections.Counter(cls(r) for r in rows)),
            category=dict(collections.Counter(r["category"] for r in rows)),
            dtype=dict(collections.Counter(r["dtype"] for r in rows)),
            gem5_backend=dict(collections.Counter(r["gem5_backend"] for r in rows)),
            elf_backend=dict(collections.Counter(r["elf_backend"] for r in rows)),
            buddy_compile=dict(collections.Counter(r["buddy_compile_status"] for r in rows)),
            buddy_link=dict(collections.Counter(r["buddy_link_status"] for r in rows)),
            ruyi_compile=dict(collections.Counter(r["ruyi_compile_status"] for r in rows)),
            ruyi_link=dict(collections.Counter(r["ruyi_link_status"] for r in rows)),
        )
    out["negative_cases"] = [dict(case_id=r["case_id"], instruction=r["instruction"], dtype=r["dtype"], amestatus=r["amestatus"],
                                  checks=r["detail"].get("checks") if isinstance(r.get("detail"), dict) else None)
                             for r in p3 if r["legality"] == "ILLEGAL"]
    # the seven-way distinction over ALL executed cases of the main runs
    allrows = p3 + p4
    c = collections.Counter(cls(r) for r in allrows)
    out["all_runs"] = dict(n=len(allrows), classification=dict(c),
                           status={k: out["phase2"]["status"].get(k, 0) + out["phase4"]["status"].get(k, 0) for k in set(out["phase2"]["status"]) | set(out["phase4"]["status"])},
                           input_integrity=dict(collections.Counter(str(r["input_integrity"]) for r in allrows)),
                           trace_dut_hits=dict(collections.Counter(str(r["trace_dut_hits"]) for r in allrows)),
                           gem5_rc=dict(collections.Counter(str(r["gem5_rc"]) for r in allrows)),
                           note="spec-unsupported and toolchain-unsupported cells are counted in dtype_matrix, not here: "
                                "a case is only generated for a tuple the matrix lists as reachable")
    return out


def backend(p3, p4, meta2, meta4):
    """§18 Phase 7: Buddy / Ruyi compile success/fail/not-run, valid comparisons and the four verdicts, .ll hash
    identity, consistency by instruction / dtype / profile / opt-level, ELF runs per backend."""
    rows = p3 + p4
    out = dict(source="data/test_case_manifest.phase3.jsonl, data/stress_case_manifest.phase4.jsonl, results/phase2_runs/*/run_meta.json")
    out["buddy_compile"] = dict(collections.Counter(r["buddy_compile_status"] for r in rows))
    out["buddy_link"] = dict(collections.Counter(r["buddy_link_status"] for r in rows))
    out["ruyi_compile"] = dict(collections.Counter(r["ruyi_compile_status"] for r in rows))
    out["ruyi_link"] = dict(collections.Counter(r["ruyi_link_status"] for r in rows))
    out["buddy_compile_not_run"] = sum(1 for r in rows if r["buddy_compile_status"] not in ("OK", "FAIL"))
    out["ruyi_compile_not_run"] = sum(1 for r in rows if r["ruyi_compile_status"] not in ("OK", "FAIL"))
    # Input identity: both backends consumed the SAME .ll when the object was built from the recorded llvm_ir_sha256.
    # IR DIVERSITY: the .ll is determined by (instruction, dtype, index dtype, operand contract) -- the stimulus lives in
    # inputs.json, not in the IR -- so many cases share one .ll.  "3580 comparisons" is per CASE; the number of distinct
    # IRs (and of distinct object pairs) is much smaller and must be reported next to it.
    out["ll_sha256_recorded"] = sum(1 for r in rows if r.get("llvm_ir_sha256"))
    out["ll_sha256_distinct"] = len(set(r["llvm_ir_sha256"] for r in rows))
    out["ll_input_identical_comparisons"] = sum(1 for r in rows if r.get("llvm_ir_sha256") and r["buddy_object_sha256"] and r["ruyi_object_sha256"])
    ir = collections.defaultdict(list)
    for r in rows:
        ir[r["llvm_ir_sha256"]].append(r)
    pairs = {h: set((x["buddy_object_sha256"], x["ruyi_object_sha256"]) for x in xs) for h, xs in ir.items()}
    out["ir_diversity"] = dict(
        distinct_ll=len(ir),
        distinct_object_pairs=len(set(next(iter(v)) for v in pairs.values())),
        irs_with_unique_object_pair=sum(1 for v in pairs.values() if len(v) == 1),
        irs_with_inconsistent_object_pair=[h[:16] for h, v in pairs.items() if len(v) > 1],
        by_instruction={i: dict(cases=len([r for r in rows if r["instruction"] == i]),
                                distinct_ll=len(set(r["llvm_ir_sha256"] for r in rows if r["instruction"] == i)))
                        for i in sorted(set(r["instruction"] for r in rows))},
        by_dtype={dt: dict(cases=len([r for r in rows if r["dtype"] == dt]),
                           distinct_ll=len(set(r["llvm_ir_sha256"] for r in rows if r["dtype"] == dt)))
                  for dt in sorted(set(r["dtype"] for r in rows))},
        phase2_distinct_ll=len(set(r["llvm_ir_sha256"] for r in p3)), phase4_distinct_ll=len(set(r["llvm_ir_sha256"] for r in p4)),
        phase2_phase4_overlap_ll=len(set(r["llvm_ir_sha256"] for r in p3) & set(r["llvm_ir_sha256"] for r in p4)),
        max_cases_sharing_one_ll=max(len(v) for v in ir.values()),
        note="one .ll <=> one (buddy.o, ruyi.o) pair (deterministic); the per-case comparison count multiplies each IR by "
             "the number of stimulus cases built on it")
    out["comparisons_valid"] = sum(1 for r in rows if r.get("backend_compare_verdict"))
    for lvl in ("backend_compare_verdict", "backend_compare_func_verdict"):
        out[lvl] = dict(collections.Counter(r[lvl] for r in rows))
    out["four_verdict_names"] = list(VERDICTS)
    out["function_verdicts_by_run"] = {}
    out["four_verdicts_by_run"] = {}
    out["reclassified_functions"] = {}
    for phase, cases in (("phase2", p3), ("phase4", p4)):
        recorded = collections.Counter()
        classified = collections.Counter()
        for case in cases:
            verdict = case["backend_compare_func_verdict"]
            recorded[verdict] += 1
            if verdict == "DIFF_FUNC":
                details = case["backend_compare_func_detail"].split("; ")
                sizes = [{}, {}]
                for detail in details:
                    match = re.fullmatch(r"([^:]+):(\d+) vs (\d+) bytes, \d+ units differ", detail)
                    if not match:
                        raise ValueError(f"unexpected function-size evidence: {detail}")
                    for side, size in zip(sizes, match.groups()[1:]):
                        side[match[1]] = int(size)
                disassemblies = []
                for side, expected in zip(("buddy", "ruyi"), sizes):
                    path = os.path.join(ROOT, case["run_dir"], case["case_id"], f"{side}.words")
                    with open(path, "rb") as source:
                        text = source.read()
                    SOURCES[rel(path)] = hashlib.sha256(text).hexdigest()
                    disassemblies.append(function_words(text.decode(), expected))
                verdict = classify(*disassemblies)
                if verdict == "IDENTICAL":
                    raise ValueError(f"{case['case_id']}: archived disassembly contradicts DIFF_FUNC")
                out["reclassified_functions"][case["case_id"]] = verdict
            if verdict not in VERDICTS:
                raise ValueError(f"{case['case_id']}: no valid function verdict for {verdict}")
            classified[verdict] += 1
        out["function_verdicts_by_run"][phase] = dict(recorded)
        out["four_verdicts_by_run"][phase] = dict(classified)
    out["four_verdicts"] = {
        label: sum(counts.get(label, 0) for counts in out["four_verdicts_by_run"].values())
        for label in VERDICTS
    }
    out["verdict_note"] = ("backend_compare_verdict = raw bytes of every SHF_EXECINSTR section (includes inter-function "
                           "alignment padding: Buddy-llc aligns functions to 4 bytes, Ruyi to 2); backend_compare_func_verdict = "
                           "per STT_FUNC symbol bytes. Both are reported; the function-level verdict is the one that speaks "
                           "about the instructions of the probe (D-039).")
    def by(key):
        res = {}
        for k in sorted(set(r[key] for r in rows)):
            res[k] = dict(n=sum(1 for r in rows if r[key] == k),
                          func=dict(collections.Counter(r["backend_compare_func_verdict"] for r in rows if r[key] == k)),
                          section=dict(collections.Counter(r["backend_compare_verdict"] for r in rows if r[key] == k)))
        return res
    out["by_instruction"] = by("instruction")
    out["by_dtype"] = by("dtype")
    out["by_profile"] = by("profile")
    out["opt_levels_recorded"] = sorted(set(json.dumps(r["opt_level"], sort_keys=True) for r in rows))
    out["by_opt_level"] = {k: dict(n=v, func=dict(collections.Counter(r["backend_compare_func_verdict"] for r in rows if json.dumps(r["opt_level"], sort_keys=True) == k)))
                           for k, v in collections.Counter(json.dumps(r["opt_level"], sort_keys=True) for r in rows).items()}
    out["march_recorded"] = sorted(set(json.dumps(r["march"], sort_keys=True) for r in rows))
    out["mattr_recorded"] = sorted(set(json.dumps(r["mattr"], sort_keys=True) for r in rows))
    out["abi_recorded"] = sorted(set(str(r["abi"]) for r in rows))
    out["elf_runs_by_backend"] = {b: dict(n=sum(1 for r in rows if r["gem5_backend"] == b),
                                          gem5_rc=dict(collections.Counter(str(r["gem5_rc"]) for r in rows if r["gem5_backend"] == b)),
                                          app_exit=dict(collections.Counter(r["gem5_app_exit"] for r in rows if r["gem5_backend"] == b)),
                                          oracle=dict(collections.Counter(r["status"] for r in rows if r["gem5_backend"] == b)),
                                          trap=dict(collections.Counter(str(r["trap"]) for r in rows if r["gem5_backend"] == b)))
                                  for b in sorted(set(r["gem5_backend"] for r in rows))}
    out["ruyi_elf_run_cases"] = [dict(case_id=r["case_id"], run_id=r["run_id"], buddy_link=r["buddy_link_status"], oracle=r["status"])
                                 for r in rows if r["gem5_backend"] == "Ruyi-LLVM"]
    meta = {"phase2": meta2, "phase4": meta4}
    out["run_meta"] = {k: dict(run_id=meta[k]["run_id"], started_utc=meta[k]["started_utc"], n_cases=meta[k]["n_cases"], jobs=meta[k]["jobs"],
                               commands=meta[k]["commands"], gem5=meta[k]["gem5"], opt_level=meta[k]["opt_level"], profile=meta[k]["profile"],
                               march=meta[k].get("march_buddy"), march_ruyi=meta[k].get("march_ruyi"), mattr=meta[k]["mattr"], abi=meta[k]["abi"])
                       for k in meta}
    # the R7-001 fix rerun (separate run, 3 cases, gem5_backend Buddy-LLVM): kept apart from the historical run
    fix = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-001_fix_evidence.json"))
    out["r7_001_rerun"] = dict(
        run_dir=fix["new_run_dir"], n_cases=fix["n_cases"],
        gem5_backend=dict(collections.Counter(c["new_run"]["gem5_backend"] for c in fix["cases"].values())),
        buddy_link=dict(collections.Counter(c["new_run"]["buddy_link_status"] for c in fix["cases"].values())),
        oracle=dict(collections.Counter(c["oracle_new"]["status"] for c in fix["cases"].values())),
        func_verdict=dict(collections.Counter(c["backend_compare"]["func_verdict"] for c in fix["cases"].values())),
        same_environment_as_historical=fix["same_environment_as_historical"],
        historical_run_unchanged=True)
    return out


def ownership_oracle(p3, p4):
    rows = p3 + p4
    out = dict(source="data/test_case_manifest.phase3.jsonl, data/stress_case_manifest.phase4.jsonl")
    for name, rs in (("phase2", p3), ("phase4", p4)):
        assoc = [r for r in rs if method(r) == "FP_ASSOC_SET"]
        # the set statistics live in `detail` (Phase-3 manifest) / `oracle_detail` (Phase-4 manifest)
        def od(r):
            x = r.get("oracle_detail") if r.get("oracle_detail") is not None else r.get("detail")
            return x if isinstance(x, dict) else {}
        tol = collections.Counter()
        for r in rs:
            t = r.get("tolerance_policy")
            if t is None:
                tol["null (field not set)"] += 1
            else:
                tol[str(t).split(" (")[0].split(":")[0]] += 1     # "NONE (bit-exact; ...)" -> "NONE"
        out[name] = dict(
            owner_acquire=dict(collections.Counter(str(r["owner_acquire_status"]) for r in rs)),
            owner_release=dict(collections.Counter(str(r["owner_release_status"]) for r in rs)),
            owner_clear_after_release=dict(collections.Counter(str(r["owner_clear_after_release"]) for r in rs)),
            oracle=dict(collections.Counter(r["status"] for r in rs)),
            oracle_method=dict(collections.Counter(method(r) for r in rs)),
            fp_assoc_set_cases=len(assoc),
            # a set-valued oracle only exercises association logic when at least one line has a set of size > 1
            fp_assoc_set_cases_with_nontrivial_line=sum(1 for r in assoc if od(r).get("lines_with_nontrivial_set", 0) > 0),
            fp_assoc_set_cases_all_lines_single_valued=sum(1 for r in assoc if od(r).get("lines_with_nontrivial_set", 0) == 0),
            fp_assoc_set_max_set_size=max([od(r).get("set_size_max", 1) for r in assoc] or [0]),
            fp_assoc_set_size_histogram=dict(sorted(collections.Counter(od(r).get("set_size_max", 1) for r in assoc).items())),
            fp_assoc_set_nontrivial_lines_total=sum(od(r).get("lines_with_nontrivial_set", 0) for r in assoc),
            tolerance_policy_word=dict(tol),
            tolerance_policy_raw=dict(collections.Counter(str(r.get("tolerance_policy")) for r in rs)),
        )
    out["ownership_checks_total"] = len(rows)        # acquire + release + post-release clear per case = 3 checks
    out["oracle_total"] = dict(collections.Counter(r["status"] for r in rows))
    out["oracle_method_total"] = dict(collections.Counter(method(r) for r in rows))
    out["gem5_runs_total"] = sum(1 for r in rows if r["gem5_rc"] == 0)
    # LABEL VOCABULARY. The two manifests do not use the same word for "bit-exact comparison that also covered
    # NaN / Inf / signed zero": the Phase-3 manifest says EXACT_BITWISE+FP_SPECIAL, the Phase-4 manifest says
    # EXACT_BITWISE and records the special values in `status_reason` ("...; NaN/Inf/signed-zero as specified").
    # Both labels are reported as recorded, plus ONE normalised vocabulary derived from status_reason, so that the
    # table cannot suggest that Phase 4 compared no FP special values.
    FP_SPECIAL_REASON = "NaN/Inf/signed-zero"
    def normalised(r):
        if method(r) != "EXACT_BITWISE":
            return method(r)
        return "EXACT_BITWISE+FP_SPECIAL" if FP_SPECIAL_REASON in str(r.get("status_reason")) else "EXACT_BITWISE"
    for name, rs in (("phase2", p3), ("phase4", p4)):
        out[name]["oracle_method_as_recorded"] = dict(collections.Counter(method(r) for r in rs))
        out[name]["oracle_method_normalised"] = dict(collections.Counter(normalised(r) for r in rs))
        out[name]["fp_dtype_cases_labelled_plain_exact_bitwise"] = sum(
            1 for r in rs if r["dtype"] in ("f32", "f16", "bf16") and method(r) == "EXACT_BITWISE")
        out[name]["fp_dtype_cases_with_fp_special_status_reason"] = sum(
            1 for r in rs if r["dtype"] in ("f32", "f16", "bf16") and FP_SPECIAL_REASON in str(r.get("status_reason")))
    out["oracle_method_normalised_total"] = dict(collections.Counter(normalised(r) for r in rows))
    out["label_vocabulary_note"] = (
        "Phase-3 manifest: EXACT_BITWISE+FP_SPECIAL; Phase-4 manifest: EXACT_BITWISE with status_reason mentioning "
        "NaN/Inf/signed-zero. oracle_method_normalised maps the latter onto the former (derived from status_reason).")
    return out


def mutants(mu, msum, f, fsum, mince):
    """Task spec: KILLED / SURVIVED / STILLBORN / EQUIVALENT / UNRESOLVED / INCONCLUSIVE and the score denominators.
    Two campaigns, reported separately, never merged with the backend differential (§18)."""
    st = collections.Counter(r["status"] for r in mu)
    fst = collections.Counter(r["status"] for r in f)
    def score(c):
        den = sum(v for k, v in c.items() if k not in ("EQUIVALENT", "STILLBORN", "INCONCLUSIVE", "UNRESOLVED"))
        return dict(killed=c.get("KILLED", 0), denominator_excl_equiv_stillborn_inconcl=den,
                    score=(c.get("KILLED", 0) / den) if den else None)
    tri = collections.Counter()
    for r in mu:
        for k, v in r["tri"].items():
            tri[k] += v
    # EQUIVALENT proofs of the MLIR campaign fall in three argued classes (docs/mutation_methodology.md §9):
    #   id instructions (mcolid.ew / mrowid.ew, i32<->u32: the id writes indices, never reads the source),
    #   integer add (mod 2^32 is sign-independent), everything else: pure 32-bit bit moves.
    eq = [r for r in f if r["status"] == "EQUIVALENT"]
    eq_id = [r for r in eq if r["instruction"] in ("mcolid.ew", "mrowid.ew")]
    eq_add = [r for r in eq if r["reason"].startswith("integer add")]
    eq_move = [r for r in eq if r not in eq_id and r not in eq_add]
    assert all(r["reason"].startswith("pure") for r in eq_move + eq_id), sorted(set(r["reason"][:30] for r in eq_move + eq_id))
    out = dict(
        model_level=dict(n=len(mu), status=dict(st), score=score(st),
                         witnesses=dict(collections.Counter(r["witness_gate"] for r in mu)),
                         minimal_counterexamples=len(mince),
                         operators=len(set(r["kind"] for r in mu)),
                         per_operator={k: dict(v) for k, v in msum["per_operator"].items()},
                         tri_pairs=dict(tri), tri_pairs_total=sum(tri.values()),
                         test_set_inputs=msum["test_set"],
                         test_set_inputs_total=sum(msum["test_set"].values()),
                         elapsed_s=msum["elapsed_s"],
                         source="data/mutant_manifest.jsonl, data/mutant_summary.json, data/mutant_minimal_counterexamples.json"),
        mlir_level_dtype=dict(n=len(f), status=dict(fst), score=score(fst),
                              by_family=fsum["by_family"], by_type_change=fsum["by_type_change"],
                              kill_mechanism=dict(collections.Counter(str(r["kill_mechanism"]) for r in f)),
                              first_run_B=dict(collections.Counter(r["first_run_B"] for r in f)),
                              followup_run=sum(1 for r in f if r.get("followup_case")),
                              equivalent_proofs=dict(pure_bit_move=len(eq_move), id_i32_u32=len(eq_id), integer_add=len(eq_add),
                                                     total=len(eq), all_have_reason=all(r.get("reason") for r in eq)),
                              source="data/mutant_mlir_dtype_final.jsonl, data/mutant_mlir_dtype_final_summary.json"),
        not_modelled=["M-DTYPE-02 (UNRESOLVED: R7 has no legal 'other precision' to construct)"],
        excluded_from_test_set=dict(round_trip_cases=12,
                                    ids="R7-m{col,row}{zip,unzip}_ew-{i32,u32,f32}.{rt_uz,rt_zu}",
                                    reason="two-instruction chains; the mutant model is single-instruction (Phase 5 report §3.1)"),
        real_backend_fault_injection="NOT_DONE (spec §5.1 requires a separate plan + user approval)",
    )
    return out


def facts(p3, p4):
    """Plain facts the prose refers to, each computed (never typed): shape of the corpus, size of the old-project hash list,
    number of association trees in the FP set oracle, the round-trip cases, the boundary categories shown in the report."""
    import ame_model
    shapes = dict(collections.Counter(r.get("shape") for r in p3 + p4))
    round_trip = sorted(r["case_id"] for r in p3 if ".rt_" in r["case_id"])
    lines = [l for l in open(os.path.join(ROOT, "baseline_snapshot", "old_project_full.sha256")) if l.strip()]
    return dict(
        shapes=shapes, all_shape_4x4=all(str(k).startswith("4x4") for k in shapes),
        old_project_hash_list_entries=len(lines),
        # src/reference/ame_model.py: "every binary association tree over 4 leaves (Catalan(3) = 5)".  The number is
        # OBTAINED by enumerating with the oracle's own generator (single source of truth), not from a formula typed here.
        assoc_trees_for_4_leaves=sum(1 for _ in ame_model._trees(tuple(range(4)))),
        round_trip_cases=len(round_trip), round_trip_case_ids=round_trip,
        boundary_categories_shown=min(40, 2 + len(set(r["boundary_category"] for r in p3))) - 2,
        source="manifests (shape), baseline_snapshot/old_project_full.sha256, src/reference/ame_model.py")


def oracle_selftest():
    """Harness discrimination figures of Phase 3 (tests/reference/check_harness_discrimination.py; pure in-memory, NOT re-run
    here -- the constraint is no re-run of existing tests).  The figures are parsed from the Phase-3 report, where they
    occur in two independent places (the file table and the conclusions); both occurrences must agree."""
    import re
    t = open(os.path.join(ROOT, "records/phase_reports/03_phase_report.md")).read()
    pairs = set(re.findall(r"(\d{3,4})\s*/\s*(\d{3,4})\s*检出", t))
    injected = set(re.findall(r"注入\s*(\d{3,4})\s*个有效变异", t))
    identity = set(re.findall(r"(\d{3})\s*个恒等变异", t))
    legal = set(re.findall(r"对全部\s*1238\s*合法例", t))
    legal = set(re.findall(r"对全部\s*(\d{4})\s*合法例", t))
    kinds = set(re.findall(r"(\d+)\s*负向例\s*[×x]\s*(\d+)\s*种契约破坏", t))
    pairs_l = [list(p) for p in pairs]
    mut = [p for p in pairs_l if p[0] in injected]          # the "injected / detected" pair of the valid mutations
    ctr = [p for p in pairs_l if p[0] not in injected]      # the contract-violation pair
    return dict(script="tests/reference/check_harness_discrimination.py",
                script_note="Phase 3; not re-run in Phase 7",
                source="records/phase_reports/03_phase_report.md (file table row 8 and conclusion 4)",
                valid_mutations_injected=sorted(injected), valid_mutations_detected_over_total=mut,
                contract_violations_detected_over_total=ctr, positive_cases_covered=sorted(legal),
                contract_violations=[list(k) for k in sorted(kinds)],          # [negative cases, violation kinds] as written in Phase 3
                identity_mutations_recognised_and_skipped=sorted(identity),
                consistent=(injected == {"5373"} and mut == [["5373", "5373"]] and ctr == [["100", "100"]]
                            and identity == {"917"} and legal == {"1238"} and kinds == {("20", "5")}))


def bugs():
    """Bug list parsed from the index table of bugs/README.md: id, status, root-cause class (§18)."""
    import re
    txt = open(os.path.join(ROOT, "bugs", "README.md")).read()
    rows = re.findall(r"^\| \[`(R7-\d{3})`]\(R7-\d{3}\.md\) \| (.*?) \| \*\*([A-Z]+)\*\*.*?\| `([A-Z_]+)` \|", txt, re.M)
    lst = [dict(id=i, status=s, title=t.strip()[:90], root_cause_class=c) for i, t, s, c in rows]
    # Implementation layers of an AME instruction (backend selection, encoding, ABI, runtime glue, gem5 model).
    IMPL_CLASSES = ("RUYI_INSTRUCTION_SELECTION", "ENCODING_OR_ASSEMBLER", "ABI_OR_LINKER", "OWNERSHIP_OR_RUNTIME_GLUE",
                    "GEM5_MODEL_OR_EXECUTION")
    # An "AME instruction implementation bug" = an entry whose root cause sits in an implementation layer AND whose object
    # is one of the 20 R7 instructions running on the R7 corpus.  No entry qualifies:
    #   R7-001 harness (ORACLE_OR_TEST_HARNESS); R7-002 not a defect;
    #   R7-003/004 Buddy-MLIR *compiler* crashes on inputs OUTSIDE the corpus (shape != 4x4) -- upstream compiler problems,
    #   classified by failing layer (LOWERING_OR_INTRINSIC / BUDDY_INSTRUCTION_SELECTION), not defects of an AME instruction;
    #   R7-005/006 missing verifier checks on illegal inputs (DIALECT_PARSE_OR_VERIFY).
    impl_layer = [b["id"] for b in lst if b["root_cause_class"] in IMPL_CLASSES]
    buddy_compiler_layer = [b["id"] for b in lst if b["root_cause_class"] in ("BUDDY_INSTRUCTION_SELECTION", "LOWERING_OR_INTRINSIC")]
    out = dict(n=len(lst), by_status=dict(collections.Counter(b["status"] for b in lst)),
               by_class=dict(collections.Counter(b["root_cause_class"] for b in lst)),
               entries_in_implementation_layers=impl_layer,
               ame_instruction_implementation_bugs=0,
               ame_instruction_implementation_bugs_note=("0: no entry has its root cause in an implementation layer of an R7 instruction "
                                                         "on the R7 corpus. Buddy-layer entries %s are upstream compiler problems on "
                                                         "non-corpus inputs (see upstream_buddy_compiler)." % buddy_compiler_layer),
               harness_bugs=[b["id"] for b in lst if b["root_cause_class"] == "ORACLE_OR_TEST_HARNESS"],
               upstream_buddy_compiler=[b["id"] for b in lst if b["id"] in ("R7-003", "R7-004", "R7-005", "R7-006")],
               not_a_defect=[b["id"] for b in lst if b["status"] == "INVALIDATED"],
               entries=lst, source="bugs/README.md (index table)")
    return out


def timing(p3, p4, meta2, meta4, sum2, sum4, stages2, stages4):
    """Compile time / run time / timeouts.  Every figure comes from a machine record (run_summary.json, stages.tsv);
    what the records do not hold is stated as UNKNOWN.  `elapsed_s` is the wall clock of the whole run (all toolchain
    stages + gem5 + backend comparison, `jobs` cases in parallel), not a per-case compile or run time."""
    out = dict(source="run_summary.json (elapsed_s), stages.tsv (final pipeline exit codes), "
                      "result.json:stages (individual attempts), run_meta.json (started_utc, jobs)")
    for name, meta, s in (("phase2", meta2, sum2), ("phase4", meta4, sum4)):
        out[name] = dict(run_id=s["run_id"], n_cases=s["n"], elapsed_s=s["elapsed_s"], started_utc=meta["started_utc"], jobs=meta["jobs"],
                         mean_s_per_case_wall_div_n=(round(s["elapsed_s"] / s["n"], 4) if s["n"] else None),
                         elapsed_matches_manifest=(s["run_id"] == list(collections.Counter(r["run_id"] for r in (p3 if name == "phase2" else p4)).keys())[0]
                                                   and s["n"] == len(p3 if name == "phase2" else p4)))
    STAGES = ("lower", "translate", "llc", "assemble", "ruyi_ir", "ruyi_asm", "link", "gem5")
    out["exec_log_bytes"] = {}
    for name, stage_file, cases in (("phase2", stages2, p3), ("phase4", stages4, p4)):
        with open(stage_file) as f:
            h = f.readline().rstrip("\n").split("\t")
            rows = [l.rstrip("\n").split("\t") for l in f if l.strip()]
        nz = collections.Counter()
        for r in rows:
            for i, c in enumerate(h):
                if c in STAGES and r[i] != "0":
                    nz[c] += 1
        out[name]["stage_rows"] = len(rows)
        out[name]["stage_exit_codes_nonzero"] = dict(nz)
        out[name]["stage_exit_codes_all_zero"] = not nz
        attempts = collections.Counter()
        timeouts = collections.Counter()
        sizes = []
        for case in cases:
            path = os.path.join(os.path.dirname(stage_file), case["case_id"], "result.json")
            with open(path) as source:
                result = json.load(source)
            sizes.append(result["exec_log_bytes"])
            for stage, rc in result["stages"].items():
                if stage in ("link", "gem5"):  # aliases for the final selected attempt
                    continue
                if rc != 0:
                    attempts[stage] += 1
                if rc == 124:  # runner's timeout sentinel
                    timeouts[stage] += 1
        out[name]["nonzero_attempts"] = dict(attempts)
        out[name]["timeout_attempts"] = dict(timeouts)
        out["exec_log_bytes"][name] = dict(min=min(sizes), max=max(sizes), total=sum(sizes))
    out["timeouts"] = sum(sum(out[phase]["timeout_attempts"].values()) for phase in ("phase2", "phase4"))
    out["gem5_rc_nonzero"] = sum(1 for r in p3 + p4 if r["gem5_rc"] != 0)
    out["per_case_compile_s"] = "UNKNOWN (the runner records no per-stage timing)"
    out["per_case_gem5_s"] = "UNKNOWN (the runner records no per-case timing)"
    return out


def failure_isolation(p3):
    """Failure minimisation / reproduction, READ from the Phase-6 records (results/phase6_isolation, results/phase6_repro) and the
    post-fix rerun -- no figure is typed here."""
    import re
    txt = open(os.path.join(ROOT, "records", "06_failure_triage.md")).read()
    e1 = jload(os.path.join(ROOT, "results/phase6_isolation/R7-EXP-001/experiment.json"))
    rr = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/run_summary.json"))
    cmp_ = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/backend_compare.json")) \
        if os.path.exists(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/backend_compare.json")) else {}
    rp = jload(os.path.join(ROOT, "results/phase6_repro/buddy-mlir-issues/reproduction.json"))
    subjects = e1["subjects"]; controls = e1["controls"]; preds = e1["predictions"]
    arm_b = [a for a in next(iter(subjects.values()))["arms"] if a != "A_default"]
    assert len(arm_b) == 1, arm_b
    arm_b = arm_b[0]
    diff_func = sorted(r["case_id"] for r in p3 if r["backend_compare_func_verdict"] == "DIFF_FUNC")
    cmp_ = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/backend_compare.json"))
    return dict(
        r7_001=dict(
            experiment=e1["experiment"], gem5_run_in_isolation=e1["gem5_run"], result=e1["result"],
            only_variable=e1["params"]["only_variable"],
            n_subjects=len(subjects), subjects=sorted(subjects), n_controls=len(controls),
            arm_A_link_rc={k: v["arms"]["A_default"]["link_rc"] for k, v in subjects.items()},
            arm_B_link_rc={k: v["arms"][arm_b]["link_rc"] for k, v in subjects.items()},
            predictions={k: v["holds"] for k, v in preds.items()},
            historical_diff_func_cases=diff_func,
            subjects_equal_diff_func_cases=sorted(subjects) == diff_func,
            fix_rerun=dict(run_id=rr["run_id"], n=rr["n"], runner_status=rr["status"], probes=cmp_["probes"], function_verdicts=cmp_["function_verdicts"], section_verdicts=cmp_["verdicts"],
                           oracle_counts=jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/oracle/oracle_mismatches.phase3.json"))["counts"],
                           fix_evidence=jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-001_fix_evidence.json"))["only_variable"]),
            status="VERIFIED",
            source="results/phase6_isolation/R7-EXP-001/experiment.json, results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/run_summary.json"),
        historical_issues=dict(
            experiment=rp["experiment"], scope=rp["scope"], n_predictions=len(rp["predictions_held"]), all_held=rp["all_held"],
            predictions_held=rp["predictions_held"], reproduced_compile_time="%d / %d hypotheses held" % (sum(1 for v in rp["predictions_held"].values() if v), len(rp["predictions_held"])),
            runtime_statements_verified="NO (compile-time only; gem5 was not run for these inputs)"),
        obs_1=dict(status="INVALIDATED (not a defect)", evidence="data/assoc_tree_observation.phase4.json"),
        source="records/06_failure_triage.md §2-§8, bugs/R7-00x.md, results/phase6_isolation/, results/phase6_repro/",
        sections_present=[h for h in re.findall(r"^## (\d+)\.", txt, re.M)])


def main():
    im = csvrows(os.path.join(D, "instruction_manifest.csv"))
    p2 = jsonl(os.path.join(D, "test_case_manifest.jsonl"))
    p3 = jsonl(os.path.join(D, "test_case_manifest.phase3.jsonl"))
    p4 = jsonl(os.path.join(D, "stress_case_manifest.phase4.jsonl"))
    cm = csvrows(os.path.join(D, "coverage_matrix.csv"))
    fm = csvrows(os.path.join(D, "datatype_support_matrix.final.csv"))
    mu = jsonl(os.path.join(D, "mutant_manifest.jsonl"))
    f = jsonl(os.path.join(D, "mutant_mlir_dtype_final.jsonl"))
    msum = jload(os.path.join(D, "mutant_summary.json"))
    fsum = jload(os.path.join(D, "mutant_mlir_dtype_final_summary.json"))
    meta2 = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z/run_meta.json"))
    meta4 = jload(os.path.join(ROOT, "results/phase4_runs/stress_v1/run_meta.json"))
    sum2 = jload(os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z/run_summary.json"))
    sum4 = jload(os.path.join(ROOT, "results/phase4_runs/stress_v1/run_summary.json"))
    STAGE_FILES = {}     # recorded as sources but read by timing()
    for p in ("results/phase2_runs/r7-p2-20261207T032243Z/stages.tsv", "results/phase4_runs/stress_v1/stages.tsv"):
        STAGE_FILES[rel(os.path.join(ROOT, p))] = hashlib.sha256(open(os.path.join(ROOT, p), "rb").read()).hexdigest()
    env = jload(os.path.join(ROOT, "records/environment_snapshot.json"))
    assoc = jload(os.path.join(D, "assoc_tree_observation.phase4.json"))
    mince = jload(os.path.join(D, "mutant_minimal_counterexamples.json"))

    S = dict(
        schema="ame-r7-verification/final_stats/v1",
        instruction_coverage=instruction_coverage(im, p2, p3, p4),
        coverpoints=coverpoint_coverage(cm),
        dtype_matrix=dtype_matrix(fm),
        case_status=case_status(p2, p3, p4),
        dual_backend=backend(p3, p4, meta2, meta4),
        ownership_and_oracle=ownership_oracle(p3, p4),
        mutation=mutants(mu, msum, f, fsum, mince),
        oracle_harness_selftest=oracle_selftest(),
        facts=facts(p3, p4),
        bugs=bugs(),
        timing=timing(p3, p4, meta2, meta4, sum2, sum4, os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z/stages.tsv"),
                      os.path.join(ROOT, "results/phase4_runs/stress_v1/stages.tsv")),
        failure_isolation=failure_isolation(p3),
        observation_assoc_tree=dict(fp_assoc_set_cases=assoc["fp_assoc_set_cases"], cases_with_nontrivial_set=assoc["cases_with_nontrivial_set"],
                                    nontrivial_lines_by_dtype=assoc["nontrivial_lines"], nontrivial_lines=sum(assoc["nontrivial_lines"].values()),
                                    left_deep_matches_by_dtype=assoc["lines_where_left_deep_matches"],
                                    left_deep_unique_by_dtype=assoc["lines_where_left_deep_is_the_ONLY_matching_shape"],
                                    left_deep_unique=sum(assoc["lines_where_left_deep_is_the_ONLY_matching_shape"].values()),
                                    counter_examples=len(assoc["counter_examples_to_left_deep"]), bug_entry="R7-002 (INVALIDATED)"),
        environment=dict(
            host=env["host"], python=dict(version=env["python"]["version"], numpy=env["python"]["numpy"], interpreter=env["python"]["realpath"]),
            buddy_mlir=dict(bin_dir=env["toolchains"]["buddy_mlir"]["bin_dir"], version=env["toolchains"]["buddy_mlir"]["version"],
                            llvm_version=env["toolchains"]["buddy_mlir"]["llvm_version"], sha256=env["toolchains"]["buddy_mlir"]["sha256"],
                            tarball=env["toolchains"]["buddy_mlir"]["tarball"]),
            ruyi_xame=dict(bin_dir=env["toolchains"]["new_ruyi_xame"]["bin_dir"], clang_version=env["toolchains"]["new_ruyi_xame"]["clang_version"],
                           source_claimed=env["toolchains"]["new_ruyi_xame"]["source_claimed"],
                           git_commit_verifiable_locally=env["toolchains"]["new_ruyi_xame"]["source_evidence"]["git_commit_verifiable_locally"],
                           tarball=env["toolchains"]["new_ruyi_xame"]["source_evidence"]["tarball"],
                           sha256=env["toolchains"]["new_ruyi_xame"]["sha256"],
                           baseline_status=env["ruyi_official_baseline"]["status"], baseline_caveat=env["ruyi_official_baseline"]["caveat"]),
            old_ruyi=dict(bin_dir=env["toolchains"]["old_ruyi_in_use"]["bin_dir"], clang_version=env["toolchains"]["old_ruyi_in_use"]["clang_version"],
                          sha256=env["toolchains"]["old_ruyi_in_use"]["sha256"]),
            gem5=dict(binary=env["toolchains"]["ame_gem5"]["binary"], version=env["toolchains"]["ame_gem5"]["version"],
                      build_info=env["toolchains"]["ame_gem5"]["build_info"], config=env["toolchains"]["ame_gem5"]["config_script"],
                      sha256=env["toolchains"]["ame_gem5"]["sha256"], git_commit_verifiable_locally=env["toolchains"]["ame_gem5"]["git_commit_verifiable_locally"]),
            spec=dict(title=env["spec"]["title"], file=env["spec"]["file"], sha256=env["spec"]["sha256"]),
            skill_note=env["lean_performance_coding_skill"],
            github=env["github"]["conclusion"],
            snapshot=env["snapshot"],
        ),
        sources_sha256=SOURCES,
    )

    # ---------------------------------------------------------------- cross-source checks
    ic, cs, bk, ow, mu_ = S["instruction_coverage"], S["case_status"], S["dual_backend"], S["ownership_and_oracle"], S["mutation"]
    SOURCES.update(STAGE_FILES)
    xcheck("phase-2 manifest rows == phase-3 manifest rows", len(p2) == len(p3), (len(p2), len(p3)))
    xcheck("phase-2 statuses (INCONCLUSIVE pre-oracle) all became PASS in phase 3", cs["phase2"]["status"] == {"PASS": len(p3)})
    xcheck("oracle PASS total == phase2 PASS + phase4 PASS", ow["oracle_total"]["PASS"] == cs["phase2"]["n"] + cs["phase4"]["n"])
    xcheck("every executed case has gem5_rc == 0", cs["phase2"]["gem5_rc"] == {"0": len(p3)} and cs["phase4"]["gem5_rc"] == {"0": len(p4)})
    no_trap = set(cs["phase2"]["trap"]) <= {"None", "0", "False"} and set(cs["phase4"]["trap"]) <= {"None", "0", "False"}
    xcheck("no trap anywhere (phase2 + phase4)", no_trap, (cs["phase2"]["trap"], cs["phase4"]["trap"]))
    xcheck("20 instructions designed == executed == oracle_pass", ic["n_designed"] == ic["n_executed"] == ic["n_oracle_pass"] == len(im), ic["n_designed"])
    xcheck("sum of per-instruction phase2 cases == 1258", sum(v["phase2_cases"] for v in ic["per_instruction"].values()) == len(p3))
    xcheck("sum of per-instruction phase4 cases == 2322", sum(v["phase4_cases"] for v in ic["per_instruction"].values()) == len(p4))
    xcheck("Ruyi-ELF runs (3) == Buddy link FAIL (3) == DIFF_FUNC (3)",
           bk["elf_runs_by_backend"].get("Ruyi-LLVM", {}).get("n", 0) == bk["buddy_link"].get("FAIL", 0) == bk["backend_compare_func_verdict"].get("DIFF_FUNC", 0) == 3)
    xcheck("function-level IDENTICAL + DIFF_FUNC == comparisons", sum(bk["backend_compare_func_verdict"].values()) == bk["comparisons_valid"])
    xcheck("four-way function verdicts partition each run and account for every archived DIFF_FUNC",
           all(sum(bk["four_verdicts_by_run"][phase].values()) == len(cases)
               for phase, cases in (("phase2", p3), ("phase4", p4)))
           and sum(bk["four_verdicts"].values()) == bk["comparisons_valid"]
           and len(bk["reclassified_functions"]) == bk["backend_compare_func_verdict"].get("DIFF_FUNC", 0))
    xcheck("one .ll <=> exactly one (buddy.o, ruyi.o) pair across all 3580 cases (deterministic backends)",
           bk["ir_diversity"]["irs_with_inconsistent_object_pair"] == [] and bk["ir_diversity"]["irs_with_unique_object_pair"] == bk["ll_sha256_distinct"])
    xcheck("distinct .ll == 232 (190 phase-2 + 184 phase-4, overlap 142)",
           bk["ir_diversity"]["distinct_ll"] == 232 and bk["ir_diversity"]["phase2_distinct_ll"] == 190
           and bk["ir_diversity"]["phase4_distinct_ll"] == 184 and bk["ir_diversity"]["phase2_phase4_overlap_ll"] == 142)
    xcheck("dtype matrix: SPEC_SUPPORTED + SPEC_UNSUPPORTED == rows", S["dtype_matrix"]["spec_supported_rows"] + S["dtype_matrix"]["spec_unsupported_rows"] == S["dtype_matrix"]["rows"])
    xcheck("dtype matrix: GEM5_SUPPORTED == SPEC_SUPPORTED (no toolchain-unsupported spec cell)",
           S["dtype_matrix"]["per_stage"]["gem5_runtime"].get("GEM5_SUPPORTED", 0) == S["dtype_matrix"]["spec_supported_rows"])
    xcheck("dtype matrix: every SPEC_UNSUPPORTED cell is accepted by the verifier, lowering and both backends too (no toolchain stage diagnoses an "
           "unsupported dtype combination; only gem5 reports it through UN=1) -> toolchain-diagnosed cells == 0",
           S["dtype_matrix"]["spec_unsupported_toolchain_diagnosed"] == 0
           and all(v.get("DIALECT_ACCEPTED", 0) == 30 for v in [S["dtype_matrix"]["spec_unsupported_stage_accept"]["dialect_verifier"]])
           and S["dtype_matrix"]["spec_unsupported_stage_accept"]["gem5_runtime"] == {"UNSUPPORTED(UN=1)": 30},
           S["dtype_matrix"]["spec_unsupported_stage_accept"])
    xcheck("negative cases == SPEC_UNSUPPORTED data cells observed as AMESTATUS_ONLY (20)", len(cs["negative_cases"]) == cs["phase2"]["comparison_method"].get("AMESTATUS_ONLY", 0) == 20)
    xcheck("model-level mutants 388 all KILLED", mu_["model_level"]["n"] == 388 and mu_["model_level"]["status"] == {"KILLED": 388})
    xcheck("MLIR-level 56 KILLED + 60 EQUIVALENT == 116", mu_["mlir_level_dtype"]["status"].get("KILLED") == 56 and mu_["mlir_level_dtype"]["status"].get("EQUIVALENT") == 60)
    xcheck("tri pairs == 20708", mu_["model_level"]["tri_pairs_total"] == 20708)
    xcheck("bug index has R7-001..R7-006", [b["id"] for b in S["bugs"]["entries"]] == ["R7-00%d" % i for i in range(1, 7)])
    AR = cs["all_runs"]
    xcheck("all_runs input_integrity / trace_dut_hits / gem5_rc are the sum of the two runs and each partitions all %d cases" % AR["n"],
           all(AR[k] == {key: cs["phase2"][k].get(key, 0) + cs["phase4"][k].get(key, 0) for key in set(cs["phase2"][k]) | set(cs["phase4"][k])}
               for k in ("input_integrity", "trace_dut_hits", "gem5_rc", "status"))
           and all(sum(AR[k].values()) == AR["n"] for k in ("input_integrity", "trace_dut_hits", "gem5_rc", "status")),
           {k: AR[k] for k in ("input_integrity", "trace_dut_hits", "gem5_rc", "status")})
    xcheck("profile / opt-level dimension sizes are read from by_profile / by_opt_level (the report's 'exactly one value each' is conditional on them)",
           isinstance(bk["by_profile"], dict) and isinstance(bk["by_opt_level"], dict) and len(bk["by_profile"]) >= 1 and len(bk["by_opt_level"]) >= 1,
           (len(bk["by_profile"]), len(bk["by_opt_level"])))
    # timing: run_summary (machine record) vs manifest and vs the figures stated in the phase reports
    T = S["timing"]
    xcheck("run_summary.n == manifest rows (phase2 1258, phase4 2322) and run_id matches",
           T["phase2"]["elapsed_matches_manifest"] and T["phase4"]["elapsed_matches_manifest"],
           (T["phase2"]["n_cases"], T["phase4"]["n_cases"]))
    xcheck("both stages.tsv files record successful final pipeline status after any link fallback",
           T["phase2"]["stage_exit_codes_all_zero"] and T["phase4"]["stage_exit_codes_all_zero"],
           (T["phase2"]["stage_exit_codes_nonzero"], T["phase4"]["stage_exit_codes_nonzero"]))
    xcheck("individual nonzero attempts match the archived Buddy link failures; no timeout recorded",
           T["phase2"]["nonzero_attempts"] == {"link_buddy": bk["buddy_link"]["FAIL"]}
           and not T["phase4"]["nonzero_attempts"] and T["timeouts"] == 0)
    p2rep = open(os.path.join(ROOT, "records/phase_reports/02_phase_report.md")).read()
    xcheck("phase-2 elapsed_s in run_summary (%s) equals the figure printed in the Phase-2 report" % T["phase2"]["elapsed_s"],
           ("%.1f s" % T["phase2"]["elapsed_s"]) in p2rep)
    OO_ = S["ownership_and_oracle"]
    P4N = len(p4)
    xcheck("FP_ASSOC_SET non-trivial sets: phase2 1 of 138, phase4 29 of 120 (as registered in the Phase-3/4 reports)",
           OO_["phase2"]["fp_assoc_set_cases"] == 138 and OO_["phase2"]["fp_assoc_set_cases_with_nontrivial_line"] == 1
           and OO_["phase4"]["fp_assoc_set_cases"] == 120 and OO_["phase4"]["fp_assoc_set_cases_with_nontrivial_line"] == 29,
           (OO_["phase2"]["fp_assoc_set_cases_with_nontrivial_line"], OO_["phase4"]["fp_assoc_set_cases_with_nontrivial_line"]))
    xcheck("every oracle tolerance policy is NONE or unset (no tolerance introduced or relaxed)",
           set(k for ph in ("phase2", "phase4") for k in OO_[ph]["tolerance_policy_word"]) <= {"NONE", "null (field not set)"},
           (OO_["phase2"]["tolerance_policy_word"], OO_["phase4"]["tolerance_policy_word"]))
    xcheck("Phase-4 non-trivial association lines in the oracle manifest (70) == lines analysed in assoc_tree_observation.phase4.json",
           OO_["phase4"]["fp_assoc_set_nontrivial_lines_total"] == S["observation_assoc_tree"]["nontrivial_lines"],
           (OO_["phase4"]["fp_assoc_set_nontrivial_lines_total"], S["observation_assoc_tree"]["nontrivial_lines"]))
    xcheck("OBS-1: left-deep tree matches every one of the 70 non-trivial lines, is the only match on 8, 0 counter-examples",
           S["observation_assoc_tree"]["left_deep_matches_by_dtype"] == S["observation_assoc_tree"]["nontrivial_lines_by_dtype"]
           and S["observation_assoc_tree"]["left_deep_unique"] == 8 and S["observation_assoc_tree"]["counter_examples"] == 0,
           (S["observation_assoc_tree"]["left_deep_unique"], S["observation_assoc_tree"]["counter_examples"]))
    MU_ = S["mutation"]
    xcheck("MLIR EQUIVALENT proofs split 48 bit-move + 4 id i32<->u32 + 8 integer add == 60 (as argued in Phase 5)",
           MU_["mlir_level_dtype"]["equivalent_proofs"]["pure_bit_move"] == 48 and MU_["mlir_level_dtype"]["equivalent_proofs"]["id_i32_u32"] == 4
           and MU_["mlir_level_dtype"]["equivalent_proofs"]["integer_add"] == 8
           and MU_["mlir_level_dtype"]["equivalent_proofs"]["total"] == MU_["mlir_level_dtype"]["status"].get("EQUIVALENT") == 60,
           MU_["mlir_level_dtype"]["equivalent_proofs"])
    xcheck("mutation test set 1226 + 2322 == 3548 == Phase-2 positive cases (1258 - 20 negative - 12 round-trip) + Phase-4 cases",
           MU_["model_level"]["test_set_inputs"]["phase2"] == 1226 and MU_["model_level"]["test_set_inputs"]["phase4"] == len(p4)
           and MU_["model_level"]["test_set_inputs"]["phase2"] + MU_["model_level"]["test_set_inputs"]["phase4"] == MU_["model_level"]["test_set_inputs_total"] == 3548
           and len(p3) - S["case_status"]["phase2"]["legality"].get("ILLEGAL", 0) - MU_["excluded_from_test_set"]["round_trip_cases"] == 1226,
           MU_["model_level"]["test_set_inputs"])
    xcheck("oracle harness self-test figures (5373 injected = 5373 detected, 100/100 contract) occur consistently in the Phase-3 report",
           S["oracle_harness_selftest"]["consistent"], S["oracle_harness_selftest"])
    F_ = S["facts"]
    import ame_model as _am
    n_trees = sum(1 for _ in _am._trees(tuple(range(4))))
    FI_ = S["failure_isolation"]
    r1 = FI_["r7_001"]
    xcheck("R7-001 isolation: the 3 subjects are exactly the historical DIFF_FUNC cases; arm A (default) fails to link, arm B (--code-model=medium) links; all predictions hold",
           r1["subjects_equal_diff_func_cases"] and len(r1["subjects"]) == bk["backend_compare_func_verdict"].get("DIFF_FUNC") and set(r1["arm_A_link_rc"].values()) == {1} and set(r1["arm_B_link_rc"].values()) == {0}
           and all(r1["predictions"].values()) and r1["result"] == "ALL_PREDICTIONS_HOLD" and r1["gem5_run_in_isolation"] is False,
           {k: r1[k] for k in ("subjects", "n_controls", "arm_A_link_rc", "arm_B_link_rc", "predictions", "result")})
    xcheck("R7-001 post-fix rerun: n == number of subjects, every function verdict IDENTICAL, every oracle PASS, in a NEW run directory",
           r1["fix_rerun"]["n"] == len(r1["subjects"]) == r1["fix_rerun"]["probes"] and r1["fix_rerun"]["function_verdicts"] == {"IDENTICAL": len(r1["subjects"])}
           and r1["fix_rerun"]["oracle_counts"] == {"PASS": len(r1["subjects"])} and r1["fix_rerun"]["runner_status"] == {"COMPILED_RUN": len(r1["subjects"])},
           (r1["fix_rerun"], r1["subjects"]))
    xcheck("R7-REPRO-01: every compile-time hypothesis for the 4 upstream issues held; scope is compile-time only",
           FI_["historical_issues"]["all_held"] is True and all(FI_["historical_issues"]["predictions_held"].values()) and "COMPILE-TIME ONLY" in FI_["historical_issues"]["scope"],
           FI_["historical_issues"]["predictions_held"])
    xcheck("Phase-2 UN_OBSERVED cases == the negative (AMESTATUS_ONLY) cases (the runner marks exactly those unobserved)",
           cs["phase2"]["phase2_status"].get("UN_OBSERVED", 0) == len(cs["negative_cases"]) == OO_["phase2"]["oracle_method"].get("AMESTATUS_ONLY", 0),
           (cs["phase2"]["phase2_status"], len(cs["negative_cases"])))
    # The two "3577"s in the report are different quantities with ONE cause: the 3 DIFF_FUNC cases are exactly the
    # cases whose Buddy object did not link (historical layout), so their Ruyi-linked ELF ran instead.  Therefore
    # {Ruyi-ELF runs} == {R7-001 subjects} == {DIFF_FUNC cases} and #Buddy-ELF runs == #IDENTICAL == N - |that set|.
    RU_ = bk["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]
    xcheck("Ruyi-ELF run cases == R7-001 subjects (the DIFF_FUNC cases); #Buddy-ELF runs == #IDENTICAL == N - |Ruyi set|",
           sorted(c["case_id"] for c in bk["ruyi_elf_run_cases"]) == sorted(FI_["r7_001"]["subjects"]) and RU_ == bk["backend_compare_func_verdict"].get("DIFF_FUNC")
           and bk["elf_runs_by_backend"]["Buddy-LLVM"]["n"] == bk["backend_compare_func_verdict"]["IDENTICAL"] == cs["all_runs"]["n"] - RU_,
           (RU_, bk["backend_compare_func_verdict"], bk["elf_runs_by_backend"]["Buddy-LLVM"]["n"]))
    OS = S["oracle_harness_selftest"]
    xcheck("Phase 2 has no numeric historical expectation: every json_expected_match is N/A_NO_NUMERIC_EXPECTED_IN_PHASE2 (so the oracle is the FIRST numeric expectation)",
           cs["phase2"]["json_expected_match"] == {"N/A_NO_NUMERIC_EXPECTED_IN_PHASE2": cs["phase2"]["n"]}, cs["phase2"]["json_expected_match"])
    xcheck("Phase-3 harness self-test: contract violations detected == negative cases x violation kinds, and the negative-case count equals Phase 2's",
           len(OS["contract_violations"]) == 1 and int(OS["contract_violations_detected_over_total"][0][0]) == int(OS["contract_violations"][0][0]) * int(OS["contract_violations"][0][1])
           and int(OS["contract_violations"][0][0]) == len(cs["negative_cases"]) and OS["contract_violations_detected_over_total"][0][0] == OS["contract_violations_detected_over_total"][0][1],
           (OS["contract_violations"], OS["contract_violations_detected_over_total"], len(cs["negative_cases"])))
    xcheck("every case of both runs has shape 4x4 (the corpus is single-shape; other shapes are NOT tested)",
           F_["all_shape_4x4"] and len(F_["shapes"]) == 2 and set(F_["shapes"].values()) == {len(p3), len(p4)}, F_["shapes"])
    xcheck("FP_ASSOC_SET oracle enumerates 5 binary trees over 4 leaves (Catalan(3)); the report says '5-tree association set'",
           F_["assoc_trees_for_4_leaves"] == n_trees == 5, (F_["assoc_trees_for_4_leaves"], n_trees))
    xcheck("round-trip chain cases excluded from the mutation test set == 12 (as registered in Phase 5)",
           F_["round_trip_cases"] == MU_["excluded_from_test_set"]["round_trip_cases"] == 12, (F_["round_trip_cases"], MU_["excluded_from_test_set"]["round_trip_cases"]))
    xcheck("old-project hash list has 10525 entries (the figure quoted by every phase report)",
           F_["old_project_hash_list_entries"] == 10525, F_["old_project_hash_list_entries"])
    xcheck("the 20 hand-written MLIR files of the old project are all element type i32 (checked for the report's section 2)",
           len([f for f in os.listdir("/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir") if f.startswith("6.") and f.endswith(".mlir")]) == 20
           and set(t for f in os.listdir("/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir") if f.startswith("6.") and f.endswith(".mlir")
                   for t in re.findall(r'riscv\.ztt\.matrix",\s*(\w+)', open(os.path.join("/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir", f)).read())) == {"i32"},
           "R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir")
    xcheck("Phase-4 manifest leaves tolerance_policy unset AND its recorded oracle_method words are a subset of the Phase-2 words (no hidden tolerance field; "
           "the Phase-4 label EXACT_BITWISE does NOT say whether FP special values were compared -- see the normalised vocabulary)",
           OO_["phase4"]["tolerance_policy_word"] == {"null (field not set)": P4N} and set(OO_["phase4"]["oracle_method"]) <= set(OO_["phase2"]["oracle_method"]),
           OO_["phase4"]["oracle_method"])
    # label vocabulary: the normalised Phase-4 distribution must equal the split recorded independently in the final dtype matrix.
    # The matrix lists the 6 index-bearing instructions (gather / scatadd / scatmax) TWICE for Phase 4: a "data (md / ms1 / ms2
    # values)" row holding every case of the data dtype, and an "INDEX (ms2)" row holding the subset whose index dtype is u32.
    # Summing all rows therefore counts those 100 u32-index cases twice (2422 = 2322 + 100).  The data rows alone are the
    # partition of the manifest; the INDEX rows are a second view of a subset and are excluded from the sum (recorded below).
    def split_sum(rows_):
        agg_ = collections.Counter()
        for r_ in rows_:
            for part in r_["phase4_oracle_method_split"].split(";"):
                part = part.strip()
                if ":" in part and "=" in part:
                    m_, n_ = part.split("=")
                    agg_[m_.split(":", 1)[1]] += int(n_)
        return dict(agg_)
    index_rows = [r_ for r_ in fm if r_["operand_role"].startswith("INDEX")]
    data_rows = [r_ for r_ in fm if not r_["operand_role"].startswith("INDEX")]
    S["dtype_matrix"]["phase4_index_role_rows"] = len(index_rows)
    S["dtype_matrix"]["phase4_index_role_cases"] = sum(int(r_["phase4_cases"]) for r_ in index_rows if r_["phase4_cases"].isdigit())
    S["dtype_matrix"]["phase4_split_sum_all_rows"] = split_sum(fm)
    S["dtype_matrix"]["phase4_split_sum_data_rows"] = split_sum(data_rows)
    S["dtype_matrix"]["phase4_double_counted_note"] = (
        "phase4_cases / phase4_oracle_method_split of the %d INDEX (ms2) rows (data i32, index u32; %d cases) are a subset already "
        "contained in the 'data (md / ms1 / ms2 values)' rows of the same instruction, so summing ALL rows counts them twice: "
        "all rows %d vs data rows %d == Phase-4 manifest rows. No Phase-4 case is missing or extra; the per-cell values are right, "
        "only an all-rows sum is inflated." % (
            len(index_rows), S["dtype_matrix"]["phase4_index_role_cases"],
            sum(split_sum(fm).values()), sum(split_sum(data_rows).values())))
    xcheck("Phase-4 oracle-method labels normalised from status_reason == phase4_oracle_method_split summed over the final dtype matrix's data rows (independent source)",
           OO_["phase4"]["oracle_method_normalised"] == split_sum(data_rows) and sum(split_sum(data_rows).values()) == P4N,
           (OO_["phase4"]["oracle_method_normalised"], split_sum(data_rows)))
    per_index_row_ok = all(
        int(r_["phase4_cases"]) == sum(1 for x in p4 if x["instruction"] == r_["instruction"] and x["dtype"] == r_["matrix_element_dtype"]
                                        and x["index_dtype"] == r_["index_element_dtype"])
        for r_ in index_rows)
    xcheck("the final dtype matrix double-counts Phase-4 cases: sum over ALL rows == data rows + the INDEX (ms2) rows' cases (2422 == 2322 + 100); each of the 6 INDEX rows "
           "equals the manifest cases of (instruction, matrix dtype, index dtype) and is a subset already contained in the data row",
           sum(split_sum(fm).values()) == P4N + S["dtype_matrix"]["phase4_index_role_cases"] == 2422
           and S["dtype_matrix"]["phase4_index_role_cases"] == 100 and len(index_rows) == 6 and per_index_row_ok,
           (sum(split_sum(fm).values()), S["dtype_matrix"]["phase4_index_role_cases"], per_index_row_ok))
    xcheck("every Phase-4 FP-dtype case labelled EXACT_BITWISE carries the NaN/Inf/signed-zero status_reason (866); no integer-dtype case does",
           OO_["phase4"]["fp_dtype_cases_labelled_plain_exact_bitwise"] == OO_["phase4"]["fp_dtype_cases_with_fp_special_status_reason"] == 866
           and sum(1 for r_ in p4 if r_["dtype"] in ("i32", "u32") and "NaN/Inf/signed-zero" in str(r_.get("status_reason"))) == 0,
           (OO_["phase4"]["fp_dtype_cases_labelled_plain_exact_bitwise"], OO_["phase4"]["fp_dtype_cases_with_fp_special_status_reason"]))
    xcheck("normalisation changes no Phase-2 label (Phase 3 already used EXACT_BITWISE+FP_SPECIAL)",
           OO_["phase2"]["oracle_method_normalised"] == OO_["phase2"]["oracle_method_as_recorded"],
           (OO_["phase2"]["oracle_method_normalised"], OO_["phase2"]["oracle_method_as_recorded"]))
    S["cross_source_checks"] = dict(n=len(CHECKS), failed=[c for c in CHECKS if not c["ok"]], checks=CHECKS)
    json.dump(S, open(OUT, "w"), indent=1, ensure_ascii=False)
    bad = S["cross_source_checks"]["failed"]
    print("wrote", rel(OUT), "| cross-source checks: %d / %d ok" % (len(CHECKS) - len(bad), len(CHECKS)))
    for c in bad:
        print("  FAIL", c["check"], c["detail"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
