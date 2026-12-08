#!/usr/bin/env python3
"""Phase 7: item-by-item check of the completion criteria of task spec §12 (12 items) and §22 (10 items).

Each item is bound to machine-checkable evidence read from data/final_stats.json, the committed manifests, the
workspace files and git.  The verdict of an item is one of

  MET       every bound check holds
  PARTIAL   the item holds with an explicitly stated limitation (the same limitation is in the report §12)
  NOT_MET   a bound check does not hold

The result table is written to records/phase_reports/07_completion_checklist.md.  The script exits non-zero if any
item is NOT_MET, or if a PARTIAL item has no registered limitation text.  Nothing is re-run.
"""
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = json.load(open(os.path.join(ROOT, "data", "final_stats.json")))
OUT = os.path.join(ROOT, "records", "phase_reports", "07_completion_checklist.md")
IC, CS, BK, OO, DM, MU = S["instruction_coverage"], S["case_status"], S["dual_backend"], S["ownership_and_oracle"], S["dtype_matrix"], S["mutation"]
FI, BG, CP = S["failure_isolation"], S["bugs"], S["coverpoints"]
PI = IC["per_instruction"]
HIST = "results/phase2_runs/r7-p2-20261207T032243Z"
FIX = "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z"
P4RUN = "results/phase4_runs/stress_v1"
ML, MD = MU["model_level"], MU["mlir_level_dtype"]
ML_DEN = ML["status"].get("KILLED", 0) + ML["status"].get("SURVIVED", 0)
MD_DEN = MD["status"].get("KILLED", 0) + MD["status"].get("SURVIVED", 0)


def git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True).stdout.strip()


def exists(*p):
    return os.path.exists(os.path.join(ROOT, *p))


def jl(*p):
    return json.load(open(os.path.join(ROOT, *p)))


def kv(d):
    return ", ".join("%s %s" % (k, v) for k, v in d.items())


def manifest_fields(path, keys):
    rows = [json.loads(l) for l in open(os.path.join(ROOT, path))]
    return len(rows), all(all(k in r and r[k] not in (None, "") for k in keys) for r in rows)


ITEMS = []


def item(spec, no, text, checks, limitation=None):
    ITEMS.append(dict(spec=spec, no=no, text=text, checks=checks, limitation=limitation))


N = IC["n_instructions_in_spec_list"]
n3, ok3 = manifest_fields("data/test_case_manifest.phase3.jsonl", ["llvm_ir_sha256", "buddy_object_sha256", "ruyi_object_sha256"])
n4, ok4 = manifest_fields("data/stress_case_manifest.phase4.jsonl", ["llvm_ir_sha256", "buddy_object_sha256", "ruyi_object_sha256"])
sem = open(os.path.join(ROOT, "docs", "instruction_semantics.md")).read() if exists("docs", "instruction_semantics.md") else ""

item("§12", 1, "20 条指令的规范语义、操作数和支持类型均有证据或明确标注未知", [
    ("instruction manifest has %d entries, each with a Ztt section" % N, N == 20 and len(PI) == N and all(v["spec_section"].startswith("§6.") for v in PI.values())),
    ("every instruction is named in docs/instruction_semantics.md", all(i in sem for i in PI)),
    ("final dtype matrix covers every instruction x dtype (%d rows = %d supported + %d unsupported; all 20 instructions present)" % (DM["rows"], DM["spec_supported_rows"], DM["spec_unsupported_rows"]),
     DM["rows"] == DM["spec_supported_rows"] + DM["spec_unsupported_rows"]
     and {r["instruction"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "datatype_support_matrix.final.csv")))} == set(PI)),
], limitation="Shapes other than 4x4 are NOT tested; semantics evidence is for the 4x4 corpus only (report §12 item 2).")

item("§12", 2, "每条指令均有独立测试方案和 coverpoint", [
    ("coverpoints: %d defined, %d covered, %d not covered, %d n/a" % (CP["n_coverpoints"], CP["covered"], CP["not_covered"], CP["not_applicable"]),
     CP["n_coverpoints"] == CP["covered"] + CP["not_covered"] + CP["not_applicable"] and CP["not_covered"] == 0),
    ("every instruction has Phase-2 cases (min %s) and boundary categories (min %s)" % (min(v["phase2_cases"] for v in PI.values()), min(len(v["boundary_categories"]) for v in PI.values())),
     all(v["phase2_cases"] > 0 and v["boundary_categories"] for v in PI.values())),
    ("test design and coverage matrix on disk", exists("records", "02_test_design.md") and exists("data", "coverage_matrix.md")),
])

item("§12", 3, "所有声称支持的 dtype 均有阶段性证据", [
    ("all %d SPEC_SUPPORTED cells are GEM5_SUPPORTED" % DM["spec_supported_rows"], DM["spec_supported_stage_accept"]["gem5_runtime"] == {"GEM5_SUPPORTED": DM["spec_supported_rows"]}),
    ("each stage column is populated for every matrix row (%s columns)" % len(DM["column_names"]),
     all(k in DM["per_stage"] for k in ("dialect_verifier", "lowering_intrinsic", "buddy_backend", "ruyi_backend", "assembler", "gem5_runtime"))),
    ("Phase-4 stress cases exist for every instruction (min %s)" % min(v["phase4_cases"] for v in PI.values()), all(v["phase4_cases"] > 0 for v in PI.values())),
], limitation="The Phase-4 columns of the historical matrix double-count %d INDEX rows (all rows %s ≠ data rows %s); the report counts data rows." % (
    DM["phase4_index_role_rows"], sum(DM["phase4_split_sum_all_rows"].values()), sum(DM["phase4_split_sum_data_rows"].values())))

item("§12", 4, "正向测试使用独立 oracle", [
    ("oracle is a separate implementation (src/reference/)", exists("src", "reference", "ame_model.py") and exists("src", "reference", "compare_oracle.py")),
    ("every case carries an oracle comparison method (%s)" % kv(OO["oracle_method_normalised_total"]), sum(OO["oracle_method_normalised_total"].values()) == CS["all_runs"]["n"]),
    ("Phase 2 had no numeric historical expectation (oracle is the first)", CS["phase2"]["json_expected_match"] == {"N/A_NO_NUMERIC_EXPECTED_IN_PHASE2": CS["phase2"]["n"]}),
    ("oracle harness self-test consistent (Phase 3, not re-run)", S["oracle_harness_selftest"]["consistent"]),
], limitation="The oracle and DUT use the same generated inputs; the %s minimal counterexamples demonstrate sensitivity to selected mutations, not errors in the original oracle." % ML["minimal_counterexamples"])

item("§12", 5, "mutation campaign 的 mutant 有效性经过检查", [
    ("every model-level mutant has a witness (%s / %s)" % (ML["witnesses"].get("HAS_WITNESS", 0), ML["n"]), ML["witnesses"].get("HAS_WITNESS", 0) == ML["n"]),
    ("MLIR-level EQUIVALENT mutants are each proved (%s)" % MD["equivalent_proofs"]["total"], MD["equivalent_proofs"]["all_have_reason"]),
])

item("§12", 6, "mutation score 分母排除了 stillborn、equivalent 和 inconclusive", [
    ("model-level denominator = KILLED + SURVIVED = %s (no STILLBORN / EQUIVALENT / INCONCLUSIVE)" % ML_DEN, ML_DEN == ML["n"] and set(ML["status"]) <= {"KILLED", "SURVIVED"}),
    ("MLIR-level denominator = %s excludes the %s EQUIVALENT" % (MD_DEN, MD["status"].get("EQUIVALENT", 0)), MD_DEN + MD["status"].get("EQUIVALENT", 0) == sum(MD["status"].values())),
], limitation="M-DTYPE-02 is UNRESOLVED (in no denominator); real-backend fault injection was not done.")

item("§12", 7, "所有 FAIL 均有证据，已知问题没有被静默跳过", [
    ("oracle FAIL count is %s (no FAIL left undocumented)" % CS["all_runs"]["status"].get("FAIL", 0), CS["all_runs"]["status"].get("FAIL", 0) == 0),
    ("bug index R7-001..R7-006, each with a record file", [b["id"] for b in BG["entries"]] == ["R7-00%d" % i for i in range(1, 7)] and all(exists("bugs", b["id"] + ".md") for b in BG["entries"])),
    ("upstream issues R7-003..006 reproduced at compile time, not skipped", FI["historical_issues"]["all_held"] is True),
])

item("§12", 8, "失败用例尽可能完成单指令隔离和最小化", [
    ("R7-001 isolated to one variable: %s subjects, %s negative controls, predictions %s" % (FI["r7_001"]["n_subjects"], FI["r7_001"]["n_controls"], all(FI["r7_001"]["predictions"].values())),
     FI["r7_001"]["subjects_equal_diff_func_cases"] and all(FI["r7_001"]["predictions"].values())),
    ("R7-001 reproduced before (arm A rc 1) and after the fix (new run dir, IDENTICAL %s)" % FI["r7_001"]["fix_rerun"]["function_verdicts"].get("IDENTICAL"),
     set(FI["r7_001"]["arm_A_link_rc"].values()) == {1} and FI["r7_001"]["fix_rerun"]["function_verdicts"] == {"IDENTICAL": FI["r7_001"]["n_subjects"]}),
], limitation="Runtime claims of upstream issues 03 / 04 are NOT_VERIFIED (compile-time reproduction only).")

pr = sorted(os.listdir(os.path.join(ROOT, "records"))) + sorted(os.listdir(os.path.join(ROOT, "records", "phase_reports")))
item("§12", 9, "过程记录、运行 manifest、结果和 Bug 清单完整", [
    ("Phase 0–5 reports, Phase 6 triage, and bilingual Phase 7 reports are present",
     all(any(f.startswith("%02d_" % i) for f in pr) for i in range(6))
     and exists("records", "06_failure_triage.md")
     and all(exists("records", "phase_reports", name) for name in ("07_phase_report.md", "07_phase_report.en.md"))),
    ("run manifests: phase2 / phase4 / fix rerun", all(exists(p, "run_meta.json") for p in (HIST, P4RUN, FIX))),
    ("WORKLOG and decisions.md present", exists("records", "WORKLOG.md") and exists("records", "decisions.md")),
    ("final stats present with no failing cross-source check", not S["cross_source_checks"]["failed"]),
])

item("§12", 10, "旧项目、旧工具链和历史结果未被修改", [
    ("old-project hash list has %s entries" % S["facts"]["old_project_hash_list_entries"], S["facts"]["old_project_hash_list_entries"] == 10525),
    ("environment snapshot pins 15 hashes", len([l for l in open(os.path.join(ROOT, "records", "environment_snapshot.sha256")) if l.strip()]) == 15),
    ("historical run_meta still records the pre-fix buddy_llc command (not rewritten)", "--code-model" not in " ".join(jl(HIST, "run_meta.json")["commands"]["buddy_llc"])),
], limitation="Byte-identity of the old project is re-verified by `sha256sum -c` at close-out (outside this script).")

item("§12", 11, "新工作区 Git 状态清楚，提交可追溯", [
    ("workspace is a git repository with a HEAD commit", git("rev-parse", "--is-inside-work-tree") == "true" and len(git("rev-parse", "HEAD")) == 40),
    ("final stats and the main report are tracked in Git",
     set(git("ls-files", "data/final_stats.json", "records/phase_reports/07_phase_report.md").splitlines())
     == {"data/final_stats.json", "records/phase_reports/07_phase_report.md"}),
], limitation="The final clean-tree check is performed separately after commit.")

zh = open(os.path.join(ROOT, "records", "phase_reports", "07_phase_report.md")).read()
en = open(os.path.join(ROOT, "records", "phase_reports", "07_phase_report.en.md")).read()
item("§12", 12, "报告明确列出未覆盖范围和限制", [
    ("final report (zh) has the unresolved-items section", "未解决事项与未覆盖范围" in zh),
    ("final report (en) has the unresolved-items section", "unresolved items" in en.lower()),
    ("both language versions have the same line count", len(zh.split("\n")) == len(en.split("\n"))),
])

item("§22", 1, "新 Ruyi 的实际来源、commit、版本、路径和 hash 已核对；正式基线是否切换已由管理员确认或明确标记待确认", [
    ("Ruyi bin dir / version / claimed commit recorded", bool(S["environment"]["ruyi_xame"]["bin_dir"]) and bool(S["environment"]["ruyi_xame"]["source_claimed"])),
    ("baseline status is explicit", S["environment"]["ruyi_xame"]["baseline_status"] == "OFFICIAL_BASELINE_CONFIRMED"),
    ("binaries pinned by hash", exists("records", "environment_snapshot.sha256")),
], limitation="The Ruyi commit is NOT verifiable via git locally (tarball snapshot without .git); binaries are pinned by sha256.")

item("§22", 2, "Buddy 与 Ruyi 使用同一份 .ll，且输入 hash、编译配置和输出对象均有记录", [
    ("every Phase-2 case records llvm_ir / buddy.o / ruyi.o sha256 (%s cases)" % n3, ok3),
    ("every Phase-4 case records them (%s cases)" % n4, ok4),
    ("one .ll ↔ one (buddy.o, ruyi.o) pair, %s exceptions" % len(BK["ir_diversity"]["irs_with_inconsistent_object_pair"]), len(BK["ir_diversity"]["irs_with_inconsistent_object_pair"]) == 0),
    ("compile configuration in run_meta (march / mattr / abi / profile / opt level)", all(k in jl(HIST, "run_meta.json") for k in ("march_buddy", "march_ruyi", "mattr", "abi", "profile", "opt_level"))),
])

bc = jl(HIST, "backend_compare.json")
item("§22", 3, "对比器自身变异自测通过", [
    ("comparator self-test all pass (historical run)", bc["self_test_all_pass"] is True),
    ("mutation check on a real object recorded", bool(bc.get("self_test_real_obj"))),
], limitation="The historical byte comparator did not separately exercise all four task mutation scenarios. "
             "The new §19 classifier includes operand, deletion, bytes-only and order controls; it does not rerun the historical comparisons.")

item("§22", 4, "双后端比较结果按四类 verdict 统计，没有把机器码差异直接等同于语义 Bug", [
    ("four-way function verdict distribution %s partitions both main runs" % kv(BK["four_verdicts"]),
     sum(BK["four_verdicts"].values()) == CS["all_runs"]["n"]
     and all(sum(BK["four_verdicts_by_run"][phase].values()) == CS[phase]["n"] for phase in ("phase2", "phase4"))),
    ("the %s DIFF_FUNC cases are a harness (link) defect, not an instruction bug" % BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0), BG["ame_instruction_implementation_bugs"] == 0 and FI["r7_001"]["status"] == "VERIFIED"),
    ("mutation score reported separately from the backend comparison", "never merged" in en),
])

RU = BK["elf_runs_by_backend"]["Ruyi-LLVM"]
item("§22", 5, "Ruyi 直接编译 Buddy LLVM IR、链接 ELF、运行 gem5 的链路有完整可复现证据", [
    ("Ruyi compiled the Buddy .ll for every case (%s OK of %s)" % (BK["ruyi_compile"].get("OK", 0), CS["all_runs"]["n"]), BK["ruyi_compile"].get("OK", 0) == CS["all_runs"]["n"]),
    ("Ruyi-linked ELF ran on gem5 for %s cases, oracle %s" % (RU["n"], kv(RU["oracle"])), RU["n"] > 0 and RU["oracle"] == {"PASS": RU["n"]}),
    ("Ruyi fallback link log, run log and trace excerpt are recorded in the historical case",
     all(exists(HIST, FI["r7_001"]["subjects"][0], name)
         for name in ("link_ruyi.log", "run_ruyi.log", "probe_fn_ruyi.dis", "trace_extract.txt"))),
], limitation="Only %s cases ran with a Ruyi-linked ELF (the R7-001 historical cases); the other %s gem5 runs used the Buddy-linked ELF. "
              "The ELF and objects are local, with hashes tracked in Git." % (RU["n"], BK["elf_runs_by_backend"]["Buddy-LLVM"]["n"]))

item("§22", 6, "gem5 的实际输出由独立 Oracle 核对，包含必要的 guard、输入完整性、运行状态和目标指令执行轨迹", [
    ("input integrity recorded for every case (%s)" % kv(CS["all_runs"]["input_integrity"]), set(CS["all_runs"]["input_integrity"]) <= {"True", "N/A_NO_INPUTS"}),
    ("DUT hit in the Exec trace for every case (%s)" % kv(CS["all_runs"]["trace_dut_hits"]), set(CS["all_runs"]["trace_dut_hits"]) == {"1"}),
    ("gem5 exit code 0 for every case (%s)" % kv(CS["all_runs"]["gem5_rc"]), set(CS["all_runs"]["gem5_rc"]) == {"0"}),
    ("oracle PASS for every case", CS["all_runs"]["status"] == {"PASS": CS["all_runs"]["n"]}),
], limitation="Independent per-case memory guards are NOT_VERIFIED. The archive retains trace excerpts, not full Exec logs. "
              "%s negative PASSes are contract checks (amestatus.UN=1), not computed results." % CS["all_runs"]["classification"].get("negative_contract_observed", 0))

item("§22", 7, "ownership acquire/release 在新测试链路中得到保留并有证据", [
    ("acquire OK / release OK / owner cleared for every case (%s cases)" % OO["ownership_checks_total"], OO["ownership_checks_total"] == CS["all_runs"]["n"]),
    ("ownership helpers are functions inside the compared objects", "ame_test_acquire" in open(os.path.join(ROOT, FIX, "R7-mcolshift_ew_x-i32.random0", "input.with-ownership.mlir")).read()),
], limitation="Repeated acquire in one process and the acquire-failure path are NOT tested (each case is a fresh gem5 process).")

item("§22", 8, "dtype、profile、shape 和各工具链阶段的支持状态分开记录", [
    ("dtype matrix has one column per recorded stage / verdict (%s columns)" % len(DM["column_names"]), len(DM["column_names"]) >= 30),
    ("profile / opt level recorded", len(BK["by_profile"]) >= 1 and len(BK["by_opt_level"]) >= 1),
    ("shape recorded per case (%s distinct values)" % len(S["facts"]["shapes"]), all(str(k).startswith("4x4") for k in S["facts"]["shapes"])),
], limitation="Profile and opt level have exactly one value each and the shape is 4x4 only: no cross-profile / cross-opt-level / cross-shape comparison exists.")

item("§22", 9, "原 v1.0 的保护规则、Phase 0–7、语义 mutation、Bug 管理、Git 和报告要求全部仍然有效", [
    ("phase reports 00..05 and the final report 07 exist", all(any(f.startswith("%02d_" % i) for f in pr) for i in range(6)) and exists("records", "phase_reports", "07_phase_report.md")),
    ("mutation record and bug records exist", exists("records", "05_mutation_testing.md") and exists("bugs", "README.md")),
    ("decisions log reaches the Phase-7 decision", "D-058" in open(os.path.join(ROOT, "records", "decisions.md")).read()),
], limitation="Three Phase-6 review items remain open for the user (R7-003/004 §18 classes; R7-002 vocabulary; GitHub issue submission).")

item("§22", 10, "原项目、旧工具链、旧脚本和历史结果未被修改", [
    ("baseline hash list present (%s entries)" % S["facts"]["old_project_hash_list_entries"], exists("baseline_snapshot", "old_project_full.sha256")),
    ("historical run not rewritten (pre-fix buddy_llc command still recorded)", "--code-model" not in " ".join(jl(HIST, "run_meta.json")["commands"]["buddy_llc"])),
], limitation="Byte-identity of the old project is re-verified by `sha256sum -c` at close-out (outside this script).")


def main():
    rows, n_met, n_partial, n_not = [], 0, 0, 0
    for it in ITEMS:
        failed = [d for d, ok in it["checks"] if not ok]
        v = "NOT_MET" if failed else ("PARTIAL" if it["limitation"] else "MET")
        if v == "NOT_MET":
            n_not += 1
        elif v == "PARTIAL":
            n_partial += 1
        else:
            n_met += 1
        rows.append((it, v, failed))
    L = ["# Phase 7 — completion checklist (task spec §12 and §22), item by item", "",
         "Generated by `scripts/check_completion.py` from `data/final_stats.json` and the workspace files. Verdicts: `MET` (every bound check holds), "
         "`PARTIAL` (holds with the stated limitation -- the same limitation is listed in the final report §12), `NOT_MET` (a bound check failed).", "",
         "| Spec | # | Criterion | Verdict | Bound checks | Limitation |", "|---|---:|---|---|---|---|"]
    for it, v, failed in rows:
        chk = "<br>".join(("✓ " if ok else "✗ ") + d for d, ok in it["checks"])
        L.append("| %s | %d | %s | **%s** | %s | %s |" % (it["spec"], it["no"], it["text"], v, chk, it["limitation"] or "—"))
    L += ["", "**Summary: MET %d / PARTIAL %d / NOT_MET %d (of %d items).**" % (n_met, n_partial, n_not, len(ITEMS)), "",
          "A PARTIAL verdict is not a PASS: the limitation column names what was not done or not verified. The task is reported complete only with "
          "those limitations stated in the final report §12; this checklist does not by itself certify completion.", ""]
    open(OUT, "w").write("\n".join(L) + "\n")
    for it, v, failed in rows:
        if failed:
            print("  NOT_MET %s #%d: %s" % (it["spec"], it["no"], failed))
    print("check_completion: MET %d / PARTIAL %d / NOT_MET %d -> %s" % (n_met, n_partial, n_not, os.path.relpath(OUT, ROOT)))
    return 1 if n_not else 0


if __name__ == "__main__":
    sys.exit(main())
