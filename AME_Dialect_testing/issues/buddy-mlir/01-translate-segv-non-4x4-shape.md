# [Bug] `buddy-translate` segfaults on any `riscv.ztt.matrix` type whose shape is not 4x4

> Target repository: https://github.com/buddy-compiler/buddy-mlir/issues
> Labels: `bug`, `AME`

## Describe the bug

`buddy-translate --buddy-to-llvmir` crashes with SIGSEGV (exit 139, no
diagnostic) as soon as the MLIR module contains a `!llvm.target<
"riscv.ztt.matrix", ..., N, M>` type with `N != 4 || M != 4`. No AME op or
intrinsic is required; a bare `llvm.mlir.undef` of that type is enough.

The dialect verifier (`buddy-opt`) accepts the type, so the user gets no
error message at all and the tool simply dies. A 4x4 control input translates
fine, so the crash is specific to the unsupported shape.

Observed identically on `release/v0.1.8` and `release/v0.1.9`.

## Minimal input (`ztt-matrix-2x2-translate-segv.mlir`)

```mlir
!m2 = !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
module {
  llvm.func @f() {
    %u = llvm.mlir.undef : !m2
    llvm.return
  }
}
```

## To Reproduce

```bash
BUDDY_BIN=/path/to/buddy-v0.1.9/bin

# 1. verify: accepted without any diagnostic
$BUDDY_BIN/buddy-opt ztt-matrix-2x2-translate-segv.mlir -o /dev/null
echo $?        # 0

# 2. translate: segfault
$BUDDY_BIN/buddy-translate --buddy-to-llvmir ztt-matrix-2x2-translate-segv.mlir -o /dev/null
echo $?        # 139  (Segmentation fault, nothing printed)
```

Same result for `3x3`. Control: the same module with `i32, 4, 4` translates
with exit 0.

## Expected behavior

Either

- `buddy-opt` rejects the type in the `ame` dialect verifier with a message
  such as `"riscv.ztt.matrix" shape 2x2 is not supported by the xame-gem5
  profile (expected 4x4)`, or
- `buddy-translate` emits a diagnostic instead of dereferencing an invalid
  shape.

## Actual behavior

```
Segmentation fault (core dumped)
```

No stderr output.

## Toolchain

- Buddy MLIR: release tarball `buddy-0.1.9-cp312-abi3-manylinux_2_28_x86_64.tar.zst`
  (tag `release/v0.1.9`), `LLVM version 24.0.0git`
- Also reproduced: `release/v0.1.8`
- Host: Ubuntu 26.04.1 LTS, x86_64

## Additional context

Found by a level-1 negative test of the ZTT v0.6 `ame` dialect (20
hand-written invalid MLIR programs fed to the unmodified tool chain). The
sibling case, an 8x8 type, is handled differently: `buddy-translate` succeeds
and `buddy-llc` aborts with `LLVM ERROR: ZTT matrix shape does not match the
selected xame profile` (see separate issue). Both point at the same root
cause: matrix shape is only checked deep inside the backend, if at all.
