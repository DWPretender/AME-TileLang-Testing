#!/usr/bin/env python3
"""Phase 4 observation: which association-tree shapes are consistent with the DUT
on every non-trivial FP reduce-add line of the Phase-4 run.

This is an OBSERVATION, not a conformance verdict: Ztt §6.100 / §6.101 define the
tree shape as implementation-defined, so any member of the 5-tree set is a PASS.
The script reads data/stress_case_manifest.phase4.jsonl (the oracle's per-line
`leaves` / `set` / `actual` records) and, for every line whose 5-tree set is not a
singleton, computes which of the Catalan(3) = 5 shapes reproduce the DUT value.

Output: data/assoc_tree_observation.phase4.json + a printed summary.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src", "reference"))
import ame_model as M          # noqa: E402  (read-only use of the Phase-3 model: the 5 shapes and evaluate_tree)

LEFT_DEEP = "(((L+L)+L)+L)"


def main():
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "stress_case_manifest.phase4.jsonl"))]
    assoc = [r for r in rows if r["oracle"]["comparison_method"] == "FP_ASSOC_SET"]
    shapes_all = collections.Counter()
    left_deep_only = collections.Counter()
    left_deep_among = collections.Counter()
    lines_total = collections.Counter()
    nontriv_cases = collections.Counter()
    cases_all_left_deep = collections.Counter()
    cases_single_shape = collections.Counter()
    counter_examples = []
    per_case = []
    for r in assoc:
        dt = r["dtype"]
        votes = collections.Counter()
        n_lines = 0
        for L in r["oracle_detail"]["per_line"]:
            if len(L["set"]) < 2:
                continue
            n_lines += 1
            leaves = [int(x, 16) for x in L["leaves"]]
            actual = int(L["actual"], 16)
            _, per_tree = M.all_association_results(dt, leaves)
            match = tuple(sorted({shape for shape, res in per_tree if res == actual}))
            votes[match] += 1
            lines_total[dt] += 1
            if LEFT_DEEP not in match:
                counter_examples.append((r["case_id"], dt, L["sq"], L["line"], L["leaves"], L["actual"], match))
            else:
                left_deep_among[dt] += 1
                if match == (LEFT_DEEP,):
                    left_deep_only[dt] += 1
            for s in match:
                shapes_all[(dt, s)] += 1
        if n_lines:
            nontriv_cases[dt] += 1
            per_case.append(dict(case_id=r["case_id"], dtype=dt, instruction=r["instruction"], policy=r["stress_policy"],
                                 nontrivial_lines=n_lines, matching_shapes_per_line={" | ".join(k): v for k, v in votes.items()}))
            if all(LEFT_DEEP in k for k in votes):
                cases_all_left_deep[dt] += 1
            if len(votes) == 1:
                cases_single_shape[dt] += 1
    summary = dict(
        note="OBSERVATION only (Ztt §6.100: tree shape implementation-defined). PASS/FAIL is decided by set membership, not by this file.",
        fp_assoc_set_cases=len(assoc),
        cases_with_nontrivial_set=dict(nontriv_cases),
        nontrivial_lines=dict(lines_total),
        lines_where_left_deep_matches=dict(left_deep_among),
        lines_where_left_deep_is_the_ONLY_matching_shape=dict(left_deep_only),
        cases_where_every_nontrivial_line_is_consistent_with_left_deep=dict(cases_all_left_deep),
        counter_examples_to_left_deep=counter_examples,
        shape_hits_by_dtype={"%s|%s" % k: v for k, v in sorted(shapes_all.items())},
        per_case=per_case,
    )
    out = os.path.join(ROOT, "data", "assoc_tree_observation.phase4.json")
    json.dump(summary, open(out, "w"), indent=1)
    print("FP_ASSOC_SET cases: %d   with a non-singleton set: %s" % (len(assoc), dict(nontriv_cases)))
    print("non-trivial lines: %s" % dict(lines_total))
    print("lines consistent with left-deep ((a+b)+c)+d: %s   (unique match: %s)" % (dict(left_deep_among), dict(left_deep_only)))
    print("counter-examples to left-deep: %d" % len(counter_examples))
    for c in counter_examples:
        print("   ", c)
    print("wrote", os.path.relpath(out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
