#!/usr/bin/env python3
"""Phase 2 generator: case design -> executable probe directory.

For every case from case_builders.build_all() this writes

  <out>/cases/<case_id>/case.json           the full case record (+ input bytes)
  <out>/cases/<case_id>/input.with-ownership.mlir   the MLIR probe (incl. ownership helpers)
  <out>/cases/<case_id>/check.c             guest-side harness (historical contract)
  <out>/cases/<case_id>/inputs.json         role -> list of u32 words (authoritative input bytes)

and <out>/case_index.json.

The MLIR follows the Phase-1 template exactly (msettyp -> mls.rm -> op -> mss.rm,
plus the fixed 11-line ame_test_acquire / ame_test_release helpers inserted
before the module's closing brace).  Nothing outside --out is written.  No
toolchain is run here (see run_phase2.sh).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_base as B                                    # noqa: E402
from case_builders import build_all                        # noqa: E402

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

# combined lookup for any element dtype, data or index (i32/u32 appear in both; identical)
_ANY = dict(B.IDTYPES); _ANY.update(B.DTYPES)
DESC_OF = {k: v["desc"] for k, v in _ANY.items()}
MLIR_TY_OF = {k: v["mlir"] for k, v in _ANY.items()}
SPECNAME_OF = {k: v["spec"] for k, v in _ANY.items()}


def mlir_type_alias(elem):
    return 'i%d' % int(elem[1:])


def probe_params(c):
    """The ONE definition of the probe function signature: (in_roles, out_roles).

    MLIR parameter order == check.c call order == this tuple.  in_roles follow
    the spec/dialect operand order of the instruction (D-022 for scatter);
    out_roles are the output buffers, appended after the inputs.
    """
    fam = B.OPS[c["instruction"]]["fam"]
    if fam == "zip":
        return ["dst0", "dst1"], ["out%d" % k for k in range(2 + 2 * len(c["chain"]))]
    if fam == "scatter":
        return ["dst", "values", "indices"], ["out0"]
    if fam == "gather":
        return ["src", "indices"], ["out0"]
    if fam in ("reduce", "shift"):
        return ["src"], ["out0"]              # data square in; dst register pre-value loaded from out0
    return [], ["out0"]                       # id: no matrix input


def render_mlir(c):
    """MLIR probe text for case c (without ownership helpers).

    Uses plain f-strings; '%' is MLIR's SSA sigil here and needs no escaping.
    """
    op = c["instruction"]; o = B.OPS[op]; fam = o["fam"]
    dt = c["dtype"]; idt = c.get("index_dtype")
    ty = MLIR_TY_OF[dt]
    has_idx = fam in ("gather", "scatter")
    L = []
    L.append(f"// Phase-2 case {c['case_id']}")
    L.append(f"// {op}  data={SPECNAME_OF[dt]}" + (f"  index={SPECNAME_OF[idt]}" if has_idx else "") + f"  legality={c['legality']}")
    L.append(f'!m = !llvm.target<"riscv.ztt.matrix", {ty}, 4, 4>')
    if has_idx and MLIR_TY_OF[idt] != ty:
        L.append(f'!mx = !llvm.target<"riscv.ztt.matrix", {MLIR_TY_OF[idt]}, 4, 4>')
        idx_alias = "!mx"
    else:
        idx_alias = "!m"
    if fam == "zip":
        L.append("!pair = !llvm.struct<(!m, !m)>")
    L.append("")
    L.append("module {")
    in_roles, out_roles = probe_params(c)
    params = [f"      %{r}_ptr: !llvm.ptr" for r in in_roles + out_roles]
    L.append(f"  func.func @probe_{op.replace('.', '_')}(")
    L.append(",\n".join(params))
    L.append("  ) {")
    L.append(f"    %desc = arith.constant {DESC_OF[dt]} : i64  // {SPECNAME_OF[dt]} 0x{DESC_OF[dt]:08x}")
    if has_idx:
        L.append(f"    %xdesc = arith.constant {DESC_OF[idt]} : i64  // {SPECNAME_OF[idt]} 0x{DESC_OF[idt]:08x}")

    def load(name, alias, desc, ptr):
        L.append(f"    %{name}_u = llvm.mlir.undef : {alias}")
        L.append(f"    %{name}_t = ame.msettyp %{name}_u, {desc} : ({alias}, i64) -> {alias}")
        L.append(f"    %{name} = ame.mls.rm %{name}_t, %{ptr}_ptr : ({alias}, !llvm.ptr) -> {alias}")

    if fam == "shift":
        load("dst", "!m", "%desc", "out0")
        load("src", "!m", "%desc", "src")
        sv = c["shift"]
        hexv = "0x%x" % (sv & 0xffffffffffffffff)
        L.append(f"    %shift = arith.constant {hexv} : i64  // {sv}")
        L.append(f"    %result = ame.{op} %dst, %shift, %src : (!m, i64, !m) -> !m")
        L.append("    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()")
    elif fam == "zip":
        load("dst0", "!m", "%desc", "dst0")
        load("dst1", "!m", "%desc", "dst1")
        L.append(f"    %result = ame.{op} %dst0, %dst1 : (!m, !m) -> !pair")
        L.append("    %result0 = llvm.extractvalue %result[0] : !pair")
        L.append("    %result1 = llvm.extractvalue %result[1] : !pair")
        L.append("    ame.mss.rm %result0, %out0_ptr : (!m, !llvm.ptr) -> ()")
        L.append("    ame.mss.rm %result1, %out1_ptr : (!m, !llvm.ptr) -> ()")
        cur0, cur1 = "%result0", "%result1"
        k = 2
        for nxt in c["chain"]:
            L.append(f"    %chain{k} = ame.{nxt} {cur0}, {cur1} : (!m, !m) -> !pair")
            L.append(f"    %chain{k}_0 = llvm.extractvalue %chain{k}[0] : !pair")
            L.append(f"    %chain{k}_1 = llvm.extractvalue %chain{k}[1] : !pair")
            cur0, cur1 = f"%chain{k}_0", f"%chain{k}_1"
            L.append(f"    ame.mss.rm {cur0}, %out{k}_ptr : (!m, !llvm.ptr) -> ()")
            L.append(f"    ame.mss.rm {cur1}, %out{k + 1}_ptr : (!m, !llvm.ptr) -> ()")
            k += 2
    elif fam == "reduce":
        load("dst", "!m", "%desc", "out0")
        load("src", "!m", "%desc", "src")
        L.append(f"    %result = ame.{op} %dst, %src : (!m, !m) -> !m")
        L.append("    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()")
    elif fam == "id":
        load("dst", "!m", "%desc", "out0")
        L.append(f"    %result = ame.{op} %dst : (!m) -> !m")
        L.append("    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()")
    else:   # gather / scatter: (dst, data, indices) -- dialect order == spec order (D-022)
        load("dst", "!m", "%desc", "out0" if fam == "gather" else "dst")
        load("src", "!m", "%desc", "src" if fam == "gather" else "values")
        load("indices", idx_alias, "%xdesc", "indices")
        L.append(f"    %result = ame.{op} %dst, %src, %indices : (!m, !m, {idx_alias}) -> !m")
        L.append("    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()")
    L.append("    return")
    L.append("  }")
    L.append("}")
    L.append("")
    return "\n".join(L)


def render_check_c(c):
    """Guest-side check.c following the historical contract (isa/main.c)."""
    op = c["instruction"]; o = B.OPS[op]; fam = o["fam"]
    n_in = len(c["inputs"])
    words = c["inputs"]
    if fam == "zip":
        n_out = 2 + 2 * len(c["chain"])
    else:
        n_out = 1
    n_words_out = 16 if (fam == "reduce" and c["dtype"] in ("f16", "bf16")) else B.words_per_square(c["dtype"])
    n_words_out = 16 if fam == "zip" else n_words_out
    # scatter/gather: dst is BOTH an input (pre-instruction value / sentinel) and the output buffer
    L = []
    L.append("#include <stdint.h>")
    L.append("#include <stdio.h>")
    L.append('const char ztt_target[] = "%s";' % c["case_id"])
    L.append("const uint64_t ztt_expected_mcause = UINT64_MAX;")
    L.append("extern uint64_t ame_test_acquire(void);")
    L.append("extern void ame_test_release(void);")
    in_roles, out_roles = probe_params(c)
    order = list(in_roles)
    args = ["uint32_t *"] * (len(in_roles) + len(out_roles))
    assert len(out_roles) == n_out
    L.append("extern void probe_%s(%s);" % (op.replace(".", "_"), ", ".join(args)))
    # input arrays: scatter's dst is in/out; zip's dst0/dst1 are in/out; others are const
    guard_pre = []
    for r in order:
        ws = words[r]
        mutable = (fam == "scatter" and r == "dst") or fam == "zip"
        L.append("_Alignas(16) static %suint32_t in_%s[%d] = {%s};" % ("" if mutable else "const ", r, len(ws),
                 ", ".join("0x%08xU" % w for w in ws)))
        if not mutable:
            guard_pre.append("in_%s" % r)
    pre = ["0x%08xU" % w for w in words["dst"]] if ("dst" in words and fam != "scatter") else ["0xCDU"] * n_words_out
    for k in range(n_out):
        fill = pre if (k == 0 and len(pre) == n_words_out) else ["0xCDU"] * n_words_out
        L.append("_Alignas(16) static uint32_t out%d[%d] = {%s};" % (k, n_words_out, ", ".join(fill)))
    # call args: exactly probe_params order (inputs, then outputs)
    call = ["in_%s" % r for r in in_roles] + ["out%d" % k for k in range(n_out)]
    L.append("int verify_generated(void)")
    L.append("{")
    L.append("    uint64_t owner = ame_test_acquire();")
    L.append("    if ((owner & 1ULL) == 0) {")
    L.append('        fprintf(stderr, "ACQUIRE owner=0x%016llx\\n", (unsigned long long)owner);')
    L.append("        return 2;")
    L.append("    }")
    L.append('    fprintf(stderr, "ACQUIRE owner=0x%016llx\\n", (unsigned long long)owner);')
    L.append('    __asm__ volatile("csrw 0x800, zero" ::: "memory");')
    cast = ["(uint32_t *)%s" % a_ if a_.startswith("in_") else a_ for a_ in call]
    L.append("    probe_%s(%s);" % (op.replace(".", "_"), ", ".join(cast)))
    L.append('    __asm__ volatile("fence rw, rw" ::: "memory");')
    # amestatus is read BEFORE release (same order as the Phase-1 template); UN is sticky so the
    # value is stable, but reading first keeps the evidence independent of the release path.
    L.append("    uint64_t st = 0;")
    L.append('    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");')
    L.append("    ame_test_release();")
    L.append("    uint64_t own_after = 0;")
    L.append('    __asm__ volatile("csrr %0, 0xcc3" : "=r"(own_after) :: "memory");')
    L.append('    fprintf(stderr, "AMESTATUS=0x%016llx\\n", (unsigned long long)st);')
    L.append('    fprintf(stderr, "AMEOWN_AFTER=0x%016llx\\n", (unsigned long long)own_after);')
    L.append('    fprintf(stderr, "RELEASE_DONE\\n");')
    for k in range(n_out):
        L.append('    fprintf(stderr, "OUT%d=");' % k)
        L.append('    for (int i = 0; i < %d; i++) fprintf(stderr, "%%08x,", out%d[i]);' % (n_words_out, k))
        L.append('    fprintf(stderr, "\\n");')
    for r in order:
        L.append('    fprintf(stderr, "IN_%s=");' % r.upper())
        L.append('    for (int i = 0; i < %d; i++) fprintf(stderr, "%%08x,", in_%s[i]);' % (len(words[r]), r))
        L.append('    fprintf(stderr, "\\n");')
    L.append("    return 0;")
    L.append("}")
    L.append("")
    return "\n".join(L), dict(n_out=n_out, n_words_out=n_words_out, order=order)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="comma-separated case_ids (debug)")
    a = ap.parse_args()
    D = build_all()
    cases = [c for c in D.cases if not a.only or c["case_id"] in a.only.split(",")]
    # spec §5 layout: tests/<family-group>/<case_id>/   (id joins gather/shift; zip_unzip; reduction; scatter)
    group_of = {"gather": "gather_id_shift", "id": "gather_id_shift", "shift": "gather_id_shift", "zip": "zip_unzip", "reduce": "reduction", "scatter": "scatter"}
    root = os.path.join(a.out, "cases"); os.makedirs(root, exist_ok=True)
    index = []
    for c in cases:
        rel = os.path.join(group_of[B.OPS[c["instruction"]]["fam"]], c["case_id"])
        d = os.path.join(root, rel); os.makedirs(d, exist_ok=True)
        mlir = render_mlir(c)
        assert mlir.rstrip().endswith("}")
        open(os.path.join(d, "input.with-ownership.mlir"), "w").write(mlir.rstrip()[:-1] + OWNERSHIP_MLIR)
        csrc, meta = render_check_c(c)
        open(os.path.join(d, "check.c"), "w").write(csrc)
        rec = {k: v for k, v in c.items()}
        rec["out_shape"] = meta
        json.dump(rec, open(os.path.join(d, "case.json"), "w"), indent=1, default=str)
        json.dump({r: list(w) for r, w in c["inputs"].items()}, open(os.path.join(d, "inputs.json"), "w"))
        index.append(dict(case_id=c["case_id"], rel_dir=rel, instruction=c["instruction"], dtype=c["dtype"], index_dtype=c["index_dtype"],
                          legality=c["legality"], category=c["category"], status=c["status"]))
    json.dump(index, open(os.path.join(a.out, "case_index.json"), "w"), indent=1)
    print("wrote %d case dirs to %s" % (len(cases), root))


if __name__ == "__main__":
    main()
