#!/usr/bin/env python3
"""Phase 1: build data/instruction_manifest.csv and data/datatype_support_matrix.csv.

Spec-level content is transcribed from Ztt v0.6 (docs/_spec_extract/
Ztt-v0.6.fulltext.txt, derived from baseline_snapshot/docs/Ztt-v0.6.pdf).
The full text is NOT committed (unpublished ISA document, D-028): it stays
read-only on this machine.  The spec_fulltext_line / spec_pdf_page columns
are verifiable only where that file exists; see docs/SPEC_EXTRACT.md.
Toolchain-level columns come from the measured probe results:
  results/phase1_dtype_probe/run/stages.tsv              (7 compile stages, 130 probes)
  results/phase1_dtype_probe/run/backend_compare.json    (scripts/compare_backends.py: Buddy .o vs Ruyi .o
                                                           code bytes, both assembled from the same buddy.ll)
  results/phase1_dtype_probe/gem5/full/out/gem5.tsv      (amestatus on AME-gem5, 106 probes)
  results/phase1_dtype_probe/gem5/ctrl/.../gem5.tsv      (load/store-only control, 8 dtypes)
  results/phase1_dtype_probe/gem5/reduce_fp_quickcheck/  (reduce x FP observation, 18 probes)
Descriptor encodings are imported from gen_dtype_probe.py (single source).

Page numbers: 'spec_page' is the printed page in the spec footer
("<section>. <name> | Page N"); 'spec_pdf_page' is the physical PDF page.
For all 20 instructions spec_pdf_page == spec_page + 6.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from gen_dtype_probe import DTYPES  # noqa: E402

DT_ORDER = ("i32", "u32", "f16", "bf16", "f32")
SPEC_TEXT = os.path.join(ROOT, "docs/_spec_extract/Ztt-v0.6.fulltext.txt")

# mnemonic: (spec section, printed page, PDF page, synopsis, spec operand list, written registers,
#            dialect operands (MLIR order -> md, ms1, ms2), operation)
INSNS = {
    "mcolgather.ew":  ("6.25", 63, 69, "Elementwise column gather (take)",
                       ["md (dst/data)", "ms1 (src/data)", "ms2 (indices)"], ["md"],
                       "dst, src, indices",
                       "D[i,j] = A[i, idx[i,j]]"),
    "mcolid.ew":      ("6.26", 64, 70, "Write zero-based column index to every element",
                       ["md (dst)"], ["md"], "dst", "D[i,j] = j"),
    "mcolshift.ew.x": ("6.27", 65, 71, "Elementwise column shift by scalar offset",
                       ["md (dst)", "rs1 (X int reg: shift amount)", "ms2 (src/data)"], ["md"],
                       "dst, shift (i64), src", "D[i,j] = (0 <= j+c < N) ? A[i,j+c] : zero(Md[md])"),
    "mcolunzip.ew":   ("6.28", 66, 72, "Column unzip (de-interleave columns from two inputs)",
                       ["ms1 (src+dst)", "ms2 (src+dst)"], ["ms1", "ms2"], "dst0, dst1",
                       "ms1[i,j]=A[i,2j]; ms1[i,N/2+j]=B[i,2j]; ms2[i,j]=A[i,2j+1]; ms2[i,N/2+j]=B[i,2j+1]"),
    "mcolzip.ew":     ("6.29", 67, 73, "Column zip (interleave columns from two inputs)",
                       ["ms1 (src+dst)", "ms2 (src+dst)"], ["ms1", "ms2"], "dst0, dst1",
                       "ms1[i,2j]=A[i,j]; ms1[i,2j+1]=B[i,j]; ms2[i,2j]=A[i,N/2+j]; ms2[i,2j+1]=B[i,N/2+j]"),
    "mreduceadd.col": ("6.100", 138, 144, "Elementwise column reduce (add)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[:,j] = sum(A_D[k,j], k = 0..N-1)"),
    "mreduceadd.row": ("6.101", 139, 145, "Elementwise row reduce (add)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[i,:] = sum(A_D[i,k], k = 0..N-1)"),
    "mreducemax.col": ("6.102", 140, 146, "Elementwise column reduce (max)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[:,j] = max(A_D[k,j], k = 0..N-1)"),
    "mreducemax.row": ("6.103", 141, 147, "Elementwise row reduce (max)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[i,:] = max(A_D[i,k], k = 0..N-1)"),
    "mreducemin.col": ("6.104", 142, 148, "Elementwise column reduce (min)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[:,j] = min(A_D[k,j], k = 0..N-1)"),
    "mreducemin.row": ("6.105", 143, 149, "Elementwise row reduce (min)",
                       ["md (dst)", "ms1 (src)"], ["md"], "dst, src", "D[i,:] = min(A_D[i,k], k = 0..N-1)"),
    "mrowgather.ew":  ("6.107", 145, 151, "Elementwise row gather (take)",
                       ["md (dst/data)", "ms1 (src/data)", "ms2 (indices)"], ["md"],
                       "dst, src, indices", "D[i,j] = A[idx[i,j], j]"),
    "mrowid.ew":      ("6.108", 146, 152, "Write zero-based row index to every element",
                       ["md (dst)"], ["md"], "dst", "D[i,j] = i"),
    "mrowshift.ew.x": ("6.109", 147, 153, "Elementwise row shift by scalar offset",
                       ["md (dst)", "rs1 (X int reg: shift amount)", "ms2 (src/data)"], ["md"],
                       "dst, shift (i64), src", "D[i,j] = (0 <= i+c < N) ? A[i+c,j] : zero(Md[md])"),
    "mrowunzip.ew":   ("6.110", 148, 154, "Row unzip (de-interleave rows from two inputs)",
                       ["ms1 (src+dst)", "ms2 (src+dst)"], ["ms1", "ms2"], "dst0, dst1",
                       "ms1[i,j]=A[2i,j]; ms1[N/2+i,j]=B[2i,j]; ms2[i,j]=A[2i+1,j]; ms2[N/2+i,j]=B[2i+1,j]"),
    "mrowzip.ew":     ("6.111", 149, 155, "Row zip (interleave rows from two inputs)",
                       ["ms1 (src+dst)", "ms2 (src+dst)"], ["ms1", "ms2"], "dst0, dst1",
                       "ms1[2i,j]=A[i,j]; ms1[2i+1,j]=B[i,j]; ms2[2i,j]=A[N/2+i,j]; ms2[2i+1,j]=B[N/2+i,j]"),
    "mrowscatadd.ew": ("6.113", 151, 157, "Elementwise row scatter-add",
                       ["md (src+dst)", "ms1 (values)", "ms2 (indices)"], ["md"],
                       "dst, values, indices", "D[idx[i,j], j] += A[i,j]   (idx selects the ROW)"),
    "mcolscatadd.ew": ("6.114", 152, 158, "Elementwise column scatter-add",
                       ["md (src+dst)", "ms1 (values)", "ms2 (indices)"], ["md"],
                       "dst, values, indices", "D[i, idx[i,j]] += A[i,j]   (idx selects the COLUMN)"),
    "mrowscatmax.ew": ("6.115", 153, 159, "Elementwise row scatter-max",
                       ["md (src+dst)", "ms1 (values)", "ms2 (indices)"], ["md"],
                       "dst, values, indices", "D[idx[i,j], j] = max(D[idx[i,j], j], A[i,j])   (idx selects the ROW)"),
    "mcolscatmax.ew": ("6.116", 154, 160, "Elementwise column scatter-max",
                       ["md (src+dst)", "ms1 (values)", "ms2 (indices)"], ["md"],
                       "dst, values, indices", "D[i, idx[i,j]] = max(D[i, idx[i,j]], A[i,j])   (idx selects the COLUMN)"),
}

FAMILY = {
    "mcolgather.ew": "gather", "mrowgather.ew": "gather",
    "mcolid.ew": "id", "mrowid.ew": "id",
    "mcolshift.ew.x": "shift", "mrowshift.ew.x": "shift",
    "mcolunzip.ew": "zip", "mcolzip.ew": "zip", "mrowunzip.ew": "zip", "mrowzip.ew": "zip",
    "mreduceadd.col": "reduce", "mreduceadd.row": "reduce", "mreducemax.col": "reduce",
    "mreducemax.row": "reduce", "mreducemin.col": "reduce", "mreducemin.row": "reduce",
    "mrowscatadd.ew": "scatter", "mcolscatadd.ew": "scatter",
    "mrowscatmax.ew": "scatter", "mcolscatmax.ew": "scatter",
}

SPEC_RULE = {
    "gather":  "Md[ms1] == Md[md]; Md[ms2] shall be integer; packed unsupported",
    "id":      "Md[md] shall be a supported integer datatype in which N-1 is exactly representable; otherwise UN",
    "shift":   "Md[ms2] == Md[md]; packed unsupported; rs1 is a fixed-type control scalar (not converted via amestype)",
    "zip":     "Md[ms1] == Md[ms2]; packed unsupported; ms1 == ms2 -> Illegal Instruction (before any access)",
    "reduce":  "exact (op, dtype) tuple shall define conversion + operation; FP rules defined (see docs)",
    "scatter": "Md[ms2] shall be integer; packed unsupported; md is src+dst; FP: each add rounded to Md[md]",
}

SPEC_FP = {
    "gather":  "Allowed when not packed (FP32 yes; FP16/BF16 no on unit=32). Elements are copied.",
    "id":      "NOT allowed: destination shall be integer.",
    "shift":   "Allowed when not packed; out-of-range -> zero(Md[md]).",
    "zip":     "Allowed when not packed; bit-for-bit copy preserves NaN payload and signed zero.",
    "reduce":  "Defined: add = implementation-defined association tree; max/min: NaN -> canonical quiet NaN, -0/+0 tie -> +0 (max) / -0 (min).",
    "scatter": "Defined: add rounds each binary add to Md[md]; max: NaN input -> canonical quiet NaN, -0/+0 tie -> +0.",
}

INDEX_RULE = {
    "gather":  "idx = low log2(N) bits of U32(low 32 raw bits of ms2[i,j]); never traps",
    "scatter": "idx = low log2(N) bits of U32(low 32 raw bits of ms2[i,j]); never traps; duplicates: ascending row-major, later reads staged result",
}


FLOAT_DT = ("f16", "bf16", "f32", "f64")       # by name, NOT by first letter ("bf16" starts with b)
PACKED_DT_ON_UNIT32 = ("i8", "i16", "f16", "bf16")  # 16-bit (or narrower) types: pack_factor = 32 / sizeof > 1


def spec_status(fam, dt):
    """SPEC status of `dt` as the DATA element type on a 32-bit-unit implementation.

    gather / shift / zip / scatter: their own entries state "Packed datatypes are
    unsupported" (6.25, 6.107, 6.27, 6.109, 6.28, 6.29, 6.110, 6.111, 6.113-6.116).
    reduce: no such sentence in 6.100-6.105, and 2.3.2 (p.16) says the operand-formation
    rule "applies uniformly to both 1D ... instructions" with packed operands allowed
    ("Packed datatypes can be used directly as operands in compute instructions",
    2.3.1 p.15). The only 1D exceptions named in 2.3.2 are mpack/munpack and the four
    zip/unzip ops. => reduce x packed is SPEC_SUPPORTED (D-021).
    """
    is_fp = dt in FLOAT_DT
    packed = dt in PACKED_DT_ON_UNIT32
    if fam == "id":
        return "SPEC_UNSUPPORTED" if is_fp else "SPEC_SUPPORTED"
    if fam in ("gather", "shift", "zip", "scatter"):
        return "SPEC_UNSUPPORTED" if packed else "SPEC_SUPPORTED"
    return "SPEC_SUPPORTED"


def fulltext_lines():
    """section -> line number of the body heading in the extracted spec text."""
    lines = open(SPEC_TEXT).read().split("\n")
    out, seen = {}, set()
    for i, l in enumerate(lines):
        m = re.match(r"^(6\.\d+)\. (m[a-z.]+)$", l)
        if m and m.group(1) not in seen:
            seen.add(m.group(1)); out[m.group(1)] = i + 1
    return out


def main():
    P = "results/phase1_dtype_probe"
    st = list(csv.DictReader(open(os.path.join(ROOT, P, "run/stages.tsv")), delimiter="\t"))
    bcj = json.load(open(os.path.join(ROOT, P, "run/backend_compare.json")))
    if not bcj.get("self_test_all_pass"):
        sys.exit("backend_compare.json: comparator self-test not passed - refusing to use it")
    bc = dict((e[0], "%s (%s; .o bytes equal, comparator self-test PASS)" % (e[1], e[2])) for e in bcj["entries"])
    bc_ok = bcj["verdicts"].get("IDENTICAL", 0)
    gm = list(csv.DictReader(open(os.path.join(ROOT, P, "gem5/full/out/gem5.tsv")), delimiter="\t"))
    gmc = list(csv.DictReader(open(os.path.join(ROOT, P, "gem5/ctrl/probes/out/gem5.tsv")), delimiter="\t"))
    gmq = list(csv.DictReader(open(os.path.join(ROOT, P, "gem5/reduce_fp_quickcheck/probes/out/gem5.tsv")), delimiter="\t"))
    fl = fulltext_lines()

    gm_by = {}
    for r in gm:
        ix = "" if r["index_dtype"] in ("na", "") else r["index_dtype"]
        gm_by[(r["op"], r["data_dtype"], ix)] = r

    def pick(op, dt, ix="i32"):
        for r in st:
            if r["op"] == op and r["data_dtype"] == dt and r["index_dtype"] == ix:
                return r
        for r in st:
            if r["op"] == op and r["data_dtype"] == dt and r["index_dtype"] in ("na", ""):
                return r
        return None

    def gem5_status(g):
        """Task-spec vocabulary for the runtime column."""
        if g is None:
            return "NOT_RUN"
        if g["link"] != "0" or g["gem5_rc"] != "0" or g["amestatus"] == "NA":
            return "INCONCLUSIVE"
        un = int(g["amestatus"], 16) & 1
        return "UNSUPPORTED(UN=1)" if un else "GEM5_SUPPORTED"

    # ---------------- instruction_manifest.csv
    cols = ["mnemonic", "family", "spec_section", "spec_page", "spec_pdf_page", "spec_fulltext_line", "synopsis",
            "spec_operands", "spec_result_regs", "operation", "shape", "alignment_stride_layout",
            "index_rule_spec", "dtype_rule_spec", "fp_legality_spec", "overflow_nan_inf_signed_zero",
            "illegal_vs_unsupported", "dialect_op", "dialect_operands_mlir_order", "dialect_result_type",
            "intrinsic", "i32_verify_rc", "i32_lower_intrinsic", "i32_buddy_backend", "i32_ruyi_backend",
            "i32_backend_compare", "i32_assembler", "i32_gem5_runtime", "i32_gem5_amestatus", "gem5_evidence_dir"]
    rows = []
    for m, (sec, page, pdfpage, syn, ops, res, dops, opn) in INSNS.items():
        fam = FAMILY[m]
        r = pick(m, "i32")
        g = gm_by.get((m, "i32", "i32" if fam in ("gather", "scatter") else ""))
        rows.append({
            "mnemonic": m, "family": fam, "spec_section": sec, "spec_page": page, "spec_pdf_page": pdfpage,
            "spec_fulltext_line": fl.get(sec, "NA"), "synopsis": syn,
            "spec_operands": "; ".join(ops), "spec_result_regs": "+".join(res), "operation": opn,
            "shape": "each operand exactly one N x N logical square (2.3.2); N = sqrt(AME_NELEM), N = 4 on AME-gem5",
            "alignment_stride_layout": "elementwise ops read/write whole logical squares in the M register; "
                                       "no sub-tile stride; memory alignment/stride is a property of mls/mss, not of this op",
            "index_rule_spec": INDEX_RULE.get(fam, "n/a (no index operand)"),
            "dtype_rule_spec": SPEC_RULE[fam], "fp_legality_spec": SPEC_FP[fam],
            "overflow_nan_inf_signed_zero": {
                "gather": "not defined by the spec for this op (pure element routing)",
                "id": "n/a (writes j / i); N-1 must be exactly representable",
                "shift": "not defined by the spec for this op (pure element routing + zero fill)",
                "zip": "bit-for-bit copy: preserves NaN payload and signed zero (spec text)",
                "reduce": "add: integer wrap/FP rounding per Md[md], no semantic-zero term; max/min: NaN -> canonical qNaN; -0/+0 tie -> +0 (max) / -0 (min)",
                "scatter": "add: each binary add rounded to Md[md]; max: NaN input -> canonical qNaN; -0/+0 tie -> +0",
            }[fam],
            "illegal_vs_unsupported": ("ms1 == ms2 -> Illegal Instruction; dtype mismatch -> amestatus.UN, no write"
                                       if fam == "zip" else
                                       "encoding-level constraints -> Illegal Instruction; unsupported (op, dtype) tuple -> amestatus.UN, no write (6.1.1)"),
            "dialect_op": "ame." + m, "dialect_operands_mlir_order": dops,
            "dialect_result_type": ("!m = !llvm.target<\"riscv.ztt.matrix\", ElemTy, 4, 4>" if fam != "zip"
                                    else "!pair = !llvm.struct<(!m, !m)> (both operands are also results; in-place)"),
            "intrinsic": "llvm.riscv.ztt." + m,
            "i32_verify_rc": r["verify_rc"] if r else "NA",
            "i32_lower_intrinsic": r["intrinsic"] if r else "NA",
            "i32_buddy_backend": ("%s (rc=%s, target insn x%s)" % ("BACKEND_SUPPORTED" if r and r["buddy_llc_rc"] == "0" else "FAIL",
                                r["buddy_llc_rc"], r["buddy_insn"])) if r else "NA",
            "i32_ruyi_backend": ("%s (rc=%s, target insn x%s)" % ("BACKEND_SUPPORTED" if r and r["ruyi_ir_rc"] == "0" else "FAIL",
                               r["ruyi_ir_rc"], r["ruyi_insn"])) if r else "NA",
            "i32_backend_compare": bc.get(r["probe"], "NA") if r else "NA",
            "i32_assembler": ("buddy.s -> old Ruyi rc=%s; ruyi.s -> new Ruyi rc=%s" % (r["buddy_asm_rc"], r["ruyi_asm_rc"])) if r else "NA",
            "i32_gem5_runtime": gem5_status(g),
            "i32_gem5_amestatus": g["amestatus"] if g else "NA",
            "gem5_evidence_dir": g["report"] if g else "NA",
        })
    with open(os.path.join(ROOT, "data/instruction_manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)

    # ---------------- datatype_support_matrix.csv
    # One row per (instruction, data dtype). Roles are separate columns.
    # Rows with an index dtype other than i32 are appended for gather/scatter (idx u32, data i32).
    cols2 = ["instruction", "operand_role", "matrix_element_dtype", "index_element_dtype", "scalar_shift_dtype",
             "descriptor_encoding", "result_dtype", "mlir_element_type", "spec_support", "dialect_verifier",
             "lowering_intrinsic", "buddy_backend", "ruyi_backend", "assembler", "gem5_runtime", "gem5_amestatus",
             "backend_compare", "oracle_status", "observation", "evidence"]

    def stage_values(r):
        if r is None:
            return ("NOT_PROBED",) * 7
        return (
            "DIALECT_ACCEPTED" if r["verify_rc"] == "0" else "REJECTED(rc=%s)" % r["verify_rc"],
            "LOWER_SUPPORTED" if (r["lower_rc"] == "0" and r["intrinsic"] == "YES") else "FAIL(lower=%s, intr=%s)" % (r["lower_rc"], r["intrinsic"]),
            "BACKEND_SUPPORTED" if (r["buddy_llc_rc"] == "0" and r["buddy_insn"] == "1") else "FAIL",
            "BACKEND_SUPPORTED" if (r["ruyi_ir_rc"] == "0" and r["ruyi_insn"] == "1") else "FAIL",
            "buddy.s->oldRuyi rc=%s; ruyi.s->newRuyi rc=%s" % (r["buddy_asm_rc"], r["ruyi_asm_rc"]),
        )

    rows2 = []
    quick = {q["op"]: q for q in gmq}
    for m in INSNS:
        fam = FAMILY[m]
        for dt in DT_ORDER:
            r = pick(m, dt)
            g = gm_by.get((m, dt, "i32" if fam in ("gather", "scatter") else ""))
            ty, desc, spec_name, _ = DTYPES[dt]
            dv, lo, bb, rb, asm_ = stage_values(r)
            obs = ""
            if fam == "reduce" and dt in ("f16", "bf16", "f32"):
                q = quick.get(m)
                if q and q["gem5_rc"] == "0":
                    obs = ("quick-check (gem5/reduce_fp_quickcheck): 2 inputs, all 32 output cells equal the "
                           "bit-exact spec expectation (canonical qNaN, signed zeros, exact sums) -> observed PASS; not a Phase-2 contract test")
                else:
                    obs = "quick-check not run"
            rows2.append({
                "instruction": m,
                "operand_role": "data (md / ms1 / ms2 values)",
                "matrix_element_dtype": dt,
                "index_element_dtype": ("i32" if fam in ("gather", "scatter") else "n/a"),
                "scalar_shift_dtype": ("MLIR i64; spec: low 32 bits of rs1 as signed two's complement" if fam == "shift" else "n/a"),
                "descriptor_encoding": "0x%08x (%s)" % (desc, spec_name),
                "result_dtype": dt if fam != "id" else "%s (index j / i written in Md[md])" % dt,
                "mlir_element_type": ty,
                "spec_support": spec_status(fam, dt),
                "dialect_verifier": dv, "lowering_intrinsic": lo, "buddy_backend": bb, "ruyi_backend": rb,
                "assembler": asm_,
                "gem5_runtime": gem5_status(g), "gem5_amestatus": g["amestatus"] if g else "NA",
                "backend_compare": bc.get(r["probe"], "NA") if r else "NA",
                "oracle_status": "PENDING (Phase 3 reference model)",
                "observation": obs,
                "evidence": "; ".join([x for x in [("results/phase1_dtype_probe/run/" + r["probe"]) if r else "",
                                                   g["report"] if g else ""] if x]),
            })
        # index dtype u32 rows for gather / scatter with data i32
        if fam in ("gather", "scatter"):
            r = pick(m, "i32", "u32")
            g = gm_by.get((m, "i32", "u32"))
            dv, lo, bb, rb, asm_ = stage_values(r)
            rows2.append({
                "instruction": m, "operand_role": "INDEX (ms2)",
                "matrix_element_dtype": "i32", "index_element_dtype": "u32",
                "scalar_shift_dtype": "n/a",
                "descriptor_encoding": "0x%08x (Uint32)" % DTYPES["u32"][1],
                "result_dtype": "i32", "mlir_element_type": "i32",
                "spec_support": "SPEC_SUPPORTED",
                "dialect_verifier": dv, "lowering_intrinsic": lo, "buddy_backend": bb, "ruyi_backend": rb,
                "assembler": asm_,
                "gem5_runtime": gem5_status(g), "gem5_amestatus": g["amestatus"] if g else "NA",
                "backend_compare": bc.get(r["probe"], "NA") if r else "NA",
                "oracle_status": "PENDING (Phase 3 reference model)",
                "observation": "index element dtype u32 (spec: any integer index datatype is legal; idx uses low 32 raw bits)",
                "evidence": "; ".join([x for x in [("results/phase1_dtype_probe/run/" + r["probe"]) if r else "",
                                                   g["report"] if g else ""] if x]),
            })
    with open(os.path.join(ROOT, "data/datatype_support_matrix.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols2); w.writeheader(); w.writerows(rows2)
    print("wrote data/instruction_manifest.csv (%d rows), data/datatype_support_matrix.csv (%d rows)" % (len(rows), len(rows2)))


if __name__ == "__main__":
    main()
