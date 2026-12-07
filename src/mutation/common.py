#!/usr/bin/env python3
"""Shared small helpers for the Phase-5 mutation scripts (no semantics of its own)."""


def first_diff(actual_regs, expected_regs):
    """First differing 32-bit word between two register lists (raw patterns, NaN-aware).
    Returns (reg, word, actual, expected) or None."""
    for k, (a, e) in enumerate(zip(actual_regs, expected_regs)):
        for i, (x, y) in enumerate(zip(a, e)):
            if (x & 0xffffffff) != (y & 0xffffffff):
                return (k, i, x & 0xffffffff, y & 0xffffffff)
    return None


def fmt_diff(fd):
    return None if fd is None else ("out%d.word%d" % (fd[0], fd[1]), "%08x" % fd[2], "%08x" % fd[3])


def n_diff(actual_regs, expected_regs):
    return sum(1 for a, e in zip(actual_regs, expected_regs) for x, y in zip(a, e) if (x & 0xffffffff) != (y & 0xffffffff))


def input_properties(instr, dt, inputs, effective_index, N=4, sentinel=0xDEADBEEF):
    """Classify WHY an input cannot tell a mutant from the spec (audit of INDISTINGUISHED pairs).
    Returns a list of property names; properties can stack.  Pure inspection of the input words."""
    import sys as _s, os as _o
    _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "reference"))
    import ame_model as _M
    reasons = []
    sq = lambda role: _M.from_words(dt, inputs[role]) if role in inputs else None
    src, d0, d1, vals, dst = sq("src"), sq("dst0"), sq("dst1"), sq("values"), sq("dst")
    const = lambda ss: bool(ss) and all(len(set(s)) == 1 for s in ss)
    allzero = lambda ss: bool(ss) and all(e == 0 for s in ss for e in s)
    if const(src):
        reasons.append("常数源(全零)" if allzero(src) else "常数源")
    if d0 and d1:
        if all(a == b for a, b in zip(d0, d1)):
            reasons.append("A==B")
        elif allzero(d0) and allzero(d1):
            reasons.append("A=B=全零")
        elif const(d0) and const(d1):
            reasons.append("常数 A,B")
    if src and all(s == [s[j * N + i] for i in range(N) for j in range(N)] for s in src):
        reasons.append("转置对称源")
    if "indices" in inputs:
        idx = [effective_index(v) for v in _M.pack_index_square("u32" if len(inputs["indices"]) == 16 and max(inputs["indices"]) <= 0xffffffff else "u32", inputs["indices"])]
        ident = [j for i in range(N) for j in range(N)]
        if idx == ident:
            reasons.append("identity 索引")
        elif len(set(idx)) == 1:
            reasons.append("索引全同")
    if vals is not None:
        if allzero(vals):
            reasons.append("values 全零")
        elif const(vals):
            reasons.append("常数 values")
    if dst is not None and not all(w == sentinel for w in inputs["dst"]):
        reasons.append("dst 全零" if allzero(dst) else ("常数 dst" if const(dst) else "dst 非哨兵"))
    if instr.startswith("mreduce") and src:
        d = instr.split(".")[1]
        single = 0
        for s in src:
            for l in range(N):
                line = [s[k * N + l] for k in range(N)] if d == "col" else [s[l * N + k] for k in range(N)]
                single += len(set(line)) == 1
        if single == N * len(src):
            reasons.append("全部单值线")
        elif single:
            reasons.append("部分单值线")
    return reasons or ["其它"]


def shift_out_of_range(c, N=4):
    """|c| >= N: every position is out of range and the result is all zero(Md[md]) regardless of the sign."""
    return abs(int(c)) >= N


def has_fp_special(dt, squares, is_fp, is_nan, is_inf):
    """Any NaN / Inf element in the source squares (FP reduce / max / min lines where omission of an
    element or a different seed does not change the result)."""
    if not is_fp(dt):
        return False
    return any(is_nan(e) or is_inf(e) for s in squares for e in s)
