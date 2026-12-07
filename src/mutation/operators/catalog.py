#!/usr/bin/env python3
"""Phase 5 — R7 semantic mutation operator catalogue (task spec §5.2).

Every operator has, as the spec requires:
  id          unique mutant-class ID (task spec table)
  definition  what is wrong, in one sentence
  applies_to  instructions the operator is defined for
  expected    expected effect on the output
  legality    legality check as a predicate over the case (raises/returns False if
              the operator is not constructible for that case)
  example     a worked example on a tiny input (the operator's own semantics)

The ERROR SEMANTICS themselves live in mutant_model.py (one function per
operator class); this file is the declarative catalogue + applicability rules.
Nothing here touches the DUT, the Dialect, a backend or gem5.
"""
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "reference"))
import ame_model as M          # noqa: E402  (read-only: INSTRUCTIONS, N)

N = M.N
ALL = tuple(M.INSTRUCTIONS)
GATHER = ("mcolgather.ew", "mrowgather.ew")
ID = ("mcolid.ew", "mrowid.ew")
SHIFT = ("mcolshift.ew.x", "mrowshift.ew.x")
ZIP = ("mcolzip.ew", "mrowzip.ew")
UNZIP = ("mcolunzip.ew", "mrowunzip.ew")
REDUCE = ("mreduceadd.col", "mreduceadd.row", "mreducemax.col", "mreducemax.row", "mreducemin.col", "mreducemin.row")
SCATTER = ("mcolscatadd.ew", "mrowscatadd.ew", "mcolscatmax.ew", "mrowscatmax.ew")

# every instruction is a pair (family, axis); the axis twin is the same family on the other axis
AXIS_TWIN = {
    "mcolgather.ew": "mrowgather.ew", "mrowgather.ew": "mcolgather.ew",
    "mcolid.ew": "mrowid.ew", "mrowid.ew": "mcolid.ew",
    "mcolshift.ew.x": "mrowshift.ew.x", "mrowshift.ew.x": "mcolshift.ew.x",
    "mcolzip.ew": "mrowzip.ew", "mrowzip.ew": "mcolzip.ew",
    "mcolunzip.ew": "mrowunzip.ew", "mrowunzip.ew": "mcolunzip.ew",
}
for _op in REDUCE:
    stem, axis = _op.split(".")
    AXIS_TWIN[_op] = stem + "." + ("row" if axis == "col" else "col")
for _op in SCATTER:
    AXIS_TWIN[_op] = ("mrow" + _op[4:]) if _op.startswith("mcol") else ("mcol" + _op[4:])
del _op


def _has_index(instr):
    return instr in GATHER or instr in SCATTER


def _is_scatter_add(instr):
    return instr in ("mcolscatadd.ew", "mrowscatadd.ew")


def _is_scatter_max(instr):
    return instr in ("mcolscatmax.ew", "mrowscatmax.ew")


def _is_reduce(instr):
    return instr in REDUCE


CATALOG = [
    dict(id="M-AXIS-01", kind="axis_swap",
         definition="The instruction is executed on the wrong axis: the row variant behaves as the column variant and vice versa.",
         applies_to=GATHER + ID + ZIP + UNZIP + REDUCE + SCATTER,
         expected="Output differs whenever the operation is not symmetric under transposition.",
         legality=lambda instr, case: instr in AXIS_TWIN,
         example="mcolgather.ew (D[i,j] = A[i, idx[i,j]]) executed as mrowgather.ew (D[i,j] = A[idx[i,j], j])."),
    dict(id="M-INDEX-01", kind="index_off_by_one",
         definition="Every legal index is shifted by +1 modulo N (idx -> (idx+1) mod N) before use.",
         applies_to=GATHER + SCATTER,
         expected="Each gathered / scattered element lands one column (or row) further.",
         legality=lambda instr, case: instr in GATHER + SCATTER,
         example="gather with idx[i,j] = j gathers column j+1 instead of j (and column 0 for j = N-1)."),
    dict(id="M-INDEX-02", kind="index_reverse",
         definition="The index matrix is reversed along each line (idx[i,j] -> idx[i, N-1-j] for column gather; transposed for row gather).",
         applies_to=GATHER + SCATTER,
         expected="Elements are taken from / written to the mirrored index.",
         legality=lambda instr, case: instr in GATHER + SCATTER,
         example="idx row [0,1,2,3] used as [3,2,1,0]."),
    dict(id="M-INDEX-03", kind="index_source_swap",
         definition="The index operand is replaced by the identity index matrix (idx[i,j] = j for column gather / i for row gather).",
         applies_to=GATHER + SCATTER,
         expected="gather returns the source unchanged; scatter writes on the diagonal pattern.",
         legality=lambda instr, case: instr in GATHER + SCATTER,
         example="gather: D = A for every input (as if the index operand were the identity)."),
    dict(id="M-SHIFT-01", kind="shift_direction_swap",
         definition="The shift amount's sign is negated (c -> -c).",
         applies_to=SHIFT,
         expected="Elements move the other way; the zero fill appears on the opposite side.",
         legality=lambda instr, case: instr in SHIFT and case.get("shift") is not None and M.shift_offset(int(case["shift"])) != 0,
         example="c = +1 on a column shift executes as c = -1."),
    dict(id="M-SHIFT-02", kind="shift_amount_off_by_one",
         definition="The shift amount is incremented by one (c -> c+1).",
         applies_to=SHIFT,
         expected="One column / row further than specified.",
         legality=lambda instr, case: instr in SHIFT and case.get("shift") is not None,
         example="c = 1 executes as c = 2."),
    dict(id="M-SHIFT-03", kind="shift_fill_mutation",
         definition="Out-of-range positions are filled with the source's first element instead of zero(Md[md]).",
         applies_to=SHIFT,
         expected="Non-zero garbage in the fill region.",
         legality=lambda instr, case: instr in SHIFT and case.get("shift") is not None and abs(M.shift_offset(int(case["shift"]))) > 0,
         example="c = 1: column 3 filled with A[0,0] instead of +0 / 0."),
    dict(id="M-ZIP-01", kind="zip_even_odd_swap",
         definition="The even / odd interleave order is swapped: zip writes B's element first, unzip takes the odd-position elements as the first output.",
         applies_to=ZIP + UNZIP,
         expected="ms1 and ms2 contents swapped between the two sources' even/odd halves.",
         legality=lambda instr, case: instr in ZIP + UNZIP,
         example="zip(A, B): ms1[i,2j] = B[i,j], ms1[i,2j+1] = A[i,j]."),
    dict(id="M-ZIP-02", kind="zip_source_swap",
         definition="The two input sources are exchanged (zip(B, A)).",
         applies_to=ZIP,
         expected="Every A element appears where B's should and vice versa.",
         legality=lambda instr, case: instr in ZIP,
         example="ms1[i,2j] = B[i,j]; ms1[i,2j+1] = A[i,j]."),
    dict(id="M-ZIP-03", kind="unzip_output_swap",
         definition="The two output matrices are exchanged (ms1 <- de-interleaved odd, ms2 <- even).",
         applies_to=UNZIP,
         expected="The two destination registers hold each other's content.",
         legality=lambda instr, case: instr in UNZIP,
         example="unzip(A, B): ms1 = odd-position elements, ms2 = even-position elements."),
    dict(id="M-RED-01", kind="reduction_axis_swap",
         definition="The reduction runs along the other axis (.col behaves as .row and vice versa).",
         applies_to=REDUCE,
         expected="Line results broadcast along the wrong axis.",
         legality=lambda instr, case: instr in REDUCE,
         example="mreduceadd.col executed as mreduceadd.row."),
    dict(id="M-RED-02", kind="reduction_operator_swap",
         definition="The reduction operator is replaced by another one (add <-> max, max <-> min, min <-> add).",
         applies_to=REDUCE,
         expected="A different fold over the same line.",
         legality=lambda instr, case: instr in REDUCE,
         example="mreducemax executed as mreducemin."),
    dict(id="M-RED-03", kind="reduction_omit_element",
         definition="The fold omits the first element of each line (the fold starts at element 1; for max/min the seed is element 1).",
         applies_to=REDUCE,
         expected="The first element of each line does not influence the result.",
         legality=lambda instr, case: instr in REDUCE,
         example="add over [a0,a1,a2,a3] computed as a1+a2+a3."),
    dict(id="M-RED-04", kind="reduction_wrong_init",
         definition="max / min start from the wrong seed: max seeds with the largest finite value, min with the smallest "
                    "(so the fold cannot move away from a wrong extreme). Not defined for add: 'add seeded with zero and "
                    "folding all four' equals the spec's 'first element initialises' (mod 2^32 / exact-set), i.e. EQUIVALENT.",
         applies_to=("mreducemax.col", "mreducemax.row", "mreducemin.col", "mreducemin.row"),
         expected="max returns the seed (largest) / min returns the seed (smallest) for every line.",
         legality=lambda instr, case: instr in ("mreducemax.col", "mreducemax.row", "mreducemin.col", "mreducemin.row"),
         example="mreducemax over [1,2,3,4] returns INT_MAX / +maxf instead of 4."),
    dict(id="M-SCAT-01", kind="scatter_accumulate_to_overwrite",
         definition="scatadd writes the source value instead of adding it (D[idx] = A[i,j]).",
         applies_to=("mcolscatadd.ew", "mrowscatadd.ew"),
         expected="Destination initial value ignored; collisions keep the last staged value instead of the sum.",
         legality=lambda instr, case: _is_scatter_add(instr),
         example="D = 5, A = 3 -> 3 instead of 8."),
    dict(id="M-SCAT-02", kind="scatter_max_to_min",
         definition="scatmax computes min(D, A) instead of max.",
         applies_to=("mcolscatmax.ew", "mrowscatmax.ew"),
         expected="Smaller values propagate instead of larger ones.",
         legality=lambda instr, case: _is_scatter_max(instr),
         example="D = 5, A = 3 -> 3 instead of 5."),
    dict(id="M-SCAT-03", kind="scatter_collision_dropped",
         definition="On a repeated index only the FIRST contribution is applied (later contributions to an already-written coordinate are dropped).",
         applies_to=SCATTER,
         expected="Sum / max over a colliding group loses all but the first element.",
         legality=lambda instr, case: instr in SCATTER,
         example="two values 3 and 4 scattered to the same coordinate of dst 0 -> 3 instead of 7."),
    dict(id="M-SCAT-04", kind="scatter_axis_swap",
         definition="Row/column index interpretation is exchanged: D[idx, j] <-> D[i, idx].",
         applies_to=SCATTER,
         expected="Values written to the transposed coordinates.",
         legality=lambda instr, case: instr in SCATTER,
         example="mcolscatadd.ew executed as mrowscatadd.ew."),
    dict(id="M-STORE-01", kind="wrong_output_pointer",
         definition="Multi-output instructions write the results to the exchanged destinations (ms1 <-> ms2).",
         applies_to=ZIP + UNZIP,
         expected="Both registers hold the other's content.",
         legality=lambda instr, case: instr in ZIP + UNZIP,
         example="zip(A, B) returns (ms2, ms1) instead of (ms1, ms2)."),
    dict(id="M-STORE-02", kind="missing_output_store",
         definition="One output register is never written: it keeps its pre-instruction content (the probe's sentinel or its input image).",
         applies_to=ALL,
         expected="One output is the pre-instruction register image instead of the result.",
         legality=lambda instr, case: True,
         example="zip: ms2 keeps B's image; gather: md keeps the 0xDEADBEEF sentinel."),
]

BY_ID = {o["id"]: o for o in CATALOG}

# operators from the task-spec table that are NOT modelled at the semantic-layer
# copy (recorded, not silently dropped):
NOT_MODELLED = {
    "M-DTYPE-01": "descriptor/type mismatch: no counterpart at the model layer (the model is type-correct by "
                  "construction). Handled as an MLIR-layer mutant (mutant MLIR copy, descriptor attribute changed) "
                  "and run through the real backend + gem5; not mixed into the model-layer score.",
    "M-DTYPE-02": "accumulator precision downgrade: only applicable to arithmetic instructions when the spec allows "
                  "distinguishing precisions. For the 20 R7 instructions the only arithmetic is the FP reduce-add / "
                  "scatadd whose per-step rounding to Md[md] is implementation-defined in association but fixed in "
                  "precision (Ztt §6.100); no legal 'other precision' exists at the model layer. UNRESOLVED.",
}


def operators_for(instr):
    """Operators applicable to one instruction (after the legality predicate)."""
    return [o for o in CATALOG if instr in o["applies_to"]]


def check_catalog():
    """Structural self-check of the catalogue: unique ids, every field, every
    applies_to is a real instruction, and every task-spec id is either modelled
    or recorded in NOT_MODELLED."""
    ids = [o["id"] for o in CATALOG]
    assert len(ids) == len(set(ids)), "duplicate operator ids"
    for o in CATALOG:
        for f in ("id", "kind", "definition", "applies_to", "expected", "legality", "example"):
            assert f in o and o[f], (o["id"], f)
        for instr in o["applies_to"]:
            assert instr in ALL, (o["id"], instr)
    spec_ids = {"M-AXIS-01", "M-INDEX-01", "M-INDEX-02", "M-INDEX-03", "M-SHIFT-01", "M-SHIFT-02", "M-SHIFT-03",
                "M-ZIP-01", "M-ZIP-02", "M-ZIP-03", "M-RED-01", "M-RED-02", "M-RED-03", "M-RED-04", "M-SCAT-01",
                "M-SCAT-02", "M-SCAT-03", "M-SCAT-04", "M-DTYPE-01", "M-DTYPE-02", "M-STORE-01", "M-STORE-02"}
    assert set(ids) | set(NOT_MODELLED) == spec_ids, (spec_ids - set(ids) - set(NOT_MODELLED))
    return len(CATALOG), len(NOT_MODELLED)


if __name__ == "__main__":
    n, m = check_catalog()
    print("catalog: %d operators modelled, %d recorded as not modelled at the semantic layer" % (n, m))
    for o in CATALOG:
        print("  %-12s %-30s %2d instructions" % (o["id"], o["kind"], len(o["applies_to"])))
    for k, v in NOT_MODELLED.items():
        print("  %-12s NOT MODELLED: %s" % (k, v[:90]))
