# AME R7 最终报告 — 20 条指令正确性、边界覆盖与语义变异测试（Buddy-MLIR / Ruyi 双后端，gem5 执行，独立 Oracle）

> 工作区：`/home/dw/AME_Dialect_verification_v2`。任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（sha256 `65fe7ac6a99e998d…`）。 本报告的**每一个数字**都由 `src/reporting/build_final_stats.py` 从原始 manifest 与运行记录计算（输出 `data/final_stats.json`，内置 51 项跨来源核对全部通过）， 再由 `src/reporting/render_final_report.py` 渲染；没有任何数字是手工填写的。英文版：`records/phase_reports/07_phase_report.en.md`， 两版由同一数据源渲染，`scripts/check_final_report.py` 核对两版数字集合相等。
>
> 写作要求（§20.1 第 1 条）：`lean-performance-coding` skill 在本会话不可用（`SKILL_CONTENT_UNAVAILABLE`，见 `records/environment_snapshot.json`），本报告未虚构该 skill 的规则。

## 0. 结论（先读这一节）

1. **20 / 20 条指令**已设计、已执行、Oracle 通过（Phase 2 1,258 + Phase 4 2,322 = 3,580 个用例，Oracle FAIL 0 / INCONCLUSIVE 0）。
2. **未发现 AME 指令实现缺陷**（根因落在指令实现层的 Bug 条目：0）。发现并归档 6 个条目：1 个测试 harness 缺陷（R7-001，已修复并验证）、4 个 Buddy-MLIR 上游编译器问题（R7-003…006，均为编译期、输入在本语料之外）、1 个被推翻的观察（R7-002）。
3. **双后端**：Buddy 与 Ruyi 在 3,580 次比较（**232 份不同 `.ll`**）上函数级机器码 3,577 IDENTICAL + 3 DIFF_FUNC；3 个 DIFF_FUNC 是历史 run 的 R7-001 三例，修复后重跑为 IDENTICAL。
4. **语义变异**：模型层 388 / 388 = 1.0000；MLIR 层 56 / 56 = 1.0000（两层分开报告，分母均排除 EQUIVALENT / STILLBORN / INCONCLUSIVE / UNRESOLVED）。
5. **“通过”的边界**：20 个负向 PASS 是契约检查；Phase 2 的 FP_ASSOC_SET 有 137 / 138、Phase 4 有 91 / 120 个用例的集合全是单值（等价于精确比较）； 双后端一致**不是**正确性证明；单次 gem5 PASS **不是**全面覆盖的证明。
6. **dtype 矩阵的三条读法事实**（详见 §7、§9）：30 个规范不支持的 dtype 格被工具链各层**静默接受**，只有 gem5 以 `amestatus.UN=1` 报告；Phase 4 manifest 的 `EXACT_BITWISE` 包含 866 个逐位比较的浮点用例（方法标签已归一，不是特殊值实际命中数）；最终 dtype 矩阵的 Phase 4 列含 6 个 `INDEX (ms2)` 子集行，**全行求和会双计**（2422 ≠ 2322）。

## 1. 项目目标与 R7 测试范围

目标（任务书 §1 / §12）：对 Ztt AME 规范中 R7 批次的 20 条矩阵指令，用**独立 Oracle**（不是 DUT 自身、不是后端一致性）在 gem5 上验证正确性，覆盖边界值与全部受支持 dtype，用**语义变异**度量测试集的检错能力，并以 Buddy-MLIR 与新 Ruyi（XAME）双后端对同一 `.ll` 的机器码比较作为补充证据。

| 指令 / Instruction | Ztt § | 族 / Family | Phase 2 用例 (合法 / 负向) | Phase 4 用例 | 已执行 / Executed | Oracle PASS | dtype P2 | dtype P4 | 边界类别数 / boundary cat. |
|---|---|---|---:|---:|---:|---:|---|---|---:|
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

- 规范清单：`data/instruction_manifest.csv`（20 条，每条带 Ztt 章节号）。指令覆盖率：**已设计 20 / 已执行 20 / 通过 20**（`instruction_coverage`）。
- dtype 列：`(-f32)` 表示该 dtype 只出现在负向用例中（矩阵记为 `SPEC_UNSUPPORTED`；工具链各层**接受**该组合，由 gem5 以 `amestatus.UN=1` 报告，用例验证的正是这个 UN=1 契约，见 §7）。语料的 `shape` 字段取值：`4x4 (N=4, AME_NELEM=16, unit=32)` × 1258；`4x4 (N=4)` × 2322（全部以 4x4 开头 / all start with 4x4）。其它形状**未测**（见 §12 未覆盖项）。
- 来源与用途的区分（§20.1 第 5 条）：**手写 Dialect 用例**（旧项目 `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`，20 条）是历史基线证据，**未被**自动生成用例替代；本工作区的 3,580 个用例全部是**程序生成**（`src/generators/`），由独立 Oracle 判定。两者在本报告分别列出。

## 2. 20 条手写 Dialect 用例（历史基线）与每条结论

来源：旧项目 `/home/dw/AME_Dialect_testing/R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`（20 个文件，文件名含 Ztt 条目号）。历史结果：`/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912/summary.tsv`（Phase 0 已 `VERIFIED_NOW`，见 `records/00_baseline_inventory.md` §3.8）。 **本阶段未重跑**这 20 条（约束：不重跑已有测试）；下表由脚本读取该 `summary.tsv` 渲染。状态分布：PASS 20。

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

说明：手写用例每条指令一个 MLIR 文件（共 20 个），元素类型全部为 i32（本次程序核对）。它们的 20/20 PASS 说明“链路通、指令被执行”，不构成边界或 dtype 覆盖——覆盖由本工作区的 3,580 个生成用例提供。

## 3. ownership acquire / release：实现位置与测试方式

**实现位置**：每个 case 的 `input.with-ownership.mlir` 末尾有固定的两个助手函数，由 `src/generators/gen_cases.py` 的 `OWNERSHIP_MLIR` 注入（MLIR 层的 `ame.acquire` / `ame.release` 操作），与探针函数一起被**两个后端各自编译**——因此 acquire / release 的机器码也在函数级后端比较之内（比较结果里是 3 个函数：`ame_test_acquire`、`ame_test_release`、`probe_*`）。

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

**运行时流程**（每个 case 的 `check.c`，由同一生成器产出）：`ame_test_acquire()` → 检查返回值 bit0 → 清 `amestatus` → 执行探针 → 读 `amestatus` → `ame_test_release()` → 读 owner CSR 确认已清零。运行时胶水（`crt0.S` / `runtime.c` / `link.ld` / `isa/main.c` / `isa/trap.S`）来自历史目录，只读使用，sha256 记录在每个 run 的 `run_meta.json:runtime_glue`。

**测试方式**：Phase 2 runner 对每个 case 记录三项状态 `owner_acquire_status` / `owner_release_status` / `owner_clear_after_release`，任一不为 OK 即 case 不通过。统计：

| ownership（每用例 3 项检查 / 3 checks per case）| Phase 2 | Phase 4 | 合计 / Total |
|---|---:|---:|---:|
| acquire 成功 / acquire OK | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| release 成功 / release OK | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| release 后 owner CSR 已清 / owner CSR cleared after release | 1258 / 1258 | 2322 / 2322 | 3580 / 3580 |
| 检查总数（3 × 用例）/ total checks | 3774 | 6966 | 10740 |

- **未测**：同进程重复 acquire、acquire 失败路径（owner 被占用）——每个 case 是独立 gem5 进程，总是能获得所有权。见 `records/00_baseline_inventory.md` §3.7 与 §12。

## 4. 环境与工具链（完整运行配置）

| 项 / Item | 值 / Value |
|---|---|
| OS | Ubuntu 26.04.1 LTS 7.0.0-43-generic，x86_64，32 核 |
| CPU | Hygon C86-4G (OPN) |
| Python | 3.12.14（`/home/dw/anaconda3/envs/TileLang/bin/python3.12`），numpy 2.1.2 |
| Buddy-MLIR | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin`；v0.1.9 (release tag release/v0.1.9 = 100cd561b3fd817044f33aa7d235dd7413d49f03 per earlier git ls-remote; op-introducing commit cited by isa/R7_结论登记.md: 20d3a10) |
| Buddy 二进制 sha256 | buddy-opt `b13e9b148f80558d…`，buddy-translate `7eca2d405552c7ef…`，buddy-llc `37814e242994f651…` |
| 新 Ruyi（XAME） | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin`；clang version 24.0.0git (no VCS suffix in --version; source tree is a tarball snapshot, not a git checkout) |
| 新 Ruyi 二进制 sha256 | clang `56a6ef881bd84536…`，ld.lld `89f2acceba8d4e42…`，llvm-objdump `2529b82bcc199edd…`，llvm-mc `a18be853fa2f96ec…` |
| 新 Ruyi 来源 | RuyiAI-Stack/llvm-project @ 542365c9 ('[RISCV][XAME] Add ZTT v0.6 matrix backend support (#36)', 2026-11-17)；本地 git commit 可验证：False（tarball 快照，非 git checkout）；正式基线：OFFICIAL_BASELINE_CONFIRMED——commit not verifiable via git locally (tarball snapshot without .git); binaries pinned by records/environment_snapshot.sha256 |
| 旧 Ruyi（用作 Buddy 汇编的汇编器） | `/home/dw/AME_gem5-ztt/toolchain/install/bin`；clang version 24.0.0git (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1) |
| 旧 Ruyi 二进制 sha256 | clang `147c686e7f16df4f…`，ld.lld `a9500185dea478ac…`，llvm-objdump `9317cb20af954baf…` |
| gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt`；25.1.1.1-dev |
| gem5 配置 | `/home/dw/AME_gem5-ztt/example/ame_config.py`（sha256 `8f7b55f8c97f2eb1…`） |
| profile | `ame-gem5 (+xame-gem5)` |
| `-march` | Buddy `rv64gcv_boscztt`；Ruyi `rv64gc_xame` |
| `-mattr`（buddy-llc） | `+m,+xame,+xame-gem5` |
| `-mabi` | `lp64d` |
| 优化级别 | `{"buddy_llc": "default", "link": "-O2", "ruyi_ir": "-O2"}` |
| 完整 sha256 清单 | 工具链 `records/environment_snapshot.sha256`（15 项）；任务书 `65fe7ac6a99e998d…`；Ztt 规范 `Ztt-v0.6.pdf` `2314c35cbcbad11c…` |

**各阶段命令**（`results/phase2_runs/r7-p2-20261207T032243Z/run_meta.json:commands`，两个 run 相同）：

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

（以上参数列表原样取自 `run_meta.json`，未改写。历史 run 的 `buddy_llc` 没有 `--code-model` 选项——即 buddy-llc 默认 code model，这正是 R7-001 的诱因；修复后的重跑 `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z` 使用 `--code-model=medium`，见该 run 的 `run_meta.json`。）

**Buddy 与 Ruyi 的差异**（两者消费**同一份** `buddy.ll`）：

- `-march`：Buddy `rv64gcv_boscztt`（旧 Ruyi 汇编其输出），Ruyi `rv64gc_xame`；profile 通过 `-Xclang -target-feature -Xclang +xame-gem5` 传给 Ruyi。
- Buddy 路线：`buddy-opt --lower-ame` → `buddy-translate` → `buddy-llc`（intrinsic → AME 指令）→ 旧 Ruyi 汇编。Ruyi 路线：新 Ruyi `clang -x ir` 直接编译 `.ll`（其后端识别 `llvm.riscv.ztt.*` intrinsic）。
- 两边独立实现 intrinsic 选择，所以机器码一致是**有信息量**的交叉证据；但一致只说明“两个编译器对这 232 份 IR 产出相同字节”，不是语义正确性的证明。

## 5. 双后端机器码比较（§18 Phase 7 补充）

**方法**：`scripts/compare_backends.py` 解析 ELF，离线复核由 `scripts/backend_verdict.py` 细分历史差异。

- 函数级：历史 `backend_compare_func_verdict` 按 `STT_FUNC` 字节给出 `IDENTICAL` / `DIFF_FUNC`。对 `DIFF_FUNC` 用保留的 `buddy.words` / `ruyi.words`、历史函数长度和指令数做 §14.3 分类；相同长度及指令数下的 `lui` / `auipc` 变化归 `SAME_LENGTH_DIFFERENT`。
- 段级（`backend_compare_verdict`）：比较全部 `SHF_EXECINSTR` 段。Buddy 函数对齐到 4 字节、Ruyi 对齐到 2 字节，填充影响段长。`DIFF_SIZE` 本身无法判断函数中是否还有真实指令差异（D-039）。
- 比较器自身变异自测通过（`compare_backends.py` 的 self-test：合成字节串 + 对真实对象翻转一个指令字）。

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

**IR 多样性——必须与比较数并列阅读的限制**：`.ll` 由 (指令, dtype, 索引 dtype, 操作数契约) 决定，激励数据在 `inputs.json` 而不在 IR 里，所以大量用例共享同一份 `.ll`。3,580 次比较按**用例**计数；其上是 **232 份不同 `.ll` = 232 对不同对象**（Phase 2 190 / Phase 4 184 / 重叠 142），单份 `.ll` 最多被 102 个用例共享。同一 `.ll` 总是产出同一对 (buddy.o, ruyi.o)（0 例外，后端确定性）。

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

**按 dtype / 指令 / profile / 优化级别：**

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

profile 与优化级别两维**各只有一个取值**（语料只在一个 profile、一个优化级别组合下运行），所以这两维上的 verdict 分布就是总数本身——**没有做过**跨 profile / 跨优化级别的对比。march / mattr / abi 记录值：`{"buddy": "rv64gcv_boscztt", "ruyi": "rv64gc_xame"}`；`"+m,+xame,+xame-gem5"`；`lp64d`。

**历史 run 与修复后重跑分开陈述（历史记录未改写）：**

- 历史 run `r7-p2-20261207T032243Z`：1,255 IDENTICAL + **3 DIFF_FUNC**（`mcolshift.ew.x` i32 / u32、`mrowshift.ew.x` f32）。这 3 例 Buddy 对象链接失败（R7-001：buddy-llc 默认 code model 产生的 `lui %hi` 绝对重定位无法解析），**因此上 gem5 的是 Ruyi 链接的 ELF**，Oracle PASS 3 / 3。
- 修复后重跑 `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z`（仅 3 例，新 run 目录，环境相同：gem5 相同 / same；gem5_config 相同 / same；runtime_glue 相同 / same；link_flags_same 相同 / same（4 / 4 项相同 / items same））：Buddy 链接 OK 3 / 3，**Buddy 机器码上 gem5**，Oracle PASS 3 / 3，函数级 IDENTICAL 3 / 3。
- **不得**把两者合并成“1,258 IDENTICAL”。

## 6. 端到端：Buddy `.ll` → Ruyi 编译 → 链接 ELF → gem5 → Oracle

**链路**：`input.with-ownership.mlir` → `lowered.mlir` → `buddy.ll` → 两侧汇编与对象 → 实际选用的 ELF → gem5 → Oracle。实际运行数：
主语料的独立 guard 检查为 `NOT_VERIFIED`；输入回读和目标 PC 有证据。Git 留存逐例清单、哈希、反汇编、运行日志和轨迹摘录；`.o` / ELF 仅在原机器上保留，完整 Exec 日志未留存。
实际 Ruyi ELF 的代表证据：`results/phase2_runs/r7-p2-20261207T032243Z/R7-mcolshift_ew_x-i32.random0/` 下的 `buddy.ll`、`ruyi.s`、`link_ruyi.log`、`probe_fn_ruyi.dis`、`run_ruyi.log` 和 `trace_extract.txt`。`result.json` 绑定该次 ELF 的哈希。

| 实际上 gem5 的 ELF 后端 / Backend of the ELF that ran on gem5 | 运行数 / runs | gem5 rc 0 | Oracle PASS | trap |
|---|---:|---:|---:|---|
| Buddy-LLVM | **3577** | 3577 | 3577 | 无 / none |
| Ruyi-LLVM | **3** | 3 | 3 | 无 / none |

- **Ruyi-ELF 的 gem5 运行：3 例，全部 rc 0、`ADP_Stopped_ApplicationExit`、无 trap、Oracle PASS 3 / 3。** 仅这 3 例实际执行（历史 run 的 R7-001 三例），未对 Ruyi ELF 做全量运行。
- Buddy-ELF 的 gem5 运行：3577 例（Phase 2 1,255 + Phase 4 2,322），全部 rc 0、Oracle PASS。
- 全部 3,580 次运行：DUT 指令在 Exec 轨迹中命中（`trace_dut_hits` = 1），且命中 PC == 静态反汇编中该指令的地址（`trace_pc_matches_static` = True）；输入完整性 True 3,570 / `N/A_NO_INPUTS` 10（`mcolid.ew` / `mrowid.ew` 无输入操作数）。

**一个完整例子**（R7-001 修复后重跑的 `R7-mcolshift_ew_x-i32.random0`，目录 `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-mcolshift_ew_x-i32.random0`；以下片段由脚本从文件读取）：

MLIR（`input.with-ownership.mlir`，Dialect 层）：

```mlir
    %src = ame.mls.rm %src_t, %src_ptr : (!m, !llvm.ptr) -> !m
    %shift = arith.constant 0xb6eb3ec66cf4a8a2 : i64  // -5266046317327243102
    %result = ame.mcolshift.ew.x %dst, %shift, %src : (!m, i64, !m) -> !m
    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()
```

lowered MLIR（`lowered.mlir`，intrinsic 层）：

```mlir
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.mcolshift.ew.x"(%4, %0, %6) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
```

Buddy 汇编（`buddy.s`）与 Ruyi 汇编（`ruyi.s`）中的目标指令：

```asm
buddy.s: mcolshift.ew.x	m0, a2, m1
ruyi.s:  mcolshift.ew.x	m0, a2, m1
```

链接后 ELF 的反汇编（`probe_fn.dis`，由旧 Ruyi llvm-objdump 生成）：

```asm
80000a64: 40000637     	lui	a2, 0x40000
80000a84: 6816002b     	mcolshift.ew.x	m0, a2, m1
80000a88: a3b5802b     	mss.rm	m0, a1
```

gem5 Exec 轨迹摘录（`trace_extract.txt`；完整 `exec.log` 不在本轮现存目录，只保留其 SHA-256）。**PC `0x80000a84` 与静态反汇编一致**；gem5 模型内部指令名带 `ztt_` 前缀：

```text
# DUT mnemonic: ztt_mcolshift_ew_x
65064000: system.cpu: T0 : 0x80000a90 @ame_test_acquire    : ztt_ame_acquire            : IntAlu :  D=0x0000000000000001
79974000: system.cpu: T0 : 0x80000a84 @probe_mcolshift_ew_x+32    : ztt_mcolshift_ew_x         : Matrix :  D={[00000000_00000000_00000000_00000000],[0
80471000: system.cpu: T0 : 0x80000a98 @ame_test_release    : ztt_ame_release            : IntAlu :
```

Oracle 判定（`results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/R7-001_fix_evidence.json`）：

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

## 7. dtype 支持矩阵（各阶段分开记录）与边界覆盖

来源：`data/datatype_support_matrix.final.csv`（106 格 = 20 条指令 × 受支持数据 dtype × 索引 dtype；`operand_role` 区分数据与 INDEX）。**规范不支持**（SPEC_UNSUPPORTED）与**工具链不支持**是两回事：所有 76 个 SPEC_SUPPORTED 格在每一个工具链阶段都被接受（工具链不支持 = 0，gem5 不支持 = 0）。

**读下表的要点**：30 个 SPEC_UNSUPPORTED 格在 verifier / lowering / 两个后端 / 两个汇编器处**同样全部被接受**（被工具链诊断出来的：0 格）——没有任何工具对一个不支持的 dtype 组合报错或告警，指令照常被编出，**只有 gem5 通过 `amestatus.UN=1` 报告它**。所以“DIALECT_ACCEPTED 106 / 106”**不是**“工具链支持全部 106 格”的意思。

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

- **规范不支持的 30 格**（不得写成“工具链不支持”）：按 dtype——`f16` 在 14 条指令上不支持（`mcolgather.ew`、`mcolid.ew`、`mcolscatadd.ew`、`mcolscatmax.ew`、`mcolshift.ew.x`、`mcolunzip.ew`、`mcolzip.ew`、`mrowgather.ew`、`mrowid.ew`、`mrowscatadd.ew`、`mrowscatmax.ew`、`mrowshift.ew.x`、`mrowunzip.ew`、`mrowzip.ew`）；`bf16` 在 14 条指令上不支持（`mcolgather.ew`、`mcolid.ew`、`mcolscatadd.ew`、`mcolscatmax.ew`、`mcolshift.ew.x`、`mcolunzip.ew`、`mcolzip.ew`、`mrowgather.ew`、`mrowid.ew`、`mrowscatadd.ew`、`mrowscatmax.ew`、`mrowshift.ew.x`、`mrowunzip.ew`、`mrowzip.ew`）；`f32` 在 2 条指令上不支持（`mcolid.ew`、`mrowid.ew`）。全部是数据操作数格（`operand_role` = data），索引 dtype 格无不支持项。它们对应的负向用例见 §9。
- 逐格的各阶段值、证据文件与 Phase 4 压力执行结果见 `data/datatype_support_matrix.final.csv`（106 行 × 39 列）。
- **读该矩阵时注意**：6 个 `INDEX (ms2)` 行（数据 i32、索引 u32，共 100 个用例）是同一指令 data 行的**子集**（Phase 4 从索引 dtype 角度的第二视图）。对 `phase4_cases` / `phase4_oracle_method_split` 做**全行求和**会把这些用例数两遍（全行 2,422 ≠ data 行 2,322 = Phase 4 用例数）。逐格值正确；历史矩阵文件未改写，此处只登记该读法限制。

**边界覆盖**（Phase 2 用例的 `boundary_category`，共 **113** 类）：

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

（完整 113 类见 `data/coverage_matrix.md` 与 `data/test_case_manifest.phase3.jsonl:boundary_category`；此处按用例数降序列出前 38 类。）

**coverpoint 覆盖**（`data/coverage_matrix.csv`）：

| 族 / Family | coverpoint 数 / coverpoints |
|---|---:|
| gather | 17 |
| id | 5 |
| reduce | 22 |
| scatter | 20 |
| shift | 11 |
| zip | 12 |
| **合计 / total** | **87** |

- 命中 **87 / 87**，未命中 0，不可适用 0。`cases` 列合计 5,518 是“coverpoint–用例”连接数（一个用例挂在多个 coverpoint 上），**不是**用例数。
- 不可适用为 0 是因为 coverpoint 在设计时就只为该指令支持的 dtype 生成；它**不**意味着“所有指令 × 所有 dtype 都被覆盖”——不支持的组合在 dtype 矩阵里是 SPEC_UNSUPPORTED，不是 coverpoint。

## 8. 用例状态：七类区分（任务书要求）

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

Phase 2 的 `phase2_status`（Oracle 之前的 runner 状态）：`COMPILED_RUN` 1,238 / `UN_OBSERVED` 20。`UN_OBSERVED` 的 20 例是负向用例——runner 看到 `amestatus.UN=1` 时标为未观察，Phase 3 再按契约判定 PASS。

## 9. 独立 Oracle：来源、验证、限制

**来源**：`src/oracle/`（独立于 DUT 和两个后端的参考模型，由规范语义实现；设计见 `docs/oracle_policy.md`、`records/03_oracle_inventory.md`）。**验证**：`tests/reference/check_harness_discrimination.py`（Phase 3，纯内存；本阶段未重跑；数字自 Phase 3 报告解析，`consistent` = True）——对 1238 个合法例注入 5373 个有效变异，5373/5373 检出（917 个恒等变异被识别并跳过）；20 负向例 × 5 种契约破坏 100/100 检出。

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

**限制（必须与 PASS 一起阅读）：**

- **容差**：Phase 2 的 `tolerance_policy` 全部为 NONE（1258 / 1258）；Phase 4 manifest **未设置**该字段（2,322 例），其“无容差”由 Oracle 代码与比较方法词汇保证，而非该字段。
- **集合比较的强度**：`FP_ASSOC_SET` 只在集合非单值时才真正检验结合逻辑。Phase 2：138 例中 137 例集合全为单值（等价于精确比较），仅 1 例非单值；Phase 4：120 例中 29 例非单值、91 例单值，非平凡线共 70 条。规范 Ztt §6.100 / §6.101 将结合树定义为 implementation-defined，所以集合成员是规范要求的全部；**DUT 实际采用左深树是观察，不是符合性判定**（R7-002，见 §11）。
- **Phase 2 没有数值历史期望**（`json_expected_match` 取值：`N/A_NO_NUMERIC_EXPECTED_IN_PHASE2` 1,258）：Oracle 是这些用例的第一份数值期望，不能说“与历史期望一致”。
- **20 个负向 PASS 是契约检查**，不是“指令执行并算对”。
- **Oracle 不是形式化验证**：它是规范的第二个实现，与 DUT 一致只说明两者对这 3,580 个输入一致。
- 独立性的边界：Oracle 与 DUT 使用同一批输入（`src/generators/`），因此输入生成错误可能同时影响两边。Phase 5 的 20 个最小反例展示的是对选定变异的判别力。

## 10. 语义变异：设计、有效性、分数

**两个独立的 campaign，分开报告，不与后端比较合并**（§18）：

- **模型层**（`src/mutation/`，`records/05_mutation_testing.md`）：对 20 条指令的 Python 参考模型施加语义变异算子（20 类，388 个 mutant），以 gem5 基线输出和独立 Oracle 判定变异是否可检出。
- **MLIR 层 M-DTYPE-01**（`mutant_mlir_dtype_final.jsonl`）：在 MLIR 层改写 dtype（i32↔u32、int↔fp），重新编译并在 gem5 上运行，看测试集能否区分。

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

**有效性检查**：当前测试输入无法区分变异，不等于语义等价。MLIR 层 60 个 EQUIVALENT 逐一记录了等价论证（48 个纯位搬运 + 4 个 `mcolid.ew` / `mrowid.ew` i32↔u32 + 8 个整数加法）。模型层 388 / 388 个 mutant 有 witness（至少一个输入上与原模型输出不同）。

- (mutant, 输入) 三元组 20,708：INDISTINGUISHED 4,297，SPEC_VIOLATION 16,411。
- 测试集：Phase 2 1,226 + Phase 4 2,322 = 3,548 个输入（排除 12 个 zip / unzip 往返链用例，变异模型是单指令的）。
- **分数的含义**：1.0 表示“这 388 个 mutant 都被 gem5 上观察到的 DUT 行为杀死”，即测试集能区分参考模型与每一个语义变异。它**不**证明硬件没有 bug，也**不**等同于往返恒等。

**未做 / 未解决：**

- M-DTYPE-02：UNRESOLVED——R7 没有合法的“其它精度”可构造，未进入任何分母。
- 真实后端 fault 注入（§5.1）：**未做**，需单独方案与用户批准。

## 11. Bug 清单、根因分类与失败最小化

| ID | 标题（节选）/ Title (abridged) | 状态 / Status | 根因分类（§18）/ Root-cause class |
|---|---|---|---|
| `R7-001` | Buddy-LLVM 对象在历史链接布局下不可链接（medlow 绝对寻址 vs `0x80000000`）：3 例 Buddy 机器码未上 gem5 | **VERIFIED** | `ORACLE_OR_TEST_HARNESS` |
| `R7-002` | OBS-1：gem5 上 FP `mreduceadd` 的结合树为左深树——规范允许的实现选择，非缺陷 | **INVALIDATED** | `SPEC_INTERPRETATION` |
| `R7-003` | `buddy-translate` 对 2×2 `riscv.ztt.matrix` 最小输入 SIGSEGV（139），无诊断 | **CONFIRMED** | `LOWERING_OR_INTRINSIC` |
| `R7-004` | `buddy-llc` 对 8×8 矩阵在 ISel 阶段 SIGABRT（134），而非诊断 | **CONFIRMED** | `BUDDY_INSTRUCTION_SELECTION` |
| `R7-005` | `i64` 矩阵配显式 Int32 descriptor、混合 `i32`/`i64` 操作数均无诊断并生成汇编 | **CONFIRMED** | `DIALECT_PARSE_OR_VERIFY` |
| `R7-006` | 未类型化寄存器加载 / 零 `msettyp` descriptor 无诊断并生成汇编 | **CONFIRMED** | `DIALECT_PARSE_OR_VERIFY` |

- 状态分布：VERIFIED 1，INVALIDATED 1，CONFIRMED 4。根因分类分布：ORACLE_OR_TEST_HARNESS 1，SPEC_INTERPRETATION 1，LOWERING_OR_INTRINSIC 1，BUDDY_INSTRUCTION_SELECTION 1，DIALECT_PARSE_OR_VERIFY 2。
- **AME 指令实现缺陷：0。** 根因落在实现层（选择 / 编码 / ABI / 运行时胶水 / gem5 模型）的条目：无 / none。R7-003 / 004 虽归类于 Buddy 的 lowering / ISel 层，但它们是**上游编译器在非本语料输入（形状 ≠ 4×4）上的崩溃**，不是 R7 指令的缺陷。
- **R7-001**（harness，VERIFIED，gem5 未在隔离实验中运行）：已最小化——唯一变量 `--code-model=medium (B) vs none = default small (A)`；3 个 subject（= 历史 run 的全部 3 个 DIFF_FUNC 用例）在 A 臂链接 rc 1/1/1、B 臂 rc 0/0/0，3 个负控制不变，预测 4 全部成立（`ALL_PREDICTIONS_HOLD`）。修复后在新目录重跑 `r7-p2-cm-medium-20261207T111803Z`：3 例，函数级 verdict IDENTICAL 3，Oracle PASS 3。历史 run 对这 3 例的记录**不改写**。
- **R7-002**（INVALIDATED）：观察本身成立（70 条非平凡线全部与左深树一致、8 条为唯一匹配形状、0 反例），但规范把结合树定义为 implementation-defined → 不是缺陷。gem5 为何选左深树、硬件 RTL 是否一致：**UNKNOWN**。
- **R7-003…006**（Buddy-MLIR 上游，R7-REPRO-01）：编译期行为已复现——6 / 6 hypotheses held（H01 True，H02 True，H03a True，H03b True，H04a True，H04b True）；issue 03 / 04 的**运行时声称在本工作区未验证**（`NOT_VERIFIED`）。

## 12. 可复现命令、运行 ID、证据目录、未解决事项

| 项 / Item | 值 / Value |
|---|---|
| Phase 2 历史 run | `results/phase2_runs/r7-p2-20261207T032243Z`（run_id `r7-p2-20261207T032243Z`） |
| Phase 4 压力 run | `results/phase4_runs/stress_v1`（run_id `r7-p2-20261207T060253Z`） |
| R7-001 修复后重跑 | `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z` |
| 变异结果 | `results/mutation/`；数据 `data/mutant_*.json{,l}` |
| Phase 1 dtype 探针 | `results/phase1_dtype_probe/` |
| 失败隔离 | `results/phase6_isolation/`、`results/phase6_repro/` |
| 环境快照 | `records/environment_snapshot.json` + `.sha256` |
| 旧项目完整性 | `baseline_snapshot/old_project_full.sha256`（10,525 文件 / files） |
| 历史手写 20/20 | `/home/dw/AME_Dialect_testing/results/manual-dialect-gem5-r7.20261127-042912` |

```text
python3 src/reporting/build_final_stats.py     # -> data/final_stats.json (51 cross-source checks)
python3 src/reporting/render_final_report.py    # -> records/phase_reports/07_phase_report{,.en}.md
python3 src/reporting/build_deliverables.py    # -> §19 document and data exports; no toolchain execution
python3 scripts/check_final_report.py          # zh/en number sets equal; numbers traceable  (--selftest: 7 controls)
python3 scripts/check_completion.py            # -> records/phase_reports/07_completion_checklist.md (§12 + §22 items)
python3 scripts/check_phase_errata.py          # registered errata
python3 scripts/check_phase5_closeout.py       # workspace invariants (git, hashes)
```

全阶段复查与修订记录：`records/phase_reports/07_post_review.md`。

**运行时间与超时**：

| 运行 / Run | run_id | 用例 / cases | 并行 jobs | 开始 (UTC) / started | 墙钟 / wall clock | 非零逐次调用 / individual nonzero exits |
|---|---|---:|---:|---|---:|---|
| Phase 2 | `r7-p2-20261207T032243Z` | 1258 | 24 | 2026-12-07T03:22:43 | 114.4 s | `link_buddy` × 3 |
| Phase 4 | `r7-p2-20261207T060253Z` | 2322 | 24 | 2026-12-07T06:02:53 | 217.2 s | 0 |

- 墙钟包含整个 run 的工具链、gem5 和后端比较（24 个并行 job）；单用例 / 单阶段时间为 `UNKNOWN`。逐次退出码来自 `result.json:stages`，`stages.tsv` 的 `link` 是回退后的结果。已记录超时：**0**，实际 gem5 退出码均为 0。

**未解决事项与未覆盖范围：**

1. **Ruyi 正式来源 commit**：`OFFICIAL_BASELINE_CONFIRMED`。本地可验证：**False**（tarball 快照，无 git 历史）；二进制由 `records/environment_snapshot.sha256` 钉住。
2. **形状只有 4×4**（`shape` 字段取值 `4x4 (N=4, AME_NELEM=16, unit=32)`、`4x4 (N=4)`）；其它 shape 未测。
3. **Ruyi ELF 只运行了 3 例**（未做全量）；Buddy 的全部 3,577 例运行了。
4. **后端比较只覆盖 232 份不同 IR**（按用例计 3,580 次）。
5. **M-DTYPE-02 UNRESOLVED**；**真实后端 fault 注入未做**；12 个往返链用例不在变异测试集内。
6. **issue 03 / 04 的运行时声称未验证**；Buddy v0.1.8 二进制在本机存在，本轮未复验。
7. **Phase 6 停点的三项待复核**（用户进入 Phase 7 时未提出异议，仍未明确确认）：R7-003 / R7-004 的 §18 分类；R7-002 的状态词汇 `INVALIDATED`；是否向 GitHub 提交 4 个上游 issue（由管理员在另一台机器决定）。
8. 同进程重复 acquire / acquire 失败路径未测；`ms1 == md` 别名不可构造；E4 row 方向无用例（Phase 3 报告 §3）。
9. FP reduce 的结合树：只观察到左深树，不外推到硬件。
10. `lean-performance-coding` skill：`SKILL_CONTENT_UNAVAILABLE`。
11. **dtype 矩阵 Phase 4 列全行求和双计**：6 个 `INDEX (ms2)` 行是 data 行的子集（100 例），全行求和 2,422 ≠ data 行 2,322；历史矩阵未改写，报告按 data 行计数（§7）。
12. **Phase 4 manifest 的方法标签口径与 Phase 2 不同**：Phase 4 有 866 个浮点逐位比较归一为 `EXACT_BITWISE+FP_SPECIAL`。固定的 `status_reason` 不代表该用例确实出现 NaN、Inf 或有符号零；历史 manifest 未改写。
13. **30 个规范不支持的 dtype 格被工具链各层静默接受**（dialect verifier / lowering / 两个 backend / assembler 均未诊断，诊断数 0），只有 gem5 以 `amestatus.UN=1` 报告——它们被记为“规范不支持”，**不**是“工具链不支持”（§7）。
14. **profile 与优化级别各只有一个取值**：没有做过跨 profile / 跨优化级别的后端对比（§5）。

**§12 / §22 完成标准逐项核对**：见 `records/phase_reports/07_completion_checklist.md`（由 `scripts/check_completion.py` 生成，每项给出绑定的检查与证据，判定为 `MET` / `PARTIAL` / `NOT_MET`）。汇总（22 项）：`MET` 7、`PARTIAL` 15、`NOT_MET` 0。各项限制见检查表的 Limitation 列；检查表本身不构成“任务完成”的证明。

