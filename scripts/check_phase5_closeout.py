#!/usr/bin/env python3
"""Close-out consistency check (user item 6): every number quoted in the Phase-5
reports / README / methodology must be reproducible from the data files.

Each check recomputes a value from the raw data and asserts that the documents
quote exactly that value (and do not quote a known-wrong value).  The three git
assertions at the end describe the COMMITTED close-out state (run after the close-out
commit).  Documentation
strings that are checked are the Phase-5 report, the Phase-5 run record, the
methodology, README and D-052..D-054.  Exit 0 iff all checks pass.
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = os.path.join(ROOT, "data")
DOCS = {p: open(os.path.join(ROOT, p)).read() for p in (
    "records/phase_reports/05_phase_report.md", "records/05_mutation_testing.md",
    "docs/mutation_methodology.md", "README.md")}
DEC = open(os.path.join(ROOT, "records", "decisions.md")).read()
DEC5 = DEC[DEC.index("## D-052"):]
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))


def main():
    man = [json.loads(l) for l in open(os.path.join(D, "mutant_manifest.jsonl"))]
    st = collections.Counter(r["status"] for r in man)
    pairs = collections.Counter()
    for r in man:
        pairs.update(r["tri"])
    fin = [json.loads(l) for l in open(os.path.join(D, "mutant_mlir_dtype_final.jsonl"))]
    fst = collections.Counter(r["status"] for r in fin)
    fu = [json.loads(l) for l in open(os.path.join(D, "mutant_mlir_dtype_followup_results.jsonl"))]
    search = json.load(open(os.path.join(D, "mutant_mlir_dtype_followup_search.json")))
    W = json.load(open(os.path.join(D, "mutant_witnesses.json")))
    p3 = [json.loads(l) for l in open(os.path.join(D, "test_case_manifest.phase3.jsonl"))]
    p4 = [json.loads(l) for l in open(os.path.join(D, "stress_case_manifest.phase4.jsonl"))]
    n_chain = sum(1 for r in p3 if r["legality"] == "LEGAL" and r["status"] == "PASS" and json.load(open(os.path.join(ROOT, r["case_dir"], "case.json"))).get("chain"))
    n_p2 = sum(1 for r in p3 if r["legality"] == "LEGAL" and r["status"] == "PASS") - n_chain
    n_p4 = sum(1 for r in p4 if r["legality"] == "LEGAL" and r["oracle"]["status"] == "PASS")
    n_in = n_p2 + n_p4
    n_pairs = sum(pairs.values())
    k, s = st["KILLED"], st["SURVIVED"]
    mk, ms = fst["KILLED"], fst["SURVIVED"]
    full_killed = sum(1 for r in man if r["tri"].get("INDISTINGUISHED", 0) == 0)
    is_int_add = lambda r: (r["instruction"].split(".")[0].endswith("reduceadd") or r["instruction"].endswith("scatadd.ew")) and {r["orig_dtype"], r["new_dtype"]} <= {"i32", "u32"}
    eq = [r for r in fin if r["status"] == "EQUIVALENT"]
    eq_pure = sum(1 for r in eq if r["family"] in ("gather", "shift", "zip"))
    eq_id = sum(1 for r in eq if r["family"] == "id")
    eq_add = sum(1 for r in eq if is_int_add(r))
    km = collections.Counter(r["kill_mechanism"] for r in fin if r["status"] == "KILLED")
    # ---- test-set / pair counts ----
    check("test set 3548 = phase2 1226 + phase4 2322 (recomputed from manifests)", (n_p2, n_p4, n_in, n_chain) == (1226, 2322, 3548, 12), str((n_p2, n_p4, n_in, n_chain)))
    check("388 model-layer mutants, all KILLED, 0 SURVIVED", (len(man), k, s) == (388, 388, 0))
    check("evaluation pairs = 20708 = 16411 SV + 4297 IND + 0 EDO", (n_pairs, pairs["SPEC_VIOLATION"], pairs["INDISTINGUISHED"], pairs["EXACT_DIVERGENCE_ONLY"]) == (20708, 16411, 4297, 0))
    check("58/388 mutants killed on every input", full_killed == 58)
    check("MLIR: 116 mutants KILLED 56 / SURVIVED 0 / EQUIVALENT 60", (len(fin), mk, ms, fst["EQUIVALENT"]) == (116, 56, 0, 60))
    check("EQUIVALENT 60 = 48 pure movement + 4 id int<->int + 8 int add", (eq_pure, eq_id, eq_add) == (48, 4, 8) and eq_pure + eq_id + eq_add == 60, str((eq_pure, eq_id, eq_add)))
    check("kill mechanisms 4 AMESTATUS_UN_AND_OUTPUT + 52 OUTPUT_DIFFERS", km["AMESTATUS_UN_AND_OUTPUT"] == 4 and km["OUTPUT_DIFFERS"] == 52)
    check("follow-up: 11 real runs, 11 KILLED, DUT == oracle(new) on all 11", len(fu) == 11 and all(r["status"] == "KILLED" and r["dut_matches_oracle_of_new_dtype"] for r in fu))
    sc = collections.Counter(x["search"] for x in search)
    check("first-run search: 11 ORACLE_CAN_DISTINGUISH + 8 ORACLE_CANNOT_DISTINGUISH", (sc["ORACLE_CAN_DISTINGUISH"], sc["ORACLE_CANNOT_DISTINGUISH"]) == (11, 8))
    check("witnesses 388 / 388", len(W) == 388 and sum(1 for w in W if w["status"] == "HAS_WITNESS") == 388)
    # ---- the documents must quote the recomputed values ----
    rep = DOCS["records/phase_reports/05_phase_report.md"]
    check("05 report quotes 20708 and 'not a full cartesian product'", "20708" in rep and ("不是完整笛卡尔积" in rep or "非笛卡尔积" in rep))
    check("05 report quotes the three counts separately (3548 / 388 / 20708)", all(x in rep for x in ("**3548**", "**388**", "**20708**")))
    check("05 report has the round-trip section with the scope statement", "往返恒等" in rep and "不属于" in rep and "rt_uz" in rep and "rt_zu" in rep and "12" in rep)
    check("05 report quotes EQUIVALENT decomposition 48 + 4 + 8", "48 纯位搬运" in rep and "4 `mcolid.ew` / `mrowid.ew` i32↔u32" in rep and "8 整数 add" in rep)
    # Phase 6 erratum E-2: the id instructions are mcolid.ew / mrowid.ew (Ztt 6.26 / 6.108).  There is no instruction
    # named "mid.ew"; that string was a wrong abbreviation of the two and must not appear as an instruction name in any
    # Phase-5 document (the two assertions above/below used to lock the wrong name in and passed on it).
    for p, t in DOCS.items():
        check("%s: no nonexistent instruction name mid.ew" % p, "mid.ew" not in t)
    check("05 report: no stale '52 纯位搬运'", "52 纯位搬运" not in rep and "52 纯 32 位位搬运" not in rep)
    # The OLD phrasing described the campaign as "3548 inputs × 388 mutants" (a full cross product).
    # The corrected text legitimately contains "388 × 3548" INSIDE a negation ("not 388 × 3548").
    # So only the old affirmative sentence patterns are forbidden.
    OLD = ("输入 × 388 mutant", "输入 × 388 个 mutant", "× 388 mutant，", "× 388 mutant，三方对照", "对全部 3548 个真实输入求值")
    for p, t in DOCS.items():
        stale = [o for o in OLD if o in t]
        check("%s: no old affirmative cross-product phrasing" % p, not stale, str(stale))
        if p != "README.md":
            plain = t.replace("**", "")  # markdown bold must not hide the phrase from the check
            check("%s: explicitly says the evaluation is NOT a cartesian product" % p, ("不是完整笛卡尔积" in plain) or ("非笛卡尔积" in plain) or ("不是 388 × 3548" in plain))
    rec = DOCS["records/05_mutation_testing.md"]
    check("05 run record: per-operator table sums to 20708 / 16411 / 4297",
          "| **合计** | 20 类 | | | **388** | **20708** | **16411** | **4297** |" in rec)
    check("05 run record: round-trip exclusion + scope statement present", "主动排除" in rec and "往返恒等" in rec and "不属于" in rec)
    meth = DOCS["docs/mutation_methodology.md"]
    check("methodology: equivalence table has the id row with 4", "| `mcolid.ew` / `mrowid.ew` 的 i32↔u32 | 4 |" in meth and "| **合计** | **60** |" in meth)
    check("methodology: first-run candidates 71 = 48+4+8+19", "71" in meth and "19" in meth)
    check("D-052..D-054 present; D-054 states 20708 non-cartesian + 3580/3560 distinction", "## D-052" in DEC5 and "## D-053" in DEC5 and "## D-054" in DEC5 and "20708" in DEC5 and "3560" in DEC5)
    # ---- Phase-3 prose statistic (item 1) ----
    r3 = open(os.path.join(ROOT, "records", "phase_reports", "03_phase_report.md")).read()
    check("03 report: pairs 2580, PASS 2263, identity n = PASS+FAIL+N_EX+EXC", "2580（声明,用例）对" in r3 and "PASS 2263" in r3 and "n = PASS + FAIL + NOT_EXERCISED + EXC" in r3)
    # 2159 must only survive inside sentences that QUOTE the old wrong value; it must not be stated as a result any more.
    check("03 report: 2159 never stated as a result (only quoted inside the erratum)",
          "**PASS 2159**" not in r3 and "PASS 2159**" not in r3 and "2263（声明,用例）对 | **PASS 2263**" not in r3
          and all(("2159" in l and ("原报告" in l or "不是 2159" in l)) for l in r3.splitlines() if "2159" in l))
    check("03 validation: 2580 pairs / 2263 PASS", "2580 (claim, case) pairs" in open(os.path.join(ROOT, "records", "03_oracle_validation.md")).read())
    # ---- support matrix (item 4) ----
    import csv
    fm = list(csv.DictReader(open(os.path.join(D, "datatype_support_matrix.final.csv"))))
    pend = sum(1 for r in fm if "PENDING" in r["oracle_status"])
    tot = sum(int(r["oracle_status"].split("=")[1].split(" ")[0]) for r in fm if r["spec_support"] == "SPEC_SUPPORTED" and not r["operand_role"].startswith("INDEX"))
    check("final matrix: 106 rows, 0 PENDING, DATA PASS sum 3560", (len(fm), pend, tot) == (106, 0, 3560), str((len(fm), pend, tot)))
    # ---- git: Phase-5 data unchanged since the Phase-5 commit ----
    # These three assertions describe the COMMITTED close-out state and are meant to be run
    # AFTER the close-out commit: since 2effc88f2 nothing under data/results/tests/src may be
    # MODIFIED or DELETED, with ONE named exception, and the only ADDED paths are enumerated
    # prefixes.  (Run before the commits they fail -- by design: an uncommitted data file
    # is not a state this check certifies.)
    #   added : Phase-5 final matrix; Phase-6 isolation experiments (new directories only;
    #          user-approved, no gem5, no historical file touched); the three user-approved
    #          "都执行" outputs -- the 4 historical Buddy-MLIR issue reproductions (compile-time
    #          only, new dir), the R7-001 fix sweep R7-EXP-002 (new dir) and the R7-001 fix rerun
    #          (new run dir, run_id prefix r7-p2-cm-medium-, 3 cases, gem5).
    #          Phase 7 (D-058 / D-059, compute-from-existing-data only, no gem5, no historical
    #          file touched): the statistics / renderer / deliverable exporters under src/reporting/
    #          and the three exported data files.  The prefix list is extended EXPLICITLY per phase;
    #          it is never widened to a directory wildcard.  docs/, scripts/ and records/ are outside
    #          the scope of this assertion (they are documentation and checkers, reviewed by git log).
    #   modified: ONLY src/runner/run_phase2.py -- the R7-001 fix (buddy-llc --code-model=medium).
    #          No file under data/, results/, tests/ may be modified or deleted at all.
    import subprocess
    def g(*a):
        return subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True).stdout
    tracked = [l for l in g("diff", "--name-status", "2effc88f2", "--", "data", "results", "tests", "src").splitlines() if l.strip()]
    untracked = [l[3:] for l in g("status", "--short", "--", "data", "results", "tests", "src").splitlines() if l.startswith("??")]
    unstaged = [l for l in g("status", "--short", "--", "data", "results", "tests", "src").splitlines() if not l.startswith("??")]
    ALLOWED_ADDED = ("data/datatype_support_matrix.final.csv", "results/phase6_isolation/", "src/isolation/",
                     "results/phase6_repro/",
                     # Phase 7 (statistics + §19 deliverables; computed from existing data only):
                     "src/reporting/", "data/final_stats.json", "data/backend_compatibility_matrix.csv",
                     "data/backend_run_manifest.jsonl")
    # Prefixes that denote a RUN-ID (one directory below results/phase2_runs/), matched as "<prefix><run_id>/...".
    RUN_ID_PREFIXES = ("results/phase2_runs/r7-p2-cm-medium-",)
    ALLOWED_MODIFIED = ("src/runner/run_phase2.py",)
    def in_added(path):
        """Exact file, directory prefix (trailing '/') or run-id prefix (any single path component below it).
        Anything else is rejected -- in particular 'x.bak' next to an allowed 'x' (start of a string is not identity)."""
        if path in RUN_ID_PREFIXES:
            return False
        for p in RUN_ID_PREFIXES:
            if path.startswith(p):
                rest = path[len(p):]
                if "/" in rest and rest.split("/", 1)[0]:
                    return True                     # <prefix><run_id>/<file>  (the run_id is non-empty)
        for p in ALLOWED_ADDED:
            if p.endswith("/"):
                if path.startswith(p):
                    return True                     # a directory prefix: everything below it
            elif path == p:
                return True                         # a single file: exact match only
        return False
    # Self-test of the matcher itself (so the rule is checked on every run, not argued):
    MATCH_MUST_ACCEPT = ("data/final_stats.json", "data/datatype_support_matrix.final.csv", "src/reporting/build_final_stats.py",
                         "src/reporting/sub/x.py", "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/run_meta.json",
                         "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/case/result.json", "results/phase6_isolation/R7-EXP-001/experiment.json")
    MATCH_MUST_REJECT = ("data/final_stats.json.bak", "data/final_stats.jsonx", "data/datatype_support_matrix.final.csv.bak",
                         "src/reporting_evil/x.py", "src/reportingx/y.py", "data/evil.txt", "tests/phase2/x.mlir",
                         "results/phase2_runs/r7-p2-20261207T032243Z/run_meta.json", "results/phase2_runs/r7-p2-cm-medium-/x",
                         "results/phase2_runs/r7-p2-cm-medium-x", "data/final_stats.json/evil")
    check("git: allow-list matcher self-test (exact file / directory prefix / run-id prefix; near-miss names rejected)",
          all(in_added(p) for p in MATCH_MUST_ACCEPT) and not any(in_added(p) for p in MATCH_MUST_REJECT),
          str([p for p in MATCH_MUST_ACCEPT if not in_added(p)] + [p for p in MATCH_MUST_REJECT if in_added(p)]))
    # ---- Phase 7 / spec §19 shell wrappers: syntax + argument-parser self-check ONLY (never executed against the toolchain / gem5) ----
    # Each wrapper must (a) pass `bash -n`, (b) refuse to run without its required argument with a usage message and a non-zero
    # exit status, and (c) contain no `|| true` and no `2>/dev/null` (spec §19: failures are not masked, stderr is not swallowed).
    wrappers = ("run_dual_backend.sh", "run_ruyi_gem5.sh", "compare_backend_objects.sh", "verify_ownership.sh")
    wbad = []
    for w in wrappers:
        p = os.path.join(ROOT, "scripts", w)
        if not os.path.exists(p):
            wbad.append((w, "missing")); continue
        if subprocess.run(["bash", "-n", p], capture_output=True).returncode != 0:
            wbad.append((w, "bash -n"))
        r = subprocess.run(["bash", p], capture_output=True, text=True, cwd="/tmp")
        if r.returncode == 0 or "usage" not in (r.stderr + r.stdout).lower():
            wbad.append((w, "no-arg rc=%d" % r.returncode))
        t = open(p).read()
        code_lines = [l for l in t.splitlines() if not l.lstrip().startswith("#")]   # whole-line comments may QUOTE the forbidden idiom
        if any("|| true" in l or "2>/dev/null" in l for l in code_lines):
            wbad.append((w, "masks failures / swallows stderr"))
        if not os.access(p, os.X_OK):
            wbad.append((w, "not executable"))
    check("scripts: 4 spec-§19 wrappers pass bash -n, refuse without args (non-zero + usage), mask no failure, swallow no stderr, are executable", wbad == [], str(wbad))
    def allowed(line):                       # "A\t<path>" in the added prefixes, or "M\t<path>" exactly the named file
        st, path = line.split("\t", 1)
        return (st == "A" and in_added(path)) or (st == "M" and path in ALLOWED_MODIFIED)
    bad = [l for l in tracked if not allowed(l)]
    check("git: vs 2effc88f2 nothing under data/results/tests/src deleted; only modification is src/runner/run_phase2.py (R7-001 fix); "
          "additions only the final matrix + Phase-6 isolation + the 3 user-approved '都执行' outputs + Phase-7 statistics (src/reporting/, final_stats.json, backend_*.csv/jsonl)", bad == [], str(bad))
    bad_wt = [l for l in unstaged if not (l[:2].strip() == "M" and l[3:] in ALLOWED_MODIFIED)]
    check("git: no modified/deleted tracked file under data/results/tests/src (working tree) except src/runner/run_phase2.py", bad_wt == [], str(bad_wt))
    bad_un = [p for p in untracked if not in_added(p)]
    check("git: no untracked file under data/results/tests/src outside the allowed added prefixes", bad_un == [], str(bad_un))
    # The one permitted modification must BE the R7-001 fix and nothing else: the content of
    # src/runner/run_phase2.py (working tree AND committed) is pinned to the reviewed blob id of the
    # fix (buddy-llc --code-model=medium; see bugs/R7-001.md "修复执行记录", D-057).  The blob id is git's
    # content hash of the file, so any later edit -- however small -- makes this FAIL until it is
    # reviewed and the pin is updated explicitly.
    RUNNER_BLOB_R7_001_FIX = "87d59db7ae1e0adac71ac80d8bbc8388f1b413f3"
    wt_blob = g("hash-object", "src/runner/run_phase2.py").strip()
    wt_text = open(os.path.join(ROOT, "src", "runner", "run_phase2.py")).read()
    check("git: the only modified file src/runner/run_phase2.py is exactly the reviewed R7-001 fix (pinned blob id; "
          "--code-model=medium default; historical behaviour kept via --buddy-code-model default)",
          wt_blob == RUNNER_BLOB_R7_001_FIX and '--code-model=medium' in wt_text and 'default="medium"' in wt_text,
          str(dict(worktree_blob=wt_blob)))

    bad = 0
    for name, okc, detail in results:
        print("%s  %s%s" % ("PASS" if okc else "FAIL", name, ("  [%s]" % detail) if (detail and not okc) else ""))
        bad += not okc
    print("\n%d checks, %d failed" % (len(results), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
