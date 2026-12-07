"""Independent reference model for the 20 R7 (Ztt v0.6) instructions.

Every operation below is a direct transcription of the *Operation* section of
the Ztt v0.6 specification (section numbers cited per function).  The model
works on raw element bit patterns of the destination datatype and never
converts between floating-point formats on its own initiative.

Representation
--------------
A logical N x N square (N = 4, AME_NELEM = 16) is a flat list of 16 raw
element patterns in row-major order: index = i * N + j.

``from_words(dt, words)`` decodes the 16 32-bit words of one M register as the
Ztt §2.3 / §2.5 memory image: elements are packed back-to-back little-endian
(low half of a word first); for a packed datatype (f16/bf16 with unit 32) the
register holds two logical squares, square 0 = elements 0..15, square 1 =
elements 16..31 ("Packed squares occur in ascending slot order").

Shift offset (Ztt §6.27): c = the low 32 bits of rs1 read as a two's
complement integer.  Index (Ztt §6.25): the low 32 raw bits of the index
element as U32, then the low log2(N) bits.

Nothing here imports or mirrors Dialect / LLVM / gem5 code.
"""

import ame_fp as F

N = 4                      # sqrt(AME_NELEM) on this profile
ELEMENT_DTYPES = ("i32", "u32", "f32", "f16", "bf16")
PACK_FACTOR = {"i32": 1, "u32": 1, "f32": 1, "f16": 2, "bf16": 2}   # unit = 32 bits
ELEM_BITS = {"i32": 32, "u32": 32, "f32": 32, "f16": 16, "bf16": 16}

INSTRUCTIONS = (
    "mcolgather.ew", "mrowgather.ew", "mcolid.ew", "mrowid.ew",
    "mcolshift.ew.x", "mrowshift.ew.x",
    "mcolzip.ew", "mcolunzip.ew", "mrowzip.ew", "mrowunzip.ew",
    "mreduceadd.col", "mreduceadd.row", "mreducemax.col", "mreducemax.row",
    "mreducemin.col", "mreducemin.row",
    "mrowscatadd.ew", "mcolscatadd.ew", "mrowscatmax.ew", "mcolscatmax.ew",
)
SPEC_SECTION = {
    "mcolgather.ew": "Ztt v0.6 §6.25 (p.63)", "mrowgather.ew": "Ztt v0.6 §6.107 (p.145)",
    "mcolid.ew": "Ztt v0.6 §6.26 (p.64)", "mrowid.ew": "Ztt v0.6 §6.108 (p.146)",
    "mcolshift.ew.x": "Ztt v0.6 §6.27 (p.65)", "mrowshift.ew.x": "Ztt v0.6 §6.109 (p.147)",
    "mcolzip.ew": "Ztt v0.6 §6.29 (p.67)", "mcolunzip.ew": "Ztt v0.6 §6.28 (p.66)",
    "mrowzip.ew": "Ztt v0.6 §6.111 (p.149)", "mrowunzip.ew": "Ztt v0.6 §6.110 (p.148)",
    "mreduceadd.col": "Ztt v0.6 §6.100 (p.138)", "mreduceadd.row": "Ztt v0.6 §6.101 (p.139)",
    "mreducemax.col": "Ztt v0.6 §6.102 (p.140)", "mreducemax.row": "Ztt v0.6 §6.103 (p.141)",
    "mreducemin.col": "Ztt v0.6 §6.104 (p.142)", "mreducemin.row": "Ztt v0.6 §6.105 (p.143)",
    "mrowscatadd.ew": "Ztt v0.6 §6.113 (p.151)", "mcolscatadd.ew": "Ztt v0.6 §6.114 (p.152)",
    "mrowscatmax.ew": "Ztt v0.6 §6.115 (p.153)", "mcolscatmax.ew": "Ztt v0.6 §6.116 (p.154)",
}


# ---------------------------------------------------------------------------
# Register image <-> logical squares
# ---------------------------------------------------------------------------

def mask(dt):
    return (1 << ELEM_BITS[dt]) - 1


def unpack_elements(dt, words):
    """Raw element patterns of one M register, low element first."""
    b = ELEM_BITS[dt]
    out = []
    for w in words:
        w &= 0xffffffff
        for k in range(32 // b):
            out.append((w >> (b * k)) & ((1 << b) - 1))
    return out


def pack_elements(dt, elems):
    b = ELEM_BITS[dt]
    per = 32 // b
    out = []
    for k in range(0, len(elems), per):
        w = 0
        for t in range(per):
            w |= (elems[k + t] & ((1 << b) - 1)) << (b * t)
        out.append(w & 0xffffffff)
    return out


def from_words(dt, words):
    """One M register (16 words) -> list of logical squares, each 16 elements."""
    if len(words) != 16:
        raise ValueError("a register is 16 words, got %d" % len(words))
    e = unpack_elements(dt, words)
    return [e[s * 16:(s + 1) * 16] for s in range(PACK_FACTOR[dt])]


def to_words(dt, squares):
    """Logical squares -> the 16 words of the M register that holds them."""
    flat = [x for sq in squares for x in sq]
    if len(flat) != 16 * PACK_FACTOR[dt]:
        raise ValueError("expected %d elements, got %d" % (16 * PACK_FACTOR[dt], len(flat)))
    return pack_elements(dt, flat)


INDEX_BITS = {"i32": 32, "u32": 32, "i16": 16, "u8": 8}


def pack_index_square(idt, words):
    """Index register -> 16 index-element raw patterns (low element first)."""
    bits = INDEX_BITS[idt]
    out = []
    for w in words:
        w &= 0xffffffff
        for k in range(32 // bits):
            out.append((w >> (bits * k)) & ((1 << bits) - 1))
    if len(out) != 16:
        raise ValueError("index register must hold 16 elements, got %d" % len(out))
    return out


def effective_index(raw, index_dtype):
    """Ztt §6.25: the low 32 raw bits of the element form a U32 (an element
    narrower than 32 bits is zero-extended); the effective index is the low
    log2(N) bits of that U32.  The mod-N truncation makes the result the same
    for every integer index width, which is why the dtype is not needed for
    the value -- it is kept in the signature to document the rule."""
    return raw & (N - 1)


def shift_offset(rs1):
    """Ztt §6.27: the low 32 bits of rs1 as a signed two's complement int."""
    return F.to_signed(rs1)


def semantic_zero(dt):
    """zero(Md[md]): all-zero bits (+0 for FP)."""
    return 0


# ---------------------------------------------------------------------------
# Gather / ID / Shift   (pure data movement: bit-preserving)
# ---------------------------------------------------------------------------

def gather_col(dst_sq, src_sq, idx_elems):
    """Ztt §6.25  D[i,j] = A[i, idx[i,j]]  (idx selects a column in row i)."""
    D = [0] * 16
    for i in range(N):
        for j in range(N):
            D[i * N + j] = src_sq[i * N + effective_index(idx_elems[i * N + j], None)]
    return D


def gather_row(dst_sq, src_sq, idx_elems):
    """Ztt §6.107  D[i,j] = A[idx[i,j], j]  (idx selects a row in column j)."""
    D = [0] * 16
    for i in range(N):
        for j in range(N):
            D[i * N + j] = src_sq[effective_index(idx_elems[i * N + j], None) * N + j]
    return D


def id_col(dt):
    """Ztt §6.26  D[i,j] = j."""
    return [j for i in range(N) for j in range(N)]


def id_row(dt):
    """Ztt §6.108  D[i,j] = i."""
    return [i for i in range(N) for j in range(N)]


def shift_col(src_sq, c, dt):
    """Ztt §6.27  D[i,j] = (0 <= j+c < N) ? A[i,j+c] : zero(Md[md])."""
    z = semantic_zero(dt)
    return [(src_sq[i * N + j + c] if 0 <= j + c < N else z) for i in range(N) for j in range(N)]


def shift_row(src_sq, c, dt):
    """Ztt §6.109  D[i,j] = (0 <= i+c < N) ? A[i+c,j] : zero(Md[md])."""
    z = semantic_zero(dt)
    return [(src_sq[(i + c) * N + j] if 0 <= i + c < N else z) for i in range(N) for j in range(N)]


# ---------------------------------------------------------------------------
# Zip / Unzip   (bit-for-bit copies; Ztt §6.28 / §6.29 / §6.110 / §6.111)
# ---------------------------------------------------------------------------

def zip_col(A, B):
    """Ztt §6.29
       ms1[i,2j] = A[i,j]; ms1[i,2j+1] = B[i,j]
       ms2[i,2j] = A[i,N/2+j]; ms2[i,2j+1] = B[i,N/2+j]      (j in [0, N/2))"""
    h = N // 2
    ms1 = [0] * 16
    ms2 = [0] * 16
    for i in range(N):
        for j in range(h):
            ms1[i * N + 2 * j] = A[i * N + j]
            ms1[i * N + 2 * j + 1] = B[i * N + j]
            ms2[i * N + 2 * j] = A[i * N + h + j]
            ms2[i * N + 2 * j + 1] = B[i * N + h + j]
    return ms1, ms2


def unzip_col(A, B):
    """Ztt §6.28
       ms1[i,j] = A[i,2j]; ms1[i,N/2+j] = B[i,2j]
       ms2[i,j] = A[i,2j+1]; ms2[i,N/2+j] = B[i,2j+1]"""
    h = N // 2
    ms1 = [0] * 16
    ms2 = [0] * 16
    for i in range(N):
        for j in range(h):
            ms1[i * N + j] = A[i * N + 2 * j]
            ms1[i * N + h + j] = B[i * N + 2 * j]
            ms2[i * N + j] = A[i * N + 2 * j + 1]
            ms2[i * N + h + j] = B[i * N + 2 * j + 1]
    return ms1, ms2


def zip_row(A, B):
    """Ztt §6.111  ms1[2k,j] = A[k,j]; ms1[2k+1,j] = B[k,j];
                  ms2[2k,j] = A[N/2+k,j]; ms2[2k+1,j] = B[N/2+k,j]"""
    h = N // 2
    ms1 = [0] * 16
    ms2 = [0] * 16
    for k in range(h):
        for j in range(N):
            ms1[(2 * k) * N + j] = A[k * N + j]
            ms1[(2 * k + 1) * N + j] = B[k * N + j]
            ms2[(2 * k) * N + j] = A[(h + k) * N + j]
            ms2[(2 * k + 1) * N + j] = B[(h + k) * N + j]
    return ms1, ms2


def unzip_row(A, B):
    """Ztt §6.110  ms1[k,j] = A[2k,j]; ms1[k+N/2,j] = B[2k,j];
                  ms2[k,j] = A[2k+1,j]; ms2[k+N/2,j] = B[2k+1,j]"""
    h = N // 2
    ms1 = [0] * 16
    ms2 = [0] * 16
    for k in range(h):
        for j in range(N):
            ms1[k * N + j] = A[(2 * k) * N + j]
            ms1[(h + k) * N + j] = B[(2 * k) * N + j]
            ms2[k * N + j] = A[(2 * k + 1) * N + j]
            ms2[(h + k) * N + j] = B[(2 * k + 1) * N + j]
    return ms1, ms2


# ---------------------------------------------------------------------------
# Arithmetic helpers in the destination datatype
# ---------------------------------------------------------------------------

def add_int(a, b):
    """32-bit integer add, result wraps modulo 2^32 (same bits for i32/u32)."""
    return (a + b) & 0xffffffff


def add_elem(dt, a, b):
    if F.is_fp(dt):
        return F.fp_add(dt, a, b)[0]
    return add_int(a, b)


def max_elem(dt, a, b):
    """Ztt §6.102: NaN -> canonical qNaN; -0/+0 -> +0; selects one input."""
    if F.is_fp(dt):
        return F.fp_max(dt, a, b)
    if dt == "i32":
        return a if F.to_signed(a) >= F.to_signed(b) else b
    if dt == "u32":
        return a if (a & 0xffffffff) >= (b & 0xffffffff) else b
    raise ValueError(dt)


def min_elem(dt, a, b):
    if F.is_fp(dt):
        return F.fp_min(dt, a, b)
    if dt == "i32":
        return a if F.to_signed(a) <= F.to_signed(b) else b
    if dt == "u32":
        return a if (a & 0xffffffff) <= (b & 0xffffffff) else b
    raise ValueError(dt)


# ---------------------------------------------------------------------------
# FP_ASSOC_SET : every binary association tree over 4 leaves (Catalan(3) = 5)
# ---------------------------------------------------------------------------

def _trees(leaves):
    if len(leaves) == 1:
        yield leaves[0]
        return
    for k in range(1, len(leaves)):
        for lt in _trees(leaves[:k]):
            for rt in _trees(leaves[k:]):
                yield (lt, rt)


def evaluate_tree(tree, dt):
    """Evaluate a tree: every node adds two Md[md] values and rounds to
    Md[md] (Ztt §6.100)."""
    if not isinstance(tree, tuple):
        return tree
    l = evaluate_tree(tree[0], dt)
    r = evaluate_tree(tree[1], dt)
    return add_elem(dt, l, r)


def all_association_results(dt, leaves):
    """Set (as a sorted list) of result patterns over every association tree.

    Ztt §6.100 / §6.101: the leaves are A_D[k] in ascending index order; only
    the *tree shape* is implementation-defined.  With 4 leaves there are
    Catalan(3) = 5 shapes.  Returns (results_sorted, per_tree_list) where
    per_tree_list = [(shape, result), ...] in a deterministic order.
    """
    shapes = list(_trees(list(range(len(leaves)))))
    assert len(shapes) == 5 and len(leaves) == 4, "expect 5 trees over 4 leaves"
    per_tree = []
    for shape in shapes:
        def build(t):
            return leaves[t] if not isinstance(t, tuple) else (build(t[0]), build(t[1]))
        per_tree.append((shape_str(shape), evaluate_tree(build(shape), dt)))
    return sorted(set(r for _, r in per_tree)), per_tree


def shape_str(tree):
    if not isinstance(tree, tuple):
        return "L"
    return "(" + shape_str(tree[0]) + "+" + shape_str(tree[1]) + ")"


# ---------------------------------------------------------------------------
# Reduction
# ---------------------------------------------------------------------------

def reduce_line(dt, kind, values):
    """Reduce one line (N values in ascending index order) -> (result, info).

    kind: 'add' | 'max' | 'min'.   For FP add this returns the *set* of all
    association results; the oracle policy decides single/set.  For all
    other cases the result is a single value.
    """
    if kind == "add":
        if F.is_fp(dt):
            res, per_tree = all_association_results(dt, list(values))
            return res, {"assoc_shapes": [s for s, _ in per_tree], "per_tree": per_tree}
        acc = values[0]                       # first element initialises (Ztt §6.100)
        for v in values[1:]:                  # remaining in ascending index order
            acc = add_elem(dt, acc, v)
        return [acc], {"order": "sequential"}
    fn = max_elem if kind == "max" else min_elem
    acc = values[0]                           # first converted element seeds the fold
    for v in values[1:]:                      # ascending index order, dest domain
        acc = fn(dt, acc, v)
    return [acc], {"order": "sequential"}


def reduce_square(dt, direction, kind, src_sq):
    """Ztt §6.100-6.105.  direction 'col': D[:,j] = f(A[k,j]); the result is
    broadcast to all rows.  'row': D[i,:] = f(A[i,k]).
    Returns (D_lines, info) where D_lines is a list of N entries, each a list
    of acceptable patterns (single-element except FP add)."""
    out = []
    infos = []
    for l in range(N):
        vals = [src_sq[k * N + l] for k in range(N)] if direction == "col" else [src_sq[l * N + k] for k in range(N)]
        res, info = reduce_line(dt, kind, vals)
        out.append(res)
        infos.append(info)
    return out, infos


def broadcast(dt, direction, line_results, which=0):
    """Materialise a full square from per-line results (one chosen pattern
    per line)."""
    D = [0] * 16
    for l in range(N):
        v = line_results[l][which]
        for k in range(N):
            if direction == "col":
                D[k * N + l] = v
            else:
                D[l * N + k] = v
    return D


# ---------------------------------------------------------------------------
# Scatter
# ---------------------------------------------------------------------------

def scatter_add(dt, direction, dst_sq, val_sq, idx_elems):
    """Ztt §6.113 / §6.114.  Source elements in ascending row-major order;
    the first contribution to a coordinate reads the pre-instruction md
    value, later contributions read the staged result.  Each addition is in
    Md[md] (FP: rounded per step).  Returns the final square."""
    D = list(dst_sq)
    for i in range(N):
        for j in range(N):
            k = effective_index(idx_elems[i * N + j], None)
            if direction == "row":
                r, c = k, j
            else:
                r, c = i, k
            D[r * N + c] = add_elem(dt, D[r * N + c], val_sq[i * N + j])
    return D


def scatter_max(dt, direction, dst_sq, val_sq, idx_elems):
    """Ztt §6.115 / §6.116.  D[idx,..] = max(D[idx,..], A[i,j]) in ascending
    row-major order with staging; NaN input -> canonical qNaN; -0/+0 -> +0."""
    D = list(dst_sq)
    for i in range(N):
        for j in range(N):
            k = effective_index(idx_elems[i * N + j], None)
            if direction == "row":
                r, c = k, j
            else:
                r, c = i, k
            D[r * N + c] = max_elem(dt, D[r * N + c], val_sq[i * N + j])
    return D


# ---------------------------------------------------------------------------
# Top level: evaluate one instruction (or a chain) from register images
# ---------------------------------------------------------------------------

def evaluate(instruction, dtype, operands, shift=None, chain=None):
    """Evaluate `instruction` on the given operands.

    operands: dict role -> 16 words (the M-register image of that operand).
      gather:   dst, src, indices          shift: dst, src
      id:       dst                        zip/unzip: dst0, dst1
      reduce:   dst, src                   scatter: dst, values, indices
    shift: the rs1 integer (only for *.shift.ew.x).
    chain: optional second instruction (zip <-> unzip round trip) evaluated on
      the first instruction's result registers.

    Returns dict with:
      outputs: list of squares (flat 16-element lists) per output register,
               in the probe's output order, chained instructions appended.
      lines:   per-line acceptable-pattern lists for reductions (else None).
    """
    if instruction not in INSTRUCTIONS:
        raise ValueError("unknown instruction %r" % instruction)
    dt = dtype
    op = operands
    outs = []
    lines = None

    def squares(role):
        return from_words(dt, op[role])

    if instruction == "mcolgather.ew" or instruction == "mrowgather.ew":
        idx = pack_index_square(op.get("index_dtype", "u32"), op["indices"])
        src = squares("src")[0]
        D = gather_col(None, src, idx) if instruction == "mcolgather.ew" else gather_row(None, src, idx)
        outs = [D]
    elif instruction == "mcolid.ew":
        outs = [id_col(dt)]
    elif instruction == "mrowid.ew":
        outs = [id_row(dt)]
    elif instruction in ("mcolshift.ew.x", "mrowshift.ew.x"):
        if shift is None:
            raise ValueError("shift instruction needs the rs1 value")
        src = squares("src")[0]
        c = shift_offset(shift)
        D = shift_col(src, c, dt) if instruction == "mcolshift.ew.x" else shift_row(src, c, dt)
        outs = [D]
    elif instruction in ("mcolzip.ew", "mcolunzip.ew", "mrowzip.ew", "mrowunzip.ew"):
        A = squares("dst0")[0]
        B = squares("dst1")[0]
        if instruction == "mcolzip.ew":
            r0, r1 = zip_col(A, B)
        elif instruction == "mcolunzip.ew":
            r0, r1 = unzip_col(A, B)
        elif instruction == "mrowzip.ew":
            r0, r1 = zip_row(A, B)
        else:
            r0, r1 = unzip_row(A, B)
        outs = [r0, r1]
    elif instruction.startswith("mreduce"):
        stem, direction = instruction.split(".")            # e.g. mreduceadd / col
        kind = stem.replace("mreduce", "")                    # add | max | min
        src = squares("src")
        # Ztt §2.3.2: the N x N transformation is applied independently to
        # each of the N_sq logical squares; md holds one square per source
        # square (packed f16/bf16: two squares in the one output register).
        squares_out = []
        lines = []
        for sq in src:
            lr, info = reduce_square(dt, direction, kind, sq)
            squares_out.append(broadcast(dt, direction, lr))
            lines.append(lr)
        outs = [[x for sq in squares_out for x in sq]]
    elif instruction.startswith(("mrowscat", "mcolscat")):
        direction = "row" if instruction.startswith("mrow") else "col"
        kind = instruction.split(".")[0][-3:]          # 'add' or 'max'
        idx = pack_index_square(op.get("index_dtype", "u32"), op["indices"])
        D0 = squares("dst")[0]
        V = squares("values")[0]
        D = scatter_add(dt, direction, D0, V, idx) if kind == "add" else scatter_max(dt, direction, D0, V, idx)
        outs = [D]

    if chain:
        # Round-trip chains: the second instruction consumes the result
        # registers of the first and produces two more outputs.
        res = evaluate(chain, dtype, {"dst0": to_words(dt, [outs[0]]), "dst1": to_words(dt, [outs[1]])})
        outs = outs + res["outputs"]
        # chained outputs are complete squares, no per-line sets
    return {"outputs": outs, "lines": lines}
