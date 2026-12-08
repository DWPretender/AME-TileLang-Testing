#!/usr/bin/env python3
"""Phase 7: check the bilingual final report against the statistics it was rendered from.

Fails (exit 1) when any of the following does not hold:

1. zh / en number multisets are equal.  Both versions are rendered from the same data by the same table builders, so a
   number that appears in one and not the other means the texts drifted apart.
2. every number in the reports is traceable: a value of data/final_stats.json (plain or with thousands separators), a
   value read from the committed evidence files of the example case, a pinned hash prefix, a figure quoted from the
   historical hand-written summary.tsv, or one of the explicitly listed derivations (sums / products of counts that the
   report states in words).  A number typed by hand that is in none of these FAILS here.
3. the statistics object has no failing cross-source check.
4. the seven-way distinction of the task spec is worded in both versions.
5. forbidden wordings are absent: untested written as passed, the two runs merged into "1258 IDENTICAL", toolchain-
   unsupported written as spec-unsupported.  A forbidden phrase is allowed ONLY inside an explicit negation
   ("不得…", "must not …"), which is checked by looking at the 40 characters before the phrase.
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = json.load(open(os.path.join(ROOT, "data", "final_stats.json")))
ZH = os.path.join(ROOT, "records", "phase_reports", "07_phase_report.md")
EN = os.path.join(ROOT, "records", "phase_reports", "07_phase_report.en.md")
HIST = "/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/summary.tsv"
EX = os.path.join(ROOT, "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z", "R7-mcolshift_ew_x-i32.random0")

THOUSANDS = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+)(?![\w.]*[a-zA-Z_])")
# bare numbers: not preceded by a word char / dot / hyphen / § (section numbers §6.25, issue ids R7-001, versions v0.1.9)
# bare numbers: not preceded by a word char / dot / hyphen / § / colon (section numbers §6.25, issue ids R7-001, Phase-2,
# versions v0.1.9 are not bare); a following dot-digit tail is not bare either.  CJK punctuation counts as a separator.
BARE = re.compile(r"(?<![\w.\-§:])(0x[0-9a-f]+|\d+)(?![\w.]*[a-zA-Z_])(?!\.\d)")


def nums(text):
    out = collections.Counter()
    text = re.sub(r"Phase-(?=\d)", "Phase ", text)                # "Phase-2" (en compound) and "Phase 2" (zh) are the same label
    text = re.sub(r"Phase ?\d+", " ", text)                       # phase labels are not data
    for m in THOUSANDS.finditer(text):
        out[m.group(1).replace(",", "")] += 1
    body = THOUSANDS.sub(" ", text)
    body = re.sub(r"`[^`]*`", lambda m: m.group(0), body)             # code spans stay (addresses, encodings are checked too)
    for m in BARE.finditer(body):
        out[m.group(1)] += 1
    return out


def values(obj, acc):
    """Every numeric leaf of the statistics object as the report may print it; string leaves contribute their digit runs."""
    if isinstance(obj, bool):
        acc["1" if obj else "0"] += 1
    elif isinstance(obj, int):
        acc["%d" % obj] += 1
    elif isinstance(obj, float):
        if obj.is_integer():
            acc["%d" % obj] += 1
        acc["%.4f" % obj] += 1
        acc["%.2f" % obj] += 1
        acc["%.1f" % obj] += 1
    elif isinstance(obj, str):
        for t in re.findall(r"\d+", obj):
            acc[t] += 1
        for t in re.findall(r"[0-9a-f]{16}", obj):
            acc[t] += 1
    elif isinstance(obj, dict):
        for v in obj.values():
            values(v, acc)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            values(v, acc)
    return acc


def run(zh, en):
    """Return the list of failures for a (zh, en) pair of report texts."""
    fails = []
    if S["cross_source_checks"]["failed"]:
        fails.append("final_stats.json has %d failing cross-source checks" % len(S["cross_source_checks"]["failed"]))
    nz, ne = nums(zh), nums(en)
    # 1. bilingual equality
    if nz != ne:
        fails.append("zh/en number multisets differ: only zh %s | only en %s" % (dict(nz - ne), dict(ne - nz)))
    # 2. traceability
    known = values(S, collections.Counter())
    # hex tokens are compared BY VALUE: the matrix stores amestatus as 0x0000000000000001, the report may print 0x1
    known_hex = set()
    def add_hex(h):
        try:
            known_hex.add(int(h, 16))
        except ValueError:
            pass
    def collect_hex(obj):
        if isinstance(obj, str):
            for h in re.findall(r"0x[0-9a-fA-F]+", obj):
                add_hex(h)
        elif isinstance(obj, dict):
            for v in obj.values(): collect_hex(v)
        elif isinstance(obj, (list, tuple)):
            for v in obj: collect_hex(v)
    collect_hex(S)
    # the link address 0x80000000 of R7-001 is quoted from the historical triage record, not from the stats numbers
    for l in open(os.path.join(ROOT, "records", "06_failure_triage.md")):
        for h in re.findall(r"0x[0-9a-fA-F]+", l):
            add_hex(h)
    IC, CS, BK, OO, DM, MU = (S["instruction_coverage"], S["case_status"], S["dual_backend"], S["ownership_and_oracle"],
                              S["dtype_matrix"], S["mutation"])
    ALL = CS["all_runs"]["n"]
    # explicit derivations that the report states in words
    derived = {
        "1255": CS["phase2"]["n"] - BK["backend_compare_func_verdict"].get("DIFF_FUNC", 0),    # historical run IDENTICAL
        "3774": 3 * CS["phase2"]["n"], "6966": 3 * CS["phase4"]["n"], "10740": 3 * ALL,          # ownership checks
        "2422": sum(DM["phase4_split_sum_all_rows"].values()),                                  # all-rows sum (double count)
        "3548": MU["model_level"]["test_set_inputs_total"],
        "5518": S["coverpoints"]["total_case_links"],
    }
    for k in range(0, 60):                      # report structure: section numbers 0..12, item numbers, list indices
        known["%d" % k] += 1
    if os.path.exists(HIST):
        for l in open(HIST):
            known.update(re.findall(r"\d+", l))
    for fn in ("probe_fn.dis", "trace_extract.txt", "buddy.s", "ruyi.s", "input.with-ownership.mlir", "lowered.mlir", "check.c"):
        p = os.path.join(EX, fn)
        if os.path.exists(p):
            txt = open(p, errors="replace").read()
            for t in re.findall(r"0x[0-9a-fA-F]+", txt):
                add_hex(t)
            for t in re.findall(r"(?<![\w.])(\d{4,})(?![\w.])", txt):       # gem5 trace ticks, instruction words: decimal evidence
                known[t] += 1
    for l in open(os.path.join(ROOT, "records", "environment_snapshot.sha256")):
        if l.strip():
            known[l.split()[0][:16]] += 1
    for l in open(os.path.join(ROOT, "baseline_snapshot", "old_project_full.sha256")):
        if l.strip().endswith("OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md"):
            known[l.split()[0][:16]] += 1
    known[S["environment"]["spec"]["sha256"][:16]] += 1
    untrace = collections.Counter()
    for k, v in (nz + ne).items():
        if k.startswith("0x"):
            if int(k, 16) not in known_hex:
                untrace[k] += v
        elif k not in known and k not in derived:
            untrace[k] += v
    if untrace:
        fails.append("numbers in the report not traceable to final_stats.json / evidence / listed derivations: %s" % dict(untrace))
    # A valid number elsewhere in the report is not evidence for a specific table cell.
    for language, text in (("zh", zh), ("en", en)):
        for label, total in BK["four_verdicts"].items():
            phase2 = BK["four_verdicts_by_run"]["phase2"].get(label, 0)
            phase4 = BK["four_verdicts_by_run"]["phase4"].get(label, 0)
            expected = f"| `{label}` | {phase2:,} | {phase4:,} | **{total:,}** |"
            rows = [row for row in text.splitlines() if row.startswith(f"| `{label}` |") and "**" in row]
            if expected not in rows:
                fails.append(f"{language}: four-way verdict row for {label} must match {expected}")
        for phase, label in (("phase2", "Phase 2"), ("phase4", "Phase 4")):
            timing = S["timing"][phase]
            prefix = f"| {label} | `{timing['run_id']}` |"
            failures = ", ".join(f"`{stage}` × {count}" for stage, count in timing["nonzero_attempts"].items()) or "0"
            if not any(row.startswith(prefix) and row.endswith(f"| {failures} |") for row in text.splitlines()):
                fails.append(f"{language}: individual nonzero attempts for {label} must be {failures}")
    # 4. the seven-way distinction is worded in both versions
    for word in ("规范不支持", "工具链不支持", "gem5 不支持", "测试尚未执行", "inconclusive", "失败且已确认", "通过"):
        if word not in zh:
            fails.append("zh report lacks the category wording '%s'" % word)
    for word in ("spec-unsupported", "toolchain-unsupported", "gem5-unsupported", "not run", "inconclusive", "failed and confirmed", "PASS"):
        if word not in en:
            fails.append("en report lacks the category wording '%s'" % word)
    # 5. forbidden wordings, allowed only inside an explicit negation
    def forbidden(pattern, label, legitimate=None):
        """A forbidden phrase is allowed ONLY inside an explicit negation or in the one registered legitimate context."""
        for name, text in (("zh", zh), ("en", en)):
            for m in re.finditer(pattern, text):
                before = text[max(0, m.start() - 40):m.start()]
                if re.search(r"不得|必须不|不能|严禁|must \*\*not\*\*|must not|not be|never", before):
                    continue
                if legitimate and re.search(legitimate, text[max(0, m.start() - 30):m.end()]):
                    continue
                fails.append("forbidden wording (%s) in %s: …%s" % (label, name, text[max(0, m.start() - 30):m.end() + 20].replace("\n", " ")))
    # "N 项跨来源核对全部通过" is about the consistency checks, not about test cases -- the one registered legitimate use
    forbidden(r"全部通过", "all passed", legitimate=r"\d+ 项跨来源核对全部通过")
    forbidden(r"全部 ?\d+ ?例 ?PASS", "all N cases PASS")
    forbidden(r"1,?258 IDENTICAL", "merged 1258 IDENTICAL")
    forbidden(r"工具链不支持[^。]{0,40}(?:规范|spec)", "toolchain -> spec")
    forbidden(r"(?:规范不支持|spec-unsupported)[^。.]{0,40}写(?:成|为) ?(?:工具链|toolchain)", "spec written as toolchain (non-negated)")
    return fails


def selftest():
    """Prove that the checker detects what it claims to detect.  Each control mutates ONE thing in a copy of the real
    report and must produce a failure; a control that passes unnoticed means the checker is blind to that error class."""
    zh, en = open(ZH).read(), open(EN).read()
    assert run(zh, en) == [], "the real report must be clean before the controls are run"
    controls = [
        ("hand-typed number (3,580 -> 3,581 in zh only)", zh.replace("3,580", "3,581", 1), en, "multisets differ"),
        ("hand-typed number in BOTH languages (3,580 -> 3,581)", zh.replace("3,580", "3,581", 1), en.replace("3,580", "3,581", 1), "not traceable"),
        ("untested written as passed (全部通过 appended)", zh + "\n全部通过。\n", en + "\nAll instructions passed.\n", "all passed"),
        ("runs merged into 1258 IDENTICAL", zh + "\n合计 1258 IDENTICAL。\n", en + "\nIn total 1258 IDENTICAL.\n", "merged 1258"),
        ("toolchain-unsupported reported as spec-unsupported", zh + "\n工具链不支持，即规范不支持。\n", en + "\nToolchain-unsupported, i.e. spec-unsupported.\n",
         "toolchain -> spec"),
        ("seven-way wording removed (测试尚未执行 deleted from zh)", zh.replace("测试尚未执行", "", 1), en, "lacks the category wording"),
        ("hex changed by value (0x1 -> 0x2)", zh.replace("0x1 (UN)", "0x2 (UN)", 1), en.replace("0x1 (UN)", "0x2 (UN)", 1), "not traceable"),
        ("historical difference bucket zeroed in both reports",
         zh.replace("| `SAME_LENGTH_DIFFERENT` | 3 | 0 | **3** |", "| `SAME_LENGTH_DIFFERENT` | 0 | 0 | **0** |"),
         en.replace("| `SAME_LENGTH_DIFFERENT` | 3 | 0 | **3** |", "| `SAME_LENGTH_DIFFERENT` | 0 | 0 | **0** |"),
         "four-way verdict row"),
        ("post-fallback status substituted for failed link attempts",
         zh.replace("| `link_buddy` × 3 |", "| 0 |"), en.replace("| `link_buddy` × 3 |", "| 0 |"),
         "individual nonzero attempts"),
    ]
    bad = 0
    for label, z, e, expect in controls:
        f = run(z, e)
        hit = any(expect in x for x in f)
        print("  [%s] %-62s -> %s" % ("KILLED" if hit else "SURVIVED", label, (f[0][:90] if f else "no failure")))
        bad += 0 if hit else 1
    # a legitimate negation must NOT be flagged
    f = run(zh + "\n不得写成全部通过。\n", en + "\nIt must **not** be written as all passed.\n")
    legit_ok = not any("all passed" in x for x in f)
    print("  [%s] legitimate negation is not flagged" % ("OK" if legit_ok else "FALSE ALARM"))
    print("check_final_report selftest: %d / %d controls detected%s" % (len(controls) - bad, len(controls), "" if legit_ok and not bad else "  <-- CHECKER DEFECT"))
    return 1 if (bad or not legit_ok) else 0


def main():
    fails = run(open(ZH).read(), open(EN).read())
    print("report numbers: zh %d tokens / %d distinct | en %d tokens / %d distinct" % (
        sum(nums(open(ZH).read()).values()), len(nums(open(ZH).read())), sum(nums(open(EN).read()).values()), len(nums(open(EN).read()))))
    for f in fails:
        print("  FAIL", f)
    print("check_final_report: %s" % ("ALL OK" if not fails else "%d FAILURES" % len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv[1:] else main())
