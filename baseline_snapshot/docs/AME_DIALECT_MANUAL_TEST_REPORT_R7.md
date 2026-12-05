# Manual AME Dialect Testing and Reproducibility Report

- Report date: 2026-11-27
- Project root: `/home/dw/AME_Dialect_testing`
- Main test script: `run_manual_dialect_gem5_r7.sh`
- Documented run: `results/manual-dialect-gem5-r7.20261127-042912/` (20/20 PASS)
- Scope: the 20 hand-written R7 AME Dialect probes (Ztt v0.6, integer, 4x4 matrix type)

Every claim in this report is backed by a file, a log, or a command output that exists
on this host at the time of writing. Facts that could not be verified are explicitly
marked `Not verified`. Structure and style follow the reference issue
[buddy-compiler/buddy-mlir#859](https://github.com/buddy-compiler/buddy-mlir/issues/859)
(toolchain dependencies, commits, required binaries, environment, step-by-step
reproduction, expected vs. actual behaviour, generated artifacts), but this document is
**not** a bug report: it records a successful workflow and explains how to repeat it.

---

## 1. Overview

The R7 manual Dialect test validates that a hand-written AME Dialect MLIR program can be
carried through the complete tool chain and executed with a numerically checked result:

```text
hand-written .mlir  ->  buddy-opt --lower-ame  ->  buddy-translate  ->  LLVM IR
                    ->  buddy-llc (+xame,+xame-gem5)  ->  RISC-V assembly
                    ->  AME clang (rv64gcv_boscztt, -mboscztt-profile=ame-gem5)  ->  object
                    ->  ld.lld with bare-metal runtime  ->  probe.elf
                    ->  AME-gem5 (RiscvMinorCPU, full-system, semihosting)  ->  PASS/FAIL
```

The latest batch (`manual-dialect-gem5-r7.20261127-042912`, started 04:29:12 UTC,
finished 04:29:48 UTC) executed all 20 cases:

| Metric | Result |
|---|---:|
| Total | 20 |
| PASS | 20 |
| FAIL | 0 |
| MISSING | 0 |

Source of truth: [`results/manual-dialect-gem5-r7.20261127-042912/summary.tsv`](../results/manual-dialect-gem5-r7.20261127-042912/summary.tsv)
and the batch console log
[`results/r7-gem5-all-20261127-042912.log`](../results/r7-gem5-all-20261127-042912.log)
(`grep -c '\[PASS\] Handwritten'` = 20; final block `Total: 20 / PASS: 20 / FAIL: 0 / MISSING: 0`).

Each case is a single-op probe: the hand-written MLIR provides the target `ame.<op>`
together with `ame.msettyp`, `ame.mls.rm` (load) and `ame.mss.rm` (store). The runner
wraps it with AME ownership helpers (`ame.acquire` / `ame.release`), compiles it, links
it with a generated C checker, runs it in AME-gem5, and requires the guest to print
`PASS case` after comparing all 16 result words of every destination register and the
`amestatus` CSR against the expected values of a JSON data case.

---

## 2. Test Objectives and Scope

**Objectives**

1. Prove that each of the 20 R7 operations is registered in the Buddy `ame` dialect,
   parses, and passes MLIR verification.
2. Prove that `--lower-ame` converts the op to the matching `@llvm.riscv.ztt.<mnemonic>`
   intrinsic and that `buddy-translate` emits textual LLVM IR.
3. Prove that `buddy-llc` selects the real Ztt machine instruction (mnemonic present
   in the assembly) and that `ame.acquire`/`ame.release` survive to assembly.
4. Prove that the AME Clang assembler and `ld.lld` accept the output and produce an
   ELF that still contains the target instruction and both ownership instructions.
5. Prove that AME-gem5 executes the ELF to normal application exit
   (`semi:ADP_Stopped_ApplicationExit`) and that the guest-side checker reports
   `PASS case`, i.e. all destination words equal the expected words and `amestatus == 0`.

**In scope**

- 20 instructions: 5 column ops, 6 reduction ops, 5 row ops, 4 scatter ops (Section 6).
- Integer 32-bit matrix type `!llvm.target<"riscv.ztt.matrix", i32, 4, 4>`.
- One JSON data/expected-result case per instruction.

**Out of scope**

- The other 118 Ztt v0.6 instructions, floating-point types, `expect_trap` cases,
  JSON cases with `buffers`/`after`/`csrs` helpers (the runner rejects these).
- Performance, timing accuracy, or hardware verification.
- The 21 "variation" JSON cases in `isa/r7-variations/` (only `v10_mcolunzip.roundtrip`
  is used, because no `isa/examples/mcolunzip.ew.json` exists).

---

## 3. Test Architecture

```mermaid
flowchart TD
    A["Hand-written MLIR<br/>R7_Manual_AME_Dialect_Probes/mlir/*.mlir"] --> B
    J["JSON data + expected words<br/>isa/examples/*.json (test data only)"] --> P
    B["run_manual_dialect_gem5_r7.sh<br/>resolve_mlir / resolve_case"] --> P["prepare_case (python3)<br/>input.with-ownership.mlir<br/>check.c, mapping.txt"]
    P --> V["buddy-opt (parse + verify)<br/>pilot/run.sh verify<br/>-> 'PARSE OK'"]
    V --> L["buddy-opt --lower-ame ...<br/>buddy-translate --buddy-to-llvmir<br/>lower/lowered.mlir, lower/buddy.ll"]
    L --> G{"grep @llvm.riscv.ztt.<op><br/>+ @ame_test_acquire/release"}
    G --> C["buddy-llc -mattr=+m,+xame,+xame-gem5<br/>manual-dialect.s"]
    C --> M{"mnemonic in asm?<br/>ame.acquire/release in asm?"}
    M --> S["strip .attribute 5 (xame0p6)<br/>manual-dialect.clang.s"]
    S --> O["clang -march=rv64gcv_boscztt<br/>-mboscztt-profile=ame-gem5 -c<br/>manual-dialect.o"]
    O --> K["clang ... crt0.S runtime.c main.c trap.S<br/>check.c manual-dialect.o -fuse-ld=lld<br/>probe.elf"]
    K --> D["llvm-objdump --mattr=+boscztt,+boscztt-ame-gem5<br/>probe.dis (+ grep op / ownership)"]
    D --> Q["gem5.opt -d m5out --debug-flags=Exec<br/>ame_config.py --cpu minor --mem-size 128MiB --cmd probe.elf"]
    Q --> R{"exit 0 and 'PASS case' in run.log?"}
    R -->|yes| T["status = PASS<br/>summary.tsv"]
    R -->|no| F["status = GEM5_FAIL / NO_GUEST_PASS<br/>summary.tsv"]
```

Stage-by-stage acceptance criteria (all taken from the script, `run_manual_dialect_gem5_r7.sh`):

| # | Stage | Tool / command (abridged) | Pass criterion | Summary column |
|---|---|---|---|---|
| 0 | Source resolution | `resolve_mlir`, `resolve_case` | exactly one MLIR file and one JSON case | `MLIR_FILE`, `JSON_FILE` |
| 1 | Prepare | `prepare_case` python heredoc | generated `input.with-ownership.mlir`, `check.c`, `mapping.txt` | (status `PREPARE_FAIL` otherwise) |
| 2 | MLIR verify | `buddy-opt input.mlir -o /dev/null` (`pilot/run.sh verify`) | exit 0, prints `PARSE OK` | `VERIFY=0` |
| 3 | Lower + translate | `buddy-opt --lower-ame ... -o lowered.mlir` then `buddy-translate --buddy-to-llvmir` | exit 0, `lower/buddy.ll` non-empty | `LOWER=0` |
| 3b | Intrinsic check | `grep -F "@llvm.riscv.ztt.<mnemonic>" buddy.ll` | match, plus `@ame_test_acquire` and `@ame_test_release` present | `INTRINSIC=YES` |
| 4 | Code generation | `buddy-llc buddy.ll -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5` | exit 0, non-empty `manual-dialect.s` containing the mnemonic and `ame.acquire`/`ame.release` | `LLC=0` |
| 5 | Assemble | `clang --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d -c` | exit 0 | `ASSEMBLE=0` |
| 6 | Link | `clang ... -fuse-ld=lld -nostdlib -static -Wl,-T,link.ld` | exit 0, `probe.elf` contains mnemonic and both ownership instructions in `probe.dis` | `LINK=0` |
| 7 | Simulate | `timeout 60s gem5.opt -d m5out --debug-flags=Exec --debug-file=exec.log ame_config.py --cpu minor --mem-size 128MiB --cmd probe.elf` | exit 0 **and** line `PASS case` in `run.log` | `GEM5=0`, `STATUS=PASS` |

A case is `PASS` only if every stage succeeds. Any failed stage stops that case and
records the failing stage name in `summary.tsv` (`VERIFY_FAIL`, `LOWER_FAIL`,
`INTRINSIC_MISSING`, `LLC_FAIL`, `TARGET_ASM_MISSING`, `ASSEMBLE_FAIL`, `LINK_FAIL`,
`GEM5_FAIL`, `NO_GUEST_PASS`, ...). Cases are isolated; a failure never hides later results.

---

## 4. Repository Layout

Simplified tree (build artefacts and unrelated files omitted):

```text
/home/dw/AME_Dialect_testing/                  # project root (NOT a git repository)
├── run_manual_dialect_gem5_r7.sh              # main end-to-end runner (932 lines)
├── test_r7_all_20.sh                          # compile-only batch (verify -> lower -> llc -> grep)
├── pilot/
│   ├── run.sh                                 # verify / lower / (stock, build, simulate) helpers
│   └── 环境准备.md                             # environment preparation notes
├── R7_Manual_AME_Dialect_Probes/
│   ├── mlir/                                  # 20 hand-written probes (6.025 ... 6.116)
│   ├── manifest.tsv                           # file -> mnemonic (17 remaining probes)
│   ├── README.md                              # compile-only scope statement
│   └── MAPPING_STATUS.md                      # legacy mapping check against AME.td @3eb2730
├── isa/
│   ├── instructions.csv                       # Ztt v0.6 inventory: syntax, mask, value, fields
│   ├── main.c, trap.S                         # guest entry: profile check, trap reporting
│   ├── examples/*.json                        # base data + expected words (19 of 20 cases)
│   └── r7-variations/*.json                   # variation cases (only v10_mcolunzip used)
├── results/
│   ├── manual-dialect-gem5-r7.20261127-042912/    # DOCUMENTED RUN
│   │   ├── summary.tsv
│   │   └── NN.<probe>/                        # one directory per case
│   │       ├── input.with-ownership.mlir      # hand-written probe + ownership helpers
│   │       ├── check.c, mapping.txt, prepare.log
│   │       ├── verify.log, lower-wrapper.log
│   │       ├── lower/{input.mlir,lowered.mlir,buddy.ll,lower.log,translate.log}
│   │       ├── llc.log, manual-dialect.s, manual-dialect.clang.s, target-asm.txt
│   │       ├── assemble.log, manual-dialect.o, link.log, probe.elf
│   │       ├── objdump.log, probe.dis
│   │       ├── run.log                        # gem5 console output incl. guest PASS lines
│   │       └── m5out/{config.ini,config.json,stats.txt,exec.log,...}
│   ├── r7-gem5-all-20261127-042912.log        # console log of the documented run
│   ├── r7-ame-dialect-20.20261127-031136/     # earlier compile-only run (1 VERIFY_FAIL)
│   ├── r7-ame-dialect-20.20261127-031740/     # compile-only run, 20/20 PASS
│   └── manual-dialect-gem5-r7.20261127-041451 / -042140  # single-case pilot runs (mcolzip.ew)
└── docs/
    ├── AME_DIALECT_MANUAL_TEST_REPORT_R7.md   # this document
    └── reports/ame-dialect-reproducibility.md # earlier generated-MLIR report (different route)

/home/dw/AME_Dialect_env/                      # tool area (not a git repo)
├── buddy-v0.1.8/{bin,lib,lib64,include,python_packages,src}   # Buddy MLIR v0.1.8 release install
├── downloads/buddy-0.1.8.tar.zst              # original tarball (sha256 27c59f61...29df1)
├── buddy/source/                              # git checkout 3eb2730 (legacy pre-ZTT tree; NOT used)
├── ruyi-llvm/                                 # RuyiAI llvm-project @4c96d4cc (used by other scripts)
├── ruyi-build/                                # its Ninja build tree (clang/lld/llvm-objdump)
└── logs/{ruyi-fetch.log,ruyi-cmake.log,ruyi-build.log}

/home/dw/AME_gem5-ztt/                         # AME-gem5 source tree (no .git)
├── build/RISCV/gem5.opt                       # simulator binary (25.1.1.1-dev)
├── example/ame_config.py                      # FS configuration used by the runner
├── example/common/{crt0.S,runtime.c,link.ld,include/}   # bare-metal runtime
├── scripts/build_toolchain.sh                 # builds/installs the AME LLVM toolchain
└── toolchain/AME_llvm/                        # git, branch ztt-v0.6 @d51ccae5
    ├── build-boscztt/                         # CMake/Ninja build tree
    └── ../install/bin/{clang,lld,llvm-objdump}            # installed tools
```

---

## 5. Execution Environment and Dependencies

### 5.1 Host Environment

| Item | Value | How it was obtained |
|---|---|---|
| OS | Ubuntu 26.04.1 LTS (resolute) | `cat /etc/os-release` |
| Kernel | Linux 7.0.0-43-generic | `uname -r` |
| Architecture | x86_64 | `uname -m` |
| CPU | Hygon C86-4G (OPN 5480), 2 sockets x 16 cores, 32 CPUs, KVM guest | `lscpu` |
| Memory / disk | 60 GiB RAM; 1.4 TiB free on `/` | `free -h`, `df -h` |
| Shell | GNU bash 5.3.9(1)-release | `bash --version` |
| CMake | 3.31.1 | `cmake --version` |
| Ninja | 1.13.2.git.kitware.jobserver-pipe-1 | `ninja --version` |
| GCC / G++ (host, conda-forge) | 15.2.0 | `gcc --version` |
| SCons | 4.11.1 (gem5 build tool, not used at test time) | `scons --version` |
| GNU binutils | 2.46 (`readelf` used for inspection only) | `readelf --version` |
| coreutils `timeout` | uutils coreutils 0.10.0 | `timeout --version` |
| Active conda env | `TileLang` (`/home/dw/anaconda3/envs/TileLang`) | `conda env list` |

### 5.2 Repository Versions and Git Commits

| Repository / component | Local path | Remote | Branch | Commit | Working tree | Role in this workflow |
|---|---|---|---|---|---|---|
| AME_Dialect_testing (tests) | `/home/dw/AME_Dialect_testing` | none | - | not a git repo | n/a | Hand-written MLIR, scripts, JSON data, results |
| Buddy MLIR **v0.1.8 release install** | `/home/dw/AME_Dialect_env/buddy-v0.1.8` | release tarball `buddy-0.1.8.tar.zst` | n/a | **Not verified** (binary tarball, no embedded commit) | binaries identical to tarball (sha256 of `bin/buddy-opt`, `buddy-llc`, `buddy-translate` match the archive) | **Used**: `buddy-opt`, `buddy-translate`, `buddy-llc` |
| buddy-mlir source checkout (legacy) | `/home/dw/AME_Dialect_env/buddy/source` | `https://github.com/buddy-compiler/buddy-mlir.git` | detached HEAD (shallow, 1 commit) | `3eb2730da284fe38a5c8498a42b69c619c70d0ad` | clean | **Not used** by the run. This tree predates the ZTT op set (`AME.td` defines only `msettype*`, `mzero`, `mlae/mlbe/msce`, `mma.*`; no `mcolgather.ew` etc.). It must not be mistaken for the source of the v0.1.8 binaries. |
| RuyiAI llvm-project (Ruyi LLVM) | `/home/dw/AME_Dialect_env/ruyi-llvm` | `https://github.com/RuyiAI-Stack/llvm-project` | detached FETCH_HEAD (shallow) | `4c96d4ccc681202e1c845f5b65b73fc12c3e9d89` | clean | Used only by other scripts (`ame/run.sh`, `pilot/run.sh build`). **Not used** by `run_manual_dialect_gem5_r7.sh`. |
| AME_llvm (BOSC Ztt v0.6 LLVM) | `/home/dw/AME_gem5-ztt/toolchain/AME_llvm` | `https://github.com/OpenXiangShan/AME_llvm.git` | `ztt-v0.6` | `d51ccae5a8430cf11c91f5c1a562307e8fd3faf1` | **1 modified file** + 1 untracked backup (see note) | **Used**: source of the installed `clang`, `lld`, `llvm-objdump` |
| AME-gem5 | `/home/dw/AME_gem5-ztt` | `https://github.com/OpenXiangShan/AME_gem5` (per `pilot/环境准备.md`) | n/a | **Not verified** (extracted tree without `.git`) | n/a | **Used**: `build/RISCV/gem5.opt`, `example/ame_config.py`, `example/common/*` |
| gem5 (inside AME-gem5) | `/home/dw/AME_gem5-ztt/src` | upstream gem5 | n/a | **Not verified** | n/a | `gem5Version = "25.1.1.1-dev"` (`src/base/version.cc`) |

Note on the AME_llvm working tree: `git status` shows
` M llvm/test/CodeGen/RISCV/boscztt/boscztt-intrinsics-rv64.ll` and an untracked
`boscztt-intrinsics-rv64.ll.backup.20261125-025720`. The diff changes only two lit
`CHECK` lines/`define` lines for `mcolshift.ew.x` / `mrowshift.ew.x` (register
expectation `a0` -> `a1` and an added `i64 %dummy` parameter). It is a test file, not
compiler source; it does not affect the installed binaries (installed 2026-11-18, the
edit is dated 2026-11-25).

How to obtain the unverified commits: for Buddy v0.1.8 there is no local record of
the release commit; check the GitHub release page for `release/v0.1.8` or rebuild from
the tag and compare binary hashes. For AME-gem5, the tree was extracted without
`.git`; `pilot/环境准备.md` records commit `6677b2c8f6e76363050427009d47c5481f9e53bf`
as the AME_gem5 commit used when the environment was first prepared, but this could
not be confirmed against the local tree.

### 5.3 Toolchain Versions

All version strings below were printed by the binaries themselves.

| Component | Version / commit | Executable / path | Notes |
|---|---|---|---|
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-43 | - | Host OS |
| Buddy MLIR | `LLVM version 24.0.0git`, `PACKAGE_VERSION "0.1.8"` | `/home/dw/AME_Dialect_env/buddy-v0.1.8/bin/buddy-opt` | MLIR backend (`ame` dialect, `--lower-ame`) |
| Buddy translate | `LLVM version 24.0.0git` | `/home/dw/AME_Dialect_env/buddy-v0.1.8/bin/buddy-translate` | `--buddy-to-llvmir` |
| Buddy LLC | `LLVM version 24.0.0git`, `Optimized build`, registered targets incl. `riscv64` | `/home/dw/AME_Dialect_env/buddy-v0.1.8/bin/buddy-llc` | RISC-V code generation with `+xame,+xame-gem5` |
| LLVM (Buddy tools) | 24.0.0git | inside Buddy binaries | commit **Not verified** |
| AME LLVM (Clang) | `clang version 24.0.0git (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1)`, `Build config: +assertions` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/clang` (-> `clang-24`) | RISC-V assembler and C compiler (`rv64gcv_boscztt`) |
| LLD | `LLD 24.0.0 (... AME_llvm.git d51ccae5a843...)` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/lld` (`ld.lld` -> `lld`) | Linker (`-fuse-ld=lld`) |
| llvm-objdump | `LLVM version 24.0.0git`, `Optimized build with assertions` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/llvm-objdump` | Disassembly check of `probe.elf` |
| AME-gem5 | `gem5 version 25.1.1.1-dev`, compiled `Nov 18 2026 03:44:44` | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` | Simulator; `RUBY=True`, `PROTOCOL=MI_example`, `USE_RISCV_ISA=True`, `USE_KVM=True`, `HAVE_SYSTEMC=True` (`--build-info`) |
| Python (runner, prepare script) | 3.12.14 (Anaconda) | `/home/dw/anaconda3/envs/TileLang/bin/python3` | `python3` resolved via PATH; only the standard library is used (`json`, `pathlib`, `re`, `csv`, `shlex`) |
| Python (linked into gem5) | `libpython3.12.so.1.0` from the same conda env | `ldd gem5.opt` | gem5 must be run with this env active for its Python deps |
| RISC-V GCC (xPack) | 15.2.0 | `/home/dw/toolchains/riscv-gcc/bin/riscv-none-elf-gcc` | Present, **not used** by this workflow |
| `mlir-translate`, `llc`, `llvm-mc` | not used | - | The reference issue lists them; this workflow uses the Buddy-prefixed equivalents and the Clang integrated assembler instead |

Binary SHA-256 (for exact re-identification):

```text
c52ecfad6305fc2be939ae5f13aff5889eaea32fe1ce0626b5dea6d862e0a0fb  buddy-v0.1.8/bin/buddy-opt
37814e242994f651f30a007c5155538b15c86e5e3b6b0ca1a02d5c9e3d49ce20  buddy-v0.1.8/bin/buddy-llc
7eca2d405552c7ef8723f7b0c4a32de525b7091caec7b46d4ae759dad2745463  buddy-v0.1.8/bin/buddy-translate
27c59f61aa587feccb7e86f946502a8230f123a66aee6ca6866a41ce02e29df1  AME_Dialect_env/downloads/buddy-0.1.8.tar.zst
230da6a00e70d15ccf9e6ffbe8cbc303d69eba24aeeaf93e5d0f65af3a2f14eb  AME_gem5-ztt/build/RISCV/gem5.opt
147c686e7f16df4fa9e1723fe1768b66118079c8f9863a7c2639da32ac61813e  AME_gem5-ztt/toolchain/install/bin/clang-24
a9500185dea478ac453d19eda829efc478179cca376c32e87da2543311bc0809  AME_gem5-ztt/toolchain/install/bin/lld
9317cb20af954baf6181d6a2b63d110b770f6cd8492b28111b94c5b173cdc025  AME_gem5-ztt/toolchain/install/bin/llvm-objdump
```

### 5.4 Build Configuration

**AME LLVM toolchain** (`/home/dw/AME_gem5-ztt/toolchain/AME_llvm/build-boscztt/CMakeCache.txt`):

| Option | Value |
|---|---|
| `CMAKE_BUILD_TYPE` | `Release` (`-O3 -DNDEBUG`) |
| `CMAKE_GENERATOR` / `CMAKE_MAKE_PROGRAM` | `Ninja` / `.../TileLang/bin/ninja` |
| `CMAKE_C_COMPILER` / `CMAKE_CXX_COMPILER` | `.../TileLang/bin/cc` / `.../bin/c++` (conda GCC 15.2.0, `gcc-ar-15`/`gcc-ranlib-15`) |
| `LLVM_ENABLE_PROJECTS` | `clang;lld` |
| `LLVM_TARGETS_TO_BUILD` | `RISCV` |
| `LLVM_EXPERIMENTAL_TARGETS_TO_BUILD` | (empty) |
| `LLVM_ENABLE_ASSERTIONS` | `ON` |
| `LLVM_APPEND_VC_REV` | `ON` |
| `CMAKE_INSTALL_PREFIX` | `/home/dw/AME_gem5-ztt/toolchain/install` |
| `BUILD_SHARED_LIBS` | `OFF` |
| `CMAKE_CXX_STANDARD` | `17` |
| Build targets | `clang lld llvm-objdump` (per `scripts/build_toolchain.sh --src`) |
| Install mode | `source` (`toolchain/install/.ame_toolchain_mode`) |
| Ztt feature spelling | `boscztt` (`-march=rv64gcv_boscztt`), profile `-mboscztt-profile=ame-gem5` -> backend feature `+boscztt-ame-gem5` |
| `ame-gem5` profile geometry | `BoscZttAMEGem5Profile{TileSide=4, MRegisters=32, AccRegisters=4, MaxElementBits=128}` (`llvm/include/llvm/Support/RISCVBoscZtt.h`) |

**Ruyi LLVM** (`/home/dw/AME_Dialect_env/ruyi-build/CMakeCache.txt`, not used by this run,
listed because it is part of the environment): `Release`, `clang;lld`, `RISCV` only,
assertions ON, `LLVM_INCLUDE_TESTS=OFF`, built with `/usr/bin/gcc` 15.2.0 and Ninja.

**Buddy MLIR v0.1.8**: prebuilt release tarball; no CMake cache is available locally, so
its build options are **Not verified**. Runtime evidence of its configuration:
`buddy-opt --help` lists the dialects `ame`, `bosc_ame`, `xt_ame` and the pass
`--lower-ame` ("Lower AME ZTT v0.6 operations to LLVM intrinsic calls"). `strings
buddy-opt` contains 138 non-intrinsic `ame.*` op names plus the matching `ame.intr.*`
names, including all 20 R7 ops and `ame.acquire`/`ame.release`.

**AME-gem5** (`build/RISCV/gem5.build/config`, `--build-info`): `BUILD_ISA=y`,
`USE_RISCV_ISA=y`, `RUBY=y` with `PROTOCOL="MI_example"`, `USE_KVM=y`,
`USE_SYSTEMC=y`, `HAVE_HDF5=False`, `HAVE_PROTOBUF=False`; linked against
`libpython3.12.so.1.0` from the conda `TileLang` env. Built 2026-11-18 03:47 UTC
(`scons build/RISCV/gem5.opt`).

**Simulation configuration used per case** (`m5out/config.ini`): `RiscvSystem`,
full_system=true, `mem_mode=timing`, `mem_ranges=2147479552:2281697280`
(0x7FFFF000 + 128 MiB), `BaseMinorCPU` 1 thread, 1 GHz clock, `cache_line_size=64`,
`RiscvBareMetal` workload with `RiscvSemihosting`, `DDR3_1600_8x8`, Matrix FU with
`issueLat=16/opLat=16` (`--matrix-op-lat` default), ISA `ame_backend_state=available`,
`elen=64`, `vlen=256`, `privilege_mode_set=MSU`.

**Compiler / linker flags used by the runner** (verbatim from `run_manual_dialect_gem5_r7.sh`):

```text
buddy-llc:   -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5
clang (asm): --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d -c
clang (C):   --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d
             -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany
             -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections
             -fno-vectorize -fno-slp-vectorize -DCASE_CUSTOM -I<runtime>/include -I<isa> -I<case>
link:        -fuse-ld=lld -nostdlib -static -Wl,-T,<runtime>/link.ld -Wl,--gc-sections -Wl,--build-id=none
objdump:     -d --mattr=+boscztt,+boscztt-ame-gem5
```

ELF result: `EXEC`, `RISC-V`, entry `0x80000000`, flags `0x5 (RVC, double-float ABI)`,
`.riscv.arch = rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_v1p0_zicsr2p0_zifencei2p0_zmmul1p0_...
_boscztt0p6` (the Buddy `xame0p6` attribute is removed before assembly, see 7.5).

### 5.5 Environment Variables

Only the following variables influence the documented workflow (names and defaults
are taken from the script header):

| Variable | Default in script | Value used in the documented run | Meaning |
|---|---|---|---|
| `BUDDY_BIN` | `$HOME/AME_Dialect_env/buddy-v0.1.8/bin` | `/home/dw/AME_Dialect_env/buddy-v0.1.8/bin` (also exported in `~/.bashrc`) | directory with `buddy-opt`, `buddy-translate`, `buddy-llc` |
| `AME_GEM5` | `$HOME/AME_gem5-ztt` | `/home/dw/AME_gem5-ztt` (exported in `~/.bashrc`) | AME-gem5 source root (`example/ame_config.py`, `example/common`, `build/RISCV/gem5.opt`) |
| `LLVM_ROOT` | `$AME_GEM5/toolchain/install` | `/home/dw/AME_gem5-ztt/toolchain/install` | prefix of `bin/clang` and `bin/llvm-objdump` |
| `CLANG` | `$LLVM_ROOT/bin/clang` | same | assembler / C compiler |
| `LLVM_OBJDUMP` | `$LLVM_ROOT/bin/llvm-objdump` | same | disassembler |
| `GEM5_BIN` | `$AME_GEM5/build/RISCV/gem5.opt` | same | simulator binary |
| `BUDDY_MATTR` | `+m,+xame,+xame-gem5` | default | `-mattr` for `buddy-llc` |
| `BUDDY_LLC_TIMEOUT` | `60s` | default | `buddy-llc` timeout |
| `ZTT_TIMEOUT` | `60s` | default | gem5 timeout |
| `ZTT_TRACE` | `1` | default | `1` adds `--debug-flags=Exec --debug-file=exec.log` |
| `PILOT_RUN` | `$PROJECT_ROOT/pilot/run.sh` | default | verify/lower helper script |
| `MANUAL_MLIR_ROOT` | `$PROJECT_ROOT/R7_Manual_AME_Dialect_Probes/mlir` | default | search root for hand-written MLIR |
| `R7_CASE_DIR` / `ISA_DIR` | `$PROJECT_ROOT/isa` | default | JSON cases, `instructions.csv`, `main.c`, `trap.S` |
| `R7_GEM5_RESULTS` | `$PROJECT_ROOT/results` | default | results root |
| `PATH` | - | conda env `TileLang` first | selects `python3` (3.12.14) used by the runner and required by `gem5.opt` |

No secrets, tokens or keys are involved in this workflow.

---

## 6. Handwritten AME Dialect Test Cases

All 20 probes share the same structure. Common type and helper operations:

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>        // 4x4 matrix of i32 (ame-gem5 profile)
%signed_i32 = arith.constant 1073741856 : i64           // type descriptor 0x40000020 (i32, signed)
%t = ame.msettyp %undef, %signed_i32 : (!m, i64) -> !m  // attach type to an undef matrix value
%m = ame.mls.rm %t, %ptr : (!m, !llvm.ptr) -> !m        // load matrix from memory (row-major)
ame.mss.rm %m, %ptr : (!m, !llvm.ptr) -> ()             // store matrix to memory
```

The function signature is `func.func @probe_<mnemonic with . -> _>(%ptrs..., optional %i64)`,
and every pointer argument is used by exactly one `ame.mls.rm` or `ame.mss.rm`
(the runner enforces this so that C buffers can be mapped 1:1 to matrix registers).

### 6.1 Column Operations

| # | Case | MLIR source | Operation | Operands / types | Validation condition |
|---|---|---|---|---|---|
| 1 | `mcolgather.ew` | `R7_Manual_AME_Dialect_Probes/mlir/6.025_mcolgather_ew.mlir` | `ame.mcolgather.ew` | `md=m0 (dst), ms1=m1 (src), ms2=m2 (indices)`; `(!m,!m,!m)->!m` | m0 == gather of m1 columns by m2 indices; amestatus 0 |
| 2 | `mcolid.ew` | `6.026_mcolid_ew.mlir` | `ame.mcolid.ew` | `md=m0` (sentinel 99 pre-filled); `(!m)->!m` | m0 == column index pattern 0..3 per row; amestatus 0 |
| 3 | `mcolshift.ew.x` | `6.027_mcolshift_ew_x.mlir` | `ame.mcolshift.ew.x` | `md=m0, rs1=1 (arith.constant), ms2=m1`; `(!m,i64,!m)->!m` | m0 == m1 shifted left by 1 with zero fill; amestatus 0 |
| 4 | `mcolunzip.ew` | `6.028_mcolunzip_ew.mlir` | `ame.mcolunzip.ew` | `ms1=m0, ms2=m1`; `(!m,!m)->!llvm.struct<(!m,!m)>`, `llvm.extractvalue` | m0/m1 == de-interleaved columns; amestatus 0 |
| 5 | `mcolzip.ew` | `6.029_mcolzip_ew.mlir` | `ame.mcolzip.ew` | `ms1=m0, ms2=m1`; `(!m,!m)->!pair` | m0/m1 == column-interleaved pair; amestatus 0 |

### 6.2 Reduction Operations

All six use `(!m,!m)->!m` with `md=m0` (dst, pre-filled 777) and `ms1=m1` (src).

| # | Case | MLIR source | Operation | Validation condition |
|---|---|---|---|---|
| 6 | `mreduceadd.col` | `6.100_mreduceadd_col.mlir` | `ame.mreduceadd.col` | each row of m0 == dst + column sums of m1 (signed); amestatus 0 |
| 7 | `mreduceadd.row` | `6.101_mreduceadd_row.mlir` | `ame.mreduceadd.row` | each row of m0 == dst + row sums broadcast; amestatus 0 |
| 8 | `mreducemax.col` | `6.102_mreducemax_col.mlir` | `ame.mreducemax.col` | m0 == column maxima (incl. negatives) broadcast over rows; amestatus 0 |
| 9 | `mreducemax.row` | `6.103_mreducemax_row.mlir` | `ame.mreducemax.row` | m0 == row maxima broadcast over columns; amestatus 0 |
| 10 | `mreducemin.col` | `6.104_mreducemin_col.mlir` | `ame.mreducemin.col` | m0 == column minima (negative) broadcast; amestatus 0 |
| 11 | `mreducemin.row` | `6.105_mreducemin_row.mlir` | `ame.mreducemin.row` | m0 == row minima (negative) broadcast; amestatus 0 |

### 6.3 Row Operations

| # | Case | MLIR source | Operation | Operands / types | Validation condition |
|---|---|---|---|---|---|
| 12 | `mrowgather.ew` | `6.107_mrowgather_ew.mlir` | `ame.mrowgather.ew` | `md=m0, ms1=m1 (src), ms2=m2 (row indices)`; `(!m,!m,!m)->!m` | m0 == gather of m1 rows by m2 indices; amestatus 0 |
| 13 | `mrowid.ew` | `6.108_mrowid_ew.mlir` | `ame.mrowid.ew` | `md=m0` (sentinel 99); `(!m)->!m` | m0 == row index pattern (row i filled with i); amestatus 0 |
| 14 | `mrowshift.ew.x` | `6.109_mrowshift_ew_x.mlir` | `ame.mrowshift.ew.x` | `md=m0, rs1=1, ms2=m1`; `(!m,i64,!m)->!m` | m0 == m1 shifted up by 1, last row zero; amestatus 0 |
| 15 | `mrowunzip.ew` | `6.110_mrowunzip_ew.mlir` | `ame.mrowunzip.ew` | `ms1=m0, ms2=m1`; `(!m,!m)->!pair` | m0/m1 == de-interleaved rows; amestatus 0 |
| 16 | `mrowzip.ew` | `6.111_mrowzip_ew.mlir` | `ame.mrowzip.ew` | `ms1=m0, ms2=m1`; `(!m,!m)->!pair` | m0/m1 == row-interleaved pair; amestatus 0 |

### 6.4 Scatter Operations

All four use `(!m,!m,!m)->!m` with `md=m0` (dst), `ms1=m1` (indices), `ms2=m2` (values).

| # | Case | MLIR source | Operation | Validation condition |
|---|---|---|---|---|
| 17 | `mrowscatadd.ew` | `6.113_mrowscatadd_ew.mlir` | `ame.mrowscatadd.ew` | m0 == dst with values accumulated into indexed rows; amestatus 0 |
| 18 | `mcolscatadd.ew` | `6.114_mcolscatadd_ew.mlir` | `ame.mcolscatadd.ew` | m0 == dst with values accumulated into indexed columns; amestatus 0 |
| 19 | `mrowscatmax.ew` | `6.115_mrowscatmax_ew.mlir` | `ame.mrowscatmax.ew` | m0 == element-wise max of dst and scattered values (rows); amestatus 0 |
| 20 | `mcolscatmax.ew` | `6.116_mcolscatmax_ew.mlir` | `ame.mcolscatmax.ew` | m0 == element-wise max of dst and scattered values (columns); amestatus 0 |

### 6.5 Test Coverage Matrix

Matrix operand numbers are those of the JSON case (`fields`); all 16 words of every
listed output register are compared word-by-word, and `amestatus` (CSR 0x800) must equal 0.

| ID | Test case | MLIR file (`R7_Manual_AME_Dialect_Probes/mlir/`) | Dialect operation | JSON data / expected (`isa/`) | Registers | Inputs -> checked outputs |
|---|---|---|---|---|---|---|
| 1 | mcolgather.ew | `6.025_mcolgather_ew.mlir` | `ame.mcolgather.ew` | `examples/mcolgather.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |
| 2 | mcolid.ew | `6.026_mcolid_ew.mlir` | `ame.mcolid.ew` | `examples/mcolid.ew.json` | md=m0 | m0 -> m0 |
| 3 | mcolshift.ew.x | `6.027_mcolshift_ew_x.mlir` | `ame.mcolshift.ew.x` | `examples/mcolshift.ew.x.json` | md=m0 rs1=a1 ms2=m1 | m0,m1 -> m0 |
| 4 | mcolunzip.ew | `6.028_mcolunzip_ew.mlir` | `ame.mcolunzip.ew` | `r7-variations/v10_mcolunzip.roundtrip.json` | ms1=m0 ms2=m1 | m0,m1 -> m0,m1 |
| 5 | mcolzip.ew | `6.029_mcolzip_ew.mlir` | `ame.mcolzip.ew` | `examples/mcolzip.ew.json` | ms1=m0 ms2=m1 | m0,m1 -> m0,m1 |
| 6 | mreduceadd.col | `6.100_mreduceadd_col.mlir` | `ame.mreduceadd.col` | `examples/mreduceadd.col.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 7 | mreduceadd.row | `6.101_mreduceadd_row.mlir` | `ame.mreduceadd.row` | `examples/mreduceadd.row.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 8 | mreducemax.col | `6.102_mreducemax_col.mlir` | `ame.mreducemax.col` | `examples/mreducemax.col.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 9 | mreducemax.row | `6.103_mreducemax_row.mlir` | `ame.mreducemax.row` | `examples/mreducemax.row.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 10 | mreducemin.col | `6.104_mreducemin_col.mlir` | `ame.mreducemin.col` | `examples/mreducemin.col.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 11 | mreducemin.row | `6.105_mreducemin_row.mlir` | `ame.mreducemin.row` | `examples/mreducemin.row.json` | md=m0 ms1=m1 | m0,m1 -> m0 |
| 12 | mrowgather.ew | `6.107_mrowgather_ew.mlir` | `ame.mrowgather.ew` | `examples/mrowgather.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |
| 13 | mrowid.ew | `6.108_mrowid_ew.mlir` | `ame.mrowid.ew` | `examples/mrowid.ew.json` | md=m0 | m0 -> m0 |
| 14 | mrowshift.ew.x | `6.109_mrowshift_ew_x.mlir` | `ame.mrowshift.ew.x` | `examples/mrowshift.ew.x.json` | md=m0 rs1=a1 ms2=m1 | m0,m1 -> m0 |
| 15 | mrowunzip.ew | `6.110_mrowunzip_ew.mlir` | `ame.mrowunzip.ew` | `examples/mrowunzip.ew.json` | ms1=m0 ms2=m1 | m0,m1 -> m0,m1 |
| 16 | mrowzip.ew | `6.111_mrowzip_ew.mlir` | `ame.mrowzip.ew` | `examples/mrowzip.ew.json` | ms1=m0 ms2=m1 | m0,m1 -> m0,m1 |
| 17 | mrowscatadd.ew | `6.113_mrowscatadd_ew.mlir` | `ame.mrowscatadd.ew` | `examples/mrowscatadd.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |
| 18 | mcolscatadd.ew | `6.114_mcolscatadd_ew.mlir` | `ame.mcolscatadd.ew` | `examples/mcolscatadd.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |
| 19 | mrowscatmax.ew | `6.115_mrowscatmax_ew.mlir` | `ame.mrowscatmax.ew` | `examples/mrowscatmax.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |
| 20 | mcolscatmax.ew | `6.116_mcolscatmax_ew.mlir` | `ame.mcolscatmax.ew` | `examples/mcolscatmax.ew.json` | md=m0 ms1=m1 ms2=m2 | m0,m1,m2 -> m0 |

Note on the shift cases (3, 14): the JSON files describe a `before` helper
(`mcolshift.ew.x md=2, rs1=a0, ms2=1`) and expect an m2 result; the hand-written probe
contains only the single target op with the immediate `1`, so the runner ignores the
helper (`json_before_helpers_ignored=1`) and checks only m0. The m0 expectation
(shift by one, zero fill) is identical for both descriptions, so the m0 check remains
valid.

---

## 7. Reproduction Instructions

All commands below are copied from `run_manual_dialect_gem5_r7.sh` and `pilot/run.sh`,
or are the exact tool invocations those scripts perform. Run them from
`/home/dw/AME_Dialect_testing` unless stated otherwise.

### 7.1 Environment Preparation

Required components (paths as on this host; adjust the variables if yours differ):

1. Buddy MLIR v0.1.8 release install -> `BUDDY_BIN` (`buddy-opt`, `buddy-translate`, `buddy-llc`).
2. AME-gem5 tree -> `AME_GEM5` with `build/RISCV/gem5.opt` (built with `scons build/RISCV/gem5.opt`),
   `example/ame_config.py`, `example/common/{crt0.S,runtime.c,link.ld,include}`.
3. AME LLVM toolchain -> `LLVM_ROOT` (`scripts/build_toolchain.sh` or `--src`), providing
   `bin/clang`, `bin/lld` (`ld.lld`), `bin/llvm-objdump`.
4. Host tools: `python3` (3.12, standard library only; the same interpreter family must
   be the one gem5 is linked against), `timeout`, `find`, `grep`, `tee`, `awk`, `tail`, `head`.
5. A conda env on `PATH` (`TileLang` here) so that `python3` and `gem5.opt` resolve to the
   Python 3.12 installation gem5 was linked with.

```bash
cd /home/dw/AME_Dialect_testing
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
export AME_GEM5=/home/dw/AME_gem5-ztt
export LLVM_ROOT="$AME_GEM5/toolchain/install"
export GEM5_BIN="$AME_GEM5/build/RISCV/gem5.opt"
```

(The last three lines are also present in `~/.bashrc`; the script re-derives
`LLVM_ROOT`, `CLANG`, `LLVM_OBJDUMP`, `GEM5_BIN` from `AME_GEM5` when unset.)

### 7.2 Toolchain Verification

```bash
for t in buddy-opt buddy-translate buddy-llc; do "$BUDDY_BIN/$t" --version | head -2; done
# LLVM (http://llvm.org/):  LLVM version 24.0.0git  Optimized build.

"$LLVM_ROOT/bin/clang" --version
# clang version 24.0.0git (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1)

"$LLVM_ROOT/bin/lld" --version
# LLD 24.0.0 (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a843...) (compatible with GNU linkers)

"$GEM5_BIN" --build-info | head -3
# gem5 version 25.1.1.1-dev / compiled Nov 18 2026 03:44:44

"$BUDDY_BIN/buddy-opt" --help | grep -E -- '--lower-ame'
# --lower-ame  - Lower AME ZTT v0.6 operations to LLVM intrinsic calls.

# Confirm the 20 R7 ops are registered in this Buddy build (read-only):
for op in mcolgather.ew mcolid.ew mcolshift.ew.x mcolunzip.ew mcolzip.ew mreduceadd.col \
          mreduceadd.row mreducemax.col mreducemax.row mreducemin.col mreducemin.row \
          mrowgather.ew mrowid.ew mrowshift.ew.x mrowunzip.ew mrowzip.ew \
          mrowscatadd.ew mcolscatadd.ew mrowscatmax.ew mcolscatmax.ew; do
  strings "$BUDDY_BIN/buddy-opt" | grep -Fxq "ame.$op" && echo "ok ame.$op" || echo "MISSING ame.$op"
done
```

Files the runner checks before starting (it exits with code 2 if any is missing):
`pilot/run.sh`, `isa/instructions.csv`, `isa/main.c`, `isa/trap.S`, `$CLANG`,
`$LLVM_OBJDUMP`, `$GEM5`, `$AME_GEM5/example/common/{crt0.S,runtime.c,link.ld}`,
`$AME_GEM5/example/ame_config.py`.

### 7.3 MLIR Verification

`pilot/run.sh verify` parses and verifies the module with `buddy-opt`:

```bash
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
bash pilot/run.sh verify R7_Manual_AME_Dialect_Probes/mlir/6.025_mcolgather_ew.mlir
# PARSE OK
```

Underlying command: `"${BUDDY_BIN}/buddy-opt" INPUT.mlir -o /dev/null`. In the batch run the
input is the ownership-augmented copy `input.with-ownership.mlir`; every `verify.log`
in the documented run contains exactly `PARSE OK`.

### 7.4 Buddy Backend Lowering

`pilot/run.sh lower INPUT OUT` performs two steps:

```bash
"$BUDDY_BIN/buddy-opt" OUT/input.mlir \
    --lower-ame --expand-strided-metadata --convert-arith-to-llvm \
    --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv \
    --reconcile-unrealized-casts -o OUT/lowered.mlir
"$BUDDY_BIN/buddy-translate" --buddy-to-llvmir OUT/lowered.mlir -o OUT/buddy.ll
```

Role of the passes:

| Pass | Role |
|---|---|
| `--lower-ame` | Converts every `ame.*` operation into `llvm.call_intrinsic "llvm.riscv.ztt.<mnemonic>"` with the matrix target-extension type carried as a first-class LLVM value (`target("riscv.ztt.matrix", i32, 4, 4)`). This is the pass that turns the hand-written Dialect op into the backend-visible intrinsic. |
| `--expand-strided-metadata`, `--finalize-memref-to-llvm`, `--convert-arith-to-llvm` | Standard MLIR-to-LLVM conversion for the `arith.constant` (type descriptor / shift amount) and any memref metadata; `--finalize-memref-to-llvm` requires `use-bare-ptr-memref-call-conv` in the next pass. |
| `--convert-func-to-llvm=use-bare-ptr-memref-call-conv` | Turns `func.func` into `llvm.func`, keeping bare pointers (`!llvm.ptr`) for the C ABI. |
| `--reconcile-unrealized-casts` | Removes leftover `unrealized_conversion_cast` ops. |
| `buddy-translate --buddy-to-llvmir` | Translates the LLVM dialect module to textual LLVM IR (`buddy.ll`). |

Post-checks performed by the runner (`INTRINSIC=YES`):

```bash
grep -Fq "@llvm.riscv.ztt.<mnemonic>" lower/buddy.ll
grep -Fq '@ame_test_acquire' lower/buddy.ll && grep -Fq '@ame_test_release' lower/buddy.ll
```

The message `LLVM IR emitted without a matching Buddy AME call` written to
`lower/translate.log` and `lower-wrapper.log` is a legacy diagnostic of `pilot/run.sh`
(it greps for `call void @llvm.riscv.buddy.`, which this tool chain never emits); it is
informational and not used for the PASS decision.

### 7.5 Assembly and ELF Generation

```bash
# 1. buddy-llc: LLVM IR -> RISC-V assembly (target instruction selection)
( ulimit -c 0; timeout 60s "$BUDDY_BIN/buddy-llc" lower/buddy.ll \
      -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
      -mattr=+m,+xame,+xame-gem5 -o manual-dialect.s ) > llc.log 2>&1
grep -nF -- "<mnemonic>" manual-dialect.s > target-asm.txt          # TARGET_ASM check
grep -q 'ame.acquire' manual-dialect.s && grep -q 'ame.release' manual-dialect.s

# 2. Remove Buddy's XAME arch attribute from a temporary copy
sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' manual-dialect.s > manual-dialect.clang.s

# 3. Assemble with the AME Clang integrated assembler
"$LLVM_ROOT/bin/clang" --target=riscv64-unknown-elf -march=rv64gcv_boscztt \
    -mboscztt-profile=ame-gem5 -mabi=lp64d -c manual-dialect.clang.s -o manual-dialect.o

# 4. Compile the harness and link the bare-metal ELF
"$LLVM_ROOT/bin/clang" --target=riscv64-unknown-elf -march=rv64gcv_boscztt \
    -mboscztt-profile=ame-gem5 -mabi=lp64d -O2 -g -Wall -Wextra -Werror -ffreestanding \
    -fno-builtin -mcmodel=medany -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize -DCASE_CUSTOM \
    -I"$AME_GEM5/example/common/include" -Iisa -I"<case dir>" \
    "$AME_GEM5/example/common/crt0.S" "$AME_GEM5/example/common/runtime.c" \
    isa/main.c isa/trap.S "<case dir>/check.c" manual-dialect.o \
    -fuse-ld=lld -nostdlib -static -Wl,-T,"$AME_GEM5/example/common/link.ld" \
    -Wl,--gc-sections -Wl,--build-id=none -o probe.elf

# 5. Disassemble and confirm the target + ownership instructions are in the ELF
"$LLVM_ROOT/bin/llvm-objdump" -d --mattr=+boscztt,+boscztt-ame-gem5 probe.elf > probe.dis
grep -q "<mnemonic>" probe.dis
grep -q 'ame.acquire' probe.dis && grep -q 'ame.release' probe.dis
```

Why the `.attribute 5` line is stripped: `buddy-llc` emits
`.attribute 5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"`. The AME Clang assembler knows the
same instruction family only under its own spelling `boscztt`; with the foreign
attribute present it fails with `invalid arch name ... unsupported non-standard
user-level extension 'xame'` and then rejects every Ztt mnemonic (this exact failure
was observed in the pilot run `results/manual-dialect-gem5-r7.20261127-041451/01.mcolzip_ew/assemble.log`,
status `ASSEMBLE_FAIL`). Removing only that metadata line from a temporary copy lets the
`-march` command line be the single source of truth; the original `manual-dialect.s`
is kept unchanged for audit. In the documented run the `[INFO] Removed Buddy XAME
.attribute 5` message appears 20 times.

Generated files per case: `manual-dialect.s` (Buddy output), `manual-dialect.clang.s`
(attribute-stripped copy), `manual-dialect.o`, `probe.elf`, `probe.dis`,
`target-asm.txt`, `llc.log`, `assemble.log`, `link.log`, `objdump.log`.

### 7.6 AME-gem5 Execution

```bash
cmdline="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$PWD/probe.elf")"
timeout 60s "$AME_GEM5/build/RISCV/gem5.opt" \
    -d m5out --debug-flags=Exec --debug-file=exec.log \
    "$AME_GEM5/example/ame_config.py" \
    --cpu minor --mem-size 128MiB --cmd "$cmdline" 2>&1 | tee run.log
```

Runtime behaviour:

- `ame_config.py` builds a full-system `RiscvSystem` (`RiscvBareMetal` + `RiscvSemihosting`,
  `HiFive` platform, 1 `RiscvMinorCPU` at 1 GHz, 128 MiB DRAM at `0x7FFFF000`,
  matrix FU latency 16). It prints `gem5 exit: <cause> at tick <n>` and exits with the
  guest's exit code.
- `_start` (`crt0.S`) sets `mstatus.FS/VS/XS`, zeroes `.bss`, calls `ztt_baremetal_start`
  (`runtime.c`) -> `main` (`isa/main.c`).
- `main` reads CSRs `amenlen`(0xcc0), `ameudsz`(0xcc1), `ameown`(0xcc3), `mstatus`, prints
  `N=4 UDS=32 owner=0 MS=1`, and aborts with `UNRESOLVED profile or initial state` unless
  `N==4`, `UDS==32`, owner bit clear and `MS!=0`. It then calls `verify_generated()`.
- `verify_generated` (`check.c`, generated per case): `ame_test_acquire()` ( lowered from
  `ame.acquire`) -> checks owner bit in CSR 0xcc3 -> clears `amestatus` (CSR 0x800) ->
  calls the probe -> `fence rw, rw` -> reads `amestatus` -> `ame_test_release()` ->
  checks owner bit is clear -> compares `amestatus` with the expected value -> compares
  every output word -> prints `PASS case` only if there were no mismatches. Any trap is
  reported by `ztt_report_trap` as `FAIL unexpected trap` (exit code 3).

Result check performed by the runner:

```bash
grep -Fxq 'PASS case' run.log      # required
# plus gem5 exit code 0
```

Expected console tail of a passing case (`01.mcolgather_ew/run.log`):

```text
N=4 UDS=32 owner=0 MS=1
src/dev/isa_fake.cc:59: warn: Device system.membus.badaddr_responder accessed by read to address 0x18 size=8. Access message: warn
PASS AME acquire (owner CSR=0x0000000000000001)
PASS AME release (owner CSR=0x0000000000000000)
PASS amestatus=0x0000000000000000
PASS case
gem5 exit: semi:ADP_Stopped_ApplicationExit at tick 127969000
```

The `badaddr_responder ... 0x18` warning is emitted by the HiFive platform probe in
every run (20/20) and is unrelated to the test result.

### 7.7 Batch Testing

Run the complete 20-case suite (creates a new timestamped directory; nothing existing
is overwritten):

```bash
cd /home/dw/AME_Dialect_testing
./run_manual_dialect_gem5_r7.sh 2>&1 | tee results/r7-gem5-all-$(date +%Y%m%d-%H%M%S).log
```

Subset execution (positional arguments must be R7 mnemonics):

```bash
./run_manual_dialect_gem5_r7.sh mrowshift.ew.x mcolzip.ew
```

Obtaining the counts and evidence after the run:

```bash
BATCH=results/manual-dialect-gem5-r7.20261127-042912       # printed as "Results:" by the script

# Total / PASS / FAIL / MISSING directly from the summary TSV
awk -F'\t' 'NR>1{t++; if($3=="PASS")p++; else if($3 ~ /MISSING_MLIR|AMBIGUOUS_MLIR|JSON_CASE_ERROR/)m++; else f++}
     END{printf "Total=%d PASS=%d FAIL=%d MISSING=%d\n",t,p,f,m}' "$BATCH/summary.tsv"
# Total=20 PASS=20 FAIL=0 MISSING=0

# Per-stage columns: NO INSTRUCTION STATUS VERIFY LOWER INTRINSIC LLC ASSEMBLE LINK GEM5 MLIR_FILE JSON_FILE REPORT_DIR
column -t -s $'\t' "$BATCH/summary.tsv" | cut -c1-120

# Console summary block
tail -12 results/r7-gem5-all-20261127-042912.log

# Individual evidence
cat "$BATCH/01.mcolgather_ew/run.log"            # gem5 + guest output
cat "$BATCH/01.mcolgather_ew/target-asm.txt"     # selected instruction in Buddy assembly
grep -n 'ztt_mcolgather_ew' "$BATCH/01.mcolgather_ew/m5out/exec.log"   # execution trace
grep -E '^(simInsts|finalTick|hostSeconds)' "$BATCH/01.mcolgather_ew/m5out/stats.txt"
```

The compile-only variant (no assembly/ELF/gem5) is `./test_r7_all_20.sh`
(`results/r7-ame-dialect-20.<stamp>/summary.tsv`); its latest run
(`r7-ame-dialect-20.20261127-031740`) also reports 20/20 PASS.

---

## 8. Experimental Results

### 8.1 Overall Results

| Metric | Result |
|---|---:|
| Total | 20 |
| PASS | 20 |
| FAIL | 0 |
| MISSING | 0 |

Cross-checks performed on the documented batch directory (all verified while writing
this report):

| Check | Result |
|---|---|
| Rows in `summary.tsv` with `STATUS=PASS` | 20 / 20 |
| Rows with `VERIFY=0 LOWER=0 INTRINSIC=YES LLC=0 ASSEMBLE=0 LINK=0 GEM5=0` | 20 / 20 |
| `verify.log` files containing `PARSE OK` | 20 / 20 |
| `lower/buddy.ll` files containing `@llvm.riscv.ztt.<mnemonic>` and both ownership helpers | 20 / 20 |
| `run.log` files containing the exact line `PASS case` | 20 / 20 |
| `run.log` files containing any `FAIL` line | 0 |
| `run.log` files ending in `gem5 exit: semi:ADP_Stopped_ApplicationExit` | 20 / 20 (ticks 126665000-131259000) |
| `m5out/exec.log` files containing exactly one `ztt_<mnemonic>` execution record | 20 / 20 |
| `probe.dis` files containing the target mnemonic and `ame.acquire`/`ame.release` | 20 / 20 |
| Target encoding matches `isa/instructions.csv` (`value` masked by `mask`, plus md/ms1/ms2/rs1 fields) | 20 / 20 opcode bits; 18/20 full-word identical, the two shift cases carry rs1=a0 (`0x...15..`) instead of the JSON's a1 because the probe uses the immediate `1` (see Section 6.5 note) |
| Batch wall time | 04:29:12 - 04:29:48 UTC (about 36 s for 20 cases, ~0.2 s simulated host time each) |

### 8.2 Per-Test Results

All stages: `OK` = exit code 0 and the stage's grep condition satisfied. Evidence paths are
relative to `results/manual-dialect-gem5-r7.20261127-042912/`.

| ID | Test Case | Dialect Operation | Verify | Lowering | ELF | gem5 | Final Result | Evidence dir |
|---|---|---|---|---|---|---|---|---|
| 1 | mcolgather.ew | `ame.mcolgather.ew` | OK | OK (`llvm.riscv.ztt.mcolgather.ew`) | OK (`6620802b mcolgather.ew m0, m1, m2`) | OK, tick 127969000, 5546 insts | PASS | `01.mcolgather_ew/` |
| 2 | mcolid.ew | `ame.mcolid.ew` | OK | OK | OK (`a601002b mcolid.ew m0`) | OK, tick 126665000, 5512 insts | PASS | `02.mcolid_ew/` |
| 3 | mcolshift.ew.x | `ame.mcolshift.ew.x` | OK | OK | OK (`6815002b mcolshift.ew.x m0, a0, m1`) | OK, tick 128153000, 5551 insts | PASS | `03.mcolshift_ew_x/` |
| 4 | mcolunzip.ew | `ame.mcolunzip.ew` | OK | OK (struct result) | OK (`c210002b mcolunzip.ew m0, m1`) | OK, tick 131259000, 5697 insts | PASS | `04.mcolunzip_ew/` |
| 5 | mcolzip.ew | `ame.mcolzip.ew` | OK | OK (struct result) | OK (`c410002b mcolzip.ew m0, m1`) | OK, tick 130993000, 5683 insts | PASS | `05.mcolzip_ew/` |
| 6 | mreduceadd.col | `ame.mreduceadd.col` | OK | OK | OK (`a430802b`) | OK, tick 128153000, 5550 insts | PASS | `06.mreduceadd_col/` |
| 7 | mreduceadd.row | `ame.mreduceadd.row` | OK | OK | OK (`a440802b`) | OK, tick 128153000, 5550 insts | PASS | `07.mreduceadd_row/` |
| 8 | mreducemax.col | `ame.mreducemax.col` | OK | OK | OK (`a450802b`) | OK, tick 128153000, 5550 insts | PASS | `08.mreducemax_col/` |
| 9 | mreducemax.row | `ame.mreducemax.row` | OK | OK | OK (`a460802b`) | OK, tick 128153000, 5550 insts | PASS | `09.mreducemax_row/` |
| 10 | mreducemin.col | `ame.mreducemin.col` | OK | OK | OK (`a470802b`) | OK, tick 128153000, 5550 insts | PASS | `10.mreducemin_col/` |
| 11 | mreducemin.row | `ame.mreducemin.row` | OK | OK | OK (`a480802b`) | OK, tick 128153000, 5550 insts | PASS | `11.mreducemin_row/` |
| 12 | mrowgather.ew | `ame.mrowgather.ew` | OK | OK | OK (`6c20802b mrowgather.ew m0, m1, m2`) | OK, tick 127969000, 5546 insts | PASS | `12.mrowgather_ew/` |
| 13 | mrowid.ew | `ame.mrowid.ew` | OK | OK | OK (`a601802b mrowid.ew m0`) | OK, tick 126665000, 5512 insts | PASS | `13.mrowid_ew/` |
| 14 | mrowshift.ew.x | `ame.mrowshift.ew.x` | OK | OK | OK (`6e15002b mrowshift.ew.x m0, a0, m1`) | OK, tick 128153000, 5551 insts | PASS | `14.mrowshift_ew_x/` |
| 15 | mrowunzip.ew | `ame.mrowunzip.ew` | OK | OK (struct result) | OK (`c610002b mrowunzip.ew m0, m1`) | OK, tick 131259000, 5697 insts | PASS | `15.mrowunzip_ew/` |
| 16 | mrowzip.ew | `ame.mrowzip.ew` | OK | OK (struct result) | OK (`7010002b mrowzip.ew m0, m1`) | OK, tick 130993000, 5683 insts | PASS | `16.mrowzip_ew/` |
| 17 | mrowscatadd.ew | `ame.mrowscatadd.ew` | OK | OK | OK (`7220802b mrowscatadd.ew m0, m1, m2`) | OK, tick 128059000, 5553 insts | PASS | `17.mrowscatadd_ew/` |
| 18 | mcolscatadd.ew | `ame.mcolscatadd.ew` | OK | OK | OK (`7420802b mcolscatadd.ew m0, m1, m2`) | OK, tick 128059000, 5553 insts | PASS | `18.mcolscatadd_ew/` |
| 19 | mrowscatmax.ew | `ame.mrowscatmax.ew` | OK | OK | OK (`7620802b mrowscatmax.ew m0, m1, m2`) | OK, tick 128059000, 5553 insts | PASS | `19.mrowscatmax_ew/` |
| 20 | mcolscatmax.ew | `ame.mcolscatmax.ew` | OK | OK | OK (`7820802b mcolscatmax.ew m0, m1, m2`) | OK, tick 128059000, 5553 insts | PASS | `20.mcolscatmax_ew/` |

"ELF OK" here means: `buddy-llc` succeeded, the mnemonic was selected, the AME assembler
and `ld.lld` succeeded, and the disassembly of `probe.elf` contains the target
instruction and both ownership instructions.

### 8.3 Representative Execution Evidence

All snippets below are copied from case 01 (`01.mcolgather_ew/`) unless noted; the other
19 cases have the same shape with their own mnemonic.

**Hand-written MLIR input** (`R7_Manual_AME_Dialect_Probes/mlir/6.025_mcolgather_ew.mlir`,
target op only):

```mlir
%result = ame.mcolgather.ew %dst, %src, %indices :
    (!m, !m, !m) -> !m
ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()
```

Ownership helpers appended by the runner (`01.mcolgather_ew/input.with-ownership.mlir`):

```mlir
  func.func @ame_test_acquire() -> i64 {
    %ame_test_zero = arith.constant 0 : i64
    %ame_test_owner = ame.acquire %ame_test_zero : (i64) -> i64
    return %ame_test_owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
```

**MLIR verification success** (`01.mcolgather_ew/verify.log`):

```text
PARSE OK
```

**Lowered AME-related IR** (`01.mcolgather_ew/lower/lowered.mlir`, target lines):

```mlir
%8 = llvm.call_intrinsic "llvm.riscv.ztt.mcolgather.ew"(%3, %5, %7)
     : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>,
         !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%8, %arg3) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
...
%1 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%0) : (i64) -> i64
llvm.call_intrinsic "llvm.riscv.ztt.ame.release"() : () -> ()
```

**LLVM IR** (`01.mcolgather_ew/lower/buddy.ll`):

```llvm
%11 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %6, target("riscv.ztt.matrix", i32, 4, 4) %8, target("riscv.ztt.matrix", i32, 4, 4) %10)
call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %11, ptr %3)
```

**Generated assembly** (`01.mcolgather_ew/manual-dialect.s`):

```asm
	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
probe_mcolgather_ew:
	lui	a4, 262144
	addi	a4, a4, 32
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	msettyp	m2, a4
	mls.rm	m2, a2
	mcolgather.ew	m0, m1, m2
	mss.rm	m0, a3
	ret
ame_test_acquire:
	ame.acquire	a0, zero
	ret
ame_test_release:
	ame.release
	ret
```

**ELF output** (`01.mcolgather_ew/probe.dis`, produced by `llvm-objdump` from `probe.elf`):

```text
0000000080000908 <probe_mcolgather_ew>:
80000910: a237002b     	msettyp	m0, a4
80000914: a385002b     	mls.rm	m0, a0
...
80000928: 6620802b     	mcolgather.ew	m0, m1, m2
8000092c: a3b6802b     	mss.rm	m0, a3
80000934: a490052b     	ame.acquire	a0, zero      <ame_test_acquire>
8000093c: a4a0002b     	ame.release                  <ame_test_release>
```

**gem5 execution log** (`01.mcolgather_ew/run.log`, guest-visible part) and the target
instruction in the execution trace (`01.mcolgather_ew/m5out/exec.log`):

```text
gem5 version 25.1.1.1-dev
gem5 compiled Nov 18 2026 03:44:44
N=4 UDS=32 owner=0 MS=1
PASS AME acquire (owner CSR=0x0000000000000001)
PASS AME release (owner CSR=0x0000000000000000)
PASS amestatus=0x0000000000000000
PASS case
gem5 exit: semi:ADP_Stopped_ApplicationExit at tick 127969000
```

```text
88165000: system.cpu: T0 : 0x80000928 @probe_mcolgather_ew+32 : ztt_mcolgather_ew : Matrix :
   D={[2c000000_16000000_16000000_0b000000],[4d000000_37000000_58000000_42000000],
      [63000000_7a000000_7a000000_85000000],[9b000000_b1000000_90000000_a6000000], ...}
```

The destination words in this trace (`2c,16,16,0b / 4d,37,58,42 / 63,7a,7a,85 / 9b,b1,90,a6`)
are exactly the expected `m0` of `isa/examples/mcolgather.ew.json` (44,22,22,11,...),
which the guest checker also compared word-by-word (`check_words("m0", ...)`).

**Final test summary** (`results/r7-gem5-all-20261127-042912.log`, last block):

```text
============================================================
 MANUAL AME DIALECT -> AME-gem5 R7 SUMMARY
============================================================
Total:   20
PASS:    20
FAIL:    0
MISSING: 0
Summary: /home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/summary.tsv
Results: /home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912
============================================================
```

**What is and is not proven.** For each of the 20 cases the following levels were
reached, and they should not be conflated:

1. *MLIR verification success* - `buddy-opt` parsed and verified the probe (`PARSE OK`).
2. *Backend lowering success* - `--lower-ame` + `buddy-translate` produced the expected
   `@llvm.riscv.ztt.<op>` intrinsic (`INTRINSIC=YES`).
3. *ELF generation success* - `buddy-llc`, the AME assembler and `ld.lld` succeeded and
   the final ELF contains the target instruction and the ownership instructions.
4. *Simulator execution success* - gem5 exited normally (`ADP_Stopped_ApplicationExit`)
   and its trace shows the `ztt_<op>` instruction executed exactly once.
5. *Functional correctness* - the generated C checker compared all 16 words of every
   destination register and the `amestatus` CSR with the JSON expectation, and printed
   `PASS case`. This is a check against **one** pre-computed expected result per
   instruction (stored in the JSON files); the expected values themselves were not
   re-derived independently in this run. Level 5 is therefore "matches the recorded
   expected output for this single vector", not a proof of full ISA conformance.

---

## 9. Reproducibility Analysis

### Environment reproducibility

| Aspect | Status | Evidence / gap |
|---|---|---|
| Host OS, kernel, CPU, shell, build tools | Documented | Section 5.1 |
| Buddy v0.1.8 binaries | Re-identifiable by SHA-256; version string recorded | Commit **Not verified** (tarball has no commit; local `buddy/source` checkout is a different, older tree) |
| AME LLVM toolchain | Commit `d51ccae5` (branch `ztt-v0.6`) + full CMake options recorded; binaries hashed | Working tree has a modified lit test file (does not affect binaries) |
| AME-gem5 | Version `25.1.1.1-dev`, build date, build options and binary hash recorded | Commit **Not verified** (no `.git`); the recorded `6677b2c8...` from the environment notes could not be confirmed |
| Python / conda env | Documented (`TileLang`, Python 3.12.14); gem5 is linked against this env's libpython | A different Python may require rebuilding gem5 |
| RISC-V GCC | Present but unused | - |

Another developer can recreate the same toolchain only partially from this document
alone: the AME LLVM part is fully pinned, Buddy v0.1.8 and AME-gem5 are pinned by
binary hash and version string but not by source commit.

### Build reproducibility

- AME LLVM: source commit and CMake options are known (`build-boscztt/CMakeCache.txt`,
  Section 5.4); rebuild with `scripts/build_toolchain.sh --src`.
- AME-gem5: build command (`scons build/RISCV/gem5.opt`) and resulting build options
  are known, but the exact source revision is not recorded locally.
- Buddy v0.1.8: prebuilt; build options **Not verified**. The local source checkout
  `3eb2730` is *not* the source of these binaries (its `AME.td` lacks all 20 R7 ops).
- Local patches affecting the result: none in compiler sources. The only uncommitted
  change is a lit test file in AME_llvm (see 5.2). Test inputs and scripts are not
  under version control (`AME_Dialect_testing` is not a git repository); their hashes
  are listed in Appendix B to pin them.

### Execution reproducibility

- The complete suite is re-executable with one documented command (7.7); every stage
  is logged per case, and each stage has its own status column in `summary.tsv`.
- All outputs of the documented run are retained under
  `results/manual-dialect-gem5-r7.20261127-042912/`,
  including the simulator trace (`m5out/exec.log`) and statistics.
- The suite was executed end-to-end once at full size (20/20). The same pipeline was
  exercised earlier the same day on a single case (`mcolzip.ew`, run `...-042140`, PASS)
  after fixing the `.attribute 5` assembly issue that caused `ASSEMBLE_FAIL` in run
  `...-041451`. The compile-only precursor suite passed 20/20 in
  `r7-ame-dialect-20.20261127-031740` (its first attempt `...-031136` had one
  `VERIFY_FAIL` for `mrowshift.ew.x` caused by a typo in the hand-written MLIR
  (`shift` instead of `%shift`), fixed before the gem5 run).

### Result reproducibility

- Expected outputs and the validation method are fully documented (JSON `expect`
  blocks, `amestatus`, the generated `check.c` logic, and the `PASS case` requirement).
- Another developer can independently verify the PASS results by re-running the suite
  and diffing `summary.tsv`, by re-checking the retained `probe.dis` against
  `isa/instructions.csv`, and by re-reading the retained `exec.log` traces.
- The expected values come from the JSON cases maintained in this project; they were
  not regenerated by an independent reference model during this run.

### Reproducibility levels reached

| Level | Reached? | Comment |
|---|---|---|
| Reproduced in the current environment | Yes | 20/20 PASS on 2026-11-27 04:29 UTC with the exact tools listed in 5.3 |
| Re-executable using the documented procedure | Yes | Commands in Section 7 are copied from the scripts; subset and full runs are supported |
| Independently reproduced in a clean environment | **No** | Not tested on another machine or from a fresh install; Buddy and gem5 commits are unverified |

---

## 10. Limitations and Future Work

1. **Unverified source commits.** Buddy v0.1.8 and AME-gem5 are binary-only locally.
   Record the release commit / tag when the artifacts were produced, or rebuild from a
   pinned commit and compare hashes.
2. **Single test vector per instruction.** PASS means "matches one expected result".
   Add the remaining `isa/r7-variations/*.json` vectors (and new negative / boundary
   vectors) to the runner, or let the runner iterate over all JSON cases per mnemonic.
3. **Shift cases use an immediate.** `mcolshift.ew.x` / `mrowshift.ew.x` are probed
   with `arith.constant 1`; the JSON `before` helper and the m2 expectation are ignored
   (`json_before_helpers_ignored=1`). A variant with a runtime `i64` argument is
   supported by the runner (`scalar_pointer_map`) but not exercised.
4. **mcolunzip.ew data source.** No `isa/examples/mcolunzip.ew.json` exists; the runner
   falls back to `isa/r7-variations/v10_mcolunzip.roundtrip.json` (the only JSON with
   that `instruction`). The file name differs from the other 19 cases.
5. **Assembly attribute workaround.** The `.attribute 5 ... xame0p6` line emitted by
   `buddy-llc` must be stripped for the AME assembler. This is a tool-chain naming
   mismatch (`xame` vs `boscztt`) that should be resolved upstream.
6. **Harness warnings.** The `badaddr_responder ... 0x18` warning and the
   `hard-float 'd' ABI can't be used ... (ignoring target-abi)` note from `buddy-llc`
  appear in every run; both are benign for this test but indicate configuration
  differences worth cleaning up.
7. **No cross-machine reproduction** and no hardware execution; all results are from
   gem5 (`25.1.1.1-dev`) on the host described in 5.1.
8. **Project not under version control.** Test scripts, MLIR probes and JSON data have
   no commit history; only SHA-256 hashes (Appendix B) pin them.

---

## 11. Conclusion

The hand-written AME Dialect R7 test suite (20 operations: column, reduction, row and
scatter groups) passes end-to-end on the documented tool chain
(Buddy MLIR v0.1.8 / AME LLVM `d51ccae5` / AME-gem5 `25.1.1.1-dev`):
**Total 20, PASS 20, FAIL 0, MISSING 0**. For every case the hand-written MLIR verified,
lowered to the matching `llvm.riscv.ztt.*` intrinsic, was compiled to the real Ztt
instruction, linked into a bare-metal ELF with the AME ownership protocol, executed in
AME-gem5 to `semi:ADP_Stopped_ApplicationExit`, and produced destination words equal to
the expected words with `amestatus == 0`. The workflow is re-executable with the
documented commands and all evidence is retained; the remaining gaps are the unverified
source commits of the Buddy and gem5 releases and the absence of an independent
clean-room reproduction.

---

## Appendix A. Complete Commands

```bash
# ---- environment -----------------------------------------------------------
cd /home/dw/AME_Dialect_testing
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
export AME_GEM5=/home/dw/AME_gem5-ztt
export LLVM_ROOT="$AME_GEM5/toolchain/install"
export GEM5_BIN="$AME_GEM5/build/RISCV/gem5.opt"
export CLANG="$LLVM_ROOT/bin/clang"
export LLVM_OBJDUMP="$LLVM_ROOT/bin/llvm-objdump"
export BUDDY_MATTR='+m,+xame,+xame-gem5'

# ---- toolchain checks ------------------------------------------------------
"$BUDDY_BIN/buddy-opt" --version
"$BUDDY_BIN/buddy-llc" --version
"$BUDDY_BIN/buddy-translate" --version
"$CLANG" --version
"$LLVM_ROOT/bin/lld" --version
"$GEM5_BIN" --build-info

# ---- single case, manual walk-through (mcolgather.ew) ----------------------
SRC=R7_Manual_AME_Dialect_Probes/mlir/6.025_mcolgather_ew.mlir
bash pilot/run.sh verify "$SRC"                              # -> PARSE OK

OUT=/tmp/opencode/mcolgather-manual && rm -rf "$OUT" && mkdir -p "$OUT"
bash pilot/run.sh lower "$SRC" "$OUT"                        # -> $OUT/lowered.mlir, $OUT/buddy.ll
grep -Fq '@llvm.riscv.ztt.mcolgather.ew' "$OUT/buddy.ll" && echo intrinsic-ok

( ulimit -c 0; timeout 60s "$BUDDY_BIN/buddy-llc" "$OUT/buddy.ll" \
    -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr="$BUDDY_MATTR" \
    -o "$OUT/manual-dialect.s" )
sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' "$OUT/manual-dialect.s" > "$OUT/manual-dialect.clang.s"
"$CLANG" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d \
    -c "$OUT/manual-dialect.clang.s" -o "$OUT/manual-dialect.o"

# link + run require the generated check.c; use the batch runner for those stages.

# ---- full suite ------------------------------------------------------------
./run_manual_dialect_gem5_r7.sh 2>&1 | tee results/r7-gem5-all-$(date +%Y%m%d-%H%M%S).log
./run_manual_dialect_gem5_r7.sh mrowshift.ew.x mcolzip.ew            # subset

# ---- post-run inspection ---------------------------------------------------
BATCH=results/manual-dialect-gem5-r7.20261127-042912
column -t -s $'\t' "$BATCH/summary.tsv"
awk -F'\t' 'NR>1{t++; if($3=="PASS")p++; else if($3 ~ /MISSING_MLIR|AMBIGUOUS_MLIR|JSON_CASE_ERROR/)m++; else f++} END{print "Total="t, "PASS="p, "FAIL="f, "MISSING="m}' "$BATCH/summary.tsv"
cat "$BATCH/01.mcolgather_ew/run.log"
grep -n 'ztt_mcolgather_ew' "$BATCH/01.mcolgather_ew/m5out/exec.log"
readelf -h "$BATCH/05.mcolzip_ew/probe.elf"; readelf -A "$BATCH/05.mcolzip_ew/probe.elf"
readelf -sW "$BATCH/05.mcolzip_ew/probe.elf" | grep -E 'probe_|ame_test_|verify_generated| main$'
```

## Appendix B. Important Log and Artifact Locations

Documented run root: `results/manual-dialect-gem5-r7.20261127-042912/`
(console log: `results/r7-gem5-all-20261127-042912.log`).

| Artifact | Path (relative to run root) | Content |
|---|---|---|
| Summary | `summary.tsv` | 20 rows; columns NO, INSTRUCTION, STATUS, VERIFY, LOWER, INTRINSIC, LLC, ASSEMBLE, LINK, GEM5, MLIR_FILE, JSON_FILE, REPORT_DIR |
| Per-case directory | `NN.<probe_function>/` | everything below |
| Augmented MLIR | `input.with-ownership.mlir` | hand-written probe + `ame_test_acquire/release` |
| Generated checker | `check.c`, `mapping.txt`, `prepare.log` | C harness data, operand/register map |
| Verify | `verify.log` | `PARSE OK` |
| Lowering | `lower-wrapper.log`, `lower/lower.log`, `lower/translate.log`, `lower/input.mlir`, `lower/lowered.mlir`, `lower/buddy.ll` | MLIR/LLVM IR after `--lower-ame` and translation |
| Code gen | `llc.log`, `manual-dialect.s`, `manual-dialect.clang.s`, `target-asm.txt` | Buddy assembly, attribute-stripped copy, selected mnemonic line |
| Object / ELF | `assemble.log`, `manual-dialect.o`, `link.log`, `probe.elf`, `objdump.log`, `probe.dis` | final ELF and its disassembly |
| Simulation | `run.log`, `m5out/config.ini`, `m5out/config.json`, `m5out/stats.txt`, `m5out/exec.log` | gem5 console, configuration, statistics, instruction trace |

SHA-256 of the key evidence files:

```text
f6da3b96d96ee7e7c8bcec8566f78e0d178be707dc669c9b5cf7a5bdfd4626d7  results/manual-dialect-gem5-r7.20261127-042912/summary.tsv
76c4a9ab2de464d17dfed7bc19162cc9973e0c5d0344fb88d0f700561ddee615  results/r7-gem5-all-20261127-042912.log
bef6a7b35b1a5e822ac786d37561f9df90e48bde98eb448cd7bd19f09110a5ac  run_manual_dialect_gem5_r7.sh
ed90985adef7c9bb017c61431cecc3b8de5773f46de2e1772cd1e42154e80a06  pilot/run.sh
e9f7dca5907faa621d44e2f1748447f8c95f4d036d090701bd9ce24b203a5bc9  isa/main.c
5fda30d44a3913aa91a0b88dd220d82302975dabe64b75557f61bd517aac0808  isa/trap.S
a6d706543cf93dd28d36e495bfac95daed76f25092ce288385bc1295af3a0f1a  isa/instructions.csv
```

SHA-256 of the 20 hand-written MLIR probes (`R7_Manual_AME_Dialect_Probes/mlir/`):

```text
11c6e91b698387ee44c65a6f3fa707f79e12f90797f413e7373254a6cb23914e  6.025_mcolgather_ew.mlir
2b25680ba9e634002c30843d272b59c77f9b118814f5a8474f1096bf4e9a12c1  6.026_mcolid_ew.mlir
f68c487b1a269e035dc089602abc86e5b94f8928090902b86cf0475bd1a8330f  6.027_mcolshift_ew_x.mlir
abba258ee96db7e1725f1a95e78d14b744867b354ac6adcef566b93d44d5c693  6.028_mcolunzip_ew.mlir
104072feb47027a163fd536c146a82da8815dd7f2fdf33883fe81275e66a397d  6.029_mcolzip_ew.mlir
fe0707cb730ffed2cea75e96d869b4533f48a270b56c9608a053dd7d5a9451ac  6.100_mreduceadd_col.mlir
644590f59a4b50a6e917ffa2c8d5133976dd830bdefad25824346b1b2d0c8aa0  6.101_mreduceadd_row.mlir
2f7626fef0a597e1882ef7de619c082a7a9e3e655d0c5bba345323e196eeb4b8  6.102_mreducemax_col.mlir
90e702690b013eff9d476243b11034a42c0440ba9179bc789ca7a2da7d69e3d8  6.103_mreducemax_row.mlir
163e704eda8dd48fc20c44c78ae76a1c5ea9d9b1f47ba41aef800052aa62f094  6.104_mreducemin_col.mlir
1d38b80d1f4c49e0616ffa9c0529ccb1f34b128b3ec9c3cca0df111ef45f4b0a  6.105_mreducemin_row.mlir
baec4e658a1cdb7ccc147c67556470d1e8fb60174eccc46e10aeb7da9711bcde  6.107_mrowgather_ew.mlir
8837c2ac1622c64c82521cd61d2e7117ea5f648a7c776405bbc5cf10d131b4c4  6.108_mrowid_ew.mlir
3b13179b1c7f9126f1957de87b0201a6f6b811b8e1fbb14322b32860ad42ac1a  6.109_mrowshift_ew_x.mlir
21652ad7c00faafbbfbcb57864cd965bc1111576554bbfad0714a1c4b3c68163  6.110_mrowunzip_ew.mlir
bb2a6d3f67e027f1da0abf223f6fde2ba46684d99aa42deec78854db19ea5a3d  6.111_mrowzip_ew.mlir
eff00b33e8ca25c80fc009295a137196cdfede8da6431d60c4684f7a3c1bc540  6.113_mrowscatadd_ew.mlir
9c7b52baaaee9447b549230b0967465e433d71d768aaf8ea73f11b90000454cb  6.114_mcolscatadd_ew.mlir
41754ecea103b901f0f385985c94db0c4d3483eba27de180f93096241633353d  6.115_mrowscatmax_ew.mlir
586ae160f021db15d3389c532f458bcc48121eeb52c16052af6e422a492e70d7  6.116_mcolscatmax_ew.mlir
```

SHA-256 of the 20 linked ELFs (`<case>/probe.elf`):

```text
7675599a03817a8cdfd76c601ae1b2df874760592c453c0b48aa09556576cdf0  01.mcolgather_ew/probe.elf
b8344712d2b6963118573b75af5909d6666b6a31a8bc6d793ae6000f6b866e83  02.mcolid_ew/probe.elf
7d2ce9201a83a40bd506cc2bff83a76fd8e5ed6dbbe2509ac06bec1fe26e602f  03.mcolshift_ew_x/probe.elf
6762cf782bad7d8b2e686c428992c67b4894aa95c123cb72e62bb785662b5a48  04.mcolunzip_ew/probe.elf
ebad6075f6d05c0204446b43c96f2baef95b87e12c877e1e2ffbd1b8a92e8433  05.mcolzip_ew/probe.elf
bef76f86aa9c819940155802f7dce77fed25d682591e913abac6a64bc0871341  06.mreduceadd_col/probe.elf
b389efe68e848c1beece2128323ccce3a0ac3f044b0c8c2ffd23ccdba6f5f878  07.mreduceadd_row/probe.elf
8d66b9296925ef325b561c7b04583f01104411f6319a49d7fb4ef80e370790ff  08.mreducemax_col/probe.elf
681f4d74b40be2fc40f66181ef887b63e6f792970065f725546f0ab68a97a122  09.mreducemax_row/probe.elf
05ec738f371eca383aec9b7a1bc13cdbdea49bada2562372723d1af4abf1a309  10.mreducemin_col/probe.elf
826b246158d0bdb43da858c7e92e1499d2efeab0d9f4b007a654732853f7d4b7  11.mreducemin_row/probe.elf
8c63e8cabd923f0305c7fc71bfd3a6fe98d12e3d5671fb37805d080cd3de09b4  12.mrowgather_ew/probe.elf
bae1332c1eca079700ba759b8813cb3ec6c50d177933e3398e63c5a9b6d4abbd  13.mrowid_ew/probe.elf
340f3d1d8ffa2df3873c8154c8a24c3d9df132ce61875fffa080b2ac62425029  14.mrowshift_ew_x/probe.elf
209e23aaacec97dd3cadfedaf99523e40ed959c880a1cbf403db9cad2dc28a9e  15.mrowunzip_ew/probe.elf
fd7b92c6bfdcdea7717d5ac8291241f28b839929c8cbd18001d2ebded544f201  16.mrowzip_ew/probe.elf
0737212ab0a73a788b59625c480996c3a2d95b2d9bf05c3ea9dbbc261a6628bc  17.mrowscatadd_ew/probe.elf
97a568dda76de8e33166a5a4b569bc499799a928459ca5de89bae0d20e72357f  18.mcolscatadd_ew/probe.elf
a22c26462438c3074a7bd6bc02f50d643a818756fe876968e41b9e11fd552f22  19.mrowscatmax_ew/probe.elf
5283910ba133654e168884e609ed2224f0b6f2c07067a7c9cf6cbdbd0f7a9e27  20.mcolscatmax_ew/probe.elf
```

Related evidence directories (earlier runs of the same day):

| Directory | Content |
|---|---|
| `results/r7-ame-dialect-20.20261127-031136/` | compile-only suite, 19 PASS + 1 `VERIFY_FAIL` (`mrowshift.ew.x`, typo `shift` -> `%shift` in the probe) |
| `results/r7-ame-dialect-20.20261127-031740/` | compile-only suite after the fix, 20/20 PASS |
| `results/manual-dialect-gem5-r7.20261127-041451/` | single-case gem5 pilot, `ASSEMBLE_FAIL` (`invalid arch name ... 'xame'`) |
| `results/manual-dialect-gem5-r7.20261127-042140/` | single-case gem5 pilot after the attribute fix, `mcolzip.ew` PASS |
