# AME R7 Final Report — correctness, boundary coverage and semantic mutation testing of 20 instructions (Buddy-MLIR / Ruyi dual backend, gem5 execution, independent oracle)

> Workspace: `/home/dw/AME_Dialect_verification_v2`. Task spec: `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` (sha256 `65fe7ac6a99e998d…`). **Every number** in this report is computed by `src/reporting/build_final_stats.py` from the raw manifests and run records (output `data/final_stats.json`; 51 built-in cross-source checks all pass) and rendered by `src/reporting/render_final_report.py`; no number is typed by hand. Chinese version: `records/phase_reports/07_phase_report.md`; both are rendered from one data source and `scripts/check_final_report.py` asserts that the two number multisets are equal.
>
> Writing requirement (§20.1 item 1): the `lean-performance-coding` skill is not available in this session (`SKILL_CONTENT_UNAVAILABLE`, see `records/environment_snapshot.json`); no skill rule is invented here.

## 0. Conclusions (read this first)

1. **20 / 20 instructions** designed, executed and oracle-passed (Phase 2 1,258 + Phase 4 2,322 = 3,580 cases, oracle FAIL 0 / INCONCLUSIVE 0).
2. **No AME instruction implementation defect found** (bug entries whose root cause sits in an instruction implementation layer: 0). 6 entries are archived: 1 test-harness defect (R7-001, fixed and verified), 4 upstream Buddy-MLIR compiler problems (R7-003…006, all compile-time, inputs outside this corpus), 1 refuted observation (R7-002).
3. **Dual backend**: Buddy and Ruyi give function-level machine code 3,577 IDENTICAL + 3 DIFF_FUNC over 3,580 comparisons (**232 distinct `.ll`**); the 3 DIFF_FUNC are the three R7-001 cases of the historical run, IDENTICAL after the fix rerun.
4. **Semantic mutation**: model level 388 / 388 = 1.0000; MLIR level 56 / 56 = 1.0000 (reported per campaign; both denominators exclude EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED).
5. **Limits of "PASS"**: 20 negative PASSes are contract checks; the association set is single-valued (equivalent to an exact comparison) in 137 / 138 Phase-2 and 91 / 120 Phase-4 FP_ASSOC_SET cases; backend agreement is **not** a correctness proof and a single gem5 PASS is **not** proof of full coverage.
6. **Three reading facts about the dtype matrix** (details in §7, §9): the 30 spec-unsupported dtype cells are **silently accepted** by every toolchain stage and only gem5 reports them, through `amestatus.UN=1`; Phase 4 `EXACT_BITWISE` includes 866 floating-point cases compared bit for bit (a normalised method label, not a count of special values observed); the final dtype matrix's Phase-4 columns include 6 `INDEX (ms2)` subset rows, so **summing all rows double-counts** (2422 ≠ 2322).

## 1. Project goal and R7 test scope

Goal (spec §1 / §12): for the 20 matrix instructions of the R7 batch of the Ztt AME specification, verify correctness on gem5 with an **independent oracle** (not the DUT itself, not backend agreement), cover boundary values and every supported dtype, measure the detection power of the test set with **semantic mutation**, and use the machine-code comparison of Buddy-MLIR and the new Ruyi (XAME) backend on the same `.ll` as supplementary evidence.

| 指令 / Instruction | Ztt § | 族 / Family | Phase 2 用例 (合法 / 负向) | Phase 4 用例 | 已执行 / Executed | Oracle PASS | dtype P2 | dtype P4 | 边界类别数 / boundary cat. |
|---|---|---:|---:|---:|---:|---:|---|---|---:|
| `mcolgather.ew` | §6.25 (p.63) | gather | 56 (53 / 3) | 282 | 338 | 338 | f32/i32/u32 | f32/i32/u32 | 22 |
| `mcolid.ew` | §6.26 (p.64) | id | 3 (2 / 1) | 2 | 5 | 5 | i32/u32 (-f32) | i32/u32 | 2 |
| `mcolshift.ew.x` | §6.27 (p.65) | shift | 45 (45 / 0) | 183 | 228 | 228 | f32/i32/u32 | f32/i32/u32 | 14 |
| `mcolunzip.ew` | §6.28 (p.66) | zip | 29 (29 / 0) | 50 | 79 | 79 | f32/i32/u32 | f32/i32/u32 | 10 |
| `mcolzip.ew` | §6.29 (p.67) | zip | 29 (29 / 0) | 50 | 79 | 79 | f32/i32/u32 | f32/i32/u32 | 10 |
| `mreduceadd.col` | §6.100 (p.138) | reduce | 99 (99 / 0) | 96 | 195 | 195 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 23 |
| `mreduceadd.row` | §6.101 (p.139) | reduce | 99 (99 / 0) | 96 | 195 | 195 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 23 |
| `mreducemax.col` | §6.102 (p.140) | reduce | 90 (90 / 0) | 96 | 186 | 186 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 20 |
| `mreducemax.row` | §6.103 (p.141) | reduce | 90 (90 / 0) | 96 | 186 | 186 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 20 |
| `mreducemin.col` | §6.104 (p.142) | reduce | 90 (90 / 0) | 96 | 186 | 186 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 20 |
| `mreducemin.row` | §6.105 (p.143) | reduce | 90 (90 / 0) | 96 | 186 | 186 | bf16/f16/f32/i32/u32 | bf16/f16/f32/i32/u32 | 20 |
| `mrowgather.ew` | §6.107 (p.145) | gather | 56 (53 / 3) | 282 | 338 | 338 | f32/i32/u32 | f32/i32/u32 | 22 |
| `mrowid.ew` | §6.108 (p.146) | id | 3 (2 / 1) | 2 | 5 | 5 | i32/u32 (-f32) | i32/u32 | 2 |
| `mrowshift.ew.x` | §6.109 (p.147) | shift | 45 (45 / 0) | 183 | 228 | 228 | f32/i32/u32 | f32/i32/u32 | 14 |
| `mrowunzip.ew` | §6.110 (p.148) | zip | 29 (29 / 0) | 50 | 79 | 79 | f32/i32/u32 | f32/i32/u32 | 10 |
| `mrowzip.ew` | §6.111 (p.149) | zip | 29 (29 / 0) | 50 | 79 | 79 | f32/i32/u32 | f32/i32/u32 | 10 |
| `mrowscatadd.ew` | §6.113 (p.151) | scatter | 94 (91 / 3) | 153 | 247 | 247 | f32/i32/u32 | f32/i32/u32 | 40 |
| `mcolscatadd.ew` | §6.114 (p.152) | scatter | 94 (91 / 3) | 153 | 247 | 247 | f32/i32/u32 | f32/i32/u32 | 40 |
| `mrowscatmax.ew` | §6.115 (p.153) | scatter | 94 (91 / 3) | 153 | 247 | 247 | f32/i32/u32 | f32/i32/u32 | 40 |
| `mcolscatmax.ew` | §6.116 (p.154) | scatter | 94 (91 / 3) | 153 | 247 | 247 | f32/i32/u32 | f32/i32/u32 | 40 |
| **合计 / Total (20 条 / instructions)** | | | **1258 (1238 / 20)** | **2322** | **3580** | **3580** | | | |

- Instruction list: `data/instruction_manifest.csv` (20 entries, each with its Ztt section). Instruction coverage: **designed 20 / executed 20 / passed 20** (`instruction_coverage`).
- dtype columns: `(-f32)` marks a dtype that occurs only in negative cases (the matrix records it as `SPEC_UNSUPPORTED`; every toolchain stage **accepts** the combination and gem5 reports it through `amestatus.UN=1` -- the case verifies exactly that UN=1 contract, see §7). Values of the corpus `shape` field: `4x4 (N=4, AME_NELEM=16, unit=32)` × 1258; `4x4 (N=4)` × 2322 (all start with 4x4). Other shapes are **not tested** (see §12).
- Sources and purposes are kept apart (§20.1 item 5): the **hand-written Dialect cases** (old project `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`, 20 files) are the historical baseline evidence and were **not** replaced by generated cases; the 3,580 cases of this workspace are all **generated** (`src/generators/`) and judged by the independent oracle. Both are listed separately below.

## 2. The 20 hand-written Dialect cases (historical baseline) and each result

Source: old project `/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir` (20 files; the file name carries the Ztt section). Historical result: `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/summary.tsv` (`VERIFIED_NOW` in Phase 0, see `records/00_baseline_inventory.md` §3.8). These 20 cases were **not re-run** in this phase (constraint: no re-run of existing tests); the table is rendered by the script from that `summary.tsv`. Status distribution: PASS 20.

| # | 指令 / Instruction | 历史 gem5 状态 / historical status | 报告目录 / report dir | MLIR 文件 |
|---:|---|---|---|---|
| 1 | `mcolgather.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/01.mcolgather_ew` | `6.025_mcolgather_ew.mlir` |
| 2 | `mcolid.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/02.mcolid_ew` | `6.026_mcolid_ew.mlir` |
| 3 | `mcolshift.ew.x` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/03.mcolshift_ew_x` | `6.027_mcolshift_ew_x.mlir` |
| 4 | `mcolunzip.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/04.mcolunzip_ew` | `6.028_mcolunzip_ew.mlir` |
| 5 | `mcolzip.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/05.mcolzip_ew` | `6.029_mcolzip_ew.mlir` |
| 6 | `mreduceadd.col` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/06.mreduceadd_col` | `6.100_mreduceadd_col.mlir` |
| 7 | `mreduceadd.row` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/07.mreduceadd_row` | `6.101_mreduceadd_row.mlir` |
| 8 | `mreducemax.col` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/08.mreducemax_col` | `6.102_mreducemax_col.mlir` |
| 9 | `mreducemax.row` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/09.mreducemax_row` | `6.103_mreducemax_row.mlir` |
| 10 | `mreducemin.col` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/10.mreducemin_col` | `6.104_mreducemin_col.mlir` |
| 11 | `mreducemin.row` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/11.mreducemin_row` | `6.105_mreducemin_row.mlir` |
| 12 | `mrowgather.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/12.mrowgather_ew` | `6.107_mrowgather_ew.mlir` |
| 13 | `mrowid.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/13.mrowid_ew` | `6.108_mrowid_ew.mlir` |
| 14 | `mrowshift.ew.x` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/14.mrowshift_ew_x` | `6.109_mrowshift_ew_x.mlir` |
| 15 | `mrowunzip.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/15.mrowunzip_ew` | `6.110_mrowunzip_ew.mlir` |
| 16 | `mrowzip.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/16.mrowzip_ew` | `6.111_mrowzip_ew.mlir` |
| 17 | `mrowscatadd.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/17.mrowscatadd_ew` | `6.113_mrowscatadd_ew.mlir` |
| 18 | `mcolscatadd.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/18.mcolscatadd_ew` | `6.114_mcolscatadd_ew.mlir` |
| 19 | `mrowscatmax.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/19.mrowscatmax_ew` | `6.115_mrowscatmax_ew.mlir` |
| 20 | `mcolscatmax.ew` | **PASS** | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/20.mcolscatmax_ew` | `6.116_mcolscatmax_ew.mlir` |

Note: the hand-written cases are one MLIR file per instruction (20 files), all with element type i32 (checked by the script for this report). Their 20/20 PASS shows that the chain works and the instructions execute; it is not boundary or dtype coverage -- coverage is provided by the 3,580 generated cases of this workspace.

## 3. Ownership acquire / release: where it is implemented and how it is tested

**Where**: the end of every case's `input.with-ownership.mlir` carries two fixed helper functions injected by `OWNERSHIP_MLIR` in `src/generators/gen_cases.py` (MLIR `ame.acquire` / `ame.release` operations); they are compiled by **both backends** together with the probe, so the machine code of acquire / release is part of the function-level backend comparison (3 functions compared: `ame_test_acquire`, `ame_test_release`, `probe_*`).

```mlir
  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}
```

**Runtime sequence** (every case's `check.c`, produced by the same generator): `ame_test_acquire()` → check bit0 of the return value → clear `amestatus` → run the probe → read `amestatus` → `ame_test_release()` → read the owner CSR to confirm it is clear. The runtime glue (`crt0.S` / `runtime.c` / `link.ld` / `isa/main.c` / `isa/trap.S`) comes from the historical directories, used read-only; their sha256 is recorded in each run's `run_meta.json:runtime_glue`.

**How it is tested**: the Phase-2 runner records `owner_acquire_status` / `owner_release_status` / `owner_clear_after_release` per case; a case cannot pass unless all three are OK. Counts:

| ownership（每用例 3 项检查 / 3 checks per case）| Phase 2 | Phase 4 | 合计 / Total |
|---|---:|---:|---:|
| acquire 成功 / acquire OK | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| release 成功 / release OK | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| release 后 owner CSR 已清 / owner CSR cleared after release | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| 检查总数（3 × 用例）/ total checks | 3774 | 6966 | 10740 |

- **Not tested**: repeated acquire inside one process and the acquire-failure path (owner already held) -- every case is a separate gem5 process and always obtains ownership. See `records/00_baseline_inventory.md` §3.7 and §12.

## 4. Environment and toolchains (complete run configuration)

| 项 / Item | 值 / Value |
|---|---|
| OS | Ubuntu 26.04.1 LTS 7.0.0-43-generic, x86_64, 32 cores |
| CPU | Hygon C86-4G (OPN) |
| Python | 3.12.14 (`/home/dw/anaconda3/envs/TileLang/bin/python3.12`), numpy 2.1.2 |
| Buddy-MLIR | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin`; v0.1.9 (release tag release/v0.1.9 = 100cd561b3fd817044f33aa7d235dd7413d49f03 per earlier git ls-remote; op-introducing commit cited by isa/R7_结论登记.md: 20d3a10) |
| Buddy binary sha256 | buddy-opt `b13e9b148f80558d…`, buddy-translate `7eca2d405552c7ef…`, buddy-llc `37814e242994f651…` |
| new Ruyi (XAME) | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin`; clang version 24.0.0git (no VCS suffix in --version; source tree is a tarball snapshot, not a git checkout) |
| new Ruyi binary sha256 | clang `56a6ef881bd84536…`, ld.lld `89f2acceba8d4e42…`, llvm-objdump `2529b82bcc199edd…`, llvm-mc `a18be853fa2f96ec…` |
| new Ruyi source | RuyiAI-Stack/llvm-project @ 542365c9 ('[RISCV][XAME] Add ZTT v0.6 matrix backend support (#36)', 2026-11-17); local git commit verifiable: False (tarball snapshot, not a git checkout); official baseline: OFFICIAL_BASELINE_CONFIRMED -- commit not verifiable via git locally (tarball snapshot without .git); binaries pinned by records/environment_snapshot.sha256 |
| old Ruyi (assembles Buddy's asm) | `/home/dw/AME_gem5-ztt/toolchain/install/bin`; clang version 24.0.0git (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1) |
| old Ruyi binary sha256 | clang `147c686e7f16df4f…`, ld.lld `a9500185dea478ac…`, llvm-objdump `9317cb20af954baf…` |
| gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt`; 25.1.1.1-dev |
| gem5 config | `/home/dw/AME_gem5-ztt/example/ame_config.py` (sha256 `8f7b55f8c97f2eb1…`) |
| profile | `ame-gem5 (+xame-gem5)` |
| `-march` | Buddy `rv64gcv_boscztt`; Ruyi `rv64gc_xame` |
| `-mattr` (buddy-llc) | `+m,+xame,+xame-gem5` |
| `-mabi` | `lp64d` |
| optimisation levels | `{"buddy_llc": "default", "link": "-O2", "ruyi_ir": "-O2"}` |
| full sha256 list | toolchain `records/environment_snapshot.sha256` (15 entries); task spec `65fe7ac6a99e998d…`; Ztt specification `Ztt-v0.6.pdf` `2314c35cbcbad11c…` |

**Stage commands** (`results/phase2_runs/r7-p2-20261207T032243Z/run_meta.json:commands`; identical for both runs):

```text
lower:       buddy-opt <input.with-ownership.mlir> --lower-ame --expand-strided-metadata --convert-arith-to-llvm --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv --reconcile-unrealized-casts -o lowered.mlir
translate:   buddy-translate --buddy-to-llvmir lowered.mlir -o buddy.ll
buddy_llc:   buddy-llc buddy.ll -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5 -o buddy.s
assemble:    <old-Ruyi> clang --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d buddy.clang.s -c -o buddy.o
ruyi_ir:     <new-Ruyi> clang --target=riscv64-unknown-elf -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d -mcmodel=medany -O2 -Wno-override-module -x ir -S buddy.ll -o ruyi.s
ruyi_asm:    <new-Ruyi> clang --target=riscv64-unknown-elf -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d ruyi.s -c -o ruyi.o
link:        <old-Ruyi> clang --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize -DCASE_CUSTOM -I/home/dw/AME_gem5-ztt/example/common/include -I/home/dw/AME_Dialect_testing/isa /home/dw/AME_gem5-ztt/example/common/crt0.S /home/dw/AME_gem5-ztt/example/common/runtime.c /home/dw/AME_Dialect_testing/isa/main.c /home/dw/AME_Dialect_testing/isa/trap.S -I <case-dir> <case-dir>/check.c <selected.o> -fuse-ld=lld -nostdlib -static -Wl,-T,/home/dw/AME_gem5-ztt/example/common/link.ld -Wl,--gc-sections -Wl,--build-id=none -o <selected.elf>
gem5:        gem5.opt -d <m5out> --debug-flags=Exec --debug-file=exec.log /home/dw/AME_gem5-ztt/example/ame_config.py --cpu minor --mem-size 128MiB --cmd <elf>
```

(The argument lists above are taken verbatim from `run_meta.json`. The historical run's `buddy_llc` has no `--code-model` option -- buddy-llc's default code model, which is the trigger of R7-001; the post-fix rerun `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z` uses `--code-model=medium`, see that run's `run_meta.json`.)

**Differences between Buddy and Ruyi** (both consume the **same** `buddy.ll`):

- `-march`: Buddy `rv64gcv_boscztt` (assembled by the old Ruyi), Ruyi `rv64gc_xame`; the profile reaches Ruyi through `-Xclang -target-feature -Xclang +xame-gem5`.
- Buddy route: `buddy-opt --lower-ame` → `buddy-translate` → `buddy-llc` (intrinsics → AME instructions) → assembled by the old Ruyi. Ruyi route: the new Ruyi `clang -x ir` compiles the `.ll` directly (its backend knows the `llvm.riscv.ztt.*` intrinsics).
- The two sides implement intrinsic selection independently, so identical machine code is **informative** cross-evidence; but agreement only says that two compilers produce the same bytes for these 232 IRs -- it is not a proof of semantic correctness.

## 5. Dual-backend machine-code comparison (§18 Phase-7 supplement)

**Method**: `scripts/compare_backends.py` parses ELF; `scripts/backend_verdict.py` classifies the archived differences offline.

- Function level: the historical `backend_compare_func_verdict` compares `STT_FUNC` bytes (`IDENTICAL` / `DIFF_FUNC`). The §14.3 classification uses archived `buddy.words` / `ruyi.words`, function lengths and instruction counts for `DIFF_FUNC`. A `lui` / `auipc` change at the same length and instruction count is `SAME_LENGTH_DIFFERENT`.
- Section level (`backend_compare_verdict`): all `SHF_EXECINSTR` bytes. Buddy aligns functions to 4 bytes, Ruyi to 2 bytes, affecting section length. `DIFF_SIZE` alone cannot determine whether any function also has a real instruction difference (D-039).
- The comparator's own mutation self-test passes (`compare_backends.py` self-test: synthetic byte strings + one flipped instruction word in a real object).

| 指标 / Metric | 数量 / Count |
|---|---:|
| Buddy 编译成功 / compile OK | **3,580** |
| Buddy 编译失败 / compile FAIL | **0** |
| Buddy 编译未执行 / not run | **0** |
| Buddy 链接成功 / link OK | **3,577** |
| Buddy 链接失败 / link FAIL（历史 run，R7-001）/ link FAIL (historical run, R7-001) | **3** |
| Ruyi 编译成功 / compile OK | **3,580** |
| Ruyi 编译失败 / compile FAIL | **0** |
| Ruyi 编译未执行 / not run | **0** |
| Ruyi 对象已链接为 ELF 的用例 / Ruyi object linked into the ELF | **3** |
| Ruyi 仅比较对象、未链接（Buddy ELF 运行）/ object compared only (Buddy ELF ran) | **3,577** |
| 双后端有效比较（按用例）/ valid comparisons (per case) | **3,580** |
| 两侧由同一 `.ll` 构建的比较（.ll sha256 已记录且两侧 .o 均有 hash）/ comparisons built from the same .ll | **3,580** |
| **不同 `.ll` 的数量 / distinct `.ll`** | **232** |
| **不同 (buddy.o, ruyi.o) 对 / distinct object pairs** | **232** |
| 同一 `.ll` 产出不一致对象对的 IR 数 / IRs with an inconsistent object pair | **0** |

| §14.3 函数级 / function verdict | Phase 2 | Phase 4 | 合计 / Total |
|---|---:|---:|---:|
| `IDENTICAL` | 1,255 | 2,322 | **3,577** |
| `SAME_INSNS_DIFF_WORDS` | 0 | 0 | **0** |
| `SAME_LENGTH_DIFFERENT` | 3 | 0 | **3** |
| `DIFFERENT_LENGTH` | 0 | 0 | **0** |

独立的历史段级统计 / Separate historical section-level tally: `DIFF_SIZE` 3,580.

**IR diversity -- a limit that must be read next to the comparison count**: the `.ll` is determined by (instruction, dtype, index dtype, operand contract); the stimulus lives in `inputs.json`, not in the IR, so many cases share one `.ll`. The 3,580 comparisons are counted **per case**; they rest on **232 distinct `.ll` = 232 distinct object pairs** (Phase 2 190 / Phase 4 184 / overlap 142); one `.ll` is shared by up to 102 cases. The same `.ll` always yields the same (buddy.o, ruyi.o) pair (0 exceptions: deterministic backends).

| 指令 / Instruction | 用例 / cases | 不同 .ll / distinct .ll |
|---|---:|---:|
| `mcolgather.ew` | 338 | 9 |
| `mcolid.ew` | 5 | 3 |
| `mcolscatadd.ew` | 247 | 9 |
| `mcolscatmax.ew` | 247 | 9 |
| `mcolshift.ew.x` | 228 | 60 |
| `mcolunzip.ew` | 79 | 6 |
| `mcolzip.ew` | 79 | 6 |
| `mreduceadd.col` | 195 | 5 |
| `mreduceadd.row` | 195 | 5 |
| `mreducemax.col` | 186 | 5 |
| `mreducemax.row` | 186 | 5 |
| `mreducemin.col` | 186 | 5 |
| `mreducemin.row` | 186 | 5 |
| `mrowgather.ew` | 338 | 9 |
| `mrowid.ew` | 5 | 3 |
| `mrowscatadd.ew` | 247 | 9 |
| `mrowscatmax.ew` | 247 | 9 |
| `mrowshift.ew.x` | 228 | 58 |
| `mrowunzip.ew` | 79 | 6 |
| `mrowzip.ew` | 79 | 6 |

**By dtype / instruction / profile / optimisation level:**

| dtype | 比较数 / comparisons | 函数级 IDENTICAL | 函数级 DIFF_FUNC | 不同 .ll / distinct .ll |
|---|---:|---:|---:|---:|
| `bf16` | 246 | 246 | 0 | 6 |
| `f16` | 246 | 246 | 0 | 6 |
| `f32` | 1066 | 1065 | 1 | 67 |
| `i32` | 1068 | 1067 | 1 | 86 |
| `u32` | 954 | 953 | 1 | 67 |

| 指令 / instruction | 比较数 / comparisons | 函数级 IDENTICAL | 函数级 DIFF_FUNC | 不同 .ll / distinct .ll |
|---|---:|---:|---:|---:|
| `mcolgather.ew` | 338 | 338 | 0 | 9 |
| `mcolid.ew` | 5 | 5 | 0 | 3 |
| `mcolscatadd.ew` | 247 | 247 | 0 | 9 |
| `mcolscatmax.ew` | 247 | 247 | 0 | 9 |
| `mcolshift.ew.x` | 228 | 226 | 2 | 60 |
| `mcolunzip.ew` | 79 | 79 | 0 | 6 |
| `mcolzip.ew` | 79 | 79 | 0 | 6 |
| `mreduceadd.col` | 195 | 195 | 0 | 5 |
| `mreduceadd.row` | 195 | 195 | 0 | 5 |
| `mreducemax.col` | 186 | 186 | 0 | 5 |
| `mreducemax.row` | 186 | 186 | 0 | 5 |
| `mreducemin.col` | 186 | 186 | 0 | 5 |
| `mreducemin.row` | 186 | 186 | 0 | 5 |
| `mrowgather.ew` | 338 | 338 | 0 | 9 |
| `mrowid.ew` | 5 | 5 | 0 | 3 |
| `mrowscatadd.ew` | 247 | 247 | 0 | 9 |
| `mrowscatmax.ew` | 247 | 247 | 0 | 9 |
| `mrowshift.ew.x` | 228 | 227 | 1 | 58 |
| `mrowunzip.ew` | 79 | 79 | 0 | 6 |
| `mrowzip.ew` | 79 | 79 | 0 | 6 |

| 维度 / Dimension | 取值 / Value | 比较数 / n | IDENTICAL | DIFF_FUNC |
|---|---|---:|---:|---:|
| profile | `ame-gem5 (+xame-gem5)` | 3580 | 3577 | 3 |
| opt_level | `{"buddy_llc": "default", "link": "-O2", "ruyi_ir": "-O2"}` | 3580 | 3577 | 3 |

The profile and optimisation-level dimensions have **exactly one value each** (the corpus ran under one profile and one optimisation-level combination), so their verdict distribution is the total itself -- **no** cross-profile / cross-opt-level comparison was made. The recorded march / mattr / abi: `{"buddy": "rv64gcv_boscztt", "ruyi": "rv64gc_xame"}`; `"+m,+xame,+xame-gem5"`; `lp64d`.

**The historical run and the post-fix rerun are stated apart (the historical record is not rewritten):**

- Historical run `r7-p2-20261207T032243Z`: 1,255 IDENTICAL + **3 DIFF_FUNC** (`mcolshift.ew.x` i32 / u32, `mrowshift.ew.x` f32). In these 3 cases the Buddy object failed to link (R7-001: the default code model of buddy-llc emits an absolute `lui %hi` relocation that cannot resolve), **so the ELF that ran on gem5 was linked from the Ruyi object**; oracle PASS 3 / 3.
- Post-fix rerun `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z` (these 3 cases only, new run directory, same environment: gem5 相同 / same；gem5_config 相同 / same；runtime_glue 相同 / same；link_flags_same 相同 / same（4 / 4 项相同 / items same）): Buddy link OK 3 / 3, **Buddy machine code on gem5**, oracle PASS 3 / 3, function-level IDENTICAL 3 / 3.
- The two must **not** be merged into "1,258 IDENTICAL".

## 6. End to end: Buddy `.ll` → Ruyi compile → link ELF → gem5 → oracle

**Chain**: `input.with-ownership.mlir` → `lowered.mlir` → `buddy.ll` → assembly and objects from both backends → selected ELF → gem5 → Oracle. Runs actually performed:
Independent memory guards are `NOT_VERIFIED` for the main corpus; input readback and target PCs are recorded. Git retains per-case manifests, hashes, disassembly, run logs and trace excerpts; `.o` / ELF files remain local, and full Exec logs were not retained.
Actual Ruyi ELF example: `buddy.ll`, `ruyi.s`, `link_ruyi.log`, `probe_fn_ruyi.dis`, `run_ruyi.log` and `trace_extract.txt` under `results/phase2_runs/r7-p2-20261207T032243Z/R7-mcolshift_ew_x-i32.random0/`. `result.json` binds the hash of the ELF that ran.

| 实际上 gem5 的 ELF 后端 / Backend of the ELF that ran on gem5 | 运行数 / runs | gem5 rc 0 | Oracle PASS | trap |
|---|---:|---:|---:|---|
| Buddy-LLVM | **3577** | 3577 | 3577 | 无 / none |
| Ruyi-LLVM | **3** | 3 | 3 | 无 / none |

- **Ruyi-ELF runs on gem5: 3 cases, all rc 0, `ADP_Stopped_ApplicationExit`, no trap, oracle PASS 3 / 3.** Only these 3 cases were executed (the three R7-001 cases of the historical run); no full-corpus run of Ruyi ELFs was made.
- Buddy-ELF runs on gem5: 3577 cases (Phase 2 1,255 + Phase 4 2,322), all rc 0, oracle PASS.
- In all 3,580 runs the DUT instruction appears in the Exec trace (`trace_dut_hits` = 1) and the hit PC equals the address of the instruction in the static disassembly (`trace_pc_matches_static` = True); input integrity True 3,570 / `N/A_NO_INPUTS` 10 (`mcolid.ew` / `mrowid.ew` have no input operand).

**One complete example** (`R7-mcolshift_ew_x-i32.random0` of the R7-001 post-fix rerun, directory `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-mcolshift_ew_x-i32.random0`; the snippets below are read from the files by the script):

MLIR (`input.with-ownership.mlir`, dialect level):

```mlir
    %src = ame.mls.rm %src_t, %src_ptr : (!m, !llvm.ptr) -> !m
    %shift = arith.constant 0xb6eb3ec66cf4a8a2 : i64  // -5266046317327243102
    %result = ame.mcolshift.ew.x %dst, %shift, %src : (!m, i64, !m) -> !m
    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()
```

Lowered MLIR (`lowered.mlir`, intrinsic level):

```mlir
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.mcolshift.ew.x"(%4, %0, %6) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
```

The target instruction in Buddy's asm (`buddy.s`) and Ruyi's asm (`ruyi.s`):

```asm
buddy.s: mcolshift.ew.x	m0, a2, m1
ruyi.s:  mcolshift.ew.x	m0, a2, m1
```

Disassembly of the linked ELF (`probe_fn.dis`, produced by the old Ruyi llvm-objdump):

```asm
80000a64: 40000637     	lui	a2, 0x40000
80000a84: 6816002b     	mcolshift.ew.x	m0, a2, m1
80000a88: a3b5802b     	mss.rm	m0, a1
```

gem5 Exec excerpt (`trace_extract.txt`; only the SHA-256 of the full `exec.log` survives for these runs). **PC `0x80000a84` matches the static disassembly**; gem5's internal instruction names carry a `ztt_` prefix:

```text
# DUT mnemonic: ztt_mcolshift_ew_x
65064000: system.cpu: T0 : 0x80000a90 @ame_test_acquire    : ztt_ame_acquire            : IntAlu :  D=0x0000000000000001
79974000: system.cpu: T0 : 0x80000a84 @probe_mcolshift_ew_x+32    : ztt_mcolshift_ew_x         : Matrix :  D={[00000000_00000000_00000000_00000000],[0
80471000: system.cpu: T0 : 0x80000a98 @ame_test_release    : ztt_ame_release            : IntAlu :
```

Oracle verdict (`results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-001_fix_evidence.json`):

```json
{
 "run_dir": "results/phase2_runs/r7-p2-cm-medium-20261207T111803Z",
 "n_cases": 3,
 "gem5_backend": {
  "Buddy-LLVM": 3
 },
 "buddy_link": {
  "OK": 3
 },
 "oracle": {
  "PASS": 3
 },
 "func_verdict": {
  "IDENTICAL": 3
 },
 "same_environment_as_historical": {
  "gem5": true,
  "gem5_config": true,
  "runtime_glue": true,
  "link_flags_same": true
 },
 "historical_run_unchanged": true
}
```

## 7. dtype support matrix (recorded per stage) and boundary coverage

Source: `data/datatype_support_matrix.final.csv` (106 cells = 20 instructions × supported data dtypes × index dtypes; `operand_role` separates data from INDEX). **Spec-unsupported** (SPEC_UNSUPPORTED) and **toolchain-unsupported** are different things: all 76 SPEC_SUPPORTED cells are accepted at every toolchain stage (toolchain-unsupported = 0, gem5-unsupported = 0).

**How to read the table**: the 30 SPEC_UNSUPPORTED cells are **also accepted everywhere** -- verifier, lowering, both backends, both assemblers (cells diagnosed by a tool: 0). No tool reports an unsupported dtype combination; the instruction is emitted as usual and **only gem5 reports it, through `amestatus.UN=1`**. "DIALECT_ACCEPTED 106 / 106" therefore does **not** mean "the toolchain supports all 106 cells".

| 阶段 / Stage | 格数（共 106）/ cells (of 106) |
|---|---|
| 规范 / spec (`spec_support`) | SPEC_SUPPORTED 76 / SPEC_UNSUPPORTED 30 |
| Dialect verifier (`dialect_verifier`) | DIALECT_ACCEPTED 106 / 106（其中 SPEC_UNSUPPORTED 格被接受 30 / 30） |
| Lowering (`lowering_intrinsic`) | LOWER_SUPPORTED 106 / 106（其中 SPEC_UNSUPPORTED 格被接受 30 / 30） |
| Buddy backend (`buddy_backend`) | BACKEND_SUPPORTED 106 / 106（其中 SPEC_UNSUPPORTED 格被接受 30 / 30） |
| Ruyi backend (`ruyi_backend`) | BACKEND_SUPPORTED 106 / 106（其中 SPEC_UNSUPPORTED 格被接受 30 / 30） |
| Assembler (`assembler`) | buddy.s→old-Ruyi rc=0 且 ruyi.s→new-Ruyi rc=0: 106 / 106 / both rc 0 |
| gem5 runtime (`gem5_runtime`) | GEM5_SUPPORTED 76 / UNSUPPORTED(UN=1) 30 |
| amestatus (`gem5_amestatus`) | 0x0: 76 / 0x1 (UN): 30 |
| Phase 1 双后端比较 (`backend_compare`) | IDENTICAL: 106 / 106 |
| Oracle (`oracle_status`) | PASS 76 / UNSUPPORTED 30 |
| Phase 4 压力执行 / Phase-4 stress (`phase4_stage_gem5`) | OK 76 / NOT_RUN 30 |

| dtype | 格数 / cells | SPEC_SUPPORTED | SPEC_UNSUPPORTED |
|---|---:|---:|---:|
| bf16 | 20 | 6 | 14 |
| f16 | 20 | 6 | 14 |
| f32 | 20 | 18 | 2 |
| i32 | 26 | 26 | 0 |
| u32 | 20 | 20 | 0 |

- **The 30 spec-unsupported cells** (must not be written as "toolchain-unsupported"): by dtype -- `f16` unsupported on 14 instructions (`mcolgather.ew`, `mcolid.ew`, `mcolscatadd.ew`, `mcolscatmax.ew`, `mcolshift.ew.x`, `mcolunzip.ew`, `mcolzip.ew`, `mrowgather.ew`, `mrowid.ew`, `mrowscatadd.ew`, `mrowscatmax.ew`, `mrowshift.ew.x`, `mrowunzip.ew`, `mrowzip.ew`); `bf16` unsupported on 14 instructions (`mcolgather.ew`, `mcolid.ew`, `mcolscatadd.ew`, `mcolscatmax.ew`, `mcolshift.ew.x`, `mcolunzip.ew`, `mcolzip.ew`, `mrowgather.ew`, `mrowid.ew`, `mrowscatadd.ew`, `mrowscatmax.ew`, `mrowshift.ew.x`, `mrowunzip.ew`, `mrowzip.ew`); `f32` unsupported on 2 instructions (`mcolid.ew`, `mrowid.ew`). All are data-operand cells (`operand_role` = data); no index-dtype cell is unsupported. Their negative cases are listed in §9.
- Per-cell stage values, evidence files and Phase-4 stress results: `data/datatype_support_matrix.final.csv` (106 rows × 39 columns).
- **Reading the matrix**: the 6 `INDEX (ms2)` rows (data i32, index u32; 100 cases) are a **subset** of the data rows of the same instructions (a second, index-dtype view of Phase 4). Summing `phase4_cases` / `phase4_oracle_method_split` over **all** rows counts those cases twice (all rows 2,422 ≠ data rows 2,322 = Phase-4 cases). The per-cell values are right; the historical matrix file is not rewritten, the reading limit is only registered here.

**Boundary coverage** (`boundary_category` of the Phase-2 cases, **113** categories in total):

| 边界类别（Phase 2，共 113 类）/ boundary category (Phase 2, 113 categories) | 用例数 / cases |
|---|---:|
| random small integers (exact sums) | 60 |
| all_zero | 42 |
| all_neg | 30 |
| all_pos | 30 |
| alt_sign | 30 |
| const | 30 |
| first and last element mutated | 30 |
| near_overflow | 30 |
| near_zero | 30 |
| single extreme at first position of every line | 30 |
| single extreme at last position of every line | 30 |
| single extreme at middle position of every line | 30 |
| two identical extremes per line | 30 |
| random 32-bit bit patterns (f32: incl. NaN/Inf payloads) | 24 |
| random dst / values (small) / 32-bit indices (duplicates by mod 4) | 24 |
| all_neg_zero | 18 |
| inf | 18 |
| inf_sum | 18 |
| nan | 18 |
| random 32-bit index (high bits random) and random data | 18 |
| signed_zero | 18 |
| snan | 18 |
| carry_wrap | 12 |
| const_diff | 12 |
| even_odd | 12 |
| inc_dec | 12 |
| index all_to_one / dst all_nonzero | 12 |
| index all_to_one / dst all_zero | 12 |
| index all_to_one / dst big_small | 12 |
| index all_to_one / dst mixed_sign | 12 |
| index dup_pair / dst all_nonzero | 12 |
| index dup_pair / dst all_zero | 12 |
| index dup_pair / dst mixed_sign | 12 |
| index identity / dst all_nonzero | 12 |
| index identity / dst all_zero | 12 |
| index identity / dst big_small | 12 |
| index identity / dst mixed_sign | 12 |
| index triple / dst all_nonzero | 12 |

(All 113 categories: `data/coverage_matrix.md` and `data/test_case_manifest.phase3.jsonl:boundary_category`; the top 38 by case count are listed here.)

**Coverpoint coverage** (`data/coverage_matrix.csv`):

| 族 / Family | coverpoint 数 / coverpoints |
|---|---:|
| gather | 17 |
| id | 5 |
| reduce | 22 |
| scatter | 20 |
| shift | 11 |
| zip | 12 |
| **合计 / total** | **87** |

- Covered **87 / 87**, not covered 0, not applicable 0. The `cases` column sums to 5,518 coverpoint–case links (one case is attached to several coverpoints); that is **not** a number of cases.
- "Not applicable = 0" is a consequence of generating coverpoints only for the dtypes an instruction supports; it does **not** mean "every instruction × every dtype is covered" -- unsupported combinations are SPEC_UNSUPPORTED cells of the dtype matrix, not coverpoints.

## 8. Case status: the seven-way distinction (required by the task spec)

| 类别 / Category | 数量 / Count | 含义 / Meaning | 记录值 / Recorded |
|---|---:|---|---|
| 规范不支持 / spec-unsupported | **30** | dtype 矩阵格；不生成正向用例 / matrix cells; no positive case generated | `SPEC_UNSUPPORTED` |
| 工具链不支持 / toolchain-unsupported (SPEC_SUPPORTED 格上 / on a SPEC_SUPPORTED cell) | **0** | 76 个 SPEC_SUPPORTED 格在 dialect / lowering / 两个 backend / assembler 全部接受 / all 76 accepted by every stage | `0` |
| gem5 不支持 / gem5-unsupported (SPEC_SUPPORTED 格上 / on a SPEC_SUPPORTED cell) | **0** | 76 个 SPEC_SUPPORTED 格全部 GEM5_SUPPORTED / all 76 GEM5_SUPPORTED | `0` |
| 测试尚未执行 / not run | **0** | 两次主运行的 3,580 个用例全部执行（gem5 rc 0） / every case of the two main runs executed (gem5 rc 0) | `0` |
| 已执行但 inconclusive / executed, inconclusive | **0** | 无 DUT 命中 0；gem5 非零退出 0 / cases without a DUT hit 0; non-zero gem5 exit 0 | `0` |
| 失败且已确认 / failed and confirmed | **0** | Oracle FAIL = 0 | `0` |
| 通过：正向，输出经 Oracle 比较 / PASS: positive, output compared with the oracle | **3,560** | EXACT_BITWISE / +FP_SPECIAL / FP_ASSOC_SET 集合成员 / set membership | `PASS` |
| 通过：负向，契约观察 / PASS: negative, contract observed | **20** | amestatus.UN=1、无 trap、目的矩阵未写——是契约检查，**不是**“指令算出了结果” / UN=1, no trap, dst untouched: a contract check, NOT "the instruction computed a result" | `PASS (AMESTATUS_ONLY)` |
| **合计（执行过的用例）/ Total executed cases** | **3,580** | Phase 2 1,258 + Phase 4 2,322 | |

Phase-2 `phase2_status` (runner status before the oracle): `COMPILED_RUN` 1,238 / `UN_OBSERVED` 20. The 20 `UN_OBSERVED` cases are the negative cases -- the runner marks a case unobserved when it sees `amestatus.UN=1`; Phase 3 then judges them PASS against the contract.

## 9. Independent oracle: source, validation, limits

**Source**: `src/oracle/` (a reference model independent of the DUT and of both backends, written from the specification; design in `docs/oracle_policy.md`, `records/03_oracle_inventory.md`). **Validation**: `tests/reference/check_harness_discrimination.py` (Phase 3, in-memory; not re-run in this phase; figures parsed from the Phase-3 report, `consistent` = True) -- 5373 valid mutations injected into the 1238 positive cases, 5373/5373 detected (917 identity mutations recognised and skipped); 5 contract violations × the 20 negative cases: 100/100 detected.

| 比较方法 / Comparison method | Phase 2 | Phase 4 | 合计 / Total | 含义 / Meaning |
|---|---:|---:|---:|---|
| `EXACT_BITWISE` | 668 | 1336 | 2004 | 逐位相等 / bit-for-bit equal |
| `EXACT_BITWISE+FP_SPECIAL` | 432 | 866 | 1298 | 逐位相等，含 NaN / ±0 / Inf 特殊值 / bit-for-bit incl. NaN, ±0, Inf |
| `FP_ASSOC_SET` | 138 | 120 | 258 | 属于 5 棵结合树（4 个叶子的全部二叉树）的输出集合 / member of the 5-tree association set (every binary tree over 4 leaves) |
| `AMESTATUS_ONLY` | 20 | 0 | 20 | 负向契约：UN=1、无 trap、dst 未写 / negative contract: UN=1, no trap, dst untouched |
| **合计 / total** | **1258** | **2322** | **3580** | 每个用例恰好一种方法 / exactly one method per case |

标签口径说明——两份 manifest 用的词不同，上表已归一 / label vocabulary: the two manifests use different words, the table above is normalised:

- Phase 2 manifest 记录值 / as recorded: `AMESTATUS_ONLY` 20，`EXACT_BITWISE` 668，`EXACT_BITWISE+FP_SPECIAL` 432，`FP_ASSOC_SET` 138；归一后 / normalised: `AMESTATUS_ONLY` 20，`EXACT_BITWISE` 668，`EXACT_BITWISE+FP_SPECIAL` 432，`FP_ASSOC_SET` 138。
- Phase 4 manifest 记录值 / as recorded: `EXACT_BITWISE` 2202，`FP_ASSOC_SET` 120；归一后 / normalised: `EXACT_BITWISE` 1336，`EXACT_BITWISE+FP_SPECIAL` 866，`FP_ASSOC_SET` 120。

| Oracle 状态 / Oracle status | Phase 2 | Phase 4 | 合计 / Total |
|---|---:|---:|---:|
| PASS | 1258 | 2322 | 3580 |
| FAIL | 0 | 0 | 0 |
| INCONCLUSIVE | 0 | 0 | 0 |

| FP_ASSOC_SET 的集合大小 / set size | Phase 2 | Phase 4 |
|---|---:|---:|
| 用例数 / cases | 138 | 120 |
| 含 ≥1 条非单值线的用例 / cases with ≥1 non-single-valued line | 1 | 29 |
| 所有线都是单值集合的用例（等价于精确比较）/ all lines single-valued (equivalent to exact) | 137 | 91 |
| 非平凡线总数 / non-trivial lines | 8 | 70 |
| 最大集合大小 / max set size | 3 | 3 |

**Limits (read together with PASS):**

- **Tolerance**: Phase 2 `tolerance_policy` is NONE for 1258 / 1258; the Phase-4 manifest does **not set** the field (2,322 cases) -- there, "no tolerance" is guaranteed by the oracle code and the comparison-method vocabulary, not by the field.
- **Strength of the set comparison**: `FP_ASSOC_SET` only exercises association logic when the set is not single-valued. Phase 2: in 137 of 138 cases every set is single-valued (equivalent to an exact comparison), only 1 is not; Phase 4: 29 of 120 non-single-valued and 91 single-valued, 70 non-trivial lines in total. Ztt §6.100 / §6.101 define the association tree as implementation-defined, so set membership is all the specification requires; **that the DUT uses a left-deep tree is an observation, not a conformance verdict** (R7-002, see §11).
- **Phase 2 has no numeric historical expectation** (`json_expected_match` values: `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2` 1,258): the oracle is the first numeric expectation for these cases; one cannot say "consistent with the historical expectation".
- **The 20 negative PASSes are contract checks**, not "the instruction executed and computed correctly".
- **The oracle is not formal verification**: it is a second implementation of the specification; agreement with the DUT only shows that both agree on these 3,580 inputs.
- Limit of independence: oracle and DUT use the same generated inputs (`src/generators/`), so an input-generation error may affect both. The 20 Phase-5 minimal counterexamples demonstrate sensitivity to selected mutations.

## 10. Semantic mutation: design, validity, score

**Two independent campaigns, reported separately, never merged with the backend differential** (§18):

- **Model level** (`src/mutation/`, `records/05_mutation_testing.md`): semantic mutation operators (20 classes, 388 mutants) applied to the Python reference models of the 20 instructions, with the DUT's actual gem5 outputs as the test set -- a surviving mutant means "the real hardware output cannot be distinguished from the mutated model on that input".
- **MLIR level M-DTYPE-01** (`mutant_mlir_dtype_final.jsonl`): rewrite the dtype at the MLIR level (i32↔u32, int↔fp), recompile and run on gem5, and check whether the test set tells the difference.

| 状态 / Status | 模型层 / model level (20 条指令的 Python 参考模型 / reference model) | MLIR 层 / MLIR level (M-DTYPE-01) |
|---|---:|---:|
| KILLED | 388 | 56 |
| SURVIVED | 0 | 0 |
| STILLBORN | 0 | 0 |
| EQUIVALENT | 0 | 60 |
| INCONCLUSIVE | 0 | 0 |
| UNRESOLVED | 0 | 0 |
| **合计 / total** | **388** | **116** |
| **分母 / denominator = KILLED + SURVIVED（排除 EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED）** | **388** | **56** |
| **Mutation score（各层分开报告，不与后端比较合并）/ reported per campaign, never merged with the backend differential** | **1.0000** | **1.0000** |

**Validity check**: indistinguishability on the current inputs does not prove semantic equivalence. The 60 MLIR-level EQUIVALENT mutants each have an equivalence argument (48 pure bit-moves + 4 `mcolid.ew` / `mrowid.ew` i32↔u32 + 8 integer adds). 388 / 388 model-level mutants have a witness (an input on which they differ from the original model).

- (mutant, input) triples: 20,708: INDISTINGUISHED 4,297, SPEC_VIOLATION 16,411.
- Test set: Phase 2 1,226 + Phase 4 2,322 = 3,548 inputs (the 12 zip / unzip round-trip chain cases are excluded; the mutant models are single-instruction).
- **What the score means**: 1.0 says that each of these 388 mutants is killed by the DUT behaviour observed on gem5, i.e. the test set distinguishes the reference model from every semantic mutant. It does **not** prove that the hardware has no bug and is **not** a round-trip identity proof.

**Not done / unresolved:**

- M-DTYPE-02: UNRESOLVED -- R7 has no legal "other precision" to construct; it is in no denominator.
- Real-backend fault injection (§5.1): **not done**; needs a separate plan and user approval.

## 11. Bug list, root-cause classes and failure minimisation

| ID | 标题（节选）/ Title (abridged) | 状态 / Status | 根因分类（§18）/ Root-cause class |
|---|---|---|---|
| `R7-001` | Buddy-LLVM 对象在历史链接布局下不可链接（medlow 绝对寻址 vs `0x80000000`）：3 例 Buddy 机器码未上 gem5 | **VERIFIED** | `ORACLE_OR_TEST_HARNESS` |
| `R7-002` | OBS-1：gem5 上 FP `mreduceadd` 的结合树为左深树——规范允许的实现选择，非缺陷 | **INVALIDATED** | `SPEC_INTERPRETATION` |
| `R7-003` | `buddy-translate` 对 2×2 `riscv.ztt.matrix` 最小输入 SIGSEGV（139），无诊断 | **CONFIRMED** | `LOWERING_OR_INTRINSIC` |
| `R7-004` | `buddy-llc` 对 8×8 矩阵在 ISel 阶段 SIGABRT（134），而非诊断 | **CONFIRMED** | `BUDDY_INSTRUCTION_SELECTION` |
| `R7-005` | `i64` 矩阵配显式 Int32 descriptor、混合 `i32`/`i64` 操作数均无诊断并生成汇编 | **CONFIRMED** | `DIALECT_PARSE_OR_VERIFY` |
| `R7-006` | 未类型化寄存器加载 / 零 `msettyp` descriptor 无诊断并生成汇编 | **CONFIRMED** | `DIALECT_PARSE_OR_VERIFY` |

- Status distribution: VERIFIED 1, INVALIDATED 1, CONFIRMED 4. Root-cause classes: ORACLE_OR_TEST_HARNESS 1, SPEC_INTERPRETATION 1, LOWERING_OR_INTRINSIC 1, BUDDY_INSTRUCTION_SELECTION 1, DIALECT_PARSE_OR_VERIFY 2.
- **AME instruction implementation defects: 0.** Entries whose root cause sits in an implementation layer (selection / encoding / ABI / runtime glue / gem5 model): none. R7-003 / 004 are classified under Buddy's lowering / ISel layer, but they are **crashes of the upstream compiler on inputs outside this corpus (shape ≠ 4×4)**, not defects of an R7 instruction.
- **R7-001** (harness, VERIFIED; gem5 not run in the isolation experiment): minimised -- the only variable is `--code-model=medium (B) vs none = default small (A)`; the 3 subjects (= all 3 DIFF_FUNC cases of the historical run) give link rc 1/1/1 in arm A and 0/0/0 in arm B, the 3 negative controls are unchanged, all 4 predictions hold (`ALL_PREDICTIONS_HOLD`). After the fix the cases were re-run in a new directory `r7-p2-cm-medium-20261207T111803Z`: 3 cases, function verdict IDENTICAL 3, oracle PASS 3. The historical run's record of these 3 cases is **not rewritten**.
- **R7-002** (INVALIDATED): the observation itself stands (70 non-trivial lines all consistent with the left-deep tree, 8 where it is the only matching shape, 0 counter-examples), but the specification defines the association tree as implementation-defined → not a defect. Why gem5 picks the left-deep tree and whether the hardware RTL matches: **UNKNOWN**.
- **R7-003…006** (upstream Buddy-MLIR, R7-REPRO-01): compile-time behaviour reproduced -- 6 / 6 hypotheses held (H01 True, H02 True, H03a True, H03b True, H04a True, H04b True); the **runtime claims of issues 03 / 04 are not verified** in this workspace (`NOT_VERIFIED`).

## 12. Reproducible commands, run IDs, evidence directories, unresolved items

| 项 / Item | 值 / Value |
|---|---|
| Phase 2 historical run | `results/phase2_runs/r7-p2-20261207T032243Z` (run_id `r7-p2-20261207T032243Z`) |
| Phase 4 stress run | `results/phase4_runs/stress_v1` (run_id `r7-p2-20261207T060253Z`) |
| R7-001 post-fix rerun | `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z` |
| mutation results | `results/mutation/`; data `data/mutant_*.json{,l}` |
| Phase 1 dtype probes | `results/phase1_dtype_probe/` |
| failure isolation | `results/phase6_isolation/`, `results/phase6_repro/` |
| environment snapshot | `records/environment_snapshot.json` + `.sha256` |
| old project integrity | `baseline_snapshot/old_project_full.sha256` (10,525 files) |
| historical hand-written 20/20 | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912` |

```text
python3 src/reporting/build_final_stats.py     # -> data/final_stats.json (51 cross-source checks)
python3 src/reporting/render_final_report.py    # -> records/phase_reports/07_phase_report{,.en}.md
python3 src/reporting/build_deliverables.py    # -> §19 document and data exports; no toolchain execution
python3 scripts/check_final_report.py          # zh/en number sets equal; numbers traceable  (--selftest: 7 controls)
python3 scripts/check_completion.py            # -> records/phase_reports/07_completion_checklist.md (§12 + §22 items)
python3 scripts/check_phase_errata.py          # registered errata
python3 scripts/check_phase5_closeout.py       # workspace invariants (git, hashes)
```

Cross-phase audit and correction record: `records/phase_reports/07_post_review.md`.

**Run time and timeouts**:

| 运行 / Run | run_id | 用例 / cases | 并行 jobs | 开始 (UTC) / started | 墙钟 / wall clock | 非零逐次调用 / individual nonzero exits |
|---|---|---:|---:|---|---:|---|
| Phase 2 | `r7-p2-20261207T032243Z` | 1258 | 24 | 2026-12-07T03:22:43 | 114.4 s | `link_buddy` × 3 |
| Phase 4 | `r7-p2-20261207T060253Z` | 2322 | 24 | 2026-12-07T06:02:53 | 217.2 s | 0 |

- Wall clock includes the toolchain, gem5 and backend comparison for the whole run (24 parallel jobs); per-case and per-stage times are `UNKNOWN`. Individual exit codes come from `result.json:stages`; `link` in `stages.tsv` is the result after fallback. Recorded timeouts: **0**; all actual gem5 exit codes were 0.

**Unresolved items and uncovered scope:**

1. **Ruyi official source commit**: `OFFICIAL_BASELINE_CONFIRMED`. Locally verifiable: **False** (tarball snapshot, no git history); binaries pinned by `records/environment_snapshot.sha256`.
2. **Shape 4×4 only** (`shape` values `4x4 (N=4, AME_NELEM=16, unit=32)`, `4x4 (N=4)`); other shapes not tested.
3. **Only 3 Ruyi-ELF cases ran** (no full run); all 3,577 Buddy cases ran.
4. **The backend comparison covers 232 distinct IRs** (3,580 comparisons per case).
5. **M-DTYPE-02 UNRESOLVED**; **real-backend fault injection not done**; the 12 round-trip chain cases are outside the mutation test set.
6. **Runtime claims of issues 03 / 04 not verified**; Buddy v0.1.8 binaries are present locally, and this campaign did not retest them.
7. **Three items of the Phase-6 stop point still to be reviewed** (the user raised no objection when entering Phase 7 but did not confirm either): the §18 classes of R7-003 / R7-004; the status word `INVALIDATED` for R7-002; whether to file the 4 upstream issues on GitHub (administrator, other machine).
8. Repeated acquire in one process / the acquire-failure path not tested; `ms1 == md` aliasing cannot be constructed; no E4 row-direction case (Phase-3 report §3).
9. FP reduce association tree: only the left-deep tree was observed; not extrapolated to hardware.
10. `lean-performance-coding` skill: `SKILL_CONTENT_UNAVAILABLE`.
11. **Summing all Phase-4 columns of the dtype matrix double-counts**: the 6 `INDEX (ms2)` rows are a subset of the data rows (100 cases), so the all-rows sum 2,422 ≠ the data-row sum 2,322; the historical matrix was not rewritten and this report counts data rows (§7).
12. **The Phase-4 manifest's method label vocabulary differs from Phase 2**: 866 floating-point bitwise comparisons are normalised to `EXACT_BITWISE+FP_SPECIAL`. The generic `status_reason` does not establish whether a particular case contained NaN, Inf or signed zero; the historical manifest was not rewritten.
13. **The 30 spec-unsupported dtype cells are silently accepted by every toolchain stage** (dialect verifier / lowering / both backends / assembler diagnosed none: 0 diagnoses); only gem5 reports them, through `amestatus.UN=1` -- they are recorded as "spec-unsupported", **not** as "toolchain-unsupported" (§7).
14. **The profile and the optimisation level each have exactly one value**: no cross-profile / cross-opt-level backend comparison was made (§5).

**Item-by-item check of the §12 / §22 completion criteria**: `records/phase_reports/07_completion_checklist.md` (generated by `scripts/check_completion.py`; every item lists its bound checks and evidence, verdict `MET` / `PARTIAL` / `NOT_MET`). Summary (22 items): `MET` 7, `PARTIAL` 15, `NOT_MET` 0. See the checklist's Limitation column for each qualification; the checklist does not by itself certify completion.

