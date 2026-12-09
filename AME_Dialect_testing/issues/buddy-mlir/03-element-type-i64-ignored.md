# [Bug] ZTT matrix element type is ignored: `i64` and mixed `i32`/`i64` operands compile silently as `i32`

> Target repository: https://github.com/buddy-compiler/buddy-mlir/issues
> Labels: `bug`, `AME`

## Describe the bug

The element type of `!llvm.target<"riscv.ztt.matrix", T, 4, 4>` is not
validated and does not reach the instruction stream. Two consequences:

1. **`i64` matrix (unsupported under the 32-bit UDS `xame-gem5` profile) is
   accepted end-to-end** and emitted with exactly the same `msettyp` /
   `mls.rm` / `mss.rm` / compute instructions as an `i32` matrix. The
   `msettyp` descriptor is whatever `i64` constant the user supplied, not
   something derived from the MLIR type.
2. **Operands of one op may have different element types.** The LLVM IR
   mangles the mixed signature into the intrinsic name
   (`...mcolgather.ew...i32_4_4t...i64_4_4t...i32_4_4t`) but `buddy-llc`
   accepts it and emits the plain `i32` instruction.

In both cases the resulting program is a valid-looking ELF that computes an
`i32` result while the source declared `i64`, with no warning anywhere.

Observed identically on `release/v0.1.8` and `release/v0.1.9`.

## Minimal inputs

### (a) `i64` matrix — `ztt-matrix-i64-silent.mlir`

```mlir
!m64 = !llvm.target<"riscv.ztt.matrix", i64, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %desc = arith.constant 1073741856 : i64
    %u = llvm.mlir.undef : !m64
    %t = ame.msettyp %u, %desc : (!m64, i64) -> !m64
    %v = ame.mls.rm %t, %p : (!m64, !llvm.ptr) -> !m64
    ame.mss.rm %v, %p : (!m64, !llvm.ptr) -> ()
    return
  }
}
```

### (b) mixed `i32` / `i64` operands — `ztt-mixed-i32-i64.ll` (pre-translated)

```llvm
define void @probe(ptr %0, ptr %1, ptr %2, ptr %3) {
  %6  = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm...(target("riscv.ztt.matrix", i32, 4, 4) %5, ptr %0)
  %8  = call target("riscv.ztt.matrix", i64, 4, 4) @llvm.riscv.ztt.mls.rm...(target("riscv.ztt.matrix", i64, 4, 4) %7, ptr %1)
  %10 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm...(target("riscv.ztt.matrix", i32, 4, 4) %9, ptr %2)
  %11 = call target("riscv.ztt.matrix", i32, 4, 4)
        @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i64_4_4t.triscv.ztt.matrix_i32_4_4t(
             target("riscv.ztt.matrix", i32, 4, 4) %6,
             target("riscv.ztt.matrix", i64, 4, 4) %8,
             target("riscv.ztt.matrix", i32, 4, 4) %10)
  call void @llvm.riscv.ztt.mss.rm...(target("riscv.ztt.matrix", i32, 4, 4) %11, ptr %3)
  ret void
}
```

(The attached file has the full mangled names and `declare`s.)

## To Reproduce

```bash
BUDDY_BIN=/path/to/buddy-v0.1.9/bin
LOWER="--lower-ame --expand-strided-metadata --convert-arith-to-llvm \
       --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv \
       --reconcile-unrealized-casts"
LLC="-filetype=asm -mtriple=riscv64 -mattr=+m,+xame,+xame-gem5"

# (a) i64 matrix
$BUDDY_BIN/buddy-opt ztt-matrix-i64-silent.mlir $LOWER -o a.mlir       # exit 0
$BUDDY_BIN/buddy-translate --buddy-to-llvmir a.mlir -o a.ll            # exit 0
$BUDDY_BIN/buddy-llc a.ll $LLC -o a.s                                  # exit 0
grep -E 'msettyp|mls|mss' a.s
#   msettyp m0, a1
#   mls.rm  m0, a0
#   mss.rm  m0, a0        <- identical to the i32 encoding; nothing says i64

# (b) mixed operand types: backend only
$BUDDY_BIN/buddy-llc ztt-mixed-i32-i64.ll $LLC -o b.s                  # exit 0
grep -E 'msettyp|mls|mcolgather' b.s
#   msettyp m0, a4
#   mls.rm  m0, a0
#   ... (same as an all-i32 probe)
```

For reference, `buddy-llc` *does* validate the intrinsic arity
(`error: intrinsic has incorrect number of args`) on the same file if an
argument is removed, so the verifier is running; it just has no check for the
matrix element width.

## Expected behavior

- `buddy-opt` rejects an `i64` ZTT matrix under a 32-bit profile, or the
  `msettyp` descriptor is derived from the MLIR type instead of being taken
  from an unrelated user constant.
- `buddy-opt` / `buddy-llc` reject an op whose matrix operands disagree on
  element type.

## Actual behavior

Both inputs pass `buddy-opt`, `buddy-translate` and `buddy-llc` with exit 0
and produce the `i32` instruction sequence.

Confirmed on AME-gem5: the generated program runs, produces the `i32`
result and leaves `amestatus == 0`, i.e. there is no runtime signal either.

## Toolchain

- Buddy MLIR: release tarball `buddy-0.1.9-cp312-abi3-manylinux_2_28_x86_64.tar.zst`
  (tag `release/v0.1.9`), `LLVM version 24.0.0git`
- Also reproduced: `release/v0.1.8`
- Runtime confirmation: AME-gem5 `25.1.1.1-dev`, `ame_config.py --cpu minor`
- Host: Ubuntu 26.04.1 LTS, x86_64

## Additional context

Found by a level-1 negative test of the ZTT v0.6 `ame` dialect. The dialect
op verifier checks that each operand *is* a ZTT matrix type, but not that the
operands *agree*, and not that the element width fits the profile.
