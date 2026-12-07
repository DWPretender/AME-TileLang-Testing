"""Discriminating-power check of the Phase-3 comparison harness.

A harness that reports PASS for everything is worthless.  This script mutates
the *actual* (gem5) output in memory -- no file on disk is touched -- and
requires the harness verdict to flip from PASS to FAIL.

Mutations:
  * single-bit flips in the first and the last recorded output word
  * swapping two distinct columns / two distinct rows of OUT0 (a mutation is
    only applied when the two really differ, so it is never an identity)
  * negative cases: amestatus 0 / 2, md written, trap, ownership leak

Run:  python3 tests/reference/check_harness_discrimination.py
"""

import copy
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "src", "reference"))
import compare_oracle as C   # noqa: E402


def make_trial():
    orig_load = C.load_case

    def trial(row, mutate):
        case, res = orig_load(row)
        res = copy.deepcopy(res)
        changed = mutate(case, res)
        C.load_case = lambda r, _c=(case, res): copy.deepcopy(_c)
        try:
            return C.compare_case(row)["status"], changed
        finally:
            C.load_case = orig_load
    return trial


def flip_first(case, res):       res["outs"][0][0] ^= 1; return True
def flip_first31(case, res):     res["outs"][0][0] ^= 0x80000000; return True
def flip_last(case, res):        res["outs"][-1][-1] ^= 0x100; return True


def swap_cols(case, res):
    o = res["outs"][0]
    for a in range(4):
        for b in range(a + 1, 4):
            if any(o[k * 4 + a] != o[k * 4 + b] for k in range(4)):
                for k in range(4):
                    o[k * 4 + a], o[k * 4 + b] = o[k * 4 + b], o[k * 4 + a]
                return "cols %d,%d" % (a, b)
    return None


def swap_rows(case, res):
    o = res["outs"][0]
    for a in range(4):
        for b in range(a + 1, 4):
            if o[a * 4:a * 4 + 4] != o[b * 4:b * 4 + 4]:
                o[a * 4:a * 4 + 4], o[b * 4:b * 4 + 4] = o[b * 4:b * 4 + 4], o[a * 4:a * 4 + 4]
                return "rows %d,%d" % (a, b)
    return None


NEG_MUT = {
    "amestatus=0": lambda c, s: s.__setitem__("amestatus", "0x0") or True,
    "amestatus=2": lambda c, s: s.__setitem__("amestatus", "0x0000000000000002") or True,
    "md_written": lambda c, s: s["outs"][0].__setitem__(0, s["outs"][0][0] ^ 0x1000) or True,
    "trap": lambda c, s: s.__setitem__("trap", {"mcause": 2}) or True,
    "owner_leak": lambda c, s: s.__setitem__("owner_clear_after_release", False) or True,
}


def main():
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "test_case_manifest.jsonl"))]
    trial = make_trial()
    legal = [r for r in rows if r["legality"] != "ILLEGAL"]
    neg = [r for r in rows if r["legality"] == "ILLEGAL"]
    undetected, applied, skipped = [], 0, 0
    per_instr = {}
    for r in legal:
        instr = r["instruction"]
        st, _ = trial(r, lambda c, s: True)
        if st != "PASS":
            undetected.append((r["case_id"], "baseline", st)); continue
        for name, mu in (("first^1", flip_first), ("first^bit31", flip_first31), ("last^bit8", flip_last),
                         ("swap_cols", swap_cols), ("swap_rows", swap_rows)):
            st, changed = trial(r, mu)
            if changed is None:
                skipped += 1                 # identity mutation, nothing to detect
                continue
            applied += 1
            if st != "FAIL":
                undetected.append((r["case_id"], name, st))
            per_instr.setdefault(instr, {}).setdefault(name, 0)
            per_instr[instr][name] += 1
    for r in neg:
        st, _ = trial(r, lambda c, s: True)
        if st != "PASS":
            undetected.append((r["case_id"], "baseline", st)); continue
        for name, mu in NEG_MUT.items():
            st, _ = trial(r, mu)
            applied += 1
            if st != "FAIL":
                undetected.append((r["case_id"], name, st))
    print("legal cases: %d  negative cases: %d" % (len(legal), len(neg)))
    print("mutations applied: %d   identity mutations skipped: %d" % (applied, skipped))
    for instr in sorted(per_instr):
        print("  %-18s %s" % (instr, per_instr[instr]))
    print("undetected mutations: %d %s" % (len(undetected), undetected[:10]))
    print("RESULT:", "ALL DETECTED" if not undetected else "WEAK")
    return 1 if undetected else 0


if __name__ == "__main__":
    sys.exit(main())
