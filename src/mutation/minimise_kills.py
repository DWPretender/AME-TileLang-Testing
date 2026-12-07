#!/usr/bin/env python3
"""Phase 5 — single-instruction isolation + input minimisation (task spec §5.5 item 7).

For one representative KILLED mutant of every operator class the killing input
is MINIMISED: starting from the real killing case, every input word is in turn
replaced by a simpler value (0, then 1, then a small constant); a replacement is
kept iff the mutant is still killed (B = FAIL under the oracle contract).  The
result is the smallest input (fewest non-zero words, then smallest values) that
still tells the mutant from the spec -- the minimal counterexample.

Isolation: each mutant is applied to ONE instruction only (the model never
chains); the record shows the single instruction, the mutation, the minimal
input and the first differing word, so the faulty semantics can be read off.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("src/reference", "src/generators", "src/mutation/operators", "src/mutation"):
    sys.path.insert(0, os.path.join(ROOT, p))
import compare_oracle as CO      # noqa: E402
import catalog as C              # noqa: E402
import mutant_model as MM        # noqa: E402
import ame_model as M            # noqa: E402
import run_campaign as RC        # noqa: E402  (load_cases / operands_of / judge)
from common import first_diff, fmt_diff   # noqa: E402

SIMPLIFIERS = (0, 1, 2, 3)        # tried in this order per word; "index" words use 0..N-1


def killed(o, instr, dt, inputs, index_dtype, shift):
    """Is the mutant still killed on these input words?  The oracle is recomputed for THE SAME
    input words (never the oracle of another input), with the campaign's judge."""
    case = {"inputs": inputs, "instruction": instr, "dtype": dt, "index_dtype": index_dtype, "shift": shift}
    try:
        exp = CO.oracle_expected(case)
        m = MM.evaluate_mutant(o["id"], instr, dt, RC.operands_of(case), shift=shift)
    except Exception:              # noqa: BLE001
        return False
    words = [CO.to_output_words(dt, sq) for sq in m["outputs"]]
    verdict, _method, _reason = RC.judge(case, exp, words)
    return verdict == "FAIL"


def minimise(o, instr, dt, case):
    """Return (minimised inputs, n_nonzero_before, n_nonzero_after)."""
    ins = {k: list(v) for k, v in case["inputs"].items()}
    shift = RC.shift_of(case)
    idt = case.get("index_dtype")
    before = sum(1 for v in ins.values() for w in v if w != 0)
    ops = dict(ins)
    assert killed(o, instr, dt, ops, idt, shift), "source case does not kill this mutant"
    for role in list(ops):
        for i in range(len(ops[role])):
            cur = ops[role][i]
            if cur == 0:
                continue
            for cand in SIMPLIFIERS:
                if cand == cur:
                    break
                trial = {k: list(v) for k, v in ops.items()}
                trial[role][i] = cand
                if killed(o, instr, dt, trial, idt, shift):
                    ops = trial
                    break
    after = sum(1 for v in ops.values() for w in v if w != 0)
    assert killed(o, instr, dt, ops, idt, shift), "minimisation lost the kill"
    return ops, before, after


def main():
    cases = RC.load_cases()
    by_id = {cid: (ph, case, outs) for ph, case, outs, cid in cases}
    man = [json.loads(l) for l in open(os.path.join(ROOT, "data", "mutant_manifest.jsonl"))]
    # one representative per operator class: the first KILLED (i32 if available) mutant
    rep = {}
    for r in man:
        if r["status"] != "KILLED":
            continue
        key = r["mutant_id"]
        pref = 0 if r["dtype"] == "i32" else 1
        if key not in rep or pref < rep[key][0]:
            rep[key] = (pref, r)
    out_rows = []
    for mid in sorted(rep):
        _, r = rep[mid]
        o = C.BY_ID[mid]
        kill = r["killed_by"][0]
        ph, case, outs = by_id[kill["case_id"]]
        mini, before, after = minimise(o, case["instruction"], case["dtype"], case)
        mcase = dict(case, inputs=mini)
        # what does the mutant do on the minimal input?  show the oracle vs mutant first difference (same input!)
        m = MM.evaluate_mutant(mid, case["instruction"], case["dtype"], RC.operands_of(mcase), shift=RC.shift_of(case))
        mw = [CO.to_output_words(case["dtype"], sq) for sq in m["outputs"]]
        ew = [CO.to_output_words(case["dtype"], sq) for sq in CO.oracle_expected(mcase)["outputs"]]
        fd = fmt_diff(first_diff(mw, ew))
        assert fd is not None, "minimal input does not kill %s" % mid
        out_rows.append(dict(mutant_id=mid, kind=o["kind"], instruction=r["instruction"], dtype=r["dtype"], source_killing_case=kill["case_id"], phase=ph,
                             shift=RC.shift_of(case), minimal_inputs=mini, n_nonzero_words_before=before, n_nonzero_words_after=after,
                             words_zeroed=before - after, first_diff_minimal=fd,
                             definition=o["definition"], isolated_single_instruction=True))
        print("  %-12s %-16s %-4s nonzero %3d -> %3d  first diff %s" % (mid, r["instruction"], r["dtype"], before, after, fd))
    out = os.path.join(ROOT, "data", "mutant_minimal_counterexamples.json")
    json.dump(out_rows, open(out, "w"), indent=1)
    print("wrote", os.path.relpath(out, ROOT), "(%d operator classes)" % len(out_rows))


if __name__ == "__main__":
    main()
