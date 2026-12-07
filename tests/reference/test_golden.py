"""Golden-sample unit tests for the independent R7 reference model.

Every expected value below is a hand-derived literal (the derivation is in
the comment next to it).  Nothing is taken from the Phase-2 JSON files, from
the Dialect, or from gem5.  Squares are written row-major as 4x4 grids.

Float bit patterns used (all standard, look them up in any IEEE table):
  f32 1.0 = 0x3F800000   f32 2.0 = 0x40000000   f32 4.0 = 0x40800000
  f32 0.5 = 0x3F000000   f32 8.0 = 0x41000000   f32 -1.0 = 0xBF800000
  f32 +Inf = 0x7F800000  f32 -Inf = 0xFF800000  f32 qNaN(canonical) = 0x7FC00000
  f16 1.0 = 0x3C00       f16 2.0 = 0x4000       f16 0.5 = 0x3800
  f16 qNaN(canonical) = 0x7E00                  f16 +Inf = 0x7C00
  bf16 1.0 = 0x3F80      bf16 2.0 = 0x4000      bf16 qNaN = 0x7FC0

Run:  python3 -m pytest tests/reference/test_golden.py -q
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "reference"))
import ame_fp as F          # noqa: E402
import ame_model as M       # noqa: E402


# --- helpers to build register images --------------------------------------

def w32(elems):
    """16 raw 32-bit elements -> 16 words."""
    return [int(x) & 0xffffffff for x in elems]


def w16(sq0, sq1):
    """Two packed 16-bit squares -> 16 words (low half = element 2k)."""
    return M.to_words("f16", [sq0, sq1])


def grid(rows):
    """4x4 literal grid -> flat 16."""
    out = []
    for r in rows:
        assert len(r) == 4
        out.extend(r)
    return out


def words_to_grid(dt, words, square=0):
    sq = M.from_words(dt, words)[square]
    return [sq[0:4], sq[4:8], sq[8:12], sq[12:16]]


IDENT = grid([[0, 1, 2, 3]] * 4)                  # identity index for COLUMN gather/scatter
IDENT_ROW = grid([[0] * 4, [1] * 4, [2] * 4, [3] * 4])   # identity index for ROW gather/scatter
REV = grid([[3, 2, 1, 0]] * 4)
DUP = grid([[1, 1, 1, 1]] * 4)                      # every index = 1
BIG = grid([[0x10, 0x21, 0x32, 0x43]] * 4)          # high bits ignored -> 0,1,2,3
NEG = grid([[0xFFFFFFFF, 0xFFFFFFFE, 0x100000001 & 0xFFFFFFFF, 0x7]] * 4)   # 0xFFFFFFFF -> 3, 0xFFFFFFFE -> 2, 0x1 -> 1, 0x7 -> 3

SRC = grid([[10, 11, 12, 13],
            [20, 21, 22, 23],
            [30, 31, 32, 33],
            [40, 41, 42, 43]])


# ===========================================================================
# Gather (Ztt §6.25 / §6.107)
# ===========================================================================

def test_gather_col_identity():
    r = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(IDENT)})
    # D[i,j] = A[i, idx[i,j]] = A[i,j]  -> src unchanged
    assert r["outputs"][0] == SRC


def test_gather_col_reverse():
    r = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(REV)})
    # each row reversed: D[0,:] = A[0,3],A[0,2],A[0,1],A[0,0] = 13,12,11,10
    assert r["outputs"][0] == grid([[13, 12, 11, 10], [23, 22, 21, 20], [33, 32, 31, 30], [43, 42, 41, 40]])


def test_gather_col_duplicate_index():
    r = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(DUP)})
    # every element = A[i,1] -> each row is its own column 1 repeated
    assert r["outputs"][0] == grid([[11] * 4, [21] * 4, [31] * 4, [41] * 4])


def test_gather_row_differs_from_col():
    # Row gather: D[i,j] = A[idx[i,j], j].  The identity index for ROW gather
    # is idx[i,j] = i (every element of row i selects row i), i.e. constant
    # down each column -- NOT the column-constant pattern used for col gather.
    IDENT_ROW = grid([[0] * 4, [1] * 4, [2] * 4, [3] * 4])
    r_row = M.evaluate("mrowgather.ew", "i32", {"src": w32(SRC), "indices": w32(IDENT_ROW)})
    assert r_row["outputs"][0] == SRC
    # With the COL-identity pattern (0,1,2,3 in every row) row gather picks
    # A[idx, j]: row 0 -> A[0,0], A[1,1], A[2,2], A[3,3] = 10,21,32,43
    r_diag = M.evaluate("mrowgather.ew", "i32", {"src": w32(SRC), "indices": w32(IDENT)})
    assert r_diag["outputs"][0] == grid([[10, 21, 32, 43]] * 4)
    # With an index that is 1 everywhere, ROW gather gives D[i,j] = A[1, j]
    # -> every row is A's row 1 = 20,21,22,23
    r_row_dup = M.evaluate("mrowgather.ew", "i32", {"src": w32(SRC), "indices": w32(DUP)})
    assert r_row_dup["outputs"][0] == grid([[20, 21, 22, 23]] * 4)
    # ... whereas COL gather with the same index gives each row's own column 1.
    r_col_dup = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(DUP)})
    assert r_col_dup["outputs"][0] == grid([[11] * 4, [21] * 4, [31] * 4, [41] * 4])
    assert r_col_dup["outputs"][0] != r_row_dup["outputs"][0]


def test_gather_index_high_bits_ignored_and_negative():
    # Ztt: low log2(N)=2 bits of the U32 value; -1 = 0xFFFFFFFF -> 3, 7 -> 3
    r = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(NEG)})
    assert r["outputs"][0] == grid([[13, 12, 11, 13], [23, 22, 21, 23], [33, 32, 31, 33], [43, 42, 41, 43]])
    r2 = M.evaluate("mcolgather.ew", "i32", {"src": w32(SRC), "indices": w32(BIG)})
    assert r2["outputs"][0] == SRC              # 0x10->0, 0x21->1, 0x32->2, 0x43->3


def test_gather_fp32_bit_preserving():
    # FP32 data: pure movement, bit patterns must be preserved (incl. -0, NaN payload)
    src = grid([[0x3F800000, 0x80000000, 0x7FC00001, 0xBF800000]] * 4)   # 1.0, -0, qNaN(payload), -1.0
    r = M.evaluate("mcolgather.ew", "f32", {"src": w32(src), "indices": w32(grid([[2, 1, 0, 3]] * 4))})
    assert r["outputs"][0] == grid([[0x7FC00001, 0x80000000, 0x3F800000, 0xBF800000]] * 4)


# ===========================================================================
# ID (Ztt §6.26 / §6.108)
# ===========================================================================

def test_id_col_and_row_differ():
    col = M.evaluate("mcolid.ew", "i32", {})["outputs"][0]
    row = M.evaluate("mrowid.ew", "i32", {})["outputs"][0]
    assert col == grid([[0, 1, 2, 3]] * 4)
    assert row == grid([[0] * 4, [1] * 4, [2] * 4, [3] * 4])
    assert col != row


# ===========================================================================
# Shift (Ztt §6.27 / §6.109): D[i,j] = (0<=j+c<N) ? A[i,j+c] : 0
# ===========================================================================

def test_shift_col_zero_is_identity():
    r = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=0)
    assert r["outputs"][0] == SRC


def test_shift_col_by_one():
    # c=+1: D[i,j] = A[i,j+1] (zeros enter on the right);  c=-1: A[i,j-1] (zeros on the left)
    rp = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=1)
    assert rp["outputs"][0] == grid([[11, 12, 13, 0], [21, 22, 23, 0], [31, 32, 33, 0], [41, 42, 43, 0]])
    rn = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=-1)
    assert rn["outputs"][0] == grid([[0, 10, 11, 12], [0, 20, 21, 22], [0, 30, 31, 32], [0, 40, 41, 42]])


def test_shift_col_full_out():
    # c = N and c = -N and beyond: everything is out -> all zero
    for c in (4, -4, 5, -100, 2**31 - 1, -(2**31)):
        r = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=c)
        assert r["outputs"][0] == [0] * 16, c


def test_shift_uses_low_32_bits_signed():
    # rs1 = 0x1_0000_0001 : low 32 bits = 1 -> c = 1 (same as shift=1)
    r = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=0x100000001)
    assert r["outputs"][0] == M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=1)["outputs"][0]
    # rs1 = 0xFFFF_FFFF as a 64-bit = 4294967295 -> low 32 bits = -1 -> c = -1
    r2 = M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=0xFFFFFFFF)
    assert r2["outputs"][0] == M.evaluate("mcolshift.ew.x", "i32", {"src": w32(SRC)}, shift=-1)["outputs"][0]


def test_shift_row_direction():
    rp = M.evaluate("mrowshift.ew.x", "i32", {"src": w32(SRC)}, shift=1)
    # D[i,j] = A[i+1,j] : rows 1..3 of A move up, the last row is zero
    assert rp["outputs"][0] == grid([[20, 21, 22, 23], [30, 31, 32, 33], [40, 41, 42, 43], [0] * 4])
    rn = M.evaluate("mrowshift.ew.x", "i32", {"src": w32(SRC)}, shift=-1)
    assert rn["outputs"][0] == grid([[0] * 4, [10, 11, 12, 13], [20, 21, 22, 23], [30, 31, 32, 33]])


def test_shift_fp32_fill_is_plus_zero_bits_preserved():
    src = grid([[0x3F800000, 0xBF800000, 0x80000000, 0x7F800000]] * 4)   # 1, -1, -0, +Inf
    r = M.evaluate("mcolshift.ew.x", "f32", {"src": w32(src)}, shift=1)
    assert r["outputs"][0] == grid([[0xBF800000, 0x80000000, 0x7F800000, 0]] * 4)


# ===========================================================================
# Zip / Unzip (Ztt §6.28 / §6.29 / §6.110 / §6.111), bit-for-bit
# ===========================================================================

A = grid([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]])
B = grid([[101, 102, 103, 104], [105, 106, 107, 108], [109, 110, 111, 112], [113, 114, 115, 116]])


def test_zip_col():
    # ms1[i,2j] = A[i,j]; ms1[i,2j+1] = B[i,j]          (j = 0,1)
    # ms2[i,2j] = A[i,2+j]; ms2[i,2j+1] = B[i,2+j]
    r = M.evaluate("mcolzip.ew", "i32", {"dst0": w32(A), "dst1": w32(B)})
    assert r["outputs"][0] == grid([[1, 101, 2, 102], [5, 105, 6, 106], [9, 109, 10, 110], [13, 113, 14, 114]])
    assert r["outputs"][1] == grid([[3, 103, 4, 104], [7, 107, 8, 108], [11, 111, 12, 112], [15, 115, 16, 116]])


def test_unzip_col():
    r = M.evaluate("mcolunzip.ew", "i32", {"dst0": w32(A), "dst1": w32(B)})
    # ms1[i,j] = A[i,2j]; ms1[i,2+j] = B[i,2j]
    assert r["outputs"][0] == grid([[1, 3, 101, 103], [5, 7, 105, 107], [9, 11, 109, 111], [13, 15, 113, 115]])
    # ms2[i,j] = A[i,2j+1]; ms2[i,2+j] = B[i,2j+1]
    assert r["outputs"][1] == grid([[2, 4, 102, 104], [6, 8, 106, 108], [10, 12, 110, 112], [14, 16, 114, 116]])


def test_zip_row():
    r = M.evaluate("mrowzip.ew", "i32", {"dst0": w32(A), "dst1": w32(B)})
    # ms1[2k,j] = A[k,j]; ms1[2k+1,j] = B[k,j]
    assert r["outputs"][0] == grid([[1, 2, 3, 4], [101, 102, 103, 104], [5, 6, 7, 8], [105, 106, 107, 108]])
    assert r["outputs"][1] == grid([[9, 10, 11, 12], [109, 110, 111, 112], [13, 14, 15, 16], [113, 114, 115, 116]])


def test_unzip_row():
    r = M.evaluate("mrowunzip.ew", "i32", {"dst0": w32(A), "dst1": w32(B)})
    # ms1[k,:] = A[2k,:]; ms1[k+2,:] = B[2k,:]  ->  A0, A2, B0, B2
    assert r["outputs"][0] == grid([[1, 2, 3, 4], [9, 10, 11, 12], [101, 102, 103, 104], [109, 110, 111, 112]])
    # ms2[k,:] = A[2k+1,:]; ms2[k+2,:] = B[2k+1,:]  ->  A1, A3, B1, B3
    assert r["outputs"][1] == grid([[5, 6, 7, 8], [13, 14, 15, 16], [105, 106, 107, 108], [113, 114, 115, 116]])


@pytest.mark.parametrize("dt", ["i32", "u32", "f32"])
def test_zip_unzip_roundtrip_col_row(dt):
    for op, inv in (("mcolzip.ew", "mcolunzip.ew"), ("mrowzip.ew", "mrowunzip.ew"),
                    ("mcolunzip.ew", "mcolzip.ew"), ("mrowunzip.ew", "mrowzip.ew")):
        r = M.evaluate(op, dt, {"dst0": w32(A), "dst1": w32(B)}, chain=inv)
        # chained: outputs = [op.dst0, op.dst1, inv.dst0, inv.dst1]; the inverse restores A, B
        assert r["outputs"][2] == A and r["outputs"][3] == B, (op, inv)


def test_zip_fp32_bit_for_bit():
    a = grid([[0x3F800000, 0x80000000, 0x7FC00001, 0x7F800000]] * 4)    # 1.0, -0, qNaN(payload 1), +Inf
    b = grid([[0xBF800000, 0x00000000, 0x7FA00000, 0xFF800000]] * 4)    # -1.0, +0, sNaN, -Inf
    r = M.evaluate("mcolzip.ew", "f32", {"dst0": w32(a), "dst1": w32(b)})
    # NaN payloads, sNaN, signed zeros all preserved exactly
    assert r["outputs"][0] == grid([[0x3F800000, 0xBF800000, 0x80000000, 0x00000000]] * 4)
    assert r["outputs"][1] == grid([[0x7FC00001, 0x7FA00000, 0x7F800000, 0xFF800000]] * 4)


# ===========================================================================
# Reduction - integer (Ztt §6.100-6.105)
# ===========================================================================

def test_reduceadd_int_col_row():
    src = grid([[1, 2, 3, 4], [10, 20, 30, 40], [100, 200, 300, 400], [-5, -6, -7, -8]])  # i32
    rc = M.evaluate("mreduceadd.col", "i32", {"src": w32(src)})
    # column sums: 1+10+100-5=106, 2+20+200-6=216, 3+30+300-7=326, 4+40+400-8=436 ; broadcast to every row
    assert rc["outputs"][0] == grid([[106, 216, 326, 436]] * 4)
    rr = M.evaluate("mreduceadd.row", "i32", {"src": w32(src)})
    # row sums: 10, 100, 1000, -26 ; broadcast along each row
    assert rr["outputs"][0] == grid([[10] * 4, [100] * 4, [1000] * 4, [(-26) & 0xFFFFFFFF] * 4])


def test_reduceadd_int_wrap():
    src = grid([[0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, 1]] * 4)
    r = M.evaluate("mreduceadd.col", "i32", {"src": w32(src)})
    # 4 * 0x7FFFFFFF = 0x1FFFFFFFC -> wraps to 0xFFFFFFFC
    # 4 * 0x80000000 = 0x200000000 -> 0 ; 4 * 0xFFFFFFFF -> 0xFFFFFFFC ; 4 * 1 = 4
    assert r["outputs"][0] == grid([[0xFFFFFFFC, 0, 0xFFFFFFFC, 4]] * 4)


def test_reducemax_min_int_signed_unsigned():
    src = grid([[-1, 5, 0x80000000, 7], [1, -5, 0x7FFFFFFF, -7], [3, 2, 1, 0], [-3, -2, -1, -1]] )
    r = M.evaluate("mreducemax.col", "i32", {"src": w32(src)})["outputs"][0]
    # col0 max(-1,1,3,-3)=3 ; col1 max(5,-5,2,-2)=5 ; col2 max(INT_MIN,INT_MAX,1,0)=INT_MAX ; col3 max(7,-7,0,-1)=7
    assert r == grid([[3, 5, 0x7FFFFFFF, 7]] * 4)
    r = M.evaluate("mreducemin.col", "i32", {"src": w32(src)})["outputs"][0]
    assert r == grid([[0xFFFFFFFD, 0xFFFFFFFB, 0x80000000, 0xFFFFFFF9]] * 4)   # -3, -5, INT_MIN, -7
    r = M.evaluate("mreducemax.col", "u32", {"src": w32(src)})["outputs"][0]
    # unsigned: col0 max(0xFFFFFFFF,1,3,0xFFFFFFFD) = 0xFFFFFFFF ; col2 max = 0x80000000
    # u32: col0 max(0xFFFFFFFF,1,3,0xFFFFFFFD)=0xFFFFFFFF ; col1 max(5,0xFFFFFFFB,2,0xFFFFFFFE)=0xFFFFFFFE ;
    #      col2 max(0x80000000,0x7FFFFFFF,1,0xFFFFFFFF)=0xFFFFFFFF ; col3 max(7,0xFFFFFFF9,0,0xFFFFFFFF)=0xFFFFFFFF
    assert r == grid([[0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFF]] * 4)
    r = M.evaluate("mreducemin.row", "u32", {"src": w32(src)})["outputs"][0]
    # row0 min(0xFFFFFFFF,5,0x80000000,7)=5 ; row1 min(1,..)=1 ; row2 min=0 ; row3 min(0xFFFFFFFD,..,0xFFFFFFFF)=0xFFFFFFFD
    assert r == grid([[5] * 4, [1] * 4, [0] * 4, [0xFFFFFFFD] * 4])


def test_reducemax_row_direction():
    src = grid([[1, 9, 2, 8], [3, 7, 4, 6], [5, 5, 5, 5], [0, 0, 0, 0]])
    r = M.evaluate("mreducemax.row", "i32", {"src": w32(src)})["outputs"][0]
    assert r == grid([[9] * 4, [7] * 4, [5] * 4, [0] * 4])
    r = M.evaluate("mreducemax.col", "i32", {"src": w32(src)})["outputs"][0]
    assert r == grid([[5, 9, 5, 8]] * 4)


# ===========================================================================
# Reduction - FP32 (Ztt §6.100-6.105 + §6.2.3)
# ===========================================================================

def f32(x):
    """Encode a Python float as f32 bits (host, exact for the small values used)."""
    import struct
    return struct.unpack("<I", struct.pack("<f", x))[0]


def test_reduceadd_fp32_exact_and_assoc_set():
    # [1e8, 1e8, 1e8, -1e8]: left-associated gives 2e8 (1e8+1e8=2e8; +1e8=3e8; -1e8=2e8)
    # all 5 trees give the same here, so a single value is expected: 2e8 = 0x4D2F1A00 (verified below)
    # Row reduction: each line is one row.  Row 0 = [1e8, 1, 1, -1]:
    # 1e8 + 1 = 1e8 in f32 (1 is below half an ulp of 1e8), so every tree
    # gives 1e8 and the association set collapses to a single value.
    src = grid([[f32(1e8), f32(1.0), f32(1.0), f32(-1.0)],
                [f32(0.5), f32(1.0), f32(2.0), f32(4.0)],       # exactly 7.5 in every tree
                [f32(-1.0), f32(-2.0), f32(-4.0), f32(-8.0)],   # exactly -15
                [f32(1.0), f32(2.0), f32(4.0), f32(8.0)]])      # exactly 15
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    # lines[sq][line] = list of acceptable patterns; here one per line
    assert r["lines"] == [[ [f32(1e8)], [f32(7.5)], [f32(-15.0)], [f32(15.0)] ]]
    assert r["outputs"][0] == grid([[f32(1e8)] * 4, [f32(7.5)] * 4, [f32(-15.0)] * 4, [f32(15.0)] * 4])
    # Association-dependent: a = 1e8, b = 1.0, c = -1e8, d = 1.0
    #   ((a+b)+c)+d : (1e8+1)=1e8 ; 1e8-1e8 = 0 ; 0+1 = 1      -> 1.0
    #   (a+b)+(c+d) : 1e8 + (-1e8+1 = -1e8) = 0                 -> 0.0
    #   a+((b+c)+d) : b+c = -1e8 (1 lost) ; +d = -1e8 ; a-1e8 = 0 -> 0.0
    #   (a+(b+c))+d : (a + (-1e8)) = 0 ; +1 = 1                 -> 1.0
    #   a+(b+(c+d)) : c+d = -1e8 ; b-1e8 = -1e8 ; a-1e8 = 0      -> 0.0
    src2 = grid([[f32(1e8), f32(1.0), f32(-1e8), f32(1.0)],
                 [f32(1e8), f32(1.0), f32(-1e8), f32(1.0)],
                 [f32(1e8), f32(1.0), f32(-1e8), f32(1.0)],
                 [f32(1e8), f32(1.0), f32(-1e8), f32(1.0)]])
    r2 = M.evaluate("mreduceadd.row", "f32", {"src": w32(src2)})
    set0 = r2["lines"][0][0]
    assert set0 == sorted([f32(0.0), f32(1.0)])                   # two distinct results allowed
    assert len(set0) == 2
    # the same line reduced by max / min is association-free
    assert M.evaluate("mreducemax.row", "f32", {"src": w32(src2)})["outputs"][0] == grid([[f32(1e8)] * 4] * 4)
    assert M.evaluate("mreducemin.row", "f32", {"src": w32(src2)})["outputs"][0] == grid([[f32(-1e8)] * 4] * 4)


def test_reduceadd_fp32_no_semantic_zero_term():
    # Ztt §6.100: "No semantic-zero term is introduced".
    # [-0, -0, -0, -0] -> (-0)+(-0) = -0 in every tree -> result -0 (NOT +0)
    src = grid([[0x80000000] * 4] * 4)
    r = M.evaluate("mreduceadd.col", "f32", {"src": w32(src)})
    assert r["lines"] == [[[0x80000000]] * 4]                     # every line: a single -0
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    assert r["outputs"][0] == [0x80000000] * 16
    # a -0 is absorbed unless every term is -0: mixed lines give +0
    src = grid([[0x00000000, 0x00000000, 0x80000000, 0x00000000],
                [0x80000000, 0x80000000, 0x80000000, 0x00000000],
                [0x80000000, 0x80000000, 0x80000000, 0x80000000],
                [0x00000000, 0x00000000, 0x00000000, 0x00000000]])
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    assert r["lines"] == [[ [0], [0], [0x80000000], [0] ]]


def test_reduceadd_fp32_nan_inf():
    src = grid([[0x7FC00000, f32(1.0), f32(1.0), f32(1.0)],        # qNaN anywhere -> canonical qNaN
                [0x7FA00000, f32(1.0), f32(1.0), f32(1.0)],        # sNaN -> canonical qNaN (not the payload)
                [0x7F800000, 0xFF800000, f32(1.0), f32(1.0)],      # Inf + (-Inf) -> qNaN in every tree
                [0x7F800000, f32(1.0), f32(2.0), f32(3.0)]])       # Inf + finite -> Inf
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    assert r["lines"] == [[ [0x7FC00000], [0x7FC00000], [0x7FC00000], [0x7F800000] ]]
    # -Inf + finite -> -Inf ; Inf + Inf -> Inf
    src = grid([[0xFF800000, f32(1.0), f32(2.0), f32(3.0)], [0x7F800000, 0x7F800000, f32(1.0), f32(1.0)]])
    src = grid([[0xFF800000, f32(1.0), f32(2.0), f32(3.0)], [0x7F800000, 0x7F800000, f32(1.0), f32(1.0)],
                [0x7F800000, 0x7F800000, 0x7F800000, 0x7F800000], [0xFF800000, 0xFF800000, 0xFF800000, 0xFF800000]])
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    assert r["lines"] == [[ [0xFF800000], [0x7F800000], [0x7F800000], [0xFF800000] ]]


def test_reducemax_fp32_rules():
    # NaN -> canonical qNaN (even if the other values are larger)
    src = grid([[0x7F800000, 0x7FC00000, f32(1.0), f32(2.0)],
                [f32(1.0), f32(1.0), f32(1.0), f32(1.0)],
                [f32(2.0), f32(2.0), f32(2.0), f32(2.0)],
                [f32(3.0), f32(3.0), f32(3.0), f32(3.0)]])
    r = M.evaluate("mreducemax.col", "f32", {"src": w32(src)})
    # col0 = [Inf,1,2,3] -> Inf ; col1 has a NaN -> qNaN ; col2 = [1,1,2,3] -> 3 ; col3 -> 3
    assert r["outputs"][0] == grid([[0x7F800000, 0x7FC00000, f32(3.0), f32(3.0)]] * 4)
    # a NaN anywhere in a line forces that line to qNaN even next to +Inf
    src = grid([[0x7FC00000, 0x7F800000, f32(5.0), f32(5.0)], [f32(1.0)] * 4, [f32(1.0)] * 4, [f32(1.0)] * 4])
    r = M.evaluate("mreduceadd.col", "f32", {"src": w32(src)})
    assert r["lines"] == [[ [0x7FC00000], [0x7F800000], [f32(8.0)], [f32(8.0)]]]   # NaN col -> qNaN; Inf col -> Inf; 5+1+1+1 = 8
    # -0/+0 tie -> +0 for max ; -> -0 for min.  Each ROW is [-0,+0,-0,+0] so
    # each row line (row reduction) contains both zero signs.
    src = grid([[0x80000000, 0x00000000, 0x80000000, 0x00000000]] * 4)
    assert M.evaluate("mreducemax.row", "f32", {"src": w32(src)})["outputs"][0] == grid([[0] * 4] * 4)
    assert M.evaluate("mreducemin.row", "f32", {"src": w32(src)})["outputs"][0] == grid([[0x80000000] * 4] * 4)
    # all -0 down a column stays -0 for max (no +0 to tie with) -- the spec
    # rule is about a -0/+0 tie, not "max always returns +0"
    assert M.evaluate("mreducemax.col", "f32", {"src": w32(src)})["outputs"][0] == grid([[0x80000000, 0] * 2] * 4)
    # selects one input exactly (bit pattern of the selected input is returned):
    # rows [1,3,2,3] -> columns are constant -> col max = 1, 3, 2, 3
    src = grid([[f32(1.0), f32(3.0), f32(2.0), f32(3.0)]] * 4)
    assert M.evaluate("mreducemax.col", "f32", {"src": w32(src)})["outputs"][0] == grid([[f32(1.0), f32(3.0), f32(2.0), f32(3.0)]] * 4)
    src = grid([[f32(1.0), f32(3.0), f32(2.0), f32(3.0)], [f32(9.0), f32(-9.0), f32(2.5), f32(3.0)]])
    src = grid([[f32(1.0), f32(3.0), f32(2.0), f32(3.0)], [f32(9.0), f32(-9.0), f32(2.5), f32(3.0)],
                [f32(1.0), f32(3.0), f32(2.0), f32(3.0)], [f32(1.0), f32(3.0), f32(2.0), f32(3.0)]])
    r = M.evaluate("mreducemax.row", "f32", {"src": w32(src)})["outputs"][0]
    assert r == grid([[f32(3.0)] * 4, [f32(9.0)] * 4, [f32(3.0)] * 4, [f32(3.0)] * 4])


def test_reduceadd_fp32_overflow_to_inf():
    src = grid([[0x7F7FFFFF, 0x7F7FFFFF, 0x7F7FFFFF, 0x7F7FFFFF],        # 4 x max normal -> +Inf
                [0xFF7FFFFF, 0xFF7FFFFF, 0xFF7FFFFF, 0xFF7FFFFF],        # 4 x -max normal -> -Inf
                [0x7F7FFFFF, 0x7F7FFFFF, 0x80000000, 0x00000000],        # max + max = Inf -> +Inf
                [0x7F7FFFFF, 0x3F800000, 0x3F800000, 0xBF800000]])       # max + 1 + 1 - 1 = max (every tree)
    r = M.evaluate("mreduceadd.row", "f32", {"src": w32(src)})
    assert r["lines"] == [[ [0x7F800000], [0xFF800000], [0x7F800000], [0x7F7FFFFF] ]]


def test_reduceadd_packed_f16_two_independent_squares():
    # f16 packed: register = sq0 (elements 0..15) | sq1 (elements 16..31); each reduced alone
    sq0 = grid([[0x3C00, 0x3C00, 0x4000, 0x4000]] * 4)        # 1,1,2,2 per row -> col sums 4,4,8,8
    sq1 = grid([[0x4000, 0x0000, 0x3C00, 0xBC00]] * 4)        # 2,0,1,-1 per row -> col sums 8,0,4,-4
    words = M.to_words("f16", [sq0, sq1])
    r = M.evaluate("mreduceadd.col", "f16", {"src": words})
    out = r["outputs"][0]                                       # 32 elements
    # f16: 4.0 = 0x4400, 8.0 = 0x4800, 1.0 = 0x3C00, -1.0 = 0xBC00
    assert out[0:16] == grid([[0x4400, 0x4400, 0x4800, 0x4800]] * 4)    # 4,4,8,8
    assert out[16:32] == grid([[0x4800, 0x0000, 0x4400, 0xC400]] * 4)    # 8,0,4,-4
    assert len(out) == 32


# ===========================================================================
# Scatter (Ztt §6.113-6.116)
# ===========================================================================

def test_scatter_add_row_basic_and_duplicate():
    dst = grid([[100, 200, 300, 400]] * 4)
    val = grid([[1, 2, 3, 4], [10, 20, 30, 40], [100, 200, 300, 400], [1000, 2000, 3000, 4000]])
    # row scatter: D[idx[i,j], j] += val[i,j]; the identity index for ROW
    # scatter is idx[i,j] = i (constant down each column)
    r = M.evaluate("mrowscatadd.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(IDENT_ROW)})
    assert r["outputs"][0] == grid([[101, 202, 303, 404], [110, 220, 330, 440], [200, 400, 600, 800], [1100, 2200, 3300, 4400]])
    # with the COL-identity pattern (0,1,2,3 in each row) only the diagonal
    # receives: D[j,j] += val[i,j] summed over i -> [j,j] += sum_i val[i,j]
    r_diag = M.evaluate("mrowscatadd.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(IDENT)})
    # D[j,j] = dst[j,j] + sum_i val[i,j] : 100+1111, 200+2222, 300+3333, 400+4444
    assert r_diag["outputs"][0] == grid([[1211, 200, 300, 400], [100, 2422, 300, 400], [100, 200, 3633, 400], [100, 200, 300, 4844]])
    # duplicate index: all rows go to row 1 -> row1 col0 = 100 + 1 + 10 + 100 + 1000 = 1211, etc.
    idx = grid([[1] * 4] * 4)
    r = M.evaluate("mrowscatadd.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(idx)})
    # row 1 (dst 100,200,300,400) accumulates every value: col j gets sum_i val[i][j]
    assert r["outputs"][0] == grid([[100, 200, 300, 400], [1211, 2422, 3633, 4844], [100, 200, 300, 400], [100, 200, 300, 400]])


def test_scatter_add_col_direction():
    dst = grid([[100, 200, 300, 400]] * 4)
    val = grid([[1, 2, 3, 4], [10, 20, 30, 40], [100, 200, 300, 400], [1000, 2000, 3000, 4000]])
    # col scatter identity: D[i, idx] += val[i,j]  -> each element gets its own val
    r = M.evaluate("mcolscatadd.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(IDENT)})
    assert r["outputs"][0] == grid([[101, 202, 303, 404], [110, 220, 330, 440], [200, 400, 600, 800], [1100, 2200, 3300, 4400]])
    # col scatter, all to column 2: D[i,2] += sum_j val[i,j]
    idx = grid([[2] * 4] * 4)
    r = M.evaluate("mcolscatadd.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(idx)})
    # D[i,2] = 300 + sum_j val[i,j] : row0 +10 -> 310 ; row1 +100 -> 400 ; row2 +1000 -> 1300 ; row3 +10000 -> 10300
    assert r["outputs"][0] == grid([[100, 200, 310, 400], [100, 200, 400, 400], [100, 200, 1300, 400], [100, 200, 10300, 400]])


def test_scatter_max_row_and_col():
    dst = grid([[5, 5, 5, 5]] * 4)
    val = grid([[1, 9, 2, 8], [3, 7, 4, 6], [5, 5, 5, 5], [0, 0, 0, 0]])
    # row scatter, identity index for rows (idx[i,j] = i): D[i,j] = max(5, val[i,j])
    r = M.evaluate("mrowscatmax.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(IDENT_ROW)})
    assert r["outputs"][0] == grid([[5, 9, 5, 8], [5, 7, 5, 6], [5, 5, 5, 5], [5, 5, 5, 5]])
    idx = grid([[2] * 4] * 4)
    r = M.evaluate("mrowscatmax.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(idx)})
    # row 2 receives max over all val: 9,9,9,9 ... per column j: col0 max(5,1,3,5,0)=5 col1 9 col2 5 col3 8
    assert r["outputs"][0] == grid([[5] * 4, [5] * 4, [5, 9, 5, 8], [5] * 4])
    r = M.evaluate("mcolscatmax.ew", "i32", {"dst": w32(dst), "values": w32(val), "indices": w32(idx)})
    # every row's column 2 = max(5, row's vals)
    assert r["outputs"][0] == grid([[5, 5, 9, 5], [5, 5, 7, 5], [5, 5, 5, 5], [5, 5, 5, 5]])


def test_scatter_add_fp32_staged_rounding():
    # Ztt §6.113: each addition is performed in Md[md] and rounded; a later
    # contribution adds to the staged result.  2^24 + 1 + 1 + 1: f32 cannot
    # represent 2^24 + 1, so every step rounds back to 2^24 -> result 2^24.
    dst = grid([[f32(2.0 ** 24), 0, 0, 0]] * 4)
    val = grid([[f32(1.0), 0, 0, 0]] * 4)
    idx = grid([[0, 1, 2, 3]] * 4)                       # all col-0 contributions go to column 0
    idx = grid([[0, 0, 0, 0]] * 4)                       # (everything to [i,0]... use col scatter)
    # col scatter: D[i, idx[i,j]] += val[i,j] ; with idx all 0 and val col 0 = 1 others 0:
    r = M.evaluate("mcolscatadd.ew", "f32", {"dst": w32(dst), "values": w32(val), "indices": w32(grid([[0, 1, 2, 3]] * 4))})
    # D[i,0] = ((2^24 + 1) + 0) + 0 + 0 = 2^24  (the +1 is lost)
    assert r["outputs"][0] == grid([[f32(2.0 ** 24), 0, 0, 0]] * 4)
    # A single-tree reduce of the same four values would give 2^24 + 1?  No: (2^24+1) rounds to 2^24 too.
    # Use a reduce on [2^24,1,1,1] to show the difference from a "true sum" 2^24+3 -> f32(2^24+3) = 2^24+4 (tie-even)... handled by assoc-set in compare.


def test_scatter_max_fp32_nan_and_signed_zero():
    dst = grid([[0x80000000, 0x3F800000, 0, 0]] * 4)         # -0, 1.0, 0, 0
    val = grid([[0x00000000, 0x7FC00000, 0, 0]] * 4)         # +0, qNaN, 0, 0
    r = M.evaluate("mcolscatmax.ew", "f32", {"dst": w32(dst), "values": w32(val), "indices": w32(IDENT)})
    # D[i,0] = max(-0, +0) = +0 ; D[i,1] = max(1.0, qNaN) = qNaN
    assert r["outputs"][0] == grid([[0, 0x7FC00000, 0, 0]] * 4)


def test_scatter_fp32_duplicate_index_order_defined():
    # Row scatter, all to row 0, values 2^24, 1, 1: ((0 + 2^24) + 1) + 1 = 2^24 (both +1 lost)
    dst = [0] * 16
    val = grid([[f32(2.0 ** 24), 0, 0, 0]] + [[f32(1.0), 0, 0, 0]] * 3)
    idx = grid([[0] * 4] * 4)
    r = M.evaluate("mrowscatadd.ew", "f32", {"dst": w32(dst), "values": w32(val), "indices": w32(idx)})
    assert r["outputs"][0][0] == f32(2.0 ** 24)


# ===========================================================================
# Raw bit-pattern preservation across dtypes (i32 / u32 / f32 / packed f16)
# ===========================================================================

def test_packed_f16_register_layout():
    sq0 = grid([[0x0001, 0x8001, 0x7C00, 0xFC00]] * 4)       # min sub, -min sub, +Inf, -Inf
    sq1 = grid([[0x3C00, 0xBC00, 0x7E00, 0x7DFF]] * 4)       # 1, -1, qNaN, sNaN
    words = M.to_words("f16", [sq0, sq1])
    assert words[0] == 0x80010001                            # element0 low, element1 high
    assert words[1] == 0xFC007C00
    back = M.from_words("f16", words)
    assert back == [sq0, sq1]


def test_gather_fp16_packed_square1_observed():
    # Packed gather is SPEC_UNSUPPORTED; the model is only used for LEGAL
    # tuples, so this test checks the decode path via a reduction instead:
    sq1 = grid([[0x3C00, 0x4000, 0x4000, 0x3C00]] * 4)       # 1,2,2,1 -> col sums 4,8,8,4
    words = M.to_words("f16", [grid([[0] * 4] * 4), sq1])
    r = M.evaluate("mreduceadd.col", "f16", {"src": words})
    assert r["outputs"][0][16:32] == grid([[0x4400, 0x4800, 0x4800, 0x4400]] * 4)


def test_bf16_packed_reduce():
    # bf16: 1.0 = 0x3F80, 2.0 = 0x4000, col sums 4 = 0x4080
    sq0 = grid([[0x3F80, 0x4000, 0x4000, 0x3F80]] * 4)       # 1,2,2,1 -> 4,8,8,4
    words = M.to_words("bf16", [sq0, grid([[0x3F80] * 4] * 4)])
    r = M.evaluate("mreduceadd.col", "bf16", {"src": words})
    assert r["outputs"][0][0:16] == grid([[0x4080, 0x4100, 0x4100, 0x4080]] * 4)
    assert r["outputs"][0][16:32] == grid([[0x4080] * 4] * 4)  # 1*4 = 4


def test_u32_shift_fill_zero_and_wrap():
    src = grid([[0xFFFFFFFF, 0x00000001, 0x80000000, 0x7FFFFFFF]] * 4)
    r = M.evaluate("mcolshift.ew.x", "u32", {"src": w32(src)}, shift=2)
    assert r["outputs"][0] == grid([[0x80000000, 0x7FFFFFFF, 0, 0]] * 4)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
