# Issue drafts — Buddy-MLIR ZTT v0.6 `ame` dialect (v0.1.8 / v0.1.9)

Four bug reports, all reproduced on both `release/v0.1.8` and `release/v0.1.9`
with the official release tarballs. Each file is ready to paste into
https://github.com/buddy-compiler/buddy-mlir/issues/new (template: Bug report).

This host has no `gh` CLI and no GitHub credential, so the issues have **not**
been submitted. Open each `.md`, copy the body, attach the named file(s) from
`repro/`, and submit. Suggested labels: `bug`, `AME`.

| # | File | Title | Repro input | Expected exit |
|---|---|---|---|---|
| 1 | `01-translate-segv-non-4x4-shape.md` | `buddy-translate` segfaults on any `riscv.ztt.matrix` shape that is not 4x4 | `repro/ztt-matrix-2x2-translate-segv.mlir` (6 lines) | 139 |
| 2 | `02-llc-abort-8x8-shape.md` | `buddy-llc` aborts (SIGABRT) on an 8x8 matrix instead of diagnosing it | `repro/ztt-matrix-8x8-llc-abort.mlir`, `.ll` | 134 |
| 3 | `03-element-type-i64-ignored.md` | Element type ignored: `i64` and mixed `i32`/`i64` compile silently as `i32` | `repro/ztt-matrix-i64-silent.mlir`, `repro/ztt-mixed-i32-i64.ll` | 0 |
| 4 | `04-untyped-load-and-zero-descriptor.md` | Untyped `mls.rm` and zero `msettyp` descriptor compile; silent no-op at runtime | `repro/ztt-mls-rm-untyped.mlir`, `repro/ztt-msettyp-zero.mlir` | 0 |

## Layer assignment

All four belong to **buddy-mlir**:

- #1 crashes inside `buddy-translate` (`--buddy-to-llvmir` is a Buddy pass).
- #2 aborts inside the LLVM backend that Buddy ships in `buddy-llc`; the
  shape check should live in the `ame` dialect verifier, which is Buddy code.
- #3 / #4 are missing checks in the `ame` dialect verifier (Buddy code); the
  LLVM IR verifier in `buddy-llc` also lacks a matrix element-width check.

None of them is a Ruyi LLVM (`ruyisdk/llvm-project`) bug: Ruyi clang/lld were
only used to assemble and link harness code and behaved correctly.

## Re-verify every claim locally

```bash
cd /home/dw/AME_Dialect_testing
BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.9/bin
# same commands as in each issue; e.g. issue 1:
$BUDDY_BIN/buddy-opt     issues/buddy-mlir/repro/ztt-matrix-2x2-translate-segv.mlir -o /dev/null; echo $?   # 0
$BUDDY_BIN/buddy-translate --buddy-to-llvmir issues/buddy-mlir/repro/ztt-matrix-2x2-translate-segv.mlir -o /dev/null; echo $?   # 139
```

Full negative-probe evidence:
`results/negative-dialect-r7.20261127-101307/` (v0.1.8) and
`results/negative-dialect-r7.20261130-111523/` (v0.1.9).
