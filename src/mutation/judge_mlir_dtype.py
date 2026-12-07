#!/usr/bin/env python3
"""Phase 5 — judge the MLIR-layer M-DTYPE-01 mutants after the real pipeline run.

B verdict = gem5 output of the mutant vs the ORACLE OF THE ORIGINAL CASE (the
spec semantics the test set asserts).  Judged with the unchanged Phase-3 oracle
functions, exactly like the model-layer campaign.

Expected-effect audit (recorded, not assumed): for each mutant we state in
advance whether the instruction has any type-dependent semantics between the
two 32-bit datatypes:
  pure data movement (gather / id / shift / zip / unzip)  -> identical bit patterns
  are expected (candidate EQUIVALENT) unless the hardware rejects the tuple;
  arithmetic / compare (reduce, scatadd, scatmax)         -> a difference is
  expected (candidate KILLED), except where i32/u32 coincide on this input.
The verdict is still taken from the run; the audit only says what we expected.
"""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("src/reference", "src/generators", "src/mutation"):
    sys.path.insert(0, os.path.join(ROOT, p))
import compare_oracle as CO      # noqa: E402
import ame_model as M            # noqa: E402

TYPE_DEPENDENT = {"reduce", "scatter"}      # families whose result can depend on i32 vs u32 / int vs fp
SENTINEL = 0xDEADBEEF


def main():
    run = os.path.join(ROOT, "results", "mutation", "mlir_dtype_v2")
    man = json.load(open(os.path.join(ROOT, "data", "mutant_mlir_dtype_manifest.json")))
    out_rows = []
    for rec in man:
        d = os.path.join(run, rec["case_id"])
        res = json.load(open(os.path.join(d, "result.json")))
        # the ORIGINAL case (pre-image) and its oracle -- read from the historical Phase-2 tree, read-only
        src_dir = os.path.join(ROOT, "tests", "phase2", "cases", rec["source_dir"])
        case = json.load(open(os.path.join(src_dir, "case.json")))
        exp = CO.oracle_expected(case)
        dt = case["dtype"]
        actual = res["outs"]
        fam = case["family"]
        ame_un = int(res["amestatus"], 16) & 1 if res.get("amestatus") else None
        reachable = res.get("trace_dut_hits") == 1 and res.get("gem5_rc") == 0 and not res.get("trap")
        # ---- B verdict (same oracle functions as the model-layer campaign) ----
        if not reachable:
            verdict, method, reason = "INCONCLUSIVE", "NOT_REACHED", "gem5 rc=%s trap=%s dut_hits=%s" % (res.get("gem5_rc"), res.get("trap"), res.get("trace_dut_hits"))
        else:
            exp_words = [CO.to_output_words(dt, sq) for sq in exp["outputs"]]
            if len(exp_words) != len(actual):
                verdict, method, reason = "FAIL", "SHAPE", "%d outputs vs %d" % (len(actual), len(exp_words))
            elif case["instruction"] in ("mreduceadd.col", "mreduceadd.row") and M.F.is_fp(dt):
                ok, detail = CO.compare_assoc_set(case, exp, actual, dt)
                verdict = "PASS" if ok is True else ("FAIL" if ok is False else "INCONCLUSIVE")
                method, reason = "FP_ASSOC_SET", detail["note"]
            else:
                bad = [(k, i) for k, (a, e) in enumerate(zip(actual, exp_words)) for i, (x, y) in enumerate(zip(a, e)) if not CO.compare_exact([x], [y])]
                if bad:
                    k, i = bad[0]
                    verdict, method = "FAIL", "EXACT_BITWISE"
                    reason = "output %d: %d differing words; first word %d actual=%08x expected=%08x" % (k, len(bad), i, actual[k][i], exp_words[k][i])
                else:
                    verdict, method, reason = "PASS", "EXACT_BITWISE", "bit-exact match"
        # ---- the mutant's own expected effect (audit) ----
        if fam in TYPE_DEPENDENT:
            expected_effect = "DIFFERENT (type-dependent semantics)"
        else:
            expected_effect = "SAME (pure data movement, 32-bit widths)"
        sentinel_only = all(w == SENTINEL for x in actual for w in x)
        out_rows.append(dict(
            case_id=rec["case_id"], mutant_id="M-DTYPE-01", instruction=rec["instruction"], family=fam,
            orig_dtype=rec["orig_dtype"], new_dtype=rec["new_dtype"], orig_desc=rec["orig_desc"], new_desc=rec["new_desc"],
            source_case=rec["source_case"], source_input_hash=CO.inputs_hash(case["inputs"]),
            pre_mlir_sha256=rec["pre"]["sha256"], post_mlir_sha256=rec["post"]["sha256"], diff_sha256=rec["diff_sha256"],
            A="PASS", B=verdict, method=method, reason=reason,
            reachable=reachable, gem5_rc=res.get("gem5_rc"), app_exit=res.get("gem5_app_exit"), trap=res.get("trap"),
            dut_hits=res.get("trace_dut_hits"), amestatus=res.get("amestatus"), amestatus_un=ame_un,
            output_is_sentinel=sentinel_only, expected_effect=expected_effect,
            n_diff_words=sum(1 for a, e in zip(actual, exp_words) for x, y in zip(a, e) if (x & 0xffffffff) != (y & 0xffffffff)),
            first_diff=next((("out%d.word%d" % (k, i), "%08x" % x, "%08x" % y)
                             for k, (a, e) in enumerate(zip(actual, exp_words))
                             for i, (x, y) in enumerate(zip(a, e)) if (x & 0xffffffff) != (y & 0xffffffff)), None),
        ))
    # ---- mutant status (§5.3) ----
    for r in out_rows:
        if not r["reachable"]:
            r["status"] = "INCONCLUSIVE"
        elif r["B"] == "FAIL" and r["amestatus_un"] == 1:
            r["status"] = "KILLED"            # detected: the hardware rejected the wrong tuple (UN=1) and the output is not the oracle's
            r["kill_mechanism"] = "AMESTATUS_UN_AND_OUTPUT"
        elif r["B"] == "FAIL":
            r["status"] = "KILLED"
            r["kill_mechanism"] = "OUTPUT_DIFFERS"
        elif r["B"] == "INCONCLUSIVE":
            r["status"] = "INCONCLUSIVE"
        else:
            r["status"] = "EQUIVALENT_CANDIDATE"   # B = PASS: the mutant reproduced the oracle exactly on this input
    out = os.path.join(ROOT, "data", "mutant_mlir_dtype_results.jsonl")
    with open(out, "w") as f:
        for r in out_rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    # ---- summary ----
    st = collections.Counter(r["status"] for r in out_rows)
    print("MLIR-layer M-DTYPE-01 mutants: %d" % len(out_rows))
    print("  status:", dict(st))
    print("  kill mechanisms:", dict(collections.Counter(r.get("kill_mechanism") for r in out_rows if r["status"] == "KILLED")))
    # audit: expected vs observed
    agree = collections.Counter()
    for r in out_rows:
        obs = "DIFFERENT" if r["status"] == "KILLED" else ("SAME" if r["status"] == "EQUIVALENT_CANDIDATE" else "OTHER")
        agree[(r["family"], r["expected_effect"].split(" ")[0], obs)] += 1
    print("  audit (family, expected, observed):")
    for k, v in sorted(agree.items()):
        print("     %-8s %-10s %-10s %d" % (k[0], k[1], k[2], v))
    print("  by instruction / dtype change:")
    per = collections.defaultdict(collections.Counter)
    for r in out_rows:
        per[(r["instruction"], r["orig_dtype"] + "->" + r["new_dtype"])][r["status"]] += 1
    for k in sorted(per):
        print("     %-18s %-10s %s" % (k[0], k[1], dict(per[k])))
    json.dump(dict(n=len(out_rows), status=dict(st), kill_mechanisms=dict(collections.Counter(r.get("kill_mechanism") for r in out_rows if r["status"] == "KILLED")),
                   reachable=sum(1 for r in out_rows if r["reachable"]), amestatus_un=sum(1 for r in out_rows if r["amestatus_un"] == 1),
                   audit={"%s|%s|%s" % k: v for k, v in agree.items()}),
              open(os.path.join(ROOT, "data", "mutant_mlir_dtype_summary.json"), "w"), indent=1)
    print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
