# Phase 5 阶段报告 — 语义变异测试

> 任务书 v1.1 Phase 5（ln 557–673）+ §18 Phase 5 补充（ln 1328–1335）+ §9 第 6 项。工作区 `/home/dw/AME_Dialect_verification_v2`。
> 详细运行记录：`records/05_mutation_testing.md`。方法论：`docs/mutation_methodology.md`。决策：D-052、D-053。

## 1. 完成事项

1. **算子目录** `src/mutation/operators/catalog.py`：任务书 §5.2 的 22 个 ID 逐一处理——**20 个建模**（唯一 ID、定义、适用指令、预期影响、legality 谓词、示例，结构自检通过），覆盖**全部 20 条指令、10 个指令族**（§9 第 6 项要求至少四类）。2 个如实记录不建模：M-DTYPE-01 转 MLIR 层、M-DTYPE-02 为 UNRESOLVED（R7 无合法"其它精度"可构造）。
2. **mutant DUT 模型** `src/mutation/operators/mutant_model.py`（D-052）：语义层副本，每个算子走**显式错误的计算路径**，原语 import 自 Phase 3 已验证模型（不复制、不修改）。mutant 不是"oracle 输出 + 篡改"。
3. **非等价性门** `src/mutation/operators/witness.py`：每个 (算子 × 指令 × dtype) 三元组搜索构造性 witness。**388 / 388 HAS_WITNESS，0 UNRESOLVED**；反向验证 null mutant → 0 witness。§8 停止条件"无法证明有效、非等价"未触发。
4. **模型层 campaign** `src/mutation/run_campaign.py`：**388 mutant** 在 **3548 个真实 gem5 输入**（Phase 2：1226，Phase 4：2322；A 全部 PASS）上评估。**不是完整笛卡尔积**：每个 mutant 只在其指令 × dtype 匹配、且通过算子 legality 谓词的输入上评估，实际 (mutant, 输入) 评估对 **20708**（见 §5 与 `records/05_mutation_testing.md` §3.1 的逐算子对数）。三方对照 A/B/C（B 复用 Phase 3 Oracle 的同一组函数）。
5. **MLIR 层 M-DTYPE-01**（真实后端 + gem5）：116 个 mutant MLIR 副本（只改 `ame.msettyp` 的 data descriptor 立即数），Phase 2 runner 原样运行，116/116 COMPILED_RUN、DUT 可达；定向反例搜索 + 11 个 follow-up 真实运行闭环。
6. **单指令隔离 + 最小化**（§5.5 第 7 条）：20 个算子类的最小反例，非零字数 16–44 → 0–2。
7. **STILLBORN / EQUIVALENT 单独审计**（§5.5 第 8 条）：模型层 0 / 0；MLIR 层 60 个 EQUIVALENT 全部有证明（48 纯位搬运 + 4 `mcolid.ew` / `mrowid.ew` i32↔u32 + 8 整数 add；论证见 `docs/mutation_methodology.md` §9）。
8. 文档：`docs/mutation_methodology.md`、`records/05_mutation_testing.md`、`data/mutant_*`（manifest / witnesses / 最小反例 / MLIR 各阶段结果）。

## 2. 核心结论

- **模型层：388 mutant，KILLED 388 / SURVIVED 0 / STILLBORN 0 / EQUIVALENT 0 / INCONCLUSIVE 0 / UNRESOLVED 0。Mutation Score = 388 / 388 = 1.0000。** 现有测试集对 20 类语义错误全部敏感。
- **MLIR 层 M-DTYPE-01：116 mutant，KILLED 56 / SURVIVED 0 / EQUIVALENT 60（证明）/ STILLBORN 0。Mutation Score = 56 / 56 = 1.0000。** 与模型层分数、后端差分**分开报告**。
- **对满分的审计**：只有 58/388 个 mutant 在每个输入上都被杀，其余 330 个在部分输入上 INDISTINGUISHED（4297 对，来源经程序分类：转置对称源、单值线、A==B、identity 索引、shift 越界、常数源）——判定有判别力，不是无条件 FAIL。EXACT_DIVERGENCE_ONLY = 0。
- **MLIR 层闭环**：11 个 follow-up mutant 在 gem5 上的输出**精确等于 mutant dtype 的 oracle** 且 ≠ 原类型 oracle——故障确实被注入并生效，被测试集识别。
- **架构观察**（非符合性判定）：gem5 的 reduce / scatter 语义由寄存器 descriptor 字段决定（机器编码不含类型位）；`mcolid.ew` / `mrowid.ew` 的 FP 目的被硬件以 `amestatus.UN=1` 拒绝，复现 Phase 1 矩阵的 SPEC_UNSUPPORTED。

## 3. 未完成事项 / 证据缺口

- **M-DTYPE-02**（累加精度降级）UNRESOLVED：不入任何分母。R7 唯一的算术（FP reduce-add / scatadd）精度固定为 Md[md]，只有结合树形 implementation-defined（Ztt §6.100），不存在可构造的"其它精度"。
- **真实后端 fault 注入**未做（§5.1 要求单独方案 + 用户批准）。本轮 MLIR 层 mutant 是"MLIR 副本"路径，不是后端补丁。
- **12 个 zip/unzip round-trip 用例被主动排除，"往返恒等"不属于 Mutation Score 的证明范围。** 详见下方专段。
- 模型层 mutant 证明的是测试集对**语义错误类**的敏感性，不是对任意硬件 bug（时序 / 总线 / 寄存器文件）的敏感性。
- 4 个 `amestatus.UN` KILLED 依赖 Phase 2 runner 记录 `AMESTATUS=` 行；若 runner 输出契约改变需重验。

### 3.1 被主动排除的 12 个 zip/unzip round-trip 用例

**是哪 12 个**：`R7-m{col,row}{zip,unzip}_ew-{i32,u32,f32}.{rt_uz,rt_zu}`——4 条指令 × 3 dtype = 12 个。每个探针执行**两条**指令（`unzip` 后紧跟 `zip`，或反之），验证 `zip(unzip(A,B)) == (A,B)` 逐位还原。它们是 Phase 2 的合法用例，Phase 3 Oracle 判定全部 PASS（EXACT_BITWISE / +FP_SPECIAL）。`case.json` 中以 `chain` 字段标记（`["mcolzip.ew"]` 等）；Phase 3 manifest 行本身的 `chain` 为 None，链信息在 case 文件里。

**排除原因**：Phase 5 的 mutant 模型是**单指令**的——一个 mutant 把一条指令的正确原语换成错误原语（D-052）。对两条指令的链注入 mutant 有两种定义，本轮都没有采用：

- 只变异第一条指令、第二条保持正确：mutant 的输出是"错误原语的结果再过一次正确的逆操作"。它的非等价性**无法用现有 witness 门证明**——门是对单指令 (mutant 输出 vs Oracle 输出) 搜索反例的，链上没有对应的单指令 Oracle 契约；某些单指令错误在链上是否被逆操作抵消，本轮没有分析，也不作断言。
- 两条都变异：没有对应的 fault model（§5.2 的算子都是单指令语义错误）。

因此这 12 例不进入 3548 的测试集（1238 − 12 = 1226）。排除由 `run_campaign.load_cases()` 执行（读 `case.json` 的 `chain` 字段），非等价性门与 campaign 都不使用它们。

**该属性不属于当前 Mutation Score 的证明范围——明确声明**：

- 1.0000 的分数**不**证明"测试集能发现 zip/unzip 往返恒等性的破坏"。
- zip/unzip 的**单指令**用例（非 chain）**已**进入测试集：304 个输入（Phase 2: 104，Phase 4: 200），覆盖 4 指令 × 3 dtype。作用于 zip/unzip 的 6 个算子（M-AXIS-01、M-ZIP-01/02/03、M-STORE-01/02，共 60 个 mutant）在这些输入上全部 KILLED。所以"zip/unzip 族的单指令语义没有测试集漏洞"这个结论成立，但它的依据是单指令用例，**不是**往返用例。
- 往返用例是 Phase 2/3 中 zip/unzip "互逆"性质的**唯一**直接证据。若后续需要把"链式语义错误"纳入变异范围，需要单独定义 fault model 与 witness 门，本轮未做。
- MLIR 层 M-DTYPE-01 的 58 个源 case 中不含 round-trip 用例（已核对），所以 MLIR 层分数同样不覆盖该属性。

## 4. 新增 / 修改文件

| 文件 | 性质 |
|---|---|
| `src/mutation/operators/catalog.py`、`mutant_model.py`、`witness.py` | 新增 |
| `src/mutation/run_campaign.py`、`common.py`、`minimise_kills.py` | 新增 |
| `src/mutation/gen_mlir_dtype_mutants.py`、`judge_mlir_dtype.py`、`search_dtype_counterexample.py`、`judge_mlir_dtype_followup.py`、`finalize_mlir_dtype.py` | 新增 |
| `tests/mutation/mlir_dtype/`（116 case）、`tests/mutation/mlir_dtype_followup/`（11 case） | 新增 |
| `results/mutation/mlir_dtype_v2/`、`mlir_dtype_followup_v1/` | 新增（有效运行） |
| `results/mutation/mlir_dtype_v1_all_zero_inputs/`、`mlir_dtype_followup_v0_INVALID_old_harness/` | 新增（**作废运行**，保留作记录，记录中明确标注） |
| `data/mutant_witnesses.json`、`mutant_manifest.jsonl`、`mutant_summary.json`、`mutant_minimal_counterexamples.json` | 新增 |
| `data/mutant_mlir_dtype_{manifest,results,followup_search,followup_results,final}.json[l]`、`*_summary.json` | 新增 |
| `docs/mutation_methodology.md`、`records/05_mutation_testing.md` | 新增 |
| `records/WORKLOG.md`、`records/decisions.md` | 纯追加（D-052、D-053） |
| `README.md` | Phase 5 行 |
| `records/phase5_files.sha256` | 本阶段文件哈希清单 |
| Phase 3 模型、Phase 4 策略库、Phase 2 runner / 生成器、全部历史 MLIR / JSON / 结果目录 | **零修改**（只读 import） |

## 5. 测试数量及状态

| 维度 | 数量 |
|---|---:|
| **真实测试输入**（A = PASS 的 gem5 用例） | **3548**（Phase 2：1226 / Phase 4：2322；Phase 2 的 1238 合法例减去 12 个 round-trip，见 §3.1） |
| **模型层 mutant** | **388**（20 算子类 × 20 指令 × dtype） |
| **(mutant, 输入) 评估对** | **20708** |
| ↳ 若为完整笛卡尔积会是 | 388 × 3548 = 1 376 624——**不是**本轮的评估方式 |
| ↳ 每个 mutant 的评估输入数 | = 其指令 × dtype 匹配且通过算子 legality 的输入数；逐 mutant 核对，0 个 mutant 评估数不符、0 个空跑 |
| ↳ 评估对数最多的 mutant | M-STORE-02（适用于全部 20 条指令）：每个 3548 |
| ↳ 评估对数最少的 mutant | M-ZIP-02 / M-ZIP-03（仅 2 条 zip/unzip 指令）：每个 152 |
| 模型层 KILLED / SURVIVED / STILLBORN / EQUIVALENT / INCONCLUSIVE / UNRESOLVED | 388 / 0 / 0 / 0 / 0 / 0 |
| 模型层 Mutation Score | **1.0000** |
| 评估对的三方对照：SPEC_VIOLATION / INDISTINGUISHED / EXACT_DIVERGENCE_ONLY | 16411 / 4297 / 0（和 = 20708） |
| 每个输入上都 killed 的 mutant | 58 / 388 |
| MLIR 层 mutant（M-DTYPE-01） | 116（+11 follow-up 真实运行） |
| MLIR 层 KILLED / SURVIVED / EQUIVALENT（证明）/ STILLBORN | 56 / 0 / 60 / 0 |
| ↳ EQUIVALENT 60 的构成 | 48 纯位搬运（gather / shift / zip / unzip）+ 4 `mcolid.ew` / `mrowid.ew` i32↔u32 + 8 整数 add |
| MLIR 层 Mutation Score | **1.0000**（分开报告） |
| MLIR 层 gem5 可达 / amestatus.UN | 127 / 127；4（`mcolid.ew` / `mrowid.ew` int→fp） |
| 非等价性 witness | 388 / 388（反向验证 0 误报） |
| 最小反例（非零字数） | 20 条，16–44 → 0–2 |

## 6. 失败与 inconclusive

- SURVIVED 0、INCONCLUSIVE 0、STILLBORN 0。
- UNRESOLVED：M-DTYPE-02（1 个算子，模型层无合法构造）。
- 作废运行 2 次（`all_zero` 代表 case 无判别力；follow-up 首版 harness 仍是旧输入）——均在采信前被信号拦截，目录保留并在记录中标注。

## 7. 对旧文件的哈希复核

见提交前检查（本报告提交时执行）：旧项目 10525 文件 `sha256sum -c` rc=0；环境快照 rc=0；Phase 1 `results/phase1_dtype_probe` 对 `bff2e4c` 零差异；Phase 2 / 3 / 4 的 manifest 与 run 目录零差异；`data/datatype_support_matrix.csv` 零差异。

## 8. 下一阶段进入条件

- **停止，等待用户确认后再进入 Phase 6**（不自动进入）。
- 用户需知悉：(a) 两层 Mutation Score 均为 1.0000，但含义是"测试集对本目录的 20 类语义错误 + descriptor 错误敏感"，不是对任意硬件 bug 的保证；(b) M-DTYPE-02 仍 UNRESOLVED；(c) 真实后端 fault 注入未做，若需要请单独批准方案。
