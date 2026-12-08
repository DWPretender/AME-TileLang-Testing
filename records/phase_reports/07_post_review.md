# R7 全阶段复查修订（基于已归档结果）

本文件登记对先前报告和交付物的勘误，不回写原始输入、阶段 manifest 或结果目录。历史 Phase 7 基线为 `5eeb79ec4`。本次未运行 Buddy、Ruyi、ld.lld 或 gem5；新包装器用隔离的模拟工具和只读的归档对象验证。

| Phase | 已修订／确认的事项 | 保留的证据边界 |
|---|---|---|
| 0 | 中英文终报及 Bug 记录区分本机存在的 v0.1.8、实际复验的 v0.1.9 和 Ruyi 已冻结的二进制。旧项目 `results/negative-dialect-r7.20261130-111523/05.N05/llc.log` 中的 `Program arguments` 明确使用 v0.1.8；v0.1.9 证据采用本工作区 `R7-REPRO-01`，不沿用该旧日志的版本标签。 | `records/00_phase_report.md` 记载历史 smoke 退出码、完整轨迹、反向测试和旧 Ruyi 变化例对照的缺项；tarball 的源码 commit 仍无本地 Git 证据。 |
| 1 | 确认 `results/phase1_dtype_probe/run/stages.tsv` 的 130 个编译探针成功；矩阵中的 30 个 `SPEC_UNSUPPORTED` 格是工具链接受、gem5 报 `UN=1`。这两类结果与数值 Oracle PASS 分开。 | ODS 源证据与未测形状/profile 不补记；保留原矩阵。 |
| 2 | `data/final_stats.json` 将 `result.json:stages` 的逐次退出码与 `stages.tsv` 的回退后结果分开：历史 Buddy 链接失败 3 次，实际回退运行 Ruyi ELF 3 例。 | Phase 2 runner 当时的 `COMPILED_RUN` / `UN_OBSERVED` 保留；语义 PASS 属于 Phase 3 的 Oracle。 |
| 3 | 保留 `03_phase_report.md` 已登记的口径：2,580 个声明/用例对中 2,263 PASS、4 FAIL、313 未执行。4 个 FAIL 是 Phase 2 `same_value` 文字声明，不是 Oracle 语义失败。 | 已存档的目标 PC 与输入回读不替代逐例内存 guard 检查；E4 row 方向仍未验证。 |
| 4 | §19 导出的 `data/backend_compatibility_matrix.csv` 新增 `row_scope` 和 `phase4_additive_cases`。`INDEX_SUBSET` 保留原统计但不进入该加总列。终报把 866 表述为浮点逐位比较的方法标签数。 | 不把这一数字当作实际特殊值命中数；仍只有 4×4 与单一 profile。 |
| 5 | 中英文报告区分有限输入上的不可区分与有语义论证的 `EQUIVALENT`，保留模型层 388/388 和 MLIR 层 56/56 两个分母。作废的 follow-up 不计入分数。 | M-DTYPE-02、真实后端故障注入、往返链均未补测。 |
| 6 | `bugs/R7-003.md`…`R7-006.md` 收窄到已有复现。R7-003 是 2×2 最小输入在翻译阶段段错误，具体源码原因未知；R7-004 是 shape/profile 诊断后的 ISel 致命中止；R7-005 的 Int32 descriptor 来自输入；R7-005/006 确认无诊断接受，不宣称运行时错编。R7-001 仍为已验证的 harness 修复。 | 不把归因分类当源码级定位；R7-005/006 的运行时声称、其它形状和 v0.1.8 的本轮复验均保留未验证。 |
| 7 | 四档表根据保留的 `buddy.words` / `ruyi.words` 与各函数长度将 3 个历史 `DIFF_FUNC` 分类为 `SAME_LENGTH_DIFFERENT`：合计 3,577 一致、3 同长差异，另两档为零。修正两个附表的 Phase 2 计数和四个 §19 入口，补上真实 Ruyi 回退样例的证据路径。 | 新入口只通过隔离回归验证；主语料完整 Exec 日志未留存，`.o`/ELF 仅在原机器保留，Ruyi ELF 全量验证、独立 guard 检查和分阶段时间仍不能验收。 |

## 验证方法

- 所有原始 case 和结果目录仍按既有哈希清单与 Git 历史保护；只重算统计和导出。
- 报告校验逐项匹配双语四档表及逐次链接失败栏，另有故意填错差异档、用回退结果覆盖首次失败的反向对照。
- 包装器隔离验证使用归档 ELF 对象和模拟的编译器、反汇编器、链接驱动及 gem5。覆盖单对对象只读对比、显式工具路径、链接源与目标参数、保留 `ld.lld` 符号链接名、非零状态与 stderr、目录复用和越界拒绝、ownership 记录缺失以及输入输出哈希。一切临时产物均在新建的临时工作区。
