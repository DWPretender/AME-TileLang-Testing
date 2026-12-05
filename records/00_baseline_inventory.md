# 00 — 基线盘点（Phase 0，只读）

- 日期：2026-12-05
- 任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（sha256 见 `baseline_snapshot/old_project_full.sha256`，1473 行，v1.0 + v1.1 增补）
- 模式：**只读**。未安装、未升级、未重编译、未修改任何旧文件、脚本、结果、环境变量。
- 新工作区：`/home/dw/AME_Dialect_verification_v2`（独立 `git init -b main`，旧目录未动）
- 旧项目状态：`/home/dw/AME_Dialect_testing` **不是 git 仓库**（无法记录 commit/branch；以全量 SHA-256 代替，10525 文件，见 `baseline_snapshot/old_project_full.sha256`）

状态标记：`VERIFIED_NOW`（本次重新从文件核对）/ `HISTORICAL_CLAIM`（原报告声明，本次无文件证据可重核）/ `EVIDENCE_MISSING` / `PENDING_ADMIN`。

## 1. 历史项目定位（VERIFIED_NOW）

| 项 | 实际路径 | 备注 |
|---|---|---|
| 历史项目根 | `/home/dw/AME_Dialect_testing` | 680 MB，10525 文件 |
| 任务书 v1.1 | 根目录，69566 B，1473 行，2026-12-05 07:26，sha256 `65fe7ac6a99e998d7282dd4f9c3c96d11e295a947c16d25b716a03b635172e84` | §13.1 要求"原 v1.0 文件保留"：**v1.0 文件不存在**于本机（`find /home/dw` 无 `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING.md`）。v1.1 自称"保留 v1.0 全部正文并追加增补章节"，其 §0–12 即 v1.0 正文。按 v1.1 单文件执行，记录差异。 |
| `R7_结论登记.md`（任务书所指） | `isa/R7_结论登记.md`，98644 B，2026-12-03 | 含基础例、变化例、Ruyi XAME 复核、双后端对比四部分 |
| `R7_结论登记.md`（根目录） | 42942 B，2026-11-24 | 旧版（仅基础例 + 变化例表）；两份**不同**，任务书 §13.2 引用的是 `isa/` 版 |
| `环境准备.md` | `pilot/环境准备.md`（不在根目录） | 记录 RuyiAI-Stack 固定提交 `4c96d4cc`、AME_gem5 `6677b2c8f6e76…` |
| 20 条手写 MLIR | `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir` | 20 文件，文件名含规范条目号（§6.025–6.116）；`manifest.tsv` 映射到 mnemonic |
| 20 基础例 JSON | `isa/examples/` 中 **19 个** + `isa/my_mcolunzip.json` | **注意**：`isa/examples/` 实际有 29 个 JSON，其中仅 20 个属于 R7 基线集（以 `isa/results/r7-batch.20261124-025802/summary.tsv` 的 CASE_FILE 列为准）；另 10 个（`ame.acquire`、`madd.ew`、`mand.ew`、`mls.rm`、`mmov.m.m`、`mmulacc.2d`、`msqrt.ew`、`mss.rm`、`mss.st`、`ownership-trap`）是早期指令用例，不属于 R7。快照 `cases/base/` 复制了全部 30 个，R7 基线集清单见本表下方 |
| 21 变化例 JSON | `isa/r7-variations/v01–v21.json` | 21 文件 + `manifest.json`（变化例说明清单，非用例）。快照 `cases/variation/` 共 22 个文件 |
| 负向探针 | `Negative_AME_Dialect_Probes/mlir/N*.mlir` | 20 文件 |
| 规范 | `资料/Ztt-v0.6.pdf`（203 页，sha256 `2314c35c…`）+ `Ztt_v0.6_Instructions_list.xlsx` | **存在**；§8"找不到权威规范"暂停条件不触发 |
| 旧执行脚本 | `pilot/run.sh`、`run_manual_dialect_gem5_r7.sh`、`pilot/prepare.py`、`pilot/check.c`、`pilot/ztt_bridge.c`、`isa/run-llvm*.sh` | 全部存在，已复制到 `baseline_snapshot/scripts/`（只读） |
| 任务书自身 | 根目录 v1.1，69566 B，1473 行，sha256 `65fe7ac6a99e998d…` | 已在 `old_project_full.sha256` 中；未单独复制到快照（`records/` 直接引用原路径） |

R7 基线 20 个 JSON（`isa/examples/`，另加 `isa/my_mcolunzip.json`）：`mcolgather.ew`、`mcolid.ew`、`mcolscatadd.ew`、`mcolscatmax.ew`、`mcolshift.ew.x`、`mcolzip.ew`、`mreduceadd.col`、`mreduceadd.row`、`mreducemax.col`、`mreducemax.row`、`mreducemin.col`、`mreducemin.row`、`mrowgather.ew`、`mrowid.ew`、`mrowscatadd.ew`、`mrowscatmax.ew`、`mrowshift.ew.x`、`mrowunzip.ew`、`mrowzip.ew`、`my_mcolunzip.json`(mcolunzip.ew)。20 个全部在盘，无缺失。

## 2. 工具链（VERIFIED_NOW，哈希见 `records/environment_snapshot.sha256` 与 `environment_snapshot.json`）

| 组件 | 实际路径 | 版本 | 来源 commit | 本地证据 |
|---|---|---|---|---|
| 新 Ruyi XAME | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/` | `clang 24.0.0git`（无 VCS 后缀） | 声称 `RuyiAI-Stack/llvm-project @ 542365c9` | 源码是 **tarball 快照，非 git**（`ruyi-xame-542365c9.tar.gz`，文件名编码 commit）；`RISCVInstrInfoXAME.td`/`RISCVXAMEState.cpp` 存在；4c96d4cc 树中无 xame。**commit 无法用 git 本地验证** |
| 旧 Ruyi（在用） | `/home/dw/AME_gem5-ztt/toolchain/install/bin/` | `clang 24.0.0git (OpenXiangShan/AME_llvm d51ccae5…)` | `OpenXiangShan/AME_llvm @ d51ccae5` | `clang --version` 内嵌，**可验证** |
| RuyiAI-Stack 4c96d4cc 构建 | `/home/dw/AME_Dialect_env/ruyi-build/bin/` | `clang 24.0.0git (RuyiAI-Stack 4c96d4cc…)` | `RuyiAI-Stack @ 4c96d4cc` | git 树 `/home/dw/AME_Dialect_env/ruyi-llvm` HEAD 一致；`环境准备.md` 所指；**无 xame 后端**；`ame/run.sh` 用它做 harness 汇编 |
| Buddy-MLIR | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/` | v0.1.9，`LLVM 24.0.0git` | release tag `100cd561…`（上次 `git ls-remote`）；op 引入提交 `20d3a10`（`isa/R7_结论登记.md` 声明） | tarball sha256 `e90bcab4…` 一致 |
| AME-gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` | `25.1.1.1-dev`，编译于 2026-11-18 | 声称 `OpenXiangShan/AME_gem5 @ 6677b2c8…` | `--build-info` 可验证版本；目录**非 git**，commit 不可本地验证 |
| RISC-V GCC | `/home/dw/toolchains/riscv-gcc/bin/riscv-none-elf-gcc` | xPack 15.2.0 | — | `RISCV_PREFIX` |

**三套 Ruyi 来源互不相同**（`542365c9` / `d51ccae5` / `4c96d4cc`），三者均保留记录，未替换任何一个。→ `PENDING_ADMIN`（§13.3）。

环境变量实际值：`BUDDY_BIN=buddy-v0.1.9/bin`、`AME_GEM5=/home/dw/AME_gem5-ztt`、`LLVM_ROOT=$AME_GEM5/toolchain/install`、`RISCV_PREFIX=~/toolchains/riscv-gcc/...`；`RUYI_CLANG`、`GEM5_BIN`、`RUYI_XAME_BIN` **未设置**。PATH 中含一个无关的 `buddy-mlir-v0.1.2/llvm/build/bin`——新脚本必须显式传路径。

## 3. 历史基线逐项核对（§13.2 表）

### 3.1 R7 目标指令机器码三方一致（20/20） — `VERIFIED_NOW`（附一条精确化）

从文件重核五个来源：`isa/encode.py`（+`instructions.csv`）、`buddy-llc`（`r7-compile-summary.json`）、`r7_targets.dis`（新 Ruyi 汇编 `r7_targets.S`）、旧 Ruyi 各 case `probe.dis` 的 `.word`、新 Ruyi 各 case `probe.dis` 的 `.word`。

- 18/20 条：五源**完全一致**。
- 2/20 条（`mcolshift.ew.x`、`mrowshift.ew.x`）：`encode.py`/`buddy-llc`/`r7_targets.S` = `0x6815002b`/`0x6e15002b`（rs1=**a0**，x10）；JSON 用例（旧=新 Ruyi 一致）= `0x6815802b`/`0x6e15802b`（rs1=**a1**，x11）。差异恰为 rs1 字段 bit 15，源于**两个对照输入的操作数不同**（`r7_targets.S` 用 a0，JSON `fields.rs1=11` 用 a1），不是编码不一致。每条链内部（旧 Ruyi = 新 Ruyi；encode.py = buddy = r7_targets）均一致。
- **精确化**：原表述"20/20 与 encode.py 一致"成立的前提是"同一操作数"；本次核对结果为 **20/20 一致（其中 2 条 shift 需注明 rs1 对照输入不同）**。

### 3.2 R7 基础例 20/20 PASS — `VERIFIED_NOW`

- 旧 Ruyi 批次 `isa/results/r7-batch.20261124-025802/summary.tsv`：20 行，全 PASS，EXIT_CODE=0；20 个 REPORT_DIR 均存在，各含 `probe.dis`/`probe.elf`/`actual.txt`/`m5out/exec.log`/`case.json`/`run.log`。
- exec.log `@ztt_target` 命中：**20/20**（本次 grep 重核）。
- 新 Ruyi 批次 `isa/results/r7-xame/r7-batch.20261203-095358/summary.tsv`：20 行全 PASS；20 个 REPORT_DIR 均存在，exec.log 命中 20/20。**但其 REPORT_DIR 位于 `/tmp/opencode/r7-xame/llvm.*`**（易失目录，非项目目录）→ `EVIDENCE_AT_RISK`。

### 3.3 R7 变化例 21/21 PASS — `VERIFIED_NOW`（按 §13.2 要求逐项分别记录）

新 Ruyi 批次 `isa/results/r7-var-xame/r7-batch.20261203-100044/summary.tsv`：21 行全 PASS，EXIT_CODE=0，REPORT_DIR 21/21 存在（均在项目 `isa/results/llvm.*`），exec.log 命中 **21/21**。

与旧 Ruyi 的逐位对照（按 CASE_FILE 关联，非按 INSTRUCTION 列）：
- **20/21** 存在旧单跑产物（`isa/results/r7-var/llvm.*`，`actual.txt` 逐字节相同 + `probe.dis` 指令字相同 + exec.log 命中）。
- **1/21**（`v06_mcolshift.three`）旧批次 summary（20 行）中无该用例，`EVIDENCE_MISSING`（旧 Ruyi 单跑产物曾在 `/tmp` 已清理）。其通过证据为：新 Ruyi `actual.txt` 与 JSON 自带 `expect` 全格一致（本次核对：`m0 = [44,0,0,0, 88,0,0,0, 133,0,0,0, 177,0,0,0]`，`m2 = 777×16`，`amestatus = 0`）+ 新 Ruyi 指令字 `0x6815802b` 与同族 `v05` 一致 + `exec.log` 命中 + `summary.tsv` PASS/exit 0。**该 expect 是 JSON 内预置值，不是旧 Ruyi 产物，也不是独立 oracle。**
- 结论按原报告边界记录：**21 个均 PASS；20 个与旧版 actual 逐位对照一致；1 个仅 expect=actual + 指令字核对。不得表述为"21 个都与旧版一一对照"。**

### 3.4 新旧 Ruyi 结果对照 — `VERIFIED_NOW`

- 基础例：`actual.txt` 旧 vs 新 **20/20 逐字节相同**（本次逐文件比对）。
- 变化例：见 §3.3，20/21 逐位一致，1/21 无旧产物。

### 3.5 MLIR → Ruyi → ELF → gem5 smoke（4×4 i32 matmul） — 部分 `HISTORICAL_CLAIM`

证据目录 `isa/results/ruyi-xame-e2e/`：`ame-matmul-4x4.mlir`、`.ll`（sha256 `f8ce07e0…`）、`ame-matmul-ruyi.o`、`ame-matmul-buddy.o`、`ame-matmul.elf`（sha256 `ecf15beb…`）、`ame-matmul.elf.dis`、`main.c`（标量参考 + guard 0x12345678 + 输入完整性检查）、`ame_run.S`（`ame.acquire` → `csrw amestatus, zero` → `msettyp` → `call ame_matmul` → `csrr amestatus` → `ame.release`）、`stats.txt`（789 行）、`README.md`。**文件齐全**。

| 通过条件 | 证据状态 |
|---|---|
| gem5 退出码 0 | `HISTORICAL_CLAIM`：`stats.txt` 不记录 semihosting 退出码；目录内无 stdout/console 日志 |
| guest main 逐元素核对 | `VERIFIED_NOW`（源码逻辑）：`main.c` 用**独立标量** `expected += originalA[row][k]*originalB[k][col]` 逐元素对比 AME 输出；返回码约定 数值错=`1`、guard 破坏=`2`、输入 A/B 被改=`3`、ownership/操作不可用=`77`（`ame_run`）、全部正确=`0` |
| 输入未篡改、guard 完整 | `VERIFIED_NOW`（源码）：16 字 guard `0x12345678` 前后各一组；A/B 与 `originalA/originalB` 常量比对 |
| 目标 AME 指令在 gem5 轨迹中命中 | `EVIDENCE_MISSING`：e2e 目录**无 `exec.log`**（`stats.txt` 无指令轨迹）。仅有静态证据：`ame-matmul.elf.dis` 中 `ame_matmul` 函数含 11 条 XAME 指令（`msettyp`×3、`asettyp`、`mls.rm`×3、`mmov.a.m`、`mmulacc.2d`、`mmov.m.a`、`mss.rm`），地址 `0x80000c70–0x80000c9c` |
| `amestatus` 检查 | `VERIFIED_NOW`（源码）：`ame_run.S` 在 `call ame_matmul` 后 `csrr a0, amestatus`，取 bit0，非零则经 `.Lunavailable` 返回 77 |
| 反向验证（`return 1` → gem5 退出 1） | `EVIDENCE_MISSING`：`/tmp/opencode/e2e/main_fail.c`（仅 `return 0`→`return 1`）、`fail.elf`、`m5out-fail/` 仍存在，但**无任何文件记录退出码 0/1** |

补充：`buddy.dis` 与 `ruyi.dis`（`ame_matmul` 各 501 B）**不逐字节相同**——`ret` 一侧为 `00008067`（4 字节 `jalr`/`ret`），另一侧为 `8082`（2 字节 `c.ret`）；11 条 XAME 指令字完全一致。这与 README 第 13 行"11 条 XAME 指令机器码逐字一致（唯一差异 ret 的 c.ret vs jalr）"相符，也与任务书 §14.2 第 4 条关于 `+c` 不对齐的说明相符。**注意**：`isa/results/backend-compare/ame-matmul-4x4.O2.compare.txt` 记为 1/1 `IDENTICAL`，是在 `+m,+a,+f,+d,+c` 对齐后的结果；e2e 目录中的两份 `.dis` 是对齐前的产物，二者不矛盾但不是同一次对比。

e2e 目录文件 sha256（前 16 位）：`ame-matmul.ll f8ce07e045ebdaa8`、`ame-matmul.elf ecf15bebed81b9ef`、`ame-matmul-ruyi.o 99ae5bee31fa6a85`、`ame-matmul-buddy.o c3ffff8ca1cc0368`、`ame-matmul-4x4.mlir c03106cdc04dc354`、`ame-matmul-llvm.mlir a5f0ac449c53db31`、`ame_run.S 3a0f837b9619f517`、`main.c 2f3735c3475e2c90`、`stats.txt 296caee244825b20`。

### 3.6 Buddy / Ruyi 双后端对比 — `VERIFIED_NOW`（对比结果）/ `EVIDENCE_MISSING`（自测）

- `isa/results/backend-compare/`：`ame-operations.ll`（97932 B，sha256 `a849794734659264…`）、`ame-operations.{O0,O2,O3}.compare.txt` 各 **143/143 IDENTICAL**（本次逐行统计 verdict 列：`IDENTICAL=143`，无其他类别）、`ame-matmul-4x4.O2.compare.txt` **1/1 IDENTICAL**（gem5 profile）。`ame-operations.O2.buddy.words` 与 `.ruyi.words` **sha256 相同**（`99d110ef6c8f74cd…`，各 291 行）。
- R7 的 20 条 op 对应函数在 143 内，均 IDENTICAL；`.words` 中可见如 `mcolgather_ew 6620802b`、`mcolshift_ew_x 6815002b`、`mcolzip_ew c410002b`、`mreduceadd_col a430802b`、`mrowscatadd_ew 7220802b`、`mcolscatmax_ew 7820802b`。
- 对比器 `isa/backend-compare.sh` 四档判定逻辑存在（第 181–187 行）。
- **对比器自测（4 种变异）**：`R7_结论登记.md` 声明 ✅×4，但项目目录内**无自测输入/输出文件**；`/tmp/opencode/cmp-*` 只有正常对比产物。→ `EVIDENCE_MISSING`。按 §14.3"自测未通过不得用该轮结果支持后端一致"，本任务后续阶段必须在新工作区重做自测并留存文件，才能引用 143/143 IDENTICAL。
- **输入 IR 边界**：`ame-operations.ll`（双后端对比，143 函数）与 e2e 的 `ame-matmul.ll`（sha256 `f8ce07e0…`）是**两份不同输入**；`ame-matmul-4x4.O2.compare.txt` 所用 `.ll` 未保存在 `backend-compare/` 目录内，输入哈希 `UNKNOWN`。按 §14.1"必须记录输入 `.ll` 的 SHA-256"，历史 1/1 对比缺输入哈希记录。
- 历史对比的**两侧 `.o` 哈希、编译参数、工具二进制哈希均未随结果保存**（`compare.txt` 仅有 `cmp-O0/-O2/-O3/cmp-gem5` 标签和优化级别）。这些是 §14.1 要求的证据项，历史结果不满足；后续阶段重跑时补齐。

### 3.7 ownership acquire/release — `VERIFIED_NOW`（源码位置与历史日志）

- **端到端链路**（Ruyi 直接编译 `.ll`）：`isa/results/ruyi-xame-e2e/ame_run.S`（sha256 `3a0f837b…`）：
  1. `ame.acquire a0, zero` → `andi a0,a0,1` → 为 0 则跳 `.Lunavailable` 返回 77（**未获得所有权，不 release**）；
  2. `csrw amestatus, zero`；`li a0,0x40000020` → `msettyp m0/m1/m2`、`asettyp acc0`（signed i32）；
  3. `call ame_matmul`；
  4. `csrr a0, amestatus` → 取 bit0 存栈 → **`ame.release`** → bit0 非零则经 `.Lunavailable` 返回 77。
  即：**正常路径 release；操作失败路径先 release 再返回 77；只有 acquire 本身失败才不 release**。更正：本记录早先版本写作"失败路径返回 77 不 release"，经对照源码不成立，已更正（见 `decisions.md` D-010 修订）。
- **手写 Dialect 链路**：每个 case 的 `input.with-ownership.mlir` 由 `run_manual_dialect_gem5_r7.sh` 生成，20/20 同时含 `ame.acquire` 与 `ame.release`（本次 grep）；`run.log` 中 20/20 有 `PASS AME acquire (owner CSR=0x…1)` → `PASS AME release (owner CSR=0x…0)`。
- 重复运行无残留：历史每 case 独立 gem5 进程，release 后 CSR=0；**未做同进程重复 acquire 测试** → 后续阶段项（§17 第 4 条）。

### 3.8 历史手写 Dialect 20/20 gem5 run（任务书 Phase 0 第 3 项） — `VERIFIED_NOW`

目录：`results/manual-dialect-gem5-r7.20261127-042912/`（2026-11-27 04:29），`summary.tsv` 13 列，20 行。

| 核对项 | 结果 |
|---|---|
| STATUS | **20 PASS / 0 FAIL** |
| 阶段列 VERIFY / LOWER / INTRINSIC / LLC / ASSEMBLE / LINK / GEM5 | 20×`0` / 20×`0` / 20×`YES` / 20×`0` / 20×`0` / 20×`0` / 20×`0` |
| REPORT_DIR（`01.mcolgather_ew` … `20.mcolscatmax_ew`） | 20/20 存在；各含 `verify.log`、`lower/`、`llc.log`、`assemble.log`、`link.log`、`run.log`、`probe.dis`、`probe.elf`、`input.with-ownership.mlir`、`check.c`、`m5out/exec.log` |
| MLIR_FILE → 手写 MLIR | 20 行各指向 `R7_Manual_AME_Dialect_Probes/mlir/6.*.mlir`（与本记录 §1 的 20 文件一一对应） |
| JSON_FILE（期望值来源） | 20 行各指向 `isa/examples/<insn>.json` 或 `isa/my_mcolunzip.json` |
| gem5 退出 | 20/20 `gem5 exit: semi:ADP_Stopped_ApplicationExit`（`run.log`） |
| 轨迹命中 | **20/20**：`m5out/exec.log` 中有 `@probe_<mnemonic>` 标签的指令行，且含 `ztt_<mnemonic>` Matrix 指令行（注意：此路由的标签是 `@probe_*`，**不是** `@ztt_target`） |
| ownership | 20/20 acquire CSR=1 → release CSR=0 |
| actual 核对方式 | guest 端 `check.c`：`check_words()` 逐字对比 16 个 u32 与 `ztt_expect_m0[]` + `ztt_expect_status`；期望值由 JSON 生成（非独立 oracle） |

边界：该 run 的 **退出码数值**（0）同样无单独文件记录（只有 `semi:ADP_Stopped_ApplicationExit` 文本）；`summary.tsv` 是批次聚合，无每 case 的命令行/环境快照文件。oracle 来源为 JSON 内预置期望值，不是独立参考模型（Phase 3 要解决）。

## 4. Phase 0 补充清单（§18）

| 项 | 状态 | 位置 / 备注 |
|---|---|---|
| 新 Ruyi clang/lld/objdump 路径、版本、sha256 | VERIFIED_NOW | `records/environment_snapshot.sha256` |
| 新 Ruyi `542365c9` 本地证据 | PARTIAL | tarball 文件名 + xame 源文件存在；**无 git 可验证** |
| 旧 Ruyi `d51ccae5` 证据 | VERIFIED_NOW | `clang --version` 内嵌 |
| `环境准备.md` 的 `4c96d4cc` | VERIFIED_NOW | `pilot/环境准备.md` + `ruyi-llvm` git HEAD 一致 |
| Buddy v0.1.9、gem5 版本/hash | VERIFIED_NOW / PARTIAL | gem5 版本可验证，commit 不可 |
| `isa/backend-compare.sh`、`run-llvm-xame.sh`、`run-llvm-r7-xame.sh`、`run-llvm-r7var-xame.sh` | VERIFIED_NOW | 存在；`run-llvm-xame.sh` 与 `run-llvm.sh` 仅差 3 行参数（march/profile/objdump-mattr）；`run-llvm-r7-xame.sh` 与 `run-llvm-r7.sh` 仅差 RUNNER 一行；原脚本未动 |
| `R7_结论登记.md` 41 用例 + 双后端结果目录 | VERIFIED_NOW | 见 §3 |
| `pilot/run.sh` 旧参数残留 | VERIFIED_NOW | 第 64–65 行 `-march=rv64gc_ztt` / `-mztt-profile`、第 79 行 `--mattr=+ztt`：新旧 Ruyi 均无此参数，**仅登记，不修改**。另注意第 50 行 `buddy-llc … -mattr=+m,+xame,+xame-gem5` 已是新版写法 |
| `isa/run-llvm-r7-var-xame.sh` | 注意 | 存在但**0 字节**（12-03 10:00），疑为误建空文件；实际使用的是 `run-llvm-r7var-xame.sh`。仅登记 |

## 5. 证据缺口汇总

| # | 缺口 | 影响 | 处理 |
|---|---|---|---|
| G1 | 反向退出码验证无文件记录退出码 | §16.1 第 6 条通过条件无证据 | 后续阶段在新工作区重跑并保存 console.log（Phase 0 不运行测试） |
| G2 | e2e 目录无 `exec.log`，"目标指令命中"无轨迹证据 | §16.1 第 4 条 | 同上 |
| G3 | 对比器自测无留存文件 | §14.3 / §22 "对比器自测通过"未满足 | Phase 5/双后端阶段重做并留存 |
| G4 | 新 Ruyi 基础例 20 个 REPORT_DIR 在 `/tmp/opencode/r7-xame/` | 易失；`run-llvm-xame.sh` 默认输出到 `/tmp`？需查脚本（见 decisions D-004） | 记录哈希；后续复制到新工作区 `results/`（复制不改旧文件） |
| G5 | v06 旧 Ruyi 单跑产物缺失 | 变化例"逐位对照"边界 20/21 | 按 §13.2 如实记录，不补造 |
| G6 | 新 Ruyi / gem5 的 commit 无 git 证据 | 来源可追溯性弱 | `PENDING_ADMIN` |
| G7 | v1.0 任务书文件不存在 | 无独立 v1.0 可对照 | 按 v1.1 单文件执行 |
| G8 | `R7_结论登记.md` 两份并存且内容不同 | 引用须指明 `isa/` 版 | 本记录已明确 |
| G9 | 历史双后端对比未保存：输入 `.ll` 哈希（matmul 那次）、两侧 `.o` 哈希、编译参数、工具二进制哈希 | 不满足 §14.1 的记录要求；结果只能作历史登记 | 后续阶段在新工作区重跑并完整记录 |
| G10 | 历史手写 20/20 run 无每 case 命令行/环境快照；退出码数值无单独文件 | §16.2 第 6 条（gem5 命令行、退出码）部分缺失 | 后续阶段重跑时补齐 |
| G11 | 快照 `cases/base/` 含 30 个 JSON，其中 10 个不属于 R7 | 不影响哈希正确性；使用时须按 §1 的 R7 清单取用 | 本记录已标注；不改只读快照 |

## 6. 旧项目完整性复核

Phase 0 结束时：`cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` → 见 `records/00_phase_report.md` §哈希复核。

## 7. 任务书 §13.3 路径/版本一致性（§8 停止条件"环境路径与本说明不一致"）

| 组件 | 任务书 §13.3 记录 | 本机实际 | 一致？ |
|---|---|---|---|
| 新 Ruyi XAME | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/`，`clang 24.0.0git`，`542365c9` | 路径存在；`clang 24.0.0git`；来源仅有 tarball 名 `ruyi-xame-542365c9.tar.gz` + xame 源文件，无 git | 路径/版本 **一致**；commit **不可独立验证**（非不一致，是无法验证） |
| 旧 Ruyi | `/home/dw/AME_gem5-ztt/toolchain/install/bin/`，`OpenXiangShan/AME_llvm @ d51ccae5` | 路径存在；`clang --version` 内嵌 `d51ccae5a8430cf11c91f5c1a562307e8fd3faf1` | **一致** |
| Buddy-MLIR | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/`，v0.1.9，commit `20d3a10` | 路径存在；二进制 `LLVM 24.0.0git`，无版本号后缀；`20d3a10` 无本地 git 证据（release tarball 不含 `.git`） | 路径**一致**；v0.1.9 由目录名/tarball 名支持；`20d3a10` **未验证**（且它是 op 引入提交，不是 release tag `100cd561…`，二者不可混用） |
| AME-gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt`，`6677b2c8`，`25.1.1.1-dev` | 路径存在；`--build-info`：`25.1.1.1-dev`，compiled Nov 18 2026；目录非 git | 路径/版本 **一致**；commit **不可本地验证**（`环境准备.md` 第 47 行记有完整 hash `6677b2c8f6e76363050427009d47c5481f9e53bf`） |

结论：**四条路径全部一致，版本全部一致**；无路径冲突 → §8"环境路径与本说明不一致"**不触发**。commit 不可验证项已归入 `PENDING_ADMIN`（D-008）。

§13.3 提到的 `环境准备.md` commit：文件在 `pilot/环境准备.md`（非根目录），第 34 行 `4c96d4ccc681202e1c845f5b65b73fc12c3e9d89`，第 47 行 `6677b2c8f6e76…`，与 `ruyi-llvm` git HEAD 一致（`ruyi-llvm` 工作区干净，`git status --short` 0 行）。
