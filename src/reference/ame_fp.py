"""Independent IEEE 754 binary interchange arithmetic for the R7 reference model.

This module is the numeric foundation of the Phase-3 oracle.  It is written
from the IEEE 754-2019 definitions and the Ztt v0.6 datatype parameters
(Section 2.4.3, Table 5):

    type  exp_width  mantissa_bits (= size - exp_width - 1)   Ztt encoding
    FP16     5            10                                   0x14300110
    BF16     8             7                                   0x20300110
    FP32     8            23                                   0x20300120
    rnd = 0000 (RNE), Inf = 1, Denorm = 1

Every operation is computed on exact rational numbers (``fractions.Fraction``)
and rounded exactly once, to the destination format, with
round-to-nearest-ties-to-even.  Nothing on the result path converts through
Python ``float``; ``float`` is used only by the ``crosscheck_*`` helpers that
validate this module against the host's IEEE binary32 / binary16 support.

Signed zeros, infinities, NaNs (quiet / signaling), subnormals and overflow to
infinity are modelled explicitly.  NaN results are produced as the RISC-V
canonical quiet NaN (positive sign, all-ones exponent, mantissa MSB only);
see docs/oracle_policy.md (interpretation item E1).

No Dialect, LLVM, intrinsic, or gem5 code is used or imported.
"""

from fractions import Fraction

ORACLE_VERSION = "ame-oracle/1.0"

FORMATS = {
    "f16":  (5, 10),   # E5M10, size 16
    "bf16": (8, 7),    # E8M7,  size 16
    "f32":  (8, 23),   # E8M23, size 32
}
INTEGER_DTYPES = ("i32", "u32")


def is_fp(dt):
    return dt in FORMATS


def is_int(dt):
    return dt in INTEGER_DTYPES


class Format(object):
    """Static description of one IEEE binary interchange format."""

    def __init__(self, dt):
        self.dt = dt
        self.e, self.m = FORMATS[dt]
        self.bits = 1 + self.e + self.m
        self.bias = (1 << (self.e - 1)) - 1
        self.emax = self.bias                      # max normal exponent
        self.emin = 1 - self.bias                  # min normal exponent
        self.sign_mask = 1 << (self.bits - 1)
        self.exp_mask = ((1 << self.e) - 1) << self.m
        self.man_mask = (1 << self.m) - 1
        self.qnan_payload_msb = 1 << (self.m - 1)
        # RISC-V canonical NaN: sign 0, exponent all ones, mantissa MSB only.
        self.canonical_qnan = self.exp_mask | self.qnan_payload_msb
        self.pinf = self.exp_mask
        self.ninf = self.exp_mask | self.sign_mask
        self.pz = 0
        self.nz = self.sign_mask
        self.all_mask = (1 << self.bits) - 1


FMT = {dt: Format(dt) for dt in FORMATS}


def classify(dt, bits):
    """Classify a raw bit pattern: nan | inf | zero | subnormal | normal."""
    f = FMT[dt]
    b = bits & f.all_mask
    e = (b & f.exp_mask) >> f.m
    if e == (1 << f.e) - 1:
        return "nan" if (b & f.man_mask) else "inf"
    if e == 0:
        return "zero" if (b & f.man_mask) == 0 else "subnormal"
    return "normal"


def is_nan(dt, bits):
    return classify(dt, bits) == "nan"


def is_snan(dt, bits):
    return is_nan(dt, bits) and not (bits & FMT[dt].qnan_payload_msb)


def sign_of(dt, bits):
    return 1 if (bits & FMT[dt].sign_mask) else 0


def to_exact(dt, bits):
    """Exact value of a finite pattern -> (sign, Fraction)."""
    f = FMT[dt]
    b = bits & f.all_mask
    s = 1 if (b & f.sign_mask) else 0
    e = (b & f.exp_mask) >> f.m
    man = b & f.man_mask
    if e == 0:
        return s, Fraction(man) * Fraction(2) ** (f.emin - f.m)
    sig = (1 << f.m) | man
    return s, Fraction(sig, 1 << f.m) * Fraction(2) ** (e - f.bias)


def from_exact(dt, value, sign=0):
    """Round an exact rational to the format with RNE.  Returns raw bits.

    ``sign`` (0/1) selects the zero sign when ``value == 0`` and is kept on
    underflow to zero.  Overflow yields an infinity with the sign of ``value``.
    """
    f = FMT[dt]
    v = Fraction(value)
    if v == 0:
        return f.sign_mask if sign else 0
    s = 1 if v < 0 else 0
    if v < 0:
        v = -v

    # Round on the grid of the destination's own exponent.  For |v| below the
    # smallest normal the grid is the subnormal grid (step 2^(emin-m)); for
    # larger values it is the grid of the unique exponent e such that
    # 2^e <= |v| < 2^(e+1) (step 2^(e-m)).  Rounding on that grid can carry
    # up to the next exponent (e.g. ...FF + 1), which is handled naturally by
    # the final encode and is exact by construction -- no re-rounding.
    # Because v < 2^(emax+1) is checked below, a carry can only move e by 1.
    q_exp = f.emin - f.m
    if v >= Fraction(2) ** f.emin:
        # find e with 2^e <= v < 2^(e+1)
        e = v.numerator.bit_length() - v.denominator.bit_length()
        # adjust (the bit-length trick can be off by one)
        if Fraction(2) ** e > v:
            e -= 1
        elif Fraction(2) ** (e + 1) <= v:
            e += 1
        if e > f.emax:
            # |v| >= 2^(emax+1): overflow unless exactly at the midpoint
            # (2^(emax+1) - 2^(emax-m-1) rounds down to max normal) -- the
            # generic grid below handles that, so only shortcut clear overflow
            if v > Fraction(2) ** (f.emax + 1) - Fraction(2) ** (f.emax - f.m - 1):
                return f.pinf | (f.sign_mask if s else 0)
            e = f.emax + 1                     # will carry back down
        q_exp = e - f.m
    scaled = v / (Fraction(2) ** q_exp)            # exact
    n = int(scaled)                                # floor (v > 0)
    r = scaled - n                                 # 0 <= r < 1
    if r > Fraction(1, 2) or (r == Fraction(1, 2) and (n & 1)):
        n += 1
    if n == 0:
        return f.sign_mask if s else 0
    # Encode n * 2^q_exp.
    if n < (1 << f.m):
        # subnormal (only possible when q_exp is the subnormal quantum)
        assert q_exp == f.emin - f.m
        return (f.sign_mask if s else 0) | n
    # Normalise: n in [2^m, 2^(m+1)) or exactly 2^(m+1) after a carry.
    exp = q_exp + f.m
    if n >= (1 << (f.m + 1)):
        assert n % 2 == 0 and q_exp != f.emin - f.m
        n >>= 1
        exp += 1
    if exp > f.emax:
        return f.pinf | (f.sign_mask if s else 0)
    e_field = exp - f.emin + 1
    return (f.sign_mask if s else 0) | (e_field << f.m) | (n & f.man_mask)


def fp_add(dt, a, b):
    """IEEE add of two raw patterns -> (raw_result, flags).  RNE, rounded once.

    flags: subset of {'I','U','O'} = invalid, underflow (tininess after
    rounding + inexact), overflow.
    """
    f = FMT[dt]
    ca, cb = classify(dt, a), classify(dt, b)
    if ca == "nan" or cb == "nan":
        fl = {"I"} if (is_snan(dt, a) or is_snan(dt, b)) else set()
        return f.canonical_qnan, fl
    if ca == "inf" and cb == "inf":
        if sign_of(dt, a) != sign_of(dt, b):
            return f.canonical_qnan, {"I"}          # Inf + (-Inf): invalid
        return a, set()
    if ca == "inf":
        return a, set()
    if cb == "inf":
        return b, set()
    sa, va = to_exact(dt, a)
    sb, vb = to_exact(dt, b)
    exact = (-va if sa else va) + (-vb if sb else vb)
    if exact == 0:
        # (-0) + (-0) = -0 ;  (+0) + (-0) = +0  (RNE)
        return (f.sign_mask if (sa and sb) else 0), set()
    sign = 1 if exact < 0 else 0
    res = from_exact(dt, exact, sign)
    flags = set()
    cr = classify(dt, res)
    if cr in ("subnormal", "zero"):
        _, back = to_exact(dt, res)
        if back != abs(exact):
            flags.add("U")
    if cr == "inf":
        flags.add("O")
    return res, flags


def signed_value(dt, bits):
    """Exact signed value of a finite pattern as a Fraction (sign applied)."""
    s, v = to_exact(dt, bits)
    return -v if s else v


def fp_max(dt, a, b):
    """Ztt 6.102 maximum, per fold over two destination-domain values:
      * any NaN operand -> canonical qNaN
      * a -0/+0 tie      -> +0   (spec: "a -0/+0 tie selects +0")
      * (+0,+0) -> +0 ; (-0,-0) -> -0   (IEEE: maxNum of equal zeros)
      * otherwise the larger input, selected exactly (input bits returned)."""
    f = FMT[dt]
    ca, cb = classify(dt, a), classify(dt, b)
    if ca == "nan" or cb == "nan":
        return f.canonical_qnan
    if ca == "zero" and cb == "zero":
        return 0 if (sign_of(dt, a) == 0 or sign_of(dt, b) == 0) else f.sign_mask
    va, vb = signed_value(dt, a), signed_value(dt, b)
    if va > vb:
        return a
    if vb > va:
        return b
    return a                                       # equal values: either


def fp_min(dt, a, b):
    """Ztt 6.104 minimum, per fold:
      * any NaN operand -> canonical qNaN
      * a -0/+0 tie      -> -0   (spec: "a -0/+0 tie selects -0")
      * (+0,+0) -> +0 ; (-0,-0) -> -0
      * otherwise the smaller input, selected exactly."""
    f = FMT[dt]
    ca, cb = classify(dt, a), classify(dt, b)
    if ca == "nan" or cb == "nan":
        return f.canonical_qnan
    if ca == "zero" and cb == "zero":
        return f.sign_mask if (sign_of(dt, a) == 1 or sign_of(dt, b) == 1) else 0
    va, vb = signed_value(dt, a), signed_value(dt, b)
    if va < vb:
        return a
    if vb < va:
        return b
    return a


def to_signed(w):
    w &= 0xffffffff
    return w - (1 << 32) if w & 0x80000000 else w


def to_u32(v):
    return int(v) & 0xffffffff


# --- cross-validation helpers (host IEEE, not used on the result path) --------

def _host_f32_add(a, b):
    import struct
    fa = struct.unpack("<f", struct.pack("<I", a & 0xffffffff))[0]
    fb = struct.unpack("<f", struct.pack("<I", b & 0xffffffff))[0]
    r = fa + fb                                     # Python float = binary64
    # re-round to binary32 exactly as hardware would
    if r != r:
        return 0x7fc00000
    if r in (float("inf"), float("-inf")):
        return 0x7f800000 if r > 0 else 0xff800000
    # re-round to binary32 exactly as hardware would; Python's struct raises
    # OverflowError for magnitudes above the binary32 max normal, which IEEE
    # maps to an infinity (RNE, no saturation).
    try:
        return struct.unpack("<I", struct.pack("<f", r))[0]
    except OverflowError:
        return 0x7f800000 if r > 0 else 0xff800000


def crosscheck_f32_add(n, seed=1):
    """fp_add('f32') vs host binary32 add on n random 32-bit pairs."""
    import random
    rng = random.Random(seed)
    bad = 0
    for _ in range(n):
        a = rng.getrandbits(32)
        b = rng.getrandbits(32)
        exp = _host_f32_add(a, b)
        got = fp_add("f32", a, b)[0]
        if is_nan("f32", exp):
            if not is_nan("f32", got):
                bad += 1
        elif got != exp:
            bad += 1
            if bad <= 5:
                print("MISMATCH a=%08x b=%08x host=%08x oracle=%08x" % (a, b, exp, got))
    return bad


def crosscheck_f16_bf16_roundtrip():
    """Every finite f16 / bf16 pattern round-trips to_exact -> from_exact
    exactly, and widens to the same rational as the host's float32."""
    import struct
    bad = 0
    for dt in ("f16", "bf16"):
        f = FMT[dt]
        for bits in range(1 << f.bits):
            if classify(dt, bits) in ("nan", "inf"):
                continue
            s, v = to_exact(dt, bits)
            if from_exact(dt, -v if s else v, s) != bits:
                bad += 1
                if bad <= 5:
                    print("ROUNDTRIP FAIL %s %04x" % (dt, bits))
            if dt == "f16":
                host = Fraction(struct.unpack("<e", struct.pack("<H", bits))[0])
            else:
                host = Fraction(struct.unpack("<f", struct.pack("<I", bits << 16))[0])
            if host != (-v if s else v):
                bad += 1
                if bad <= 5:
                    print("WIDEN FAIL %s %04x" % (dt, bits))
    return bad


def crosscheck_f16_add_vs_host(n, seed=3):
    """fp_add('f16') vs host: binary16 operands widened exactly into binary64,
    added exactly (binary64 has enough precision for a binary16 sum), then
    rounded to binary16 by struct 'e' (host RNE)."""
    import random, struct
    rng = random.Random(seed)
    bad = 0
    def host_add(a, b):
        fa = struct.unpack("<e", struct.pack("<H", a))[0]
        fb = struct.unpack("<e", struct.pack("<H", b))[0]
        r = fa + fb
        if r != r:
            return 0x7e00
        try:
            return struct.unpack("<H", struct.pack("<e", r))[0]
        except OverflowError:
            return 0x7c00 if r > 0 else 0xfc00
    for _ in range(n):
        a = rng.getrandbits(16)
        b = rng.getrandbits(16)
        exp = host_add(a, b)
        got = fp_add("f16", a, b)[0]
        if is_nan("f16", exp):
            if not is_nan("f16", got):
                bad += 1
        elif got != exp:
            bad += 1
            if bad <= 5:
                print("F16 MISMATCH a=%04x b=%04x host=%04x oracle=%04x" % (a, b, exp, got))
    return bad


if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    bad32 = crosscheck_f32_add(n, 1)
    badrt = crosscheck_f16_bf16_roundtrip()
    bad16 = crosscheck_f16_add_vs_host(n, 3)
    print("f32 add  vs host binary32        : %d mismatches / %d" % (bad32, n))
    print("f16/bf16 exact roundtrip + widen : %d mismatches" % badrt)
    print("f16 add  vs host (binary64 sum)  : %d mismatches / %d" % (bad16, n))
    sys.exit(1 if (bad32 or badrt or bad16) else 0)
