# R7 remaining 17 AME Dialect compile probes

This package contains 17 independent MLIR probes for the R7 instructions not
already covered by the successful `mcolgather.ew`, `mcolid.ew`, and
`mcolshift.ew.x` probes.

## Layout after extraction

Extract this folder directly under `~/AME_Dialect_testing`:

```text
AME_Dialect_testing/
  pilot/run.sh
  R7_Manual_AME_Dialect_Probes/
    mlir/
    run_remaining_17.sh
```

## Run

```bash
cd ~/AME_Dialect_testing
export BUDDY_BIN="$HOME/AME_Dialect_env/buddy-v0.1.8/bin"
bash R7_Manual_AME_Dialect_Probes/run_remaining_17.sh
```

The runner uses the known-good XAME gem5 feature string:

```text
-mtriple=riscv64 -mattr=+m,+xame,+xame-gem5 -verify-machineinstrs
```

For each file it runs `pilot/run.sh verify`, `pilot/run.sh lower`, checks the
exact `@llvm.riscv.ztt.<mnemonic>` intrinsic, invokes `buddy-llc`, and greps
the expected assembly mnemonic. Results and logs go under a timestamped
folder in `results/`.

## About the old lower warning

The old `pilot/run.sh` message `LLVM IR emitted without a matching Buddy AME
call` is caused by its grep pattern looking for `call void @llvm.riscv.buddy.`.
The actual IR uses `@llvm.riscv.ztt.` and matrix or aggregate return types.
This batch runner independently checks the exact expected ZTT intrinsic, so
the old diagnostic is not used to decide PASS/FAIL.

## Scope

These are compile/lowering/code-generation probes, not gem5 runtime semantic
tests. A PASS means the MLIR verifies, lowering/translation complete, the
expected ZTT intrinsic is present, `buddy-llc` succeeds with machine-instruction
verification, and the expected assembly mnemonic is emitted. Numerical
correctness still requires separate execution tests with initialized data and
expected-output checks.
