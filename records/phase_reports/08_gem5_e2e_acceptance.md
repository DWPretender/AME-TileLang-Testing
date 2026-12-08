# R7 全量测试案例 gem5 端到端验收报告

- 报告编号：R7-E2E-20261208T041023Z
- 验收日期：2026-12-08（UTC 04:10–04:25）
- 任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（仅使用 v1.1；未测试 Buddy v0.1.4）
- 验收基线提交：`a7aae4ff59f558ce51087a46c0f476f320843c00`（本报告及其证据在基线之上的新提交中）
- 验收方式：对 3,580 个冻结用例逐例真实执行 **编译 → 链接 → gem5 仿真**，并以独立 Oracle 判定；另以真实环境验证任务书 §19 入口（3 例，独立统计）
- 本报告为独立新建文件；未修改任何已有文档、原始输入、历史结果或工具链

---

## 1. 结论

| 项目 | 数值 |
|---|---|
| 测试总数 | **3,580**（Phase 2 索引 1,258 + Phase 4 stress 索引 2,322） |
| 实际执行（gem5 真实运行且 DUT 指令在轨迹中命中） | **3,580** |
| PASS | **3,580**（LEGAL 3,560 + ILLEGAL 20） |
| FAIL | **0** |
| SKIP | **0** |
| 编译失败 | **0** |
| 链接失败 | **0** |
| gem5 仿真失败 | **0** |
| 超时 | **0** |
| 失败清单 | `records/gem5_e2e_20261208T041023Z/failures.tsv`（仅表头，无条目） |

**结论：在当前 R7 工具链与 gem5 环境下，全部 3,580 个冻结用例的端到端流程（MLIR → Buddy-MLIR 降低 → LLVM IR → 双后端对象生成 → 链接 → gem5 仿真 → 独立 Oracle 判定）全部通过。** 20 个负向（ILLEGAL）用例全部观察到 `AMESTATUS.UN=1`、目的寄存器保持前像、无 trap、ownership 已释放。

另：§19 入口真实冒烟 3/3 PASS（Ruyi ELF 在 gem5 上运行），对象级比较入口 `COMPARED`；详见 §6。

### 1.1 口径声明（本结论不覆盖的内容）

1. **全量 3,580 例每例只执行一个 ELF**：均为 **Buddy 对象** 链接出的 `probe.elf`（任务书 §18 允许“每例选择一个有记录的 ELF 执行”）。每例同时从**同一份新生成的 `.ll`** 编译出 Ruyi 对象并做函数级字节比较（3,580/3,580 `IDENTICAL`），但 **Ruyi 对象在全量中没有链接、没有在 gem5 上运行**。不能宣称“全量双后端分别运行”。
2. Ruyi ELF 真实运行只在 §6 的 3 例冒烟中发生。
3. 未做逐例内存访问 guard（越界写检测）；输入完整性靠 guest 回读（`IN_*=`）与 `result.json` 一致性核对。
4. 本验收是对既有 3,580 冻结用例的端到端重跑与独立判定，不是新的用例设计，也不是对 Buddy v0.1.4 的验证。

---

## 2. 测试环境与工具链版本

完整原始记录：`records/gem5_e2e_20261208T041023Z/tool-versions.log`、`phase2.run_meta.json`、`phase4.run_meta.json`；冻结清单：`records/environment_snapshot.json` + `.sha256`（15 条）。

| 组件 | 版本 / 标识 | 路径 |
|---|---|---|
| 主机 | Linux 7.0.0-43-generic x86_64，Ubuntu 26.04.1 LTS，32 逻辑 CPU | — |
| 批处理解释器 | Python 3.12.14（Anaconda），NumPy 2.1.2 | `/home/dw/anaconda3/envs/TileLang/bin/python3.12` |
| Buddy-MLIR | **v0.1.9**，`buddy-opt` 报 `LLVM version 24.0.0git` | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin` |
| Ruyi XAME（新） | `clang version 24.0.0git`，tarball `542365c9`（源码 commit 本地不可验证） | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin` |
| 旧 Ruyi 裸机工具链 | `clang 24.0.0git (OpenXiangShan/AME_llvm d51ccae5)`，LLD 24.0.0 | `/home/dw/AME_gem5-ztt/toolchain/install/bin` |
| gem5 | **25.1.1.1-dev**，编译于 2026-11-18 03:44:44，`USE_RISCV_ISA=True` | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt`（sha256 `230da6a0…f14eb`） |
| gem5 配置 | `example/ame_config.py`（sha256 `8f7b55f8…347a6`） | `/home/dw/AME_gem5-ztt/example/` |
| 运行时胶水 | `crt0.S`、`runtime.c`、`link.ld`、`isa/main.c`、`isa/trap.S`（哈希见 `run_meta.json:runtime_glue`） | `example/common`、`/home/dw/AME_Dialect_testing/isa` |

**目标配置（两条编译路线）**

| 项 | Buddy 路线（实际执行） | Ruyi 路线（全量仅比较对象；冒烟执行） |
|---|---|---|
| lowering | `buddy-opt --lower-ame --expand-strided-metadata --convert-arith-to-llvm --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv --reconcile-unrealized-casts` | 同左（共享同一 `.ll`） |
| IR → asm | `buddy-llc -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5 --code-model=medium` | `clang --target=riscv64-unknown-elf -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d -mcmodel=medany -O2 -Wno-override-module -x ir -S` |
| 汇编 | 旧 Ruyi `clang -c`，`-march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d` | 新 Ruyi `clang -c`，`-march=rv64gc_xame … +xame-gem5 -mabi=lp64d` |
| 链接 | 旧 Ruyi `clang -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany … -DCASE_CUSTOM` + `crt0.S runtime.c isa/main.c isa/trap.S` + `-fuse-ld=lld -nostdlib -static -Wl,-T,link.ld -Wl,--gc-sections -Wl,--build-id=none` | 同左（冒烟） |
| gem5 | `gem5.opt -d <m5out> --debug-flags=Exec --debug-file=exec.log ame_config.py --cpu minor --mem-size 128MiB --cmd <elf>` | 同左（冒烟） |
| guest profile 行 | `N=4 UDS=32 owner=0 MS=1`（3,580/3,580 一致） | 同左（3/3） |

**代码模型说明**：本次使用 `--buddy-code-model medium`（R7-001 修复，`run_phase2.py` 的默认值）。历史上 buddy-llc 默认 small 代码模型会把 shift 常量放进以绝对 `lui %hi` 寻址的常量池，与 `link.ld` 的 `0x80000000` 布局冲突导致 3 例链接失败；medium（medany）消除该问题。这是代码模型问题，不是 AME 指令问题。本次 3,580 例全部首次链接成功，**Ruyi 链接回退 0 次**。

---

## 3. 执行脚本与完整命令

### 3.1 入口

| 角色 | 脚本 | 说明 |
|---|---|---|
| 批量编译/链接/gem5 | `src/runner/run_phase2.py` | 历史脚本，**未修改**（基线 `a7aae4ff5` 中已是含 R7-001 修复的版本）。拒绝复用已存在 run dir；`m5out` 清理仅限本次新建 case dir |
| 独立判定 | `src/reference/compare_oracle.py`（`compare_case`） | 历史脚本，**未修改**；Oracle `ame-oracle/1.0`，策略 `oracle-policy/1.0` |
| 对象比较 | `scripts/compare_backends.py`（`compare_functions`） | 历史脚本，**未修改** |
| **本次新增** 验收汇总 | `scripts/check_gem5_acceptance.py` | 只读原始结果，产出 `records/gem5_e2e_*` |
| **本次新增** 检查器负对照 | `scripts/selftest_gem5_acceptance.py` | 在 `/tmp/opencode` 临时副本上注入缺陷，验证检查器能失败 |
| **本次新增** 原始目录哈希 | `scripts/hash_gem5_acceptance_run.py` | 生成 86,088 文件的 sha256 清单（本地保留） |

### 3.2 完整命令（原样存档于 `records/gem5_e2e_20261208T041023Z/full-commands.sh`）

```bash
# cwd: /home/dw/AME_Dialect_verification_v2
# 预检
sha256sum -c records/environment_snapshot.sha256                       > $SUITE/preflight-environment.log   # 15/15 OK
(cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet) \
                                                                        > $SUITE/preflight-old-project.log   # 10,525 OK, 无输出
# 全量（两组顺序执行，每组 24 并发，保留完整 Exec 轨迹）
TMPDIR=$SUITE/tmp /home/dw/anaconda3/envs/TileLang/bin/python3.12 -B src/runner/run_phase2.py \
    --cases tests/phase2             --run $SUITE/phase2 --jobs 24 --buddy-code-model medium --keep-exec-log
TMPDIR=$SUITE/tmp /home/dw/anaconda3/envs/TileLang/bin/python3.12 -B src/runner/run_phase2.py \
    --cases tests/dtype/stress_v1    --run $SUITE/phase4 --jobs 24 --buddy-code-model medium --keep-exec-log
# 独立判定
/home/dw/anaconda3/envs/TileLang/bin/python3.12 -B scripts/check_gem5_acceptance.py \
    --suite results/r7-e2e-20261208T041023Z --out records/gem5_e2e_20261208T041023Z     # exit 0
# 检查器负对照
/home/dw/anaconda3/envs/TileLang/bin/python3.12 -B scripts/selftest_gem5_acceptance.py \
    --suite results/r7-e2e-20261208T041023Z --out records/gem5_e2e_20261208T041023Z/checker_negative_controls.json   # 27/27, exit 0
```

其中 `$SUITE=/home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z`。run_id：Phase 2 `r7-p2-cm-medium-20261208T041035Z`（122.1 s），Phase 4 `r7-p2-cm-medium-20261208T041239Z`（240.5 s）。

### 3.3 用新 run ID 复现

- 全量：`bash records/gem5_e2e_20261208T041023Z/reproduce.sh`（自建新 `results/r7-e2e-<UTC戳>/`，含预检、工具版本、两组批处理、独立判定、负对照）
- §19 冒烟：`bash records/gem5_e2e_20261208T041023Z/reproduce-smoke.sh`（从索引复制三份 MLIR 后调用三个 wrapper；注意 `run_ruyi_gem5.sh` 的 `GEM5_EXIT_0` 是进程状态，Oracle 判定须由 `check_gem5_acceptance.py` 给出）

---

## 4. 结果统计

来源：`records/gem5_e2e_20261208T041023Z/summary.json`、`cases.jsonl`（3,580 行，case_id 唯一）。

### 4.1 总体

| 指标 | 数值 |
|---|---|
| n_cases | 3,580 |
| PASS / FAIL / SKIP | 3,580 / 0 / 0 |
| 按组 | phase2 1,258 PASS；phase4 2,322 PASS |
| 按 legality | LEGAL 3,560 PASS；ILLEGAL 20 PASS |
| runner 状态（非判定） | `COMPILED_RUN` 3,560；`UN_OBSERVED` 20 |
| 编译阶段（lower/translate/llc/assemble/ruyi_ir/ruyi_asm） | 3,580 × 6 全部返回 0 |
| 链接 | `link_buddy` 尝试 3,580 / 失败 0；`link_ruyi` 尝试 0（未触发回退） |
| gem5 | `gem5_buddy` 尝试 3,580 / 进程失败 0 / 超时 0；`gem5_ruyi` 尝试 0 |
| 实际执行 ELF 的后端 | Buddy-LLVM 3,580 |
| DUT 执行证据 | 3,580/3,580 轨迹中 DUT 命中恰 1 次，且轨迹 PC == 静态反汇编 PC |
| ownership | 3,580/3,580 acquire/release/clear（guest 日志与 runner 记录一致） |
| 输入回读完整性 | `True` 3,570；`N/A_NO_INPUTS` 10（全部为 `mcolid.ew`/`mrowid.ew`，无输入矩阵，属预期） |
| 双后端对象函数级比较 | `IDENTICAL` 3,580 |
| AMESTATUS | LEGAL 全部 `0x0`；ILLEGAL 全部 `0x1` |
| 完整 Exec 轨迹 | 3,580 份，合计 8,902,457,052 字节（8.9 GB），逐例 sha256 记录于 `cases.jsonl` |

### 4.2 判定方法（Oracle）

| comparison_method | 数量 | 含义 |
|---|---|---|
| `EXACT_BITWISE` | 2,004 | 整数类：逐位精确 |
| `EXACT_BITWISE+FP_SPECIAL` | 1,298 | FP 非 reduce-add：逐位精确 + NaN/Inf/±0 分类核对 |
| `FP_ASSOC_SET` | 258 | FP reduce-add：实际值属于 5 棵结合树的集合（Ztt §6.100），无容差 |
| `AMESTATUS_ONLY` | 20 | 负向：`UN==1`、md 保持前像、目的内存完整、无 trap、ownership 释放 |

### 4.3 按指令 / 数据类型（全部 PASS）

| 指令 | 数量 | | dtype | 数量 |
|---|---|---|---|---|
| mcolgather.ew / mrowgather.ew | 338 / 338 | | i32 | 1,068 |
| mcolshift.ew.x / mrowshift.ew.x | 228 / 228 | | u32 | 954 |
| mcolscatadd.ew / mrowscatadd.ew | 247 / 247 | | f32 | 1,066 |
| mcolscatmax.ew / mrowscatmax.ew | 247 / 247 | | bf16 | 246 |
| mreduceadd.col / .row | 195 / 195 | | f16 | 246 |
| mreducemax.col / .row | 186 / 186 | | | |
| mreducemin.col / .row | 186 / 186 | | | |
| mcolzip.ew / mcolunzip.ew | 79 / 79 | | | |
| mrowzip.ew / mrowunzip.ew | 79 / 79 | | | |
| mcolid.ew / mrowid.ew | 5 / 5 | | | |

### 4.4 20 个负向用例（全部 PASS）

全部观察到 `AMESTATUS=0x0000000000000001`，无 trap，ownership 已释放，目的内存完整。md 前像核对按 Oracle 的两种来源进行：8 例（6 个 gather + 2 个 `mcolid`/`mrowid` FP destination）的前像是 `check.c` 的 `out0[]` 哨兵（`0xdeadbeef`×16），12 个 scatter 负向用例的前像是独立内存操作数 `case.inputs.dst`（`in_dst`）；每例 `OUT0` 均等于其指令前 md 前像（未写入）。类别：packed index dtype Int16（pack_factor 2）×6、Uint8（pack_factor 4）×6、FP index ×6、FP destination ×2。

---

## 5. 判定规则：什么才算 PASS

`check_gem5_acceptance.py` 对每例依次要求（任一不满足即 FAIL，并记录首个失败阶段）：

1. **执行证据**：`result.json` 存在且 `case_id` 一致；原始与副本的 `input.with-ownership.mlir`/`case.json`/`inputs.json`/`check.c` 哈希一致。
2. **编译**：6 个编译阶段返回码均为 0；`buddy.ll`、`buddy.o`、`ruyi.o` 哈希与记录一致；重算双后端函数级比较。
3. **链接**：所选后端的链接返回码为 0；所选 ELF 哈希与记录一致。
4. **gem5**：gem5 进程返回 0；`run.log` 首行命令确实以该目录下的 ELF 为 `--cmd`；从 guest 日志重新解析输出并与 `result.json` 一致；无 trap、`ADP_Stopped_ApplicationExit`、profile 行为 `N=4 UDS=32 owner=0 MS=1`；ownership acquire/release/clear；**所有** `check.c` 声明的 `IN_*` 回读角色齐全且等于设计输入；DUT 轨迹命中恰 1 次且 PC 等于静态反汇编；完整 `exec.log` 的 sha256 与记录一致。
5. **Oracle**：`compare_case` 返回 `PASS`（输入取自原始 `case.json`，实际输出取自本次新 `result.json`）。

`result.json` 缺失 → **SKIP**（永不 PASS）。runner 自身的退出 0、`COMPILED_RUN`/`UN_OBSERVED` 状态均**不**作为 PASS 依据。

### 5.1 检查器负对照（证明检查器会失败）

`selftest_gem5_acceptance.py` 把 2 个真实用例复制到 `/tmp/opencode` 临时目录，逐个注入 27 类缺陷，要求检查器在**对应阶段**以**对应原因**判 FAIL：

- **27/27 按预期分类**（`checker_negative_controls.json`）；未修改副本 PASS；`result.json` 缺失判 SKIP。
- 覆盖：输出/AMESTATUS 篡改、轨迹命中/PC/哈希篡改、ownership 记录破坏、编译阶段非零或缺失、`.ll`/对象/ELF 篡改、虚假 Ruyi 回退声明、gem5 非零/超时、命令行指向其他 ELF、guest 输出/输入回读翻转、trap、负向 UN 被清、md 哨兵被改、`check.c` 副本被改、case_id 错误。
- 首次运行为 26/27：一条**期望原因片段是我写错的笔误**（输入回读被改时检查器实际报 `guest input readback missing or changed`，比我的预期更准确）；修正期望后 27/27。首份记录保留为 `checker_negative_controls.first_attempt.json`，未覆盖。
- 自检夹具自身的两处修正（均非检查器缺陷）：临时副本在仓库外需相对化路径；搬迁副本时需同步改写 `run.log` 中的绝对路径（夹具记账，不改判定规则）。

---

## 6. §19 入口真实验证（独立统计，不计入 3,580）

任务书 §19 要求的三个 shell 入口在真实环境中实际执行（非 `bash -n` 语法检查）。原样命令：`smoke-commands.sh`。

| 步骤 | 入口 | 结果 |
|---|---|---|
| 双后端编译 + 函数级比较 | `scripts/run_dual_backend.sh` | `COMPARED`；3 例均 `IDENTICAL`（`ame_test_acquire`、`ame_test_release`、`probe_*` 三函数字节一致）；比较器自检 5/5 |
| 单对归档比较入口 | `scripts/compare_backend_objects.sh` | `COMPARED`；对象哈希与双后端目录一致；`shared_ir_provenance: NOT_VERIFIED`（工具如实标注：该入口只比较两个对象文件，不验证它们来自同一 IR——共享 IR 的证据在双后端目录的 `commands.jsonl`：Ruyi 步骤消费的是同一份 `buddy.ll`，哈希 `b4d98c70…`） |
| Ruyi ELF 真实 gem5 运行 | `scripts/run_ruyi_gem5.sh` | 3/3 `GEM5_EXIT_0` → 经独立判定 **3/3 PASS** |

| 用例 | 选例理由 | 判定 | 方法 |
|---|---|---|---|
| `R7-mcolshift_ew_x-i32.random0` | 历史 Buddy 链接失败类（shift 常量池） | PASS | `EXACT_BITWISE` |
| `R7P4-mreduceadd_col-bf16.all_negative` | BF16 reduce-add（结合集） | PASS | `FP_ASSOC_SET`（8/8 行在 5 树集合内） |
| `R7-mcolgather_ew-i32.neg_idxdt_i16` | 负向（`UN=1` 契约） | PASS | `AMESTATUS_ONLY`（6/6 契约检查通过） |

冒烟判定同样要求：wrapper 各阶段返回 0、`inputs.sha256.json` 证明消费的是记录的共享 IR、`--cmd` 指向记录的 Ruyi ELF、`objdump` 静态 PC == 轨迹 PC 且 DUT 命中 1 次、ownership、输入回读、独立 Oracle。**`GEM5_EXIT_0` 本身不是 PASS。**

---

## 7. 失败案例及原因分类

**无。** 3,580 例中编译失败 0、链接失败 0、gem5 仿真失败 0、Oracle 不一致 0、超时 0、异常 0。`failures.tsv` 仅含表头。

---

## 8. 结果文件与日志位置

### 8.1 原始运行目录（本地，9.9 GB，Git 忽略：`.gitignore` 新增 `/results/r7-e2e-*/`）

| 路径 | 内容 |
|---|---|
| `results/r7-e2e-20261208T041023Z/phase2/<case_id>/` | 1,258 个用例目录：`lowered.mlir`、`buddy.ll`、`buddy.s`、`ruyi.s`、`buddy.o`、`ruyi.o`、`probe.elf`、`probe.dis`、`link.log`、`run.log`（gem5 控制台）、`trace_extract.txt`、`result.json`、`m5out/exec.log`（完整 Exec 轨迹） |
| `results/r7-e2e-20261208T041023Z/phase4/<case_id>/` | 2,322 个用例目录（同上） |
| `…/phase2/{run_meta.json,run_summary.json,stages.tsv}`、`…/phase2.runner.log` | 批处理元数据、逐例阶段表、runner 日志 |
| `…/phase4/…` | 同上 |
| `…/full-commands.sh`、`tool-versions.log`、`preflight-*.log` | 完整命令、工具版本、预检 |
| `…/raw_run_files.sha256` | 86,088 文件 sha256 清单（sha256 `f580093e…97fa5`） |
| `results/r7-e2e-20261208T041023Z-smoke-dual/` | §19 双后端：3 例 `.ll`/`.s`/`.o`/objdump、`commands.jsonl` |
| `results/r7-e2e-20261208T041023Z-smoke-ruyi-<cid>/` | §19 Ruyi 编译/链接/gem5：`probe_ruyi.elf`、`gem5.stdout`、`m5out/exec.log` |
| `results/r7-e2e-20261208T041023Z-smoke-compare/` | §19 单对比较入口输出 |

### 8.2 提交到 Git 的精选证据：`records/gem5_e2e_20261208T041023Z/`

| 文件 | 内容 |
|---|---|
| `cases.jsonl`（11.8 MB） | **3,580 行逐例判定**：阶段、四份输入哈希、`.ll`/两对象/ELF/`run.log`/`exec.log` 哈希、实际输出、AMESTATUS、轨迹 PC、ownership、完整 Oracle 结果 |
| `failures.tsv` | 失败清单（空） |
| `summary.json` | §4.1 总体统计 |
| `smoke.json` + `smoke/<cid>/` | §19 三例判定与可审核证据（`result.json`、`objdump.log`、`trace_extract.txt`、`gem5.stdout`、哈希清单） |
| `checker_negative_controls.json`（+ `.first_attempt.json`） | 检查器负对照记录 |
| `phase{2,4}.{run_meta.json,run_summary.json,stages.tsv,runner.log}` | 批处理元数据与日志副本 |
| `full-commands.sh`、`smoke-commands.sh`、`smoke-cases.json`、`tool-versions.log`、`preflight-*.log` | 命令与环境 |
| `smoke-{dual,compare}.*` | §19 工具级证据 |
| `raw_run_anchor.sha256` | 61 个关键原始文件（含 3 个冒烟 `exec.log`）的哈希锚点；`sha256sum -c` 可从仓库根回验 |
| `reproduce.sh`、`reproduce-smoke.sh` | 用新 run ID 重跑 |

---

## 9. GitHub 提交前完整性检查

| 检查 | 命令 | 结果 |
|---|---|---|
| 历史数据/文档/工具链零差异 | `git diff --name-status a7aae4ff5 -- tests data baseline_snapshot src records docs README.md bugs` | 空（无变化） |
| 工作树改动范围 | `git status --short` | 仅 `.gitignore`（+1 行）、3 个新脚本、1 个新证据目录 |
| 空白/冲突标记 | `git diff --check` | 通过 |
| 环境工具哈希（运行后） | `sha256sum -c records/environment_snapshot.sha256` | 15/15 OK |
| 旧项目基线（运行后，cwd=`/home/dw`） | `sha256sum -c …/old_project_full.sha256 --quiet` | 10,525 OK，无输出，exit 0 |
| 冻结索引 / `data/` | `git diff --quiet a7aae4ff5 -- tests/phase2/case_index.json tests/dtype/stress_v1/case_index.json data` | 无变化 |
| 历史收尾检查 | `scripts/check_phase5_closeout.py` | 41/41（含 `results/` 下无未登记 untracked 路径；4 个 §19 wrapper 语法/参数自检） |
| 勘误注册表 | `scripts/check_phase_errata.py` | ALL LISTS CONSISTENT |
| 历史自测 | `tests/reference/test_golden.py` | 41 passed |
| | `check_ame_fp.py` / `check_model_vs_numpy.py` / `check_harness_discrimination.py` / `check_prose_claims.py` | ALL PASS / ALL PASS / ALL DETECTED / ALL SPEC-CORRECT CLAIMS HOLD |
| 原始大目录不入库 | `git check-ignore results/r7-e2e-20261208T041023Z/phase2/run_meta.json` | 已忽略 |
| 临时目录清理 | `ls /tmp/opencode/r7-acc-neg-*` | 无残留 |

说明：`check_harness_discrimination.py` 需从仓库根运行（它用相对仓库根的路径）；从 `tests/reference/` 下调用会报文件未找到，这是调用 cwd 问题，不是回归。

### 9.1 GitHub 提交建议

1. **提交内容**（显式路径，不用 `git add -A`）：
   - `scripts/check_gem5_acceptance.py`、`scripts/selftest_gem5_acceptance.py`、`scripts/hash_gem5_acceptance_run.py`
   - `records/gem5_e2e_20261208T041023Z/`（约 13 MB，主要是 `cases.jsonl`）
   - 本报告 `records/phase_reports/08_gem5_e2e_acceptance.md`
   - `.gitignore`（1 行：`/results/r7-e2e-*/`）
2. **不要提交** `results/r7-e2e-*`（9.9 GB，含 ELF/对象/完整轨迹）；本地保留，由 `raw_run_anchor.sha256` 与 `cases.jsonl` 中的哈希锚定。
3. 建议提交信息：`Acceptance: real gem5 end-to-end run of all 3,580 frozen R7 cases (3,580 PASS / 0 FAIL / 0 SKIP) + §19 entry-point smoke`。
4. 提交者身份沿用本地约定：`git -c user.name="OpenCode R7 Verification" -c user.email="opencode-r7@localhost"`。
5. 提交后复核：`git diff --name-status a7aae4ff5` 仅含上述新增路径 + `.gitignore`；重跑 `check_phase5_closeout.py`（41/41）与 `sha256sum -c records/gem5_e2e_20261208T041023Z/raw_run_anchor.sha256`。
6. **不推送**（任务书要求仅本地提交）。

---

## 10. 执行边界与异常记录

- 所有操作限于本地 R7 工作区与 gem5 环境；无网络扫描、漏洞利用、第三方访问或权限绕过。
- 未删除任何历史文件；未修改原始测试数据、已有文档、工具链；`src/runner/run_phase2.py`、`src/reference/compare_oracle.py`、`scripts/compare_backends.py` 均未改动。
- 预检第一次在错误 cwd 下调用旧项目哈希校验，报“文件未找到”，未发生任何修改；改在 `/home/dw` 下执行后通过。
- 工具版本采集命令首次包含一个不存在的路径（占位错误），退出 127；修正后重新采集，未影响任何测试。
- 负对照夹具的前两次失败均为夹具自身问题（见 §5.1），未触及原始目录；每次运行后均确认原始 `result.json` 无新 mtime、临时目录无残留。
