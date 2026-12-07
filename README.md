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
| 4–7 | 未开始（每阶段后停止等待确认） | — |
