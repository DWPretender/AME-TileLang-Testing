#!/usr/bin/env python3
"""Phase 1: reduce + FP quick observation (not a Phase-2 test).

Purpose
  gem5 reports amestatus.UN = 0 for every (reduce, dtype) tuple, including the
  packed FP16 / BF16 ones the spec is silent about.  UN = 0 only means "tuple
  accepted".  This probe records what gem5 actually writes for three inputs so
  the Phase-1 record can say "observed spec-shaped" or "observed divergent"
  instead of guessing.  It is a one-off observation and does not replace the
  instruction-specific test plans of Phase 2.

Inputs (4x4, row-major), identical in every column so that column reduces and
  row reduces are both easy to predict:
  A: row r = value a[r]  with a = [1, NaN, -0, +0]
       col-reduce over {1, NaN, -0, +0}  -> spec: canonical quiet NaN (any op)
       row-reduce of row r               -> 4*a[r] for add, a[r] for max/min
                                            (row 1 = NaN -> canonical qNaN)
  Square 1 (elements 16..31) only exists for a packed type (FP16 / BF16: pack_factor 2 on
AME-gem5).  Spec 2.3.2 (p.17): "reduction instructions apply their documented N x N
transformation independently to each of the N_sq logical squares".  Square 1 uses
mirrored data so that a wrong square mapping is visible:
  A square 1: rows [+0, -0, NaN, 1]   B square 1: rows [16, 8, 4, 2]
For a unit-sized type (FP32) square 1 is not a logical square of the operand and its
output cells are expected to be left untouched (dst_init = 0); that is recorded, not judged.
B: row r = value b[r]  with b = [2, 4, 8, 16]
       col-reduce  -> add: 30, max: 16, min: 2      (exact in f16/bf16/f32)
       row-reduce  -> add: 4*b[r] = [8,16,32,64], max/min: b[r]
The raw bit patterns are written out per dtype explicitly; no bit twiddling.
"""
import json
import os

DT = {
    "f16":  (0x14300110, "uint16_t", 16),
    "bf16": (0x20300110, "uint16_t", 16),
    "f32":  (0x20300120, "uint32_t", 32),
}
OPS = ["mreduceadd.col", "mreduceadd.row", "mreducemax.col", "mreducemax.row",
       "mreducemin.col", "mreducemin.row"]

# raw patterns, one per row, per dtype
VAL = {
    "f16":  {"1": "0x3c00", "nan": "0x7e00", "n0": "0x8000", "p0": "0x0000",
             "2": "0x4000", "4": "0x4080", "8": "0x4200", "16": "0x4c00"},
    "bf16": {"1": "0x3f80", "nan": "0x7fc0", "n0": "0x8000", "p0": "0x0000",
             "2": "0x4000", "4": "0x4080", "8": "0x4100", "16": "0x4180"},
    "f32":  {"1": "0x3f800000u", "nan": "0x7fc00000u", "n0": "0x80000000u", "p0": "0x00000000u",
             "2": "0x40000000u", "4": "0x40800000u", "8": "0x41000000u", "16": "0x41800000u"},
}


def rows(v, keys):
    return ",\n    ".join(", ".join([v[k]] * 4) for k in keys)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    G = a.out
    os.makedirs(G, exist_ok=True)
    made = []
    for dt, (desc, ty, bits) in DT.items():
        v = VAL[dt]
        # self-check: every literal has exactly bits/4 hex digits (the reason
        # the earlier inline generator went wrong was a wrong-width literal)
        for k, lit in v.items():
            digits = lit.rstrip("u")[2:]
            assert len(digits) == bits // 4, (dt, k, lit)
        for op in OPS:
            name = "%s.data_%s" % (op, dt)
            d = os.path.join(G, "probes", name)
            os.makedirs(d, exist_ok=True)
            mlir = (
                '// Phase-1 reduce+FP quick observation: %s data=%s\n'
                '!m = !llvm.target<"riscv.ztt.matrix", %s, 4, 4>\n'
                'module {\n'
                '  func.func @probe_reduce(%%dst_ptr: !llvm.ptr, %%src_ptr: !llvm.ptr, %%out_ptr: !llvm.ptr) {\n'
                '    %%desc = arith.constant %d : i64\n'
                '    %%du = llvm.mlir.undef : !m\n'
                '    %%dt = ame.msettyp %%du, %%desc : (!m, i64) -> !m\n'
                '    %%dst = ame.mls.rm %%dt, %%dst_ptr : (!m, !llvm.ptr) -> !m\n'
                '    %%u = llvm.mlir.undef : !m\n'
                '    %%t = ame.msettyp %%u, %%desc : (!m, i64) -> !m\n'
                '    %%src = ame.mls.rm %%t, %%src_ptr : (!m, !llvm.ptr) -> !m\n'
                '    %%r = ame.%s %%dst, %%src : (!m, !m) -> !m\n'
                '    ame.mss.rm %%r, %%out_ptr : (!m, !llvm.ptr) -> ()\n'
                '    return\n'
                '  }\n'
                '  func.func @ame_test_acquire() -> i64 {\n'
                '    %%zero = arith.constant 0 : i64\n'
                '    %%owner = ame.acquire %%zero : (i64) -> i64\n'
                '    return %%owner : i64\n'
                '  }\n'
                '  func.func @ame_test_release() {\n'
                '    ame.release : () -> ()\n'
                '    return\n'
                '  }\n'
                '}\n' % (op, dt, dt, desc, op))
            open(os.path.join(d, "input.with-ownership.mlir"), "w").write(mlir)
            check = CHECK_TMPL % {
                "ty": ty,
                "row_a": rows(v, ["1", "nan", "n0", "p0"]),
                "row_b": rows(v, ["2", "4", "8", "16"]),
                "row_a2": rows(v, ["p0", "n0", "nan", "1"]),
                "row_b2": rows(v, ["16", "8", "4", "2"]),
                "fmt": "%04x" if bits == 16 else "%08x",
            }
            open(os.path.join(d, "check.c"), "w").write(check)
            made.append({"dir": name, "op": op, "data_dtype": dt, "index_dtype": "",
                         "n_in": 2, "n_out": 1})
    json.dump(made, open(os.path.join(G, "probes", "gem5_probe_index.json"), "w"), indent=1)
    print("reduce quick-observation probes: %d" % len(made))


CHECK_TMPL = r'''#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_reduce_fp_quickcheck";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_reduce(%(ty)s *, %(ty)s *, %(ty)s *);
/* A: every column of row r holds a[r], a = [1, NaN, -0, +0] */
_Alignas(16) static %(ty)s src_a[32] = {
    %(row_a)s,   /* logical square 0 */
    %(row_a2)s}; /* logical square 1 (packed slot 1; ignored by a unit-sized type) */
/* B: every column of row r holds b[r], b = [2, 4, 8, 16] */
_Alignas(16) static %(ty)s src_b[32] = {
    %(row_b)s,   /* logical square 0 */
    %(row_b2)s}; /* logical square 1 */
_Alignas(16) static %(ty)s dst_init[32];  /* md pre-state; reduce overwrites every cell */
_Alignas(16) static %(ty)s out_a[32], out_b[32];

static void run(const char *name, %(ty)s *src, %(ty)s *out)
{
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_reduce(dst_init, src, out);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %%0, 0x800" : "=r"(st) :: "memory");
    fprintf(stderr, "RESULT %%s AMESTATUS=0x%%016llx\n", name, (unsigned long long)st);
    for (int sq = 0; sq < 2; ++sq) {
        for (int r = 0; r < 4; ++r) {
            fprintf(stderr, "  sq%%d row%%d:", sq, r);
            for (int c = 0; c < 4; ++c)
                fprintf(stderr, " %(fmt)s", out[16 * sq + 4 * r + c]);
            fprintf(stderr, "\n");
        }
    }
}

int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "FAIL acquire\n");
        return 2;
    }
    run("A", src_a, out_a);
    run("B", src_b, out_b);
    ame_test_release();
    return 0;
}
'''

if __name__ == "__main__":
    main()
