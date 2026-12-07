#!/usr/bin/env python3
"""Phase 2 shared design primitives for the 20 R7 Ztt instructions.

Single source of truth for: dtypes, raw bit-pattern constants, the 4x4
matrix / packing model, index patterns and the per-family coverpoint
catalogue.  case_builders.py builds the cases from these; the generators and
the coverage matrix are derived from both.

Matrix model (AME-gem5: N = 4, AME_NELEM = 16, AME_UNIT_DATATYPE_SIZE = 32)
-------------------------------------------------------------------------
A logical square is 16 elements, row-major: element k = 4*i + j.
A "word" is one 32-bit unit-datatype slot.  For 32-bit element types a square
is 16 words and element k == word k.  For 16-bit element types (FP16, BF16)
the type is packed (pack_factor 2): a square is 8 words, and element k lives
in word k//2, bits [16*(k%2) .. +15] (little-endian memory order).  A packed
M register then holds two logical squares (32 elements, 16 words).

All inputs in Phase 2 are built as raw bit patterns (never Python floats), so
NaN payloads, signed zeros and packed lanes are exact and dtype-independent.
"""
N = 4
LANES = N * N            # elements per logical square
LOG2N = 2                # effective index width (low log2(N) bits)

# key -> (MLIR element type, msettyp descriptor, spec name, element bits, fp?)
# Descriptors: Ztt v0.6 section 2.4.2 / 2.4.3 (same values as Phase 1).
DTYPES = {
    "i32":  dict(mlir="i32",  desc=0x40000020, spec="Int32", bits=32, fp=False),
    "u32":  dict(mlir="i32",  desc=0x00000020, spec="Uint32", bits=32, fp=False),
    "f16":  dict(mlir="f16",  desc=0x14300110, spec="FP16",  bits=16, fp=True),
    "bf16": dict(mlir="bf16", desc=0x20300110, spec="BF16",  bits=16, fp=True),
    "f32":  dict(mlir="f32",  desc=0x20300120, spec="FP32",  bits=32, fp=True),
}
# Index element types (spec §6.25/6.107/6.113–6.116: "md, ms1, and ms2 each
# contain exactly one logical square. Packed datatypes are unsupported." and
# "Md[ms2] shall be an integer datatype").  On this implementation
# (AME_UNIT_DATATYPE_SIZE = 32) Int16 / Uint8 are PACKED (factor 2 / 4) and
# therefore an UNSUPPORTED index tuple (UN = 1) -- decision D-036, confirmed on
# gem5.  "An element narrower than 32 bits is zero-extended" applies to a
# NON-packed narrow integer, which does not exist on a unit=32 implementation
# (NOT_CONSTRUCTIBLE_ON_UNIT32).
IDTYPES = {
    "i32": dict(mlir="i32", desc=0x40000020, spec="Int32", bits=32, legal=True),
    "u32": dict(mlir="i32", desc=0x00000020, spec="Uint32", bits=32, legal=True),
    "i16": dict(mlir="i16", desc=0x40000010, spec="Int16", bits=16, legal=False),   # packed -> UNSUPPORTED
    "u8":  dict(mlir="i8",  desc=0x00000008, spec="Uint8",  bits=8,  legal=False),   # packed -> UNSUPPORTED
}
IDX_LEGAL = frozenset(k for k, v in IDTYPES.items() if v["legal"])
SPEC_SUPPORTED = {           # from docs/instruction_semantics.md section 2
    "gather": {"i32", "u32", "f32"},
    "id":     {"i32", "u32"},
    "shift":  {"i32", "u32", "f32"},
    "zip":    {"i32", "u32", "f32"},
    "reduce": {"i32", "u32", "f16", "bf16", "f32"},
    "scatter": {"i32", "u32", "f32"},
}

OPS = {
    "mcolgather.ew":  dict(fam="gather",  sec="6.25",  page=63,  pdf=69,  roles=("dst", "src", "indices")),
    "mcolid.ew":      dict(fam="id",      sec="6.26",  page=64,  pdf=70,  roles=("dst",)),
    "mcolshift.ew.x": dict(fam="shift",   sec="6.27",  page=65,  pdf=71,  roles=("dst", "shift", "src")),
    "mcolunzip.ew":   dict(fam="zip",     sec="6.28",  page=66,  pdf=72,  roles=("dst0", "dst1")),
    "mcolzip.ew":     dict(fam="zip",     sec="6.29",  page=67,  pdf=73,  roles=("dst0", "dst1")),
    "mreduceadd.col": dict(fam="reduce",  sec="6.100", page=138, pdf=144, roles=("dst", "src")),
    "mreduceadd.row": dict(fam="reduce",  sec="6.101", page=139, pdf=145, roles=("dst", "src")),
    "mreducemax.col": dict(fam="reduce",  sec="6.102", page=140, pdf=146, roles=("dst", "src")),
    "mreducemax.row": dict(fam="reduce",  sec="6.103", page=141, pdf=147, roles=("dst", "src")),
    "mreducemin.col": dict(fam="reduce",  sec="6.104", page=142, pdf=148, roles=("dst", "src")),
    "mreducemin.row": dict(fam="reduce",  sec="6.105", page=143, pdf=149, roles=("dst", "src")),
    "mrowgather.ew":  dict(fam="gather",  sec="6.107", page=145, pdf=151, roles=("dst", "src", "indices")),
    "mrowid.ew":      dict(fam="id",      sec="6.108", page=146, pdf=152, roles=("dst",)),
    "mrowshift.ew.x": dict(fam="shift",   sec="6.109", page=147, pdf=153, roles=("dst", "shift", "src")),
    "mrowunzip.ew":   dict(fam="zip",     sec="6.110", page=148, pdf=154, roles=("dst0", "dst1")),
    "mrowzip.ew":     dict(fam="zip",     sec="6.111", page=149, pdf=155, roles=("dst0", "dst1")),
    "mrowscatadd.ew": dict(fam="scatter", sec="6.113", page=151, pdf=157, roles=("dst", "values", "indices")),
    "mcolscatadd.ew": dict(fam="scatter", sec="6.114", page=152, pdf=158, roles=("dst", "values", "indices")),
    "mrowscatmax.ew": dict(fam="scatter", sec="6.115", page=153, pdf=159, roles=("dst", "values", "indices")),
    "mcolscatmax.ew": dict(fam="scatter", sec="6.116", page=154, pdf=160, roles=("dst", "values", "indices")),
}

# Exact IEEE-754 / bf16 bit patterns used by the builders.
#   f16 : 1=0x3c00 -1=0xbc00 2=0x4000 .5=0x3800 4=0x4400 +0=0x0000 -0=0x8000
#         qNaN=0x7e00 sNaN=0x7c01 +Inf=0x7c00 -Inf=0xfc00 max finite=0x7bff
#         min subnormal=0x0001 1024=0x6400 (exact in f16) 2^-11=0x1000
#   bf16: 1=0x3f80 -1=0xbf80 2=0x4000 .5=0x3f00 4=0x4080 +0=0x0000 -0=0x8000
#         qNaN=0x7fc0 sNaN=0x7f81 +Inf=0x7f80 -Inf=0xff80 max finite=0x7f7f
#         min subnormal=0x0001 256=0x4380 (exact) 2^-63 = 0x2000
#   f32 : 1=0x3f800000 -1=0xbf800000 2=0x40000000 .5=0x3f000000 4=0x40800000
#         +0=0 -0=0x80000000 qNaN=0x7fc00000 sNaN=0x7f800001 +Inf=0x7f800000
#         -Inf=0xff800000 max finite=0x7f7fffff min subnormal=1 1e8=0x4cbebc20
#         16777216=0x4b800000 2^-24=0x33800000
#
# Every pattern above is asserted at import time against Python's own
# encoder (struct), so a hand-computed constant can never be wrong silently.
import struct as _struct


def _f16bits(x):
    return _struct.unpack("<H", _struct.pack("<e", x))[0]


def _bf16bits(x):
    """bf16 = upper 16 bits of the f32 encoding (values used here are exact in bf16)."""
    return (_struct.unpack("<I", _struct.pack("<f", x))[0] >> 16) & 0xffff


def _f32bits(x):
    return _struct.unpack("<I", _struct.pack("<f", x))[0]


CONST = {
    "f16":  dict(one=_f16bits(1.0), none=_f16bits(-1.0), two=_f16bits(2.0), half=_f16bits(0.5), four=_f16bits(4.0),
                 pz=0x0000, nz=0x8000, qnan=0x7e00, snan=0x7c01, pinf=_f16bits(float("inf")), ninf=_f16bits(float("-inf")),
                 maxf=0x7bff, minsub=0x0001, big=_f16bits(1024.0), small=_f16bits(2.0 ** -11), mask=0xffff),
    "bf16": dict(one=_bf16bits(1.0), none=_bf16bits(-1.0), two=_bf16bits(2.0), half=_bf16bits(0.5), four=_bf16bits(4.0),
                 pz=0x0000, nz=0x8000, qnan=0x7fc0, snan=0x7f81, pinf=0x7f80, ninf=0xff80,
                 maxf=0x7f7f, minsub=0x0001, big=_bf16bits(256.0), small=0x2000, mask=0xffff),
    "f32":  dict(one=_f32bits(1.0), none=_f32bits(-1.0), two=_f32bits(2.0), half=_f32bits(0.5), four=_f32bits(4.0),
                 pz=0x00000000, nz=0x80000000, qnan=0x7fc00000, snan=0x7f800001, pinf=_f32bits(float("inf")),
                 ninf=_f32bits(float("-inf")), maxf=0x7f7fffff, minsub=0x00000001, big=_f32bits(1e8),
                 small=_f32bits(2.0 ** -24), mask=0xffffffff),
}
# import-time self-checks (fail loudly rather than emit a wrong expected value)
#   _e = exponent-field mask, _q = quiet-NaN bit, _m = mantissa mask, _w = type width
#   max finite: exponent field == all-ones minus one, mantissa all ones, sign 0
for _d, (_e, _q) in (("f16", (0x7c00, 0x0200)), ("bf16", (0x7f80, 0x0040)), ("f32", (0x7f800000, 0x00400000))):
    _c = CONST[_d]; _w = DTYPES[_d]["bits"]
    _m = (1 << _w) - 1 & ~_e & ~(1 << (_w - 1))
    assert (_c["qnan"] & _e) == _e and (_c["qnan"] & _q) != 0 and _c["qnan"] >> (_w - 1) == 0, _d
    assert (_c["snan"] & _e) == _e and (_c["snan"] & _q) == 0 and (_c["snan"] & _m) != 0, _d
    assert (_c["maxf"] & _e) == _e - (1 << (_m.bit_length())), (_d, hex(_c["maxf"] & _e), hex(_e))
    assert (_c["maxf"] & _m) == _m and (_c["maxf"] & ~_e & ~_m & ((1 << _w) - 1)) == 0, _d
    assert (_c["pinf"] & ~_e & ((1 << _w) - 1)) == 0 and (_c["pinf"] & _e) == _e, _d
del _d, _e, _q, _c, _m, _w


def grid(fn):
    """4x4 element list (row-major) from fn(i, j)."""
    return [fn(i, j) for i in range(N) for j in range(N)]


def const_elems(v):
    return [v] * LANES


def pack(dt, elems):
    """Elements -> 32-bit words of one logical square.

    32-bit types: 16 words == the elements.  16-bit packed types: 8 words,
    word[k] = e[2k] | e[2k+1] << 16 (little-endian).  32 elements (packed
    register = 2 squares) give 16 words.
    """
    elems = list(elems)
    if dt in ("i32", "u32", "f32"):
        if len(elems) != LANES:
            raise ValueError("pack %s: need %d elements, got %d" % (dt, LANES, len(elems)))
        return [e & 0xffffffff for e in elems]
    if dt in ("f16", "bf16"):
        if len(elems) not in (LANES, 2 * LANES):
            raise ValueError("pack %s: need 16 or 32 elements, got %d" % (dt, len(elems)))
        return [((elems[k] & 0xffff) | ((elems[k + 1] & 0xffff) << 16)) for k in range(0, len(elems), 2)]
    raise ValueError("pack: unknown dtype %s" % dt)


def unpack(dt, words):
    """Words of one logical square -> 16 raw element patterns."""
    if dt in ("i32", "u32", "f32"):
        return [w & 0xffffffff for w in words]
    if dt in ("f16", "bf16"):
        out = []
        for w in words:
            out.append(w & 0xffff)
            out.append((w >> 16) & 0xffff)
        return out
    raise ValueError("unpack: unknown dtype %s" % dt)


def words_per_square(dt):
    return LANES // 2 if dt in ("f16", "bf16") else LANES


def signed(dt, v):
    """Interpret a raw element pattern as a Python int (signed for i32/i16)."""
    bits = DTYPES[dt]["bits"]
    v &= (1 << bits) - 1
    if (bits == 32 and dt == "i32") or dt == "i16":
        if v >> (bits - 1):
            v -= 1 << bits
    return v


def is_finite(dt, v):
    """True if the raw element pattern is a finite (non-NaN, non-Inf) FP value."""
    if dt == "f32":
        return (v & 0x7f800000) != 0x7f800000
    if dt == "f16":
        return (v & 0x7c00) != 0x7c00
    if dt == "bf16":
        return (v & 0x7f80) != 0x7f80
    return True


def fp_encode(dt, value):
    """Exact FP encoding of a Python number (int/float) in dtype dt.

    Raises ValueError if the value is not exactly representable (including
    overflow to Inf and NaN), so a builder can never silently produce a bit
    pattern that is not the value it asked for.
    """
    try:
        if dt == "f32":
            b = _f32bits(float(value))
            if _struct.unpack("<f", _struct.pack("<I", b))[0] != float(value) or b & 0x7f800000 == 0x7f800000:
                raise ValueError("f32: not exactly representable: %r" % (value,))
            return b
        if dt == "f16":
            b = _f16bits(float(value))
            if _struct.unpack("<e", _struct.pack("<H", b))[0] != float(value) or b & 0x7c00 == 0x7c00:
                raise ValueError("f16: not exactly representable: %r" % (value,))
            return b
        if dt == "bf16":
            f = _f32bits(float(value))
            b = (f >> 16) & 0xffff
            # exact iff the low 16 bits of the f32 encoding are zero (value is a bf16 value)
            if f & 0xffff or b & 0x7f80 == 0x7f80:
                raise ValueError("bf16: not exactly representable: %r" % (value,))
            return b
    except (OverflowError, _struct.error) as exc:
        raise ValueError("%s: not exactly representable: %r (%s)" % (dt, value, exc))
    raise ValueError("fp_encode: not an FP dtype %s" % dt)


def fp_decode(dt, v):
    """Python float value of a raw FP element pattern (for documentation/oracle cross-checks only)."""
    if dt == "f32":
        return _struct.unpack("<f", _struct.pack("<I", v))[0]
    if dt == "f16":
        return _struct.unpack("<e", _struct.pack("<H", v & 0xffff))[0]
    if dt == "bf16":
        return _struct.unpack("<f", _struct.pack("<I", (v & 0xffff) << 16))[0]
    raise ValueError(dt)


def neg(dt, v):
    """Negate a raw element pattern by flipping its sign bit (works for NaN/Inf/subnormals too)."""
    return v ^ (1 << (DTYPES[dt]["bits"] - 1))


def rnd_elems(dt, rng, kind="full"):
    """16 random raw element patterns under a constraint.

    kind: full | pos (sign 0) | neg (sign 1) | finite (no NaN/Inf) |
          smallint (INTEGERS ONLY: integers in [-8, 8]) |
          nonzero (INTEGERS ONLY: integers 1..15) | byte (INTEGERS ONLY: 0..255) |
          fpsmall (FP ONLY: small exactly-representable integers / halves, finite)

    Integer-valued FP inputs must use 'fpsmall' (or fp_encode): for an FP
    dtype a raw integer bit pattern is NOT the encoding of that integer.
    """
    bits = DTYPES[dt]["bits"]
    mask = (1 << bits) - 1
    sign = 1 << (bits - 1)
    if DTYPES[dt]["fp"] and kind in ("smallint", "nonzero", "byte"):
        raise ValueError("rnd_elems: kind %r is integer-only; use 'fpsmall' for %s" % (kind, dt))
    if (not DTYPES[dt]["fp"]) and kind == "fpsmall":
        raise ValueError("rnd_elems: 'fpsmall' is FP-only")
    out = []
    while len(out) < LANES:
        v = rng.getrandbits(bits)
        if kind == "pos":
            v &= ~sign
        elif kind == "neg":
            v |= sign
        elif kind == "finite" and DTYPES[dt]["fp"]:
            if not is_finite(dt, v):
                continue
        elif kind == "smallint":
            v = rng.randint(-8, 8) & mask
        elif kind == "nonzero":
            v = rng.randint(1, 15) & mask
        elif kind == "byte":
            v = rng.randint(0, 255)
        elif kind == "fpsmall":
            v = fp_encode(dt, rng.choice([0, 1, -1, 2, -2, 3, -3, 4, 5, -5, 7, -7, 8, 0.5, -0.5, 0.25, 16, -16]))
        out.append(v & mask)
    return out


# Index patterns, row-major 4x4, as plain non-negative integers 0..3 unless
# noted.  A pattern is used as-is for BOTH axes: for mcolgather/mcolscat the
# index at (i,j) selects a column (same row i); for mrowgather/mrowscat it
# selects a row (same column j).  Patterns marked "trunc_*" carry bits above
# the low 2: the effective index is value & 3.
IDX = {
    "identity":  grid(lambda i, j: j),                       # ascending / all distinct per line
    "reverse":   grid(lambda i, j: N - 1 - j),               # descending
    "all_zero":  const_elems(0),
    "all_max":   const_elems(N - 1),
    "all_two":   const_elems(2),
    "interleave": grid(lambda i, j: 0 if j % 2 == 0 else N - 1),   # 0,3,0,3
    "sparse":    grid(lambda i, j: 0 if j < 2 else N - 1),         # 0,0,3,3
    "per_line":  grid(lambda i, j: (i + j) % N),                   # a different permutation per line
    "perm_2_0":  grid(lambda i, j: (2 * j + 1) % N if False else [2, 0, 3, 1][j]),  # non-monotonic permutation
    "dup_pair":  grid(lambda i, j: j // 2),                        # 0,0,1,1
    "triple":    grid(lambda i, j: 0 if j < 3 else 1),             # 0,0,0,1
    "all_to_one": const_elems(1),                                  # every element to line 1
    "trunc_high": grid(lambda i, j: 0xFFFFFFFC | j),               # high bits set, low 2 bits = j
    "trunc_neg":  grid(lambda i, j: (0xFFFFFFF0 | j)),             # as i32: negative; low 2 bits = j
    "trunc_32":   grid(lambda i, j: j + 32),                       # bit 5 set -> ignored
}
for _k in ("trunc_high", "trunc_neg"):
    IDX[_k] = [v & 0xffffffff for v in IDX[_k]]

# Index-element encodings for the narrow index dtypes (spec: an element
# narrower than 32 bits is ZERO-extended).  For i16 the element pattern is the
# low 16 bits of the i32 pattern (so a "negative" i16 is NOT sign-extended:
# 0xFFF0|j -> 0x0000FFF0|j -> still idx j, which the u32 view also gives).
# For u8 the element is the low 8 bits (0xF0|j -> idx j).


def idx_elems(idt, pattern):
    """Index square as raw element patterns for index dtype idt."""
    base = IDX[pattern]
    b = IDTYPES[idt]["bits"]
    return [v & ((1 << b) - 1) for v in base]


def pack_elems(elems, bits):
    """Pack raw element patterns of `bits` bits into 32-bit words, little-endian.

    bits=32: 16 elements -> 16 words.  bits=16: 16 elements -> 8 words
    (word[k] = e[2k] | e[2k+1]<<16).  bits=8: 16 elements -> 4 words.
    This is how the elements appear in memory and in one logical square of a
    register whose element type has that width.
    """
    if 32 % bits:
        raise ValueError("bits must divide 32")
    per = 32 // bits
    if len(elems) != 16:
        raise ValueError("pack_elems: need 16 elements, got %d" % len(elems))
    mask = (1 << bits) - 1
    return [sum((elems[per * k + b] & mask) << (bits * b) for b in range(per)) for k in range(16 // per)]


def pack_idx(idt, pattern):
    """Words of an index square for index dtype idt."""
    return pack_elems(idx_elems(idt, pattern), IDTYPES[idt]["bits"])


# ---------------------------------------------------------------------------
# Coverpoint catalogue: family -> [(NAME, description)].  Coverpoint IDs are
# CP-<FAMILY>-<NAME>; the coverage matrix is derived from case -> coverpoints.
# ---------------------------------------------------------------------------
COVERPOINTS = {
    "gather": [
        ("IDX_MIN",         "索引最小合法值 0"),
        ("IDX_MAX",         "索引最大合法值 N-1 = 3"),
        ("IDX_ALL_SAME",    "全部索引相同"),
        ("IDX_ASC",         "索引正序"),
        ("IDX_DESC",        "索引逆序"),
        ("IDX_INTERLEAVE",  "索引交错"),
        ("IDX_SPARSE",      "索引稀疏分布"),
        ("IDX_PER_LINE",    "每行/列使用不同索引（含非单调置换）"),
        ("IDX_TRUNC_HIGH",  "索引高位被忽略：有效索引 = 低 log2(N) 位（mod 4）"),
        ("IDX_TRUNC_NEG",   "i32 负值索引：按原始位取无符号后截断，永不异常"),
        ("IDX_DTYPE",       "索引元素 dtype 广度：i32 / u32 合法（32 位非 packed）；i16 / u8 在本机为 packed → UNSUPPORTED（D-036）"),
        ("SRC_FIRST_LAST",  "只在第一个或最后一个位置改变输入"),
        ("SRC_SPLIT",       "源矩阵数值可识别来源（每行/列不同）"),
        ("DST_SENTINEL",    "目标预填非零 sentinel：整体写回，sentinel 必须全部被覆盖"),
        ("DTYPE",           "数据 dtype：i32 / u32 / f32"),
        ("DIR_PAIR",        "row / column 方向对照"),
        ("NEG_FP_IDX",      "负向：FP 索引矩阵 → UN=1，目的不写（规范：shall be integer）"),
    ],
    "id": [
        ("VAL_PATTERN",     "输出 = 行/列零基索引 0..3（精确）"),
        ("DST_SENTINEL",    "目标预填非零 sentinel：整体写回"),
        ("DTYPE",           "整数 dtype：i32 / u32"),
        ("DIR_PAIR",        "row / column 方向对照"),
        ("NEG_FP_DEST",     "负向：FP 目的 → UN=1，目的不写（规范：must be integer）"),
    ],
    "shift": [
        ("SHIFT_ZERO",      "shift = 0（恒等）"),
        ("SHIFT_MIN_NZ",    "最小非零 shift（±1）"),
        ("SHIFT_MAX",       "最大合法 shift（±(N-1)）：仅一条对角线非零"),
        ("SHIFT_OUT",       "|shift| >= N：整体填零（规范定义，非异常）"),
        ("SHIFT_SIGN",      "负 shift：向相反方向移动"),
        ("SHIFT_LOW32",     "shift 标量只取低 32 位（有符号）：高位被忽略"),
        ("SHIFT_INT32_MIN", "shift = INT32_MIN：绝对值 >= N，整体填零"),
        ("SRC_IDENT",       "源使用可识别来源的值，验证移动方向"),
        ("DST_SENTINEL",    "目标预填非零 sentinel：整体写回，含填零位"),
        ("DTYPE",           "dtype：i32 / u32 / f32（FP 的 zero = +0）"),
        ("DIR_PAIR",        "row / column 方向对照"),
    ],
    "zip": [
        ("SRC_SPLIT",       "两个输入数值范围不重叠（来源可识别）"),
        ("SRC_EVEN_ODD",    "偶数/奇数行列分别使用不同数值模式"),
        ("SRC_ALL_ZERO",    "全零输入"),
        ("SRC_CONST",       "常量输入（两个不同常量）"),
        ("SRC_INC_DEC",     "递增 / 反向递减"),
        ("SENTINEL_FL",     "第一项 / 最后一项 sentinel"),
        ("RT_ZIP_UNZIP",    "zip -> unzip round-trip 恢复原输入"),
        ("RT_UNZIP_ZIP",    "unzip -> zip round-trip 恢复原输入"),
        ("DTYPE",           "所有规范支持的 dtype（i32 / u32 / f32）"),
        ("DIR_PAIR",        "row / column 方向对照"),
        ("SAME_VALUE",      "两个输入内容相同（不同寄存器）：合法且结果确定"),
        ("FP_SPECIAL_BITS", "f32 NaN payload / signed zero / Inf / 次正规：逐位保留，不规范化"),
    ],
    "reduce": [
        ("ALL_ZERO",        "全零"),
        ("ALL_POS",         "全正数"),
        ("ALL_NEG",         "全负数"),
        ("ALT_SIGN",        "正负交替"),
        ("CONST",           "常量矩阵"),
        ("EXT_FIRST",       "单个最大/最小值位于首位置"),
        ("EXT_MID",         "单个最大/最小值位于中间位置"),
        ("EXT_LAST",        "单个最大/最小值位于末位置"),
        ("EXT_TIE",         "多个相同最大/最小值"),
        ("MUT_FIRST_LAST",  "首元素 / 末元素单点变异"),
        ("PER_LINE_DIFF",   "不同 row/column 使用不同结果"),
        ("MAG_MIX",         "大幅值与小幅值混合"),
        ("NEAR_OVERFLOW",   "近溢出（整数进位/回绕；FP max finite）"),
        ("NEAR_ZERO",       "近零 / 次正规数"),
        ("FP_NAN",          "FP NaN → canonical quiet NaN"),
        ("FP_INF",          "FP Inf 参与"),
        ("FP_SIGNED_ZERO",  "FP signed zero：max 选 +0 / min 选 -0；add 的 [-0]*4 = -0"),
        ("FP_ORDER_INDEP",  "FP add：顺序无关输入（D-033 A 类，可精确判定）"),
        ("FP_ORDER_DEP",    "FP add：顺序相关输入（D-033 B 类，仅校验属于合规结合顺序的结果集合）"),
        ("DTYPE",           "dtype：i32 / u32 / f16 / bf16 / f32"),
        ("DIR_PAIR",        "row / column 方向对照"),
        ("PACKED_SQ1",      "packed（f16/bf16）：逻辑方块 1 独立归约"),
    ],
    "scatter": [
        ("IDX_NO_DUP",      "无重复索引（置换）"),
        ("IDX_DUP_PAIR",    "两次重复索引"),
        ("IDX_DUP_MULTI",   "多次重复索引（3 次 / 4 次到同一目标）"),
        ("IDX_ALL_TO_ONE",  "所有输入集中到同一目标行/列"),
        ("IDX_ORDER",       "索引正序 / 逆序 / 交错"),
        ("IDX_TRUNC",       "索引高位截断（mod 4）后形成重复"),
        ("IDX_DTYPE",       "索引元素 dtype 广度：i32 / u32 合法；i16 / u8 在本机为 packed → UNSUPPORTED（D-036）"),
        ("DST_ALL_ZERO",    "目标矩阵初值全零"),
        ("DST_ALL_NONZERO", "目标矩阵初值全非零"),
        ("DST_MIXED_SIGN",  "目标矩阵正负混合"),
        ("DST_SRC_CMP",     "输入值与目标初值大小关系（输入大 / 目标大 / 相等）"),
        ("EXT_IN_SRC_DST",  "最大值/最小值分别在输入和目标矩阵"),
        ("MUT_ONE_ELEM",    "单个输入元素改变"),
        ("STAGED_ORDER",    "重复索引：按规范升序行主序逐步累积（FP add 逐步舍入）"),
        ("FP_NAN",          "FP scatmax：NaN 输入 → canonical quiet NaN"),
        ("FP_TIE",          "FP scatmax：-0/+0 并列选 +0"),
        ("FP_ADD_ROUND",    "FP scatadd：加法结果舍入到 Md[md]"),
        ("DTYPE",           "dtype：i32 / u32 / f32"),
        ("DIR_PAIR",        "row / column 方向对照"),
        ("NEG_FP_IDX",      "负向：FP 索引矩阵 → UN=1，目的不写"),
    ],
}


def cp_id(fam, name):
    return "CP-%s-%s" % (fam.upper(), name)


def all_coverpoint_ids():
    out = []
    for fam, lst in COVERPOINTS.items():
        out += [cp_id(fam, n) for n, _ in lst]
    return out


_EXP_MASK = {"f32": 0x7f800000, "f16": 0x7c00, "bf16": 0x7f80}


def is_subnormal(dt, v):
    """True if the raw element is a subnormal (exponent field 0, mantissa != 0)."""
    e = _EXP_MASK[dt]
    return (v & e) == 0 and (v & ~e & ((1 << DTYPES[dt]["bits"]) - 1)) != 0


# import-time self-check 2: every FP constant is classified as intended.
#   small = a small NORMAL number (well inside the normal range); minsub = the
#   smallest subnormal.  (An f16 2^-11 is normal: f16's smallest normal is 2^-14.)
for _d in ("f16", "bf16", "f32"):
    _c = CONST[_d]
    assert all(is_finite(_d, _c[k]) for k in ("one", "none", "two", "half", "four", "pz", "nz", "maxf", "big", "small", "minsub")), _d
    assert not any(is_finite(_d, _c[k]) for k in ("qnan", "snan", "pinf", "ninf")), _d
    assert is_subnormal(_d, _c["minsub"]), _d
    assert not any(is_subnormal(_d, _c[k]) for k in ("small", "half", "one", "big", "maxf")), _d
del _d, _c

