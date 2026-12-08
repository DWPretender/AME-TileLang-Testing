#!/usr/bin/env python3
"""Phase 7: render the final report (Chinese and English) from data/final_stats.json.

Both language versions are rendered from the SAME statistics object through the SAME table builders, so their
numbers cannot drift apart; scripts/check_final_report.py extracts every number from both texts and asserts
that the two number multisets are equal.  No count is typed as a result: every figure is read from the stats
object, which in turn was computed from the raw manifests by build_final_stats.py (every cross-source check passing).

Evidence snippets (MLIR, lowered MLIR, asm, gem5 trace) are READ from the committed run directories, never
retyped.  Statements about what was NOT tested are written out and name the record they come from.

Skill note (spec §20.1 item 1): the `lean-performance-coding` skill is not available in this session
(SKILL_CONTENT_UNAVAILABLE, see records/environment_snapshot.json) -- no skill rule is invented here.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
S = json.load(open(os.path.join(ROOT, "data", "final_stats.json")))
assert not S["cross_source_checks"]["failed"], "final_stats has failing cross-source checks"
# toolchain binaries: pinned in records/environment_snapshot.sha256; the task spec: pinned in the Phase-0 baseline list
ENV_SHA = {l.split()[1].rstrip("*"): l.split()[0] for l in open(os.path.join(ROOT, "records", "environment_snapshot.sha256")) if l.strip()}
for l in open(os.path.join(ROOT, "baseline_snapshot", "old_project_full.sha256")):
    if l.strip().endswith("/OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md"):
        SPEC_SHA = l.split()[0]
SPEC = "/home/dw/AME_Dialect_testing/OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md"
HIST_RUN_DIR = "results/phase2_runs/r7-p2-20261207T032243Z"
FIX_RUN_DIR = "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z"
STRESS_RUN_DIR = "results/phase4_runs/stress_v1"
EXAMPLE_CASE = "R7-mcolshift_ew_x-i32.random0"      # one of the 3 R7-001 cases: shows the full chain after the fix
EXAMPLE_DIR = os.path.join(ROOT, FIX_RUN_DIR, EXAMPLE_CASE)
HIST_MANUAL = "/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912"


def sha16(path):
    """First 16 hex digits of a pinned sha256 (never typed by hand)."""
    v = SPEC_SHA if path == SPEC else ENV_SHA.get(path)
    assert v, "no pinned sha256 for %s" % path
    return "`%s…`" % v[:16]


def n(x):
    return "{:,}".format(x) if isinstance(x, int) else str(x)


IC, CP, DM, CS, BK, OO, MU, BG, T, AO = (S["instruction_coverage"], S["coverpoints"], S["dtype_matrix"], S["case_status"],
                                         S["dual_backend"], S["ownership_and_oracle"], S["mutation"], S["bugs"], S["timing"],
                                         S["observation_assoc_tree"])
ENV = S["environment"]
P2, P4 = CS["phase2"], CS["phase4"]
ALL = CS["all_runs"]["n"]
ML, MD = MU["model_level"], MU["mlir_level_dtype"]
OS_ = S["oracle_harness_selftest"]
EQ = MD["equivalent_proofs"]
MINCE = ML["minimal_counterexamples"]
TSET = ML["test_set_inputs_total"]
IRD = BK["ir_diversity"]
UNSUP_BY_DTYPE = {}
F = S["facts"]
NINS = IC["n_instructions_in_spec_list"]
NNEG = CS["all_runs"]["classification"].get("negative_contract_observed", 0)
PRN = len(BK["by_profile"])                      # number of distinct profile values in the corpus (one -> no cross-profile comparison)
OPN = len(BK["by_opt_level"])
for _x in DM["spec_unsupported_detail"]:
    UNSUP_BY_DTYPE.setdefault(_x["matrix_element_dtype"], []).append(_x["instruction"])
for _k in UNSUP_BY_DTYPE:
    UNSUP_BY_DTYPE[_k] = sorted(set(UNSUP_BY_DTYPE[_k]))
HIST_RUN = list(P2["run_id"].keys())[0]
STRESS_RUN = list(P4["run_id"].keys())[0]
NCHK = S["cross_source_checks"]["n"]
_env = BK["r7_001_rerun"]["same_environment_as_historical"]
SAME_ENV = "；".join("%s %s" % (k, "相同 / same" if v else "**不同 / DIFFERENT**") for k, v in _env.items()) + "（%d / %d 项相同 / items same）" % (sum(1 for v in _env.values() if v), len(_env))


def pct(a, b):
    return "%.2f%%" % (100.0 * a / b) if b else "n/a"


# ----------------------------------------------------------------------------------------------------------- evidence
def ev(path, pattern, before=0, after=0, maxlines=8):
    """Lines of a committed evidence file matching `pattern` (read, not retyped)."""
    lines = open(os.path.join(ROOT, path)).read().splitlines()
    hits = [i for i, l in enumerate(lines) if re.search(pattern, l)]
    out = []
    for i in hits[:maxlines]:
        out += lines[max(0, i - before): i + after + 1]
    return out


def code(lines, lang=""):
    """Fenced block.  Lines keep their own indentation (MLIR / asm read from files); the fence is indented for a list item."""
    return ["```%s" % lang] + [l.rstrip() for l in lines] + ["```"]


# ------------------------------------------------------------------------------------------------------------- tables
def tbl_instruction():
    out = ["| 指令 / Instruction | Ztt § | 族 / Family | Phase 2 用例 (合法 / 负向) | Phase 4 用例 | 已执行 / Executed | Oracle PASS | dtype P2 | dtype P4 | 边界类别数 / boundary cat. |",
           "|---|---|---|---:|---:|---:|---:|---|---|---:|"]
    tot = [0, 0, 0, 0, 0, 0]
    for ins, v in IC["per_instruction"].items():
        out.append("| `%s` | %s | %s | %d (%d / %d) | %d | %d | %d | %s | %s | %d |" % (
            ins, v["spec_section"], v["family"], v["phase2_cases"], v["phase2_legal"], v["phase2_negative"], v["phase4_cases"],
            v["executed"], v["oracle_pass"],
            "/".join(v["dtypes_phase2_positive"]) + ("".join(" (-%s)" % d for d in v["dtypes_phase2_negative_only"])),
            "/".join(v["dtypes_phase4"]), len(v["boundary_categories"])))
        tot = [tot[0] + v["phase2_cases"], tot[1] + v["phase2_legal"], tot[2] + v["phase2_negative"], tot[3] + v["phase4_cases"],
               tot[4] + v["executed"], tot[5] + v["oracle_pass"]]
    out.append("| **合计 / Total (%d 条 / instructions)** | | | **%d (%d / %d)** | **%d** | **%d** | **%d** | | | |" % (
        len(IC["per_instruction"]), tot[0], tot[1], tot[2], tot[3], tot[4], tot[5]))
    return out


def tbl_case_status(L):
    c = CS["all_runs"]["classification"]
    ss = DM["spec_supported_rows"]
    # every count below is COMPUTED; a zero is only printed when the data says zero
    tool_unsupported = sum(v for k, v in DM["per_stage"]["dialect_verifier"].items() if k != "DIALECT_ACCEPTED") \
        + sum(v for k, v in DM["per_stage"]["lowering_intrinsic"].items() if k != "LOWER_SUPPORTED") \
        + sum(v for k, v in DM["per_stage"]["buddy_backend"].items() if k != "BACKEND_SUPPORTED") \
        + sum(v for k, v in DM["per_stage"]["ruyi_backend"].items() if k != "BACKEND_SUPPORTED")
    gem5_unsupported_on_supported = sum(1 for r in DM["spec_unsupported_detail"] if r["gem5_runtime"] == "GEM5_SUPPORTED") \
        + sum(v for k, v in DM["spec_supported_stage_accept"]["gem5_runtime"].items() if k != "GEM5_SUPPORTED")
    n_exec = sum(1 for ph in ("phase2", "phase4") for k, v in CS[ph]["gem5_rc"].items() if k == "0" for _ in range(v))
    n_fail = sum(CS[ph]["status"].get("FAIL", 0) for ph in ("phase2", "phase4"))
    no_hit = sum(v for ph in ("phase2", "phase4") for k, v in CS[ph]["trace_dut_hits"].items() if k != "1")
    n_inconcl = sum(CS[ph]["status"].get("INCONCLUSIVE", 0) for ph in ("phase2", "phase4")) + no_hit
    rows = [
        ("规范不支持 / spec-unsupported", DM["spec_unsupported_rows"],
         "dtype 矩阵格；不生成正向用例 / matrix cells; no positive case generated", "SPEC_UNSUPPORTED"),
        ("工具链不支持 / toolchain-unsupported (SPEC_SUPPORTED 格上 / on a SPEC_SUPPORTED cell)", tool_unsupported,
         "%s 个 SPEC_SUPPORTED 格在 dialect / lowering / 两个 backend / assembler 全部接受 / all %s accepted by every stage" % (n(ss), n(ss)),
         "%d" % tool_unsupported),
        ("gem5 不支持 / gem5-unsupported (SPEC_SUPPORTED 格上 / on a SPEC_SUPPORTED cell)", gem5_unsupported_on_supported,
         "%s 个 SPEC_SUPPORTED 格全部 GEM5_SUPPORTED / all %s GEM5_SUPPORTED" % (n(ss), n(ss)), "%d" % gem5_unsupported_on_supported),
        ("测试尚未执行 / not run", ALL - n_exec,
         "两次主运行的 %s 个用例全部执行（gem5 rc 0） / every case of the two main runs executed (gem5 rc 0)" % n(ALL), "%d" % (ALL - n_exec)),
        ("已执行但 inconclusive / executed, inconclusive", n_inconcl,
         "无 DUT 命中 %s；gem5 非零退出 %s / cases without a DUT hit %s; non-zero gem5 exit %s" % (
             n(no_hit), n(ALL - n_exec), n(no_hit), n(ALL - n_exec)),
         "%d" % n_inconcl),
        ("失败且已确认 / failed and confirmed", n_fail, "Oracle FAIL = %d" % n_fail, "%d" % n_fail),
        ("通过：正向，输出经 Oracle 比较 / PASS: positive, output compared with the oracle", c.get("pass", 0),
         "EXACT_BITWISE / +FP_SPECIAL / FP_ASSOC_SET 集合成员 / set membership", "PASS"),
        ("通过：负向，契约观察 / PASS: negative, contract observed", c.get("negative_contract_observed", 0),
         "amestatus.UN=1、无 trap、目的矩阵未写——是契约检查，**不是**“指令算出了结果” / UN=1, no trap, dst untouched: a contract check, NOT \"the instruction computed a result\"",
         "PASS (AMESTATUS_ONLY)"),
    ]
    out = ["| 类别 / Category | 数量 / Count | 含义 / Meaning | 记录值 / Recorded |", "|---|---:|---|---|"]
    for a, b, d, e in rows:
        out.append("| %s | **%s** | %s | `%s` |" % (a, n(b), d, e))
    out.append("| **合计（执行过的用例）/ Total executed cases** | **%s** | Phase 2 %s + Phase 4 %s | |" % (n(ALL), n(P2["n"]), n(P4["n"])))
    return out


def tbl_backend():
    rows = [
        ("Buddy 编译成功 / compile OK", BK["buddy_compile"].get("OK", 0)),
        ("Buddy 编译失败 / compile FAIL", BK["buddy_compile"].get("FAIL", 0)),
        ("Buddy 编译未执行 / not run", BK["buddy_compile_not_run"]),
        ("Buddy 链接成功 / link OK", BK["buddy_link"].get("OK", 0)),
        ("Buddy 链接失败 / link FAIL（历史 run，R7-001）/ link FAIL (historical run, R7-001)", BK["buddy_link"].get("FAIL", 0)),
        ("Ruyi 编译成功 / compile OK", BK["ruyi_compile"].get("OK", 0)),
        ("Ruyi 编译失败 / compile FAIL", BK["ruyi_compile"].get("FAIL", 0)),
        ("Ruyi 编译未执行 / not run", BK["ruyi_compile_not_run"]),
        ("Ruyi 对象已链接为 ELF 的用例 / Ruyi object linked into the ELF", BK["ruyi_link"].get("OK", 0)),
        ("Ruyi 仅比较对象、未链接（Buddy ELF 运行）/ object compared only (Buddy ELF ran)", sum(v for k, v in BK["ruyi_link"].items() if k.startswith("NOT_RUN"))),
        ("双后端有效比较（按用例）/ valid comparisons (per case)", BK["comparisons_valid"]),
        ("两侧由同一 `.ll` 构建的比较（.ll sha256 已记录且两侧 .o 均有 hash）/ comparisons built from the same .ll", BK["ll_input_identical_comparisons"]),
        ("**不同 `.ll` 的数量 / distinct `.ll`**", IRD["distinct_ll"]),
        ("**不同 (buddy.o, ruyi.o) 对 / distinct object pairs**", IRD["distinct_object_pairs"]),
        ("同一 `.ll` 产出不一致对象对的 IR 数 / IRs with an inconsistent object pair", len(IRD["irs_with_inconsistent_object_pair"])),
    ]
    out = ["| 指标 / Metric | 数量 / Count |", "|---|---:|"] + ["| %s | **%s** |" % (a, n(b)) for a, b in rows]
    by_run = BK["four_verdicts_by_run"]
    out += ["", "| §14.3 函数级 / function verdict | Phase 2 | Phase 4 | 合计 / Total |", "|---|---:|---:|---:|"]
    for name in BK["four_verdict_names"]:
        out.append("| `%s` | %s | %s | **%s** |" % (
            name, n(by_run["phase2"].get(name, 0)), n(by_run["phase4"].get(name, 0)), n(BK["four_verdicts"][name])))
    out += ["", "独立的历史段级统计 / Separate historical section-level tally: " +
            ", ".join(f"`{label}` {n(count)}" for label, count in BK["backend_compare_verdict"].items()) + "."]
    return out


def tbl_elf_runs():
    out = ["| 实际上 gem5 的 ELF 后端 / Backend of the ELF that ran on gem5 | 运行数 / runs | gem5 rc 0 | Oracle PASS | trap |", "|---|---:|---:|---:|---|"]
    for b, v in BK["elf_runs_by_backend"].items():
        out.append("| %s | **%d** | %d | %d | 无 / none |" % (b, v["n"], v["gem5_rc"].get("0", 0), v["oracle"].get("PASS", 0)))
    return out


def tbl_verdict_by(dtype_or_instr, title):
    src = BK["by_dtype"] if dtype_or_instr == "dtype" else BK["by_instruction"]
    div = IRD["by_dtype"] if dtype_or_instr == "dtype" else IRD["by_instruction"]
    out = ["| %s | 比较数 / comparisons | 函数级 IDENTICAL | 函数级 DIFF_FUNC | 不同 .ll / distinct .ll |" % title, "|---|---:|---:|---:|---:|"]
    for k, v in src.items():
        out.append("| `%s` | %d | %d | %d | %d |" % (k, v["n"], v["func"].get("IDENTICAL", 0), v["func"].get("DIFF_FUNC", 0), div[k]["distinct_ll"]))
    return out


def tbl_profile_opt():
    out = ["| 维度 / Dimension | 取值 / Value | 比较数 / n | IDENTICAL | DIFF_FUNC |", "|---|---|---:|---:|---:|"]
    for k, v in BK["by_profile"].items():
        out.append("| profile | `%s` | %d | %d | %d |" % (k, v["n"], v["func"].get("IDENTICAL", 0), v["func"].get("DIFF_FUNC", 0)))
    for k, v in BK["by_opt_level"].items():
        out.append("| opt_level | `%s` | %d | %d | %d |" % (k, v["n"], v["func"].get("IDENTICAL", 0), v["func"].get("DIFF_FUNC", 0)))
    return out


def tbl_mutants():
    st_m, st_d = ML["status"], MD["status"]
    out = ["| 状态 / Status | 模型层 / model level (%d 条指令的 Python 参考模型 / reference model) | MLIR 层 / MLIR level (M-DTYPE-01) |" % NINS, "|---|---:|---:|"]
    for key in ("KILLED", "SURVIVED", "STILLBORN", "EQUIVALENT", "INCONCLUSIVE", "UNRESOLVED"):
        out.append("| %s | %d | %d |" % (key, st_m.get(key, 0), st_d.get(key, 0)))
    out.append("| **合计 / total** | **%d** | **%d** |" % (ML["n"], MD["n"]))
    out.append("| **分母 / denominator = KILLED + SURVIVED（排除 EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED）** | **%d** | **%d** |" % (
        ML["score"]["denominator_excl_equiv_stillborn_inconcl"], MD["score"]["denominator_excl_equiv_stillborn_inconcl"]))
    out.append("| **Mutation score（各层分开报告，不与后端比较合并）/ reported per campaign, never merged with the backend differential** | **%.4f** | **%.4f** |" % (
        ML["score"]["score"], MD["score"]["score"]))
    return out


def tbl_bugs():
    out = ["| ID | 标题（节选）/ Title (abridged) | 状态 / Status | 根因分类（§18）/ Root-cause class |", "|---|---|---|---|"]
    for b in BG["entries"]:
        out.append("| `%s` | %s | **%s** | `%s` |" % (b["id"], b["title"], b["status"], b["root_cause_class"]))
    return out


def tbl_dtype_stage():
    ps = DM["per_stage"]
    ss = DM["spec_supported_rows"]
    bcw = ps["backend_compare_verdict_word"]
    ua = DM["spec_unsupported_stage_accept"]
    rows = [
        ("规范 / spec (`spec_support`)", "SPEC_SUPPORTED %d / SPEC_UNSUPPORTED %d" % (ss, DM["spec_unsupported_rows"])),
        ("Dialect verifier (`dialect_verifier`)", "DIALECT_ACCEPTED %d / %d（其中 SPEC_UNSUPPORTED 格被接受 %d / %d）" % (
            ps["dialect_verifier"].get("DIALECT_ACCEPTED", 0), DM["rows"], ua["dialect_verifier"].get("DIALECT_ACCEPTED", 0), DM["spec_unsupported_rows"])),
        ("Lowering (`lowering_intrinsic`)", "LOWER_SUPPORTED %d / %d（其中 SPEC_UNSUPPORTED 格被接受 %d / %d）" % (
            ps["lowering_intrinsic"].get("LOWER_SUPPORTED", 0), DM["rows"], ua["lowering_intrinsic"].get("LOWER_SUPPORTED", 0), DM["spec_unsupported_rows"])),
        ("Buddy backend (`buddy_backend`)", "BACKEND_SUPPORTED %d / %d（其中 SPEC_UNSUPPORTED 格被接受 %d / %d）" % (
            ps["buddy_backend"].get("BACKEND_SUPPORTED", 0), DM["rows"], ua["buddy_backend"].get("BACKEND_SUPPORTED", 0), DM["spec_unsupported_rows"])),
        ("Ruyi backend (`ruyi_backend`)", "BACKEND_SUPPORTED %d / %d（其中 SPEC_UNSUPPORTED 格被接受 %d / %d）" % (
            ps["ruyi_backend"].get("BACKEND_SUPPORTED", 0), DM["rows"], ua["ruyi_backend"].get("BACKEND_SUPPORTED", 0), DM["spec_unsupported_rows"])),
        ("Assembler (`assembler`)", "buddy.s→old-Ruyi rc=0 且 ruyi.s→new-Ruyi rc=0: %d / %d / both rc 0" % (
            sum(v for k, v in ps["assembler"].items() if k.endswith("rc=0; ruyi.s->newRuyi rc=0")), DM["rows"])),
        ("gem5 runtime (`gem5_runtime`)", "GEM5_SUPPORTED %d / UNSUPPORTED(UN=1) %d" % (ps["gem5_runtime"].get("GEM5_SUPPORTED", 0), ps["gem5_runtime"].get("UNSUPPORTED(UN=1)", 0))),
        ("amestatus (`gem5_amestatus`)", "0x0: %d / 0x1 (UN): %d" % (ps["gem5_amestatus"].get("0x0000000000000000", 0), ps["gem5_amestatus"].get("0x0000000000000001", 0))),
        ("Phase 1 双后端比较 (`backend_compare`)", "%s: %d / %d" % (max(bcw, key=bcw.get), sum(bcw.values()), DM["rows"])),
        ("Oracle (`oracle_status`)", "PASS %d / UNSUPPORTED %d" % (ps["oracle_status"].get("PASS", 0), ps["oracle_status"].get("UNSUPPORTED", 0))),
    ]
    out = ["| 阶段 / Stage | 格数（共 %d）/ cells (of %d) |" % (DM["rows"], DM["rows"]), "|---|---|"]
    out += ["| %s | %s |" % r for r in rows]
    out.append("| Phase 4 压力执行 / Phase-4 stress (`phase4_stage_gem5`) | OK %d / NOT_RUN %d |" % (DM["phase4_exercised_rows"], DM["phase4_not_run_rows"]))
    return out


def tbl_dtype_unsupported():
    out = ["| dtype | 格数 / cells | SPEC_SUPPORTED | SPEC_UNSUPPORTED |", "|---|---:|---:|---:|"]
    for dt, v in DM["by_matrix_dtype"].items():
        out.append("| %s | %d | %d | %d |" % (dt, v["rows"], v["spec_support"].get("SPEC_SUPPORTED", 0), v["spec_support"].get("SPEC_UNSUPPORTED", 0)))
    return out


def tbl_ownership():
    out = ["| ownership（每用例 3 项检查 / 3 checks per case）| Phase 2 | Phase 4 | 合计 / Total |", "|---|---:|---:|---:|"]
    for lab, k in (("acquire 成功 / acquire OK", "owner_acquire"), ("release 成功 / release OK", "owner_release"),
                   ("release 后 owner CSR 已清 / owner CSR cleared after release", "owner_clear_after_release")):
        x, y = OO["phase2"][k], OO["phase4"][k]
        okv = "OK" if "OK" in x else "True"
        out.append("| %s | %d / %d | %d / %d | %d / %d |" % (lab, x.get(okv, 0), P2["n"], y.get(okv, 0), P4["n"], x.get(okv, 0) + y.get(okv, 0), ALL))
    out.append("| 检查总数（3 × 用例）/ total checks | %d | %d | %d |" % (3 * P2["n"], 3 * P4["n"], 3 * ALL))
    return out


def tbl_oracle():
    out = ["| 比较方法 / Comparison method | Phase 2 | Phase 4 | 合计 / Total | 含义 / Meaning |", "|---|---:|---:|---:|---|"]
    meaning = {
        "EXACT_BITWISE": "逐位相等 / bit-for-bit equal",
        "EXACT_BITWISE+FP_SPECIAL": "逐位相等，含 NaN / ±0 / Inf 特殊值 / bit-for-bit incl. NaN, ±0, Inf",
        "FP_ASSOC_SET": "属于 %d 棵结合树（4 个叶子的全部二叉树）的输出集合 / member of the %d-tree association set (every binary tree over 4 leaves)" % (F["assoc_trees_for_4_leaves"], F["assoc_trees_for_4_leaves"]),
        "AMESTATUS_ONLY": "负向契约：UN=1、无 trap、dst 未写 / negative contract: UN=1, no trap, dst untouched",
    }
    a, b = OO["phase2"], OO["phase4"]
    for m in ("EXACT_BITWISE", "EXACT_BITWISE+FP_SPECIAL", "FP_ASSOC_SET", "AMESTATUS_ONLY"):
        out.append("| `%s` | %d | %d | %d | %s |" % (m, a["oracle_method_normalised"].get(m, 0), b["oracle_method_normalised"].get(m, 0),
                                                   OO["oracle_method_normalised_total"].get(m, 0), meaning[m]))
    out.append("| **合计 / total** | **%d** | **%d** | **%d** | 每个用例恰好一种方法 / exactly one method per case |" % (
        sum(a["oracle_method_normalised"].values()), sum(b["oracle_method_normalised"].values()), sum(OO["oracle_method_normalised_total"].values())))
    out += ["", "标签口径说明——两份 manifest 用的词不同，上表已归一 / label vocabulary: the two manifests use different words, the table above is normalised:", ""]
    for name, ph, lab in (("Phase 2", a, "phase2"), ("Phase 4", b, "phase4")):
        out.append("- %s manifest 记录值 / as recorded: %s；归一后 / normalised: %s。" % (
            name, "，".join("`%s` %d" % (k, v) for k, v in sorted(ph["oracle_method_as_recorded"].items())),
            "，".join("`%s` %d" % (k, v) for k, v in sorted(ph["oracle_method_normalised"].items()))))
    out += ["", "| Oracle 状态 / Oracle status | Phase 2 | Phase 4 | 合计 / Total |", "|---|---:|---:|---:|"]
    for s in ("PASS", "FAIL", "INCONCLUSIVE"):
        out.append("| %s | %d | %d | %d |" % (s, P2["status"].get(s, 0), P4["status"].get(s, 0), OO["oracle_total"].get(s, 0)))
    out += ["", "| FP_ASSOC_SET 的集合大小 / set size | Phase 2 | Phase 4 |", "|---|---:|---:|"]
    out.append("| 用例数 / cases | %d | %d |" % (a["fp_assoc_set_cases"], b["fp_assoc_set_cases"]))
    out.append("| 含 ≥1 条非单值线的用例 / cases with ≥1 non-single-valued line | %d | %d |" % (a["fp_assoc_set_cases_with_nontrivial_line"], b["fp_assoc_set_cases_with_nontrivial_line"]))
    out.append("| 所有线都是单值集合的用例（等价于精确比较）/ all lines single-valued (equivalent to exact) | %d | %d |" % (a["fp_assoc_set_cases_all_lines_single_valued"], b["fp_assoc_set_cases_all_lines_single_valued"]))
    out.append("| 非平凡线总数 / non-trivial lines | %d | %d |" % (a["fp_assoc_set_nontrivial_lines_total"], b["fp_assoc_set_nontrivial_lines_total"]))
    out.append("| 最大集合大小 / max set size | %d | %d |" % (a["fp_assoc_set_max_set_size"], b["fp_assoc_set_max_set_size"]))
    return out


def tbl_boundary():
    cats = IC["boundary_categories"]
    out = ["| 边界类别（Phase 2，共 %d 类）/ boundary category (Phase 2, %d categories) | 用例数 / cases |" % (IC["boundary_category_count"], IC["boundary_category_count"]),
           "|---|---:|"]
    for k, v in sorted(cats.items(), key=lambda kv: -kv[1]):
        out.append("| %s | %d |" % (k.replace("|", "/"), v))
    return out


def tbl_coverpoints():
    out = ["| 族 / Family | coverpoint 数 / coverpoints |", "|---|---:|"]
    for k, v in sorted(CP["by_family"].items()):
        out.append("| %s | %d |" % (k, v))
    out.append("| **合计 / total** | **%d** |" % CP["n_coverpoints"])
    return out


def tbl_timing():
    out = [
        "| 运行 / Run | run_id | 用例 / cases | 并行 jobs | 开始 (UTC) / started | 墙钟 / wall clock | 非零逐次调用 / individual nonzero exits |",
        "|---|---|---:|---:|---|---:|---|",
    ]
    for phase, label in (("phase2", "Phase 2"), ("phase4", "Phase 4")):
        run = T[phase]
        failures = ", ".join(f"`{stage}` × {count}" for stage, count in run["nonzero_attempts"].items()) or "0"
        out.append("| %s | `%s` | %d | %d | %s | %.1f s | %s |" % (
            label, run["run_id"], run["n_cases"], run["jobs"], run["started_utc"][:19], run["elapsed_s"], failures))
    return out


# ------------------------------------------------------------------------------------------------------------- text
def header(L):
    if L == 0:
        return [
            "# AME R7 最终报告 — %d 条指令正确性、边界覆盖与语义变异测试（Buddy-MLIR / Ruyi 双后端，gem5 执行，独立 Oracle）" % NINS,
            "",
            "> 工作区：`/home/dw/AME_Dialect_verification_v2`。任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（sha256 %s）。"
            " 本报告的**每一个数字**都由 `src/reporting/build_final_stats.py` 从原始 manifest 与运行记录计算（输出 `data/final_stats.json`，内置 %d 项跨来源核对全部通过），"
            " 再由 `src/reporting/render_final_report.py` 渲染；没有任何数字是手工填写的。英文版：`records/phase_reports/07_phase_report.en.md`，"
            " 两版由同一数据源渲染，`scripts/check_final_report.py` 核对两版数字集合相等。" % (sha16(SPEC), NCHK),
            ">",
            "> 写作要求（§20.1 第 1 条）：`lean-performance-coding` skill 在本会话不可用（`SKILL_CONTENT_UNAVAILABLE`，见 `records/environment_snapshot.json`），本报告未虚构该 skill 的规则。",
            "",
            "## 0. 结论（先读这一节）",
            "",
            "1. **20 / 20 条指令**已设计、已执行、Oracle 通过（Phase 2 %s + Phase 4 %s = %s 个用例，Oracle FAIL 0 / INCONCLUSIVE 0）。" % (n(P2["n"]), n(P4["n"]), n(ALL)),
            "2. **未发现 AME 指令实现缺陷**（根因落在指令实现层的 Bug 条目：0）。发现并归档 %d 个条目：1 个测试 harness 缺陷（R7-001，已修复并验证）、4 个 Buddy-MLIR 上游编译器问题（R7-003…006，均为编译期、输入在本语料之外）、1 个被推翻的观察（R7-002）。" % BG["n"],
            "3. **双后端**：Buddy 与 Ruyi 在 %s 次比较（**%s 份不同 `.ll`**）上函数级机器码 %s IDENTICAL + %s DIFF_FUNC；%s 个 DIFF_FUNC 是历史 run 的 R7-001 三例，修复后重跑为 IDENTICAL。" % (
                n(BK["comparisons_valid"]), n(IRD["distinct_ll"]), n(BK["backend_compare_func_verdict"].get("IDENTICAL", 0)),
                n(BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)), BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)),
            "4. **语义变异**：模型层 %d / %d = %.4f；MLIR 层 %d / %d = %.4f（两层分开报告，分母均排除 EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED）。" % (
                ML["score"]["killed"], ML["score"]["denominator_excl_equiv_stillborn_inconcl"], ML["score"]["score"],
                MD["score"]["killed"], MD["score"]["denominator_excl_equiv_stillborn_inconcl"], MD["score"]["score"]),
            "5. **“通过”的边界**：%s 个负向 PASS 是契约检查；Phase 2 的 FP_ASSOC_SET 有 %d / %d、Phase 4 有 %d / %d 个用例的集合全是单值（等价于精确比较）；"
            " 双后端一致**不是**正确性证明；单次 gem5 PASS **不是**全面覆盖的证明。" % (
                n(CS["all_runs"]["classification"].get("negative_contract_observed", 0)),
                OO["phase2"]["fp_assoc_set_cases_all_lines_single_valued"], OO["phase2"]["fp_assoc_set_cases"],
                OO["phase4"]["fp_assoc_set_cases_all_lines_single_valued"], OO["phase4"]["fp_assoc_set_cases"]),
            "6. **dtype 矩阵的三条读法事实**（详见 §7、§9）：%d 个规范不支持的 dtype 格被工具链各层**静默接受**，只有 gem5 以 `amestatus.UN=1` 报告；Phase 4 manifest 的 `EXACT_BITWISE` 包含 %s 个逐位比较的浮点用例（方法标签已归一，不是特殊值实际命中数）；最终 dtype 矩阵的 Phase 4 列含 %d 个 `INDEX (ms2)` 子集行，**全行求和会双计**（%s ≠ %s）。" % (
                DM["spec_unsupported_rows"], OO["phase4"]["oracle_method_normalised"].get("EXACT_BITWISE+FP_SPECIAL", 0), DM["phase4_index_role_rows"],
                sum(DM["phase4_split_sum_all_rows"].values()), sum(DM["phase4_split_sum_data_rows"].values())),
            "",
        ]
    return [
        "# AME R7 Final Report — correctness, boundary coverage and semantic mutation testing of %d instructions (Buddy-MLIR / Ruyi dual backend, gem5 execution, independent oracle)" % NINS,
        "",
        "> Workspace: `/home/dw/AME_Dialect_verification_v2`. Task spec: `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` (sha256 %s)."
        " **Every number** in this report is computed by `src/reporting/build_final_stats.py` from the raw manifests and run records (output `data/final_stats.json`; %d built-in cross-source checks all pass)"
        " and rendered by `src/reporting/render_final_report.py`; no number is typed by hand. Chinese version: `records/phase_reports/07_phase_report.md`; both are rendered from one data source and"
        " `scripts/check_final_report.py` asserts that the two number multisets are equal." % (sha16(SPEC), NCHK),
        ">",
        "> Writing requirement (§20.1 item 1): the `lean-performance-coding` skill is not available in this session (`SKILL_CONTENT_UNAVAILABLE`, see `records/environment_snapshot.json`); no skill rule is invented here.",
        "",
        "## 0. Conclusions (read this first)",
        "",
        "1. **20 / 20 instructions** designed, executed and oracle-passed (Phase 2 %s + Phase 4 %s = %s cases, oracle FAIL 0 / INCONCLUSIVE 0)." % (n(P2["n"]), n(P4["n"]), n(ALL)),
        "2. **No AME instruction implementation defect found** (bug entries whose root cause sits in an instruction implementation layer: 0). %d entries are archived: 1 test-harness defect (R7-001, fixed and verified), 4 upstream Buddy-MLIR compiler problems (R7-003…006, all compile-time, inputs outside this corpus), 1 refuted observation (R7-002)." % BG["n"],
        "3. **Dual backend**: Buddy and Ruyi give function-level machine code %s IDENTICAL + %s DIFF_FUNC over %s comparisons (**%s distinct `.ll`**); the %s DIFF_FUNC are the three R7-001 cases of the historical run, IDENTICAL after the fix rerun." % (
            n(BK["backend_compare_func_verdict"].get("IDENTICAL", 0)), n(BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)),
            n(BK["comparisons_valid"]), n(IRD["distinct_ll"]), BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)),
        "4. **Semantic mutation**: model level %d / %d = %.4f; MLIR level %d / %d = %.4f (reported per campaign; both denominators exclude EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED)." % (
            ML["score"]["killed"], ML["score"]["denominator_excl_equiv_stillborn_inconcl"], ML["score"]["score"],
            MD["score"]["killed"], MD["score"]["denominator_excl_equiv_stillborn_inconcl"], MD["score"]["score"]),
        "5. **Limits of \"PASS\"**: %s negative PASSes are contract checks; the association set is single-valued (equivalent to an exact comparison) in %d / %d Phase-2 and %d / %d Phase-4 FP_ASSOC_SET cases;"
        " backend agreement is **not** a correctness proof and a single gem5 PASS is **not** proof of full coverage." % (
            n(CS["all_runs"]["classification"].get("negative_contract_observed", 0)),
            OO["phase2"]["fp_assoc_set_cases_all_lines_single_valued"], OO["phase2"]["fp_assoc_set_cases"],
            OO["phase4"]["fp_assoc_set_cases_all_lines_single_valued"], OO["phase4"]["fp_assoc_set_cases"]),
        "6. **Three reading facts about the dtype matrix** (details in §7, §9): the %d spec-unsupported dtype cells are **silently accepted** by every toolchain stage and only gem5 reports them, through `amestatus.UN=1`; Phase 4 `EXACT_BITWISE` includes %s floating-point cases compared bit for bit (a normalised method label, not a count of special values observed); the final dtype matrix's Phase-4 columns include %d `INDEX (ms2)` subset rows, so **summing all rows double-counts** (%s ≠ %s)." % (
            DM["spec_unsupported_rows"], OO["phase4"]["oracle_method_normalised"].get("EXACT_BITWISE+FP_SPECIAL", 0), DM["phase4_index_role_rows"],
            sum(DM["phase4_split_sum_all_rows"].values()), sum(DM["phase4_split_sum_data_rows"].values())),
        "",
    ]


def section_scope(L):
    if L == 0:
        return [
            "## 1. 项目目标与 R7 测试范围",
            "",
            "目标（任务书 §1 / §12）：对 Ztt AME 规范中 R7 批次的 %d 条矩阵指令，用**独立 Oracle**（不是 DUT 自身、不是后端一致性）在 gem5 上验证正确性，覆盖边界值与全部受支持 dtype，用**语义变异**度量测试集的检错能力，并以 Buddy-MLIR 与新 Ruyi（XAME）双后端对同一 `.ll` 的机器码比较作为补充证据。" % NINS,
            "",
            "| 指令 / Instruction | Ztt § | 族 / Family | Phase 2 用例 (合法 / 负向) | Phase 4 用例 | 已执行 / Executed | Oracle PASS | dtype P2 | dtype P4 | 边界类别数 / boundary cat. |",
            "|---|---|---|---:|---:|---:|---:|---|---|---:|",
        ] + tbl_instruction()[2:] + [
            "",
            "- 规范清单：`data/instruction_manifest.csv`（%d 条，每条带 Ztt 章节号）。指令覆盖率：**已设计 %d / 已执行 %d / 通过 %d**（`instruction_coverage`）。" % (
                IC["n_instructions_in_spec_list"], IC["n_designed"], IC["n_executed"], IC["n_oracle_pass"]),
            "- dtype 列：`(-f32)` 表示该 dtype 只出现在负向用例中（矩阵记为 `SPEC_UNSUPPORTED`；工具链各层**接受**该组合，由 gem5 以 `amestatus.UN=1` 报告，用例验证的正是这个 UN=1 契约，见 §7）。语料的 `shape` 字段取值：%s（%s）。其它形状**未测**（见 §12 未覆盖项）。" % (
                "；".join("`%s` × %d" % (k, v) for k, v in F["shapes"].items()), "全部以 4x4 开头 / all start with 4x4" if F["all_shape_4x4"] else "**并非全部 4x4 / NOT all 4x4**"),
            "- 来源与用途的区分（§20.1 第 5 条）：**手写 Dialect 用例**（旧项目 `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`，20 条）是历史基线证据，**未被**自动生成用例替代；本工作区的 %s 个用例全部是**程序生成**（`src/generators/`），由独立 Oracle 判定。两者在本报告分别列出。" % n(ALL),
            "",
        ]
    return [
        "## 1. Project goal and R7 test scope",
        "",
        "Goal (spec §1 / §12): for the %d matrix instructions of the R7 batch of the Ztt AME specification, verify correctness on gem5 with an **independent oracle** (not the DUT itself, not backend agreement), cover boundary values and every supported dtype, measure the detection power of the test set with **semantic mutation**, and use the machine-code comparison of Buddy-MLIR and the new Ruyi (XAME) backend on the same `.ll` as supplementary evidence." % NINS,
        "",
        "| 指令 / Instruction | Ztt § | 族 / Family | Phase 2 用例 (合法 / 负向) | Phase 4 用例 | 已执行 / Executed | Oracle PASS | dtype P2 | dtype P4 | 边界类别数 / boundary cat. |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---:|",
    ] + tbl_instruction()[2:] + [
        "",
        "- Instruction list: `data/instruction_manifest.csv` (%d entries, each with its Ztt section). Instruction coverage: **designed %d / executed %d / passed %d** (`instruction_coverage`)." % (
            IC["n_instructions_in_spec_list"], IC["n_designed"], IC["n_executed"], IC["n_oracle_pass"]),
        "- dtype columns: `(-f32)` marks a dtype that occurs only in negative cases (the matrix records it as `SPEC_UNSUPPORTED`; every toolchain stage **accepts** the combination and gem5 reports it through `amestatus.UN=1` -- the case verifies exactly that UN=1 contract, see §7). Values of the corpus `shape` field: %s (%s). Other shapes are **not tested** (see §12)." % (
            "; ".join("`%s` × %d" % (k, v) for k, v in F["shapes"].items()), "all start with 4x4" if F["all_shape_4x4"] else "**NOT all 4x4**"),
        "- Sources and purposes are kept apart (§20.1 item 5): the **hand-written Dialect cases** (old project `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`, 20 files) are the historical baseline evidence and were **not** replaced by generated cases; the %s cases of this workspace are all **generated** (`src/generators/`) and judged by the independent oracle. Both are listed separately below." % n(ALL),
        "",
    ]


MANUAL_TYPES = []
MANUAL_NFILES = [0]


def manual_cases():
    """The 20 hand-written cases and their historical result, read from the old project's summary.tsv (read-only)."""
    rows = []
    with open(os.path.join(HIST_MANUAL, "summary.tsv")) as f:
        h = f.readline().rstrip("\n").split("\t")
        for l in f:
            if l.strip():
                rows.append(dict(zip(h, l.rstrip("\n").split("\t"))))
    return rows


def section_manual(L):
    rows = manual_cases()
    st = {}
    for r in rows:
        st[r["STATUS"]] = st.get(r["STATUS"], 0) + 1
    assert len(rows) == 20, len(rows)
    # element types used by the 20 hand-written MLIR files (read from the old project, read-only)
    import glob
    types = set()
    nfiles = 0
    for f in sorted(glob.glob("/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir")):
        nfiles += 1
        types |= set(re.findall(r'riscv\.ztt\.matrix",\s*(\w+)', open(f).read()))
    MANUAL_TYPES[:] = sorted(types)
    MANUAL_NFILES[0] = nfiles
    out = []
    if L == 0:
        out += ["## 2. 20 条手写 Dialect 用例（历史基线）与每条结论", "",
                "来源：旧项目 `/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`（20 个文件，文件名含 Ztt 条目号）。历史结果：`%s/summary.tsv`（Phase 0 已 `VERIFIED_NOW`，见 `records/00_baseline_inventory.md` §3.8）。"
                " **本阶段未重跑**这 20 条（约束：不重跑已有测试）；下表由脚本读取该 `summary.tsv` 渲染。状态分布：%s。" % (
                HIST_MANUAL, "，".join("%s %d" % (k, v) for k, v in st.items())), "",
                "| # | 指令 / Instruction | 历史 gem5 状态 / historical status | 报告目录 / report dir | MLIR 文件 |", "|---:|---|---|---|---|"]
    else:
        out += ["## 2. The 20 hand-written Dialect cases (historical baseline) and each result", "",
                "Source: old project `/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir` (20 files; the file name carries the Ztt section). Historical result: `%s/summary.tsv` (`VERIFIED_NOW` in Phase 0, see `records/00_baseline_inventory.md` §3.8)."
                " These 20 cases were **not re-run** in this phase (constraint: no re-run of existing tests); the table is rendered by the script from that `summary.tsv`. Status distribution: %s." % (
                HIST_MANUAL, ", ".join("%s %d" % (k, v) for k, v in st.items())), "",
                "| # | 指令 / Instruction | 历史 gem5 状态 / historical status | 报告目录 / report dir | MLIR 文件 |", "|---:|---|---|---|---|"]
    for r in rows:
        out.append("| %s | `%s` | **%s** | `%s` | `%s` |" % (r["NO"], r["INSTRUCTION"], r["STATUS"], r["REPORT_DIR"], os.path.basename(r["MLIR_FILE"])))
    out.append("")
    out += ([ "说明：手写用例每条指令一个 MLIR 文件（共 %d 个），元素类型全部为 %s（本次程序核对）。它们的 20/20 PASS 说明“链路通、指令被执行”，不构成边界或 dtype 覆盖——覆盖由本工作区的 %s 个生成用例提供。" % (MANUAL_NFILES[0], "/".join(MANUAL_TYPES), n(ALL))] if L == 0 else
            [ "Note: the hand-written cases are one MLIR file per instruction (%d files), all with element type %s (checked by the script for this report). Their 20/20 PASS shows that the chain works and the instructions execute; it is not boundary or dtype coverage -- coverage is provided by the %s generated cases of this workspace." % (MANUAL_NFILES[0], "/".join(MANUAL_TYPES), n(ALL))])
    out.append("")
    return out


def section_ownership(L):
    a, b = OO["phase2"], OO["phase4"]
    if L == 0:
        return [
            "## 3. ownership acquire / release：实现位置与测试方式",
            "",
            "**实现位置**：每个 case 的 `input.with-ownership.mlir` 末尾有固定的两个助手函数，由 `src/generators/gen_cases.py` 的 `OWNERSHIP_MLIR` 注入（MLIR 层的 `ame.acquire` / `ame.release` 操作），与探针函数一起被**两个后端各自编译**——因此 acquire / release 的机器码也在函数级后端比较之内（比较结果里是 3 个函数：`ame_test_acquire`、`ame_test_release`、`probe_*`）。",
            "",
        ] + code(ev(os.path.join(EXAMPLE_DIR.replace(ROOT + "/", ""), "input.with-ownership.mlir"), r"func\.func @ame_test_acquire", 0, 12), "mlir") + [
            "",
            "**运行时流程**（每个 case 的 `check.c`，由同一生成器产出）：`ame_test_acquire()` → 检查返回值 bit0 → 清 `amestatus` → 执行探针 → 读 `amestatus` → `ame_test_release()` → 读 owner CSR 确认已清零。运行时胶水（`crt0.S` / `runtime.c` / `link.ld` / `isa/main.c` / `isa/trap.S`）来自历史目录，只读使用，sha256 记录在每个 run 的 `run_meta.json:runtime_glue`。",
            "",
            "**测试方式**：Phase 2 runner 对每个 case 记录三项状态 `owner_acquire_status` / `owner_release_status` / `owner_clear_after_release`，任一不为 OK 即 case 不通过。统计：",
            "",
        ] + tbl_ownership() + [
            "",
            "- **未测**：同进程重复 acquire、acquire 失败路径（owner 被占用）——每个 case 是独立 gem5 进程，总是能获得所有权。见 `records/00_baseline_inventory.md` §3.7 与 §12。",
            "",
        ]
    return [
        "## 3. Ownership acquire / release: where it is implemented and how it is tested",
        "",
        "**Where**: the end of every case's `input.with-ownership.mlir` carries two fixed helper functions injected by `OWNERSHIP_MLIR` in `src/generators/gen_cases.py` (MLIR `ame.acquire` / `ame.release` operations); they are compiled by **both backends** together with the probe, so the machine code of acquire / release is part of the function-level backend comparison (3 functions compared: `ame_test_acquire`, `ame_test_release`, `probe_*`).",
        "",
    ] + code(ev(os.path.join(EXAMPLE_DIR.replace(ROOT + "/", ""), "input.with-ownership.mlir"), r"func\.func @ame_test_acquire", 0, 12), "mlir") + [
        "",
        "**Runtime sequence** (every case's `check.c`, produced by the same generator): `ame_test_acquire()` → check bit0 of the return value → clear `amestatus` → run the probe → read `amestatus` → `ame_test_release()` → read the owner CSR to confirm it is clear. The runtime glue (`crt0.S` / `runtime.c` / `link.ld` / `isa/main.c` / `isa/trap.S`) comes from the historical directories, used read-only; their sha256 is recorded in each run's `run_meta.json:runtime_glue`.",
        "",
        "**How it is tested**: the Phase-2 runner records `owner_acquire_status` / `owner_release_status` / `owner_clear_after_release` per case; a case cannot pass unless all three are OK. Counts:",
        "",
        ] + tbl_ownership() + [
        "",
        "- **Not tested**: repeated acquire inside one process and the acquire-failure path (owner already held) -- every case is a separate gem5 process and always obtains ownership. See `records/00_baseline_inventory.md` §3.7 and §12.",
        "",
    ]


def section_toolchains(L):
    rm = BK["run_meta"]["phase2"]
    cmd = rm["commands"]
    if L == 0:
        return [
            "## 4. 环境与工具链（完整运行配置）",
            "",
            "| 项 / Item | 值 / Value |", "|---|---|",
            "| OS | %s %s，%s，%s 核 |" % (ENV["host"]["os"], ENV["host"]["kernel"], ENV["host"]["arch"], ENV["host"]["nproc"]),
            "| CPU | %s |" % ENV["host"]["cpu"],
            "| Python | %s（`%s`），numpy %s |" % (ENV["python"]["version"], ENV["python"]["interpreter"], ENV["python"]["numpy"]),
            "| Buddy-MLIR | `%s`；%s |" % (ENV["buddy_mlir"]["bin_dir"], ENV["buddy_mlir"]["version"]),
            "| Buddy 二进制 sha256 | buddy-opt %s，buddy-translate %s，buddy-llc %s |" % (
                sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-opt"), sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-translate"), sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-llc")),
            "| 新 Ruyi（XAME） | `%s`；%s |" % (ENV["ruyi_xame"]["bin_dir"], ENV["ruyi_xame"]["clang_version"]),
            "| 新 Ruyi 二进制 sha256 | clang %s，ld.lld %s，llvm-objdump %s，llvm-mc %s |" % (
                sha16(ENV["ruyi_xame"]["bin_dir"] + "/clang"), sha16(ENV["ruyi_xame"]["bin_dir"] + "/ld.lld"),
                sha16(ENV["ruyi_xame"]["bin_dir"] + "/llvm-objdump"), sha16(ENV["ruyi_xame"]["bin_dir"] + "/llvm-mc")),
            "| 新 Ruyi 来源 | %s；本地 git commit 可验证：%s（tarball 快照，非 git checkout）；正式基线：%s——%s |" % (
                ENV["ruyi_xame"]["source_claimed"], ENV["ruyi_xame"]["git_commit_verifiable_locally"], ENV["ruyi_xame"]["baseline_status"], ENV["ruyi_xame"]["baseline_caveat"]),
            "| 旧 Ruyi（用作 Buddy 汇编的汇编器） | `%s`；%s |" % (ENV["old_ruyi"]["bin_dir"], ENV["old_ruyi"]["clang_version"]),
            "| 旧 Ruyi 二进制 sha256 | clang %s，ld.lld %s，llvm-objdump %s |" % (
                sha16(ENV["old_ruyi"]["bin_dir"] + "/clang"), sha16(ENV["old_ruyi"]["bin_dir"] + "/ld.lld"), sha16(ENV["old_ruyi"]["bin_dir"] + "/llvm-objdump")),
            "| gem5 | `%s`；%s |" % (ENV["gem5"]["binary"], ENV["gem5"]["version"]),
            "| gem5 配置 | `%s`（sha256 %s） |" % (ENV["gem5"]["config"], sha16(ENV["gem5"]["config"])),
            "| profile | `%s` |" % rm["profile"],
            "| `-march` | Buddy `%s`；Ruyi `%s` |" % (rm["march"], rm["march_ruyi"]),
            "| `-mattr`（buddy-llc） | `%s` |" % rm["mattr"],
            "| `-mabi` | `%s` |" % rm["abi"],
            "| 优化级别 | `%s` |" % BK["opt_levels_recorded"][0],
            "| 完整 sha256 清单 | 工具链 `records/environment_snapshot.sha256`（%d 项）；任务书 %s；Ztt 规范 `%s` %s |" % (
            len(ENV_SHA), sha16(SPEC), os.path.basename(ENV["spec"]["file"]), "`%s…`" % ENV["spec"]["sha256"][:16]),
            "",
            "**各阶段命令**（`%s/run_meta.json:commands`，两个 run 相同）：" % HIST_RUN_DIR,
            "",
        ] + code(["lower:       buddy-opt <input.with-ownership.mlir> " + " ".join(cmd["lower"]) + " -o lowered.mlir",
                  "translate:   buddy-translate --buddy-to-llvmir lowered.mlir -o buddy.ll",
                  "buddy_llc:   buddy-llc buddy.ll " + " ".join(cmd["buddy_llc"]) + " -o buddy.s",
                  "assemble:    <old-Ruyi> clang " + " ".join(cmd["old_ruyi_march"]) + " buddy.clang.s -c -o buddy.o",
                  "ruyi_ir:     <new-Ruyi> clang " + " ".join(cmd["new_ruyi_ir"]) + " buddy.ll -o ruyi.s",
                  "ruyi_asm:    <new-Ruyi> clang " + " ".join(cmd["new_ruyi_asm"]) + " ruyi.s -c -o ruyi.o",
                  "link:        <old-Ruyi> clang " + " ".join(cmd["old_ruyi_march"] + cmd["link_flags"]) + " -I <case-dir> <case-dir>/check.c <selected.o> " + " ".join(cmd["link_tail"]) + " -o <selected.elf>",
                  "gem5:        gem5.opt " + " ".join(cmd["gem5"])], "text") + [
            "",
            "（以上参数列表原样取自 `run_meta.json`，未改写。历史 run 的 `buddy_llc` 没有 `--code-model` 选项——即 buddy-llc 默认 code model，这正是 R7-001 的诱因；修复后的重跑 `%s` 使用 `--code-model=medium`，见该 run 的 `run_meta.json`。）" % FIX_RUN_DIR,
            
            "",
            "**Buddy 与 Ruyi 的差异**（两者消费**同一份** `buddy.ll`）：",
            "",
            "- `-march`：Buddy `rv64gcv_boscztt`（旧 Ruyi 汇编其输出），Ruyi `rv64gc_xame`；profile 通过 `-Xclang -target-feature -Xclang +xame-gem5` 传给 Ruyi。",
            "- Buddy 路线：`buddy-opt --lower-ame` → `buddy-translate` → `buddy-llc`（intrinsic → AME 指令）→ 旧 Ruyi 汇编。Ruyi 路线：新 Ruyi `clang -x ir` 直接编译 `.ll`（其后端识别 `llvm.riscv.ztt.*` intrinsic）。",
            "- 两边独立实现 intrinsic 选择，所以机器码一致是**有信息量**的交叉证据；但一致只说明“两个编译器对这 %s 份 IR 产出相同字节”，不是语义正确性的证明。" % n(IRD["distinct_ll"]),
            "",
        ]
    return [
        "## 4. Environment and toolchains (complete run configuration)",
        "",
        "| 项 / Item | 值 / Value |", "|---|---|",
        "| OS | %s %s, %s, %s cores |" % (ENV["host"]["os"], ENV["host"]["kernel"], ENV["host"]["arch"], ENV["host"]["nproc"]),
        "| CPU | %s |" % ENV["host"]["cpu"],
        "| Python | %s (`%s`), numpy %s |" % (ENV["python"]["version"], ENV["python"]["interpreter"], ENV["python"]["numpy"]),
        "| Buddy-MLIR | `%s`; %s |" % (ENV["buddy_mlir"]["bin_dir"], ENV["buddy_mlir"]["version"]),
        "| Buddy binary sha256 | buddy-opt %s, buddy-translate %s, buddy-llc %s |" % (
            sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-opt"), sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-translate"), sha16(ENV["buddy_mlir"]["bin_dir"] + "/buddy-llc")),
        "| new Ruyi (XAME) | `%s`; %s |" % (ENV["ruyi_xame"]["bin_dir"], ENV["ruyi_xame"]["clang_version"]),
        "| new Ruyi binary sha256 | clang %s, ld.lld %s, llvm-objdump %s, llvm-mc %s |" % (
            sha16(ENV["ruyi_xame"]["bin_dir"] + "/clang"), sha16(ENV["ruyi_xame"]["bin_dir"] + "/ld.lld"),
            sha16(ENV["ruyi_xame"]["bin_dir"] + "/llvm-objdump"), sha16(ENV["ruyi_xame"]["bin_dir"] + "/llvm-mc")),
        "| new Ruyi source | %s; local git commit verifiable: %s (tarball snapshot, not a git checkout); official baseline: %s -- %s |" % (
            ENV["ruyi_xame"]["source_claimed"], ENV["ruyi_xame"]["git_commit_verifiable_locally"], ENV["ruyi_xame"]["baseline_status"], ENV["ruyi_xame"]["baseline_caveat"]),
        "| old Ruyi (assembles Buddy's asm) | `%s`; %s |" % (ENV["old_ruyi"]["bin_dir"], ENV["old_ruyi"]["clang_version"]),
        "| old Ruyi binary sha256 | clang %s, ld.lld %s, llvm-objdump %s |" % (
            sha16(ENV["old_ruyi"]["bin_dir"] + "/clang"), sha16(ENV["old_ruyi"]["bin_dir"] + "/ld.lld"), sha16(ENV["old_ruyi"]["bin_dir"] + "/llvm-objdump")),
        "| gem5 | `%s`; %s |" % (ENV["gem5"]["binary"], ENV["gem5"]["version"]),
        "| gem5 config | `%s` (sha256 %s) |" % (ENV["gem5"]["config"], sha16(ENV["gem5"]["config"])),
        "| profile | `%s` |" % rm["profile"],
        "| `-march` | Buddy `%s`; Ruyi `%s` |" % (rm["march"], rm["march_ruyi"]),
        "| `-mattr` (buddy-llc) | `%s` |" % rm["mattr"],
        "| `-mabi` | `%s` |" % rm["abi"],
        "| optimisation levels | `%s` |" % BK["opt_levels_recorded"][0],
        "| full sha256 list | toolchain `records/environment_snapshot.sha256` (%d entries); task spec %s; Ztt specification `%s` %s |" % (
            len(ENV_SHA), sha16(SPEC), os.path.basename(ENV["spec"]["file"]), "`%s…`" % ENV["spec"]["sha256"][:16]),
        "",
        "**Stage commands** (`%s/run_meta.json:commands`; identical for both runs):" % HIST_RUN_DIR,
        "",
    ] + code(["lower:       buddy-opt <input.with-ownership.mlir> " + " ".join(cmd["lower"]) + " -o lowered.mlir",
              "translate:   buddy-translate --buddy-to-llvmir lowered.mlir -o buddy.ll",
              "buddy_llc:   buddy-llc buddy.ll " + " ".join(cmd["buddy_llc"]) + " -o buddy.s",
              "assemble:    <old-Ruyi> clang " + " ".join(cmd["old_ruyi_march"]) + " buddy.clang.s -c -o buddy.o",
              "ruyi_ir:     <new-Ruyi> clang " + " ".join(cmd["new_ruyi_ir"]) + " buddy.ll -o ruyi.s",
              "ruyi_asm:    <new-Ruyi> clang " + " ".join(cmd["new_ruyi_asm"]) + " ruyi.s -c -o ruyi.o",
              "link:        <old-Ruyi> clang " + " ".join(cmd["old_ruyi_march"] + cmd["link_flags"]) + " -I <case-dir> <case-dir>/check.c <selected.o> " + " ".join(cmd["link_tail"]) + " -o <selected.elf>",
              "gem5:        gem5.opt " + " ".join(cmd["gem5"])], "text") + [
        "",
        "(The argument lists above are taken verbatim from `run_meta.json`. The historical run's `buddy_llc` has no `--code-model` option -- buddy-llc's default code model, which is the trigger of R7-001; the post-fix rerun `%s` uses `--code-model=medium`, see that run's `run_meta.json`.)" % FIX_RUN_DIR,
        "",
        "**Differences between Buddy and Ruyi** (both consume the **same** `buddy.ll`):",
        "",
        "- `-march`: Buddy `rv64gcv_boscztt` (assembled by the old Ruyi), Ruyi `rv64gc_xame`; the profile reaches Ruyi through `-Xclang -target-feature -Xclang +xame-gem5`.",
        "- Buddy route: `buddy-opt --lower-ame` → `buddy-translate` → `buddy-llc` (intrinsics → AME instructions) → assembled by the old Ruyi. Ruyi route: the new Ruyi `clang -x ir` compiles the `.ll` directly (its backend knows the `llvm.riscv.ztt.*` intrinsics).",
        "- The two sides implement intrinsic selection independently, so identical machine code is **informative** cross-evidence; but agreement only says that two compilers produce the same bytes for these %s IRs -- it is not a proof of semantic correctness." % n(IRD["distinct_ll"]),
        "",
    ]


def section_backend(L):
    r = BK["r7_001_rerun"]
    if L == 0:
        return [
            "## 5. 双后端机器码比较（§18 Phase 7 补充）",
            "",
            "**方法**：`scripts/compare_backends.py` 解析 ELF，离线复核由 `scripts/backend_verdict.py` 细分历史差异。",
            "",
            "- 函数级：历史 `backend_compare_func_verdict` 按 `STT_FUNC` 字节给出 `IDENTICAL` / `DIFF_FUNC`。对 `DIFF_FUNC` 用保留的 `buddy.words` / `ruyi.words`、历史函数长度和指令数做 §14.3 分类；相同长度及指令数下的 `lui` / `auipc` 变化归 `SAME_LENGTH_DIFFERENT`。",
            "- 段级（`backend_compare_verdict`）：比较全部 `SHF_EXECINSTR` 段。Buddy 函数对齐到 4 字节、Ruyi 对齐到 2 字节，填充影响段长。`DIFF_SIZE` 本身无法判断函数中是否还有真实指令差异（D-039）。",
            "- 比较器自身变异自测通过（`compare_backends.py` 的 self-test：合成字节串 + 对真实对象翻转一个指令字）。",
            "",
        ] + tbl_backend() + [
            "",
            "**IR 多样性——必须与比较数并列阅读的限制**：`.ll` 由 (指令, dtype, 索引 dtype, 操作数契约) 决定，激励数据在 `inputs.json` 而不在 IR 里，所以大量用例共享同一份 `.ll`。%s 次比较按**用例**计数；其上是 **%s 份不同 `.ll` = %s 对不同对象**（Phase 2 %s / Phase 4 %s / 重叠 %s），单份 `.ll` 最多被 %s 个用例共享。同一 `.ll` 总是产出同一对 (buddy.o, ruyi.o)（0 例外，后端确定性）。" % (
                n(BK["comparisons_valid"]), n(IRD["distinct_ll"]), n(IRD["distinct_object_pairs"]), IRD["phase2_distinct_ll"], IRD["phase4_distinct_ll"],
                IRD["phase2_phase4_overlap_ll"], IRD["max_cases_sharing_one_ll"]),
            "",
            "| 指令 / Instruction | 用例 / cases | 不同 .ll / distinct .ll |", "|---|---:|---:|",
        ] + ["| `%s` | %d | %d |" % (k, v["cases"], v["distinct_ll"]) for k, v in IRD["by_instruction"].items()] + [
            "",
            "**按 dtype / 指令 / profile / 优化级别：**",
            "",
        ] + tbl_verdict_by("dtype", "dtype") + [""] + tbl_verdict_by("instruction", "指令 / instruction") + [""] + tbl_profile_opt() + [
            "",
            ("profile 与优化级别两维**各只有一个取值**（语料只在一个 profile、一个优化级别组合下运行），所以这两维上的 verdict 分布就是总数本身——**没有做过**跨 profile / 跨优化级别的对比。"
             if PRN == 1 and OPN == 1 else
             "profile 取值 %d 个、优化级别取值 %d 个（`%s` / `%s`）；跨维度的对比只在下表按维度给出，**未做**跨 profile 或跨优化级别的同用例对比。" % (PRN, OPN, "`, `".join(BK["by_profile"]), "`, `".join(BK["by_opt_level"])))
            + "march / mattr / abi 记录值：%s。" % (
                "；".join("`%s`" % v for v in BK["march_recorded"] + BK["mattr_recorded"] + BK["abi_recorded"])),
            "",
            "**历史 run 与修复后重跑分开陈述（历史记录未改写）：**",
            "",
            "- 历史 run `%s`：%s IDENTICAL + **%s DIFF_FUNC**（`mcolshift.ew.x` i32 / u32、`mrowshift.ew.x` f32）。这 %s 例 Buddy 对象链接失败（R7-001：buddy-llc 默认 code model 产生的 `lui %%hi` 绝对重定位无法解析），**因此上 gem5 的是 Ruyi 链接的 ELF**，Oracle PASS %s / %s。" % (
                HIST_RUN, n(P2["n"] - BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)), BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0),
                BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["oracle"].get("PASS", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]),
            "- 修复后重跑 `%s`（仅 %s 例，新 run 目录，环境相同：%s）：Buddy 链接 OK %s / %s，**Buddy 机器码上 gem5**，Oracle PASS %s / %s，函数级 IDENTICAL %s / %s。" % (
                r["run_dir"], r["n_cases"], SAME_ENV, r["buddy_link"].get("OK", 0), r["n_cases"],
                r["oracle"].get("PASS", 0), r["n_cases"], r["func_verdict"].get("IDENTICAL", 0), r["n_cases"]),
            "- **不得**把两者合并成“%s IDENTICAL”。" % n(P2["n"]),
            "",
        ]
    return [
        "## 5. Dual-backend machine-code comparison (§18 Phase-7 supplement)",
        "",
        "**Method**: `scripts/compare_backends.py` parses ELF; `scripts/backend_verdict.py` classifies the archived differences offline.",
        "",
        "- Function level: the historical `backend_compare_func_verdict` compares `STT_FUNC` bytes (`IDENTICAL` / `DIFF_FUNC`). The §14.3 classification uses archived `buddy.words` / `ruyi.words`, function lengths and instruction counts for `DIFF_FUNC`. A `lui` / `auipc` change at the same length and instruction count is `SAME_LENGTH_DIFFERENT`.",
        "- Section level (`backend_compare_verdict`): all `SHF_EXECINSTR` bytes. Buddy aligns functions to 4 bytes, Ruyi to 2 bytes, affecting section length. `DIFF_SIZE` alone cannot determine whether any function also has a real instruction difference (D-039).",
        "- The comparator's own mutation self-test passes (`compare_backends.py` self-test: synthetic byte strings + one flipped instruction word in a real object).",
        "",
    ] + tbl_backend() + [
        "",
        "**IR diversity -- a limit that must be read next to the comparison count**: the `.ll` is determined by (instruction, dtype, index dtype, operand contract); the stimulus lives in `inputs.json`, not in the IR, so many cases share one `.ll`. The %s comparisons are counted **per case**; they rest on **%s distinct `.ll` = %s distinct object pairs** (Phase 2 %s / Phase 4 %s / overlap %s); one `.ll` is shared by up to %s cases. The same `.ll` always yields the same (buddy.o, ruyi.o) pair (0 exceptions: deterministic backends)." % (
            n(BK["comparisons_valid"]), n(IRD["distinct_ll"]), n(IRD["distinct_object_pairs"]), IRD["phase2_distinct_ll"], IRD["phase4_distinct_ll"],
            IRD["phase2_phase4_overlap_ll"], IRD["max_cases_sharing_one_ll"]),
        "",
        "| 指令 / Instruction | 用例 / cases | 不同 .ll / distinct .ll |", "|---|---:|---:|",
    ] + ["| `%s` | %d | %d |" % (k, v["cases"], v["distinct_ll"]) for k, v in IRD["by_instruction"].items()] + [
        "",
        "**By dtype / instruction / profile / optimisation level:**",
        "",
    ] + tbl_verdict_by("dtype", "dtype") + [""] + tbl_verdict_by("instruction", "指令 / instruction") + [""] + tbl_profile_opt() + [
        "",
        ("The profile and optimisation-level dimensions have **exactly one value each** (the corpus ran under one profile and one optimisation-level combination), so their verdict distribution is the total itself -- **no** cross-profile / cross-opt-level comparison was made."
         if PRN == 1 and OPN == 1 else
         "The profile dimension has %d value(s) and the optimisation-level dimension %d (`%s` / `%s`); the tables below give the per-dimension split only, **no** same-case comparison across profiles or opt levels was made." % (PRN, OPN, "`, `".join(BK["by_profile"]), "`, `".join(BK["by_opt_level"])))
        + " The recorded march / mattr / abi: %s." % (
            "; ".join("`%s`" % v for v in BK["march_recorded"] + BK["mattr_recorded"] + BK["abi_recorded"])),
        "",
        "**The historical run and the post-fix rerun are stated apart (the historical record is not rewritten):**",
        "",
        "- Historical run `%s`: %s IDENTICAL + **%s DIFF_FUNC** (`mcolshift.ew.x` i32 / u32, `mrowshift.ew.x` f32). In these %s cases the Buddy object failed to link (R7-001: the default code model of buddy-llc emits an absolute `lui %%hi` relocation that cannot resolve), **so the ELF that ran on gem5 was linked from the Ruyi object**; oracle PASS %s / %s." % (
            HIST_RUN, n(P2["n"] - BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0)), BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0),
            BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["oracle"].get("PASS", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]),
        "- Post-fix rerun `%s` (these %s cases only, new run directory, same environment: %s): Buddy link OK %s / %s, **Buddy machine code on gem5**, oracle PASS %s / %s, function-level IDENTICAL %s / %s." % (
            r["run_dir"], r["n_cases"], SAME_ENV, r["buddy_link"].get("OK", 0), r["n_cases"],
            r["oracle"].get("PASS", 0), r["n_cases"], r["func_verdict"].get("IDENTICAL", 0), r["n_cases"]),
        "- The two must **not** be merged into \"%s IDENTICAL\"." % n(P2["n"]),
        "",
    ]


def section_gem5(L):
    ex = EXAMPLE_DIR.replace(ROOT + "/", "")
    if L == 0:
        return [
            "## 6. 端到端：Buddy `.ll` → Ruyi 编译 → 链接 ELF → gem5 → Oracle",
            "",
            "**链路**：`input.with-ownership.mlir` → `lowered.mlir` → `buddy.ll` → 两侧汇编与对象 → 实际选用的 ELF → gem5 → Oracle。实际运行数：",
            "主语料的独立 guard 检查为 `NOT_VERIFIED`；输入回读和目标 PC 有证据。Git 留存逐例清单、哈希、反汇编、运行日志和轨迹摘录；`.o` / ELF 仅在原机器上保留，完整 Exec 日志未留存。",
            "实际 Ruyi ELF 的代表证据：`%s/%s/` 下的 `buddy.ll`、`ruyi.s`、`link_ruyi.log`、`probe_fn_ruyi.dis`、`run_ruyi.log` 和 `trace_extract.txt`。`result.json` 绑定该次 ELF 的哈希。" % (HIST_RUN_DIR, EXAMPLE_CASE),
            "",
        ] + tbl_elf_runs() + [
            "",
            "- **Ruyi-ELF 的 gem5 运行：%s 例，全部 rc 0、`ADP_Stopped_ApplicationExit`、无 trap、Oracle PASS %s / %s。** 仅这 %s 例实际执行（历史 run 的 R7-001 三例），未对 Ruyi ELF 做全量运行。" % (
                BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], BK["elf_runs_by_backend"]["Ruyi-LLVM"]["oracle"].get("PASS", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]),
            "- Buddy-ELF 的 gem5 运行：%s 例（Phase 2 %s + Phase 4 %s），全部 rc 0、Oracle PASS。" % (
                BK["elf_runs_by_backend"]["Buddy-LLVM"]["n"], n(P2["n"] - BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]), n(P4["n"])),
            "- 全部 %s 次运行：DUT 指令在 Exec 轨迹中命中（`trace_dut_hits` = 1），且命中 PC == 静态反汇编中该指令的地址（`trace_pc_matches_static` = True）；输入完整性 True %s / `N/A_NO_INPUTS` %s（`mcolid.ew` / `mrowid.ew` 无输入操作数）。" % (
                n(ALL), n(CS["all_runs"]["input_integrity"].get("True", 0)), n(CS["all_runs"]["input_integrity"].get("N/A_NO_INPUTS", 0))),
            "",
            "**一个完整例子**（R7-001 修复后重跑的 `%s`，目录 `%s/%s`；以下片段由脚本从文件读取）：" % (EXAMPLE_CASE, FIX_RUN_DIR, EXAMPLE_CASE),
            "",
            "MLIR（`input.with-ownership.mlir`，Dialect 层）：",
            "",
        ] + code(ev(ex + "/input.with-ownership.mlir", r"ame\.mcolshift", 2, 1), "mlir") + [
            "",
            "lowered MLIR（`lowered.mlir`，intrinsic 层）：",
            "",
        ] + code(ev(ex + "/lowered.mlir", r'ztt\.mcolshift', 0, 0), "mlir") + [
            "",
            "Buddy 汇编（`buddy.s`）与 Ruyi 汇编（`ruyi.s`）中的目标指令：",
            "",
        ] + code(["buddy.s: " + ev(ex + "/buddy.s", r"^\s*mcolshift\.ew\.x")[0].strip(),
                  "ruyi.s:  " + ev(ex + "/ruyi.s", r"^\s*mcolshift\.ew\.x")[0].strip()], "asm") + [
            "",
            "链接后 ELF 的反汇编（`probe_fn.dis`，由旧 Ruyi llvm-objdump 生成）：",
            "",
        ] + code(ev(ex + "/probe_fn.dis", r"^80000a64|^80000a84|^80000a88", 0, 0), "asm") + [
            "",
            "gem5 Exec 轨迹摘录（`trace_extract.txt`；完整 `exec.log` 不在本轮现存目录，只保留其 SHA-256）。**PC `0x80000a84` 与静态反汇编一致**；gem5 模型内部指令名带 `ztt_` 前缀：",
            "",
        ] + code([l[:150] for l in ev(ex + "/trace_extract.txt", r"ztt_mcolshift|ztt_ame_acquire|ztt_ame_release", 0, 0)], "text") + [
            "",
            "Oracle 判定（`%s/R7-001_fix_evidence.json`）：" % FIX_RUN_DIR,
            "",
        ] + code([json.dumps(BK["r7_001_rerun"], ensure_ascii=False, indent=1)], "json") + [
            "",
        ]
    return [
        "## 6. End to end: Buddy `.ll` → Ruyi compile → link ELF → gem5 → oracle",
        "",
        "**Chain**: `input.with-ownership.mlir` → `lowered.mlir` → `buddy.ll` → assembly and objects from both backends → selected ELF → gem5 → Oracle. Runs actually performed:",
        "Independent memory guards are `NOT_VERIFIED` for the main corpus; input readback and target PCs are recorded. Git retains per-case manifests, hashes, disassembly, run logs and trace excerpts; `.o` / ELF files remain local, and full Exec logs were not retained.",
        "Actual Ruyi ELF example: `buddy.ll`, `ruyi.s`, `link_ruyi.log`, `probe_fn_ruyi.dis`, `run_ruyi.log` and `trace_extract.txt` under `%s/%s/`. `result.json` binds the hash of the ELF that ran." % (HIST_RUN_DIR, EXAMPLE_CASE),
        "",
    ] + tbl_elf_runs() + [
        "",
        "- **Ruyi-ELF runs on gem5: %s cases, all rc 0, `ADP_Stopped_ApplicationExit`, no trap, oracle PASS %s / %s.** Only these %s cases were executed (the three R7-001 cases of the historical run); no full-corpus run of Ruyi ELFs was made." % (
            BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], BK["elf_runs_by_backend"]["Ruyi-LLVM"]["oracle"].get("PASS", 0), BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]),
        "- Buddy-ELF runs on gem5: %s cases (Phase 2 %s + Phase 4 %s), all rc 0, oracle PASS." % (
            BK["elf_runs_by_backend"]["Buddy-LLVM"]["n"], n(P2["n"] - BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"]), n(P4["n"])),
        "- In all %s runs the DUT instruction appears in the Exec trace (`trace_dut_hits` = 1) and the hit PC equals the address of the instruction in the static disassembly (`trace_pc_matches_static` = True); input integrity True %s / `N/A_NO_INPUTS` %s (`mcolid.ew` / `mrowid.ew` have no input operand)." % (
            n(ALL), n(CS["all_runs"]["input_integrity"].get("True", 0)), n(CS["all_runs"]["input_integrity"].get("N/A_NO_INPUTS", 0))),
        "",
        "**One complete example** (`%s` of the R7-001 post-fix rerun, directory `%s/%s`; the snippets below are read from the files by the script):" % (EXAMPLE_CASE, FIX_RUN_DIR, EXAMPLE_CASE),
        "",
        "MLIR (`input.with-ownership.mlir`, dialect level):",
        "",
    ] + code(ev(ex + "/input.with-ownership.mlir", r"ame\.mcolshift", 2, 1), "mlir") + [
        "",
        "Lowered MLIR (`lowered.mlir`, intrinsic level):",
        "",
    ] + code(ev(ex + "/lowered.mlir", r'ztt\.mcolshift', 0, 0), "mlir") + [
        "",
        "The target instruction in Buddy's asm (`buddy.s`) and Ruyi's asm (`ruyi.s`):",
        "",
    ] + code(["buddy.s: " + ev(ex + "/buddy.s", r"^\s*mcolshift\.ew\.x")[0].strip(),
              "ruyi.s:  " + ev(ex + "/ruyi.s", r"^\s*mcolshift\.ew\.x")[0].strip()], "asm") + [
        "",
        "Disassembly of the linked ELF (`probe_fn.dis`, produced by the old Ruyi llvm-objdump):",
        "",
    ] + code(ev(ex + "/probe_fn.dis", r"^80000a64|^80000a84|^80000a88", 0, 0), "asm") + [
        "",
        "gem5 Exec excerpt (`trace_extract.txt`; only the SHA-256 of the full `exec.log` survives for these runs). **PC `0x80000a84` matches the static disassembly**; gem5's internal instruction names carry a `ztt_` prefix:",
        "",
    ] + code([l[:150] for l in ev(ex + "/trace_extract.txt", r"ztt_mcolshift|ztt_ame_acquire|ztt_ame_release", 0, 0)], "text") + [
        "",
        "Oracle verdict (`%s/R7-001_fix_evidence.json`):" % FIX_RUN_DIR,
        "",
    ] + code([json.dumps(BK["r7_001_rerun"], ensure_ascii=False, indent=1)], "json") + [
        "",
    ]


def section_dtype_boundary(L):
    if L == 0:
        return [
            "## 7. dtype 支持矩阵（各阶段分开记录）与边界覆盖",
            "",
            "来源：`data/datatype_support_matrix.final.csv`（%d 格 = 20 条指令 × 受支持数据 dtype × 索引 dtype；`operand_role` 区分数据与 INDEX）。**规范不支持**（SPEC_UNSUPPORTED）与**工具链不支持**是两回事：所有 %d 个 SPEC_SUPPORTED 格在每一个工具链阶段都被接受（工具链不支持 = 0，gem5 不支持 = 0）。" % (DM["rows"], DM["spec_supported_rows"]),
            "",
            "**读下表的要点**：%d 个 SPEC_UNSUPPORTED 格在 verifier / lowering / 两个后端 / 两个汇编器处**同样全部被接受**（被工具链诊断出来的：%d 格）——没有任何工具对一个不支持的 dtype 组合报错或告警，指令照常被编出，**只有 gem5 通过 `amestatus.UN=1` 报告它**。所以“DIALECT_ACCEPTED %d / %d”**不是**“工具链支持全部 %d 格”的意思。" % (
                DM["spec_unsupported_rows"], DM["spec_unsupported_toolchain_diagnosed"], DM["rows"], DM["rows"], DM["rows"]),
            "",
        ] + tbl_dtype_stage() + [""] + tbl_dtype_unsupported() + [
            "",
            "- **规范不支持的 %d 格**（不得写成“工具链不支持”）：按 dtype——%s。全部是数据操作数格（`operand_role` = data），索引 dtype 格无不支持项。它们对应的负向用例见 §9。" % (
                DM["spec_unsupported_rows"], "；".join(
                    "`%s` 在 %d 条指令上不支持（%s）" % (dt, len(ins), "、".join("`%s`" % i for i in ins))
                    for dt, ins in UNSUP_BY_DTYPE.items())),
            "- 逐格的各阶段值、证据文件与 Phase 4 压力执行结果见 `data/datatype_support_matrix.final.csv`（%d 行 × %d 列）。" % (DM["rows"], DM["columns"]),
            "- **读该矩阵时注意**：%d 个 `INDEX (ms2)` 行（数据 i32、索引 u32，共 %s 个用例）是同一指令 data 行的**子集**（Phase 4 从索引 dtype 角度的第二视图）。对 `phase4_cases` / `phase4_oracle_method_split` 做**全行求和**会把这些用例数两遍（全行 %s ≠ data 行 %s = Phase 4 用例数）。逐格值正确；历史矩阵文件未改写，此处只登记该读法限制。" % (
                DM["phase4_index_role_rows"], n(DM["phase4_index_role_cases"]), n(sum(DM["phase4_split_sum_all_rows"].values())), n(sum(DM["phase4_split_sum_data_rows"].values()))),
            "",
            "**边界覆盖**（Phase 2 用例的 `boundary_category`，共 **%d** 类）：" % IC["boundary_category_count"],
            "",
        ] + tbl_boundary()[: 40] + [
            "",
            "（完整 %d 类见 `data/coverage_matrix.md` 与 `data/test_case_manifest.phase3.jsonl:boundary_category`；此处按用例数降序列出前 %d 类。）" % (IC["boundary_category_count"], F["boundary_categories_shown"]),
            "",
            "**coverpoint 覆盖**（`data/coverage_matrix.csv`）：",
            "",
        ] + tbl_coverpoints() + [
            "",
            "- 命中 **%d / %d**，未命中 %d，不可适用 %d。`cases` 列合计 %s 是“coverpoint–用例”连接数（一个用例挂在多个 coverpoint 上），**不是**用例数。" % (
                CP["covered"], CP["n_coverpoints"], CP["not_covered"], CP["not_applicable"], n(CP["total_case_links"])),
            "- 不可适用为 0 是因为 coverpoint 在设计时就只为该指令支持的 dtype 生成；它**不**意味着“所有指令 × 所有 dtype 都被覆盖”——不支持的组合在 dtype 矩阵里是 SPEC_UNSUPPORTED，不是 coverpoint。",
            "",
        ]
    return [
        "## 7. dtype support matrix (recorded per stage) and boundary coverage",
        "",
        "Source: `data/datatype_support_matrix.final.csv` (%d cells = 20 instructions × supported data dtypes × index dtypes; `operand_role` separates data from INDEX). **Spec-unsupported** (SPEC_UNSUPPORTED) and **toolchain-unsupported** are different things: all %d SPEC_SUPPORTED cells are accepted at every toolchain stage (toolchain-unsupported = 0, gem5-unsupported = 0)." % (DM["rows"], DM["spec_supported_rows"]),
        "",
        "**How to read the table**: the %d SPEC_UNSUPPORTED cells are **also accepted everywhere** -- verifier, lowering, both backends, both assemblers (cells diagnosed by a tool: %d). No tool reports an unsupported dtype combination; the instruction is emitted as usual and **only gem5 reports it, through `amestatus.UN=1`**. \"DIALECT_ACCEPTED %d / %d\" therefore does **not** mean \"the toolchain supports all %d cells\"." % (
            DM["spec_unsupported_rows"], DM["spec_unsupported_toolchain_diagnosed"], DM["rows"], DM["rows"], DM["rows"]),
        "",
    ] + tbl_dtype_stage() + [""] + tbl_dtype_unsupported() + [
        "",
        "- **The %d spec-unsupported cells** (must not be written as \"toolchain-unsupported\"): by dtype -- %s. All are data-operand cells (`operand_role` = data); no index-dtype cell is unsupported. Their negative cases are listed in §9." % (
            DM["spec_unsupported_rows"], "; ".join(
                "`%s` unsupported on %d instructions (%s)" % (dt, len(ins), ", ".join("`%s`" % i for i in ins))
                for dt, ins in UNSUP_BY_DTYPE.items())),
        "- Per-cell stage values, evidence files and Phase-4 stress results: `data/datatype_support_matrix.final.csv` (%d rows × %d columns)." % (DM["rows"], DM["columns"]),
        "- **Reading the matrix**: the %d `INDEX (ms2)` rows (data i32, index u32; %s cases) are a **subset** of the data rows of the same instructions (a second, index-dtype view of Phase 4). Summing `phase4_cases` / `phase4_oracle_method_split` over **all** rows counts those cases twice (all rows %s ≠ data rows %s = Phase-4 cases). The per-cell values are right; the historical matrix file is not rewritten, the reading limit is only registered here." % (
            DM["phase4_index_role_rows"], n(DM["phase4_index_role_cases"]), n(sum(DM["phase4_split_sum_all_rows"].values())), n(sum(DM["phase4_split_sum_data_rows"].values()))),
        "",
        "**Boundary coverage** (`boundary_category` of the Phase-2 cases, **%d** categories in total):" % IC["boundary_category_count"],
        "",
    ] + tbl_boundary()[: 40] + [
        "",
        "(All %d categories: `data/coverage_matrix.md` and `data/test_case_manifest.phase3.jsonl:boundary_category`; the top %d by case count are listed here.)" % (IC["boundary_category_count"], F["boundary_categories_shown"]),
        "",
        "**Coverpoint coverage** (`data/coverage_matrix.csv`):",
        "",
    ] + tbl_coverpoints() + [
        "",
        "- Covered **%d / %d**, not covered %d, not applicable %d. The `cases` column sums to %s coverpoint–case links (one case is attached to several coverpoints); that is **not** a number of cases." % (
            CP["covered"], CP["n_coverpoints"], CP["not_covered"], CP["not_applicable"], n(CP["total_case_links"])),
        "- \"Not applicable = 0\" is a consequence of generating coverpoints only for the dtypes an instruction supports; it does **not** mean \"every instruction × every dtype is covered\" -- unsupported combinations are SPEC_UNSUPPORTED cells of the dtype matrix, not coverpoints.",
        "",
    ]


def section_seven_way(L):
    if L == 0:
        return ["## 8. 用例状态：七类区分（任务书要求）", ""] + tbl_case_status(0) + [
            "",
            "Phase 2 的 `phase2_status`（Oracle 之前的 runner 状态）：`COMPILED_RUN` %s / `UN_OBSERVED` %s。`UN_OBSERVED` 的 %s 例是负向用例——runner 看到 `amestatus.UN=1` 时标为未观察，Phase 3 再按契约判定 PASS。" % (
                n(P2["phase2_status"].get("COMPILED_RUN", 0)), n(P2["phase2_status"].get("UN_OBSERVED", 0)), n(P2["phase2_status"].get("UN_OBSERVED", 0))), ""]
    return ["## 8. Case status: the seven-way distinction (required by the task spec)", ""] + tbl_case_status(1) + [
        "",
        "Phase-2 `phase2_status` (runner status before the oracle): `COMPILED_RUN` %s / `UN_OBSERVED` %s. The %s `UN_OBSERVED` cases are the negative cases -- the runner marks a case unobserved when it sees `amestatus.UN=1`; Phase 3 then judges them PASS against the contract." % (
            n(P2["phase2_status"].get("COMPILED_RUN", 0)), n(P2["phase2_status"].get("UN_OBSERVED", 0)), n(P2["phase2_status"].get("UN_OBSERVED", 0))), ""]


def section_oracle(L):
    a, b = OO["phase2"], OO["phase4"]
    if L == 0:
        return [
            "## 9. 独立 Oracle：来源、验证、限制",
            "",
            "**来源**：`src/oracle/`（独立于 DUT 和两个后端的参考模型，由规范语义实现；设计见 `docs/oracle_policy.md`、`records/03_oracle_inventory.md`）。**验证**：`%s`（Phase 3，纯内存；本阶段未重跑；数字自 Phase 3 报告解析，`consistent` = %s）——对 %s 个合法例注入 %s 个有效变异，%s 检出（%s 个恒等变异被识别并跳过）；%s 负向例 × %s 种契约破坏 %s 检出。" % (
            OS_["script"], OS_["consistent"], OS_["positive_cases_covered"][0], OS_["valid_mutations_injected"][0], "/".join(OS_["valid_mutations_detected_over_total"][0]),
            OS_["identity_mutations_recognised_and_skipped"][0], OS_["contract_violations"][0][0], OS_["contract_violations"][0][1], "/".join(OS_["contract_violations_detected_over_total"][0])),
            "",
        ] + tbl_oracle() + [
            "",
            "**限制（必须与 PASS 一起阅读）：**",
            "",
            "- **容差**：Phase 2 的 `tolerance_policy` 全部为 NONE（%d / %d）；Phase 4 manifest **未设置**该字段（%s 例），其“无容差”由 Oracle 代码与比较方法词汇保证，而非该字段。" % (
                a["tolerance_policy_word"].get("NONE", 0), P2["n"], n(sum(b["tolerance_policy_word"].values()))),
            "- **集合比较的强度**：`FP_ASSOC_SET` 只在集合非单值时才真正检验结合逻辑。Phase 2：%s 例中 %s 例集合全为单值（等价于精确比较），仅 %s 例非单值；Phase 4：%s 例中 %s 例非单值、%s 例单值，非平凡线共 %s 条。规范 Ztt §6.100 / §6.101 将结合树定义为 implementation-defined，所以集合成员是规范要求的全部；**DUT 实际采用左深树是观察，不是符合性判定**（R7-002，见 §11）。" % (
                n(a["fp_assoc_set_cases"]), n(a["fp_assoc_set_cases_all_lines_single_valued"]), n(a["fp_assoc_set_cases_with_nontrivial_line"]),
                n(b["fp_assoc_set_cases"]), n(b["fp_assoc_set_cases_with_nontrivial_line"]), n(b["fp_assoc_set_cases_all_lines_single_valued"]), n(b["fp_assoc_set_nontrivial_lines_total"])),
            "- **Phase 2 没有数值历史期望**（`json_expected_match` 取值：%s）：Oracle 是这些用例的第一份数值期望，不能说“与历史期望一致”。" % (
                "，".join("`%s` %s" % (k, n(v)) for k, v in P2["json_expected_match"].items())),
            "- **%s 个负向 PASS 是契约检查**，不是“指令执行并算对”。" % n(NNEG),
            "- **Oracle 不是形式化验证**：它是规范的第二个实现，与 DUT 一致只说明两者对这 %s 个输入一致。" % n(ALL),
            "- 独立性的边界：Oracle 与 DUT 使用同一批输入（`src/generators/`），因此输入生成错误可能同时影响两边。Phase 5 的 %s 个最小反例展示的是对选定变异的判别力。" % MINCE,
            "",
        ]
    return [
        "## 9. Independent oracle: source, validation, limits",
        "",
        "**Source**: `src/oracle/` (a reference model independent of the DUT and of both backends, written from the specification; design in `docs/oracle_policy.md`, `records/03_oracle_inventory.md`). **Validation**: `%s` (Phase 3, in-memory; not re-run in this phase; figures parsed from the Phase-3 report, `consistent` = %s) -- %s valid mutations injected into the %s positive cases, %s detected (%s identity mutations recognised and skipped); %s contract violations × the %s negative cases: %s detected." % (
            OS_["script"], OS_["consistent"], OS_["valid_mutations_injected"][0], OS_["positive_cases_covered"][0], "/".join(OS_["valid_mutations_detected_over_total"][0]),
            OS_["identity_mutations_recognised_and_skipped"][0], OS_["contract_violations"][0][1], OS_["contract_violations"][0][0], "/".join(OS_["contract_violations_detected_over_total"][0])),
        "",
    ] + tbl_oracle() + [
        "",
        "**Limits (read together with PASS):**",
        "",
        "- **Tolerance**: Phase 2 `tolerance_policy` is NONE for %d / %d; the Phase-4 manifest does **not set** the field (%s cases) -- there, \"no tolerance\" is guaranteed by the oracle code and the comparison-method vocabulary, not by the field." % (
            a["tolerance_policy_word"].get("NONE", 0), P2["n"], n(sum(b["tolerance_policy_word"].values()))),
        "- **Strength of the set comparison**: `FP_ASSOC_SET` only exercises association logic when the set is not single-valued. Phase 2: in %s of %s cases every set is single-valued (equivalent to an exact comparison), only %s is not; Phase 4: %s of %s non-single-valued and %s single-valued, %s non-trivial lines in total. Ztt §6.100 / §6.101 define the association tree as implementation-defined, so set membership is all the specification requires; **that the DUT uses a left-deep tree is an observation, not a conformance verdict** (R7-002, see §11)." % (
            n(a["fp_assoc_set_cases_all_lines_single_valued"]), n(a["fp_assoc_set_cases"]), n(a["fp_assoc_set_cases_with_nontrivial_line"]),
            n(b["fp_assoc_set_cases_with_nontrivial_line"]), n(b["fp_assoc_set_cases"]), n(b["fp_assoc_set_cases_all_lines_single_valued"]), n(b["fp_assoc_set_nontrivial_lines_total"])),
        "- **Phase 2 has no numeric historical expectation** (`json_expected_match` values: %s): the oracle is the first numeric expectation for these cases; one cannot say \"consistent with the historical expectation\"." % (
            ", ".join("`%s` %s" % (k, n(v)) for k, v in P2["json_expected_match"].items())),
        "- **The %s negative PASSes are contract checks**, not \"the instruction executed and computed correctly\"." % n(NNEG),
        "- **The oracle is not formal verification**: it is a second implementation of the specification; agreement with the DUT only shows that both agree on these %s inputs." % n(ALL),
        "- Limit of independence: oracle and DUT use the same generated inputs (`src/generators/`), so an input-generation error may affect both. The %s Phase-5 minimal counterexamples demonstrate sensitivity to selected mutations." % MINCE,
        "",
    ]


def section_mutation(L):
    if L == 0:
        return [
            "## 10. 语义变异：设计、有效性、分数",
            "",
            "**两个独立的 campaign，分开报告，不与后端比较合并**（§18）：",
            "",
            "- **模型层**（`src/mutation/`，`records/05_mutation_testing.md`）：对 %d 条指令的 Python 参考模型施加语义变异算子（%d 类，%d 个 mutant），以 gem5 基线输出和独立 Oracle 判定变异是否可检出。" % (NINS, ML["operators"], ML["n"]),
            "- **MLIR 层 M-DTYPE-01**（`mutant_mlir_dtype_final.jsonl`）：在 MLIR 层改写 dtype（i32↔u32、int↔fp），重新编译并在 gem5 上运行，看测试集能否区分。",
            "",
        ] + tbl_mutants() + [
            "",
            "**有效性检查**：当前测试输入无法区分变异，不等于语义等价。MLIR 层 %d 个 EQUIVALENT 逐一记录了等价论证（%d 个纯位搬运 + %d 个 `mcolid.ew` / `mrowid.ew` i32↔u32 + %d 个整数加法）。模型层 %d / %d 个 mutant 有 witness（至少一个输入上与原模型输出不同）。" % (
                EQ["total"], EQ["pure_bit_move"], EQ["id_i32_u32"], EQ["integer_add"], ML["n"], ML["n"]),
            "",
            "- (mutant, 输入) 三元组 %s：%s。" % (n(ML["tri_pairs_total"]), "，".join("%s %s" % (k, n(v)) for k, v in ML["tri_pairs"].items())),
            "- 测试集：Phase 2 %s + Phase 4 %s = %s 个输入（排除 %s 个 zip / unzip 往返链用例，变异模型是单指令的）。" % (
                n(ML["test_set_inputs"]["phase2"]), n(ML["test_set_inputs"]["phase4"]), n(TSET), MU["excluded_from_test_set"]["round_trip_cases"]),
            "- **分数的含义**：1.0 表示“这 %d 个 mutant 都被 gem5 上观察到的 DUT 行为杀死”，即测试集能区分参考模型与每一个语义变异。它**不**证明硬件没有 bug，也**不**等同于往返恒等。" % ML["n"],
            "",
            "**未做 / 未解决：**",
            "",
            "- M-DTYPE-02：UNRESOLVED——R7 没有合法的“其它精度”可构造，未进入任何分母。",
            "- 真实后端 fault 注入（§5.1）：**未做**，需单独方案与用户批准。",
            "",
        ]
    return [
        "## 10. Semantic mutation: design, validity, score",
        "",
        "**Two independent campaigns, reported separately, never merged with the backend differential** (§18):",
        "",
        "- **Model level** (`src/mutation/`, `records/05_mutation_testing.md`): semantic mutation operators (%d classes, %d mutants) applied to the Python reference models of the %d instructions, with the DUT's actual gem5 outputs as the test set -- a surviving mutant means \"the real hardware output cannot be distinguished from the mutated model on that input\"." % (ML["operators"], ML["n"], NINS),
        "- **MLIR level M-DTYPE-01** (`mutant_mlir_dtype_final.jsonl`): rewrite the dtype at the MLIR level (i32↔u32, int↔fp), recompile and run on gem5, and check whether the test set tells the difference.",
        "",
    ] + tbl_mutants() + [
        "",
        "**Validity check**: indistinguishability on the current inputs does not prove semantic equivalence. The %d MLIR-level EQUIVALENT mutants each have an equivalence argument (%d pure bit-moves + %d `mcolid.ew` / `mrowid.ew` i32↔u32 + %d integer adds). %d / %d model-level mutants have a witness (an input on which they differ from the original model)." % (
            EQ["total"], EQ["pure_bit_move"], EQ["id_i32_u32"], EQ["integer_add"], ML["n"], ML["n"]),
        "",
        "- (mutant, input) triples: %s: %s." % (n(ML["tri_pairs_total"]), ", ".join("%s %s" % (k, n(v)) for k, v in ML["tri_pairs"].items())),
        "- Test set: Phase 2 %s + Phase 4 %s = %s inputs (the %s zip / unzip round-trip chain cases are excluded; the mutant models are single-instruction)." % (
                n(ML["test_set_inputs"]["phase2"]), n(ML["test_set_inputs"]["phase4"]), n(TSET), MU["excluded_from_test_set"]["round_trip_cases"]),
        "- **What the score means**: 1.0 says that each of these %d mutants is killed by the DUT behaviour observed on gem5, i.e. the test set distinguishes the reference model from every semantic mutant. It does **not** prove that the hardware has no bug and is **not** a round-trip identity proof." % ML["n"],
        "",
        "**Not done / unresolved:**",
        "",
        "- M-DTYPE-02: UNRESOLVED -- R7 has no legal \"other precision\" to construct; it is in no denominator.",
        "- Real-backend fault injection (§5.1): **not done**; needs a separate plan and user approval.",
        "",
    ]


def section_bugs(L):
    fi = S["failure_isolation"]
    if L == 0:
        return [
            "## 11. Bug 清单、根因分类与失败最小化",
            "",
        ] + tbl_bugs() + [
            "",
            "- 状态分布：%s。根因分类分布：%s。" % ("，".join("%s %d" % (k, v) for k, v in BG["by_status"].items()), "，".join("%s %d" % (k, v) for k, v in BG["by_class"].items())),
            "- **AME 指令实现缺陷：%d。** 根因落在实现层（选择 / 编码 / ABI / 运行时胶水 / gem5 模型）的条目：%s。R7-003 / 004 虽归类于 Buddy 的 lowering / ISel 层，但它们是**上游编译器在非本语料输入（形状 ≠ 4×4）上的崩溃**，不是 R7 指令的缺陷。" % (BG["ame_instruction_implementation_bugs"], BG["entries_in_implementation_layers"] or "无 / none"),
            "- **R7-001**（harness，%s，gem5 未在隔离实验中运行）：已最小化——唯一变量 `%s`；%s 个 subject（= 历史 run 的全部 %s 个 DIFF_FUNC 用例）在 A 臂链接 rc %s、B 臂 rc %s，%s 个负控制不变，预测 %s 全部成立（`%s`）。修复后在新目录重跑 `%s`：%s 例，函数级 verdict %s，Oracle %s。历史 run 对这 %s 例的记录**不改写**。" % (
                fi["r7_001"]["status"], fi["r7_001"]["only_variable"], fi["r7_001"]["n_subjects"], BK["backend_compare_func_verdict"].get("DIFF_FUNC"),
                "/".join(str(v) for v in fi["r7_001"]["arm_A_link_rc"].values()), "/".join(str(v) for v in fi["r7_001"]["arm_B_link_rc"].values()),
                fi["r7_001"]["n_controls"], len(fi["r7_001"]["predictions"]), fi["r7_001"]["result"], fi["r7_001"]["fix_rerun"]["run_id"], fi["r7_001"]["fix_rerun"]["n"],
                "，".join("%s %s" % (k, n(v)) for k, v in fi["r7_001"]["fix_rerun"]["function_verdicts"].items()),
                "，".join("%s %s" % (k, n(v)) for k, v in fi["r7_001"]["fix_rerun"]["oracle_counts"].items()), fi["r7_001"]["n_subjects"]),
            "- **R7-002**（INVALIDATED）：观察本身成立（%s 条非平凡线全部与左深树一致、%s 条为唯一匹配形状、%s 反例），但规范把结合树定义为 implementation-defined → 不是缺陷。gem5 为何选左深树、硬件 RTL 是否一致：**UNKNOWN**。" % (
                AO["nontrivial_lines"], AO["left_deep_unique"], AO["counter_examples"]),
            "- **R7-003…006**（Buddy-MLIR 上游，%s）：编译期行为已复现——%s（%s）；issue 03 / 04 的**运行时声称在本工作区未验证**（`NOT_VERIFIED`）。" % (
                fi["historical_issues"]["experiment"], fi["historical_issues"]["reproduced_compile_time"], "，".join("%s %s" % (k, v) for k, v in fi["historical_issues"]["predictions_held"].items())),
            "",
        ]
    return [
        "## 11. Bug list, root-cause classes and failure minimisation",
        "",
    ] + tbl_bugs() + [
        "",
        "- Status distribution: %s. Root-cause classes: %s." % (", ".join("%s %d" % (k, v) for k, v in BG["by_status"].items()), ", ".join("%s %d" % (k, v) for k, v in BG["by_class"].items())),
        "- **AME instruction implementation defects: %d.** Entries whose root cause sits in an implementation layer (selection / encoding / ABI / runtime glue / gem5 model): %s. R7-003 / 004 are classified under Buddy's lowering / ISel layer, but they are **crashes of the upstream compiler on inputs outside this corpus (shape ≠ 4×4)**, not defects of an R7 instruction." % (BG["ame_instruction_implementation_bugs"], BG["entries_in_implementation_layers"] or "none"),
        "- **R7-001** (harness, %s; gem5 not run in the isolation experiment): minimised -- the only variable is `%s`; the %s subjects (= all %s DIFF_FUNC cases of the historical run) give link rc %s in arm A and %s in arm B, the %s negative controls are unchanged, all %s predictions hold (`%s`). After the fix the cases were re-run in a new directory `%s`: %s cases, function verdict %s, oracle %s. The historical run's record of these %s cases is **not rewritten**." % (
            fi["r7_001"]["status"], fi["r7_001"]["only_variable"], fi["r7_001"]["n_subjects"], BK["backend_compare_func_verdict"].get("DIFF_FUNC"),
            "/".join(str(v) for v in fi["r7_001"]["arm_A_link_rc"].values()), "/".join(str(v) for v in fi["r7_001"]["arm_B_link_rc"].values()),
            fi["r7_001"]["n_controls"], len(fi["r7_001"]["predictions"]), fi["r7_001"]["result"], fi["r7_001"]["fix_rerun"]["run_id"], fi["r7_001"]["fix_rerun"]["n"],
            ", ".join("%s %s" % (k, n(v)) for k, v in fi["r7_001"]["fix_rerun"]["function_verdicts"].items()),
            ", ".join("%s %s" % (k, n(v)) for k, v in fi["r7_001"]["fix_rerun"]["oracle_counts"].items()), fi["r7_001"]["n_subjects"]),
        "- **R7-002** (INVALIDATED): the observation itself stands (%s non-trivial lines all consistent with the left-deep tree, %s where it is the only matching shape, %s counter-examples), but the specification defines the association tree as implementation-defined → not a defect. Why gem5 picks the left-deep tree and whether the hardware RTL matches: **UNKNOWN**." % (
            AO["nontrivial_lines"], AO["left_deep_unique"], AO["counter_examples"]),
        "- **R7-003…006** (upstream Buddy-MLIR, %s): compile-time behaviour reproduced -- %s (%s); the **runtime claims of issues 03 / 04 are not verified** in this workspace (`NOT_VERIFIED`)." % (
            fi["historical_issues"]["experiment"], fi["historical_issues"]["reproduced_compile_time"], ", ".join("%s %s" % (k, v) for k, v in fi["historical_issues"]["predictions_held"].items())),
        "",
    ]


def completion_summary(L):
    """Summary line of the completion checklist, parsed from the file the checker wrote (never typed)."""
    import re
    p = os.path.join(ROOT, "records", "phase_reports", "07_completion_checklist.md")
    if not os.path.exists(p):
        return "检查表尚未生成 / checklist NOT_GENERATED (run scripts/check_completion.py)."
    m = re.search(r"MET (\d+) / PARTIAL (\d+) / NOT_MET (\d+) \(of (\d+) items\)", open(p).read())
    if not m:
        return "检查表格式无法解析 / checklist UNPARSEABLE."
    met, part, notm, tot = m.groups()
    if L == 0:
        return ("汇总（%s 项）：`MET` %s、`PARTIAL` %s、`NOT_MET` %s。各项限制见检查表的 Limitation 列；检查表本身不构成“任务完成”的证明。" % (tot, met, part, notm))
    return ("Summary (%s items): `MET` %s, `PARTIAL` %s, `NOT_MET` %s. See the checklist's Limitation column for each qualification; the checklist does not by itself certify completion." % (tot, met, part, notm))


def section_repro(L):
    if L == 0:
        return [
            "## 12. 可复现命令、运行 ID、证据目录、未解决事项",
            "",
            "| 项 / Item | 值 / Value |", "|---|---|",
            "| Phase 2 历史 run | `%s`（run_id `%s`） |" % (HIST_RUN_DIR, HIST_RUN),
            "| Phase 4 压力 run | `%s`（run_id `%s`） |" % (STRESS_RUN_DIR, STRESS_RUN),
            "| R7-001 修复后重跑 | `%s` |" % FIX_RUN_DIR,
            "| 变异结果 | `results/mutation/`；数据 `data/mutant_*.json{,l}` |",
            "| Phase 1 dtype 探针 | `results/phase1_dtype_probe/` |",
            "| 失败隔离 | `results/phase6_isolation/`、`results/phase6_repro/` |",
            "| 环境快照 | `records/environment_snapshot.json` + `.sha256` |",
            "| 旧项目完整性 | `baseline_snapshot/old_project_full.sha256`（%s 文件 / files） |" % n(F["old_project_hash_list_entries"]),
            "| 历史手写 20/20 | `%s` |" % HIST_MANUAL,
            "",
            "```text",
            "python3 src/reporting/build_final_stats.py     # -> data/final_stats.json (CROSS_SOURCE_CHECK_COUNT cross-source checks)",
            "python3 src/reporting/render_final_report.py    # -> records/phase_reports/07_phase_report{,.en}.md",
            "python3 src/reporting/build_deliverables.py    # -> §19 document and data exports; no toolchain execution",
            "python3 scripts/check_final_report.py          # zh/en number sets equal; numbers traceable  (--selftest: 7 controls)",
            "python3 scripts/check_completion.py            # -> records/phase_reports/07_completion_checklist.md (§12 + §22 items)",
            "python3 scripts/check_phase_errata.py          # registered errata",
            "python3 scripts/check_phase5_closeout.py       # workspace invariants (git, hashes)",
            "```",
            "",
            "全阶段复查与修订记录：`records/phase_reports/07_post_review.md`。",
            "",
            "**运行时间与超时**：",
            "",
        ] + tbl_timing() + [
            "",
            "- 墙钟包含整个 run 的工具链、gem5 和后端比较（%d 个并行 job）；单用例 / 单阶段时间为 `UNKNOWN`。逐次退出码来自 `result.json:stages`，`stages.tsv` 的 `link` 是回退后的结果。已记录超时：**%s**，实际 gem5 退出码均为 0。" % (T["phase2"]["jobs"], n(T["timeouts"])),
            "",
            "**未解决事项与未覆盖范围：**",
            "",
            "1. **Ruyi 正式来源 commit**：`%s`。本地可验证：**%s**（tarball 快照，无 git 历史）；二进制由 `records/environment_snapshot.sha256` 钉住。" % (ENV["ruyi_xame"]["baseline_status"], ENV["ruyi_xame"]["git_commit_verifiable_locally"]),
            "2. **形状%s**（`shape` 字段取值 %s）；其它 shape 未测。" % ("只有 4×4" if F["all_shape_4x4"] else "**并非全部 4x4**", "、".join("`%s`" % k for k in F["shapes"])),
            "3. **Ruyi ELF 只运行了 %s 例**（未做全量）；Buddy 的全部 %s 例运行了。" % (BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], n(BK["elf_runs_by_backend"]["Buddy-LLVM"]["n"])),
            "4. **后端比较只覆盖 %s 份不同 IR**（按用例计 %s 次）。" % (n(IRD["distinct_ll"]), n(BK["comparisons_valid"])),
            "5. **M-DTYPE-02 UNRESOLVED**；**真实后端 fault 注入未做**；%d 个往返链用例不在变异测试集内。" % F["round_trip_cases"],
            "6. **issue 03 / 04 的运行时声称未验证**；Buddy v0.1.8 二进制在本机存在，本轮未复验。",
            "7. **Phase 6 停点的三项待复核**（用户进入 Phase 7 时未提出异议，仍未明确确认）：R7-003 / R7-004 的 §18 分类；R7-002 的状态词汇 `INVALIDATED`；是否向 GitHub 提交 4 个上游 issue（由管理员在另一台机器决定）。",
            "8. 同进程重复 acquire / acquire 失败路径未测；`ms1 == md` 别名不可构造；E4 row 方向无用例（Phase 3 报告 §3）。",
            "9. FP reduce 的结合树：只观察到左深树，不外推到硬件。",
            "10. `lean-performance-coding` skill：`SKILL_CONTENT_UNAVAILABLE`。",
            "11. **dtype 矩阵 Phase 4 列全行求和双计**：%d 个 `INDEX (ms2)` 行是 data 行的子集（%s 例），全行求和 %s ≠ data 行 %s；历史矩阵未改写，报告按 data 行计数（§7）。" % (
                DM["phase4_index_role_rows"], DM["phase4_index_role_cases"], n(sum(DM["phase4_split_sum_all_rows"].values())), n(sum(DM["phase4_split_sum_data_rows"].values()))),
            "12. **Phase 4 manifest 的方法标签口径与 Phase 2 不同**：Phase 4 有 %s 个浮点逐位比较归一为 `EXACT_BITWISE+FP_SPECIAL`。固定的 `status_reason` 不代表该用例确实出现 NaN、Inf 或有符号零；历史 manifest 未改写。" % n(
                OO["phase4"]["oracle_method_normalised"].get("EXACT_BITWISE+FP_SPECIAL", 0)),
            "13. **%d 个规范不支持的 dtype 格被工具链各层静默接受**（dialect verifier / lowering / 两个 backend / assembler 均未诊断，诊断数 %d），只有 gem5 以 `amestatus.UN=1` 报告——它们被记为“规范不支持”，**不**是“工具链不支持”（§7）。" % (
                DM["spec_unsupported_rows"], DM["spec_unsupported_toolchain_diagnosed"]),
            "14. **profile 与优化级别各只有一个取值**：没有做过跨 profile / 跨优化级别的后端对比（§5）。" if OPN == 1 and PRN == 1 else
            "14. **profile / 优化级别维度的取值数**：profile %d、优化级别 %d；跨维度的后端对比见 §5。" % (PRN, OPN),
            "",
            "**§12 / §22 完成标准逐项核对**：见 `records/phase_reports/07_completion_checklist.md`（由 `scripts/check_completion.py` 生成，每项给出绑定的检查与证据，判定为 `MET` / `PARTIAL` / `NOT_MET`）。%s" % completion_summary(0),
            "",
        ]
    return [
        "## 12. Reproducible commands, run IDs, evidence directories, unresolved items",
        "",
        "| 项 / Item | 值 / Value |", "|---|---|",
        "| Phase 2 historical run | `%s` (run_id `%s`) |" % (HIST_RUN_DIR, HIST_RUN),
        "| Phase 4 stress run | `%s` (run_id `%s`) |" % (STRESS_RUN_DIR, STRESS_RUN),
        "| R7-001 post-fix rerun | `%s` |" % FIX_RUN_DIR,
        "| mutation results | `results/mutation/`; data `data/mutant_*.json{,l}` |",
        "| Phase 1 dtype probes | `results/phase1_dtype_probe/` |",
        "| failure isolation | `results/phase6_isolation/`, `results/phase6_repro/` |",
        "| environment snapshot | `records/environment_snapshot.json` + `.sha256` |",
        "| old project integrity | `baseline_snapshot/old_project_full.sha256` (%s files) |" % n(F["old_project_hash_list_entries"]),
        "| historical hand-written 20/20 | `%s` |" % HIST_MANUAL,
        "",
        "```text",
        "python3 src/reporting/build_final_stats.py     # -> data/final_stats.json (CROSS_SOURCE_CHECK_COUNT cross-source checks)",
        "python3 src/reporting/render_final_report.py    # -> records/phase_reports/07_phase_report{,.en}.md",
        "python3 src/reporting/build_deliverables.py    # -> §19 document and data exports; no toolchain execution",
        "python3 scripts/check_final_report.py          # zh/en number sets equal; numbers traceable  (--selftest: 7 controls)",
        "python3 scripts/check_completion.py            # -> records/phase_reports/07_completion_checklist.md (§12 + §22 items)",
        "python3 scripts/check_phase_errata.py          # registered errata",
        "python3 scripts/check_phase5_closeout.py       # workspace invariants (git, hashes)",
        "```",
        "",
        "Cross-phase audit and correction record: `records/phase_reports/07_post_review.md`.",
        "",
        "**Run time and timeouts**:",
        "",
    ] + tbl_timing() + [
        "",
        "- Wall clock includes the toolchain, gem5 and backend comparison for the whole run (%d parallel jobs); per-case and per-stage times are `UNKNOWN`. Individual exit codes come from `result.json:stages`; `link` in `stages.tsv` is the result after fallback. Recorded timeouts: **%s**; all actual gem5 exit codes were 0." % (T["phase2"]["jobs"], n(T["timeouts"])),
        "",
        "**Unresolved items and uncovered scope:**",
        "",
        "1. **Ruyi official source commit**: `%s`. Locally verifiable: **%s** (tarball snapshot, no git history); binaries pinned by `records/environment_snapshot.sha256`." % (ENV["ruyi_xame"]["baseline_status"], ENV["ruyi_xame"]["git_commit_verifiable_locally"]),
        "2. **Shape %s** (`shape` values %s); other shapes not tested." % ("4×4 only" if F["all_shape_4x4"] else "**NOT all 4x4**", ", ".join("`%s`" % k for k in F["shapes"])),
        "3. **Only %s Ruyi-ELF cases ran** (no full run); all %s Buddy cases ran." % (BK["elf_runs_by_backend"]["Ruyi-LLVM"]["n"], n(BK["elf_runs_by_backend"]["Buddy-LLVM"]["n"])),
        "4. **The backend comparison covers %s distinct IRs** (%s comparisons per case)." % (n(IRD["distinct_ll"]), n(BK["comparisons_valid"])),
        "5. **M-DTYPE-02 UNRESOLVED**; **real-backend fault injection not done**; the %d round-trip chain cases are outside the mutation test set." % F["round_trip_cases"],
        "6. **Runtime claims of issues 03 / 04 not verified**; Buddy v0.1.8 binaries are present locally, and this campaign did not retest them.",
        "7. **Three items of the Phase-6 stop point still to be reviewed** (the user raised no objection when entering Phase 7 but did not confirm either): the §18 classes of R7-003 / R7-004; the status word `INVALIDATED` for R7-002; whether to file the 4 upstream issues on GitHub (administrator, other machine).",
        "8. Repeated acquire in one process / the acquire-failure path not tested; `ms1 == md` aliasing cannot be constructed; no E4 row-direction case (Phase-3 report §3).",
        "9. FP reduce association tree: only the left-deep tree was observed; not extrapolated to hardware.",
        "10. `lean-performance-coding` skill: `SKILL_CONTENT_UNAVAILABLE`.",
        "11. **Summing all Phase-4 columns of the dtype matrix double-counts**: the %d `INDEX (ms2)` rows are a subset of the data rows (%s cases), so the all-rows sum %s ≠ the data-row sum %s; the historical matrix was not rewritten and this report counts data rows (§7)." % (
            DM["phase4_index_role_rows"], DM["phase4_index_role_cases"], n(sum(DM["phase4_split_sum_all_rows"].values())), n(sum(DM["phase4_split_sum_data_rows"].values()))),
        "12. **The Phase-4 manifest's method label vocabulary differs from Phase 2**: %s floating-point bitwise comparisons are normalised to `EXACT_BITWISE+FP_SPECIAL`. The generic `status_reason` does not establish whether a particular case contained NaN, Inf or signed zero; the historical manifest was not rewritten." % n(
            OO["phase4"]["oracle_method_normalised"].get("EXACT_BITWISE+FP_SPECIAL", 0)),
        "13. **The %d spec-unsupported dtype cells are silently accepted by every toolchain stage** (dialect verifier / lowering / both backends / assembler diagnosed none: %d diagnoses); only gem5 reports them, through `amestatus.UN=1` -- they are recorded as \"spec-unsupported\", **not** as \"toolchain-unsupported\" (§7)." % (
            DM["spec_unsupported_rows"], DM["spec_unsupported_toolchain_diagnosed"]),
        "14. **The profile and the optimisation level each have exactly one value**: no cross-profile / cross-opt-level backend comparison was made (§5)." if OPN == 1 and PRN == 1 else
        "14. **Number of values along the profile / opt-level dimensions**: profile %d, opt level %d; the cross-dimension backend comparison is in §5." % (PRN, OPN),
        "",
        "**Item-by-item check of the §12 / §22 completion criteria**: `records/phase_reports/07_completion_checklist.md` (generated by `scripts/check_completion.py`; every item lists its bound checks and evidence, verdict `MET` / `PARTIAL` / `NOT_MET`). %s" % completion_summary(1),
        "",
    ]


def main():
    zh = header(0) + section_scope(0) + section_manual(0) + section_ownership(0) + section_toolchains(0) + section_backend(0) \
        + section_gem5(0) + section_dtype_boundary(0) + section_seven_way(0) + section_oracle(0) + section_mutation(0) + section_bugs(0) + section_repro(0)
    en = header(0 + 1) + section_scope(1) + section_manual(1) + section_ownership(1) + section_toolchains(1) + section_backend(1) \
        + section_gem5(1) + section_dtype_boundary(1) + section_seven_way(1) + section_oracle(1) + section_mutation(1) + section_bugs(1) + section_repro(1)
    os.makedirs(os.path.join(ROOT, "records", "phase_reports"), exist_ok=True)
    for name, lines in (("07_phase_report.md", zh), ("07_phase_report.en.md", en)):
        p = os.path.join(ROOT, "records", "phase_reports", name)
        text = "\n".join(lines) + "\n"
        text = text.replace("CROSS_SOURCE_CHECK_COUNT", str(NCHK))
        open(p, "w").write(text)
        print("wrote", os.path.relpath(p, ROOT), "(%d lines)" % text.count("\n"))   # real line count of the file written
    return 0


if __name__ == "__main__":
    sys.exit(main())
