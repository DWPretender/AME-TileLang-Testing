# AME Dialect Negative (Level-1) Probe Report

- Report date: 2026-11-27
- Project root: `/home/dw/AME_Dialect_testing`
- Probes: `Negative_AME_Dialect_Probes/mlir/*.mlir` (20 files) + `manifest.tsv`
- Compile-chain runner: `run_negative_dialect_r7.sh`
  -> `results/negative-dialect-r7.20261127-101307/`
- Runtime runner: `run_negative_dialect_gem5_r7.sh`
  -> `results/negative-dialect-gem5-r7.20261127-101220/`
- Tool under test: Buddy MLIR v0.1.8 (`buddy-opt`, `buddy-translate`,
  `buddy-llc`; unmodified release binaries) + AME_llvm `ztt-v0.6 @d51ccae5`
  (`clang`, `lld`, `llvm-objdump`) + AME-gem5 `25.1.1.1-dev`

## 1. What this is (and is not)

This is a **level-1 negative test**: the `ame` dialect is left untouched and
the test feeds intentionally invalid MLIR programs to the unmodified tool
chain to check whether the parser / verifier / lowering / backend reject them,
and - for the ones that are not rejected - what the generated program does on
AME-gem5.

It is **not** a dialect mutation test (level-2). No `AME.td` or lowering source
was modified; the v0.1.8 release install is binary-only and its dialect sources
are not present on this host.

The positive counterpart is `docs/AME_DIALECT_MANUAL_TEST_REPORT_R7.md`
(20/20 valid probes pass verify -> lower -> translate -> llc -> AME Clang ->
gem5).

## 2. Method

### 2.1 Compile chain

Each probe goes through the same four compile stages as the positive R7
workflow, stopping at the first stage that rejects it:

| Stage | Tool | Command (abridged) |
|---|---|---|
| verify | `buddy-opt` | `buddy-opt PROBE.mlir -o /dev/null` |
| lower | `buddy-opt` | `--lower-ame --expand-strided-metadata --convert-arith-to-llvm --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv --reconcile-unrealized-casts` |
| translate | `buddy-translate` | `--buddy-to-llvmir` |
| llc | `buddy-llc` | `-filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5` |

Outcome kinds:

- `DIAG` - a stage exits non-zero and prints a diagnostic (expected behaviour).
- `SIGNAL` - a stage dies from SIGSEGV / SIGABRT instead of diagnosing.
- `ACCEPT` - all four stages exit 0; the invalid input produces assembly.
- `TIMEOUT` - `buddy-llc` exceeded 60 s.

Before the probes run, the unmodified positive probe
`6.025_mcolgather_ew.mlir` is pushed through the same chain as a control
(`00.positive_control/`). The run aborts if the control fails.

### 2.2 Runtime follow-up (ACCEPT probes only)

Every `ACCEPT` probe is carried through the exact positive R7 pipeline:
`prepare_case` (ownership helpers + generated C checker) -> `buddy-opt` /
`buddy-translate` -> `buddy-llc` -> AME Clang integrated assembler ->
`ld.lld` -> AME-gem5 (`RiscvMinorCPU`, full-system, semihosting).

The target instruction always comes from the (invalid) hand-written probe. The
JSON file contributes only input data and the expected words of the **valid**
instruction, so a guest `PASS case` means the invalid program silently behaved
exactly like the valid one.

Runtime outcome kinds:

- `GUEST_PASS` - guest printed `PASS case` (all 16 result words and
  `amestatus == 0` match the valid expectation).
- `GUEST_FAIL` - guest ran to normal exit but the checker reported mismatches.
- `TRAP` - guest reported a trap through `ztt_report_trap` (exit code 3).
- `GEM5_FAIL` - gem5 itself failed without a guest verdict.

N21 uses a dedicated JSON (`Negative_AME_Dialect_Probes/json/
mcolgather.ew.md_eq_ms2.json`) with `md == ms2 == m0`, because the positive
runner's `prepare_case` refuses a pointer that feeds two different matrix
registers.

## 3. Results

### 3.1 Compile chain

```text
Total=20 DIAG=12 SIGNAL=2 ACCEPT=6 TIMEOUT=0
```

| ID | Category | Outcome | Stage | Diagnostic / note |
|---|---|---|---|---|
| N01 | operand_count | DIAG | verify | `expected ','` |
| N02 | operand_count | DIAG | verify | `expected ':'` |
| N03 | unknown_op | DIAG | verify | `custom op 'ame.mcolgather.xy' is unknown` |
| N04 | elem_type | **ACCEPT** | - | i64 matrix; assembly identical to positive |
| N05 | shape | **SIGNAL** | llc | SIGABRT: `LLVM ERROR: ZTT matrix shape does not match the selected xame profile` |
| N06 | shape | **SIGNAL** | translate | SIGSEGV, no output |
| N07 | result_type | DIAG | verify | `op result #0 must be AME matrix target-extension type` |
| N08 | untyped_load | **ACCEPT** | - | `mls.rm m0, a0` with no preceding `msettyp m0` |
| N09 | scalar_as_matrix | DIAG | verify | `op operand #2 must be AME matrix target-extension type` |
| N10 | descriptor_type | **ACCEPT** | - | i32 descriptor; assembly identical to positive |
| N11 | mixed_types | **ACCEPT** | - | i32/i64 mixed; IR keeps mixed intrinsic, assembly identical to positive |
| N12 | store_scalar | DIAG | verify | `ame.mss.rm op operand #0 must be AME matrix ...` |
| N13 | load_ptr_matrix | DIAG | verify | `ame.mls.rm op operand #1 must be LLVM pointer ...` |
| N17 | load_ptr_scalar | DIAG | verify | `ame.mls.rm op operand #1 must be LLVM pointer ...` |
| N18 | store_ptr_scalar | DIAG | verify | `ame.mss.rm op operand #1 must be LLVM pointer ...` |
| N19 | pair_as_matrix | DIAG | verify | `ame.mss.rm op operand #0 must be AME matrix ...` (got `!llvm.struct<...>`) |
| N20 | descriptor_value | **ACCEPT** | - | `msettyp mN, zero` |
| N21 | operand_alias | **ACCEPT** | - | `mcolgather.ew m0, m1, m0` |
| N22 | scalar_as_matrix | DIAG | verify | `ame.mcolshift.ew.x op operand #1 must be 8/16/32/64-bit signless integer` |
| N23 | operand_count | DIAG | verify | `expected ':'` (mcolid.ew with extra operand) |

### 3.2 Runtime follow-up of the 6 ACCEPT probes

```text
Total=6 GUEST_PASS=4 GUEST_FAIL=2 TRAP=0 GEM5_FAIL=0
```

| ID | Probe | Assembly (`probe_mcolgather_ew`) | gem5 outcome | Guest detail |
|---|---|---|---|---|
| N04 | i64 matrix | `msettyp m0/m2/m4, a4` + `mcolgather.ew m0, m2, m4` | **GUEST_PASS** | result identical to the valid i32 case; descriptor still `0x40000020` (i32 signed) |
| N08 | untyped load | `mls.rm m0, a0` (no `msettyp m0`) | **GUEST_FAIL** | `amestatus=1`; all 16 words of m0 stay `0x00000000`; no trap |
| N10 | i32 descriptor constant | identical to positive | **GUEST_PASS** | identical to positive |
| N11 | mixed i32/i64 | identical to positive | **GUEST_PASS** | identical to positive |
| N20 | descriptor 0 | `msettyp m0/m1/m2, zero` | **GUEST_FAIL** | `amestatus=1`; all 16 words of m0 stay `0x00000000`; no trap |
| N21 | md == ms2 | `mcolgather.ew m0, m1, m0` | **GUEST_PASS** | result equals the valid expectation: the simulator reads all source operands before writing md |

Instruction sequences are confirmed in `m5out/exec.log` for every case (the
probe function contains exactly `ztt_msettyp` / `ztt_mls_rm` /
`ztt_mcolgather_ew` / `ztt_mss_rm` in the expected order).

gem5 execution record of the target instruction (`grep -m1 ztt_mcolgather_ew`):

| Case | Record |
|---|---|
| positive / N04 / N10 / N11 / N21 | `ztt_mcolgather_ew : Matrix : D={[2c000000_16000000_...` (result written) |
| N08 / N20 | `ztt_mcolgather_ew : Matrix :` (no `D=` - nothing written, status flag set) |

## 4. Findings

### 4.1 Verifier handles structural errors correctly (12/12)

All operand-count, unknown-op, wrong-operand-kind, wrong-result-type and
pointer-type errors are caught at `verify` with a precise, located message.
No structural error was accepted.

### 4.2 Two inputs crash the tool chain instead of being diagnosed

- **N05 (8x8)** passes `buddy-opt` and `buddy-translate`, then `buddy-llc`
  aborts with `LLVM ERROR: ZTT matrix shape does not match the selected xame
  profile`. The message is accurate, but it is a fatal `report_fatal_error`
  inside instruction selection, not a diagnosable verification failure, and
  it leaves a core dump.
- **N06 (2x2)** passes `buddy-opt --lower-ame`, then `buddy-translate`
  segfaults with no output at all. There is no diagnostic to act on.

Both are shape checks that the dialect verifier does not perform. The legal
shapes are known at `-mattr` time only for `buddy-llc`, but the `ame` dialect
verifier could at least restrict the tile side to the set supported by the
profiles (4) or require the user to state the profile in the IR.

### 4.3 Three "type-level" faults are silently absorbed (compile + runtime)

- **N04 (i64 matrix)**: the element type in
  `!llvm.target<"riscv.ztt.matrix", i64, 4, 4>` never reaches the instruction
  stream. The `msettyp` descriptor is still the user-supplied constant
  `0x40000020` (i32 signed), the encoding is the i32 encoding, and gem5
  produces the i32 result. A program that declares i64 matrices is compiled
  and executed as i32 without any warning.
- **N11 (mixed i32/i64 operands)**: the LLVM IR keeps a mixed-type intrinsic
  (`...mcolgather.ew...i32_4_4t...i64_4_4t...i32_4_4t`), but the backend emits
  exactly the positive `mcolgather.ew m0, m2, m1`, and gem5 computes the i32
  result. Nothing checks that all matrix operands of one op agree.
- **N10 (i32 descriptor constant)**: zero-extended to i64 by the lowering;
  output identical to the positive probe. Benign, but it means the dialect
  accepts either width for the descriptor without saying so.

### 4.4 Two "state-level" faults are accepted at compile time and silently produce wrong results at runtime

- **N08 (untyped load)** and **N20 (descriptor 0)**: `buddy-opt` accepts both,
  the AME assembler accepts the assembly, and gem5 executes the program to
  normal exit - but the matrix operation does nothing: the destination stays
  all-zero and `amestatus` becomes `1`. There is **no trap**, so a bare-metal
  program without an explicit `amestatus` check would silently consume a zero
  matrix.

  These are exactly the cases the positive checker's `amestatus` read is for;
  a dialect-level check (require `msettyp` with a non-zero descriptor before
  the first use of a matrix register) would turn them into compile-time errors.

### 4.5 Operand aliasing md == ms2 is accepted and well-defined on gem5

**N21**: `mcolgather.ew m0, m1, m0` produces the same result as the valid
case, i.e. the simulator (and, presumably, the ISA) reads all source operands
before writing md. Whether the ISA *guarantees* this is a spec question; the
dialect does not forbid the alias.

## 5. Reproduction

```bash
cd /home/dw/AME_Dialect_testing
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
export AME_GEM5=/home/dw/AME_gem5-ztt

# Compile chain (verify -> lower -> translate -> llc), 20 probes
./run_negative_dialect_r7.sh
# Results: results/negative-dialect-r7.<stamp>/summary.tsv

# Runtime follow-up of the 6 ACCEPT probes (Clang + lld + gem5)
./run_negative_dialect_gem5_r7.sh
# Results: results/negative-dialect-gem5-r7.<stamp>/summary.tsv
```

Per-probe evidence (both runners): `verify.log`, `lower.log` / `lower/`,
`translate.log`, `llc.log`, `out.s` / `manual-dialect.s`, `probe.dis`,
`run.log`, `m5out/exec.log`.

Add a probe: drop `Nxx_<name>.mlir` into `Negative_AME_Dialect_Probes/mlir/`
and append a row to `manifest.tsv`
(`id  category  expect_stage  expect_kind  description`). `expect_kind` is
`DIAG` when a clean diagnostic is expected, `-` when the probe is exploratory.
To run it on gem5 as well, add `Nxx_name:<mnemonic>[:json]` to
`RUNTIME_PROBES` in `run_negative_dialect_gem5_r7.sh`.

## 6. Suggested next steps

1. Turn the two crashes (N05, N06) into upstream issues against buddy-mlir:
   shape should be checked in the dialect verifier, not in the backend.
2. Turn N04 / N11 / N08 / N20 into upstream issues: the dialect should (a)
   require all matrix operands of an op to have the same element type, (b)
   reject an i64 matrix under a UDS=32 profile or derive the `msettyp`
   descriptor from the MLIR type, and (c) require a typed (`msettyp`) value
   before the first use of a matrix register.
3. If level-2 (dialect mutation) testing is wanted, obtain the v0.1.8 dialect
   sources (`AME.td`, `LowerAME` pass) and rebuild `buddy-opt`.
