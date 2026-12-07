"""Directed edge-case and independent cross-checks for ame_fp.

These checks are deliberately implemented with a *different* technique from
``ame_fp.from_exact`` (integer shift-and-compare rounding) so that agreement
between the two is meaningful evidence, not a tautology.

Run:  python3 tests/reference/check_ame_fp.py
"""

import os
import random
import struct
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "reference"))
import ame_fp as F  # noqa: E402


# ---------------------------------------------------------------------------
# Independent reference encoders (integer arithmetic only)
# ---------------------------------------------------------------------------

def ref_encode_f32(v):
    """Encode a non-negative exact rational into binary32 bits, RNE.
    Uses integer arithmetic on a scaled 25-bit significand.  v must be >= 0."""
    if v == 0:
        return 0
    num, den = v.numerator, v.denominator
    # find exponent e: 2^e <= v < 2^(e+1)
    e = num.bit_length() - den.bit_length()
    # adjust
    while Fraction(2) ** e > v:
        e -= 1
    while Fraction(2) ** (e + 1) <= v:
        e += 1
    emin, emax, m = -126, 127, 23
    if e < emin:
        e = emin                                   # subnormal grid
    # scaled = v / 2^(e-m) exactly in [2^m, 2^(m+1)) (or < 2^m for subnormal)
    scale = e - m
    # scaled = v / 2^scale = num / (den * 2^scale)
    if scale >= 0:
        den <<= scale
    else:
        num <<= -scale
    n, rem_num = divmod(num, den)            # floor and remainder, exact integers
    # RNE
    twice = rem_num * 2
    if twice > den or (twice == den and (n & 1)):
        n += 1
    if n == 0:
        return 0
    if n >= (1 << (m + 1)):                         # carry
        n >>= 1
        e += 1
    if e > emax:
        return 0x7f800000
    if n < (1 << m):                                # subnormal
        return n
    return ((e - emin + 1) << m) | (n & ((1 << m) - 1))


def ref_encode_f16(v):
    """Same technique for binary16 (E5M10)."""
    if v == 0:
        return 0
    num, den = v.numerator, v.denominator
    e = num.bit_length() - den.bit_length()
    while Fraction(2) ** e > v:
        e -= 1
    while Fraction(2) ** (e + 1) <= v:
        e += 1
    emin, emax, m = -14, 15, 10
    if e < emin:
        e = emin
    scale = e - m
    # scaled = v / 2^scale = num / (den * 2^scale)
    if scale >= 0:
        den <<= scale
    else:
        num <<= -scale
    n, rem_num = divmod(num, den)            # floor and remainder, exact integers
    twice = rem_num * 2
    if twice > den or (twice == den and (n & 1)):
        n += 1
    if n == 0:
        return 0
    if n >= (1 << (m + 1)):
        n >>= 1
        e += 1
    if e > emax:
        return 0x7c00
    if n < (1 << m):
        return n
    return ((e - emin + 1) << m) | (n & ((1 << m) - 1))


def ref_encode_bf16(v):
    """Same technique for bfloat16 (E8M7)."""
    if v == 0:
        return 0
    num, den = v.numerator, v.denominator
    e = num.bit_length() - den.bit_length()
    while Fraction(2) ** e > v:
        e -= 1
    while Fraction(2) ** (e + 1) <= v:
        e += 1
    emin, emax, m = -126, 127, 7
    if e < emin:
        e = emin
    scale = e - m
    # scaled = v / 2^scale = num / (den * 2^scale)
    if scale >= 0:
        den <<= scale
    else:
        num <<= -scale
    n, rem_num = divmod(num, den)            # floor and remainder, exact integers
    twice = rem_num * 2
    if twice > den or (twice == den and (n & 1)):
        n += 1
    if n == 0:
        return 0
    if n >= (1 << (m + 1)):
        n >>= 1
        e += 1
    if e > emax:
        return 0x7f80
    if n < (1 << m):
        return n
    return ((e - emin + 1) << m) | (n & ((1 << m) - 1))


REF_ENC = {"f32": ref_encode_f32, "f16": ref_encode_f16, "bf16": ref_encode_bf16}


# ---------------------------------------------------------------------------
# Edge-value tables (bit patterns taken from the format definitions)
# ---------------------------------------------------------------------------

def edge_values(dt):
    f = F.FMT[dt]
    one = 1 << f.m
    e_ = lambda e: ((e - f.emin + 1) << f.m)
    return [
        0, f.sign_mask,                                     # +0, -0
        1, f.sign_mask | 1,                                 # +/- min subnormal
        (1 << f.m) - 1, f.sign_mask | ((1 << f.m) - 1),     # +/- max subnormal
        one, f.sign_mask | one,                             # +/- min normal
        e_(0), f.sign_mask | e_(0),                         # +/- 1.0
        (one | 1), one | ((1 << f.m) - 1),                  # 1+ulp, 1.(2^m-1)
        e_(0) - 1,                                          # just below 1.0
        e_(f.emax) | (one | ((1 << f.m) - 1)), f.sign_mask | e_(f.emax) | (one | ((1 << f.m) - 1)),  # +/- max normal
        f.pinf, f.ninf,
        f.canonical_qnan, f.canonical_qnan | 1,             # qNaN (canonical), qNaN payload
        f.exp_mask | (1 << (f.m - 2)), f.exp_mask | 1,      # sNaN, sNaN payload
        f.sign_mask | f.exp_mask | 1,                       # -sNaN
    ]


def all_sums(dt):
    vals = edge_values(dt)
    out = []
    for a in vals:
        for b in vals:
            out.append((a, b))
    rng = random.Random(20261207)
    # biased random: many exponents near the underflow / overflow boundaries
    f = F.FMT[dt]
    for _ in range(4000):
        a = rng.getrandbits(f.bits)
        b = rng.getrandbits(f.bits)
        # bias: make exponents small or large with probability 1/2
        if rng.random() < 0.5:
            a = (a & ~f.exp_mask) | ((rng.randrange(0, 4) << f.m) & f.exp_mask)
            b = (b & ~f.exp_mask) | ((rng.randrange(0, 4) << f.m) & f.exp_mask)
        elif rng.random() < 0.5:
            a = (a & ~f.exp_mask) | ((rng.randrange((1 << f.e) - 4, (1 << f.e) - 1) << f.m) & f.exp_mask)
            b = (b & ~f.exp_mask) | ((rng.randrange((1 << f.e) - 4, (1 << f.e) - 1) << f.m) & f.exp_mask)
        out.append((a, b))
    # near-ties: b = +/- one ulp around half-ulp of a  (a + b exactly at midpoint)
    for _ in range(2000):
        a = rng.getrandbits(f.bits)
        if F.classify(dt, a) != "normal":
            continue
        s, v = F.to_exact(dt, a)
        # half-ulp of a at its own exponent
        e = (a & f.exp_mask) >> f.m
        half_ulp = Fraction(2) ** (e - f.bias - f.m - 1)
        for delta in (Fraction(0), Fraction(1, 1 << 20), -Fraction(1, 1 << 20)):
            b = F.from_exact(dt, v + half_ulp + delta)
            out.append((a, b))
    return out


def check_sums_against_independent_encoder(dt):
    bad = 0
    n = 0
    for a, b in all_sums(dt):
        ca, cb = F.classify(dt, a), F.classify(dt, b)
        n += 1
        got, _ = F.fp_add(dt, a, b)
        if ca == "nan" or cb == "nan" or (ca == "inf" and cb == "inf" and F.sign_of(dt, a) != F.sign_of(dt, b)):
            if got != F.FMT[dt].canonical_qnan:
                bad += 1
            continue
        if ca == "inf":
            exp = a
        elif cb == "inf":
            exp = b
        else:
            sa, va = F.to_exact(dt, a)
            sb, vb = F.to_exact(dt, b)
            exact = (-va if sa else va) + (-vb if sb else vb)
            if exact == 0:
                exp = F.FMT[dt].sign_mask if (sa and sb) else 0
            else:
                enc = REF_ENC[dt](-exact if exact < 0 else exact)
                exp = enc | (F.FMT[dt].sign_mask if exact < 0 else 0)
        if got != exp:
            bad += 1
            if bad <= 8:
                print("  %s SUM MISMATCH a=%0*x b=%0*x oracle=%0*x independent=%0*x" % (
                    dt, F.FMT[dt].bits // 4, a, F.FMT[dt].bits // 4, b, F.FMT[dt].bits // 4, got, F.FMT[dt].bits // 4, exp))
    return bad, n


# ---------------------------------------------------------------------------
# IEEE sign-of-zero and special-value table (hand-derivable; documented)
# ---------------------------------------------------------------------------

def check_special_rules():
    bad = 0
    for dt in ("f16", "bf16", "f32"):
        f = F.FMT[dt]
        def add(a, b):
            return F.fp_add(dt, a, b)[0]
        cases = [
            (f.pz, f.nz, f.pz, "+0 + -0 = +0"),
            (f.nz, f.pz, f.pz, "-0 + +0 = +0"),
            (f.nz, f.nz, f.nz, "-0 + -0 = -0"),
            (f.pinf, f.ninf, f.canonical_qnan, "+Inf + -Inf = qNaN"),
            (f.ninf, f.pinf, f.canonical_qnan, "-Inf + +Inf = qNaN"),
            (f.pinf, f.ninf | 1, f.canonical_qnan, "any NaN operand -> qNaN"),
            (f.exp_mask | 1, f.pz, f.canonical_qnan, "sNaN + 0 -> qNaN (invalid)"),
            (f.pinf, f.pinf, f.pinf, "+Inf + +Inf = +Inf"),
            (f.ninf, f.pz, f.ninf, "-Inf + 0 = -Inf"),
            (f.canonical_qnan, f.canonical_qnan, f.canonical_qnan, "qNaN + qNaN = qNaN"),
            # x + (-x) = +0 for finite x
            (f.emax and ((f.emax - f.emin + 1) << f.m), ((f.emax - f.emin + 1) << f.m) | f.sign_mask, f.pz, "x + (-x) = +0"),
        ]
        for a, b, exp, msg in cases:
            got = add(a, b)
            if got != exp:
                bad += 1
                print("  %s RULE FAIL: %s got=%0*x exp=%0*x" % (dt, msg, f.bits // 4, got, f.bits // 4, exp))
        # max/min rules
        mm = [
            (f.nz, f.pz, f.pz, "max(-0,+0)=+0"), (f.pz, f.nz, f.pz, "max(+0,-0)=+0"),
            (f.nz, f.nz, f.nz, "max(-0,-0)=-0"), (f.pz, f.pz, f.pz, "max(+0,+0)=+0"),
            (f.pinf, f.pz, f.pinf, "max(Inf,0)=Inf"), (f.ninf, f.nz, f.nz, "max(-Inf,-0)=-0"),
            (f.canonical_qnan, f.pz, f.canonical_qnan, "max(qNaN,0)=qNaN"),
            (f.pz, f.exp_mask | 1, f.canonical_qnan, "max(0,sNaN)=qNaN"),
            (f.canonical_qnan, f.pinf, f.canonical_qnan, "max(qNaN,Inf)=qNaN"),
        ]
        for a, b, exp, msg in mm:
            got = F.fp_max(dt, a, b)
            if got != exp:
                bad += 1
                print("  %s MAX RULE FAIL: %s got=%0*x exp=%0*x" % (dt, msg, f.bits // 4, got, f.bits // 4, exp))
        mm = [
            (f.nz, f.pz, f.nz, "min(-0,+0)=-0"), (f.pz, f.nz, f.nz, "min(+0,-0)=-0"),
            (f.nz, f.nz, f.nz, "min(-0,-0)=-0"), (f.pz, f.pz, f.pz, "min(+0,+0)=+0"),
            (f.ninf, f.pz, f.ninf, "min(-Inf,0)=-Inf"), (f.pinf, f.pz, f.pz, "min(Inf,0)=+0"),
            (f.canonical_qnan, f.pz, f.canonical_qnan, "min(qNaN,0)=qNaN"),
            (f.pz, f.exp_mask | 1, f.canonical_qnan, "min(0,sNaN)=qNaN"),
        ]
        for a, b, exp, msg in mm:
            got = F.fp_min(dt, a, b)
            if got != exp:
                bad += 1
                print("  %s MIN RULE FAIL: %s got=%0*x exp=%0*x" % (dt, msg, f.bits // 4, got, f.bits // 4, exp))
        # exact selection: max returns one of the inputs bit-for-bit
        a = f.emax and ((f.emax - f.emin + 1) << f.m) | 1       # 1.000...1
        b = ((f.emax - f.emin + 1) << f.m) | 2                  # 1.000...10
        if F.fp_max(dt, a, b) != b or F.fp_min(dt, a, b) != a:
            bad += 1
            print("  %s SELECTION FAIL" % dt)
    return bad


def check_overflow_and_tininess():
    """Rounding must produce Inf at the IEEE overflow threshold, not saturate:
    max_normal + half_ulp(max_normal) -> max_normal (tie to even)
    max_normal + half_ulp + eps     -> Inf
    """
    bad = 0
    for dt in ("f16", "bf16", "f32"):
        f = F.FMT[dt]
        one = 1 << f.m
        maxn = ((f.emax - f.emin + 1) << f.m) | (one - 1)             # (2-2^-m) 2^emax
        half_ulp = Fraction(2) ** (f.emax - f.m - 1)
        v = F.to_exact(dt, maxn)[1]
        # tie: maxn + half_ulp is exactly the midpoint between maxn and 2^(emax+1)
        # 2^(emax+1) has even significand -> rounds up (to Inf) under RNE
        r_tie = F.from_exact(dt, v + half_ulp)
        r_above = F.from_exact(dt, v + half_ulp + Fraction(2) ** (f.emax - 2 * f.m))
        r_below = F.from_exact(dt, v + half_ulp - Fraction(2) ** (f.emax - 2 * f.m))
        if r_tie != f.pinf:
            bad += 1; print("  %s overflow tie -> %0*x (exp Inf)" % (dt, f.bits // 4, r_tie))
        if r_above != f.pinf:
            bad += 1; print("  %s overflow above -> %0*x (exp Inf)" % (dt, f.bits // 4, r_above))
        if r_below != maxn:
            bad += 1; print("  %s overflow below -> %0*x (exp %0*x)" % (dt, f.bits // 4, r_below, f.bits // 4, maxn))
        # tininess: min_subnormal/2 * ... underflow to zero with sign kept
        tiny = Fraction(2) ** (f.emin - f.m - 1)             # exactly half of min subnormal
        r = F.from_exact(dt, -tiny, 1)
        if r != f.sign_mask:
            bad += 1; print("  %s half-min-subnormal(-) -> %0*x (exp -0)" % (dt, f.bits // 4, r))
        r = F.from_exact(dt, tiny * 3, 0)                      # 1.5 quanta -> 2 (tie even)
        if r != 2:
            bad += 1; print("  %s 1.5 quanta -> %0*x (exp 2)" % (dt, f.bits // 4, r))
        r = F.from_exact(dt, tiny * 2, 0)                      # 1 quantum exactly -> 1
        if r != 1:
            bad += 1; print("  %s 1 quantum -> %0*x (exp 1)" % (dt, f.bits // 4, r))
    return bad


if __name__ == "__main__":
    total_bad = 0
    for dt in ("f16", "bf16", "f32"):
        bad, n = check_sums_against_independent_encoder(dt)
        total_bad += bad
        print("%-5s add vs independent integer encoder : %d mismatches / %d pairs" % (dt, bad, n))
    bad = check_special_rules()
    total_bad += bad
    print("special-value rules (+0/-0, Inf, NaN, tie) : %d failures" % bad)
    bad = check_overflow_and_tininess()
    total_bad += bad
    print("overflow threshold / tininess / tie-even   : %d failures" % bad)
    print("RESULT:", "ALL PASS" if total_bad == 0 else "FAIL (%d)" % total_bad)
    sys.exit(1 if total_bad else 0)
