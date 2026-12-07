"""Cross-check of the Phase-2 *prose* expectations against the Oracle.

Phase 2 did not store a numeric expected output.  It did store an
`expected_behavior` prose text, and some of those texts contain concrete,
machine-checkable claims.  This script evaluates each such claim with the
independent Oracle (NOT with the gem5 output) so that the historical
declaration and the Oracle can be seen to agree -- or not.

Each check prints the case ids it covers and PASS/FAIL per claim.  A claim
that cannot be checked from the data at hand is reported as NOT_EXERCISED,
never as PASS.

Run:  python3 tests/reference/check_prose_claims.py
"""

import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "src", "reference"))
import ame_fp as F        # noqa: E402
import ame_model as M     # noqa: E402

SENTINEL = 0xDEADBEEF
rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "test_case_manifest.jsonl"))]
legal = [r for r in rows if r["legality"] != "ILLEGAL"]


def load(r):
    return json.load(open(os.path.join(r["case_dir"], "case.json")))


def oracle(case):
    ins = case["inputs"]
    instr, dt = case["instruction"], case["dtype"]
    chain = case.get("chain")
    chain = chain[0] if chain else None
    if "gather" in instr:
        ops, sh = {"src": ins["src"], "indices": ins["indices"]}, None
    elif "shift" in instr:
        ops, sh = {"src": ins["src"]}, int(case["shift"])
    elif "id" in instr:
        ops, sh = {}, None
    elif "zip" in instr:
        ops, sh = {"dst0": ins["dst0"], "dst1": ins["dst1"]}, None
    elif instr.startswith("mreduce"):
        ops, sh = {"src": ins["src"]}, None
    else:
        ops, sh = {"dst": ins["dst"], "values": ins["values"], "indices": ins["indices"]}, None
    return M.evaluate(instr, dt, ops, shift=sh, chain=chain)


def words_of(dt, flat):
    if M.PACK_FACTOR[dt] == 1:
        return M.to_words(dt, [flat])
    return M.to_words(dt, [flat[:16], flat[16:]])


results = []


def claim(name, ids, fn):
    """Evaluate fn(case, row) for every case.  fn returns True (claim holds),
    False (claim violated), or a string starting with NOT_EXERCISED."""
    counts = {"PASS": 0, "FAIL": 0, "NOT_EXERCISED": 0, "EXC": 0}
    detail = []
    for cid in ids:
        r = next(x for x in legal if x["case_id"] == cid)
        c = load(r)
        try:
            ok = fn(c, r)
        except Exception as e:  # noqa: BLE001
            ok = "EXC:%s" % e
        if ok is True:
            counts["PASS"] += 1
        elif ok is False:
            counts["FAIL"] += 1
            detail.append((cid, "FAIL"))
        elif str(ok).startswith("NOT_EXERCISED"):
            counts["NOT_EXERCISED"] += 1
            detail.append((cid, str(ok)))
        else:
            counts["EXC"] += 1
            detail.append((cid, str(ok)))
    results.append((name, len(ids), counts, detail))


# ---- claim 1: FP reduce-add [-0]*4 -> -0 ------------------------------------
def c1(c, r):
    src = M.from_words(c["dtype"], c["inputs"]["src"])
    # the claim is about an all -0 line; this case must contain one
    ebits = M.ELEM_BITS[c["dtype"]]
    nz = F.FMT[c["dtype"]].nz
    has_all_nz_line = False
    for sq in src:
        for l in range(4):
            line = [sq[k * 4 + l] for k in range(4)] if c["instruction"].endswith(".col") else [sq[l * 4 + k] for k in range(4)]
            if all(v == nz for v in line):
                has_all_nz_line = True
    if not has_all_nz_line:
        return "NOT_EXERCISED(no all -0 line)"
    out = oracle(c)
    sq = out["outputs"][0] if M.PACK_FACTOR[c["dtype"]] == 1 else out["outputs"][0]
    outs = M.unpack_elements(c["dtype"], words_of(c["dtype"], sq))
    if c["instruction"].endswith(".col"):
        l = next(l for l in range(4) if all(src[0][k * 4 + l] == nz for k in range(4)))
        return all(outs[k * 4 + l] == nz for k in range(4))
    l = next(l for l in range(4) if all(src[0][l * 4 + k] == nz for k in range(4)))
    return all(outs[l * 4 + k] == nz for k in range(4))


claim("reduce-add FP: a [-0]*4 line yields -0 (no semantic-zero term)",
      [r["case_id"] for r in legal if r["instruction"] in ("mreduceadd.col", "mreduceadd.row") and F.is_fp(r["dtype"])], c1)


# ---- claim 2: zip -> unzip / unzip -> zip restores the inputs bit-for-bit ----
def c2(c, r):
    if not c.get("chain"):
        return "NOT_EXERCISED(not chained)"
    out = oracle(c)
    return out["outputs"][2] == M.unpack_elements(c["dtype"], c["inputs"]["dst0"]) and \
           out["outputs"][3] == M.unpack_elements(c["dtype"], c["inputs"]["dst1"])


claim("chained zip/unzip inverse restores (A, B) bit-for-bit",
      [r["case_id"] for r in legal if "zip" in r["instruction"]], c2)


# ---- claim 3: identity D[i,j] = j / = i -------------------------------------
def c3(c, r):
    out = M.unpack_elements(c["dtype"], words_of(c["dtype"], oracle(c)["outputs"][0]))
    exp = [j if c["instruction"] == "mcolid.ew" else i for i in range(4) for j in range(4)]
    return out == exp


claim("ID: D[i,j] = j (col) / D[i,j] = i (row)", [r["case_id"] for r in legal if "id" in r["instruction"]], c3)


# ---- claim 4: movement copies NaN payload / signed zero / subnormal exactly --
def c4(c, r):
    if not F.is_fp(c["dtype"]):
        return "NOT_EXERCISED(integer dtype)"
    src = M.unpack_elements(c["dtype"], c["inputs"]["src"])
    dt = c["dtype"]
    kinds = set(F.classify(dt, v) for v in src)
    if not ({"nan", "zero"} & kinds):
        return "NOT_EXERCISED(no NaN/zero in input)"
    out = M.unpack_elements(dt, words_of(dt, oracle(c)["outputs"][0]))
    # every output element must be some input element with identical bits
    return all(v in src for v in out) and (any(F.classify(dt, v) == "nan" for v in out) or "nan" not in kinds)


claim("gather/shift: NaN payloads, -0/+0, subnormals copied bit-for-bit (no canonicalisation)",
      [r["case_id"] for r in legal if ("gather" in r["instruction"] or "shift" in r["instruction"]) and F.is_fp(r["dtype"])], c4)


# ---- claim 5: md fully overwritten (no sentinel survives unless it is input) --
def c5(c, r):
    inp = set()
    for role, ws in c["inputs"].items():
        inp.update(w & 0xffffffff for w in ws)
    out = oracle(c)
    for sq in out["outputs"]:
        for w in words_of(c["dtype"], sq):
            if (w & 0xffffffff) == SENTINEL and SENTINEL not in inp:
                return False
    return True


claim("'md fully overwritten': OUT registers contain no sentinel word",
      [r["case_id"] for r in legal if r["instruction"] not in ("mcolid.ew", "mrowid.ew") or True], c5)


# ---- claim 6: shift zero fill = +0 bits -------------------------------------
def c6(c, r):
    src = M.unpack_elements(c["dtype"], c["inputs"]["src"])
    c_shift = M.shift_offset(int(c["shift"]))   # low 32 bits of rs1, signed
    # find a shifted-out coordinate
    col = c["instruction"] == "mcolshift.ew.x"
    zeros_expected = []
    for i in range(4):
        for j in range(4):
            t = (j + c_shift) if col else (i + c_shift)
            if not (0 <= t < 4):
                zeros_expected.append(i * 4 + j)
    if not zeros_expected:
        return "NOT_EXERCISED(no shifted-out element)"
    out = M.unpack_elements(c["dtype"], words_of(c["dtype"], oracle(c)["outputs"][0]))
    return all(out[k] == 0 for k in zeros_expected)


claim("shift: shifted-in elements are zero(Md[md]) = all-zero bits (+0 for FP)",
      [r["case_id"] for r in legal if "shift" in r["instruction"]], c6)


# ---- claim 7 (Phase-2 prose: "inputs identical -> outputs identical") --------
# Phase 2 wrote "[inputs identical -> outputs identical]" on the same_value
# zip/unzip cases.  Per Ztt 6.28/6.29 ms1 receives the FIRST halves of A and B
# and ms2 the SECOND halves, so with A == B the two outputs are NOT equal:
# each output element is interleaved with its twin.  The Oracle follows the
# spec (and agrees with gem5).  This claim is checked in its SPEC-correct form;
# the prose is recorded in records/03_oracle_validation.md as a Phase-2
# declaration error.  The literal Phase-2 claim is ALSO evaluated and reported
# so that the disagreement is visible rather than hidden.
def c7_spec(c, r):
    A = M.unpack_elements(c["dtype"], c["inputs"]["dst0"])
    B = M.unpack_elements(c["dtype"], c["inputs"]["dst1"])
    if A != B:
        return "NOT_EXERCISED(inputs differ)"
    out = oracle(c)
    o0, o1 = out["outputs"][0], out["outputs"][1]
    # spec formulas evaluated independently of ame_model (index arithmetic)
    N = 4
    col = c["instruction"] in ("mcolzip.ew", "mcolunzip.ew")
    unzip = "unzip" in c["instruction"]
    e0 = [0] * 16
    e1 = [0] * 16
    for i in range(N):
        for j in range(N):
            Aij, Bij = A[i * N + j], B[i * N + j]
            if col and not unzip:
                if j < 2: e0[i * N + 2 * j] = Aij; e0[i * N + 2 * j + 1] = Bij
                else:     e1[i * N + 2 * (j - 2)] = Aij; e1[i * N + 2 * (j - 2) + 1] = Bij
            elif col and unzip:
                if j < 2: e0[i * N + j] = A[i * N + 2 * j]; e0[i * N + 2 + j] = B[i * N + 2 * j]
                else:     e1[i * N + j - 2] = A[i * N + 2 * (j - 2) + 1]; e1[i * N + j] = B[i * N + 2 * (j - 2) + 1]
            elif not col and not unzip:
                if i < 2: e0[(2 * i) * N + j] = Aij; e0[(2 * i + 1) * N + j] = Bij
                else:     e1[(2 * (i - 2)) * N + j] = Aij; e1[(2 * (i - 2) + 1) * N + j] = Bij
            else:
                if i < 2: e0[i * N + j] = A[(2 * i) * N + j]; e0[(2 + i) * N + j] = B[(2 * i) * N + j]
                else:     e1[(i - 2) * N + j] = A[(2 * (i - 2) + 1) * N + j]; e1[i * N + j] = B[(2 * (i - 2) + 1) * N + j]
    return o0 == e0 and o1 == e1 and o0 != o1


def c7_prose(c, r):
    if c["inputs"]["dst0"] != c["inputs"]["dst1"]:
        return "NOT_EXERCISED(inputs differ)"
    out = oracle(c)
    return out["outputs"][0] == out["outputs"][1]


claim("zip/unzip same_value, SPEC form (ms1 = first halves, ms2 = second halves; outputs differ)",
      [r["case_id"] for r in legal if "zip" in r["instruction"] and "identical" in r["expected_behavior"]], c7_spec)

claim("zip/unzip same_value, LITERAL Phase-2 prose form ('outputs identical') -- expected to FAIL",
      [r["case_id"] for r in legal if "zip" in r["instruction"] and "identical" in r["expected_behavior"]], c7_prose)


# ---- claim 8: reduction result is broadcast along the line ------------------
def c8(c, r):
    out = oracle(c)
    e = M.unpack_elements(c["dtype"], words_of(c["dtype"], out["outputs"][0]))
    if c["instruction"].endswith(".col"):
        return all(e[k * 4 + l] == e[l] for k in range(1, 4) for l in range(4))
    return all(e[l * 4 + k] == e[l * 4] for l in range(4) for k in range(1, 4))


claim("reduce: result broadcast to every row of the column / every column of the row",
      [r["case_id"] for r in legal if r["instruction"].startswith("mreduce")], c8)


# ---- claim 9: scatter leaves ms1/ms2 unchanged (inputs intact) --------------
def c9(c, r):
    # the Oracle is a pure function and never mutates operands; check it
    ins = {k: list(v) for k, v in c["inputs"].items()}
    oracle(c)
    return all(c["inputs"][k] == ins[k] for k in ins)


claim("scatter: ms1 and ms2 keep their pre-instruction values (oracle does not mutate operands)",
      [r["case_id"] for r in legal if "scat" in r["instruction"]], c9)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("%-78s %5s %5s %5s %5s %4s" % ("claim (Phase-2 prose, checked with the ORACLE)", "n", "PASS", "FAIL", "N_EX", "EXC"))
    tot = {"PASS": 0, "FAIL": 0, "NOT_EXERCISED": 0, "EXC": 0}
    for name, n, counts, detail in results:
        for k in tot:
            tot[k] += counts[k]
        print("%-78s %5d %5d %5d %5d %4d" % (name[:78], n, counts["PASS"], counts["FAIL"], counts["NOT_EXERCISED"], counts["EXC"]))
        for cid, why in detail:
            if why != "NOT_EXERCISED" and not why.startswith("NOT_EXERCISED"):
                print("      %-46s %s" % (cid, why))
    print("%-78s %5s %5d %5d %5d %5d" % ("TOTAL", "", tot["PASS"], tot["FAIL"], tot["NOT_EXERCISED"], tot["EXC"]))
    unexpected = 0
    for name, n, counts, detail in results:
        if "expected to FAIL" in name:
            if counts["FAIL"] != counts["PASS"] + counts["FAIL"] or counts["PASS"] != 0:
                unexpected += counts["PASS"]
            print("  (%d cases) literal Phase-2 prose contradicted by the spec + Oracle: this is a PHASE-2 DECLARATION ERROR" % counts["FAIL"])
        else:
            unexpected += counts["FAIL"] + counts["EXC"]
    print()
    print("RESULT:", "ALL SPEC-CORRECT CLAIMS HOLD" if unexpected == 0
          else "UNEXPECTED: FAIL/EXC in spec-correct claims = %d" % unexpected)
    sys.exit(0 if unexpected == 0 else 1)
