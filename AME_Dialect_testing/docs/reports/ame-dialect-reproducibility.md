# AME Dialect End-to-End Compilation and gem5 Verification Report

- Report date: 2026-11-26
- Workspace: `/home/dw/AME_Dialect_testing`
- Scope: verify that the **AME Dialect (ZTT v0.6, integer)** lowers to LLVM IR, that the RISC-V backend emits real ZTT machine instructions, that the final ELF carries the correct machine encoding, and that AME gem5 decodes and executes the target instruction with the expected matrix result.

> Note on the reference issue: issue #859 describes a different AME sub-dialect (`BOSCAME`, floating point) where the setup/load/store intrinsics were emitted but the matrix compute instruction was missing. That failure mode is exactly why this report does **not** stop at "an intrinsic exists in the IR": every claim below is backed by the object encoding, the ELF bytes and the gem5 execution trace.

This report intentionally does **not** contain any "Runtime Bridge", "Runtime Function Bridge" or "AME Runtime Software Emulation" analysis. The AME instructions verified here are generated directly by the compiler backend at compile time. The C harness and the bare-metal startup files are only shown as the minimal inputs required to link an ELF and run it in gem5.

---

## 1. Core Objective

Validate the complete chain:

```text
AME Dialect (MLIR)
        |
        v
Buddy MLIR            (buddy-opt --lower-ame)
        |
        v
AME Lowering          (ame.* -> llvm.riscv.ztt.*)
        |
        v
LLVM IR               (buddy-translate --buddy-to-llvmir)
        |
        v
RISC-V ZTT Backend    (buddy-llc, +xame,+xame-gem5)
        |
        v
Assembly (.s)
        |
        v
Object File (.o)
        |
        v
ELF Linking           (ld.lld)
        |
        v
program.elf
        |
        v
AME gem5
        |
        v
Execution Result Verification
```

The nine verification points requested by the task are all addressed in later sections:

1. AME Dialect operations are parsed (`case.mlir`).
2. AME Dialect lowers correctly (`lowered.mlir`, `llvm.call_intrinsic`).
3. LLVM IR carries ZTT intrinsics (`buddy.ll`, `@llvm.riscv.ztt.*`).
4. The RISC-V backend converts intrinsics into real ZTT instructions (`ame_case.s`).
5. The object file contains the correct machine encoding (`ame_case.o`).
6. The ELF contains the target AME instruction (`program.elf`).
7. gem5 decodes and executes the target instruction (`m5out/exec.log`).
8. The matrix result matches the independently derived expectation (`compare.txt`).
9. Another developer can rebuild and reproduce (Section 6, Section 11).

---

## 2. Important Rules Applied

- Every version string below was read from the actual binaries in this environment.
- Every Git commit was checked with `git log`/`git show-ref` where a repository exists; otherwise it is marked `Not verified`.
- Every test result is taken from real logs produced by this workspace.
- No source file, test case, or toolchain configuration was modified. Only new artifacts and this document were created.
- No destructive Git command (`reset`, `clean`) was run.

---

## 3. Environment Information

### 3.1 Host Environment

Captured with `uname -a`, `cat /etc/os-release`, `lscpu`, `free -h`.

| Item | Value |
|---|---|
| Operating System | Ubuntu 26.04.1 LTS (Resolute Raccoon) |
| Linux kernel | `7.0.0-43-generic #43-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:25:25 UTC 2026` |
| CPU model | Hygon C86-4G (OPN:5480), AuthenticAMD family 24 |
| CPU architecture | `x86_64` (host); guest is RISC-V RV64 |
| CPU cores | 32 logical (2 sockets × 16 cores, 1 thread/core) |
| Memory | 60 GiB total (≈48 GiB available), 8 GiB swap |
| Virtualization | KVM guest (`Hypervisor vendor: KVM`, `Virtualization type: full`) |

> All compilation and simulation happened inside a KVM x86_64 virtual machine. The RISC-V code is executed by AME gem5, **not** on RISC-V hardware.

### 3.2 Toolchain Versions

The table separates the **version actually used by the pipeline** from binaries that merely exist on the host. Paths are absolute and were verified to exist.

| Component | Actual path used | Version | Git commit / branch | Verified |
|---|---|---|---|---|
| Buddy MLIR (`buddy-opt`/`buddy-translate`/`buddy-llc`) | `/home/dw/AME_Dialect_env/buddy-v0.1.8/bin/` | `PACKAGE_VERSION "0.1.8"`, `LLVM version 24.0.0git` | Commit **Not verified** (release binary tarball `buddy-0.1.8.tar.zst`; no embedded commit). Branch N/A | Version verified, commit not |
| AME Dialect source | Ruyi LLVM fork (backend/ISA) + Buddy dialect (binary only) | ZTT v0.6 ISA; `isa/instructions.csv` inventory has 138 entries | See Ruyi LLVM row | Partial |
| LLVM (backend + tools) | same as Buddy tools | `24.0.0git` | — | Yes |
| RISC-V ZTT backend | Ruyi LLVM fork | features `+m,+f,+d,+xame,+xame-gem5`, ELF attr `ztt0p6_xame0p6` | `4c96d4ccc681202e1c845f5b65b73fc12c3e9d89` (`[RISCV] Add Ztt runtime examples`, 2026-10-22) | Yes |
| Ruyi LLVM / clang | `/home/dw/AME_Dialect_env/ruyi-build/bin/clang` | `clang version 24.0.0git`, build config `+assertions` | `4c96d4ccc681202e1c845f5b65b73fc12c3e9d89` | Yes |
| Linker | `/home/dw/AME_Dialect_env/ruyi-build/bin/ld.lld` | `LLD 24.0.0` | `4c96d4ccc...` | Yes |
| Assembler | integrated in `buddy-llc` (LLVM MC) | LLVM `24.0.0git` | — | Yes |
| gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` | `25.1.1.1-dev`, compiled `Nov 18 2026 03:44:44` | Commit **Not verified** (extracted release, no `.git`) | Version verified, commit not |
| GCC (host) | `gcc` | `gcc (conda-forge gcc 15.2.0-7) 15.2.0` | — | Yes (not used for kernel) |
| RISC-V GCC (bare-metal) | `/home/dw/toolchains/riscv-gcc/bin/riscv-none-elf-gcc` | `15.2.0` | — | Exists, not used by this pipeline |
| CMake | `cmake` | `3.31.1` | — | Yes (used to build Ruyi LLVM) |
| Ninja | `ninja` | `1.13.2` | — | Yes |
| Python | `python3` | `3.12.14` | — | Yes |
| GNU binutils (inspection) | `/usr/bin/readelf`, `/usr/bin/nm`, `/usr/bin/od` | GNU Binutils `2.46` | — | Yes |
| GNU `as`/`ld` | system | `2.46` | — | Available, not used for the kernel |

Notes:

- The Ruyi build tree contains `clang`, `clang++`, `ld.lld`, `llvm-objdump`, `llvm-mc`, `llvm-ar`, but **not** `llvm-nm`/`llvm-readelf`. Symbol/relocation inspection therefore uses `llvm-objdump -t/-r` plus GNU `nm`/`readelf`.
- `/home/dw/AME_Dialect_env/buddy/source` is a Git checkout at commit `3eb2730da284fe38a5c8498a42b69c619c70d0ad` (2026-11-12, `[midend][VIR] Lower integer matmuls ... #1058`). That tree is the **legacy pre-ZTT AME** (it does not define `mrowscatadd`) and is **not** the source of the `v0.1.8` binaries used here. `buddy-opt` v0.1.8 registers the ZTT v0.6 op set (verified: `mrowscatadd` present; v0.1.4 does not contain it).

### 3.3 Build Configuration

| Parameter | Value | Source |
|---|---|---|
| Target triple (backend) | `riscv64` | `buddy-llc -mtriple=riscv64` |
| Target triple (C harness) | `riscv64-unknown-elf` | `clang --target=...` |
| `-mattr` (backend) | `+m,+f,+d,+xame,+xame-gem5` | `ame/run.sh:58` |
| `-target-abi` | `lp64d` | `ame/run.sh:66-69` |
| `-march` (C) | `rv64gc_ztt` | `ame/run.sh:59` |
| `-mabi` (C) | `lp64d` | `ame/run.sh:59` |
| ZTT profile | `clang-runtime-u32-m32-a4` | `ame/run.sh:10,60` |
| Profile meaning | runtime `N` (square size fixed at run time), UDS = 32 bits, 32 M registers, 4 ACC registers | `RISCVZttProfile.h`/`.cpp` |
| C flags | `-mcmodel=medany -O2 -ffreestanding -fno-builtin -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize -Wall -Wextra -Werror -nostdlib -c` | `ame/run.sh:59-62` |
| Backend extra | `-verify-machineinstrs` | `ame/run.sh:67,69` |
| Linker flags | `-m elf64lriscv --static -nostdlib -T link.ld --gc-sections --build-id=none` | `ame/run.sh:74-75` |
| CMake (Ruyi LLVM) | built with assertions (`build config: +assertions`); CMake `3.31.1`, Ninja `1.13.2` | `logs/ruyi-cmake.log`, `logs/ruyi-build.log` |

Guest-observed architectural state at run time (read by the harness from CSRs, `run.log`): `N=4 UDS=32 owner=0 MS=1`, i.e. 4×4 matrices, 32-bit UDS, AME not yet owned at entry, `mstatus.XS/VS`-style AME state field non-zero.

---

## 4. Workspace and Project Structure

Actual top-level layout (results/`m5out` clutter removed):

```text
/home/dw/AME_Dialect_testing/
├── ame/                       # AME Dialect route (this report)
│   ├── gen_case.py            # JSON -> case.mlir + case_data.h
│   ├── run.sh                 # single-case pipeline: lower/build/simulate
│   ├── run-r7.sh              # batch: 20 base R7 instructions
│   ├── run-r7-variations.sh   # batch: 21 R7 variations
│   ├── main.c                 # guest checker (calls ame_case, compares words)
│   ├── compare.py             # host-side actual-vs-expect word compare
│   └── results/               # batch + per-case evidence directories
│       ├── r7-ame-batch.20261126-040441/
│       ├── r7-ame-batch.20261126-041931/     # regression re-run
│       └── r7-ame-variations.20261126-044736/
├── isa/                       # shared ZTT case model + direct-ISA route
│   ├── instructions.csv       # ZTT v0.6 inventory (138 rows: syntax/mask/value/fields)
│   ├── examples/*.json        # per-instruction cases (R7 + extra)
│   ├── r7-variations/         # manifest.json + v01..v21 variation cases
│   ├── case_recipe.py         # reference datatype/CSR encoding
│   ├── case_checks.h          # word/status compare helpers used by main.c
│   ├── main.c                 # direct-ISA harness (not used by ame/ route)
│   └── results/               # direct-ISA / backend batches
├── pilot/                     # legacy Buddy v0.1.4 pilot (out of scope)
├── R7_结论登记.md              # direct-ISA R7 conclusion log (reference values)
├── R7_VARIATION_SUMMARY.md    # variation summary
├── 04_测试指南.md, 指令用例设计表.md, 资料/
└── docs/reports/              # this document
```

Key files and their role:

| Path | Purpose |
|---|---|
| `ame/gen_case.py` | Converts a register-level JSON case into SSA-form AME Dialect (`ame.mls.rm`/`ame.msettyp` to load, one `ame.<mnemonic>` target op, `ame.mss.rm` to store). Emits `case.mlir` and `case_data.h`. Per-register datatype descriptors: i32 → `0x40000020`, u32 → `0x20`. |
| `ame/run.sh` | Orchestrates one case: `gen_case.py` → `buddy-opt --lower-ame` → `buddy-translate` → `buddy-llc` (asm + obj) → Ruyi clang (harness objects) → `ld.lld` → gem5. Also locates the single target mnemonic inside `ame_case` and records its PC. |
| `ame/run-r7.sh` | Runs the fixed list of 20 R7 instructions, writes `summary.tsv`. |
| `ame/run-r7-variations.sh` | Runs the 21 variations from `isa/r7-variations/manifest.json`, writes `summary.tsv` and `results.json`. |
| `ame/main.c` | Bare-metal guest checker: validates the gem5 profile (`N=4`, `UDS=32`), calls the generated `run_case()` wrapper, prints `ACTUAL ...`, asserts `PASS case`. |
| `ame/compare.py` | Independent host-side check: reads `case.json` `expect` and the guest `actual.txt`, writes per-word `compare.txt` (`VERDICT MATCH/MISMATCH`). |
| `isa/instructions.csv` | ZTT v0.6 instruction inventory; used to derive operand order and to independently decode machine encodings. |
| `isa/r7-variations/manifest.json` | 21 variation descriptors (file, instruction, intent). |
| `/home/dw/AME_Dialect_env/ruyi-llvm/llvm/lib/Target/RISCV/RISCVInstrInfoZtt.td` | Actual ZTT instruction definitions (e.g. `ZTT_MROWSCATADD_EW`). |
| `/home/dw/AME_Dialect_env/ruyi-llvm/llvm/include/llvm/IR/RISCVZttOperations.td`, `IntrinsicsRISCVZtt.td` | ZTT intrinsic/op definitions used by lowering. |
| `/home/dw/AME_gem5-ztt/example/ame_config.py` | gem5 RISC-V full-system config (MinorCPU, 128 MiB, semihosting). |
| `/home/dw/AME_gem5-ztt/example/common/{crt0.S,runtime.c,link.ld}` | Bare-metal startup, semihosting runtime and linker script (inputs required to build the ELF). |

---

## 5. Test Case Description

Two executed suites exist, plus one set of pre-existing JSON cases that were **not** run through the AME Dialect route.

- **Base suite**: 20 R7 instructions, batch `ame/results/r7-ame-batch.20261126-040441` (re-run `...041931`).
- **Variation suite**: 21 cases, batch `ame/results/r7-ame-variations.20261126-044736`.
- **Pre-existing extra JSON cases** (not exercised on the AME Dialect route in this report): `ame.acquire`, `madd.ew` (two files), `mand.ew`, `mls.rm`, `mmov.m.m`, `mmulacc.2d`, `msqrt.ew`, `mss.rm`, `mss.st`. See Section 10.

PASS criterion (all three required): guest prints `PASS case`, host `compare.py` reports `VERDICT MATCH`, and `exec.log` shows the expected `ztt_<mnemonic>` executed at the recorded target PC.

### 5.1 Base 20 R7 instructions

All 20 are i32 in the base suite. `Expected Instruction` is the ZTT mnemonic; `Encoding` is the exact 32-bit word found in the object/ELF.

| Test ID | Operation | Data Type | Expected Instruction | Target PC | Encoding | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|---|---|
| B01 | `mcolgather.ew` | i32 | `mcolgather.ew m0, m1, m2` | `0x80000960` | `0x6620802b` | JSON `expect` (16 words), `amestatus=0` | 16/16 MATCH | PASS |
| B02 | `mcolid.ew` | i32 | `mcolid.ew m0` | `0x80000918` | `0xa601002b` | 16/16 words, `amestatus=0` | MATCH | PASS |
| B03 | `mcolshift.ew.x` | i32 | `mcolshift.ew.x m1, s2, m2` | `0x80000a98` | `0x682900ab` | 16/16 words | MATCH | PASS |
| B04 | `mcolunzip.ew` | i32 | `mcolunzip.ew m0, m1` | `0x800009e4` | `0xc210002b` | 16/16 words (pair) | MATCH | PASS |
| B05 | `mcolzip.ew` | i32 | `mcolzip.ew m0, m1` | `0x800009e4` | `0xc410002b` | 16/16 words (pair) | MATCH | PASS |
| B06 | `mreduceadd.col` | i32 | `mreduceadd.col m0, m1` | `0x80000938` | `0xa430802b` | 16/16 words | MATCH | PASS |
| B07 | `mreduceadd.row` | i32 | `mreduceadd.row m0, m1` | `0x80000938` | `0xa440802b` | 16/16 words | MATCH | PASS |
| B08 | `mreducemax.col` | i32 | `mreducemax.col m0, m1` | `0x80000934` | `0xa450802b` | 16/16 words | MATCH | PASS |
| B09 | `mreducemax.row` | i32 | `mreducemax.row m0, m1` | `0x80000934` | `0xa460802b` | 16/16 words | MATCH | PASS |
| B10 | `mreducemin.col` | i32 | `mreducemin.col m0, m1` | `0x80000938` | `0xa470802b` | 16/16 words | MATCH | PASS |
| B11 | `mreducemin.row` | i32 | `mreducemin.row m0, m1` | `0x80000938` | `0xa480802b` | 16/16 words | MATCH | PASS |
| B12 | `mrowgather.ew` | i32 | `mrowgather.ew m0, m1, m2` | `0x80000964` | `0x6c20802b` | 16/16 words | MATCH | PASS |
| B13 | `mrowid.ew` | i32 | `mrowid.ew m0` | `0x80000920` | `0xa601802b` | 16/16 words | MATCH | PASS |
| B14 | `mrowshift.ew.x` | i32 | `mrowshift.ew.x m1, s2, m2` | `0x80000a98` | `0x6e2900ab` | 16/16 words | MATCH | PASS |
| B15 | `mrowunzip.ew` | i32 | `mrowunzip.ew m0, m1` | `0x800009e4` | `0xc610002b` | 16/16 words (pair) | MATCH | PASS |
| B16 | `mrowzip.ew` | i32 | `mrowzip.ew m0, m1` | `0x800009e4` | `0x7010002b` | 16/16 words (pair) | MATCH | PASS |
| B17 | `mrowscatadd.ew` | i32 | `mrowscatadd.ew m0, m1, m2` | `0x80000968` | `0x7220802b` | 16/16 words | MATCH | PASS |
| B18 | `mcolscatadd.ew` | i32 | `mcolscatadd.ew m0, m1, m2` | `0x80000968` | `0x7420802b` | 16/16 words | MATCH | PASS |
| B19 | `mrowscatmax.ew` | i32 | `mrowscatmax.ew m0, m1, m2` | `0x8000095c` | `0x7620802b` | 16/16 words | MATCH | PASS |
| B20 | `mcolscatmax.ew` | i32 | `mcolscatmax.ew m0, m1, m2` | `0x80000954` | `0x7820802b` | 16/16 words | MATCH | PASS |

### 5.2 R7 Variations (21 cases)

Batch `ame/results/r7-ame-variations.20261126-044736`. Six cases carry a **u32 index matrix** (`m2`): `v01, v02, v18, v19, v20, v21`; the rest are i32.

| ID | Operation | Data Type | Expected Instruction | Target PC | Encoding | Variation focus | Actual Result | Status |
|---|---|---|---|---|---|---|---|---|
| V01 | `mcolgather.ew` | i32 / u32 | `mcolgather.ew m0, m1, m2` | `0x8000096c` | `0x6620802b` | gather reverse + duplicate indices, negative sources | MATCH | PASS |
| V02 | `mrowgather.ew` | i32 / u32 | `mrowgather.ew m0, m1, m2` | `0x8000096c` | `0x6c20802b` | row gather reverse + duplicate (row axis) | MATCH | PASS |
| V03 | `mcolid.ew` | i32 | `mcolid.ew m0` | `0x80000918` | `0xa601002b` | dest prefilled with 888 (full overwrite) | MATCH | PASS |
| V04 | `mrowid.ew` | i32 | `mrowid.ew m0` | `0x80000920` | `0xa601802b` | dest prefilled with 888 (full overwrite) | MATCH | PASS |
| V05 | `mcolshift.ew.x` | i32 | `mcolshift.ew.x m0, a6, m1` | `0x800009f8` | `0x6818002b` | shift amount 0 (identity) | MATCH | PASS |
| V06 | `mcolshift.ew.x` | i32 | `mcolshift.ew.x m0, a6, m1` | `0x800009f8` | `0x6818002b` | shift amount 3 (zero fill) | MATCH | PASS |
| V07 | `mrowshift.ew.x` | i32 | `mrowshift.ew.x m0, a6, m1` | `0x800009f8` | `0x6e18002b` | shift amount 3 (zero fill) | MATCH | PASS |
| V08 | `mcolzip.ew` | i32 | `mcolzip.ew m0, m1` | `0x800009e4` | `0xc410002b` | 100s/500s bands distinguish sources | MATCH | PASS |
| V09 | `mrowzip.ew` | i32 | `mrowzip.ew m0, m1` | `0x800009e4` | `0x7010002b` | row-pair interleave | MATCH | PASS |
| V10 | `mcolunzip.ew` | i32 | `mcolunzip.ew m0, m1` | `0x800009e4` | `0xc210002b` | colzip round-trip restore | MATCH | PASS |
| V11 | `mrowunzip.ew` | i32 | `mrowunzip.ew m0, m1` | `0x800009e4` | `0xc610002b` | rowzip round-trip restore | MATCH | PASS |
| V12 | `mreduceadd.col` | i32 | `mreduceadd.col m0, m1` | `0x80000940` | `0xa430802b` | single-point change, only column 2 sum moves (26→123) | MATCH | PASS |
| V13 | `mreduceadd.row` | i32 | `mreduceadd.row m0, m1` | `0x80000940` | `0xa440802b` | only row 1 sum moves (18→115) | MATCH | PASS |
| V14 | `mreducemax.col` | i32 | `mreducemax.col m0, m1` | `0x8000093c` | `0xa450802b` | column 2 max 12→100, negative matrix | MATCH | PASS |
| V15 | `mreducemax.row` | i32 | `mreducemax.row m0, m1` | `0x8000093c` | `0xa460802b` | row 1 max 11→100 | MATCH | PASS |
| V16 | `mreducemin.col` | i32 | `mreducemin.col m0, m1` | `0x80000938` | `0xa470802b` | negative matrix (signed compare) | MATCH | PASS |
| V17 | `mreducemin.row` | i32 | `mreducemin.row m0, m1` | `0x80000938` | `0xa480802b` | negative matrix (signed compare) | MATCH | PASS |
| V18 | `mrowscatadd.ew` | i32 / u32 | `mrowscatadd.ew m0, m1, m2` | `0x8000096c` | `0x7220802b` | staged add, 3 hits to same row (§6.113 order) | MATCH | PASS |
| V19 | `mrowscatmax.ew` | i32 / u32 | `mrowscatmax.ew m0, m1, m2` | `0x80000954` | `0x7620802b` | staged max, negative init + duplicates (§6.115) | MATCH | PASS |
| V20 | `mcolscatadd.ew` | i32 / u32 | `mcolscatadd.ew m0, m1, m2` | `0x8000096c` | `0x7420802b` | column-direction duplicate-index add | MATCH | PASS |
| V21 | `mcolscatmax.ew` | i32 / u32 | `mcolscatmax.ew m0, m1, m2` | `0x8000095c` | `0x7820802b` | column-direction staged max, negative init | MATCH | PASS |

### 5.3 Cross-artifact consistency

For every case the JSON `expect`, the generated `case.mlir`, the guest checker data in `case_data.h`, and the gem5 `actual.txt` agree word-for-word. This was checked in three independent ways:

- Guest: `main.c` calls `check_words`/`check_state` from `isa/case_checks.h` and prints `PASS case`.
- Host: `ame/compare.py` re-reads `case.json` `expect` and `actual.txt`, writes `VERDICT MATCH`.
- Trace: `target.log` extracts the `ztt_<mnemonic>` line at the recorded PC from `m5out/exec.log`.

All 21 variation `compare.txt` files report `VERDICT MATCH`; all 20 base logs contain `PASS case` and a `ztt_` trace line.

---

## 6. Reproduction Steps

All commands below are the real commands from `ame/run.sh` (single case) and the batch scripts. Paths are absolute.

### Step 1: Environment preparation

```bash
cd /home/dw/AME_Dialect_testing
export AME_GEM5=/home/dw/AME_gem5-ztt
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
export RUYI_CLANG=/home/dw/AME_Dialect_env/ruyi-build/bin/clang
# Optional: GEM5_BIN, ZTT_TIMEOUT, ZTT_TRACE, ZTT_RESULTS
```

`ame/run.sh` probes the dialect before doing anything else (a legacy Buddy only knows `ame.mma`):

```bash
printf 'module {}\n' | "$BUDDY_BIN/buddy-opt" --lower-ame -o /dev/null
```

### Step 2: Generate AME test input

The case is a register-level JSON (fields, types, tiles, expect). Generation:

```bash
python3 ame/gen_case.py <case.json> <outdir>
# -> <outdir>/case.mlir   (AME Dialect)
# -> <outdir>/case_data.h (C checker data: inputs, expected words, extern/wrapper)
```

Input: `isa/examples/<name>.json` or `isa/r7-variations/vNN_*.json`.
Output: `case.mlir`, `case_data.h`.

### Step 3: AME Dialect lowering

```bash
"$BUDDY_BIN/buddy-opt" <outdir>/case.mlir \
    --lower-ame --convert-scf-to-cf --convert-cf-to-llvm \
    --convert-arith-to-llvm --convert-func-to-llvm \
    --reconcile-unrealized-casts -o <outdir>/lowered.mlir
```

Before (representative V18 `case.mlir`, target line):

```mlir
%v10 = ame.mrowscatadd.ew %v3, %v6, %v9 : (!m, !m, !m) -> !m
```

After (`lowered.mlir`):

```mlir
%16 = llvm.call_intrinsic "llvm.riscv.ztt.mrowscatadd.ew"(%9, %12, %15)
      : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>)
      -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
```

### Step 4: LLVM IR generation

```bash
"$BUDDY_BIN/buddy-translate" --buddy-to-llvmir <outdir>/lowered.mlir -o <outdir>/buddy.ll
grep -oE '@llvm\.riscv\.ztt\.[a-z0-9.]+' <outdir>/buddy.ll | sort -u > <outdir>/intrinsics.txt
```

`buddy.ll` (V18) contains the ZTT intrinsic call and declaration:

```llvm
%15 = call target("riscv.ztt.matrix", i32, 4, 4)
    @llvm.riscv.ztt.mrowscatadd.ew.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(
        target("riscv.ztt.matrix", i32, 4, 4) %10,
        target("riscv.ztt.matrix", i32, 4, 4) %12,
        target("riscv.ztt.matrix", i32, 4, 4) %14)
```

`intrinsics.txt` for V18:

```text
@llvm.riscv.ztt.ame.acquire.i64
@llvm.riscv.ztt.ame.release
@llvm.riscv.ztt.mls.rm.triscv.ztt.matrix
@llvm.riscv.ztt.mrowscatadd.ew.triscv.ztt.matrix
@llvm.riscv.ztt.msettyp.triscv.ztt.matrix
@llvm.riscv.ztt.mss.rm.triscv.ztt.matrix
```

### Step 5: Assembly generation

```bash
"$BUDDY_BIN/buddy-llc" <outdir>/buddy.ll \
    -mtriple=riscv64 -mattr=+m,+f,+d,+xame,+xame-gem5 \
    -target-abi=lp64d -verify-machineinstrs -filetype=asm -o <outdir>/ame_case.s
```

`ame_case.s` (V18) target region:

```asm
	ame.acquire	a4, zero
	...
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	li	a0, 32
	msettyp	m2, a0
	mls.rm	m2, a2
	mrowscatadd.ew	m0, m1, m2
	mss.rm	m0, a3
	...
	ame.release
```

### Step 6: Machine instruction verification

Object file:

```bash
"$BUDDY_BIN/buddy-llc" <outdir>/buddy.ll \
    -mtriple=riscv64 -mattr=+m,+f,+d,+xame,+xame-gem5 \
    -target-abi=lp64d -verify-machineinstrs -filetype=obj -o <outdir>/ame_case.o
"$BUDDY_BIN/llvm-objdump" -dr --mattr=+ztt <outdir>/ame_case.o
```

Expected output (V18): `34: 7220802b  mrowscatadd.ew m0, m1, m2`, with `.text` carrying no relocations (the only relocation is the `.eh_frame` CFI record).

### Step 7: Object and ELF generation

Build the harness objects with the Ruyi clang and link with `ld.lld`:

```bash
CFLAGS=(--target=riscv64-unknown-elf -march=rv64gc_ztt -mabi=lp64d
        -mztt-profile=clang-runtime-u32-m32-a4 -mcmodel=medany -O2 -ffreestanding
        -fno-builtin -ffunction-sections -fdata-sections -fno-vectorize
        -fno-slp-vectorize -Wall -Wextra -Werror -nostdlib -c)
RT=/home/dw/AME_gem5-ztt/example/common
"$RUYI_CLANG" "${CFLAGS[@]}" -I"$RT/include" "$RT/crt0.S"    -o <outdir>/crt0.o
"$RUYI_CLANG" "${CFLAGS[@]}" -I"$RT/include" "$RT/runtime.c" -o <outdir>/runtime.o
"$RUYI_CLANG" "${CFLAGS[@]}" -I"$RT/include" -I<outdir> -Iame -Iisa \
    ame/main.c -o <outdir>/main.o
"$(dirname "$RUYI_CLANG")/ld.lld" -m elf64lriscv --static -nostdlib -T "$RT/link.ld" \
    --gc-sections --build-id=none -o <outdir>/program.elf \
    <outdir>/crt0.o <outdir>/runtime.o <outdir>/main.o <outdir>/ame_case.o
```

The target mnemonic must appear exactly once inside `ame_case`; `run.sh` enforces this and records the PC:

```bash
"$BUDDY_BIN/llvm-objdump" -d --mattr=+ztt <outdir>/program.elf > <outdir>/program.dis
# target-lines.txt:  8000096c: 7220802b   mrowscatadd.ew m0, m1, m2
# target-pc.txt:     0x8000096c
```

### Step 8: ELF inspection

```bash
readelf -h  <outdir>/program.elf
readelf -SW <outdir>/program.elf
readelf -sW <outdir>/program.elf
readelf -rW <outdir>/program.elf
readelf -A  <outdir>/program.elf
"$BUDDY_BIN/llvm-objdump" -d --mattr=+ztt <outdir>/program.elf
```

(`llvm-nm`/`llvm-readelf` are absent from the Ruyi build; `llvm-objdump -t/-r` and GNU `nm`/`readelf` are used instead.)

### Step 9: gem5 execution

```bash
"$AME_GEM5/build/RISCV/gem5.opt" -d <outdir>/m5out \
    --debug-flags=Exec --debug-file=exec.log \
    "$AME_GEM5/example/ame_config.py" --cpu minor --mem-size 128MiB \
    --cmd <outdir>/program.elf
```

| gem5 setting | Value |
|---|---|
| Config file | `/home/dw/AME_gem5-ztt/example/ame_config.py` |
| CPU model | `RiscvMinorCPU` (`--cpu minor`, `BaseMinorCPU`) |
| Clock | 1 GHz |
| Memory | 128 MiB (`DDR3_1600_8x8`), range `2147479552:2281697280` |
| Workload | `RiscvBareMetal` + `RiscvSemihosting` |
| Platform | `HiFive` |
| Debug | `--debug-flags=Exec --debug-file=exec.log` |
| ELF path | `<outdir>/program.elf` |

### Step 10: Result verification

```bash
# Guest result and PASS marker
grep -E '^(ACTUAL|PASS case|gem5 exit|gem5_exit|case_exit)' <outdir>/run.log

# Host-side independent word compare
python3 ame/compare.py <outdir>

# Target instruction actually executed at the recorded PC
grep -E "[[:space:]]$(cat <outdir>/target-pc.txt)[[:space:]]" <outdir>/m5out/exec.log \
    | grep ztt_
```

V18 guest output:

```text
N=4 UDS=32 owner=0 MS=1
ACTUAL amestatus 0x0
ACTUAL m0 0x0000006d 0x00000079 0x00000066 0x00000067 0x00000068 0x00000072 0x00000088 0x0000006b 0x0000007b 0x00000073 0x0000007e 0x00000080 0x00000073 0x00000072 0x00000076 0x0000009c
PASS case
gem5 exit: semi:ADP_Stopped_ApplicationExit at tick 193534000
gem5_exit=0
case_exit=0
```

| Result field | Value |
|---|---|
| Executed instruction | `ztt_mrowscatadd_ew` |
| PC | `0x8000096c` (`@ame_case+52`) |
| Machine encoding | `0x7220802b` |
| Destination register | `m0` (matrix) |
| Source registers | `m1`, `m2` (matrix) |
| Matrix result | `6d 79 66 67 68 72 88 6b 7b 73 7e 80 73 72 76 9c` |
| Expected result | identical 16 words |
| Verdict | PASS |
| gem5 exit status | `0` (`ADP_Stopped_ApplicationExit`) |

---

## 7. Compilation Evidence

Representative case: **V18 `mrowscatadd.ew`**, directory
`ame/results/r7-ame-variations.20261126-044736/cases/ame.1fhjFO/`.

| Stage | Artifact | Verification |
|---|---|---|
| AME Dialect | `case.mlir` | `%v10 = ame.mrowscatadd.ew %v3, %v6, %v9 : (!m, !m, !m) -> !m` |
| Lowering | `lowered.mlir` | `llvm.call_intrinsic "llvm.riscv.ztt.mrowscatadd.ew"` |
| LLVM IR | `buddy.ll` | `@llvm.riscv.ztt.mrowscatadd.ew...` call + declaration, `target("riscv.ztt.matrix", i32, 4, 4)` |
| Assembly | `ame_case.s` | `mrowscatadd.ew m0, m1, m2` |
| Object | `ame_case.o` | `7220802b  mrowscatadd.ew m0, m1, m2`; `.text` has 0 relocations |
| ELF | `program.elf` | `0x8000096c: 7220802b  mrowscatadd.ew m0, m1, m2`; bytes `2b 80 20 72` |
| Execution | `m5out/exec.log` | `0x8000096c @ame_case+52 : ztt_mrowscatadd_ew : Matrix : D={...}` |

Distinctions that this report keeps explicit:

- The **AME operation** is `ame.mrowscatadd.ew` (MLIR dialect).
- The **intrinsic** is `llvm.riscv.ztt.mrowscatadd.ew` (LLVM IR).
- The **machine instruction** is `mrowscatadd.ew` (assembly/encoding `0x7220802b`).
- The **ELF bytes** are `2b 80 20 72` at file offset `0x196c`.

The presence of an intrinsic alone is **not** treated as success. Success requires the encoding and the gem5 trace, both shown above.

### 7.1 Independent encoding check (no disassembler)

The 4 bytes at the target PC were read directly from the ELF file and decoded against `isa/instructions.csv`, independent of any disassembler or of gem5:

```text
.text addr=0x80000000 file-off=0x1000; target 0x8000096c -> file offset 0x196c
bytes=2b 80 20 72 => 0x7220802b
csv value=0x7200002b mask=0xfe00707f fields=ms2@20 ms1@15 md@7
(enc & mask)==value -> 0x7200002b==0x7200002b -> True
ms2@ 20 = 2  ms1@ 15 = 1  md@ 7 = 0
```

This confirms the word matches the ZTT v0.6 `mrowscatadd.ew` definition (`RISCVInstrInfoZtt.td`: `ZTT_MROWSCATADD_EW : ZttBinaryInst<0b0111001, "mrowscatadd.ew", ZttM_M_M>`) and that the operand fields are `md=m0, ms1=m1, ms2=m2`.

### 7.2 Backend and dialect provenance

- Backend instruction definitions live in
  `/home/dw/AME_Dialect_env/ruyi-llvm/llvm/lib/Target/RISCV/RISCVInstrInfoZtt.td`.
- Intrinsic/op definitions live in
  `/home/dw/AME_Dialect_env/ruyi-llvm/llvm/include/llvm/IR/RISCVZttOperations.td`
  (`def riscv_ztt_op_mrowscatadd_ew : RISCVZttBinaryWithOld<"mrowscatadd_ew">`)
  and `IntrinsicsRISCVZtt.td`.
- `buddy-llc` v0.1.8 contains the ZTT backend and the `RISCVXAMEState` pass
  (verified via symbols such as `createRISCVXAMEStatePass`, `RISCVXAMEState.cpp`).
- `buddy-opt` v0.1.8 registers the ZTT op set; v0.1.4 does **not** contain
  `mrowscatadd` (0 occurrences vs 4 in v0.1.8).

---

## 8. ELF and Machine Instruction Verification

Representative ELF: `.../cases/ame.1fhjFO/program.elf`.

### 8.1 ELF header (`readelf -h`)

| Field | Value |
|---|---|
| Class | ELF64 |
| Data | 2's complement, little endian |
| Type | `EXEC` |
| Machine | RISC-V |
| Entry point | `0x80000000` |
| Flags | `0x5, RVC, double-float ABI` |
| Program headers | 5 |
| Section headers | 10 |

### 8.2 Sections (`readelf -SW`)

| Nr | Name | Type | Address | Offset | Size | Flags |
|---|---|---|---|---|---|---|
| 1 | `.text` | PROGBITS | `0x80000000` | `0x1000` | `0x984` | AX |
| 2 | `.rodata` | PROGBITS | `0x80000990` | `0x1990` | `0x3c0` | AMS |
| 3 | `.data` | PROGBITS | `0x80000d50` | `0x1d50` | `0x30` | WA |
| 4 | `.bss` | NOBITS | `0x80000d80` | `0x1d80` | `0x840` | WA |
| 5 | `.stack` | NOBITS | `0x800015c0` | `0x1d80` | `0x400000` | WA |
| 6 | `.riscv.attributes` | RISCV_ATTRIBUTES | `0` | `0x1d80` | `0x83` | — |
| 7 | `.symtab` | SYMTAB | `0` | `0x1e08` | `0x11a0` | — |

`readelf -rW`: **"There are no relocations in this file."**

### 8.3 Symbols (`readelf -sW`, FUNC only)

| Value | Size | Bind | Name |
|---|---|---|---|
| `0x80000000` | 66 | GLOBAL | `_start` |
| `0x8000052c` | 78 | GLOBAL | `ztt_baremetal_start` |
| `0x80000042` | 1258 | GLOBAL | `fprintf` |
| `0x80000640` | 758 | GLOBAL | `main` |
| `0x80000938` | 76 | GLOBAL | `ame_case` |
| `0x800005a8` | 152 | LOCAL | `parse_command_line` |
| `0x8000057a` | 46 | LOCAL | `baremetal_exit` |

`ame_case` is the only symbol that contains ZTT instructions.

### 8.4 Target ISA attributes (`readelf -A`)

```text
Tag_RISCV_stack_align: 16-bytes
Tag_RISCV_arch: "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_ztt0p6_xame0p6"
```

The ELF declares `ztt0p6_xame0p6`.

### 8.5 Target instruction in the final ELF (`llvm-objdump -d`)

```text
0000000080000938 <ame_case>:
80000938: a490072b      ame.acquire  a4, zero
8000093c: 00177793      andi         a5, a4, 0x1
80000940: 02078e63      beqz         a5, 0x8000097c
80000944: 40000737      lui          a4, 0x40000
80000948: 02070713      addi         a4, a4, 0x20
8000094c: 80001073      csrw         amestatus, zero
80000950: a237002b      msettyp      m0, a4
80000954: a385002b      mls.rm       m0, a0
80000958: a23700ab      msettyp      m1, a4
8000095c: a38580ab      mls.rm       m1, a1
80000960: 02000513      li           a0, 0x20
80000964: a235012b      msettyp      m2, a0
80000968: a386012b      mls.rm       m2, a2
8000096c: 7220802b      mrowscatadd.ew m0, m1, m2
80000970: a3b6802b      mss.rm       m0, a3
80000974: 80002773      csrr         a4, amestatus
80000978: a4a0002b      ame.release
8000097c: 00070513      mv           a0, a4
80000980: 00008067      ret
```

Target instruction detail:

| Field | Value |
|---|---|
| PC | `0x8000096c` |
| Instruction | `mrowscatadd.ew m0, m1, m2` |
| Machine encoding | `0x7220802b` (bytes `2b 80 20 72`) |
| Destination register | `m0` |
| Source registers | `ms1 = m1`, `ms2 = m2` |
| Runtime descriptors | `m0/m1 = 0x40000020` (i32), `m2 = 0x20` (u32, set via `li a0,32; msettyp m2,a0`) |

---

## 9. gem5 Execution Evidence

The target instruction is proven to enter gem5 execution (not only compilation) by the `Exec` trace at the recorded PC. V18 window:

```text
0x80000938 @ame_case    : ztt_ame_acquire   : IntAlu   : D=0x0000000000000001
0x8000094c @ame_case+20 : csrrw zero, amestatus, zero : No_OpClass : D=0x0
0x80000950 @ame_case+24 : ztt_msettyp       : Matrix   : D={[20000040_00000000_...]}
0x80000954 @ame_case+28 : ztt_mls_rm        : MemRead  : D={[64000000_65000000_...]}
0x80000958 @ame_case+32 : ztt_msettyp       : Matrix   : D={[20000040_00000000_...]}
0x8000095c @ame_case+36 : ztt_mls_rm        : MemRead  : D={[0a000000_14000000_...]}
0x80000964 @ame_case+44 : ztt_msettyp       : Matrix   : D={[20000000_00000000_...]}
0x80000968 @ame_case+48 : ztt_mls_rm        : MemRead  : D={[02000000_00000000_...]}
0x8000096c @ame_case+52 : ztt_mrowscatadd_ew : Matrix  : D={[6d000000_79000000_66000000_67000000],[68000000_72000000_88000000_6b000000],[7b000000_73000000_7e000000_80000000],[73000000_72000000_76000000_9c000000],...}
0x80000970 @ame_case+56 : ztt_mss_rm        : MemWrite : A=0x80001580
0x80000974 @ame_case+60 : csrrs a4, amestatus, zero : No_OpClass : D=0x0
0x80000978 @ame_case+64 : ztt_ame_release   : IntAlu
```

The matrix destination `D={...}` of `ztt_mrowscatadd_ew` is exactly the expected result:
`6d 79 66 67 68 72 88 6b 7b 73 7e 80 73 72 76 9c` (little-endian words).

### 9.1 Execution table (all cases)

PC, mnemonic and status for all 41 executed cases (encoding available per case in Section 5):

| Case | Target PC | gem5 mnemonic | Result | Status |
|---|---|---|---|---|
| B01 mcolgather.ew | `0x80000960` | `ztt_mcolgather_ew` | MATCH | PASS |
| B02 mcolid.ew | `0x80000918` | `ztt_mcolid_ew` | MATCH | PASS |
| B03 mcolshift.ew.x | `0x80000a98` | `ztt_mcolshift_ew_x` | MATCH | PASS |
| B04 mcolunzip.ew | `0x800009e4` | `ztt_mcolunzip_ew` | MATCH | PASS |
| B05 mcolzip.ew | `0x800009e4` | `ztt_mcolzip_ew` | MATCH | PASS |
| B06 mreduceadd.col | `0x80000938` | `ztt_mreduceadd_col` | MATCH | PASS |
| B07 mreduceadd.row | `0x80000938` | `ztt_mreduceadd_row` | MATCH | PASS |
| B08 mreducemax.col | `0x80000934` | `ztt_mreducemax_col` | MATCH | PASS |
| B09 mreducemax.row | `0x80000934` | `ztt_mreducemax_row` | MATCH | PASS |
| B10 mreducemin.col | `0x80000938` | `ztt_mreducemin_col` | MATCH | PASS |
| B11 mreducemin.row | `0x80000938` | `ztt_mreducemin_row` | MATCH | PASS |
| B12 mrowgather.ew | `0x80000964` | `ztt_mrowgather_ew` | MATCH | PASS |
| B13 mrowid.ew | `0x80000920` | `ztt_mrowid_ew` | MATCH | PASS |
| B14 mrowshift.ew.x | `0x80000a98` | `ztt_mrowshift_ew_x` | MATCH | PASS |
| B15 mrowunzip.ew | `0x800009e4` | `ztt_mrowunzip_ew` | MATCH | PASS |
| B16 mrowzip.ew | `0x800009e4` | `ztt_mrowzip_ew` | MATCH | PASS |
| B17 mrowscatadd.ew | `0x80000968` | `ztt_mrowscatadd_ew` | MATCH | PASS |
| B18 mcolscatadd.ew | `0x80000968` | `ztt_mcolscatadd_ew` | MATCH | PASS |
| B19 mrowscatmax.ew | `0x8000095c` | `ztt_mrowscatmax_ew` | MATCH | PASS |
| B20 mcolscatmax.ew | `0x80000954` | `ztt_mcolscatmax_ew` | MATCH | PASS |
| V01 mcolgather.rev | `0x8000096c` | `ztt_mcolgather_ew` | MATCH | PASS |
| V02 mrowgather.rev | `0x8000096c` | `ztt_mrowgather_ew` | MATCH | PASS |
| V03 mcolid.sentinel | `0x80000918` | `ztt_mcolid_ew` | MATCH | PASS |
| V04 mrowid.sentinel | `0x80000920` | `ztt_mrowid_ew` | MATCH | PASS |
| V05 mcolshift.zero | `0x800009f8` | `ztt_mcolshift_ew_x` | MATCH | PASS |
| V06 mcolshift.three | `0x800009f8` | `ztt_mcolshift_ew_x` | MATCH | PASS |
| V07 mrowshift.three | `0x800009f8` | `ztt_mrowshift_ew_x` | MATCH | PASS |
| V08 mcolzip.bands | `0x800009e4` | `ztt_mcolzip_ew` | MATCH | PASS |
| V09 mrowzip.bands | `0x800009e4` | `ztt_mrowzip_ew` | MATCH | PASS |
| V10 mcolunzip.roundtrip | `0x800009e4` | `ztt_mcolunzip_ew` | MATCH | PASS |
| V11 mrowunzip.roundtrip | `0x800009e4` | `ztt_mrowunzip_ew` | MATCH | PASS |
| V12 mreduceadd.col.point | `0x80000940` | `ztt_mreduceadd_col` | MATCH | PASS |
| V13 mreduceadd.row.point | `0x80000940` | `ztt_mreduceadd_row` | MATCH | PASS |
| V14 mreducemax.col.point | `0x8000093c` | `ztt_mreducemax_col` | MATCH | PASS |
| V15 mreducemax.row.point | `0x8000093c` | `ztt_mreducemax_row` | MATCH | PASS |
| V16 mreducemin.col.neg | `0x80000938` | `ztt_mreducemin_col` | MATCH | PASS |
| V17 mreducemin.row.neg | `0x80000938` | `ztt_mreducemin_row` | MATCH | PASS |
| V18 mrowscatadd.staged | `0x8000096c` | `ztt_mrowscatadd_ew` | MATCH | PASS |
| V19 mrowscatmax.staged | `0x80000954` | `ztt_mrowscatmax_ew` | MATCH | PASS |
| V20 mcolscatadd.staged | `0x8000096c` | `ztt_mcolscatadd_ew` | MATCH | PASS |
| V21 mcolscatmax.staged | `0x8000095c` | `ztt_mcolscatmax_ew` | MATCH | PASS |

Six levels are distinguished and all hold for every case:

1. Compilation succeeded (`buddy-opt`/`buddy-translate` produced IR with the intrinsic).
2. Assembly succeeded (`buddy-llc -filetype=asm`).
3. ELF linked (`ld.lld` produced `program.elf`).
4. gem5 decoded the instruction (trace shows `ztt_<mnemonic>`, not a trap/illegal).
5. gem5 executed it (matrix `D=` result appears).
6. The result is correct (guest `PASS case` + host `VERDICT MATCH`).

---

## 10. Test Results

### 10.1 Executed AME Dialect suites

Base suite — `ame/results/r7-ame-batch.20261126-040441` (date 2026-11-26):

| ID | Test Case | Compilation | ELF | gem5 Execution | Result |
|---|---|---|---|---|---|
| B01–B20 | 20 R7 base instructions | OK | OK | OK | PASS (20/20) |

Variation suite — `ame/results/r7-ame-variations.20261126-044736` (date 2026-11-26):

| ID | Test Case | Compilation | ELF | gem5 Execution | Result |
|---|---|---|---|---|---|
| V01–V21 | 21 R7 variations | OK | OK | OK | PASS (21/21) |

Counts (executed):

| Metric | Count |
|---|---|
| Total executed | 41 |
| PASS | 41 |
| FAIL | 0 |
| BLOCKED | 0 |
| NOT RUN | 0 |

The base suite was executed twice on the same host (`...040441` and `...041931`, both 2026-11-26); the second run is a regression check and produced **identical target PCs for 20/20 instructions**.

### 10.2 Pre-existing cases not run through the AME Dialect route

These JSON cases exist under `isa/examples/` but were **not** part of the R7 base/variation batches and were **not** exercised on the AME Dialect route for this report. They are listed as NOT RUN (they may be exercised on the direct-ISA route elsewhere):

| ID | Case file | Instruction | AME Dialect Result |
|---|---|---|---|
| N01 | `ame.acquire.json` | `ame.acquire` | NOT RUN |
| N02 | `madd.ew.json` | `madd.ew` | NOT RUN |
| N03 | `mand.ew.json` | `mand.ew` | NOT RUN |
| N04 | `mls.rm.json` | `mls.rm` | NOT RUN (used internally by kernels) |
| N05 | `mmov.m.m.json` | `mmov.m.m` | NOT RUN |
| N06 | `mmulacc.2d.json` | `mmulacc.2d` | NOT RUN |
| N07 | `msqrt.ew.json` | `msqrt.ew` | NOT RUN |
| N08 | `mss.rm.json` | `mss.rm` | NOT RUN (used internally by kernels) |
| N09 | `mss.st.json` | `mss.st` | NOT RUN |
| N10 | `ownership-trap.json` | `madd.ew` (trap case) | NOT RUN (trap cases are rejected by `gen_case.py`) |

### 10.3 Aggregated counts

| Category | Total | PASS | FAIL | BLOCKED | NOT RUN |
|---|---|---|---|---|---|
| R7 base (executed) | 20 | 20 | 0 | 0 | 0 |
| R7 variations (executed) | 21 | 21 | 0 | 0 | 0 |
| Pre-existing extra cases (not in suite) | 10 | 0 | 0 | 0 | 10 |
| **In-scope executed total** | **41** | **41** | **0** | **0** | **0** |

All executed results come from the same toolchain (Buddy v0.1.8 / Ruyi `4c96d4ccc` / gem5 `25.1.1.1-dev`) and the same host, on 2026-11-26.

---

## 11. Reproducibility Analysis

| Level | Description | This report |
|---|---|---|
| R0 | Source + description only | — |
| R1 | One verification in the current environment | — |
| R2 | Multiple runs in the same environment, identical results | **Achieved** |
| R3 | Clean-environment rebuild and verify | Not achieved |
| R4 | Independent machine/environment reproduction | Not achieved |

Per-aspect assessment:

- **Environment reproducibility: R1.** The host and toolchain are documented precisely, but the toolchain was pre-built; a from-scratch rebuild was not performed in this session.
- **Build reproducibility: R1.** Ruyi LLVM was built earlier (`logs/ruyi-*`); this session did not rebuild it. Compiler outputs for a given case are deterministic (see hashes), but a clean rebuild was not attempted.
- **Execution reproducibility: R2.** Re-running V18 produced a byte-identical ELF/object and identical results; the base suite was run twice with identical target PCs.
- **Result reproducibility: R2.** The matrix result and `VERDICT MATCH` are identical across runs.

**Overall: R2** (same-environment repeated runs are consistent). R3/R4 require a clean rebuild and/or a second machine, which were not performed.

### 11.1 Determinism evidence (V18 re-run)

A fresh run into `/tmp/opencode/ame-rerun/ame.wGgQFP` produced identical artifacts:

| Artifact | Original vs re-run |
|---|---|
| `ame_case.o` | IDENTICAL (`64445acc...`) |
| `program.elf` | IDENTICAL (`9f4c1fc4...`) |
| `ame_case.s` | IDENTICAL (`e3b009d8...`) |
| `buddy.ll` | IDENTICAL (`c07e7fa1...`) |
| `case.mlir` | IDENTICAL (`ffa13e13...`) |
| `actual.txt` (matrix result) | IDENTICAL |
| `target-pc.txt` | IDENTICAL (`0x8000096c`) |

(`exec.log` and `stats.txt` differ between runs because they contain tick counts and timestamps; this is expected and does not affect the result.)

### 11.2 SHA-256 of key artifacts (V18, original batch)

```text
9f4c1fc4617ea33e0a2d6c6381f374bb46d06752a28caa3f6e56ce3a6050ffeb  program.elf
64445acc5373e6a9d59dbc8a5bd31c49c3526fd096535bfc3ab77beb48f7ac1c  ame_case.o
e3b009d8a6a732364787ec566b449962722f401d9dbae1b99152465b6a333ffc  ame_case.s
c07e7fa11924cbadb9c969989a3f57b203ff2e794122b3848ca02930be0b82b9  buddy.ll
dbd6962ec518206565376d9ec9b85ddc563312a6ec8021dac274e382d12044ea  lowered.mlir
ffa13e13e9039e0e9693a3b658e5e792907969a5671447699c22e3f1a4cdd43c  case.mlir
be03b4677553fdff632e77a204fbf3ede5a20b1c574c4b58cadc0ff0e89d87be  m5out/exec.log   (run-specific)
fc278a2b3df7ebff92ca375e534e817733483c5af0cc2527f34dcdc28bdfa3a0  m5out/stats.txt  (run-specific)
```

Base path: `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.1fhjFO/`.

---

## 12. Limitations and Known Issues

- **Instruction coverage is partial.** `isa/instructions.csv` defines 138 ZTT v0.6 instructions; only the 20 R7 instructions (+ 21 variations) are exercised end-to-end on the AME Dialect route. The remaining instructions are not covered here.
- **Pre-existing extra cases not run.** `madd.ew`, `mand.ew`, `mmov.m.m`, `mmulacc.2d`, `msqrt.ew`, `mss.st`, `ame.acquire`, and the `ownership-trap` case were not exercised on the AME Dialect route (Section 10.2).
- **Trap cases unsupported.** `gen_case.py` rejects `expect_trap` cases on this route; the `ownership-trap` case is therefore not runnable here.
- **Simulation only.** All execution is under AME gem5 (`25.1.1.1-dev`). This is **not** real RISC-V hardware verification.
- **Two non-dialect inline-asm lines.** Every kernel contains a fixed pair of CSR inline-asm lines (`csrw amestatus, zero` / `csrr ..., amestatus`) because the AME Dialect has no op for them; this matches the upstream AME demo style. The matrix compute instruction itself is a genuine dialect op.
- **Buddy v0.1.8 commit not verified.** The release is a binary tarball without an embedded commit; the local `buddy/source` checkout (`3eb2730`) is the legacy pre-ZTT AME and is not the release source. gem5 also has no `.git`, so its commit is `Not verified`.
- **No clean-room rebuild (R3) and no second machine (R4).** Reproducibility is established at R2 only.
- **Tooling gaps.** `llvm-nm`/`llvm-readelf` are absent from the Ruyi build; inspection relies on `llvm-objdump -t/-r` and GNU `nm`/`readelf`.
- **gem5 warnings.** The run prints benign warnings (DRAM capacity vs 128 MiB range, unimplemented RVA23S64 extensions, legacy stats, `badaddr_responder` read at `0x18`). They do not affect the target instruction execution or result.

---

## 13. Artifacts

Representative V18 evidence directory
`ame/results/r7-ame-variations.20261126-044736/cases/ame.1fhjFO/`:

```text
ame.1fhjFO/
├── case.json           # input (register-level JSON; expect unmodified)
├── case.mlir           # AME Dialect
├── lowered.mlir        # AME -> llvm.call_intrinsic
├── buddy.ll            # LLVM IR with @llvm.riscv.ztt.*
├── intrinsics.txt      # extracted ZTT intrinsics
├── ame_case.s          # backend assembly
├── ame_case.o          # object (machine encoding)
├── ame_case.dis        # objdump of ame_case only
├── program.elf         # final linked ELF
├── program.dis         # objdump of the ELF
├── target-lines.txt    # target instruction line + encoding
├── target-pc.txt       # 0x8000096c
├── target.log          # ztt_<mnemonic> line at the target PC
├── actual.txt          # guest ACTUAL result words
├── compare.txt         # host actual-vs-expect (VERDICT MATCH)
├── run.log             # gem5 console (PASS case, exit status)
├── build.log           # tool versions from the build step
├── case_data.h         # generated checker data
├── crt0.o, runtime.o, main.o   # harness objects (link inputs)
└── m5out/
    ├── config.ini
    ├── config.json
    ├── exec.log        # Exec trace (target instruction executed)
    ├── stats.txt
    └── citations.bib
```

Batch-level artifacts:

```text
ame/results/r7-ame-batch.20261126-040441/{summary.tsv, logs/*.log}
ame/results/r7-ame-batch.20261126-041931/{summary.tsv, logs/*.log}
ame/results/r7-ame-variations.20261126-044736/{summary.tsv, results.json, logs/*.log, cases/ame.*/}
```

---

## 14. Final Conclusion

1. **Does the AME Dialect lower correctly?** Yes. `buddy-opt --lower-ame` turns `ame.<mnemonic>` into `llvm.call_intrinsic "llvm.riscv.ztt.<mnemonic>"` for all 41 executed cases (representative: `ame.mrowscatadd.ew` → `llvm.riscv.ztt.mrowscatadd.ew`).
2. **Does the LLVM IR carry correct ZTT intrinsics?** Yes. `buddy.ll` contains `@llvm.riscv.ztt.*` calls/declarations with `target("riscv.ztt.matrix", i32, 4, 4)` types.
3. **Does the RISC-V backend emit real ZTT machine instructions?** Yes. `buddy-llc` produces `ame_case.s`/`ame_case.o` with genuine ZTT instructions; e.g. `mrowscatadd.ew` → `0x7220802b`. Backend definitions are in the Ruyi LLVM fork (`RISCVInstrInfoZtt.td`).
4. **Does the ELF contain the correct encoding?** Yes. `program.elf` at `0x8000096c` holds bytes `2b 80 20 72` (`0x7220802b`), independently confirmed against `isa/instructions.csv`, with the declared `ztt0p6_xame0p6` attribute and no relocations.
5. **Does gem5 execute the target instruction?** Yes. `m5out/exec.log` shows `ztt_mrowscatadd_ew` (Matrix class) executing at `0x8000096c` with a produced matrix result; no trap/illegal.
6. **Is the result correct?** Yes. Guest `PASS case`, host `VERDICT MATCH` (16/16 words), `amestatus = 0`, `gem5_exit = 0`.
7. **What is the current coverage?** 41 executed AME Dialect cases (20 R7 base + 21 variations), all PASS; this is a subset of the 138-instruction ZTT v0.6 inventory. 10 additional pre-existing JSON cases were not run (NOT RUN).
8. **What reproducibility level is reached?** **R2** — multiple runs in this environment are identical (byte-identical `program.elf`/`ame_case.o`, identical results, identical target PCs across two base runs). R3/R4 were not attempted.
9. **What remains open?** Broader instruction coverage (118 of 138 instructions), the 10 NOT RUN cases, real-hardware verification, clean-room rebuild (R3) and independent-machine reproduction (R4), and a verified Git commit for the Buddy v0.1.8 and gem5 releases.

---

## 15. Output Requirements Checklist

- English technical document: yes.
- Structured Markdown with tables and command blocks: yes.
- Original log excerpts preserved for key results: yes (Sections 6–9).
- Accurate versions; real absolute paths: yes.
- Verified vs Not verified clearly separated: yes (Sections 3.2, 11, 12).
- Complete reproduction steps: yes (Section 6).
- No Runtime Bridge / AME Runtime Software Emulation chapter: yes (intentionally excluded).
