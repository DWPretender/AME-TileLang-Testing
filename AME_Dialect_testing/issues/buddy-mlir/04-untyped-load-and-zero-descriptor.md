# [Bug] `ame` dialect accepts a matrix load into an untyped register and a zero `msettyp` descriptor; result is a silent no-op at runtime

> Target repository: https://github.com/buddy-compiler/buddy-mlir/issues
> Labels: `bug`, `AME`

## Describe the bug

Two related inputs pass the whole compile chain (`buddy-opt`, `buddy-translate`,
`buddy-llc`, and the downstream AME assembler) but produce a program in which
the matrix operation does nothing:

1. **`ame.mls.rm` straight into an `llvm.mlir.undef` matrix, with no
   preceding `ame.msettyp`.** The emitted assembly has `mls.rm m0, a0` with no
   `msettyp m0` before it.
2. **`ame.msettyp` with the constant descriptor `0`.** The emitted assembly is
   `msettyp m0, zero`.

On AME-gem5 both programs run to normal exit **without trapping**; the
destination matrix stays all-zero and only `amestatus` (CSR 0x800) becomes 1.
A program that does not explicitly read `amestatus` silently consumes a zero
matrix.

The ZTT v0.6 spec requires a matrix register to have a type before first use,
and descriptor 0 is not a valid type encoding, so both inputs are illegal
programs that the dialect should reject at compile time.

Observed identically on `release/v0.1.8` and `release/v0.1.9`.

## Minimal inputs

### (a) untyped load — `ztt-mls-rm-untyped.mlir`

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %u = llvm.mlir.undef : !m
    %v = ame.mls.rm %u, %p : (!m, !llvm.ptr) -> !m
    ame.mss.rm %v, %p : (!m, !llvm.ptr) -> ()
    return
  }
}
```

### (b) zero descriptor — `ztt-msettyp-zero.mlir`

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %zero = arith.constant 0 : i64
    %u = llvm.mlir.undef : !m
    %t = ame.msettyp %u, %zero : (!m, i64) -> !m
    %v = ame.mls.rm %t, %p : (!m, !llvm.ptr) -> !m
    ame.mss.rm %v, %p : (!m, !llvm.ptr) -> ()
    return
  }
}
```

## To Reproduce

```bash
BUDDY_BIN=/path/to/buddy-v0.1.9/bin
LOWER="--lower-ame --expand-strided-metadata --convert-arith-to-llvm \
       --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv \
       --reconcile-unrealized-casts"
LLC="-filetype=asm -mtriple=riscv64 -mattr=+m,+xame,+xame-gem5"

for f in ztt-mls-rm-untyped ztt-msettyp-zero; do
  $BUDDY_BIN/buddy-opt $f.mlir -o /dev/null;                  echo "verify $?"   # 0
  $BUDDY_BIN/buddy-opt $f.mlir $LOWER -o $f.l.mlir;           echo "lower $?"    # 0
  $BUDDY_BIN/buddy-translate --buddy-to-llvmir $f.l.mlir -o $f.ll; echo "translate $?"  # 0
  $BUDDY_BIN/buddy-llc $f.ll $LLC -o $f.s;                    echo "llc $?"       # 0
  grep -E 'msettyp|mls' $f.s
done
# (a)   mls.rm  m0, a0            <- no msettyp m0
# (b)   msettyp m0, zero
#       mls.rm  m0, a0
```

Runtime check (AME-gem5, minor CPU, after `ame.acquire`, with `amestatus`
cleared before the probe):

```
PASS AME acquire (owner CSR=0x0000000000000001)
PASS AME release (owner CSR=0x0000000000000000)
FAIL amestatus: actual=0x0000000000000001 expected=0x0000000000000000
FAIL m0[0]: actual=0x00000000 expected=0x0000002c
...
gem5 exit: semi:ADP_Stopped_ApplicationExit
```

The `ztt_mcolgather_ew` / `ztt_mls_rm` execution record in `exec.log` carries
no `D=` result field for these runs, i.e. the instruction wrote nothing.

## Expected behavior

- `buddy-opt` rejects a `ame.mls.rm` (or any consumer) whose matrix operand
  does not trace back to an `ame.msettyp`, or otherwise requires an explicit
  type before first use.
- `buddy-opt` rejects a constant `ame.msettyp` descriptor of `0` (or any
  value outside the encoding space), at least when it is a constant.

## Actual behavior

Both inputs compile without a single diagnostic; the resulting ELF runs to
normal exit with `amestatus == 1` and an all-zero destination, no trap.

## Toolchain

- Buddy MLIR: release tarball `buddy-0.1.9-cp312-abi3-manylinux_2_28_x86_64.tar.zst`
  (tag `release/v0.1.9`), `LLVM version 24.0.0git`
- Also reproduced: `release/v0.1.8`
- Runtime: AME-gem5 `25.1.1.1-dev` (`RiscvMinorCPU`, full-system, semihosting),
  AME_llvm `clang`/`lld` `ztt-v0.6 @d51ccae5` for harness assembly and link
- Host: Ubuntu 26.04.1 LTS, x86_64

## Additional context

Found by a level-1 negative test of the ZTT v0.6 `ame` dialect. The dialect
verifier checks operand *kinds* (matrix vs pointer vs integer) but performs no
data-flow check for "typed before use" and no range check on the descriptor
constant, so the illegal state only surfaces at run time, and only through a
status bit.
