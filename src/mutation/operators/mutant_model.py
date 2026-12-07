#!/usr/bin/env python3
"""Phase 5 — mutant DUT at the semantic layer (task spec §5.1 "mutant reference
model" / "测试语义层副本").

Each operator class implements an EXPLICIT wrong computation path using the
verified primitives of the Phase-3 model (imported read-only, never copied):
e.g. M-AXIS-01 for mcolgather.ew routes the operands through gather_row instead
of gather_col.  A mutant is never "oracle output, then perturbed" -- the wrong
path produces its own genuine output, which is then judged against the
independent oracle exactly like the gem5 DUT is.

Packing convention: evaluate_mutant() takes the same register-image operands as
ame_model.evaluate() and returns the same shape:
  outputs: list of squares (flat 16-element lists) per output register
  lines:   per-line acceptable-pattern lists for reductions (else None)
Operators that change WHICH values are folded (M-RED-03 / M-RED-04) recompute
the per-line association sets through the model's own fold, so the set-membership
judge sees the mutant's genuine set, never a hand-made one.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "reference"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "generators"))
import ame_model as M          # noqa: E402  (Phase-3 model; read-only)
import stress_policies as S    # noqa: E402  (Phase-4 FP boundary constants; read-only)

import catalog as C            # noqa: E402  (operator catalogue)

N = M.N


# ---------------------------------------------------------------------------
# helpers (same conventions as ame_model.evaluate)
# ---------------------------------------------------------------------------

def _idx(op):
    """16 EFFECTIVE indices of the index register (Ztt §6.25: low log2(N) bits of
    each raw element; the stress cases carry garbage in the ignorable high bits)."""
    return [M.effective_index(v, None) for v in M.pack_index_square(op.get("index_dtype", "u32"), op["indices"])]


def _squares(dt, op, role):
    return M.from_words(dt, op[role])


def _with_index(op, effective):
    """Copy of the operands whose index register image holds the given EFFECTIVE indices
    (raw u32 words == effective index, no ignorable high bits)."""
    op2 = dict(op)
    op2["indices"] = [int(v) for v in effective]
    op2["index_dtype"] = "u32"
    return op2


def _reduce_line_sets(dt, direction, line_fn, src_squares):
    """Reduce every logical square with a custom per-line fold line_fn(vals) -> (patterns, info)."""
    squares_out, lines = [], []
    for sq in src_squares:
        lr = []
        for l in range(N):
            vals = [sq[k * N + l] for k in range(N)] if direction == "col" else [sq[l * N + k] for k in range(N)]
            res, _info = line_fn(vals)
            lr.append(res)
        squares_out.append(M.broadcast(dt, direction, lr))
        lines.append(lr)
    return [x for sq in squares_out for x in sq], lines


def _extreme_pattern(dt, kind):
    """A seed the fold cannot move away from: the largest finite value for max,
    the smallest for min (derived from the format fields, Phase-4 stress_policies.FPF)."""
    if dt == "i32":
        return 0x7fffffff if kind == "max" else 0x80000000
    if dt == "u32":
        return 0xffffffff if kind == "max" else 0
    F = S.FPF[dt]
    return F.maxf if kind == "max" else F.nmaxf


def _fold_any(dt, kind, values):
    """Fold `values` (ANY length >= 1) with `kind`, in the ame_model.reduce_line shape.
    For FP add the acceptable set is every association tree over the given leaves
    (the model's 5-tree function asserts exactly 4 leaves; a mutant that drops an
    element has 3 -> Catalan(2) = 2 trees).  Uses the model's own generic tree
    enumeration and rounding; nothing is re-defined here."""
    if kind == "add" and M.F.is_fp(dt):
        leaves = list(values)
        res = []
        for shape in M._trees(list(range(len(leaves)))):
            def build(t):
                return leaves[t] if not isinstance(t, tuple) else (build(t[0]), build(t[1]))
            res.append(M.evaluate_tree(build(shape), dt))
        return sorted(set(res)), {"assoc_trees": len(res)}
    if kind == "add":
        acc = values[0]
        for v in values[1:]:
            acc = M.add_elem(dt, acc, v)
        return [acc], {"order": "sequential"}
    fn = M.max_elem if kind == "max" else M.min_elem
    acc = values[0]
    for v in values[1:]:
        acc = fn(dt, acc, v)
    return [acc], {"order": "sequential"}


# ---------------------------------------------------------------------------
# operator implementations: fn(instr, dt, op, shift) -> (outputs, lines)
# ---------------------------------------------------------------------------

def op_axis_swap(instr, dt, op, shift):
    r = M.evaluate(C.AXIS_TWIN[instr], dt, op, shift=shift)
    return r["outputs"], r["lines"]


def op_index_off_by_one(instr, dt, op, shift):
    idx = _idx(op)
    r = M.evaluate(instr, dt, _with_index(op, [(v + 1) % N for v in idx]), shift=shift)
    return r["outputs"], r["lines"]


def op_index_reverse(instr, dt, op, shift):
    idx = _idx(op)
    rev = []
    for i in range(N):
        rev.extend(reversed(idx[i * N:(i + 1) * N]))
    r = M.evaluate(instr, dt, _with_index(op, rev), shift=shift)
    return r["outputs"], r["lines"]


def op_index_source_swap(instr, dt, op, shift):
    ident = [j for i in range(N) for j in range(N)]
    r = M.evaluate(instr, dt, _with_index(op, ident), shift=shift)
    return r["outputs"], r["lines"]


def op_shift_direction_swap(instr, dt, op, shift):
    r = M.evaluate(instr, dt, op, shift=-int(shift))
    return r["outputs"], r["lines"]


def op_shift_amount_off_by_one(instr, dt, op, shift):
    r = M.evaluate(instr, dt, op, shift=int(shift) + 1)
    return r["outputs"], r["lines"]


def op_shift_fill_mutation(instr, dt, op, shift):
    src = _squares(dt, op, "src")[0]
    c = M.shift_offset(int(shift))
    fill = src[0]                                   # first element of the source instead of zero(Md[md])
    col = instr.startswith("mcol")
    D = []
    for i in range(N):
        for j in range(N):
            k = (j + c) if col else (i + c)
            D.append((src[i * N + k] if col else src[k * N + j]) if 0 <= k < N else fill)
    return [D], None


def op_zip_even_odd_swap(instr, dt, op, shift):
    """Within each interleave pair the order is swapped: zip writes B first / A second;
    unzip takes the odd-position elements as ms1 and the even ones as ms2 (per source)."""
    A = _squares(dt, op, "dst0")[0]
    B = _squares(dt, op, "dst1")[0]
    col = instr.startswith("mcol")
    h = N // 2
    ms1, ms2 = [0] * 16, [0] * 16
    if instr in C.ZIP:
        for i in range(N):
            for j in range(h):
                a0, b0 = A[i * N + j], B[i * N + j]
                a1, b1 = A[i * N + h + j], B[i * N + h + j]
                if col:
                    ms1[i * N + 2 * j], ms1[i * N + 2 * j + 1] = b0, a0
                    ms2[i * N + 2 * j], ms2[i * N + 2 * j + 1] = b1, a1
                else:
                    ms1[(2 * j) * N + i], ms1[(2 * j + 1) * N + i] = b0, a0
                    ms2[(2 * j) * N + i], ms2[(2 * j + 1) * N + i] = b1, a1
    else:
        for i in range(N):
            for j in range(h):
                if col:
                    a_even, a_odd = A[i * N + 2 * j], A[i * N + 2 * j + 1]
                    b_even, b_odd = B[i * N + 2 * j], B[i * N + 2 * j + 1]
                    ms1[i * N + j], ms1[i * N + h + j] = a_odd, b_odd
                    ms2[i * N + j], ms2[i * N + h + j] = a_even, b_even
                else:
                    a_even, a_odd = A[(2 * j) * N + i], A[(2 * j + 1) * N + i]
                    b_even, b_odd = B[(2 * j) * N + i], B[(2 * j + 1) * N + i]
                    ms1[j * N + i], ms1[(h + j) * N + i] = a_odd, b_odd
                    ms2[j * N + i], ms2[(h + j) * N + i] = a_even, b_even
    return [ms1, ms2], None


def op_zip_source_swap(instr, dt, op, shift):
    A = _squares(dt, op, "dst0")[0]
    B = _squares(dt, op, "dst1")[0]
    fn = M.zip_col if instr.startswith("mcol") else M.zip_row
    r0, r1 = fn(B, A)
    return [r0, r1], None


def op_unzip_output_swap(instr, dt, op, shift):
    A = _squares(dt, op, "dst0")[0]
    B = _squares(dt, op, "dst1")[0]
    fn = M.unzip_col if instr.startswith("mcol") else M.unzip_row
    r0, r1 = fn(A, B)
    return [r1, r0], None


def op_reduction_axis_swap(instr, dt, op, shift):
    r = M.evaluate(C.AXIS_TWIN[instr], dt, op, shift=shift)
    return r["outputs"], r["lines"]


OP_SWAP = {"add": "max", "max": "min", "min": "add"}


def op_reduction_operator_swap(instr, dt, op, shift):
    stem, axis = instr.split(".")
    kind = stem.replace("mreduce", "")
    new_kind = OP_SWAP[kind]
    out, lines = _reduce_line_sets(dt, axis, lambda vals: _fold_any(dt, new_kind, vals), _squares(dt, op, "src"))
    return [out], lines


def op_reduction_omit_element(instr, dt, op, shift):
    stem, axis = instr.split(".")
    kind = stem.replace("mreduce", "")
    out, lines = _reduce_line_sets(dt, axis, lambda vals: _fold_any(dt, kind, vals[1:]), _squares(dt, op, "src"))
    return [out], lines


def op_reduction_wrong_init(instr, dt, op, shift):
    stem, axis = instr.split(".")
    kind = stem.replace("mreduce", "")
    fn = M.max_elem if kind == "max" else M.min_elem

    def line_fn(vals):
        acc = _extreme_pattern(dt, kind)            # wrong seed: the extreme the fold cannot leave
        for v in vals:
            acc = fn(dt, acc, v)
        return [acc], {"order": "sequential", "seed": "extreme"}

    out, lines = _reduce_line_sets(dt, axis, line_fn, _squares(dt, op, "src"))
    return [out], lines


# ---------------------------------------------------------------------------
# scatter operators
# ---------------------------------------------------------------------------

def _scatter(instr, dt, op, combine, *, drop_later=False, overwrite=False):
    """Scatter with a pluggable combine rule; the wrong paths are expressed by the flags."""
    idx = _idx(op)
    D = list(_squares(dt, op, "dst")[0])
    V = _squares(dt, op, "values")[0]
    row = instr.startswith("mrow")
    written = set()
    for i in range(N):
        for j in range(N):
            k = idx[i * N + j]
            r, c = (k, j) if row else (i, k)
            if drop_later and (r, c) in written:
                continue                           # collision: the later contribution is dropped
            D[r * N + c] = V[i * N + j] if overwrite else combine(dt, D[r * N + c], V[i * N + j])
            written.add((r, c))
    return [D], None


def op_scatter_accumulate_to_overwrite(instr, dt, op, shift):
    return _scatter(instr, dt, op, M.add_elem, overwrite=True)


def op_scatter_max_to_min(instr, dt, op, shift):
    return _scatter(instr, dt, op, M.min_elem)


def op_scatter_collision_dropped(instr, dt, op, shift):
    combine = M.add_elem if instr.split(".")[0].endswith("scatadd") else M.max_elem
    return _scatter(instr, dt, op, combine, drop_later=True)


# ---------------------------------------------------------------------------
# store operators
# ---------------------------------------------------------------------------

def op_wrong_output_pointer(instr, dt, op, shift):
    o = M.evaluate(instr, dt, op, shift=shift)["outputs"]
    return [o[1], o[0]], None


def op_missing_output_store(instr, dt, op, shift):
    """The FIRST output register keeps its pre-instruction image (dst0 for zip/unzip, dst otherwise).
    The register image is the FULL element list of all logical squares (packed: 2 x 16 elements),
    matching the length of the output it replaces."""
    o = list(M.evaluate(instr, dt, op, shift=shift)["outputs"])
    pre_squares = _squares(dt, op, "dst0" if instr in C.ZIP + C.UNZIP else "dst")
    # one output register = every logical square of that register (packed dtypes: 2 squares)
    full = [x for sq in pre_squares for x in sq]
    assert len(full) == len(o[0]), (instr, dt, len(full), len(o[0]))
    o[0] = full
    return o, None


IMPL = {
    "axis_swap": op_axis_swap, "index_off_by_one": op_index_off_by_one, "index_reverse": op_index_reverse,
    "index_source_swap": op_index_source_swap, "shift_direction_swap": op_shift_direction_swap,
    "shift_amount_off_by_one": op_shift_amount_off_by_one, "shift_fill_mutation": op_shift_fill_mutation,
    "zip_even_odd_swap": op_zip_even_odd_swap, "zip_source_swap": op_zip_source_swap,
    "unzip_output_swap": op_unzip_output_swap, "reduction_axis_swap": op_reduction_axis_swap,
    "reduction_operator_swap": op_reduction_operator_swap, "reduction_omit_element": op_reduction_omit_element,
    "reduction_wrong_init": op_reduction_wrong_init,
    "scatter_accumulate_to_overwrite": op_scatter_accumulate_to_overwrite,
    "scatter_max_to_min": op_scatter_max_to_min,
    "scatter_collision_dropped": op_scatter_collision_dropped,
    "scatter_axis_swap": op_axis_swap,
    "wrong_output_pointer": op_wrong_output_pointer,
    "missing_output_store": op_missing_output_store,
}


# ---------------------------------------------------------------------------
# top level
# ---------------------------------------------------------------------------

def evaluate_mutant(mutant_id, instr, dt, operands, shift=None):
    """Run mutant `mutant_id` on `instr` with the given register images."""
    o = C.BY_ID[mutant_id]
    if instr not in o["applies_to"]:
        raise ValueError("%s does not apply to %s" % (mutant_id, instr))
    outs, lines = IMPL[o["kind"]](instr, dt, operands, shift)
    return {"outputs": outs, "lines": lines}


def mutant_applies(mutant_id, instr, case=None):
    """Is the operator defined for `instr`?  With `case` given, the operator's legality
    predicate for that concrete case is also required; without it, only the definition."""
    o = C.BY_ID[mutant_id]
    if instr not in o["applies_to"]:
        return False
    return True if case is None else bool(o["legality"](instr, case))


def check_impl():
    C.check_catalog()
    kinds = {o["kind"] for o in C.CATALOG}
    assert kinds == set(IMPL), (kinds - set(IMPL), set(IMPL) - kinds)
    return len(IMPL)


if __name__ == "__main__":
    print("mutant_model: %d operator classes implemented" % check_impl())
