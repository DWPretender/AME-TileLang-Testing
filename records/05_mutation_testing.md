# Phase 5 运行记录 — 语义变异测试

> 任务书 v1.1 Phase 5（ln 557–673）、§18 Phase 5 补充（ln 1328–1335）、§9 第 6 项。工作区 `/home/dw/AME_Dialect_verification_v2`。
> 方法论：`docs/mutation_methodology.md`。决策：D-052、D-053。阶段报告：`records/phase_reports/05_phase_report.md`。

## 1. 范围与安全边界（§5.1）

- **未修改**：Buddy / LLVM / Clang / gem5、TableGen / ODS / lowering、任何历史 MLIR / JSON / reference model / 结果目录、Phase 2 runner、Phase 2 生成器。全部只读 import。
- **新增**：`src/mutation/`（算子目录、mutant 模型、witness 门、campaign、MLIR 生成 / 判定 / follow-up、最小化）、`tests/mutation/`、`results/mutation/`、`data/mutant_*`、`docs/mutation_methodology.md`。
- 真实后端 fault 注入未做（需单独方案 + 用户批准）。

## 2. 测试集

| 来源 | manifest | 合法且基线 PASS | 进入变异测试 |
|---|---|---|---:|
| Phase 2 | `data/test_case_manifest.phase3.jsonl`（oracle 判定在顶层） | 1238 | 1226（去 12 个 chain 例） |
| Phase 4 | `data/stress_case_manifest.phase4.jsonl`（oracle 判定在 `oracle` 子字典） | 2322 | 2322 |
| **合计** | | | **3548** |

chain（zip↔unzip 往返）例超出单指令 mutant 模型，**主动排除**：`R7-m{col,row}{zip,unzip}_ew-{i32,u32,f32}.{rt_uz,rt_zu}` 共 12 个，每个探针执行两条指令（`chain` 字段在 `case.json` 中，如 `["mcolzip.ew"]`）。Phase 3 Oracle 对它们全部 PASS；排除由 `run_campaign.load_cases()` 执行。**"往返恒等"不属于本阶段 Mutation Score 的证明范围**——zip/unzip 的单指令用例（304 个输入）已进入测试集且相关 6 个算子全部 KILLED，但往返性质本身没有被变异评估。完整论证见 `records/phase_reports/05_phase_report.md` §3.1。

**三个计数不是一回事**：输入 **3548** 个、mutant **388** 个、实际 (mutant, 输入) 评估对 **20708** 个。评估**不是**完整笛卡尔积（388 × 3548 = 1 376 624）：每个 mutant 只在其指令 × dtype 匹配、且通过算子 legality 谓词的输入上评估。逐 mutant 核对：评估数 = 匹配的合法输入数（0 个不符、0 个空跑）。逐算子的评估对数见 §3.1。

## 3. 模型层 campaign（`results/mutation/` 之外的纯 Python 运行，`data/`）

### 3.1 算子目录与 mutant 数

| 算子 | 错误路径 | 指令数 | (指令, dtype) 格 | mutant 数 | 评估对 (mutant, 输入) | SPEC_VIOLATION | INDISTINGUISHED |
|---|---|---:|---:|---:|---:|---:|---:|
| M-AXIS-01 | 用 AXIS_TWIN 指令的原语 | 18 | 64 | 64 | 3092 | 2525 | 567 |
| M-INDEX-01 | 索引 (idx+1) mod N | 6 | 18 | 18 | 1646 | 1281 | 365 |
| M-INDEX-02 | 索引逐线反转 | 6 | 18 | 18 | 1646 | 1046 | 600 |
| M-INDEX-03 | 索引替换为 identity | 6 | 18 | 18 | 1646 | 1147 | 499 |
| M-SHIFT-01 | shift 取负 | 2 | 6 | 6 | 344 | 175 | 169 |
| M-SHIFT-02 | shift +1 | 2 | 6 | 6 | 456 | 293 | 163 |
| M-SHIFT-03 | 越界填充用 src[0] 而非 zero(Md[md]) | 2 | 6 | 6 | 344 | 313 | 31 |
| M-ZIP-01 | 交织对内偶奇互换 | 4 | 12 | 12 | 304 | 273 | 31 |
| M-ZIP-02 | zip(B, A) | 2 | 6 | 6 | 152 | 138 | 14 |
| M-ZIP-03 | unzip 输出互换 | 2 | 6 | 6 | 152 | 131 | 21 |
| M-RED-01 | reduce 轴互换 | 6 | 30 | 30 | 1134 | 904 | 230 |
| M-RED-02 | add↔max↔min | 6 | 30 | 30 | 1134 | 979 | 155 |
| M-RED-03 | 折叠 vals[1:] | 6 | 30 | 30 | 1134 | 618 | 516 |
| M-RED-04 | max/min 错误种子 ±maxf / INT_MAX / INT_MIN（add 不适用：等价） | 4 | 20 | 20 | 744 | 683 | 61 |
| M-SCAT-01 | scatadd 覆盖而非累加 | 2 | 6 | 6 | 488 | 474 | 14 |
| M-SCAT-02 | scatmax → min | 2 | 6 | 6 | 488 | 485 | 3 |
| M-SCAT-03 | 重复索引只保留首个贡献 | 4 | 12 | 12 | 976 | 603 | 373 |
| M-SCAT-04 | scatter 轴互换 | 4 | 12 | 12 | 976 | 762 | 214 |
| M-STORE-01 | 多输出目的互换 | 4 | 12 | 12 | 304 | 262 | 42 |
| M-STORE-02 | 首个输出保留指令前镜像 | 20 | 70 | 70 | 3548 | 3319 | 229 |
| **合计** | 20 类 | | | **388** | **20708** | **16411** | **4297** |

未建模：M-DTYPE-01（转 MLIR 层）、M-DTYPE-02（UNRESOLVED：R7 无合法"其它精度"可构造）。

### 3.2 非等价性门

- `data/mutant_witnesses.json`：**388 / 388 HAS_WITNESS，0 UNRESOLVED**。
- 反向验证：null mutant（= Oracle）→ 388 个三元组 **0 witness**。

### 3.3 结果（`data/mutant_manifest.jsonl`、`data/mutant_summary.json`）

| 状态 | 数量 |
|---|---:|
| KILLED | **388** |
| SURVIVED | 0 |
| STILLBORN | 0 |
| EQUIVALENT | 0（M-RED-04/add 在目录阶段即排除，不计入） |
| INCONCLUSIVE | 0 |
| UNRESOLVED | 0 |
| **Mutation Score** | **388 / 388 = 1.0000** |

(mutant × 输入) 对的三方对照：SPEC_VIOLATION 16411 / INDISTINGUISHED 4297 / EXACT_DIVERGENCE_ONLY 0。每个输入上都被杀的 mutant：58 / 388。kill 方法：EXACT_BITWISE 1766 / FP_ASSOC_SET 150。

逐算子的不可区分对（每个 mutant 抽 ≤4 对，程序按输入性质分类，可叠加；哨兵 dst 不计为原因；`src/mutation/common.py: input_properties / shift_out_of_range`）：

| 算子 | 不可区分对 / 总对 | 抽样（每 mutant ≤4 对）按输入性质分类，可叠加 |
|---|---:|---|
| M-AXIS-01 | 567 / 3092 | 转置对称源×134, 全部单值线×79, 常数源×67, 常数 dst×44 |
| M-INDEX-01 | 365 / 1646 | 常数 dst×41, 转置对称源×19, values 全零×15, 常数源×10 |
| M-INDEX-02 | 600 / 1646 | 常数 dst×35, 索引全同×28, dst 非哨兵×10, 转置对称源×8 |
| M-INDEX-03 | 499 / 1646 | 常数 dst×38, identity 索引×23, 转置对称源×16, 常数源×12 |
| M-RED-01 | 230 / 1134 | 转置对称源×114, 全部单值线×80, 常数源(全零)×41, 常数源×39 |
| M-RED-02 | 155 / 1134 | 全部单值线×75, 转置对称源×63, 常数源(全零)×50, 部分单值线×11 |
| M-RED-03 | 516 / 1134 | 全部单值线×51, 其它×43, 转置对称源×37, 常数源(全零)×26 |
| M-RED-04 | 61 / 744 | 其它×37, 转置对称源×10, 源含 NaN/Inf×5, 常数源(全零)×4 |
| M-SCAT-01 | 14 / 488 | dst 全零×10, identity 索引×8, dst 非哨兵×2 |
| M-SCAT-02 | 3 / 488 | identity 索引×2, dst 非哨兵×2, 常数 values×1, 常数 dst×1 |
| M-SCAT-03 | 373 / 976 | 常数 dst×39, values 全零×10, identity 索引×7, dst 非哨兵×5 |
| M-SCAT-04 | 214 / 976 | 常数 dst×40, values 全零×16, dst 非哨兵×4, 常数 values×4 |
| M-SHIFT-01 | 169 / 344 | shift 越界(|c|>=N)×24, 其它×22, 常数源(全零)×2, 转置对称源×2 |
| M-SHIFT-02 | 163 / 456 | shift 越界(|c|>=N)×23, 其它×20, 转置对称源×4, 常数源×2 |
| M-SHIFT-03 | 31 / 344 | 其它×13, shift 越界(|c|>=N)×12, 转置对称源×10, 常数源(全零)×9 |
| M-STORE-01 | 42 / 304 | 常数 A,B×24, A==B×12, 其它×6 |
| M-STORE-02 | 229 / 3548 | 常数 dst×37, values 全零×15, A==B×12, identity 索引×7 |
| M-ZIP-01 | 31 / 304 | A==B×16, 常数 A,B×12, 其它×3 |
| M-ZIP-02 | 14 / 152 | A==B×14 |
| M-ZIP-03 | 21 / 152 | 常数 A,B×12, A==B×6, 其它×3 |

未分类的单例（已人工核对 case 名对应的输入性质）：`boundary_first/last_element`（Phase 4 策略把极值放在首/末元素，使"漏首元素"或"换种子"不改变结果）、`extreme_tie` / `extreme_pos0`（极值并列或已在首位）、`s_min_nonzero`（M-SHIFT-03：src[0] 恰为 0 时填充值等于 zero(Md[md])）、`idxdt_i32/u32`（索引 dtype 变体在 identity 索引下对称）、`mixed_extremes`（i32 的极值在转置后仍在同一线）。

### 3.4 最小化（`data/mutant_minimal_counterexamples.json`）

20 个算子类各一条：非零字数 16–44 → **0–2**。例：M-AXIS-01 `mcolgather.ew` i32 → 2 个非零字，首个差异 out0.word11（mutant 1 / oracle 0）；M-RED-04 → 全零输入（mutant INT_MAX / oracle 0）；M-STORE-02 的最小化表明 kill **不依赖哨兵**。

## 4. MLIR 层 M-DTYPE-01（真实后端 + gem5）

### 4.1 构造（`tests/mutation/mlir_dtype/`，`data/mutant_mlir_dtype_manifest.json`）

- 58 个 Phase 2 源 case（每 (指令 × i32/u32/f32) 一个代表，输入有判别力：`random1` / `dst_mixed_sign` / `s_1` / `sentinel`）× 2 个目标类型 = **116 mutant**。
- 每个 mutant：只替换 `%desc` 的 `ame.msettyp` 立即数；指令、`!m` 类型、check.c、inputs.json 与源逐字节相同（断言）；`mutant.diff` 恰好 1 行改动（程序核对）；pre/post sha256 入 manifest。
- 机器码核对：mutant 与源 case 的 DUT 序列除 `lui/addi` 装入的 descriptor 外完全相同。

### 4.2 运行

| 运行目录 | 内容 | 状态 |
|---|---|---|
| `results/mutation/mlir_dtype_v1_all_zero_inputs/` | 首轮，代表 case 为 `all_zero`（**无判别力**，选例缺陷） | 116 COMPILED_RUN；结果不采信，保留作记录 |
| `results/mutation/mlir_dtype_v2/` | 有判别力输入 | **116 / 116 COMPILED_RUN**，gem5 rc 0，无 trap，DUT 命中 1，owner OK |
| `results/mutation/mlir_dtype_followup_v0_INVALID_old_harness/` | 首版 follow-up，**harness 仍是旧输入** | 11 COMPILED_RUN；**作废**（`dut==oracle(new)` 全 False），保留作记录 |
| `results/mutation/mlir_dtype_followup_v1/` | 重渲染 harness 的 follow-up | **11 / 11 COMPILED_RUN**，UN=0 |

### 4.3 判定与最终分类（`data/mutant_mlir_dtype_final.jsonl`）

| 状态 | 数量 | 说明 |
|---|---:|---|
| KILLED | **56** | 45 首轮（4 个 `mcolid.ew` / `mrowid.ew` int→fp 为 amestatus.UN=1 + 哨兵输出；41 个输出不同）+ 11 follow-up（**DUT 输出 == mutant dtype 的 oracle**，闭环） |
| EQUIVALENT（证明） | 60 | **48 纯 32 位位搬运**（gather / shift / zip / unzip：输出是输入位的置换，与 descriptor 类型无关）**+ 4 `mcolid.ew` / `mrowid.ew` i32↔u32**（§6.26/§6.108：id 不读源操作数，只写零基索引 j/i ∈ {0,1,2,3}，两种整型下位模式相同且与输入无关）**+ 8 整数 add**（reduceadd / scatadd 的 i32↔u32：模 2^32 回卷与符号无关；Oracle 400 探针 0 可区分）。勘误 2026-12-07：原文写"52 纯位搬运 + 8 整数 add"，把 4 个 id mutant 并入了位搬运类，论证不成立（id 的输出不是输入的置换）；总数 60 不变 |
| SURVIVED | 0 | |
| STILLBORN / INCONCLUSIVE / UNRESOLVED | 0 | |
| **MLIR 层 Mutation Score** | **56 / 56 = 1.0000** | 与模型层、后端差分分开报告 |

按类型变化：i32↔u32 → EQUIVALENT 28 / KILLED 12；int↔fp → EQUIVALENT 32 / KILLED 44。

### 4.4 定向反例搜索（`data/mutant_mlir_dtype_followup_search.json`）

首轮不可区分的 arithmetic mutant 19 个：Oracle 在 400 探针内可区分 11 个（→ follow-up 真实运行，11/11 KILLED）；不可区分 8 个（全部 i32↔u32 的 add，真等价）。

## 5. 架构观察（非符合性判定）

- gem5 的 reduce / scatter 语义由寄存器 descriptor 字段决定：follow-up 11/11 输出精确等于 **mutant 类型**的 oracle，而机器编码不含类型位——与 Ztt 设计一致。
- `mcolid.ew` / `mrowid.ew` FP 目的 → `amestatus.UN=1`、不写结果，复现 Phase 1 矩阵的 SPEC_UNSUPPORTED。

## 6. 开发中作废 / 修复的自身错误

见 `docs/mutation_methodology.md` §12 与 `records/WORKLOG.md` 对应条目。要点：每一处都是先看到不合预期的信号（70 STILLBORN、测试集只有 Phase 4、全零"等价"、`dut≠oracle(new)`、全零"仍被杀"）再追根因；没有任何一个通过调参消失。

## 7. 文件哈希清单

`records/phase5_files.sha256`（提交前生成，覆盖本阶段全部新增文件）。
