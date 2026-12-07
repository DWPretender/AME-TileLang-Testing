# bugs/

Phase 6（失败隔离、最小化、Bug 归档）的归档目录。每条 Bug 一个文件 `bugs/R7-NNN.md`，按 `BUG_TEMPLATE.md`（已对齐任务书 v1.1 §4 Phase 6 字段列表 + §18 Phase 6 补充的根因字段）。

## 条目索引

| ID | 标题 | 状态 | 严重程度 | 失败阶段 | 根因分类 | 发现 |
|---|---|---|---|---|---|---|
| [`R7-001`](R7-001.md) | Buddy-LLVM 对象在历史链接布局下不可链接（medlow 绝对寻址 vs `0x80000000`）：3 例 Buddy 机器码未上 gem5 | **VERIFIED**（Phase 6 CONFIRMED → FIXED → VERIFIED） | Toolchain-limitation | link | `ORACLE_OR_TEST_HARNESS` | Phase 2（D-037）→ Phase 6 隔离复现（D-055，R7-EXP-001）→ 修复 + 重跑（R7-EXP-002） |
| [`R7-002`](R7-002.md) | OBS-1：gem5 上 FP `mreduceadd` 的结合树为左深树——规范允许的实现选择，非缺陷 | **INVALIDATED**（“是缺陷”的假设被规范原文推翻；观察本身成立） | 无 | 无失败 | `SPEC_INTERPRETATION` | Phase 4 观察 → Phase 6 登记（用户决定“都执行”第 3 项） |
| [`R7-003`](R7-003.md) | `buddy-translate` 对非 4×4 `riscv.ztt.matrix` 类型 SIGSEGV（139），无诊断 | **CONFIRMED**（本工作区复现，编译期） | Crash | translate | `LOWERING_OR_INTRINSIC` | 旧项目 negative-dialect 测试 → 本工作区复现（“都执行”第 2 项） |
| [`R7-004`](R7-004.md) | `buddy-llc` 对 8×8 矩阵在 ISel 阶段 SIGABRT（134），而非诊断 | **CONFIRMED**（本工作区复现，编译期） | Crash | llc | `BUDDY_INSTRUCTION_SELECTION` | 同上 |
| [`R7-005`](R7-005.md) | 矩阵元素类型未校验：`i64` 矩阵 / 混合 `i32`/`i64` 操作数静默编译为 `i32` | **CONFIRMED**（本工作区复现，编译期；运行时声称未验证） | Silent-miscompile | verify | `DIALECT_PARSE_OR_VERIFY` | 同上 |
| [`R7-006`](R7-006.md) | 未类型化寄存器加载 / 零 `msettyp` descriptor 被接受，静默编译 | **CONFIRMED**（本工作区复现，编译期；运行时声称未验证） | Silent-miscompile | verify | `DIALECT_PARSE_OR_VERIFY` | 同上 |

**归属说明**：R7-001 是本工作区的 harness 问题（已修复）；R7-002 不是缺陷；R7-003 … R7-006 是 **Buddy-MLIR 上游**的编译器问题（不是 AME 指令实现 Bug，不是 Ruyi 问题，不影响 R7 的 1258 例结论），其 issue 草稿在旧项目 `/home/dw/AME_Dialect_testing/issues/buddy-mlir/`，**是否提交由管理员决定**。

## 规则（任务书 §4 Phase 6、§18 Phase 6 补充）

- **只有可复现且有证据的差异才能登记为 `CONFIRMED`**；尚未定位的写 `OPEN`（= suspected），不得直接宣称发现硬件 / 后端 Bug。
- 根因分类使用 §18 的 11 个字段：`DIALECT_PARSE_OR_VERIFY` / `LOWERING_OR_INTRINSIC` / `BUDDY_INSTRUCTION_SELECTION` / `RUYI_INSTRUCTION_SELECTION` / `ENCODING_OR_ASSEMBLER` / `BACKEND_DIFFERENTIAL` / `ABI_OR_LINKER` / `OWNERSHIP_OR_RUNTIME_GLUE` / `GEM5_MODEL_OR_EXECUTION` / `ORACLE_OR_TEST_HARNESS` / `SPEC_INTERPRETATION`。这些只是初始分类。
- **不得仅凭两个后端机器码不同就宣称发现 AME 指令实现 Bug**；后端差分与 mutation score、与正确性判定是三件事。
- 归档前先最小化（单条指令隔离 → 固定 seed / 原始输入 → 逐步缩减 → 保留最小失败用例 → 重复执行确认可复现）。
- 不向 GitHub 自动提交 issue；如需 issue，草稿放 `bugs/R7-NNN_issue_draft.md`，由管理员决定。
- ELF / `.o` / 工具链二进制**不入本目录**，只记路径与 sha256；证据文件留在 `results/`（隔离复现实验在 `results/phase6_isolation/`，历史 issue 复现在 `results/phase6_repro/`，修复后重跑在 `results/phase2_runs/r7-p2-cm-medium-*/`）。
- 已提交的历史 run 目录只读：任何复现 / 对照实验必须输出到全新目录（`compare_backends.py` 会重写 `*.words`，只能在副本上运行）。

## 不是 Bug、但 Phase 7 统计必须区分的事项

见 `records/06_failure_triage.md` §3（观察项：FP reduce-add 结合树、`mcolid.ew` / `mrowid.ew` FP 目的 UN=1、gem5 reduce/scatter 由 descriptor 字段决定语义、30 个 SPEC_UNSUPPORTED 格）和 §4（旧项目 `issues/buddy-mlir/` 的 4 个历史 issue）。OBS-1 已按用户决定登记为 [`R7-002`](R7-002.md)（INVALIDATED，非缺陷）；4 个历史 issue 已在本工作区复现并登记为 R7-003 … R7-006。

## 状态

Phase 6 结束时（用户决定“都执行”之前）：**1 个 CONFIRMED**（R7-001，harness 侧）；0 OPEN；历史引用 4 个 OPEN（suspected）。

用户决定“都执行”执行完毕后（2026-12-07）：

| 状态 | 条目 | 数 |
|---|---|---|
| VERIFIED | R7-001（harness 修复 + 3 例 gem5 重跑 + 1258 例编译扫描） | 1 |
| CONFIRMED | R7-003、R7-004、R7-005、R7-006（Buddy-MLIR 上游，编译期行为） | 4 |
| INVALIDATED | R7-002（OBS-1，非缺陷） | 1 |
| OPEN / suspected | 无 | 0 |

**本工作区 harness 缺陷：1（已修复并验证）。AME 指令实现 Bug：0。Buddy-MLIR 上游编译器问题：4（已复现，未修复，不影响 R7 结论）。**
