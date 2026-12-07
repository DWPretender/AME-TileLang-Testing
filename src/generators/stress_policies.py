#!/usr/bin/env python3
"""Phase 4 stress-policy library for the 20 R7 Ztt instructions.

Independent of the Phase-2 directed design (case_builders.py).  Every policy
is a pure function

    value   policy:  f(dtype, rng)            -> list of raw element bit patterns
    index   policy:  f(rng)                   -> 16 integers (effective index = low 2 bits)
    scatter policy:  f(dtype, rng)            -> (dst, values, indices)
    shift   policy:  f(rng)                   -> scalar (i64, as rs1)

producing 16 elements for a 32-bit dtype and 32 for a packed 16-bit dtype
(two logical squares).  Nothing here consults the DUT, the Dialect, any
backend or gem5.  Every FP value is encoded per datatype (f16 / bf16 / f32
separately -- an f16 value is never produced through an f32 detour) and the
whole library is checked at import time against the property its name
declares (see _CHECKS), so a policy can never silently emit a pattern that
violates its own contract.

Catalogue (task spec Phase 4):
  value   : zero one all_positive all_negative alternating_sign uniform_constant
            structured_ramp reverse_ramp sparse dense_nonzero large_magnitude
            near_overflow near_zero denormals mixed_extremes head_heavy
            tail_heavy boundary_first_element boundary_last_element
            reduction_adversarial                                   (20)
  index   : index_all_zero index_max_legal index_repeated index_reverse
            index_random_legal                                      (5)
  scatter : scatter_collision_heavy                                (1)
  shift   : scalar amounts, see SHIFT_AMOUNTS                       (shift family)
"""
import collections
import struct

N = 4
LANES = N * N

# datatype description -- descriptor encodings are Ztt v0.6 §2.4 Table 4 bit
# positions applied to the fields below (verified against Phase 1/2 probes)
DTYPES = {
    "i32":  dict(kind="int", signed=True,  bits=32, desc=0x40000020, mlir="i32",  spec="Int32"),
    "u32":  dict(kind="int", signed=False, bits=32, desc=0x00000020, mlir="i32",  spec="Uint32"),
    "f16":  dict(kind="fp",  bits=16, e=5, m=10, desc=0x14300110, mlir="f16",  spec="FP16"),
    "bf16": dict(kind="fp",  bits=16, e=8, m=7,  desc=0x20300110, mlir="bf16", spec="BF16"),
    "f32":  dict(kind="fp",  bits=32, e=8, m=23, desc=0x20300120, mlir="f32",  spec="FP32"),
}
PACKED = frozenset(("f16", "bf16"))
INT_DTYPES = ("i32", "u32")
FP_DTYPES = ("f16", "bf16", "f32")


# ---------------------------------------------------------------------------
# exact per-datatype encoders
# ---------------------------------------------------------------------------

def fp_encode(dt, value):
    """Exact encoding of a Python number in dtype dt.  Raises if not exactly representable."""
    if dt == "f32":
        b = struct.unpack("<I", struct.pack("<f", float(value)))[0]
        if struct.unpack("<f", struct.pack("<I", b))[0] != float(value) or b & 0x7f800000 == 0x7f800000:
            raise ValueError("f32: not exactly representable: %r" % (value,))
        return b
    if dt == "f16":
        b = struct.unpack("<H", struct.pack("<e", float(value)))[0]
        if struct.unpack("<e", struct.pack("<H", b))[0] != float(value) or b & 0x7c00 == 0x7c00:
            raise ValueError("f16: not exactly representable: %r" % (value,))
        return b
    if dt == "bf16":
        f = struct.unpack("<I", struct.pack("<f", float(value)))[0]
        if f & 0xffff:
            raise ValueError("bf16: not exactly representable: %r" % (value,))
        if f & 0x7f800000 == 0x7f800000:
            raise ValueError("bf16: non-finite: %r" % (value,))
        return f >> 16
    raise ValueError("fp_encode: not an FP dtype %s" % dt)


class FP:
    """IEEE boundary constants of one format, derived from (bits, e, m) -- never typed by hand."""

    def __init__(self, bits, e, m):
        self.bits, self.e, self.m = bits, e, m
        self.sign = 1 << (bits - 1)
        self.emask = ((1 << e) - 1) << m
        self.mmask = (1 << m) - 1
        self.bias = (1 << (e - 1)) - 1
        self.pz, self.nz = 0, self.sign
        self.pinf, self.ninf = self.emask, self.emask | self.sign
        self.qnan = self.emask | (1 << (m - 1))
        self.snan = self.emask | 1
        self.maxf = self.emask - 1
        self.nmaxf = self.maxf | self.sign
        self.minsub = 1
        self.minnorm = 1 << m
        self.precision = m + 1

    def enc(self, x):
        return fp_encode(self.dt, x)

    def is_subnormal(self, v):
        return (v & self.emask) == 0 and (v & self.mmask) != 0

    def is_finite(self, v):
        return (v & self.emask) != self.emask

    def value(self, v):
        """Exact value as float (for self-checks only)."""
        if self.bits == 32:
            return struct.unpack("<f", struct.pack("<I", v))[0]
        if self.e == 5:
            return struct.unpack("<e", struct.pack("<H", v))[0]
        return struct.unpack("<f", struct.pack("<I", v << 16))[0]


FPF = {}
for _d in FP_DTYPES:
    FPF[_d] = FP(DTYPES[_d]["bits"], DTYPES[_d]["e"], DTYPES[_d]["m"])
    FPF[_d].dt = _d
del _d


class Bits(int):
    """Tag: this integer IS the raw bit pattern (NaN / Inf / subnormal constants)."""
    def __new__(cls, v):
        return super().__new__(cls, v)


def mask(dt):
    return (1 << DTYPES[dt]["bits"]) - 1


def n_elem(dt):
    return 2 * LANES if dt in PACKED else LANES


def negp(dt, v):
    """Flip the sign bit of a raw pattern (works for NaN / Inf / subnormals)."""
    return v ^ (1 << (DTYPES[dt]["bits"] - 1))


def sign_of(dt, v):
    return (v >> (DTYPES[dt]["bits"] - 1)) & 1


def _is_exact(dt, x):
    try:
        fp_encode(dt, x)
        return True
    except (ValueError, OverflowError, struct.error):
        return False


def int_values(dt, fn):
    return [fn(k) & mask(dt) for k in range(n_elem(dt))]


def fp_values(dt, fn):
    """fn(k) -> Python number (encoded exactly) or Bits(raw pattern)."""
    out = []
    for k in range(n_elem(dt)):
        v = fn(k)
        out.append(int(v) if isinstance(v, Bits) else fp_encode(dt, v))
    return out


# ---------------------------------------------------------------------------
# VALUE policies
# ---------------------------------------------------------------------------

def p_zero(dt, rng):
    return [0] * n_elem(dt)                                  # +0 for FP (all-zero bits)


def p_one(dt, rng):
    if DTYPES[dt]["kind"] == "fp":
        return [FPF[dt].enc(1.0)] * n_elem(dt)
    return [1] * n_elem(dt)


_POS_POOL = {
    "f32": [0.5, 1.0, 1.5, 2.0, 3.0, 7.0, 0.25, 16.0, 1024.0, 2.0 ** -10, 1e8, 2.0 ** 100, 2.0 ** -100],
    "f16": [0.5, 1.0, 1.5, 2.0, 3.0, 7.0, 0.25, 16.0, 1024.0, 2.0 ** -10],
    "bf16": [0.5, 1.0, 1.5, 2.0, 3.0, 7.0, 0.25, 16.0, 1024.0, 2.0 ** -10, 2.0 ** 26, 2.0 ** -60],
}
# keep only values that are EXACT in the datatype (a non-exact value would raise, never silently round)
_POS_POOL = {d: [x for x in pool if _is_exact(d, x)] for d, pool in _POS_POOL.items()}


def p_all_positive(dt, rng):
    """Integers: 1 .. max (u32: every non-zero value is positive).  FP: finite, strictly > 0,
    magnitudes spread over the range."""
    if dt in INT_DTYPES:
        hi = (1 << 32) - 1 if dt == "u32" else (1 << 31) - 1
        return int_values(dt, lambda k: rng.randint(1, hi))
    pool = _POS_POOL[dt]
    return fp_values(dt, lambda k: rng.choice(pool))


def p_all_negative(dt, rng):
    """i32 / FP: strictly negative.  Not applicable to u32 (policies_for excludes it)."""
    if dt == "u32":
        raise ValueError("all_negative is not applicable to u32")
    return [negp(dt, v) for v in p_all_positive(dt, rng)]


def p_alternating_sign(dt, rng):
    """i32 / FP: element k has sign (-1)^k (strictly non-zero).  Not applicable to u32."""
    if dt == "u32":
        raise ValueError("alternating_sign is not applicable to u32")
    return [v if k % 2 == 0 else negp(dt, v) for k, v in enumerate(p_all_positive(dt, rng))]


_UNI_POOL = {
    "f32": [3.0, -5.0, 0.5, 2.0, 7.0, 1.0, -0.75, 1e8, 2.0 ** -50],
    "f16": [3.0, -5.0, 0.5, 2.0, 7.0, 1.0, -0.75],
    "bf16": [3.0, -5.0, 0.5, 2.0, 7.0, 1.0, -0.75, 2.0 ** 26],
}
_UNI_POOL = {d: [x for x in pool if _is_exact(d, x)] for d, pool in _UNI_POOL.items()}
for _d in list(_POS_POOL) + list(_UNI_POOL):
    assert _POS_POOL[_d] and _UNI_POOL[_d], _d
del _d


def p_uniform_constant(dt, rng):
    """Every element the same non-zero value."""
    if dt in INT_DTYPES:
        hi = (1 << 32) - 1 if dt == "u32" else (1 << 31) - 1
        c = rng.randint(1, hi) & mask(dt)
        return [c] * n_elem(dt)
    c = rng.choice(_UNI_POOL[dt])
    return fp_values(dt, lambda k: c)


def ramp_values(dt):
    """k -> value k+1 (exact in every dtype)."""
    if dt in INT_DTYPES:
        return [k + 1 for k in range(n_elem(dt))]
    return [fp_encode(dt, float(k + 1)) for k in range(n_elem(dt))]


def p_structured_ramp(dt, rng):
    return ramp_values(dt)


def p_reverse_ramp(dt, rng):
    return list(reversed(ramp_values(dt)))


def p_sparse(dt, rng):
    """1..4 non-zero elements, the rest +0 / 0."""
    nz = set(rng.sample(range(n_elem(dt)), rng.randint(1, 4)))
    if dt in INT_DTYPES:
        vals = int_values(dt, lambda k: rng.randint(1, 1000) * (1 if rng.random() < 0.5 else -1))
    else:
        vals = fp_values(dt, lambda k: rng.choice([1.0, -1.0, 2.0, 0.5, 7.0]))
    return [vals[k] if k in nz else 0 for k in range(n_elem(dt))]


def p_dense_nonzero(dt, rng):
    """Random non-zero finite FP patterns / random non-zero integers (full width)."""
    out = []
    while len(out) < n_elem(dt):
        v = rng.getrandbits(DTYPES[dt]["bits"])
        if DTYPES[dt]["kind"] == "fp" and (not FPF[dt].is_finite(v) or v == 0 or v == FPF[dt].sign):
            continue
        if v == 0:
            continue
        out.append(v)
    return out


def p_large_magnitude(dt, rng):
    """Integers: |v| >= 2^30 (u32: >= 2^31).  FP: finite with |x| >= 2^(bias-1) (2^127 f32 /
    2^63 bf16 / 2^15 f16), a few octaves up, both signs -- well away from overflow."""
    if dt in INT_DTYPES:
        if dt == "u32":
            return int_values(dt, lambda k: rng.randint(1 << 31, (1 << 32) - 1))
        return int_values(dt, lambda k: rng.randint(1 << 30, (1 << 31) - 1) * (1 if rng.random() < 0.5 else -1))
    F = FPF[dt]
    big = 2.0 ** (F.bias - 1)
    # octaves above big that stay finite: f16 (bias 15, max 65504) has none, bf16/f32 have several
    pool = [s * big * (2.0 ** k) for k in range(4) for s in (1.0, -1.0)]
    pool = [x for x in pool if _is_exact(dt, x)]
    return fp_values(dt, lambda k: rng.choice(pool))


def p_near_overflow(dt, rng):
    """Integers: within 3 of the range ends.  FP: largest finite, its neighbour, and +-Inf."""
    if dt == "u32":
        pool = [0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD, 0, 1, 2]
    elif dt == "i32":
        pool = [0x7FFFFFFF, 0x7FFFFFFE, 0x7FFFFFFD, -0x80000000, -0x7FFFFFFF, -0x7FFFFFFE]
    else:
        F = FPF[dt]
        pool = [Bits(F.maxf), Bits(F.nmaxf), Bits(F.maxf - 1), Bits(F.pinf), Bits(F.ninf)]
    return [rng.choice(pool) & mask(dt) for _ in range(n_elem(dt))]


def p_near_zero(dt, rng):
    """i32: -3..3.  u32: 0..3 (u32 has no negatives; -1 would wrap to the top of the range).
    FP: 0, +-0, the smallest normals (|x| <= 3*minnorm), no subnormals."""
    if dt == "i32":
        return int_values(dt, lambda k: rng.randint(-3, 3))
    if dt == "u32":
        return int_values(dt, lambda k: rng.randint(0, 3))
    F = FPF[dt]
    pool = [Bits(F.minnorm), Bits(F.minnorm | F.sign), Bits(F.minnorm + 1), Bits(F.minnorm * 2), Bits(F.minnorm * 3),
            Bits(F.pz), Bits(F.nz)]
    return [rng.choice(pool) for _ in range(n_elem(dt))]


def p_denormals(dt, rng):
    """FP only: every element a subnormal (exponent 0, mantissa != 0), both signs."""
    if dt in INT_DTYPES:
        raise ValueError("denormals is FP-only, not %s" % dt)
    F = FPF[dt]
    return [rng.randint(1, F.mmask) | (F.sign if rng.random() < 0.5 else 0) for _ in range(n_elem(dt))]


def p_mixed_extremes(dt, rng):
    """Range ends side by side: 0, +-1, +-max finite, +-Inf."""
    if dt == "u32":
        pool = [0, 1, 0xFFFFFFFF, 0x80000000]
    elif dt == "i32":
        pool = [0, 1, -1, 0x7FFFFFFF, -0x80000000]
    else:
        F = FPF[dt]
        pool = [Bits(F.maxf), Bits(F.nmaxf), Bits(F.minsub), Bits(F.minsub | F.sign), Bits(F.pz), Bits(F.nz),
                Bits(F.pinf), Bits(F.ninf), Bits(F.one) if hasattr(F, "one") else Bits(F.minnorm)]
    return [int(rng.choice(pool)) & mask(dt) for _ in range(n_elem(dt))]


def p_head_heavy(dt, rng):
    """Within every line the first half carries the large magnitudes, the second half +0 / 0."""
    big = p_large_magnitude(dt, rng)
    return [big[k] if (k % N) < N // 2 else 0 for k in range(n_elem(dt))]


def p_tail_heavy(dt, rng):
    """Mirror of head_heavy: the last half of every line is large."""
    hh = p_head_heavy(dt, rng)
    return [hh[(k // N) * N + (N - 1 - (k % N))] for k in range(n_elem(dt))]


def p_boundary_first_element(dt, rng):
    """Every line: a uniform constant except its FIRST element, which is the largest positive value."""
    if dt in INT_DTYPES:
        c, ext = rng.randint(1, 1000), (0xFFFFFFFF if dt == "u32" else 0x7FFFFFFF)
    else:
        F = FPF[dt]
        c, ext = rng.choice(_UNI_POOL[dt]), F.maxf
    vals = fp_values(dt, lambda k: c) if dt in FP_DTYPES else [c] * n_elem(dt)
    return [ext if (k % N) == 0 else vals[k] for k in range(n_elem(dt))]


def p_boundary_last_element(dt, rng):
    """Every line: a uniform constant except its LAST element, which is the largest positive value."""
    bf = p_boundary_first_element(dt, rng)
    return [bf[(k // N) * N + (N - 1 - (k % N))] for k in range(n_elem(dt))]


def p_reduction_adversarial(dt, rng):
    """Lines whose FP sum depends on the association tree.  The 4x4 square is
    M[i][j] = seq[(i + j) % 4] with seq = [B, 1, 1, -B], B = 2^precision (2^24 f32,
    2^11 f16, 2^8 bf16): every ROW is a rotation of seq and so is every COLUMN,
    so the input is adversarial for the .row AND the .col reduction.  Square 0
    uses +B, square 1 uses -B (packed dtypes: both squares adversarial).
    Integers: every order wraps identically (mod 2^32 is a group), so the
    adversarial integer square is the carry-heavy rotation of [MAX, 1, 2, 1]
    (u32: exact line sum 2^32 + 3 -> 3) / [MAX, 1, 1, MIN] (i32: 2^31 -> INT_MIN)."""
    if dt == "u32":
        seq = [0xFFFFFFFF, 1, 2, 1]
    elif dt == "i32":
        seq = [0x7FFFFFFF, 1, 1, -0x80000000]
    else:
        F = FPF[dt]
        B = 2.0 ** F.precision
        seq = [B, 1.0, 1.0, -B]

    def f(k):
        sq, r, j = k // LANES, (k % LANES) // N, k % N
        if dt in FP_DTYPES and sq == 1:
            return [-B, 1.0, 1.0, B][(r + j) % N]
        return seq[(r + j) % N]
    if dt in INT_DTYPES:
        return [f(k) & mask(dt) for k in range(n_elem(dt))]
    return fp_values(dt, f)


VALUE_POLICIES = {
    "zero": p_zero, "one": p_one, "all_positive": p_all_positive, "all_negative": p_all_negative,
    "alternating_sign": p_alternating_sign, "uniform_constant": p_uniform_constant,
    "structured_ramp": p_structured_ramp, "reverse_ramp": p_reverse_ramp, "sparse": p_sparse,
    "dense_nonzero": p_dense_nonzero, "large_magnitude": p_large_magnitude, "near_overflow": p_near_overflow,
    "near_zero": p_near_zero, "denormals": p_denormals, "mixed_extremes": p_mixed_extremes,
    "head_heavy": p_head_heavy, "tail_heavy": p_tail_heavy,
    "boundary_first_element": p_boundary_first_element, "boundary_last_element": p_boundary_last_element,
    "reduction_adversarial": p_reduction_adversarial,
}

# ---------------------------------------------------------------------------
# INDEX / SCATTER / SHIFT policies
# ---------------------------------------------------------------------------

def i_all_zero(rng):
    return [0] * LANES


def i_max_legal(rng):
    return [N - 1] * LANES


def i_repeated(rng):
    """Each line uses exactly 2 distinct indices, each twice (collision-heavy for scatter)."""
    out = []
    for _ in range(N):
        a, b = rng.sample(range(N), 2)
        pat = [a, a, b, b]
        rng.shuffle(pat)
        out += pat
    return out


def i_reverse(rng):
    return [N - 1 - j for _ in range(N) for j in range(N)]


def i_random_legal(rng):
    """Random 32-bit raw index with ignorable high bits; effective index = low 2 bits."""
    return [(rng.getrandbits(30) << 2) | rng.randint(0, N - 1) for _ in range(LANES)]


INDEX_POLICIES = {
    "index_all_zero": i_all_zero, "index_max_legal": i_max_legal, "index_repeated": i_repeated,
    "index_reverse": i_reverse, "index_random_legal": i_random_legal,
}


def s_collision_heavy(dt, rng):
    """Each line sends 3 of its 4 elements to ONE coordinate; uniform non-zero dst so the
    staged accumulation is visible; ramp values so the processing order matters."""
    idx = []
    for _ in range(N):
        t = rng.randint(0, N - 1)
        pat = [t, t, t, (t + 1) % N]
        rng.shuffle(pat)
        idx += pat
    dst = p_uniform_constant(dt, rng)
    vals = ramp_values(dt)
    return dst, vals, idx


SCATTER_POLICIES = {"scatter_collision_heavy": s_collision_heavy}

# shift amounts: (value, tag).  rs1 is an i64; c = low 32 bits signed (Ztt §6.27)
SHIFT_AMOUNTS = [
    (0, "zero"), (1, "min_nonzero"), (-1, "min_nonzero_neg"), (N - 1, "max_legal"), (-(N - 1), "max_legal_neg"),
    (N, "out"), (-N, "out_neg"), (2 * N + 1, "out_pos_far"), (-7, "out_neg_far"),
    (0x7fffffff, "int32_max"), (-0x80000000, "int32_min"), (0x100000001, "high_bits_ignored_pos"),
    (0x1_0000_0000 - 1, "high_bits_ignored_neg"), (0x7fffffffffffffff, "int64_max"), (-0x8000000000000000, "int64_min"),
    (0x2_0000_0002, "high_bits_ignored_2"), (-0x2_0000_0003, "high_bits_ignored_3"),
]


def shift_low32(rs1):
    c = rs1 & 0xffffffff
    return c - (1 << 32) if c & 0x80000000 else c


# ---------------------------------------------------------------------------
# applicability by instruction family (the selection rule required by the spec)
# ---------------------------------------------------------------------------
_INT_ONLY = frozenset()      # no value policy is integer-only
_FP_ONLY = frozenset(("denormals",))

APPLIES = {
    # gather: pure move -- the data policy only needs to be distinguishable; extremes + FP specials
    "gather": frozenset(VALUE_POLICIES) - {"reduction_adversarial", "head_heavy", "tail_heavy"},
    # id: no data input at all
    "id": frozenset(),
    # shift: zero fill must be visible -> every value policy, incl. FP specials
    "shift": frozenset(VALUE_POLICIES) - {"reduction_adversarial", "head_heavy", "tail_heavy"},
    # zip/unzip: identifiable permutations + bit-for-bit copy
    "zip": frozenset(VALUE_POLICIES) - {"reduction_adversarial", "head_heavy", "tail_heavy"},
    # reduce: everything, especially the order / extremum policies
    "reduce": frozenset(VALUE_POLICIES),
    # scatter: dst / value relations + accumulation
    "scatter": frozenset(VALUE_POLICIES) - {"head_heavy", "tail_heavy"},
}
# policies valid for a dtype: denormals is FP-only; all_negative / alternating_sign have no
# meaning for u32 (the datatype has no negative values)
_FP_ONLY = frozenset(("denormals",))
_SIGNED_ONLY = frozenset(("all_negative", "alternating_sign"))


def policies_for(family, dt):
    """The selection rule: value policies meaningful for (instruction family, datatype)."""
    excl = set()
    if dt in INT_DTYPES:
        excl |= _FP_ONLY
    if dt == "u32":
        excl |= _SIGNED_ONLY
    return sorted(APPLIES[family] - excl)


def pack(dt, elems):
    """Raw elements -> 16 words of one register image (little-endian packing for 16-bit types)."""
    elems = list(elems)
    need = 2 * LANES if dt in PACKED else LANES
    if len(elems) != need:
        raise ValueError("pack %s: need %d elements, got %d" % (dt, need, len(elems)))
    if dt in PACKED:
        return [((elems[k] & 0xffff) | ((elems[k + 1] & 0xffff) << 16)) for k in range(0, len(elems), 2)]
    return [e & 0xffffffff for e in elems]


def unpack(dt, words):
    if dt in PACKED:
        out = []
        for w in words:
            out.append(w & 0xffff)
            out.append((w >> 16) & 0xffff)
        return out
    return [w & 0xffffffff for w in words]


# ---------------------------------------------------------------------------
# import-time self-check: each policy satisfies the property its name declares,
# in every datatype it applies to, over several seeds
# ---------------------------------------------------------------------------
def _nz(dt, v):
    return v != 0 and (DTYPES[dt]["kind"] == "int" or (v & ~FPF[dt].sign) != 0)


def _int(dt, v):
    return v - (1 << 32) if (dt == "i32" and v >> 31) else v


def _all(L, f):
    return all(f(v) for v in L)


def _chk_reduction_adversarial(dt, L):
    """Every row AND every column of every logical square carries >= 3 distinct values
    (the rotation of [B, 1, 1, -B] / [MAX, 1, 2, 1]): adversarial for both directions."""
    n_sq = len(L) // LANES
    for sq in range(n_sq):
        base = sq * LANES
        rows = [L[base + i * N: base + (i + 1) * N] for i in range(N)]
        cols = [[L[base + i * N + j] for i in range(N)] for j in range(N)]
        if any(len(set(line)) < 3 for line in rows + cols):
            return False
    return True


def _chk_near_overflow(dt, L):
    """Integers: within 3 of either range end (as the dtype's integer value).
    FP: one of {max finite, -max finite, max finite - 1ulp, +Inf, -Inf}."""
    if dt == "i32":
        hi, lo = (1 << 31) - 1, -(1 << 31)
        return _all(L, lambda v: min(abs(_int(dt, v) - hi), abs(_int(dt, v) - lo)) <= 3)
    if dt == "u32":
        hi, lo = (1 << 32) - 1, 0
        return _all(L, lambda v: min(abs(v - hi), abs(v - lo)) <= 3)
    F = FPF[dt]
    allowed = {F.maxf, F.nmaxf, F.maxf - 1, F.pinf, F.ninf}
    return _all(L, lambda v: v in allowed)


def _chk_near_zero(dt, L):
    """i32: |v| <= 3.  u32: 0 <= v <= 3.  FP: |v| <= 3 * minnorm and NOT subnormal, plus both signed zeros."""
    if dt == "i32":
        return _all(L, lambda v: abs(_int(dt, v)) <= 3)
    if dt == "u32":
        return _all(L, lambda v: v <= 3)
    F = FPF[dt]
    allowed = {F.minnorm, F.minnorm | F.sign, F.minnorm + 1, F.minnorm * 2, F.minnorm * 3, F.pz, F.nz}
    return _all(L, lambda v: v in allowed and not F.is_subnormal(v))


def _pos_ok(dt, v):
    """Strictly positive in the dtype's own number system: u32 -> any non-zero value is positive;
    i32 / FP -> sign bit 0 and non-zero; FP additionally finite."""
    if dt == "u32":
        return v != 0
    if sign_of(dt, v) or not _nz(dt, v):
        return False
    return dt in INT_DTYPES or FPF[dt].is_finite(v)


def _neg_ok(dt, v):
    """Strictly negative: only meaningful for i32 / FP (u32 has no negatives)."""
    if dt == "u32":
        return False
    return sign_of(dt, v) == 1 and _nz(dt, v) and (dt in INT_DTYPES or FPF[dt].is_finite(v))


CHECKS = {
    "zero": lambda dt, L: _all(L, lambda v: v == 0),
    "one": lambda dt, L: _all(L, lambda v: v == (fp_encode(dt, 1.0) if dt in FP_DTYPES else 1)),
    "all_positive": lambda dt, L: _all(L, lambda v: _pos_ok(dt, v)),
    "all_negative": lambda dt, L: dt != "u32" and _all(L, lambda v: _neg_ok(dt, v)),
    "alternating_sign": lambda dt, L: all(_pos_ok(dt, L[k]) == (k % 2 == 0) and _nz(dt, L[k]) for k in range(len(L)))
                                  if dt != "u32" else _all(L, lambda v: v != 0),
    "uniform_constant": lambda dt, L: len(set(L)) == 1 and _nz(dt, L[0]),
    "structured_ramp": lambda dt, L: L == ramp_values(dt),
    "reverse_ramp": lambda dt, L: L == list(reversed(ramp_values(dt))),
    "sparse": lambda dt, L: 1 <= sum(1 for v in L if v != 0) <= 4,
    "dense_nonzero": lambda dt, L: _all(L, lambda v: _nz(dt, v)) and (dt in INT_DTYPES or _all(L, lambda v: FPF[dt].is_finite(v))),
    "large_magnitude": lambda dt, L: _all(L, lambda v: (abs(_int(dt, v)) >= (1 << 31 if dt == "u32" else 1 << 30)) if dt in INT_DTYPES
                                          else abs(FPF[dt].value(v)) >= 2.0 ** (FPF[dt].bias - 1)),
    "near_overflow": _chk_near_overflow,
    "near_zero": _chk_near_zero,
    "denormals": lambda dt, L: _all(L, lambda v: FPF[dt].is_subnormal(v)),
    "mixed_extremes": lambda dt, L: len(set(L)) >= 3,
    "head_heavy": lambda dt, L: all(_nz(dt, L[i * N + j]) == (j < N // 2) for i in range(len(L) // N) for j in range(N)),
    "tail_heavy": lambda dt, L: all(_nz(dt, L[i * N + j]) == (j >= N // 2) for i in range(len(L) // N) for j in range(N)),
    "boundary_first_element": lambda dt, L: all(_nz(dt, L[i * N]) and len(set(L[i * N + 1:(i + 1) * N])) == 1
                                                and L[i * N] != L[i * N + 1] for i in range(len(L) // N)),
    "boundary_last_element": lambda dt, L: all(_nz(dt, L[i * N + N - 1]) and len(set(L[i * N:(i + 1) * N - 1])) == 1
                                               and L[i * N + N - 1] != L[i * N] for i in range(len(L) // N)),
    "reduction_adversarial": _chk_reduction_adversarial,
}


def selfcheck(verbose=False):
    """Run every policy x dtype x 20 seeds through CHECKS.  Returns the number of failures."""
    import random
    bad = 0
    for name, fn in VALUE_POLICIES.items():
        for dt in DTYPES:
            if name in _FP_ONLY and dt in INT_DTYPES:
                continue
            if name in _SIGNED_ONLY and dt == "u32":
                continue
            for seed in range(20):
                L = fn(dt, random.Random(seed))
                ok = (len(L) == n_elem(dt) and all(0 <= v < (1 << DTYPES[dt]["bits"]) for v in L) and CHECKS[name](dt, L))
                if not ok:
                    bad += 1
                    if verbose:
                        print("SELF-CHECK FAIL: %s %s seed %d" % (name, dt, seed))
    for name, fn in INDEX_POLICIES.items():
        for seed in range(20):
            L = fn(random.Random(seed))
            eff = [v & (N - 1) for v in L]
            if name == "index_all_zero":
                ok = eff == [0] * LANES
            elif name == "index_max_legal":
                ok = eff == [N - 1] * LANES
            elif name == "index_reverse":
                ok = eff == [N - 1 - j for _ in range(N) for j in range(N)]
            elif name == "index_repeated":
                ok = all(sorted(eff[i * N:(i + 1) * N]) in ([0, 0, 1, 1], [0, 0, 2, 2], [0, 0, 3, 3], [1, 1, 2, 2], [1, 1, 3, 3], [2, 2, 3, 3])
                          for i in range(N))
            else:
                ok = all(0 <= e < N for e in eff) and all((v & ~3) >= 0 for v in L)
            if not ok:
                bad += 1
                if verbose:
                    print("SELF-CHECK FAIL: %s seed %d" % (name, seed))
    for dt in DTYPES:
        for seed in range(20):
            d, v, ix = SCATTER_POLICIES["scatter_collision_heavy"](dt, random.Random(seed))
            # every line: one index occurs 3 times (the 4th element goes elsewhere)
            heavy = all(max(collections.Counter(ix[i * N:(i + 1) * N]).values()) == 3 for i in range(N))
            ok = (len(d) == n_elem(dt) and len(v) == n_elem(dt) and len(ix) == LANES and heavy
                  and CHECKS["uniform_constant"](dt, d) and v == ramp_values(dt) and all(0 <= e < N for e in ix))
            if not ok:
                bad += 1
                if verbose:
                    print("SELF-CHECK FAIL: scatter_collision_heavy %s seed %d" % (dt, seed))
    tags = [t for _, t in SHIFT_AMOUNTS]
    if len(set(tags)) != len(tags):
        bad += 1
        if verbose:
            print("SELF-CHECK FAIL: SHIFT_AMOUNTS tags not unique")
    for rs1, tag in SHIFT_AMOUNTS:
        c = shift_low32(rs1)
        if tag == "zero" and c != 0:
            bad += 1
        if tag.startswith("high_bits_ignored") and abs(c) > N:
            bad += 1
    return bad


if __name__ == "__main__":
    import sys
    bad = selfcheck(verbose=True)
    print("stress_policies self-check: %s" % ("ALL PASS" if bad == 0 else "FAIL (%d)" % bad))
    print("value policies  : %d  %s" % (len(VALUE_POLICIES), ", ".join(VALUE_POLICIES)))
    print("index policies  : %d  %s" % (len(INDEX_POLICIES), ", ".join(INDEX_POLICIES)))
    print("scatter policies: %d  %s" % (len(SCATTER_POLICIES), ", ".join(SCATTER_POLICIES)))
    print("shift amounts   : %d" % len(SHIFT_AMOUNTS))
    sys.exit(0 if bad == 0 else 1)
