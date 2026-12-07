#!/usr/bin/env python3
"""Verify the R7-EXP-002 sweep record (sweep.jsonl) independently of the experiment script.

The experiment script's own safety assertion was mis-specified three times (see void_run*/VOID.md and the valid
run's history in records/WORKLOG.md); this script re-derives every claim from the SAVED record only, so the
claims in summary.json do not depend on the experiment script having been right.  Exit 0 iff all hold.
"""
import collections
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(ROOT, "results/phase6_isolation/R7-EXP-002")
HIST = os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z")


def main():
    rows = [json.loads(l) for l in open(os.path.join(D, "sweep.jsonl"))]
    summ = json.load(open(os.path.join(D, "summary.json")))
    checks = {}

    def check(name, cond, detail=""):
        checks[name] = dict(ok=bool(cond), detail=str(detail)[:400])
        print("%s  %s  %s" % ("PASS" if cond else "FAIL", name, str(detail)[:160]))

    check("1258 rows", len(rows) == 1258, len(rows))
    check("case set == historical run directory", {r["case_id"] for r in rows} == {n for n in os.listdir(HIST) if n.startswith("R7-")})
    # --- the historical objects are re-hashed here, not trusted from the record ---
    hist_sha = {cid: hashlib.sha256(open(os.path.join(HIST, cid, "buddy.o"), "rb").read()).hexdigest() for cid in {r["case_id"] for r in rows}}
    check("recorded historical sha256 == buddy.o on disk (re-hashed)", all(r["historical_buddy_object_sha256"] == hist_sha[r["case_id"]] for r in rows))
    # --- P1: default-mode object == historical object, all cases ---
    p1 = [r["case_id"] for r in rows if r["mode_results"]["default"]["buddy_object_sha256"] != hist_sha[r["case_id"]]]
    check("P1 default-mode buddy.o == historical buddy.o for all 1258", not p1, p1[:5])
    # --- P2: no constant pool -> the fix is a no-op ---
    nopool = [r for r in rows if not r["mode_results"]["medium"]["has_pool_label"]]
    p2 = [r["case_id"] for r in nopool if r["mode_results"]["medium"]["buddy_object_sha256"] != r["mode_results"]["default"]["buddy_object_sha256"]]
    check("P2 fix is a no-op for every case without .LCPI (n=%d)" % len(nopool), not p2, p2[:5])
    # --- P3: with constant pool -> object changes and lui %hi is replaced by auipc %pcrel_hi ---
    pool = [r for r in rows if r["mode_results"]["medium"]["has_pool_label"]]
    p3 = [r["case_id"] for r in pool if not (r["mode_results"]["medium"]["buddy_object_sha256"] != r["mode_results"]["default"]["buddy_object_sha256"]
                                            and r["mode_results"]["medium"]["has_pcrel_auipc"] and not r["mode_results"]["medium"]["has_abs_hi"]
                                            and r["mode_results"]["default"]["has_abs_hi"] and not r["mode_results"]["default"]["has_pcrel_auipc"])]
    check("P3 constant-pool cases: object changes, lui %%hi(.LCPI -> auipc %%pcrel_hi, both directions (n=%d)" % len(pool), not p3, p3[:5])
    # --- P4: the constant-pool set == the 3 historical Buddy link failures ---
    fail_hist = {cid for cid in hist_sha if json.load(open(os.path.join(HIST, cid, "result.json")))["buddy_link_status"] == "FAIL"}
    check("P4 constant-pool set == historical Buddy link failures", {r["case_id"] for r in pool} == fail_hist, sorted(fail_hist))
    # --- all stages rc=0 in both modes; the LLVM IR is the same object in both modes and equals the historical one ---
    st_bad = [r["case_id"] for r in rows for m in ("default", "medium") if any(r["mode_results"][m]["stages"][k] != 0 for k in ("lower", "translate", "llc", "assemble"))]
    check("lower/translate/llc/assemble rc=0 in both modes for all cases", not st_bad, st_bad[:5])
    ir_bad = [r["case_id"] for r in rows if not (r["mode_results"]["default"]["llvm_ir_sha256"] == r["mode_results"]["medium"]["llvm_ir_sha256"] == r["historical_llvm_ir_sha256"])]
    check("LLVM IR identical in both modes and equal to the historical buddy.ll", not ir_bad, ir_bad[:5])
    # --- safety: exactly two intercepted commands per run; tails name probe.elf then probe_ruyi.elf of that case ---
    runs = [(r["case_id"], m, r["mode_results"][m]["intercepted"]) for r in rows for m in ("default", "medium")]
    cnt = collections.Counter(len(x) for _, _, x in runs)
    check("exactly 2 intercepted commands per run (2516 runs)", dict(cnt) == {2: len(runs)}, dict(cnt))
    order_bad = [(c, m) for c, m, x in runs if not (x[0]["tail"].rstrip().endswith("/%s/probe.elf" % c) and x[1]["tail"].rstrip().endswith("/%s/probe_ruyi.elf" % c))]
    check("intercepted commands are, in order, the Buddy-object link (probe.elf) and the Ruyi-fallback link (probe_ruyi.elf) of the same case", not order_bad, order_bad[:3])
    other = [(c, m) for c, m, x in runs for e in x if ("gem5.opt" in e["tail"] or "llvm-objdump" in e["tail"] or "link.ld" not in e["tail"])]
    check("no intercepted command is a gem5 / objdump invocation (every tail carries the linker script)", not other, other[:3])
    check("no ELF was produced (flag recorded per run)", not any(r["mode_results"][m]["any_elf_in_scratch"] for r in rows for m in ("default", "medium")))
    check("no ELF in the output directory", not [n for n in os.listdir(D) if n.endswith(".elf")])
    check("summary.json prediction flags agree", summ["predictions_held"] == {"P1": not p1, "P2": not p2, "P3": not p3, "P4": {r["case_id"] for r in pool} == fail_hist})
    check("summary.json verdict counts agree", summ["verdict_counts"] == dict(collections.Counter(r["verdict"] for r in rows)), summ["verdict_counts"])

    # store the independent verification next to the summary (does not modify summary.json)
    out = os.path.join(D, "verification.json")
    nfail = sum(1 for c in checks.values() if not c["ok"])
    json.dump(dict(verified_by="src/isolation/verify_exp_002.py", n_checks=len(checks), n_failed=nfail,
                   supersedes=("summary.json -> safety.exactly_two_link_commands_per_run_in_order_buddy_then_ruyi_fallback and "
                               "safety.any_other_tool_command_intercepted are MIS-SET in the saved summary.json: the experiment script's "
                               "predicate looked for 'check.c' inside the recorded 200-character command tail, where it never appears "
                               "(it sits in the middle of the 1070-character link command). The experiment script exited 1 because of "
                               "that predicate. The saved record itself shows 2 intercepted commands for every one of the 2516 runs, "
                               "naming probe.elf then probe_ruyi.elf of the same case; this file is the authoritative verification."),
                   checks=checks), open(out, "w"), indent=1)
    print("%d checks, %d failed" % (len(checks), nfail))
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
