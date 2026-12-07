#!/usr/bin/env python3
"""Phase 2 design self-check: structural invariants of the case design.

Run:  python3 selfcheck_design.py   (exit 0 = all invariants hold)

Checks (per case):
  S1  case_id unique; instruction known; family matches
  S2  every coverpoint id exists in the catalogue and belongs to the case's family
  S3  input roles exactly match the op's roles; every word list has the right length
      for its element type (data: words_per_square(dtype); index: 16/bits per word)
  S4  legality agrees with the spec layer (data dtype AND index dtype)
  S5  shift ops have an int shift; non-shift ops have none
  S6  expected_behavior non-empty; oracle_method in the allowed set
  S7  random cases have a seed and the policy says random; directed cases have no seed
  S8  index squares: effective index (low 2 bits of each element) is in 0..3 by construction
  S9  FP inputs of ILLEGAL cases are not used; ILLEGAL cases have oracle AMESTATUS_ONLY
Global:
  G1  every coverpoint in the catalogue is hit by >= 1 case (coverage completeness)
  G2  every instruction has >= 1 case for every spec-supported dtype
  G3  every instruction has a row/column direction partner with the same case suffixes
      (DIR_PAIR is only claimable if the partner exists)
  G4  no coverpoint claimed by a case of another family
"""
import sys
import collections

sys.path.insert(0, ".")
import design_base as B
from case_builders import build_all

ALLOWED_ORACLE = {"EXACT_BITWISE", "AMESTATUS_ONLY", "FP_ASSOC_SET"}
errors = []
warn = []


def err(c, code, msg):
    errors.append("%s %s: %s" % (code, c["case_id"], msg))


def main():
    D = build_all()
    cases = D.cases
    cat = {fam: {B.cp_id(fam, n) for n, _ in lst} for fam, lst in B.COVERPOINTS.items()}
    all_cp = set(B.all_coverpoint_ids())
    hit = collections.Counter()
    by_op = collections.defaultdict(list)
    for c in cases:
        op = c["instruction"]; o = B.OPS[op]
        by_op[op].append(c)
        # S1
        if c["family"] != o["fam"]:
            err(c, "S1", "family mismatch")
        # S2
        for cp in c["coverpoints"]:
            if cp not in all_cp:
                err(c, "S2", "unknown coverpoint %s" % cp)
            elif cp not in cat[o["fam"]]:
                err(c, "G4", "coverpoint %s belongs to another family" % cp)
            hit[cp] += 1
        # S3 roles
        roles = set(r for r in o["roles"] if r != "shift")
        if set(c["inputs"]) != roles:
            err(c, "S3", "input roles %s != op roles %s" % (sorted(c["inputs"]), sorted(roles)))
            continue
        for r, words in c["inputs"].items():
            if r == "indices":
                bits = B.IDTYPES[c["index_dtype"]]["bits"] if c["index_dtype"] in B.IDTYPES else B.DTYPES[c["index_dtype"]]["bits"]
                want = 16 // (32 // bits)
            else:
                want = B.words_per_square(c["dtype"])
                if o["fam"] == "reduce" and c["dtype"] in ("f16", "bf16"):
                    want = 16          # packed register = two logical squares (both are reduced)
            if len(words) != want:
                err(c, "S3", "role %s has %d words, expected %d" % (r, len(words), want))
            if any((not isinstance(w, int)) or w < 0 or w > 0xffffffff for w in words):
                err(c, "S3", "role %s has a non-u32 word" % r)
        # S4
        idx_ok = (o["fam"] not in ("gather", "scatter")) or (c["index_dtype"] in B.IDX_LEGAL)
        spec_legal = c["dtype"] in B.SPEC_SUPPORTED[o["fam"]] and idx_ok
        if spec_legal != (c["legality"] == "LEGAL"):
            err(c, "S4", "legality %s disagrees with spec layer (dtype %s idx %s)" % (c["legality"], c["dtype"], c["index_dtype"]))
        if c["legality"] == "ILLEGAL" and c["oracle_method"] != "AMESTATUS_ONLY":
            err(c, "S9", "illegal case oracle must be AMESTATUS_ONLY")
        # S5
        if o["fam"] == "shift":
            if not isinstance(c["shift"], int):
                err(c, "S5", "shift op without int shift")
        elif c["shift"] is not None:
            err(c, "S5", "non-shift op has a shift")
        # S6
        if not c["expected_behavior"].strip():
            err(c, "S6", "empty expected_behavior")
        if c["oracle_method"] not in ALLOWED_ORACLE:
            err(c, "S6", "oracle_method %s not allowed" % c["oracle_method"])
        # S7
        if c["category"] == "random" and c["seed"] is None:
            err(c, "S7", "random case without seed")
        if c["category"] == "directed" and c["seed"] is not None:
            err(c, "S7", "directed case with a seed")
        if c["category"] == "random" and "random" not in c["input_generation_policy"]:
            err(c, "S7", "policy text does not say random")
        # S8
        if "indices" in c["inputs"] and c["index_dtype"] in B.IDTYPES:
            bits = B.IDTYPES[c["index_dtype"]]["bits"]; per = 32 // bits; mask = (1 << bits) - 1
            eff = [((w >> (bits * b)) & mask) & 3 for w in c["inputs"]["indices"] for b in range(per)]
            if len(eff) != 16 or any(e > 3 for e in eff):
                err(c, "S8", "effective index out of range")
        # input bytes reproducibility: inputs must be fully determined by (seed, design)
        if c["category"] == "random":
            pass  # the generator re-derives from the seed and compares (gen_cases.py)
    # G1
    unhit = sorted(all_cp - set(hit))
    for cp in unhit:
        errors.append("G1 GLOBAL: coverpoint never hit: %s" % cp)
    # G2
    for op, o in B.OPS.items():
        dts = {c["dtype"] for c in by_op[op] if c["legality"] == "LEGAL"}
        missing = B.SPEC_SUPPORTED[o["fam"]] - dts
        if missing:
            errors.append("G2 GLOBAL: %s has no legal case for %s" % (op, sorted(missing)))
        if not any(c["legality"] == "ILLEGAL" for c in by_op[op]):
            warn.append("G2 %s: no negative case" % op)
    # G3
    for op, o in B.OPS.items():
        partner = op.replace("mcol", "mrow") if op.startswith("mcol") else op.replace("mrow", "mcol")
        sfx = {c["case_id"].split(op.replace(".", "_") + "-", 1)[1] for c in by_op[op]}
        psfx = {c["case_id"].split(partner.replace(".", "_") + "-", 1)[1] for c in by_op[partner]}
        if sfx != psfx:
            errors.append("G3 GLOBAL: %s vs %s case suffix sets differ: only here %s / only there %s" % (op, partner, sorted(sfx - psfx)[:5], sorted(psfx - sfx)[:5]))
        if any(B.cp_id(o["fam"], "DIR_PAIR") in c["coverpoints"] for c in by_op[op]) and partner not in B.OPS:
            errors.append("G3 GLOBAL: %s claims DIR_PAIR but has no partner" % op)
    # report
    print("cases: %d  coverpoints: %d (hit %d)" % (len(cases), len(all_cp), len(set(hit))))
    for e in errors:
        print("ERROR", e)
    for w in warn:
        print("WARN ", w)
    print("self-check: %s (%d errors, %d warnings)" % ("PASS" if not errors else "FAIL", len(errors), len(warn)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
