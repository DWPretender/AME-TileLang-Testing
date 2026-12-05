#!/usr/bin/env python3
"""Phase 1: gem5 runtime probe builder.

For every (op, data dtype) probe this script
  1. appends the ownership helpers (ame.acquire / ame.release) used by the
     historical hand-written probes to the MLIR probe,
  2. writes a check.c following the historical contract
     (ztt_target / ztt_expected_mcause / verify_generated),
  3. writes the per-probe build+run script input list.

It only writes text files under the new workspace.  The actual compile /
gem5 run is done by run_gem5_probe.sh.
"""
import argparse
import json
import os

OPS = json.load(open(os.path.join(os.path.dirname(__file__), "ops_table.json"))) \
    if os.path.exists(os.path.join(os.path.dirname(__file__), "ops_table.json")) else None

# operand roles and pointer counts (must match gen_dtype_probe.py)
OP_SIGNATURES = {
    "mcolgather.ew":  (["dst", "src", "indices"], 1),
    "mcolid.ew":      (["dst"], 1),
    "mcolshift.ew.x": (["dst", "src"], 1),
    "mcolunzip.ew":   (["dst0", "dst1"], 2),
    "mcolzip.ew":     (["dst0", "dst1"], 2),
    "mreduceadd.col": (["dst", "src"], 1),
    "mreduceadd.row": (["dst", "src"], 1),
    "mreducemax.col": (["dst", "src"], 1),
    "mreducemax.row": (["dst", "src"], 1),
    "mreducemin.col": (["dst", "src"], 1),
    "mreducemin.row": (["dst", "src"], 1),
    "mrowgather.ew":  (["dst", "src", "indices"], 1),
    "mrowid.ew":      (["dst"], 1),
    "mrowshift.ew.x": (["dst", "src"], 1),
    "mrowunzip.ew":   (["dst0", "dst1"], 2),
    "mrowzip.ew":     (["dst0", "dst1"], 2),
    "mrowscatadd.ew": (["dst", "values", "indices"], 1),
    "mcolscatadd.ew": (["dst", "values", "indices"], 1),
    "mrowscatmax.ew": (["dst", "values", "indices"], 1),
    "mcolscatmax.ew": (["dst", "values", "indices"], 1),
}

OWNERSHIP_MLIR = '''
  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}
'''


def check_c(op, func, inputs, nout):
    args_in = ", ".join("uint32_t *" for _ in range(len(inputs) + nout))
    decl = "extern void %s(%s);" % (func, args_in)
    arrays = []
    for i, name in enumerate(inputs):
        arrays.append("_Alignas(16) static uint32_t ztt_input_%s[16] = {%s};"
                      % (name, ", ".join("0x%08xU" % ((i * 37 + j * 11 + 1) & 0xffffffff) for j in range(16))))
    outs = ["_Alignas(16) static uint32_t ztt_output_%d[16] = {0};" % r for r in range(nout)]
    call_args = ", ".join("ztt_input_%s" % n for n in inputs) + ", " + ", ".join("ztt_output_%d" % r for r in range(nout))
    body = '''#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_dtype_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
%s
%s
%s
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "FAIL acquire owner=0x%%016llx\\n", (unsigned long long)owner);
        return 2;
    }
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    %s(%s);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %%0, 0x800" : "=r"(st) :: "memory");
    ame_test_release();
    /* Report, do not judge: Phase 1 only asks whether gem5 accepts the tuple. */
    fprintf(stderr, "AMESTATUS=0x%%016llx\\n", (unsigned long long)st);
    return 0;
}
''' % (decl, "\n".join(arrays), "\n".join(outs), func, call_args)
    return body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="directory of *.mlir probes from gen_dtype_probe.py")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    idx = json.load(open(os.path.join(a.src, "probe_index.json")))
    os.makedirs(a.out, exist_ok=True)
    made = []
    for e in idx:
        op = e["op"]; dt = e["data_dtype"]
        base = os.path.basename(e["file"])[:-5]
        inputs, nout = OP_SIGNATURES[op]
        mlir = open(os.path.join(a.src, e["file"])).read()
        # insert ownership helpers before the closing brace of the module
        assert mlir.rstrip().endswith("}")
        mlir_ow = mlir.rstrip()[:-1] + OWNERSHIP_MLIR
        d = os.path.join(a.out, base); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "input.with-ownership.mlir"), "w").write(mlir_ow)
        open(os.path.join(d, "check.c"), "w").write(check_c(op, "probe_" + op.replace(".", "_"), inputs, nout))
        made.append({"dir": base, "op": op, "data_dtype": dt, "index_dtype": e["index_dtype"], "n_in": len(inputs), "n_out": nout})
    json.dump(made, open(os.path.join(a.out, "gem5_probe_index.json"), "w"), indent=1)
    print("wrote %d gem5 probe dirs to %s" % (len(made), a.out))


if __name__ == "__main__":
    main()
