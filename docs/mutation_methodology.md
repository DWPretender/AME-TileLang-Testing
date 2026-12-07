# 变异测试方法论（Phase 5）

> 任务书 v1.1 §5（ln 557–673）、§18 Phase 5 补充（ln 1328–1335）、§9 第 6 项。工作区 `/home/dw/AME_Dialect_verification_v2`。
> 决策：D-052（变异对象）、D-053（M-DTYPE-01 分类规则）。运行记录：`records/05_mutation_testing.md`。

## 1. 变异测试要回答的问题

Phase 2–4 的 **3548 个真实 gem5 输入**（Phase 2：1226，Phase 4：2322；全部基线 Oracle PASS）构成了"现有测试集"。Phase 5 不问"DUT 是否正确"（Phase 3/4 已答），而问：**如果 DUT 的语义是错的，现有测试集能不能发现？**

三个计数必须区分：**输入 3548 个、mutant 388 个、(mutant, 输入) 评估对 20708 个**。评估不是完整笛卡尔积——每个 mutant 只在其指令 × dtype 匹配、且通过算子 legality 的输入上评估（对 f16 的 reduce mutant 用 i32 的 gather 输入去测没有定义）。

做法：构造**已知错误**的语义变体（mutant），用现有测试集的全部输入去跑，看 mutant 是否被独立 Oracle 识别（KILLED）。一个 SURVIVED 的 mutant = 一个现有测试集无法识别的错误语义 = 测试集的漏洞。

## 2. 变异对象（D-052）：语义层副本，不是后端

§5.1 第一轮**禁止**修改 Buddy / LLVM / gem5 / TableGen / ODS / lowering / 历史 MLIR / 历史 reference model。对真实后端注入 fault 需要单独方案 + 用户批准。因此本轮分两层：

| 层 | 对象 | 数量 | 执行方式 |
|---|---|---|---|
| **模型层** | `src/mutation/operators/mutant_model.py`——与参考模型同构、但每个算子走**显式错误的计算路径** | 388 mutant（20 算子类 × 指令 × dtype） | 纯 Python；每个 mutant 在其指令 × dtype 匹配且通过 legality 的真实输入上求值（**非笛卡尔积**，见 §6） |
| **MLIR 层** | `tests/mutation/mlir_dtype/`——已执行 Phase 2 case 的 **MLIR 副本**，只改 `ame.msettyp` 的 data descriptor 立即数 | 116 mutant（M-DTYPE-01） | **真实后端 + gem5**（Phase 2 runner 原样使用） |

**mutant 不是"oracle 输出 + 篡改"。** 每个模型层算子调用 Phase 3 模型的已验证原语（import，不复制、不修改），但走错误的路径：M-AXIS-01 把 `mcolgather.ew` 的操作数送进 `gather_row`；M-RED-03 折叠 `vals[1:]`；M-SCAT-03 在重复索引上丢弃后续贡献。错误的计算产生**它自己的真实输出**，再像 gem5 DUT 的输出一样被 Oracle 判定。

## 3. 算子目录（§5.2）

`src/mutation/operators/catalog.py`：任务书 22 个 ID 逐一处理——**20 个建模**（每个有唯一 ID、定义、适用指令、预期影响、legality 谓词、示例；`check_catalog()` 结构自检），**2 个如实记录为模型层不适用**：

| ID | 处理 |
|---|---|
| M-DTYPE-01（descriptor 错误） | 模型层无对应物 → **MLIR 层单独实现**（§5.1 允许的 "mutant MLIR 副本"），真实后端 + gem5 |
| M-DTYPE-02（累加精度降级） | **UNRESOLVED**：R7 唯一的算术是 FP reduce-add / scatadd，其精度固定为 Md[md]（Ztt §6.100），只有结合树形 implementation-defined；不存在合法的"其它精度"可构造 |
| M-RED-04（错误初值）| 适用范围收窄为 max/min：add 用首元素初始化，"改初值为 0 并折叠全部 4 个"与原语义**等价**（模 2^32 / 精确集合），不能进分母——在目录 definition 中写明 |

"先实现小而可靠的变异算子，不要追求变异数量"：20 个类覆盖**全部 20 条指令、10 个指令族**（gather / id / shift / zip / unzip / reduceadd / reducemax / reducemin / scatadd / scatmax，每族 2–8 个算子类），远超 §9 第 6 项的"至少四类"。

## 4. 每个 mutant 的五项检查（§5.2）

1. **diff 审查**：模型层——算子定义即 diff（错误路径 vs 原语，代码可读）；MLIR 层——每个 mutant 一个 `mutant.diff`，恰好只改 1 行 descriptor 立即数（程序核对：max changed lines = 2 即一删一增）。
2. **parse/verify**：模型层——`check_impl()` 算子集 == 目录集；MLIR 层——`buddy-opt` / `buddy-translate` / `llc` / 汇编 / 链接全部 rc 0。
3. **合法性**：legality 谓词（如 M-SHIFT-01 要求 `shift_offset != 0`）；只用 legality=LEGAL 且基线 PASS 的输入。
4. **可达性**：MLIR 层——gem5 trace 中 DUT PC 命中 1 次，与静态反汇编一致。
5. **非等价性论证**：**构造性 witness**（下节）。

## 5. 非等价性门（witness）

`src/mutation/operators/witness.py` → `data/mutant_witnesses.json`。对每个 (算子 × 指令 × SPEC_SUPPORTED dtype) 三元组，用定向探针（ramp / identity 索引 / 转置 identity / 26 个 Phase 4 策略 / 索引策略 / 17 个 shift 标量 / 随机填充）搜索一个具体输入，使 mutant 输出违反 Oracle 契约。witness 记录 probe 序号、首个差异元素、输入 / oracle 输出 / mutant 输出的 sha256。

- **388 / 388 有 witness，0 UNRESOLVED。** §8 停止条件"变异操作无法证明是有效、非等价 fault"未触发。
- **门的反向验证**：把 Oracle 自身当作 null mutant 喂给门 → 388 个三元组 **0 个** witness。门对恒等情况不误报。
- witness 探针**不使用**真实测试集输入（否则门和分数是同一份证据）。

## 6. 三方对照与判定（§5.4）

对每个 (mutant, 输入)：

| 路径 | 内容 | 来源 |
|---|---|---|
| **A** | gem5 基线 vs 独立 Oracle | Phase 3/4 manifest，全部 PASS |
| **B** | mutant 输出 vs 独立 Oracle | **复用 Phase 3 Oracle 的同一组函数**（`compare_exact` / `compare_assoc_set`），不存在第二套标准 |
| **C** | 基线输出 vs mutant 输出，逐 32 位字（NaN 以原始模式比较） | 本阶段 |

三方组合 → `SPEC_VIOLATION`（B=FAIL）/ `EXACT_DIVERGENCE_ONLY`（B=PASS 但 C 不同）/ `INDISTINGUISHED`（B=PASS 且 C 相同）/ `INCONCLUSIVE`。

## 7. 状态与分数（§5.3）

| 状态 | 含义 | 本轮 |
|---|---|---|
| KILLED | 存在合法输入使 A=PASS 且 B=FAIL | 模型层 388，MLIR 层 56 |
| SURVIVED | 有效、可执行、跑完全部测试集、从未 B=FAIL | **0** |
| EQUIVALENT | 证明等价（不入分母） | 模型层：M-RED-04/add（未实现）；MLIR 层 60（证明见 §9） |
| STILLBORN | 不能构造 / 不能编译 | 0 |
| INCONCLUSIVE | 只有不确定判定 | 0 |
| UNRESOLVED | 无法判定 / 无 witness | M-DTYPE-02（模型层） |

**Mutation Score = KILLED / (KILLED + SURVIVED)**，两层**分开报告**，且与后端差分（§18）严格分开：
- 模型层：388 / 388 = **1.0000**
- MLIR 层（M-DTYPE-01）：56 / 56 = **1.0000**

`SAME_LENGTH_DIFFERENT` / `DIFFERENT_LENGTH`（后端差分的术语）不是 KILLED 的依据；本阶段没有任何 KILLED 来自后端对比。

## 8. 对"满分"的审计

100% 不直接采信。以下事实表明判定有判别力：
- 只有 **58 / 388** 个 mutant 在**每个**合法输入上都被杀；其余 330 个在部分输入上 INDISTINGUISHED（对称源、identity 索引、常数源、scatter 的恒等写入）——判定不是无条件 FAIL。
- (mutant, 输入) 评估对共 **20708**（不是 388 × 3548 的笛卡尔积）：SPEC_VIOLATION 16411，INDISTINGUISHED 4297，EXACT_DIVERGENCE_ONLY 0。逐 mutant 核对：评估数 = 其指令 × dtype 匹配且通过 legality 的输入数，0 个不符。
- kill 方法：EXACT_BITWISE 1766 个 killing case，FP_ASSOC_SET 150 个（FP reduce-add 的集合成员判定）。
- MLIR 层：60 个 EQUIVALENT 是**证明**出来的，不是"没杀掉"；11 个 mutant 在代表输入上不可区分，但在 Oracle 搜索到的判别性输入上被真实 gem5 杀死，且 **DUT 输出精确等于 mutant dtype 的 Oracle**（闭环：故障确实注入并生效）。

## 9. MLIR 层 M-DTYPE-01 的等价证明（D-053）

| 类 | 数量 | 论证 |
|---|---|---|
| 纯数据移动（gather / shift / zip / unzip） | 48 | 输出字是输入位的置换，与 32 位 descriptor 的类型字段无关，**对所有输入**成立；真实运行逐位不变 |
| `mcolid.ew` / `mrowid.ew` 的 i32↔u32 | 4 | Ztt §6.26 / §6.108：id 指令**不读任何源操作数**，只把零基索引 j（col）或 i（row）∈ {0,1,2,3} 写入 Md[md] 的每个元素；这两个常数在 i32 与 u32 下位模式相同，输出与输入和 descriptor 均无关，**对所有输入**成立 |
| 整数加法（reduceadd / scatadd 的 i32↔u32） | 8 | 模 2^32 回卷与符号无关，对所有输入成立；Oracle 400 探针 0 可区分（搜索中有断言守卫） |
| **合计** | **60** | |

勘误 2026-12-07：本表原把 id 的 int↔int（4 个）并入"纯数据移动"一行（写作 52），论证不成立——id 的输出不是输入的置换（它不读输入）。正确的依据是上表第二行；总数 60 不变。`data/mutant_mlir_dtype_final.jsonl` 中这 4 条的 `reason` 字段仍是旧的"pure 32-bit data movement"措辞——该文件是已提交的数据产物，按规则不改写，以本表为准。

`mcolid.ew` / `mrowid.ew` 的 int→fp：**amestatus.UN = 1，输出保持哨兵**——硬件拒绝 FP 目的（Ztt §2.4.4 的 tuple discovery 机制），与 Phase 1 矩阵 "FP dst for id = SPEC_UNSUPPORTED" 一致。归 KILLED（`kill_mechanism = AMESTATUS_UN_AND_OUTPUT`）：mutant 可编译、在 gem5 上到达 DUT，被测试集（Oracle + 状态位）识别；不属于 §5.3 的任何排除类。

`mcolid.ew` / `mrowid.ew` 的 int→fp：**amestatus.UN = 1，输出保持哨兵**——硬件拒绝 FP 目的（Ztt §2.4.4 的 tuple discovery 机制），与 Phase 1 矩阵 "FP dst for id = SPEC_UNSUPPORTED" 一致。归 KILLED（`kill_mechanism = AMESTATUS_UN_AND_OUTPUT`）：mutant 可编译、在 gem5 上到达 DUT，被测试集（Oracle + 状态位）识别；不属于 §5.3 的任何排除类。

## 10. 单指令隔离与最小化（§5.5 第 7 条）

`src/mutation/minimise_kills.py` → `data/mutant_minimal_counterexamples.json`。对 20 个算子类各一个代表 mutant，从真实 killing case 出发逐字简化输入（0 → 1 → 2 → 3；只有保留 kill 的替换才被接受）。非零字数 16–44 → **0–2**。每条记录 = 一条指令 + 变异定义 + shift + 最小输入 + 首个差异字，故障语义可直接读出。

## 11. SURVIVED 的定向反例搜索

本轮 SURVIVED = 0，无对象。方法论上已就位：`search_dtype_counterexample.py` 的"Oracle 找判别性输入 → 生成真实 case → gem5 验证"流程即为该步骤的实现。本轮用于 MLIR 层首轮 EQUIVALENT_CANDIDATE 71 个中**不属于可证明等价类**的 19 个 arithmetic mutant（71 = 48 纯位搬运 + 4 id int↔int + 8 整数 add + 19 待搜索；19 = 11 Oracle 可区分 → follow-up 真实运行 11/11 KILLED + 8 不可区分，即整数 add）。

## 12. 开发中被抓出的自身错误（为什么每个数字都要审计）

1. `_idx()` 未取有效索引：Phase 4 stress case 的索引高位是可忽略垃圾位 → scatter 算子越界、index 算子语义偏离定义。修复后 witness 门与 campaign **全部重跑**。
2. `operands_of()` 缺 dst 镜像、Phase 3 manifest 的 oracle 字段在顶层——首轮 70 STILLBORN / 测试集只有 Phase 4，均未采信，先查原因。
3. MLIR 层代表 case 用了 `all_zero`：全零输入下 int/fp 结果相同，36 个 reduce mutant 假"等价"——**选例缺陷**。
4. follow-up 首版只改 `inputs.json`，而 guest 侧 `check.c` **硬编码输入** → gem5 跑的是旧输入，11 个"KILLED"无效（信号：`dut == oracle(new)` 全部为 False）。作废一次运行后用 `gen_cases.render_check_c` 重渲染。
5. 最小化首版用**原始输入的 Oracle** 判**简化输入**的输出 → 全零输入假"仍被杀"。

每一次都是先看到"不合预期"的信号、再追到根因，而不是调参让它消失。作废的运行目录保留在 `results/mutation/` 下并以 `_INVALID` / `_all_zero_inputs` 命名。

## 13. 本阶段的边界（未做、不应外推）

- 模型层 mutant 证明的是"现有测试集对这些**语义错误类**敏感"，不是对任意硬件 bug 敏感（时序、总线、寄存器文件缺陷不在模型层可表达范围内）。
- 后端差分与 mutation score 是两件事；本阶段没有用"两个后端一致"支持任何 KILLED。
- M-DTYPE-02 仍为 UNRESOLVED，不入任何分母。
- `amestatus.UN` 的 4 个 KILLED 依赖 Phase 2 runner 记录了 `AMESTATUS=` 行；若后续 runner 改变输出契约，该判定需重验。
- **12 个 zip/unzip round-trip 用例（`rt_uz` / `rt_zu`，4 指令 × 3 dtype）被主动排除**：它们每个执行两条指令，超出单指令 mutant 模型（D-052）。"往返恒等"**不在** Mutation Score 的证明范围内。zip/unzip 的单指令用例（304 个输入）已进入测试集且相关 6 个算子全部 KILLED，但往返性质本身未被变异评估；若需覆盖链式语义错误，需单独的 fault model 与 witness 门。完整论证见 `records/phase_reports/05_phase_report.md` §3.1。
