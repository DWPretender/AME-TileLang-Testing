#!/usr/bin/env python3
"""Phase 1: generate minimal per-op / per-dtype MLIR probes.

Each probe is a self-contained function that
  msettyp -> mls.rm (operands) -> ONE R7 op -> mss.rm (results)
for exactly one data element type and (for gather/scatter) one index
element type.

Op spelling and result shape are taken from the 20 hand-written R7 probes in
baseline_snapshot/handwritten_mlir (read-only).  The operand ORDER follows the
Ztt v0.6 mnemonic order (md, ms1, ms2), which the Buddy lowering maps
positionally: the 2nd MLIR operand -> ms1, the 3rd -> ms2.  This was confirmed
on AME-gem5 for the scatter ops by a behavioural discrimination probe
(results/phase1_dtype_probe/gem5/operand_order): the dialect order is
(dst, values, indices).  NOTE: the historical hand-written probes 6.113-6.116
write (dst, indices, values), i.e. ms1/ms2 swapped w.r.t. the spec; that is
invisible with i32 operands and is NOT copied here.

This script only *writes* MLIR text.  It does not run any toolchain.
"""
import argparse
import json
import os

# ---------------------------------------------------------------------------
# Datatype descriptor encodings, Ztt v0.6 section 2.4.2 / 2.4.3
#   integer : [31]=0 [30]=sign [29]=sat [28:27]=rnd [26:9]=0 [8]=0 [7:0]=size
#   float   : [31]=0 [30:26]=exp [25:22]=rnd(RNE=0000) [21]=Inf [20]=Denorm
#             [19:9]=0 [8]=1 [7:0]=size
# ---------------------------------------------------------------------------
INT = lambda sign, size: (sign << 30) | (size & 0xFF)
FP = lambda exp, size: (exp << 26) | (0b0000 << 22) | (1 << 21) | (1 << 20) | (1 << 8) | (size & 0xFF)

# name -> (mlir element type, descriptor, spec name, spec section)
DTYPES = {
    "i32":  ("i32", INT(1, 32), "Int32", "2.4.2 Table 3"),
    "u32":  ("i32", INT(0, 32), "Uint32", "2.4.2 Table 3"),
    "i8":   ("i8",  INT(1, 8),  "Int8",   "2.4.2 Table 3"),
    "i16":  ("i16", INT(1, 16), "Int16",  "2.4.2 Table 3"),
    "i64":  ("i64", INT(1, 64), "Int64",  "2.4.2 Table 3"),
    "f16":  ("f16", FP(5, 16),  "FP16",   "2.4.3 Table 5"),
    "bf16": ("bf16", FP(8, 16), "BF16",   "2.4.3 Table 5"),
    "f32":  ("f32", FP(8, 32),  "FP32",   "2.4.3 Table 5"),
    "f64":  ("f64", FP(11, 64), "FP64",   "2.4.3 Table 5"),
}

# Op table: operand order as in the hand-written probes
#   role "d" = data matrix  (element type = data dtype)
#   role "x" = index matrix  (element type = index dtype)
#   role "s" = scalar shift amount (i64)
OPS = {
    "mcolgather.ew":  dict(args=[("dst", "d"), ("src", "d"), ("indices", "x")], res=1, sec="6.25", fam="gather"),
    "mcolid.ew":      dict(args=[("dst", "d")], res=1, sec="6.26", fam="id"),
    "mcolshift.ew.x": dict(args=[("dst", "d"), ("shift", "s"), ("src", "d")], res=1, sec="6.27", fam="shift"),
    "mcolunzip.ew":   dict(args=[("dst0", "d"), ("dst1", "d")], res=2, sec="6.28", fam="zip"),
    "mcolzip.ew":     dict(args=[("dst0", "d"), ("dst1", "d")], res=2, sec="6.29", fam="zip"),
    "mreduceadd.col": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.100", fam="reduce"),
    "mreduceadd.row": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.101", fam="reduce"),
    "mreducemax.col": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.102", fam="reduce"),
    "mreducemax.row": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.103", fam="reduce"),
    "mreducemin.col": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.104", fam="reduce"),
    "mreducemin.row": dict(args=[("dst", "d"), ("src", "d")], res=1, sec="6.105", fam="reduce"),
    "mrowgather.ew":  dict(args=[("dst", "d"), ("src", "d"), ("indices", "x")], res=1, sec="6.107", fam="gather"),
    "mrowid.ew":      dict(args=[("dst", "d")], res=1, sec="6.108", fam="id"),
    "mrowshift.ew.x": dict(args=[("dst", "d"), ("shift", "s"), ("src", "d")], res=1, sec="6.109", fam="shift"),
    "mrowunzip.ew":   dict(args=[("dst0", "d"), ("dst1", "d")], res=2, sec="6.110", fam="zip"),
    "mrowzip.ew":     dict(args=[("dst0", "d"), ("dst1", "d")], res=2, sec="6.111", fam="zip"),
    "mrowscatadd.ew": dict(args=[("dst", "d"), ("values", "d"), ("indices", "x")], res=1, sec="6.113", fam="scatter"),
    "mcolscatadd.ew": dict(args=[("dst", "d"), ("values", "d"), ("indices", "x")], res=1, sec="6.114", fam="scatter"),
    "mrowscatmax.ew": dict(args=[("dst", "d"), ("values", "d"), ("indices", "x")], res=1, sec="6.115", fam="scatter"),
    "mcolscatmax.ew": dict(args=[("dst", "d"), ("values", "d"), ("indices", "x")], res=1, sec="6.116", fam="scatter"),
}

FAMS_WITH_INDEX = ("gather", "scatter")


def render(op, data, index):
    ty, desc, name, _sec = DTYPES[data]
    o = OPS[op]
    has_index = o["fam"] in FAMS_WITH_INDEX
    xty, xdesc, xname = (DTYPES[index][:3] if has_index else (None, None, None))
    same_ty = (not has_index) or (xty == ty and xdesc == desc)
    L = []
    L.append("// Phase-1 dtype probe: ame.%s  data=%s  index=%s" % (op, data, index if has_index else "n/a"))
    L.append('!m = !llvm.target<"riscv.ztt.matrix", %s, 4, 4>' % ty)
    distinct_index = has_index and (xty != ty or xdesc != desc)
    if distinct_index:
        L.append('!mx = !llvm.target<"riscv.ztt.matrix", %s, 4, 4>' % xty)
    if o["res"] == 2:
        L.append('!pair = !llvm.struct<(!m, !m)>')
    L.append("")
    L.append("module {")
    params = ["      %%%s_ptr: !llvm.ptr" % n for n, _ in o["args"] if _ != "s"]
    params += ["      %%out%d_ptr: !llvm.ptr" % r for r in range(o["res"])]
    L.append("  func.func @probe_%s(" % op.replace(".", "_"))
    L.append(",\n".join(params))
    L.append("  ) {")
    L.append("    %%desc = arith.constant %d : i64  // %s 0x%08x" % (desc, name, desc))
    if has_index and xdesc != desc:
        L.append("    %%xdesc = arith.constant %d : i64  // %s 0x%08x" % (xdesc, xname, xdesc))
    for n, role in o["args"]:
        if role == "s":
            continue
        t = "!mx" if (role == "x" and distinct_index) else "!m"
        dv = "%xdesc" if (role == "x" and distinct_index) else "%desc"
        L.append("    %%%s_u = llvm.mlir.undef : %s" % (n, t))
        L.append("    %%%s_t = ame.msettyp %%%s_u, %s : (%s, i64) -> %s" % (n, n, dv, t, t))
        L.append("    %%%s = ame.mls.rm %%%s_t, %%%s_ptr : (%s, !llvm.ptr) -> %s" % (n, n, n, t, t))
    if any(r == "s" for _, r in o["args"]):
        L.append("    %shift = arith.constant 1 : i64")
    tys = ["i64" if r == "s" else ("!mx" if (r == "x" and distinct_index) else "!m") for _, r in o["args"]]
    opnds = ["%shift" if r == "s" else "%%%s" % n for n, r in o["args"]]
    res_ty = "!pair" if o["res"] == 2 else "!m"
    L.append("    %%result = ame.%s %s : (%s) -> %s" % (op, ", ".join(opnds), ", ".join(tys), res_ty))
    if o["res"] == 2:
        L.append("    %result0 = llvm.extractvalue %result[0] : !pair")
        L.append("    %result1 = llvm.extractvalue %result[1] : !pair")
        L.append("    ame.mss.rm %result0, %out0_ptr : (!m, !llvm.ptr) -> ()")
        L.append("    ame.mss.rm %result1, %out1_ptr : (!m, !llvm.ptr) -> ()")
    else:
        L.append("    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()")
    L.append("    return")
    L.append("  }")
    L.append("}")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--dtypes", default="i32,u32,f16,bf16,f32")
    ap.add_argument("--index-dtypes", default="i32")
    ap.add_argument("--ops", default=",".join(OPS))
    a = ap.parse_args()
    dtypes = [d for d in a.dtypes.split(",") if d]
    idts = [d for d in a.index_dtypes.split(",") if d]
    ops = [o for o in a.ops.split(",") if o]
    os.makedirs(a.out, exist_ok=True)
    idx = []
    for op in ops:
        has_index = OPS[op]["fam"] in FAMS_WITH_INDEX
        for dt in dtypes:
            for idt in (idts if has_index else [""]):
                fn = "%s.data_%s" % (op, dt) + (".idx_%s" % idt if has_index else "") + ".mlir"
                with open(os.path.join(a.out, fn), "w") as f:
                    f.write(render(op, dt, idt or "i32"))
                idx.append({"file": fn, "op": op, "spec_section": OPS[op]["sec"], "family": OPS[op]["fam"],
                            "data_dtype": dt, "data_descriptor": "0x%08x" % DTYPES[dt][1],
                            "index_dtype": idt,
                            "index_descriptor": ("0x%08x" % DTYPES[idt][1]) if has_index else ""})
    with open(os.path.join(a.out, "probe_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print("wrote %d probes to %s" % (len(idx), a.out))


if __name__ == "__main__":
    main()
