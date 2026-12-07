#!/usr/bin/env python3
"""Phase 2 case builders: instruction-specific directed and random cases.

Output: a list of case dicts (the test-case design).  Each case carries
  case_id, instruction, spec_section, operand_contract, dtype, index_dtype,
  shape, layout, input_generation_policy, seed, boundary_category,
  expected_behavior, oracle_method, coverpoints, legality, priority, status
plus the executable part:
  inputs   : role -> list of raw 32-bit words (exactly what check.c loads)
  shift    : shift scalar (i64) for the shift ops
  chain    : optional follow-up op for round-trip cases (list of ops)
  negative : True for spec-illegal (UNSUPPORTED tuple) cases

Every builder is instruction-specific: no shared matrix template.
"""
import random

from design_base import (CONST, DTYPES, IDTYPES, IDX, IDX_LEGAL, LANES, N, OPS, SPEC_SUPPORTED,
                         const_elems, cp_id, fp_encode, grid, idx_elems, is_finite, neg, pack, pack_idx, rnd_elems)

PRIORITY_P1 = "P1"
PRIORITY_P2 = "P2"
PRIORITY_P3 = "P3"

SENTINEL = 0xDEADBEEF
SENTINEL_W = const_elems(SENTINEL)


class Design:
    def __init__(self):
        self.cases = []
        self._ids = set()

    def add(self, op, suffix, inputs, *, cps, dtype, index_dtype=None, shift=None,
            legality="LEGAL", priority=PRIORITY_P1, category="directed", seed=None,
            boundary="none", expected="", oracle="EXACT_BITWISE", note="", chain=None,
            status="DESIGNED", spec_section=None):
        o = OPS[op]
        cid = "R7-%s-%s" % (op.replace(".", "_"), suffix)
        if cid in self._ids:
            raise ValueError("duplicate case_id %s" % cid)
        self._ids.add(cid)
        # Guard: legality must agree with the spec layer for BOTH the data dtype
        # and (gather/scatter) the index element dtype (spec: shall be integer).
        idx_ok = (o["fam"] not in ("gather", "scatter")) or (index_dtype in IDX_LEGAL)
        spec_legal = (dtype in SPEC_SUPPORTED[o["fam"]]) and idx_ok
        if not spec_legal and legality != "ILLEGAL":
            raise ValueError("%s: dtype %s / index %s is not spec-supported for %s; pass legality=ILLEGAL explicitly" % (cid, dtype, index_dtype, op))
        if spec_legal and legality == "ILLEGAL":
            raise ValueError("%s: dtype %s / index %s IS spec-supported for %s; a negative case must use an unsupported (index) dtype" % (cid, dtype, index_dtype, op))
        contract = {"gather": "md, ms1(data), ms2(indices)", "id": "md", "shift": "md, rs1(scalar), ms2(data)",
                    "zip": "ms1(src+dst), ms2(src+dst)", "reduce": "md, ms1", "scatter": "md(src+dst), ms1(values), ms2(indices)"}[o["fam"]]
        c = dict(case_id=cid, instruction=op, spec_section=spec_section or ("§" + o["sec"] + " (p.%d)" % o["page"]),
                 operand_contract=contract, dtype=dtype, index_dtype=index_dtype or "n/a",
                 shape="4x4 (N=4, AME_NELEM=16, unit=32)",
                 layout="row-major logical square" + ("; packed x2 (16-bit elements)" if dtype in ("f16", "bf16") else ""),
                 input_generation_policy="directed pattern" if category == "directed" else "constraint-based random (seeded; final bytes saved)",
                 seed=seed, boundary_category=boundary, expected_behavior=expected, oracle_method=oracle,
                 coverpoints=[], legality=legality, priority=priority, status=status, family=o["fam"],
                 inputs={k: list(v) for k, v in inputs.items()}, shift=shift, chain=chain or [], note=note,
                 category=category, negative=(legality == "ILLEGAL"))
        for cp in cps:
            cid_cp = cp_id(o["fam"], cp)
            if cid_cp not in c["coverpoints"]:
                c["coverpoints"].append(cid_cp)
        self.cases.append(c)
        return c


def _src_ident(dt, f=1.0, base=0):
    """Identifiable source square: element (i,j) encodes its own coordinates.

    Integers: 0x100*(i+1) + (j+1) (+ base)   -> every line has distinct values.
    FP: exact encodings of small integers (i+1)*10 + (j+1) scaled by f.
    """
    if dt in ("i32", "u32"):
        return [((0x100 * (i + 1) + (j + 1)) + base) & 0xffffffff for i in range(N) for j in range(N)]
    return [fp_encode(dt, (float((i + 1) * 10 + (j + 1))) * f + base) for i in range(N) for j in range(N)]


# ---------------------------------------------------------------------------
# gather: mcolgather.ew / mrowgather.ew
# ---------------------------------------------------------------------------
def build_gather(D, op):
    col = op.startswith("mcol")
    sel = "column" if col else "row"
    line = "row" if col else "column"
    pat_cps = {"identity": ["IDX_ASC", "IDX_PER_LINE"], "reverse": ["IDX_DESC", "IDX_PER_LINE"],
               "all_zero": ["IDX_MIN", "IDX_ALL_SAME"], "all_max": ["IDX_MAX", "IDX_ALL_SAME"],
               "all_two": ["IDX_ALL_SAME"], "interleave": ["IDX_INTERLEAVE"], "sparse": ["IDX_SPARSE"],
               "per_line": ["IDX_PER_LINE"], "perm_2_0": ["IDX_PER_LINE", "IDX_DESC"],
               "trunc_high": ["IDX_TRUNC_HIGH"], "trunc_neg": ["IDX_TRUNC_NEG"], "trunc_32": ["IDX_TRUNC_HIGH"]}
    exp = ("D[i,j] = A[i, idx[i,j]] (col gather: idx selects a COLUMN within the same ROW i) ; "
           "idx[i,j] = low 2 bits of the U32 formed from the low 32 raw bits of indices[i,j] (bits above are ignored, "
           "an element narrower than 32 bits is zero-extended); never raises an exception; md fully overwritten")
    for dt in ("i32", "u32", "f32"):
        src = _src_ident(dt)
        for name in ("identity", "reverse", "all_zero", "all_max", "all_two", "interleave", "sparse", "per_line",
                     "perm_2_0", "trunc_high", "trunc_neg", "trunc_32"):
            D.add(op, "%s.idx_%s" % (dt, name),
                  {"dst": SENTINEL_W, "src": pack(dt, src), "indices": pack_idx("i32", name)},
                  cps=pat_cps[name] + ["SRC_SPLIT", "DST_SENTINEL", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary="index pattern " + name, expected=exp, note="index pattern %s" % name)
        # first/last single change: all index 0 except one element which reads the last line
        s = list(src); s[0] = (s[0] + 7) & 0xffffffff; s[15] = (s[15] + 7) & 0xffffffff
        ids = [0] * LANES
        ids[3] = N - 1          # row 0, col 3 -> reads element (0,3) (col gather) / (3,0)... see note
        if not col:
            ids = [0] * LANES; ids[12] = N - 1
        D.add(op, "%s.first_last_change" % dt, {"dst": SENTINEL_W, "src": pack(dt, s), "indices": pack("i32", ids)},
              cps=["SRC_FIRST_LAST", "SRC_SPLIT", "DST_SENTINEL", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
              boundary="first/last element changed; single non-zero index",
              expected="All elements gather from line 0 except one element, which gathers from the last line and thereby "
                       "reads the changed last source element; the changed first source element is read by every line-0 gather")
        # negative source values (i32 only): pure move preserves bits
        if dt == "i32":
            s = [(-(3 * (i + 1) + (j + 1))) & 0xffffffff for i in range(N) for j in range(N)]
            D.add(op, "i32.src_negative", {"dst": SENTINEL_W, "src": pack(dt, s), "indices": pack_idx("i32", "per_line")},
                  cps=["IDX_PER_LINE", "SRC_SPLIT", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary="negative source values", expected="pure element move: negative i32 values copied bit-for-bit")
        if dt == "f32":
            C = CONST["f32"]
            s = [C["qnan"], 0x7fc12345, C["nz"], C["pz"], C["snan"], C["pinf"], C["ninf"], C["minsub"],
                 C["maxf"], C["one"], C["none"], C["two"], 0xff800001, C["nz"], 0x00000002, C["pz"]]
            D.add(op, "f32.special_bits", {"dst": SENTINEL_W, "src": s, "indices": pack_idx("i32", "per_line")},
                  cps=["SRC_SPLIT", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary="NaN payloads / signed zero / subnormal source values",
                  expected="pure element move: NaN payloads, -0/+0 and subnormals copied bit-for-bit (no canonicalisation)")
    # index element dtype breadth (data i32) -----------------------------------
    src = _src_ident("i32")
    # index dtype u32: LEGAL (32-bit, non-packed; same effective index as i32)
    for name in ("per_line", "trunc_neg", "trunc_32"):
        D.add(op, "i32.idxdt_u32.%s" % name, {"dst": SENTINEL_W, "src": pack("i32", src), "indices": pack_idx("u32", name)},
              cps=["IDX_DTYPE", "IDX_PER_LINE" if name == "per_line" else ("IDX_TRUNC_NEG" if name == "trunc_neg" else "IDX_TRUNC_HIGH"), "DTYPE", "DIR_PAIR"],
              dtype="i32", index_dtype="u32", boundary="index element dtype Uint32, pattern %s" % name,
              expected=exp + " [index elements are Uint32: 32-bit, non-packed; identical effective index to Int32]")
    # index dtypes i16 / u8: PACKED on this implementation -> UNSUPPORTED tuple (D-036)
    for idt in ("i16", "u8"):
        D.add(op, "i32.neg_idxdt_%s" % idt, {"dst": SENTINEL_W, "src": pack("i32", src), "indices": pack_idx(idt, "per_line")},
              cps=["IDX_DTYPE", "NEG_FP_IDX"], dtype="i32", index_dtype=idt, legality="ILLEGAL", priority=PRIORITY_P2,
              boundary="negative: packed index element dtype %s (pack_factor %d on unit=32)" % (IDTYPES[idt]["spec"], 32 // IDTYPES[idt]["bits"]),
              oracle="AMESTATUS_ONLY",
              expected="SPEC §6.25/6.107: 'md, ms1, and ms2 each contain exactly one logical square. Packed datatypes are unsupported.' "
                       "Int16/Uint8 are packed on this implementation -> unsupported datatype tuple -> amestatus.UN = 1, md NOT written (dst keeps sentinel); "
                       "NO Illegal Instruction exception. [D-036; confirmed on gem5 2026-12-07]")
    # negative: FP index matrix (spec: Md[ms2] shall be an integer datatype)
    D.add(op, "i32.neg_fp_index", {"dst": SENTINEL_W, "src": pack("i32", _src_ident("i32")),
                                   "indices": pack("f32", [fp_encode("f32", float(j)) for i in range(N) for j in range(N)])},
          cps=["NEG_FP_IDX"], dtype="i32", index_dtype="f32", legality="ILLEGAL", priority=PRIORITY_P2,
          boundary="negative: FP index matrix", oracle="AMESTATUS_ONLY",
          expected="SPEC §6.25/6.107: 'Md[ms2] shall be an integer datatype. A tuple that violates any of these requirements is handled "
                   "according to the unsupported-datatype-tuple contract.' -> amestatus.UN = 1, md NOT written (dst keeps sentinel); "
                   "NO Illegal Instruction exception")
    # constraint-based random ----------------------------------------------------
    for dt in ("i32", "u32", "f32"):
        for k in range(3):
            seed = 2026120700 + k + (0 if col else 100) + {"i32": 0, "u32": 1000, "f32": 2000}[dt]
            rng = random.Random(seed)
            src = rnd_elems(dt, rng, "full")
            idx = [rng.getrandbits(32) for _ in range(LANES)]
            D.add(op, "%s.random%d" % (dt, k), {"dst": SENTINEL_W, "src": pack(dt, src), "indices": idx},
                  cps=["IDX_TRUNC_HIGH", "SRC_SPLIT", "DST_SENTINEL", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  category="random", seed=seed, boundary="random 32-bit index (high bits random) and random data",
                  expected=exp + " [random: effective index = value mod 4]")


# ---------------------------------------------------------------------------
# id: mcolid.ew / mrowid.ew
# ---------------------------------------------------------------------------
def build_id(D, op):
    col = op.startswith("mcol")
    for dt in ("i32", "u32"):
        D.add(op, "%s.sentinel" % dt, {"dst": SENTINEL_W}, cps=["VAL_PATTERN", "DST_SENTINEL", "DTYPE", "DIR_PAIR"], dtype=dt,
              boundary="dst sentinel", expected="D[i,j] = %s (zero-based %s index 0..3) for every element; sentinel fully overwritten"
              % ("j" if col else "i", "column" if col else "row"))
    D.add(op, "f32.neg_fp_dest", {"dst": SENTINEL_W}, cps=["NEG_FP_DEST"], dtype="f32", legality="ILLEGAL", priority=PRIORITY_P2,
          boundary="negative: FP destination", oracle="AMESTATUS_ONLY",
          expected="SPEC §6.26/6.108: 'The destination datatype must be a supported integer datatype in which the largest index N-1 "
                   "is exactly representable; otherwise [unsupported datatype tuple]' -> amestatus.UN = 1, md NOT written; NO exception")


# ---------------------------------------------------------------------------
# shift: mcolshift.ew.x / mrowshift.ew.x
# ---------------------------------------------------------------------------
def build_shift(D, op):
    col = op.startswith("mcol")
    axis = "j" if col else "i"
    exp = ("c = low 32 bits of rs1 interpreted as signed two's-complement; D[i,j] = (0 <= %s+c < N) ? A[i, %s+c] : zero(Md[md]); "
           "no wrap-around; zero = +0 for FP, 0 for integers; md fully overwritten" % (axis, axis))
    for dt in ("i32", "u32", "f32"):
        src = _src_ident(dt)
        table = [(0, ["SHIFT_ZERO"], "shift=0 (identity)"),
                 (1, ["SHIFT_MIN_NZ"], "shift=+1"),
                 (-1, ["SHIFT_MIN_NZ", "SHIFT_SIGN"], "shift=-1"),
                 (3, ["SHIFT_MAX"], "shift=+3 (max legal; only a diagonal remains)"),
                 (-3, ["SHIFT_MAX", "SHIFT_SIGN"], "shift=-3"),
                 (4, ["SHIFT_OUT"], "shift=+4 (|c| >= N: all zero)"),
                 (-4, ["SHIFT_OUT", "SHIFT_SIGN"], "shift=-4"),
                 (7, ["SHIFT_OUT"], "shift=+7"),
                 (0x7fffffff, ["SHIFT_OUT", "SHIFT_LOW32"], "shift=INT32_MAX"),
                 (-0x80000000, ["SHIFT_OUT", "SHIFT_SIGN", "SHIFT_LOW32", "SHIFT_INT32_MIN"], "shift=INT32_MIN"),
                 (0x100000001, ["SHIFT_LOW32", "SHIFT_MIN_NZ"], "shift=2^32+1 (high 32 bits ignored -> +1)"),
                 (0x7fffffffffffffff, ["SHIFT_LOW32", "SHIFT_SIGN", "SHIFT_MIN_NZ"], "shift=INT64_MAX (low 32 bits = -1)"),
                 (-0x8000000000000000, ["SHIFT_LOW32", "SHIFT_ZERO"], "shift=INT64_MIN (low 32 bits = 0 -> c = 0: identity; bit 63 is a high bit and is ignored)")]
        for s, cps, bnd in table:
            c = s & 0xffffffff                                          # spec: c = low 32 bits of rs1, two's-complement
            c = c - (1 << 32) if c & 0x80000000 else c
            assert (c == 0) == ("SHIFT_ZERO" in cps) and (abs(c) >= N) == ("SHIFT_OUT" in cps), (s, c, cps)   # coverpoints agree with the real c
            D.add(op, "%s.s_%d" % (dt, s), {"dst": SENTINEL_W, "src": pack(dt, src)}, cps=cps + ["SRC_IDENT", "DST_SENTINEL", "DTYPE", "DIR_PAIR"],
                  dtype=dt, shift=s, boundary=bnd, expected=exp, note="rs1 = %d (0x%x); c = low32 = %d" % (s, s & 0xffffffffffffffff, c))
    # random
    for dt in ("i32", "u32", "f32"):
        for k in range(2):
            seed = 2026120800 + k + (0 if col else 50) + {"i32": 0, "u32": 1000, "f32": 2000}[dt]
            rng = random.Random(seed)
            s = rng.choice([rng.randint(-12, 12), rng.randint(-2**31, 2**31 - 1), rng.randint(-2**63, 2**63 - 1)])
            c = s & 0xffffffff
            c = c - (1 << 32) if c & 0x80000000 else c
            cps = ["SHIFT_LOW32", "SRC_IDENT", "DST_SENTINEL", "DTYPE", "DIR_PAIR"]
            if abs(c) >= N: cps.append("SHIFT_OUT")
            if c == 0: cps.append("SHIFT_ZERO")
            if 0 < abs(c) < N: cps.append("SHIFT_MIN_NZ" if abs(c) == 1 else "SHIFT_MAX")
            if c < 0: cps.append("SHIFT_SIGN")
            D.add(op, "%s.random%d" % (dt, k), {"dst": SENTINEL_W, "src": pack(dt, rnd_elems(dt, rng, "full"))},
                  cps=cps, dtype=dt, shift=s,
                  category="random", seed=seed, boundary="random shift in [-12,12] / random 32-bit / random 64-bit", expected=exp,
                  note="rs1 = %d (0x%x); c = low32 = %d" % (s, s & 0xffffffffffffffff, c))


# ---------------------------------------------------------------------------
# zip / unzip
# ---------------------------------------------------------------------------
def _zip_patterns(dt):
    """Named (A, B) input pairs for the zip family, as raw element squares."""
    P = {}
    if dt in ("i32", "u32"):
        A = lambda i, j: 0x100 * (i + 1) + (j + 1)
        B = lambda i, j: 0x10000 * (i + 1) + 0x100 * (j + 1)
        P["range_split"] = (grid(A), grid(B), ["SRC_SPLIT"])
        P["even_odd"] = (grid(lambda i, j: 0xA000 + 4 * i + j if (4 * i + j) % 2 == 0 else 0xB000 + 4 * i + j),
                         grid(lambda i, j: 0xC000 + 4 * i + j if (4 * i + j) % 2 == 0 else 0xD000 + 4 * i + j), ["SRC_EVEN_ODD"])
        P["all_zero"] = (const_elems(0), const_elems(0), ["SRC_ALL_ZERO"])
        P["const_diff"] = (const_elems(5), const_elems(9), ["SRC_CONST"])
        P["inc_dec"] = (grid(lambda i, j: 4 * i + j), grid(lambda i, j: 1000 - (4 * i + j)), ["SRC_INC_DEC"])
        P["sentinel_fl"] = (grid(lambda i, j: 0xEEEEEEEE if 4 * i + j == 0 else 4 * i + j),
                            grid(lambda i, j: 0xCCCCCCCC if 4 * i + j == 15 else 1000 - (4 * i + j)), ["SENTINEL_FL"])
    else:   # f32: same structure with exact small-integer encodings, B negative so the sign bit identifies the source
        A = lambda i, j: fp_encode(dt, float(4 * i + j + 1))
        B = lambda i, j: fp_encode(dt, -float(100 + 4 * i + j))
        P["range_split"] = (grid(A), grid(B), ["SRC_SPLIT"])
        P["even_odd"] = (grid(lambda i, j: fp_encode(dt, 1000.0 + 4 * i + j) if (4 * i + j) % 2 == 0 else fp_encode(dt, 2000.0 + 4 * i + j)),
                         grid(lambda i, j: fp_encode(dt, 3000.0 + 4 * i + j) if (4 * i + j) % 2 == 0 else fp_encode(dt, 4000.0 + 4 * i + j)), ["SRC_EVEN_ODD"])
        P["all_zero"] = (const_elems(0), const_elems(0), ["SRC_ALL_ZERO"])
        P["const_diff"] = (const_elems(CONST[dt]["one"]), const_elems(CONST[dt]["none"]), ["SRC_CONST"])
        P["inc_dec"] = (grid(A), grid(B), ["SRC_INC_DEC"])
        P["sentinel_fl"] = (grid(lambda i, j: CONST[dt]["maxf"] if 4 * i + j == 0 else A(i, j)),
                            grid(lambda i, j: CONST[dt]["ninf"] if 4 * i + j == 15 else B(i, j)), ["SENTINEL_FL"])
    return P


def build_zip(D, op):
    col = op.startswith("mcol")
    is_zip = "unzip" not in op
    kind = "zip (interleave)" if is_zip else "unzip (de-interleave)"
    other = op.replace("zip", "unzip") if is_zip else op.replace("unzip", "zip")
    if is_zip:
        exp = ("ms1[i,2j] = A[i,j]; ms1[i,2j+1] = B[i,j]; ms2[i,2j] = A[i,N/2+j]; ms2[i,2j+1] = B[i,N/2+j] (column zip); "
               "row zip: ms1[2i,j] = A[i,j]; ms1[2i+1,j] = B[i,j]; ms2[2i,j] = A[i+N/2,j]; ms2[2i+1,j] = B[i+N/2,j]") if col else \
              ("ms1[2i,j] = A[i,j]; ms1[2i+1,j] = B[i,j]; ms2[2i,j] = A[i+N/2,j]; ms2[2i+1,j] = B[i+N/2,j] (row zip)")
    else:
        exp = ("ms1[i,j] = A[i,2j]; ms1[i,N/2+j] = B[i,2j]; ms2[i,j] = A[i,2j+1]; ms2[i,N/2+j] = B[i,2j+1] (column unzip)") if col else \
              ("ms1[i,j] = A[2i,j]; ms1[i+N/2,j] = B[2i,j]; ms2[i,j] = A[2i+1,j]; ms2[i+N/2,j] = B[2i+1,j] (row unzip)")
    exp += "; every element is copied bit-for-bit in the common datatype representation (NaN payloads and signed zeros preserved)"
    for dt in ("i32", "u32", "f32"):
        P = _zip_patterns(dt)
        for name, (A, B, cps) in P.items():
            D.add(op, "%s.%s" % (dt, name), {"dst0": pack(dt, A), "dst1": pack(dt, B)}, cps=cps + ["DTYPE", "DIR_PAIR"], dtype=dt,
                  boundary=name, expected=exp, note=kind)
        A = P["range_split"][0]; B = P["range_split"][1]
        D.add(op, "%s.rt_%s" % (dt, "zu" if is_zip else "uz"), {"dst0": pack(dt, A), "dst1": pack(dt, B)},
              cps=["RT_ZIP_UNZIP" if is_zip else "RT_UNZIP_ZIP", "SRC_SPLIT", "DTYPE"], dtype=dt, chain=[other],
              boundary="round-trip %s then %s" % (op, other),
              expected="after %s followed by %s the two squares equal the ORIGINAL inputs (A, B) bit-for-bit" % (op, other))
    # f32 special bit patterns
    C = CONST["f32"]
    A = [C["qnan"], 0x7fc12345, C["nz"], C["pz"], C["snan"], 0x7f800002, C["pinf"], C["ninf"],
         C["minsub"], 0x80000001, C["maxf"], C["one"], C["none"], C["two"], C["nz"], C["pz"]]
    B = [0xffc00000, C["pz"], 0x7f800001, C["nz"], C["ninf"], C["pinf"], 0x00000002, C["minsub"],
         C["half"], C["none"], 0xff800000, C["nz"], C["two"], C["one"], C["pz"], C["nz"]]
    D.add(op, "f32.special_bits", {"dst0": A, "dst1": B}, cps=["FP_SPECIAL_BITS", "SRC_SPLIT", "DTYPE", "DIR_PAIR"], dtype="f32",
          boundary="qNaN/sNaN payloads, -0/+0, +-Inf, subnormals", expected=exp)
    A = _src_ident("i32"); D.add(op, "i32.same_value", {"dst0": A, "dst1": A}, cps=["SAME_VALUE", "DTYPE"], dtype="i32",
          boundary="two inputs identical (distinct registers)", expected=exp + " [inputs identical -> outputs identical]")
    for dt in ("i32", "u32", "f32"):
        for k in range(2):
            seed = 2026120900 + k + (0 if col else 50) + {"i32": 0, "u32": 1000, "f32": 2000}[dt] + (0 if is_zip else 5000)
            rng = random.Random(seed)
            D.add(op, "%s.random%d" % (dt, k), {"dst0": pack(dt, rnd_elems(dt, rng, "full")), "dst1": pack(dt, rnd_elems(dt, rng, "full"))},
                  cps=["SRC_SPLIT", "DTYPE", "DIR_PAIR"] + (["FP_SPECIAL_BITS"] if dt == "f32" else []), dtype=dt, category="random", seed=seed,
                  boundary="random 32-bit bit patterns (f32: incl. NaN/Inf payloads)", expected=exp)


# ---------------------------------------------------------------------------
# reduce
# ---------------------------------------------------------------------------
def _red_kind(op):
    return op.split(".")[0].replace("mreduce", "")


def build_reduce(D, op):
    kind = _red_kind(op)
    col = op.endswith("col")
    line = "column" if col else "row"
    kn = {"add": "sum", "max": "max", "min": "min"}[kind]
    along = "k" if col else "k"
    base = ("D[%s] = %s over the %s of A_D (ms1 converted to Md[md]); result broadcast to every %s of that %s"
            % (":,j" if col else "i,:", kn, line, "row" if col else "column", line))
    if kind == "add":
        base += "; integer: first element initialises, remaining consumed in ascending index order, wrap mod 2^32; " \
                "FP: implementation-defined association tree, each node rounded to Md[md], NO semantic-zero term ([-0]*4 -> -0)"
    else:
        base += "; FP: first element seeds the fold, ascending order, comparisons in the destination domain; any NaN -> canonical quiet NaN; -0/+0 tie -> %s" % ("+0" if kind == "max" else "-0")
    for dt in ("i32", "u32", "f16", "bf16", "f32"):
        C = CONST.get(dt)
        packed = dt in ("f16", "bf16")
        n = 32 if packed else 16      # a packed register holds 2 squares; square 1 is elements 16..31
        def sq(fn):
            e = [fn(i, j) for i in range(N) for j in range(N)]
            if packed:
                e += [fn(i + N, j) for i in range(N) for j in range(N)]   # square 1 uses the same rule shifted by N rows
            return e
        if dt in ("i32", "u32"):
            pats = {
                "all_zero": (sq(lambda i, j: 0), ["ALL_ZERO"]),
                "all_pos": (sq(lambda i, j: 7 * ((i % N) + 1) + 3 * (j + 1)), ["ALL_POS"]),
                "all_neg": (sq(lambda i, j: -(7 * ((i % N) + 1) + 3 * (j + 1))), ["ALL_NEG"]),
                "alt_sign": (sq(lambda i, j: 7 if (i + j) % 2 == 0 else -7), ["ALT_SIGN"]),
                "const": (sq(lambda i, j: 5), ["CONST"]),
                "near_overflow": (sq(lambda i, j: (0x7fffffff - 100 + 4 * j) if (i % 2 == 0) else -(100 + 4 * j)), ["NEAR_OVERFLOW", "PER_LINE_DIFF"]),
                "near_zero": (sq(lambda i, j: (1 if i % 2 == 0 else -1) * (j + 1)), ["NEAR_ZERO", "PER_LINE_DIFF"]),
                "carry_wrap": (sq(lambda i, j: (0xfffffff0 + j) if (i % 4) == 0 else ((0x10 + j) if (i % 4) == 1 else 0)), ["NEAR_OVERFLOW", "ALL_ZERO"]),
            }
        else:
            one, none = C["one"], C["none"]
            S = DTYPES[dt]["bits"] - 1                       # sign-bit position
            maxn, minsub_n = C["maxf"] | (1 << S), C["minsub"] | (1 << S)   # -max finite, -min subnormal
            pats = {
                "all_zero": (sq(lambda i, j: C["pz"]), ["ALL_ZERO"]),
                "all_pos": (sq(lambda i, j: fp_encode(dt, float(4 * (i % N) + j + 1))), ["ALL_POS", "PER_LINE_DIFF"]),
                "all_neg": (sq(lambda i, j: fp_encode(dt, -float(4 * (i % N) + j + 1))), ["ALL_NEG", "PER_LINE_DIFF"]),
                "alt_sign": (sq(lambda i, j: one if (i + j) % 2 == 0 else none), ["ALT_SIGN"]),
                "const": (sq(lambda i, j: one), ["CONST"]),
                "near_overflow": (sq(lambda i, j: C["maxf"] if (i % 2 == 0) else (maxn if (i % 2 == 1) else one)), ["NEAR_OVERFLOW", "PER_LINE_DIFF"]),
                "near_zero": (sq(lambda i, j: C["minsub"] if (i % 2 == 0) else (minsub_n if (i % 2 == 1) else C["pz"])), ["NEAR_ZERO"]),
                "nan": (sq(lambda i, j: C["qnan"] if (i % N, j) == (0, 1) else one), ["FP_NAN", "PER_LINE_DIFF"]),
                "snan": (sq(lambda i, j: C["snan"] if (i % N, j) == (3, 2) else one), ["FP_NAN"]),
                "inf": (sq(lambda i, j: C["pinf"] if (i % N, j) == (0, 0) else (C["ninf"] if (i % N, j) == (1, 0) else one)), ["FP_INF"]),
                "inf_sum": (sq(lambda i, j: C["pinf"] if (i % N) in (0, 1) and j == 2 else (C["ninf"] if (i % N) == 2 and j == 2 else one)), ["FP_INF"]),
                "signed_zero": (sq(lambda i, j: C["nz"] if (i % N, j) == (0, 0) else (C["pz"] if (i % N, j) == (1, 0) else one)), ["FP_SIGNED_ZERO"]),
                "all_neg_zero": (sq(lambda i, j: C["nz"] if j == 1 else one), ["FP_SIGNED_ZERO"]),
            }
        for name, (e, cps) in pats.items():
            D.add(op, "%s.%s" % (dt, name), {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=cps + ["DTYPE", "DIR_PAIR"] + (["PACKED_SQ1"] if packed else []),
                  dtype=dt, boundary=name, expected=base, note=name)
        # extrema at first / middle / last position along the line; ties; mutation of first/last
        pk = ["PACKED_SQ1"] if packed else []
        if dt in ("i32", "u32"):
            big, small, unit = 0x7fffffff, 0x80000000, 1     # small = INT_MIN (i32) / 0x80000000 (u32: a "small" unsigned value)
        else:
            big, small, unit = C["maxf"], C["none"], C["one"]
        for pos, cp, pname in ((0, "EXT_FIRST", "first"), (1, "EXT_MID", "middle"), (N - 1, "EXT_LAST", "last")):
            e = sq(lambda i, j, pos=pos: (big if kind == "max" else small) if (i % N) == pos else unit)
            D.add(op, "%s.extreme_pos%d" % (dt, pos), {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=[cp, "PER_LINE_DIFF", "DTYPE", "DIR_PAIR"] + pk,
                  dtype=dt, boundary="single extreme at %s position of every line" % pname, expected=base)
        e = sq(lambda i, j: (big if kind == "max" else small) if (i % N) in (0, 2) else unit)
        D.add(op, "%s.extreme_tie" % dt, {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=["EXT_TIE", "PER_LINE_DIFF", "DTYPE", "DIR_PAIR"] + pk,
              dtype=dt, boundary="two identical extremes per line", expected=base)
        e = sq(lambda i, j: (3 if dt in ("i32", "u32") else C["two"]) if (i % N, j) in ((0, 0), (N - 1, N - 1)) else unit)
        D.add(op, "%s.mut_first_last" % dt, {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=["MUT_FIRST_LAST", "PER_LINE_DIFF", "DTYPE", "DIR_PAIR"] + pk,
              dtype=dt, boundary="first and last element mutated", expected=base)
        if dt not in ("i32", "u32"):
            # FP add: order-independent (D-033 A) and order-dependent (D-033 B) inputs
            if kind == "add":
                e = sq(lambda i, j: fp_encode(dt, float((i % N) + j + 1)))     # small integers: exact in every association order
                D.add(op, "%s.add_order_indep" % dt, {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=["FP_ORDER_INDEP", "DTYPE", "DIR_PAIR"] + pk,
                      dtype=dt, boundary="sum exact regardless of association (D-033 A)", expected=base, oracle="EXACT_BITWISE")
                nb = neg(dt, C["big"])
                e = sq(lambda i, j: C["big"] if (i % N) == 0 else (C["one"] if (i % N) in (1, 2) else nb))   # big + 1 + 1 + (-big): order-dependent
                D.add(op, "%s.add_order_dep" % dt, {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=["FP_ORDER_DEP", "MAG_MIX", "DTYPE", "DIR_PAIR"] + pk,
                      dtype=dt, boundary="large/small magnitude mix; result depends on the association tree (D-033 B)", expected=base,
                      oracle="FP_ASSOC_SET", note="D-033 B: Phase 3 checks the result is in the SET of all legal association-tree results; no single expected value")
                e = sq(lambda i, j: C["pinf"] if (i % N, j) == (0, 0) else (C["ninf"] if (i % N, j) == (1, 0) else C["one"]))
                D.add(op, "%s.add_inf_mix" % dt, {"dst": SENTINEL_W, "src": pack(dt, e)}, cps=["FP_INF", "FP_NAN", "DTYPE", "DIR_PAIR"] + pk,
                      dtype=dt, boundary="+Inf and -Inf in the same line -> NaN; Inf alone stays Inf", expected=base)
        # random
        for k in range(2):
            seed = 2026121000 + k + (0 if col else 50) + {"i32": 0, "u32": 1000, "f16": 2000, "bf16": 3000, "f32": 4000}[dt] + {"add": 0, "max": 10000, "min": 20000}[kind]
            rng = random.Random(seed)
            kd = "fpsmall" if dt in ("f16", "bf16", "f32") else "smallint"
            e = rnd_elems(dt, rng, kd)
            if packed:
                e = e + rnd_elems(dt, rng, kd)
            orc = "EXACT_BITWISE"
            if dt in ("f16", "bf16", "f32") and kind == "add":
                orc = "FP_ASSOC_SET"
            D.add(op, "%s.random%d" % (dt, k), {"dst": SENTINEL_W, "src": pack(dt, e)},
                  cps=["PER_LINE_DIFF", "DTYPE", "DIR_PAIR"] + (["FP_ORDER_INDEP"] if (dt in ("f16", "bf16", "f32") and kind == "add") else []) + (["PACKED_SQ1"] if packed else []),
                  dtype=dt, category="random", seed=seed, boundary="random small integers (exact sums)", expected=base, oracle=orc)
    # negative: FP destination for ... (reduce supports FP; the only reduce negatives are packed? no) -> none for reduce


# ---------------------------------------------------------------------------
# scatter
# ---------------------------------------------------------------------------
def build_scatter(D, op):
    col = op.startswith("mcol")
    is_add = "scatadd" in op
    # SPEC §6.113 Operation: mrowscatadd  D[idx[i,j], j] += A[i,j]   (index selects the destination ROW)
    #      §6.114 Operation: mcolscatadd  D[i, idx[i,j]] += A[i,j]   (index selects the destination COLUMN)
    # (same idx convention for scatmax, §6.115/6.116)
    coord = ("i, idx[i,j]" if col else "idx[i,j], j")
    axis_sel = "COLUMN within the same row" if col else "ROW within the same column"
    if is_add:
        base = ("D[%s] += A[i,j] (index selects a %s); md is source and destination; source elements processed in "
                "ASCENDING row-major order; the first contribution reads the pre-instruction md value, a later contribution to the "
                "same coordinate reads the result staged by the preceding contribution; integer: wrap mod 2^32; "
                "FP: every binary addition rounded to Md[md] before reuse" % (coord, axis_sel))
    else:
        base = ("D[%s] = max(D[%s], A[i,j]) (index selects a %s); ascending row-major order; "
                "FP: NaN input -> canonical quiet NaN of Md[md]; otherwise compare in own datatypes; -0/+0 tie -> +0" % (coord, coord, axis_sel))
    base += "; ms1 and ms2 keep their pre-instruction values; effective index = low 2 bits of the U32 raw bits; never an exception"
    for dt in ("i32", "u32", "f32"):
        C = CONST.get(dt)
        if dt in ("i32", "u32"):
            vals = grid(lambda i, j: (i + 1) * 10 + (j + 1))
            dsts = {"all_zero": (const_elems(0), ["DST_ALL_ZERO"]),
                    "all_nonzero": (const_elems(100), ["DST_ALL_NONZERO"]),
                    "mixed_sign": (grid(lambda i, j: 50 if (i + j) % 2 == 0 else (-50 & 0xffffffff)), ["DST_MIXED_SIGN"]),
                    "big_small": (grid(lambda i, j: 1000 if j % 2 == 0 else 5), ["DST_SRC_CMP", "EXT_IN_SRC_DST"])}
            pats = {"identity": ["IDX_NO_DUP", "IDX_ORDER"], "reverse": ["IDX_NO_DUP", "IDX_ORDER"], "perm_2_0": ["IDX_NO_DUP", "IDX_ORDER"],
                    "dup_pair": ["IDX_DUP_PAIR", "IDX_ORDER"], "triple": ["IDX_DUP_MULTI"], "all_to_one": ["IDX_ALL_TO_ONE", "IDX_DUP_MULTI"],
                    "interleave": ["IDX_DUP_MULTI", "IDX_ORDER"], "trunc_neg": ["IDX_TRUNC", "IDX_NO_DUP"], "trunc_high": ["IDX_TRUNC", "IDX_NO_DUP"]}
            for iname, icps in pats.items():
                for dname, (dst, dcps) in dsts.items():
                    if dname == "big_small" and iname not in ("identity", "dup_pair", "all_to_one"):
                        continue
                    D.add(op, "%s.idx_%s.dst_%s" % (dt, iname, dname), {"dst": dst, "values": vals, "indices": pack_idx("i32", iname)},
                          cps=icps + dcps + ["DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                          boundary="index %s / dst %s" % (iname, dname), expected=base)
            # single element mutation: only values[0][0] changed, duplicate index to see accumulation
            v = list(vals); v[5] += 1000
            D.add(op, "%s.mut_one_elem" % dt, {"dst": const_elems(7), "values": v, "indices": pack_idx("i32", "dup_pair")},
                  cps=["MUT_ONE_ELEM", "IDX_DUP_PAIR", "DST_ALL_NONZERO", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary="single value element changed (row 1, col 1)", expected=base)
            # order dependence made visible for max: value < dst, value > dst, value == dst per column
            v = grid(lambda i, j: [50, 150, 100][j % 3])          # 50 (<dst), 150 (>dst), 100 (==dst) against dst 100
            D.add(op, "%s.cmp_lt_gt_eq" % dt, {"dst": const_elems(100), "values": v, "indices": pack_idx("i32", "identity")},
                  cps=["DST_SRC_CMP", "IDX_NO_DUP", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary="value < dst, value > dst, value == dst", expected=base)
        else:
            vals = grid(lambda i, j: fp_encode(dt, float((i + 1) * 10 + (j + 1))))
            dsts = {"all_zero": (const_elems(0), ["DST_ALL_ZERO"]),
                    "all_nonzero": (const_elems(C["one"]), ["DST_ALL_NONZERO"]),
                    "mixed_sign": (grid(lambda i, j: C["none"] if (i + j) % 2 else C["half"]), ["DST_MIXED_SIGN"]),
                    "big_small": (grid(lambda i, j: C["big"] if j % 2 == 0 else C["small"]), ["DST_SRC_CMP", "EXT_IN_SRC_DST"])}
            pats = {"identity": ["IDX_NO_DUP", "IDX_ORDER"], "dup_pair": ["IDX_DUP_PAIR", "STAGED_ORDER"], "all_to_one": ["IDX_ALL_TO_ONE", "IDX_DUP_MULTI", "STAGED_ORDER"],
                    "triple": ["IDX_DUP_MULTI", "STAGED_ORDER"], "trunc_neg": ["IDX_TRUNC", "IDX_NO_DUP"]}
            for iname, icps in pats.items():
                for dname, (dst, dcps) in dsts.items():
                    if dname == "big_small" and iname not in ("identity", "all_to_one"):
                        continue
                    D.add(op, "%s.idx_%s.dst_%s" % (dt, iname, dname), {"dst": dst, "values": vals, "indices": pack_idx("i32", iname)},
                          cps=icps + dcps + ["DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32", boundary="index %s / dst %s" % (iname, dname), expected=base)
            # FP specials
            v = list(vals)
            v[1] = C["qnan"]; v[6] = C["snan"]
            D.add(op, "f32.nan_values", {"dst": const_elems(C["one"]), "values": v, "indices": pack_idx("i32", "identity")},
                  cps=["FP_NAN", "IDX_NO_DUP", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32", boundary="qNaN / sNaN input values", expected=base)
            v = [C["nz"] if j == 0 else C["pz"] for i in range(N) for j in range(N)]
            D.add(op, "f32.tie_signed_zero", {"dst": [C["nz"] if j == 0 else C["pz"] for i in range(N) for j in range(N)], "values": v, "indices": pack_idx("i32", "identity")},
                  cps=["FP_TIE", "DST_SRC_CMP", "IDX_NO_DUP", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                  boundary=("-0 + -0 = -0 and +0 + -0 = +0 (IEEE add, exact; dst col 0 = -0, values col 0 = +0, others -0)" if is_add
                            else "max(-0, +0) = +0 and max(-0, -0) = -0 (spec: -0/+0 tie -> +0; dst col 0 = -0, values col 0 = +0, others -0)"),
                  expected=base)
            # four elements that all land on ONE coordinate with all_to_one (idx = 1):
            #   mcolscat*  D[i, idx[i,j]]  -> the four elements of ROW 0 (positions 0,1,2,3) -> (0,1)
            #   mrowscat*  D[idx[i,j], j]  -> the four elements of COLUMN 0 (positions 0,4,8,12) -> (1,0)
            p4 = (0, 1, 2, 3) if col else (0, 4, 8, 12)
            if is_add:
                # staged rounding: 1e8 + 1e8 + 1 - 1e8 accumulated in ascending order at one coordinate
                v = const_elems(C["one"]); v[p4[0]] = C["big"]; v[p4[1]] = C["big"]; v[p4[2]] = C["one"]; v[p4[3]] = neg("f32", C["big"])
                D.add(op, "f32.staged_rounding", {"dst": const_elems(0), "values": v, "indices": pack_idx("i32", "all_to_one")},
                      cps=["STAGED_ORDER", "FP_ADD_ROUND", "DST_SRC_CMP", "IDX_ALL_TO_ONE", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                      boundary=("four contributions to ONE coordinate (elements (0,0),(1,0),(2,0),(3,0) of the same %s all carry index 1 -> %s): "
                                "big, big, 1, -big in ascending row-major order -> every step rounded to f32" % ("column" if not col else "row", "(1,0)" if not col else "(0,1)")),
                      expected=base, oracle="EXACT_BITWISE",
                      note="order is SPEC-DEFINED here (unlike reduce-add): 1e8+1e8=2e8; 2e8+1 -> 2e8 (rounding); 2e8-1e8 = 1e8")
            else:
                v = const_elems(C["pz"]); v[p4[0]] = C["nz"]; v[p4[1]] = C["pz"]; v[p4[2]] = C["ninf"]; v[p4[3]] = C["pinf"]
                D.add(op, "f32.max_chain", {"dst": const_elems(C["nz"]), "values": v, "indices": pack_idx("i32", "all_to_one")},
                      cps=["STAGED_ORDER", "FP_TIE", "IDX_ALL_TO_ONE", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32",
                      boundary="max chain at one coordinate: -0, +0, -Inf, +Inf", expected=base)
    # negative: FP index matrix
    D.add(op, "i32.neg_fp_index", {"dst": const_elems(1), "values": grid(lambda i, j: 7), "indices": pack("f32", [fp_encode("f32", float(j)) for i in range(N) for j in range(N)])},
          cps=["NEG_FP_IDX"], dtype="i32", index_dtype="f32", legality="ILLEGAL", priority=PRIORITY_P2, boundary="negative: FP index matrix",
          oracle="AMESTATUS_ONLY",
          expected="SPEC §6.113–6.116: 'Md[ms2] shall be an integer datatype; otherwise the operation is an unsupported datatype tuple.' "
                   "-> amestatus.UN = 1, md NOT written (dst keeps its pre-instruction value); NO exception")
    # index dtype breadth
    D.add(op, "i32.idxdt_u32", {"dst": const_elems(100), "values": grid(lambda i, j: (i + 1) * 10 + (j + 1)), "indices": pack_idx("u32", "dup_pair")},
          cps=["IDX_DUP_PAIR", "DIR_PAIR", "DTYPE"], dtype="i32", index_dtype="u32", boundary="index element dtype Uint32",
          expected=base + " [index elements Uint32: 32-bit, non-packed; identical effective index to Int32]")
    for idt in ("i16", "u8"):
        D.add(op, "i32.neg_idxdt_%s" % idt, {"dst": const_elems(100), "values": grid(lambda i, j: (i + 1) * 10 + (j + 1)), "indices": pack_idx(idt, "dup_pair")},
              cps=["IDX_DTYPE", "NEG_FP_IDX"], dtype="i32", index_dtype=idt, legality="ILLEGAL", priority=PRIORITY_P2,
              boundary="negative: packed index element dtype %s (pack_factor %d on unit=32)" % (IDTYPES[idt]["spec"], 32 // IDTYPES[idt]["bits"]),
              oracle="AMESTATUS_ONLY",
              expected="SPEC §6.113–6.116: 'md, ms1, and ms2 each contain exactly one logical square. Packed datatypes are unsupported.' "
                       "Int16/Uint8 are packed on this implementation -> unsupported datatype tuple -> amestatus.UN = 1, md NOT written; NO exception. [D-036]")
    # random
    for dt in ("i32", "u32", "f32"):
        for k in range(2):
            seed = 2026121100 + k + (0 if col else 50) + {"i32": 0, "u32": 1000, "f32": 2000}[dt] + (0 if is_add else 5000)
            rng = random.Random(seed)
            kd = "fpsmall" if dt == "f32" else "smallint"
            D.add(op, "%s.random%d" % (dt, k), {"dst": pack(dt, rnd_elems(dt, rng, kd)), "values": pack(dt, rnd_elems(dt, rng, kd)), "indices": [rng.getrandbits(32) for _ in range(LANES)]},
                  cps=["IDX_DUP_MULTI", "IDX_TRUNC", "DST_MIXED_SIGN", "DTYPE", "DIR_PAIR"], dtype=dt, index_dtype="i32", category="random", seed=seed,
                  boundary="random dst / values (small) / 32-bit indices (duplicates by mod 4)", expected=base)


def build_all():
    D = Design()
    builders = {"gather": build_gather, "id": build_id, "shift": build_shift, "zip": build_zip, "reduce": build_reduce, "scatter": build_scatter}
    for op in OPS:
        builders[OPS[op]["fam"]](D, op)
    return D


if __name__ == "__main__":
    import collections
    D = build_all()
    print("cases:", len(D.cases))
    cnt = collections.Counter(c["instruction"] for c in D.cases)
    for op in OPS:
        print("  %-16s %3d  (legal %3d, illegal %2d, random %2d)" % (op, cnt[op], sum(1 for c in D.cases if c["instruction"] == op and c["legality"] == "LEGAL"),
                                                                   sum(1 for c in D.cases if c["instruction"] == op and c["legality"] == "ILLEGAL"),
                                                                   sum(1 for c in D.cases if c["instruction"] == op and c["category"] == "random")))
