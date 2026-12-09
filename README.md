# AME Dialect Verification

R7 AME Dialect 的自动化测试与验证项目，面向 Ztt v0.6 R7 矩阵指令，覆盖 Dialect 验证、Lowering、LLVM IR、RISC-V 后端代码生成、gem5 执行、独立 Oracle、dtype/压力测试和语义变异测试。

项目围绕 20 条 R7 指令建立测试用例、参考模型、运行记录和结果统计。测试流程以可复现的 case manifest、独立 run ID、环境快照和阶段报告组织。

## Overview

### Tested instruction groups

| Instruction group | Ztt specification | Instruction count |
|---|---:|---:|
| Column operations | §6.25–§6.29 | 5 |
| Reduction operations | §6.100–§6.105 | 6 |
| Row operations | §6.107–§6.111 | 5 |
| Scatter operations | §6.113–§6.116 | 4 |
| **Total** | — | **20** |

### Verification pipeline

```text
Test specification / manifest
             |
             v
      MLIR test generation
             |
             v
       buddy-opt verify
             |
             v
        AME lowering
             |
             v
  buddy-translate -> LLVM IR
             |
             v
 buddy-llc -> RISC-V assembly
             |
             v
       AME LLVM / LLD
             |
             v
          ELF image
             |
             v
          AME-gem5
             |
             v
  Oracle / CSR / memory comparison
             |
             v
    Result manifest and report
```

## Test Results

The following results come from the recorded R7 test campaigns. The handwritten baseline, automated verification campaign and negative-input campaign are separate test sets and are reported independently.

| Test campaign | Scope | Result |
|---|---|---:|
| Handwritten Dialect baseline | 20 R7 instructions, 4×4 i32 | **20/20 PASS** |
| Phase 2 directed/random tests | 1,258 cases, 87 coverpoints | 1,238 legal cases executed; 20 negative-contract cases checked |
| Phase 3 independent Oracle | 3,580 positive/negative comparisons | **3,580 PASS, 0 FAIL, 0 INCONCLUSIVE** |
| Phase 4 stress and dtype tests | 2,322 cases, 76 supported instruction/dtype combinations | **2,322/2,322 PASS** |
| Model-level mutation | 388 valid mutants | **388/388 KILLED** |
| MLIR descriptor mutation | 56 effective mutants | **56/56 KILLED** |
| Backend comparison | 3,580 function-level comparisons | 3,577 IDENTICAL; 3 historical differences |
| Phase 6 isolation and reproduction | 6 recorded test subjects | Reproduction and post-fix regression records generated |
| Phase 7 report validation | 51 cross-source checks; 22 checklist items | 51 checks passed; 7 MET / 15 PARTIAL / 0 NOT_MET |

### Dtype coverage

The dtype support matrix contains 106 instruction/dtype combinations:

| Specification status | Combinations |
|---|---:|
| `SPEC_SUPPORTED` | 76 |
| `SPEC_UNSUPPORTED` | 30 |
| **Total** | **106** |

Phase 4 executes all 76 supported combinations. The 2,322 test cases cover:

| dtype | Cases |
|---|---:|
| i32 | 708 |
| u32 | 628 |
| f16 | 120 |
| bf16 | 120 |
| f32 | 746 |
| **Total** | **2,322** |

### Negative Dialect probes

The separate negative-input campaign contains 20 hand-constructed invalid MLIR inputs.

| Compile result | Cases |
|---|---:|
| Diagnostic rejection (`DIAG`) | 12 |
| Compiler signal (`SIGNAL`) | 2 |
| Accepted by the compile pipeline (`ACCEPT`) | 6 |
| Timeout | 0 |

The six accepted inputs were also executed on gem5: 4 `GUEST_PASS`, 2 `GUEST_FAIL`.

## Quick Start

### Requirements

The test environment uses the following components:

| Component | Recorded version / configuration | Purpose |
|---|---|---|
| Host OS | Ubuntu 26.04.1 LTS | Test host |
| Python | 3.12.14 | Test generation and result processing |
| Buddy MLIR | `buddy-opt`, `buddy-translate`, `buddy-llc` | Dialect verification, lowering and backend compilation |
| LLVM / AME LLVM | LLVM 24.0.0git; AME LLVM `ztt-v0.6` | Clang, LLD and disassembly |
| AME-gem5 | 25.1.1.1-dev | RISC-V AME simulation |
| RISC-V target | `riscv64-unknown-elf`, `lp64d` | Bare-metal compilation |

The negative Dialect campaign used Buddy MLIR v0.1.9. The exact binary versions and hashes for each recorded campaign are stored in `records/environment_snapshot.json` and `records/environment_snapshot.sha256`. Use the snapshot associated with the campaign being reproduced.

### Configure the toolchain

Set the paths for the local toolchain installation:

```bash
export BUDDY_BIN=/path/to/buddy/bin
export AME_GEM5=/path/to/AME_gem5-ztt
export LLVM_ROOT="$AME_GEM5/toolchain/install"
export GEM5_BIN="$AME_GEM5/build/RISCV/gem5.opt"

export PATH="$BUDDY_BIN:$LLVM_ROOT/bin:$PATH"
```

Check that the required tools are available:

```bash
for tool in buddy-opt buddy-translate buddy-llc; do
    "$BUDDY_BIN/$tool" --version | head -2
done

"$LLVM_ROOT/bin/clang" --version
"$LLVM_ROOT/bin/lld" --version
"$GEM5_BIN" --build-info | head -3
```

The test scripts also use standard Linux utilities including `timeout`, `find`, `grep`, `tee`, `awk`, `sed` and `sha256sum`.

## Running Tests

### 1. Handwritten R7 Dialect baseline

The handwritten baseline contains one MLIR test for each of the 20 R7 instructions. Each test runs through verification, AME lowering, LLVM IR translation, backend instruction selection, assembly, linking and gem5 execution.

Run from the companion `AME_Dialect_testing` workspace:

```bash
./run_manual_dialect_gem5_r7.sh
```

Run selected instructions:

```bash
./run_manual_dialect_gem5_r7.sh mcolzip.ew
./run_manual_dialect_gem5_r7.sh mrowshift.ew.x mcolzip.ew
```

Recorded result:

```text
results/manual-dialect-gem5-r7.20261127-042912/
```

Expected summary:

```text
Total:   20
PASS:    20
FAIL:    0
MISSING: 0
```

### 2. Negative Dialect tests

Run the compile-stage negative probes:

```bash
./run_negative_dialect_r7.sh
```

Run gem5 follow-up for inputs accepted by the compiler:

```bash
./run_negative_dialect_gem5_r7.sh
```

Recorded result directories:

```text
results/negative-dialect-r7.20261209-010535/
results/negative-dialect-gem5-r7.20261209-010659/
```

These two scripts are part of the companion `AME_Dialect_testing` workspace.

### 3. Automated Phase 2–5 campaigns

The automated verification workspace contains dedicated generators, runners and mutation tools.

| Stage | Entry point | Output / evidence |
|---|---|---|
| Phase 2 case generation | `src/generators/gen_cases.py` | `tests/phase2/cases/`, `data/test_case_manifest.jsonl` |
| Phase 2 execution | `src/runner/run_phase2.py` | `results/phase2_runs/` |
| Phase 4 stress generation | `src/generators/gen_stress_cases.py` | `tests/dtype/stress_v1/` |
| Phase 4 execution | Phase runner and `results/phase4_runs/stress_v1/` | `data/stress_case_manifest.phase4.jsonl` |
| Phase 5 model mutation | `src/mutation/run_campaign.py` | `data/mutant_summary.json`, `results/mutation/` |
| Phase 5 MLIR mutation | `src/mutation/gen_mlir_dtype_mutants.py` and related judge/finalize scripts | `tests/mutation/mlir_dtype/`, `data/mutant_mlir_dtype_*` |

The phase runners use the recorded manifests and run configuration. Keep the original `run_id` and output directory for historical results; create a new run directory for each new execution. Refer to the corresponding phase record for the invocation parameters and run configuration.

### 4. Phase 6–7 reporting and validation

After the campaign data is available, rebuild the final statistics and reports:

```bash
python3 src/reporting/build_final_stats.py
python3 src/reporting/render_final_report.py
python3 src/reporting/build_deliverables.py

python3 scripts/check_final_report.py
python3 scripts/check_completion.py
python3 scripts/check_phase_errata.py
python3 scripts/check_phase5_closeout.py
```

The statistics builder writes:

```text
data/final_stats.json
```

The report renderer writes:

```text
records/phase_reports/07_phase_report.md
records/phase_reports/07_phase_report.en.md
```

The completion checker writes:

```text
records/phase_reports/07_completion_checklist.md
```

## Main Components

| Area | Main entry points / artifacts |
|---|---|
| Instruction semantics | `docs/instruction_semantics.md` |
| Test strategy | `docs/test_strategy.md` |
| Independent reference model | `src/reference/` |
| Test generation | `src/generators/` |
| Phase execution | `src/runner/` |
| Mutation testing | `src/mutation/` |
| Reporting | `src/reporting/` |
| Test cases | `tests/phase2/`, `tests/dtype/`, `tests/mutation/` |
| Coverage and manifests | `data/coverage_matrix.csv`, `data/test_case_manifest.jsonl` |
| Phase reports | `records/phase_reports/` |
| Run results | `results/` |
| Environment snapshot | `records/environment_snapshot.json`, `records/environment_snapshot.sha256` |

## Result Interpretation

- `PASS`: the observed DUT output satisfies the configured contract and independent Oracle.
- `FAIL`: the observed output or state does not satisfy the configured check.
- `INCONCLUSIVE`: the required comparison or execution evidence is unavailable.
- `UNSUPPORTED`: the input combination is outside the declared support set.
- `NOT_RUN`: the case was not executed.

Compile success, link success and simulator exit status are recorded separately from functional Oracle results. A successful compile or gem5 process exit alone is not a functional PASS.

Mutation scores are reported separately for model-level and MLIR-level campaigns. The denominators exclude mutants classified as equivalent or otherwise ineligible under the campaign rules.

## Reproducibility and Evidence

Each campaign stores its run ID, case manifest, environment snapshot, per-case result, logs and summary. Important artifacts include:

```text
data/
  datatype_support_matrix.csv
  coverage_matrix.csv
  test_case_manifest.jsonl
  stress_case_manifest.phase4.jsonl
  mutant_manifest.jsonl
  mutant_summary.json

records/
  WORKLOG.md
  decisions.md
  phase_reports/
  environment_snapshot.json
  environment_snapshot.sha256

results/
  phase2_runs/
  phase4_runs/
  phase6_isolation/
  phase6_repro/
  mutation/
```

Large simulator outputs may be stored separately according to repository policy. If a result directory is not committed, retain its manifest, SHA-256 hashes and archive location so that the run remains traceable.

## Citation

The test scope is based on the Ztt v0.6 R7 instruction definitions and the project test plans. See the phase reports and test strategy documents for instruction-level coverage and detailed evidence.

