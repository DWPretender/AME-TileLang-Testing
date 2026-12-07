# AME_Dialect_verification_v2 — R7 指令正确性 / 边界 / 变异测试（独立工作区）

- 任务书：`/home/dw/AME_Dialect_testing/OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`
  （sha256 `65fe7ac6a99e998d7282dd4f9c3c96d11e295a947c16d25b716a03b635172e84`，1473 行）
- 历史项目（只读，不修改）：`/home/dw/AME_Dialect_testing`（非 git；全量 10525 文件哈希见 `baseline_snapshot/old_project_full.sha256`）
- 本仓库：独立本地 Git（`main`），**无远程**。远程由用户在另一台电脑创建/推送（D-019）；每个阶段结束本地提交。
- 创建：2026-12-05，Phase 0。

## 绝对规则（任务书 §2）

1. 不安装/升级/重编译/替换任何工具链；不 `conda/pip/apt/sudo`；不改 `.bashrc`、`PATH`、环境变量。
2. 不覆盖/删除/重命名历史文件；不改 `pilot/run.sh`、`run_manual_dialect_gem5_r7.sh`、`prepare.py`、`check.c`、`ztt_bridge.c` 及任何旧脚本。
3. `baseline_snapshot/` 为只读快照（`manifest.sha256` 每行第 1 列 == 第 3 列）。
4. 所有新脚本只写本工作区；工具路径显式传入，不依赖 PATH（PATH 中有一个无关的 buddy-mlir-v0.1.2 LLVM）。
5. 每个 Phase 结束：`cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` 必须 rc=0。
6. 无证据的结论写 `UNKNOWN` / `NOT_VERIFIED` / `INCONCLUSIVE` / `EVIDENCE_MISSING`，不得猜。

## 三套 Ruyi 来源（不得混为一个版本；正式基线已确认：`OFFICIAL_BASELINE_CONFIRMED`）

| 标识 | 来源 commit | 本机路径 | 角色 |
|---|---|---|---|
| RuyiAI-Stack（环境准备.md） | `4c96d4cc` | `/home/dw/AME_Dialect_env/ruyi-build/bin` | 旧 harness 汇编器；**无 xame 后端** |
| 旧 Ruyi（在用） | `OpenXiangShan/AME_llvm @ d51ccae5` | `/home/dw/AME_gem5-ztt/toolchain/install/bin` | 历史批次编译器（`boscztt` 命名） |
| **新 Ruyi XAME** | `RuyiAI-Stack/llvm-project @ 542365c9`（tarball 快照，无 git） | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin` | **正式 Ruyi 基线**（用户 2026-12-05 确认，D-020）+ 对比后端 B；**不得重建** |

## 目录（任务书 §5 + §19）

`records/`（WORKLOG、decisions、阶段记录与报告）· `baseline_snapshot/` · `docs/` · `data/` · `tests/` · `src/` · `scripts/` · `bugs/` · `results/`

## 进度

| Phase | 状态 | 记录 |
|---|---|---|
| 0 只读盘点与基线冻结 | 完成（用户已确认进入 Phase 1） | `records/00_baseline_inventory.md`、`records/00_phase_report.md` |
| 1 规范语义与 dtype 矩阵 | 完成（用户已确认进入 Phase 2） | `records/01_spec_and_dtype_review.md`、`records/01_phase_report.md`、`docs/instruction_semantics.md`、`data/*.csv` |
| 2 指令专属测试设计与覆盖点 | 完成（用户已确认进入 Phase 3）。1258 例 / 87 coverpoint 全覆盖 / 1258 在 gem5 执行 / Phase 2 时 **0 PASS（全部 INCONCLUSIVE，oracle 未建）** | `records/02_test_design.md`、`records/phase_reports/02_phase_report.md`、`docs/test_strategy.md`、`data/coverage_matrix.csv`、`data/test_case_manifest.jsonl`、`tests/phase2/`、`results/phase2_runs/r7-p2-20261207T032243Z/` |
| 3 独立参考模型与 Oracle | 完成，**停止，等待用户确认后进入 Phase 4**。独立 Oracle（纯 Python，不调用 DUT/Dialect/后端/gem5）对 **1238 合法例**做逐位比较：PASS 1238 / FAIL 0 / INCONCLUSIVE 0；20 负向例按契约判定 PASS 20（单独计数）。**真实语义差异 0**。发现 Phase 2 元数据错误 2 类（17/18 "顺序相关"标注定为单值；`same_value` zip/unzip 文字期望错误）与证据缺口 2 项。harness 判别力：5373/5373 注入变异检出 | `src/reference/`、`tests/reference/`、`docs/oracle_policy.md`、`records/03_oracle_inventory.md`、`records/03_oracle_validation.md`、`records/phase_reports/03_phase_report.md`、`data/test_case_manifest.phase3.jsonl`、`records/decisions.md` D-042…D-047 |
| 4 输入压力测试与数据类型测试 | 完成，**停止，等待用户确认后进入 Phase 5**。独立 stress 策略库（任务书 26 个策略全部实现并在 gem5 上真实执行）× 全部 76 个 SPEC_SUPPORTED (指令, dtype) 格：**2322 例**，Phase 3 Oracle **PASS 2322 / FAIL 0 / INCONCLUSIVE 0**；§18 双后端函数级机器码 2322/2322 IDENTICAL；30 个 SPEC_UNSUPPORTED 格只做有限负向、不计语义 FAIL（SPEC_UNCLEAR = 0）。FP reduce-add 非单值结合树集合 29/120（Phase 2：1/138），DUT 在全部 70 条非平凡线上表现为升序左深累加（implementation-defined，仅观察）。**语义差异 0** | `src/generators/stress_policies.py`、`src/generators/gen_stress_cases.py`、`tests/dtype/stress_v1/`、`results/phase4_runs/stress_v1/`、`data/stress_case_manifest.phase4.jsonl`、`data/datatype_support_matrix.phase4.csv`、`data/stress_policy_coverage.phase4.csv`、`data/assoc_tree_observation.phase4.json`、`records/04_stress_and_dtype_runs.md`、`records/phase_reports/04_phase_report.md`、`records/decisions.md` D-048…D-051 |
| 5 语义变异测试 | 完成，**停止，等待用户确认后进入 Phase 6**。变异对象 = 语义层副本 + mutant MLIR 副本（D-052，不改后端）。**模型层**：20 个算子类（任务书 22 个 ID 中 20 个建模，覆盖全部 20 条指令 / 10 个族；M-DTYPE-02 UNRESOLVED）；**388 个 mutant** 在 **3548 个真实 gem5 输入**上评估，实际 **20708 个 (mutant, 输入) 评估对**（非笛卡尔积：每个 mutant 只在其指令 × dtype 匹配且通过 legality 的输入上评估；3548 = Phase 2 的 1238 合法例主动排除 12 个 zip/unzip round-trip + Phase 4 的 2322，"往返恒等"不在 Mutation Score 证明范围内）→ **KILLED 388 / SURVIVED 0**，Mutation Score **1.0000**；非等价性 witness 388/388（反向验证 0 误报）；最小反例非零字 16–44 → 0–2。**MLIR 层 M-DTYPE-01**（真实后端 + gem5）：116 mutant，KILLED 56 / EQUIVALENT 60（有证明：48 纯位搬运 + 4 `mcolid.ew` / `mrowid.ew` i32↔u32 + 8 整数 add）/ SURVIVED 0，Mutation Score **1.0000**（与模型层、后端差分分开报告）；11 个 follow-up 的 DUT 输出精确等于 mutant dtype 的 oracle（闭环）。**测试集漏洞：0** | `src/mutation/`、`tests/mutation/`、`results/mutation/`、`data/mutant_*`、`docs/mutation_methodology.md`、`records/05_mutation_testing.md`、`records/phase_reports/05_phase_report.md`、`records/decisions.md` D-052…D-054 |
| 6–7 | 未开始（每阶段后停止等待确认） | — |
