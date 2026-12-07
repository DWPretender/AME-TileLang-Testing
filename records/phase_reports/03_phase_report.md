# Phase 3 阶段报告 — 独立参考模型与 Oracle

日期：2026-12-07（UTC）。工作区：`/home/dw/AME_Dialect_verification_v2`（git `main`，本地提交，无远程——D-019）。
任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` Phase 3（ln 469–498）、§6（822–869）、§18（1305–1313）。
配套记录：`records/03_oracle_validation.md`（完整验证报告，§一–§十逐项）、`docs/oracle_policy.md`（比较规则、解释项 E1–E10）、`records/03_oracle_inventory.md`、`records/decisions.md` D-042…D-047、`records/WORKLOG.md`。

## 1. 完成事项

| # | 项 | 结果 |
|---|---|---|
| 1 | 只读盘点任务书列出的全部输入（以仓库当前版本为准） | `records/03_oracle_inventory.md`；全部存在；未重跑 Phase 2 的 1258 例 |
| 2 | 独立 IEEE 算术核心 E5M10/E8M7/E8M23（精确有理数 RNE、denormal、±Inf、canonical qNaN、signed zero；不经 FP32 中转） | `src/reference/ame_fp.py`；`check_ame_fp.py` ALL PASS |
| 3 | 20 条指令参考模型，严格按 Ztt v0.6 Operation 原文；不调用 AME intrinsic、不读 DUT/Dialect/LLVM/Buddy/Ruyi/gem5 代码 | `src/reference/ame_model.py` |
| 4 | 模型单元测试：41 个手算黄金样例（每条指令 ≥1，期望为字面位常量并附推导） | `tests/reference/test_golden.py` 41/41 |
| 5 | 模型的独立差分：NumPy（IEEE 硬件实现）随机对照，含 5 棵结合树 | `tests/reference/check_model_vs_numpy.py` 0 不匹配 / 145 000 对 |
| 6 | `FP_ASSOC_SET`：5 棵二叉树、每节点目的精度 RNE、集合成员判定（非容差） | `compare_oracle.compare_assoc_set`；非单值例的集合用精确分数独立复算 |
| 7 | 比较 harness：1258 例 Oracle vs gem5；负向例按契约；每例字段齐全；期望输出与哈希保存 | `src/reference/compare_oracle.py`、`data/test_case_manifest.phase3.jsonl`（1258 行）、`data/oracle_comparison.phase3.csv`、`data/oracle_mismatches.phase3.json`、`results/phase3_oracle/compare_log.txt` |
| 8 | harness 判别力验证（对实际输出做内存内变异） | `tests/reference/check_harness_discrimination.py`：5373/5373 检出 |
| 9 | Phase 2 文字期望交叉核对（Oracle 逐条核对可机器核验的声明） | `tests/reference/check_prose_claims.py` |
| 10 | 比较策略文档 + 解释项 E1–E10 | `docs/oracle_policy.md` |
| 11 | 决策 D-042…D-047、WORKLOG 若干条 | append-only |
| 12 | 旧项目 / 环境 / Phase 1 / Phase 2 哈希复核 | 见 §6 |
| 13 | 新文件 SHA-256 清单 | `records/phase3_files.sha256` |

## 2. 核心结论

1. **1238 个合法用例全部获得独立 Oracle 期望输出并逐位比较：PASS 1238 / FAIL 0 / INCONCLUSIVE 0 / UNSUPPORTED 0 / NOT_RUN 0。** 20 个负向用例按 unsupported-tuple 契约判定 PASS 20（单独计数，不是输出比较）。容差：**全部为 NONE**，来源是规范使结果成为输入位模式的函数；未引入、未放宽任何容差；未修改任何期望值。
2. **真实语义差异：0。** 行/列方向、索引截断、shift 低 32 位有符号、zip/unzip 逐位搬运、整数升序折叠与模 2^32、FP max/min 的 NaN/±0 规则、FP reduce-add 的逐节点 RNE 与 "No semantic-zero term"、scatter 的升序分阶段更新、canonical qNaN 位模式（466 个 FP 算术例 0 例非 canonical）——全部与规范一致。
3. **"1258 PASS" 必须带三条限定读**（不得当作 1258 个证明）：
   - 138 个 `FP_ASSOC_SET` 中 **137 个集合为单值**（实际等价于精确比较），只有 1 个（`R7-mreduceadd_col-bf16.add_order_dep`，集合 {0, 1.0, 2.0}）真正检验了集合逻辑；DUT 输出 0 = 左深树 `(((a+b)+c)+d)`，但单点不能确定实现的树形。
   - 20 个负向 PASS 是契约检查。
   - Phase 2 **没有数值历史期望**（0/1258），`json_expected_match` 全部 `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2`；Oracle 是这些用例的第一份数值期望。
4. **harness 自身有判别力**：对全部 1238 合法例注入 5373 个有效变异（单 bit、交换不同行/列）全部检出（0 漏检；917 个恒等变异被识别并跳过）；20 负向例 × 5 种契约破坏 100/100 检出。
5. **Phase 2 元数据错误 2 类（非 DUT 缺陷，Phase 2 文件不改）**：
   - `oracle_method=FP_ASSOC_SET` 的 18 例中 17 例实为单值（标签未计算即声明）；
   - `same_value` zip/unzip ×4 的文字期望 "[inputs identical -> outputs identical]" 与规范 §6.28/6.29 矛盾（ms1/ms2 各装前/后半，A==B 时输出不等），Oracle 与 gem5 一致。
6. **证据缺口**：E4 "No semantic-zero term" 直接证据仅 3 例（col 方向），row 方向无用例；Phase 2 的 `add_order_dep` 输入在 f16/f32 与全部 row 方向不能区分结合树。

## 3. 未完成事项 / 证据缺口

- DUT 的 FP reduce-add 结合树形未确定（见上；规范本就 implementation-defined，永远不会是 FAIL）。
- 叶序是否可变（E3）无数据可判；宽集合在 1258 例中 0 次被用到。
- E4 row 方向、E5/E6 混合 dtype（md ≠ ms1）、`ms1 == md` 别名（D-032 不可经 Dialect 构造）——均无 Phase 2 数据。
- 全部 PASS 基于 Phase 2 实际运行的 ELF（Buddy 1255 / Ruyi 3），不代表硬件、不代表未运行的那个后端。
- 以上均需 Phase 4 新用例或用户授权，不在本阶段扩大范围。

## 4. 新增 / 修改文件

**新增**：`src/reference/{ame_fp.py, ame_model.py, compare_oracle.py}`；`tests/reference/{test_golden.py, check_ame_fp.py, check_model_vs_numpy.py, check_harness_discrimination.py, check_prose_claims.py}`；`docs/oracle_policy.md`；`records/03_oracle_inventory.md`；`records/03_oracle_validation.md`；`records/phase_reports/03_phase_report.md`；`data/test_case_manifest.phase3.jsonl`；`data/oracle_comparison.phase3.csv`；`data/oracle_mismatches.phase3.json`；`results/phase3_oracle/compare_log.txt`；`records/phase3_files.sha256`。

**修改（append-only）**：`records/WORKLOG.md`、`records/decisions.md`（追加 D-042…D-047）；`README.md`（进度表）。

**未修改**：Phase 0–2 的一切文件、`data/test_case_manifest.jsonl`、`tests/phase2/`、`results/phase2_runs/`、`results/phase1_dtype_probe/`、工具链、Buddy/LLVM/Clang/Ruyi/gem5 源、旧项目。

## 5. 测试数量及状态

| 测试 | 数量 | 状态 |
|---|---|---|
| `test_golden.py` | 41 | 41 passed |
| `check_ame_fp.py` | f32 add 200 000 对；f16/bf16 131 072 模式；独立编码器 10 094 / 10 451 / 10 451 | ALL PASS |
| `check_model_vs_numpy.py` | int 40 000、f32 20 000、f16 20 000、assoc-set 40 000、排列 5 000 | ALL PASS |
| `compare_oracle.py`（全量） | 1258 | PASS 1258（合法 1238 + 负向 20） |
| `check_harness_discrimination.py` | 5373 有效变异 + 100 契约破坏 | ALL DETECTED |
| `check_prose_claims.py` | 2580（声明,用例）对 | PASS 2263 / FAIL 4 / NOT_EXERCISED 313 / EXC 0（见下方口径说明；勘误 2026-12-07） |

**`check_prose_claims.py` 统计口径（勘误 2026-12-07，含对第一次勘误的更正）。** 原报告此处写"2263（声明,用例）对：PASS 2159 / NOT_EXERCISED 313 / FAIL 4"。用户指出三项相加为 2476 ≠ 2263，不自洽。复跑脚本后确认**两个数都写错了**：

- **对数是 2580，不是 2263。** 每条声明对其适用的用例集合各评估一次（一个用例可被多条声明覆盖），10 条声明的 n 之和为 2580。
- **PASS 是 2263，不是 2159。** 脚本 TOTAL 行的 n 列打印为空，2263 出现在 **PASS 列**；原报告把这个 PASS 总数误当成了"对数"。2159 无法从脚本输出复现，来源不明。
- **口径恒等式：`n = PASS + FAIL + NOT_EXERCISED + EXC`，对每条声明成立**（程序逐条核对，10/10）。NOT_EXERCISED 是 n 的一个分项（该声明对此用例不适用、未执行），不是正交计数。合计 2263 + 4 + 313 + 0 = 2580 = n 之和。

逐声明构成：

| 声明 | n | PASS | FAIL | N_EX | EXC |
|---|---:|---:|---:|---:|---:|
| reduce-add FP：全 −0 线结果为 −0 | 138 | 3 | 0 | 135 | 0 |
| chained zip/unzip 往返逐位还原 | 116 | 12 | 0 | 104 | 0 |
| ID：D[i,j] = j / i | 4 | 4 | 0 | 0 | 0 |
| gather/shift：NaN 载荷、−0/+0、subnormal 逐位复制 | 64 | 2 | 0 | 62 | 0 |
| md 被完全覆盖：输出寄存器无哨兵字 | 1238 | 1238 | 0 | 0 | 0 |
| shift：移入元素为 zero(Md[md]) | 90 | 78 | 0 | 12 | 0 |
| zip/unzip same_value，规范形式 | 4 | 4 | 0 | 0 | 0 |
| zip/unzip same_value，Phase 2 字面形式（预期 FAIL） | 4 | 0 | 4 | 0 | 0 |
| reduce：结果沿线广播 | 558 | 558 | 0 | 0 | 0 |
| scatter：ms1/ms2 保持原值 | 364 | 364 | 0 | 0 | 0 |
| **合计** | **2580** | **2263** | **4** | **313** | **0** |

- 2580 对中 313 对未执行（声明不适用），实际执行 2267 对：2263 PASS、4 FAIL、0 EXC。
- 4 个 FAIL 全部是同一个 Phase 2 文字声明错误（`same_value` 的 "outputs identical"，见 §6），是预期结果；脚本 exit 0。
- 结论不变：所有规范正确的声明在 Oracle 下成立。变的只是报告里的两个计数。

## 6. 失败与 inconclusive

- Phase 3 manifest：FAIL 0、INCONCLUSIVE 0、UNSUPPORTED 0、NOT_RUN 0。
- 开发过程中发现并修复的自身缺陷（全部记录于 WORKLOG，均未通过修改期望迁就模型）：模型 1 bug（reduce 助记符解析）；harness 1 bug（gather/id 负向例的 md 检查恒真）+ 1 个静默空匹配；黄金样例 17 处手算期望错误（逐条按输入重推导，争议处用独立 plain-int/NumPy 复算）；prose 核对脚本 3 处脚本错误。
- 文档章节号错误：首版报告中 zip/unzip、reducemax/min、id 的 Ztt 章节号写错，已按规范目录（ln 99–105、185–189）逐一更正；`ame_model.SPEC_SECTION` 一直正确。

## 7. 对旧文件的哈希复核

| 检查 | 命令 | 结果 |
|---|---|---|
| 旧项目 10 525 文件 | `cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` | rc = 0 |
| 环境快照 | `sha256sum -c records/environment_snapshot.sha256 --quiet` | rc = 0 |
| Phase 1 探针 | `git diff bff2e4c -- results/phase1_dtype_probe \| wc -c` | 0 字节 |
| Phase 2 manifest / cases / run dir / generators / runner | `git status --porcelain -- <paths>` | 0 行 |
| `data/test_case_manifest.jsonl` 行数 | `wc -l` | 1258（未改） |

## 8. 下一阶段进入条件

- Phase 3 gate：独立参考模型已建、已单元测试、已成文；每个合法用例有 Oracle 期望与哈希；0 FAIL / 0 INCONCLUSIVE；容差来源成文；解释项无静默假设 → **满足**。
- 已声明的弱点供 Phase 4 处理：顺序相关输入不足（M1）、E4 row 方向缺口（M4）、DUT 树形未定（§3）。
- **按用户指示，Phase 3 完成后停止，等待确认，不自动进入 Phase 4。**
