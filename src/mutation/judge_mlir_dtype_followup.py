#!/usr/bin/env python3
"""Phase 5 — judge the follow-up MLIR-layer M-DTYPE-01 cases (real gem5 run).

Each follow-up case carries NEW inputs on which the ORACLE says the original
datatype and the mutant datatype differ.  The gem5 output of the mutant is
judged against the oracle of the ORIGINAL datatype (the spec semantics the test
set asserts).  A FAIL here is a real kill by the real pipeline; a PASS means the
real DUT reproduced the original datatype's result even on an input where a
faithful implementation of the mutant datatype would not -- i.e. the mutant did
not take effect on the DUT for this instruction (reported, not hidden).
"""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("src/reference", "src/generators"):
    sys.path.insert(0, os.path.join(ROOT, p))
import compare_oracle as CO      # noqa: E402
import ame_model as M            # noqa: E402


def main():
    search = json.load(open(os.path.join(ROOT, "data", "mutant_mlir_dtype_followup_search.json")))
    run = os.path.join(ROOT, "results", "mutation", "mlir_dtype_followup_v1")
    out_rows = []
    for s in search:
        if s["search"] != "ORACLE_CAN_DISTINGUISH":
            continue
        res = json.load(open(os.path.join(run, s["followup_case"], "result.json")))
        case = json.load(open(os.path.join(run, s["followup_case"], "case.json")))
        assert case["dtype"] == s["orig_dtype"], (case["dtype"], s["orig_dtype"])
        # judge against the ORIGINAL datatype (case.json dtype == orig_dtype, with the new inputs)
        exp = CO.oracle_expected(case)
        actual = res["outs"]
        exp_words = [CO.to_output_words(s["orig_dtype"], sq) for sq in exp["outputs"]]
        # harness integrity: the inputs the guest actually ran (hard-coded in check.c) must be the designed ones
        chk = open(os.path.join(run, s["followup_case"], "check.c")).read()
        harness_ok = all(("0x%08xU" % w) in chk for role in case["inputs"] for w in case["inputs"][role][:3])
        reachable = res.get("trace_dut_hits") == 1 and res.get("gem5_rc") == 0 and not res.get("trap")
        bad = [(k, i) for k, (a, e) in enumerate(zip(actual, exp_words)) for i, (x, y) in enumerate(zip(a, e)) if (x & 0xffffffff) != (y & 0xffffffff)]
        if not harness_ok:
            verdict, status = "INVALID", "INVALID_HARNESS"
        elif not reachable:
            verdict, status = "INCONCLUSIVE", "INCONCLUSIVE"
        elif bad:
            verdict, status = "FAIL", "KILLED"
        else:
            verdict, status = "PASS", "MUTANT_NOT_EFFECTIVE_ON_DUT"
        # does the DUT output equal the oracle of the NEW (mutant) datatype?  (did the wrong type take effect?)
        newc = dict(case); newc["dtype"] = s["new_dtype"]
        exp_new = [CO.to_output_words(s["new_dtype"], sq) for sq in CO.oracle_expected(newc)["outputs"]]
        looks_like_new = all((x & 0xffffffff) == (y & 0xffffffff) for a, e in zip(actual, exp_new) for x, y in zip(a, e))
        out_rows.append(dict(case_id=s["followup_case"], parent_mutant=s["case_id"], mutant_id="M-DTYPE-01", instruction=s["instruction"],
                             orig_dtype=s["orig_dtype"], new_dtype=s["new_dtype"], input_hash=CO.inputs_hash(case["inputs"]), probe=s["probe"],
                             reachable=reachable, gem5_rc=res.get("gem5_rc"), amestatus=res.get("amestatus"), dut_hits=res.get("trace_dut_hits"),
                             harness_has_designed_inputs=harness_ok,
                             B=verdict, status=status, n_diff_words=len(bad),
                             first_diff=(("out%d.word%d" % (bad[0][0], bad[0][1]), "%08x" % actual[bad[0][0]][bad[0][1]], "%08x" % exp_words[bad[0][0]][bad[0][1]])) if bad else None,
                             dut_matches_oracle_of_new_dtype=looks_like_new,
                             oracle_new_first_word="%08x" % exp_new[0][0], oracle_orig_first_word="%08x" % exp_words[0][0]))
    out = os.path.join(ROOT, "data", "mutant_mlir_dtype_followup_results.jsonl")
    with open(out, "w") as f:
        for r in out_rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    st = collections.Counter(r["status"] for r in out_rows)
    print("follow-up M-DTYPE-01 cases (real gem5): %d  -> %s" % (len(out_rows), dict(st)))
    for r in out_rows:
        print("  %-18s %s->%s  %-26s dut==oracle(new): %-5s  first_diff=%s" % (
            r["instruction"], r["orig_dtype"], r["new_dtype"], r["status"], r["dut_matches_oracle_of_new_dtype"], r["first_diff"]))
    json.dump(dict(n=len(out_rows), status=dict(st), dut_matches_new=sum(1 for r in out_rows if r["dut_matches_oracle_of_new_dtype"])),
              open(os.path.join(ROOT, "data", "mutant_mlir_dtype_followup_summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
