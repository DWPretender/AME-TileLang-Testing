# [Bug] `buddy-llc` aborts (SIGABRT) on an 8x8 `riscv.ztt.matrix` instead of diagnosing it

> Target repository: https://github.com/buddy-compiler/buddy-mlir/issues
> Labels: `bug`, `AME`

## Describe the bug

When a `!llvm.target<"riscv.ztt.matrix", i32, 8, 8>` value reaches
`buddy-llc` with `-mattr=+xame,+xame-gem5`, instruction selection calls
`report_fatal_error` and the process aborts (exit 134) with a core dump:

```
LLVM ERROR: ZTT matrix shape does not match the selected xame profile
PLEASE submit a bug report ...
Stack dump:
1. Running pass 'Function Pass Manager' on module '...'.
2. Running pass 'RISC-V DAG->DAG Pattern Instruction Selection' on function '@f'.
```

The message is accurate, but the check happens inside ISel, so

- the `ame` dialect verifier (`buddy-opt`) lets the module through,
- `buddy-translate` emits LLVM IR for it,
- and the user is left with a crash rather than a located diagnostic.

Observed identically on `release/v0.1.8` and `release/v0.1.9`.

## Minimal input (`ztt-matrix-8x8-llc-abort.mlir`)

```mlir
!m8 = !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
module {
  llvm.func @f() {
    %u = llvm.mlir.undef : !m8
    %c = llvm.mlir.constant(0 : i64) : i64
    %t = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%u, %c) : (!m8, i64) -> !m8
    llvm.return
  }
}
```

## To Reproduce

```bash
BUDDY_BIN=/path/to/buddy-v0.1.9/bin

# 1. verify: accepted
$BUDDY_BIN/buddy-opt ztt-matrix-8x8-llc-abort.mlir -o /dev/null; echo $?          # 0

# 2. translate: succeeds
$BUDDY_BIN/buddy-translate --buddy-to-llvmir ztt-matrix-8x8-llc-abort.mlir -o x8.ll; echo $?   # 0

# 3. codegen: abort
$BUDDY_BIN/buddy-llc x8.ll -filetype=asm -mtriple=riscv64 \
    -mattr=+m,+xame,+xame-gem5 -o x8.s; echo $?                                 # 134
```

Step 3 alone reproduces from the pre-translated `ztt-matrix-8x8-llc-abort.ll`
(also attached), so the backend is the component that aborts.

## Expected behavior

A non-fatal diagnostic with a source location, e.g.

```
x8.mlir:2:3: error: 'riscv.ztt.matrix' shape 8x8 is not supported by the selected xame profile (TileSide=4)
```

ideally at `buddy-opt` time so the user never reaches ISel with an illegal
shape.

## Actual behavior

```
LLVM ERROR: ZTT matrix shape does not match the selected xame profile
Aborted (core dumped)
```

## Toolchain

- Buddy MLIR: release tarball `buddy-0.1.9-cp312-abi3-manylinux_2_28_x86_64.tar.zst`
  (tag `release/v0.1.9`), `LLVM version 24.0.0git`
- Also reproduced: `release/v0.1.8`
- Host: Ubuntu 26.04.1 LTS, x86_64

## Additional context

Found by a level-1 negative test of the ZTT v0.6 `ame` dialect. The profile
geometry (`BoscZttAMEGem5Profile{TileSide=4, MRegisters=32, AccRegisters=4,
MaxElementBits=128}`) is fixed for the `xame-gem5` feature, so the legal
shapes are known statically and could be checked in the dialect verifier.
The sibling case (2x2 / 3x3) crashes earlier with a segfault in
`buddy-translate`; see the separate issue.
