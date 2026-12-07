# bugs/

Phase 6（失败隔离、最小化、Bug 归档）的归档目录。每条 Bug 一个文件 `bugs/R7-NNN.md`，按 `BUG_TEMPLATE.md`（已对齐任务书 v1.1 §4 Phase 6 字段列表 + §18 Phase 6 补充的根因字段）。

## 条目索引

| ID | 标题 | 状态 | 严重程度 | 失败阶段 | 根因分类 | 发现 |
|---|---|---|---|---|---|---|
| [`R7-001`](R7-001.md) | Buddy-LLVM 对象在历史链接布局下不可链接（medlow 绝对寻址 vs `0x80000000`）：3 例 Buddy 机器码未上 gem5 | **CONFIRMED** | Toolchain-limitation | link | `ORACLE_OR_TEST_HARNESS` | Phase 2（D-037）→ Phase 6 隔离复现（D-055，R7-EXP-001） |

## 规则（任务书 §4 Phase 6、§18 Phase 6 补充）

- **只有可复现且有证据的差异才能登记为 `CONFIRMED`**；尚未定位的写 `OPEN`（= suspected），不得直接宣称发现硬件 / 后端 Bug。
- 根因分类使用 §18 的 11 个字段：`DIALECT_PARSE_OR_VERIFY` / `LOWERING_OR_INTRINSIC` / `BUDDY_INSTRUCTION_SELECTION` / `RUYI_INSTRUCTION_SELECTION` / `ENCODING_OR_ASSEMBLER` / `BACKEND_DIFFERENTIAL` / `ABI_OR_LINKER` / `OWNERSHIP_OR_RUNTIME_GLUE` / `GEM5_MODEL_OR_EXECUTION` / `ORACLE_OR_TEST_HARNESS` / `SPEC_INTERPRETATION`。这些只是初始分类。
- **不得仅凭两个后端机器码不同就宣称发现 AME 指令实现 Bug**；后端差分与 mutation score、与正确性判定是三件事。
- 归档前先最小化（单条指令隔离 → 固定 seed / 原始输入 → 逐步缩减 → 保留最小失败用例 → 重复执行确认可复现）。
- 不向 GitHub 自动提交 issue；如需 issue，草稿放 `bugs/R7-NNN_issue_draft.md`，由管理员决定。
- ELF / `.o` / 工具链二进制**不入本目录**，只记路径与 sha256；证据文件留在 `results/`（隔离复现实验在 `results/phase6_isolation/`）。
- 已提交的历史 run 目录只读：任何复现 / 对照实验必须输出到全新目录（`compare_backends.py` 会重写 `*.words`，只能在副本上运行）。

## 不是 Bug、但 Phase 7 统计必须区分的事项

见 `records/06_failure_triage.md` §3（观察项：FP reduce-add 结合树、`mcolid.ew` / `mrowid.ew` FP 目的 UN=1、gem5 reduce/scatter 由 descriptor 字段决定语义、30 个 SPEC_UNSUPPORTED 格）和 §4（旧项目 `issues/buddy-mlir/` 的 4 个历史 issue 的引用说明）。

## 状态

Phase 6 结束：**1 个 CONFIRMED**（R7-001，harness 侧；无上游 Bug）；0 OPEN；0 suspected（本工作区内）；AME 指令实现 Bug：**0**。
