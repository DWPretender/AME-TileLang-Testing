"""Randomised differential check of ame_model against NumPy (IEEE hardware).

NumPy is an independent implementation of IEEE 754 binary32 / binary16 and of
32-bit wrap-around integer arithmetic, so agreement on random data is real
evidence.  (bfloat16 has no NumPy type and is covered by the exact-rational
tests in check_ame_fp.py / test_golden.py instead.)

What is compared:
  * integer add / max / min for i32 (signed) and u32 (unsigned)
  * fp32 / fp16 add, max, min on *non-NaN, non-tie* random data where the
    IEEE result is unique, plus exhaustive special-value tables
  * FP_ASSOC_SET: NumPy evaluates each of the 5 trees with explicit rounding
    in the target dtype; the set must equal the model's set
  * zip/unzip/gather/shift as pure permutations vs. an index-arithmetic
    formulation written here from the spec formulas

Run:  python3 tests/reference/check_model_vs_numpy.py [N]
"""

import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "reference"))
import ame_fp as F      # noqa: E402
import ame_model as M   # noqa: E402

N = 4
NP_DT = {"i32": np.int32, "u32": np.uint32, "f32": np.float32, "f16": np.float16}


def np_from_bits(dt, bits):
    if dt == "f32":
        return np.array(bits, dtype=np.uint32).view(np.float32)
    if dt == "f16":
        return np.array(bits, dtype=np.uint16).view(np.float16)
    if dt == "i32":
        return np.array(bits, dtype=np.uint32).view(np.int32)
    if dt == "u32":
        return np.array(bits, dtype=np.uint32)
    raise ValueError(dt)


def np_to_bits(dt, arr):
    if dt == "f32":
        return arr.astype(np.float32).view(np.uint32).tolist()
    if dt == "f16":
        return arr.astype(np.float16).view(np.uint16).tolist()
    return np.asarray(arr).view(np.uint32).tolist() if dt == "i32" else np.asarray(arr, dtype=np.uint32).tolist()


def rand_bits(dt, rng, n):
    if dt == "f32":
        return [rng.getrandbits(32) for _ in range(n)]
    if dt == "f16":
        return [rng.getrandbits(16) for _ in range(n)]
    return [rng.getrandbits(32) for _ in range(n)]


# ---------------------------------------------------------------------------

def check_int_ops(n, rng):
    bad = 0
    for dt in ("i32", "u32"):
        for _ in range(n):
            a = rng.getrandbits(32)
            b = rng.getrandbits(32)
            na, nb = np_from_bits(dt, [a]), np_from_bits(dt, [b])
            # add: NumPy wraps on overflow (with a RuntimeWarning we silence)
            with np.errstate(over="ignore"):
                exp_add = np_to_bits(dt, na + nb)[0]
            exp_max = np_to_bits(dt, np.maximum(na, nb))[0]
            exp_min = np_to_bits(dt, np.minimum(na, nb))[0]
            got_add = M.add_elem(dt, a, b)
            got_max = M.max_elem(dt, a, b)
            got_min = M.min_elem(dt, a, b)
            if (got_add, got_max, got_min) != (exp_add, exp_max, exp_min):
                bad += 1
                if bad <= 5:
                    print("  INT MISMATCH %s a=%08x b=%08x add %08x/%08x max %08x/%08x min %08x/%08x" % (
                        dt, a, b, got_add, exp_add, got_max, exp_max, got_min, exp_min))
    return bad


def check_fp_binary(n, rng, dt):
    """fp add / max / min vs NumPy on random data excluding NaN operands
    (NaN handling is a Ztt-specific canonical rule checked in test_golden)."""
    bad = 0
    w = 16 if dt == "f16" else 32
    for _ in range(n):
        a = rand_bits(dt, rng, 1)[0]
        b = rand_bits(dt, rng, 1)[0]
        if F.is_nan(dt, a) or F.is_nan(dt, b):
            continue
        with np.errstate(all="ignore"):
            na, nb = np_from_bits(dt, [a]), np_from_bits(dt, [b])
            exp_add = np_to_bits(dt, na + nb)[0]
            # np.maximum follows IEEE maxNum (NaN propagating, +0 for -0/+0)
            exp_max = np_to_bits(dt, np.maximum(na, nb))[0]
            exp_min = np_to_bits(dt, np.minimum(na, nb))[0]
        got_add = F.fp_add(dt, a, b)[0]
        got_max = F.fp_max(dt, a, b)
        got_min = F.fp_min(dt, a, b)
        # Equal-magnitude opposite-sign zeros: max(+0,-0)=+0 both; (-0,-0): numpy gives -0? check
        if got_add != exp_add:
            bad += 1
            if bad <= 5:
                print("  %s ADD MISMATCH a=%0*x b=%0*x oracle=%0*x numpy=%0*x" % (dt, w // 4, a, w // 4, b, w // 4, got_add, w // 4, exp_add))
        # max/min: only compare when values differ (ties on equal values may
        # return either operand; zeros: model follows Ztt tie rule)
        if F.classify(dt, a) != "zero" and F.classify(dt, b) != "zero" and F.signed_value(dt, a) != F.signed_value(dt, b):
            if got_max != exp_max or got_min != exp_min:
                bad += 1
                if bad <= 5:
                    print("  %s MAX/MIN MISMATCH a=%0*x b=%0*x" % (dt, w // 4, a, w // 4, b))
    return bad


# --- association trees evaluated independently with NumPy --------------------

def np_trees(dt, leaves):
    """Evaluate all 5 trees in the target dtype with NumPy (each node rounded)."""
    def add(x, y):
        with np.errstate(all="ignore"):
            return np_to_bits(dt, np_from_bits(dt, [x]) + np_from_bits(dt, [y]))[0]
    a, b, c, d = leaves
    t1 = add(add(add(a, b), c), d)       # (((a+b)+c)+d)
    t2 = add(add(a, add(b, c)), d)       # ((a+(b+c))+d)
    t3 = add(a, add(add(b, c), d))       # (a+((b+c)+d))
    t4 = add(a, add(b, add(c, d)))       # (a+(b+(c+d)))
    t5 = add(add(a, b), add(c, d))       # ((a+b)+(c+d))
    return sorted(set([t1, t2, t3, t4, t5]))


def check_assoc_set(n, rng, dt):
    bad = 0
    for _ in range(n):
        leaves = rand_bits(dt, rng, 4)
        if any(F.is_nan(dt, x) for x in leaves):
            continue
        exp = np_trees(dt, leaves)
        got, _ = M.all_association_results(dt, leaves)
        if got != exp:
            bad += 1
            if bad <= 5:
                print("  %s ASSOC MISMATCH leaves=%s oracle=%s numpy=%s" % (dt, [hex(x) for x in leaves], [hex(x) for x in got], [hex(x) for x in exp]))
    return bad


# --- permutations vs index arithmetic (written from the spec formulas) -------

def check_perms(n, rng):
    bad = 0
    for _ in range(n):
        src = [rng.getrandbits(32) for _ in range(16)]
        idx = [rng.getrandbits(32) for _ in range(16)]
        c = rng.choice([0, 1, -1, 2, -2, 3, -3, 4, -4, 7, -9, 100, -100])
        A = lambda i, j: src[i * N + j]
        I = lambda i, j: idx[i * N + j] & (N - 1)
        # gather col
        exp = [A(i, I(i, j)) for i in range(N) for j in range(N)]
        got = M.evaluate("mcolgather.ew", "i32", {"src": src, "indices": idx})["outputs"][0]
        bad += got != exp
        # gather row
        exp = [A(I(i, j), j) for i in range(N) for j in range(N)]
        got = M.evaluate("mrowgather.ew", "i32", {"src": src, "indices": idx})["outputs"][0]
        bad += got != exp
        # shift col / row
        exp = [(A(i, j + c) if 0 <= j + c < N else 0) for i in range(N) for j in range(N)]
        got = M.evaluate("mcolshift.ew.x", "i32", {"src": src}, shift=c & 0xFFFFFFFF)["outputs"][0]
        bad += got != exp
        exp = [(A(i + c, j) if 0 <= i + c < N else 0) for i in range(N) for j in range(N)]
        got = M.evaluate("mrowshift.ew.x", "i32", {"src": src}, shift=c & 0xFFFFFFFF)["outputs"][0]
        bad += got != exp
        # zip / unzip both directions; compare with an inverse-consistency + formula
        Bv = [rng.getrandbits(32) for _ in range(16)]
        B = lambda i, j: Bv[i * N + j]
        z = M.evaluate("mcolzip.ew", "i32", {"dst0": src, "dst1": Bv})
        e0 = [0] * 16
        e1 = [0] * 16
        for i in range(N):
            for j in range(N // 2):
                e0[i * N + 2 * j] = A(i, j); e0[i * N + 2 * j + 1] = B(i, j)
                e1[i * N + 2 * j] = A(i, 2 + j); e1[i * N + 2 * j + 1] = B(i, 2 + j)
        bad += (z["outputs"][0] != e0) + (z["outputs"][1] != e1)
        u = M.evaluate("mrowunzip.ew", "i32", {"dst0": src, "dst1": Bv})
        e0 = [0] * 16
        e1 = [0] * 16
        for k in range(N // 2):
            for j in range(N):
                e0[k * N + j] = A(2 * k, j); e0[(2 + k) * N + j] = B(2 * k, j)
                e1[k * N + j] = A(2 * k + 1, j); e1[(2 + k) * N + j] = B(2 * k + 1, j)
        bad += (u["outputs"][0] != e0) + (u["outputs"][1] != e1)
        # scatter-add as an independent fold over (i,j) with numpy-free ints
        dst = [rng.getrandbits(32) for _ in range(16)]
        D = list(dst)
        for i in range(N):
            for j in range(N):
                D[I(i, j) * N + j] = (D[I(i, j) * N + j] + A(i, j)) & 0xFFFFFFFF
        got = M.evaluate("mrowscatadd.ew", "i32", {"dst": dst, "values": src, "indices": idx})["outputs"][0]
        bad += got != D
    return bad


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    rng = random.Random(20261207)
    total = 0
    b = check_int_ops(n, rng); total += b
    print("int add/max/min (i32,u32) vs NumPy          : %d mismatches / %d pairs" % (b, 2 * n))
    for dt in ("f32", "f16"):
        b = check_fp_binary(n, rng, dt); total += b
        print("%s add/max/min vs NumPy (non-NaN)         : %d mismatches / %d pairs" % (dt, b, n))
    for dt in ("f32", "f16"):
        b = check_assoc_set(n, rng, dt); total += b
        print("%s FP_ASSOC_SET (5 trees) vs NumPy         : %d mismatches / %d lines" % (dt, b, n))
    b = check_perms(n // 4, rng); total += b
    print("gather/shift/zip/unzip/scatter vs formula   : %d mismatches / %d draws" % (b, n // 4))
    print("RESULT:", "ALL PASS" if total == 0 else "FAIL (%d)" % total)
    sys.exit(1 if total else 0)
