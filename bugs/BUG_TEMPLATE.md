# R7-NNN — <一句话标题>

> 模板对齐任务书 v1.1：§4 Phase 6 字段列表 + §18 Phase 6 补充（根因字段）。
> 状态机：`OPEN → CONFIRMED → FIXED → VERIFIED`；任一步可转 `INVALIDATED`（证据被推翻）。
> 只有**可复现且有证据**的差异才能写 `CONFIRMED`；尚未定位的写 `OPEN`（= 任务书的 suspected），不得直接宣称硬件/后端 Bug。

| 字段 | 值 |
|---|---|
| Bug ID | `R7-NNN` |
| 状态 | OPEN / CONFIRMED / FIXED / VERIFIED / INVALIDATED |
| 严重程度 | Crash / Wrong-result / Silent-miscompile / Diagnostic-quality / Toolchain-limitation / Doc |
| 失败阶段 | verify / lower / translate / llc / assembler / link / gem5 / runtime / oracle（Phase 6 第 4 条） |
| **根因分类**（§18） | `DIALECT_PARSE_OR_VERIFY` / `LOWERING_OR_INTRINSIC` / `BUDDY_INSTRUCTION_SELECTION` / `RUYI_INSTRUCTION_SELECTION` / `ENCODING_OR_ASSEMBLER` / `BACKEND_DIFFERENTIAL` / `ABI_OR_LINKER` / `OWNERSHIP_OR_RUNTIME_GLUE` / `GEM5_MODEL_OR_EXECUTION` / `ORACLE_OR_TEST_HARNESS` / `SPEC_INTERPRETATION` |
| 判定依据 | 规范理解 / Dialect / lowering / 后端 / 编码 / gem5 / oracle / harness（Phase 6 第 10 条） |

## 对象

- 指令和规范条目：`<instr>` — Ztt §x.y
- dtype / descriptor：`<dtype>` / `0x…`
- mutant ID（若适用）：`—`
- case ID / seed：`<case_id>` / `<seed>`
- 合法性：LEGAL / ILLEGAL(…)

## 环境（工具链版本）

- Buddy-MLIR：版本、二进制路径、sha256
- Ruyi LLVM：来源 commit、路径、sha256（新 Ruyi / 旧 Ruyi 注明哪一个）
- gem5：版本、`--build-info`、`ame_config.py` sha256（未运行则写"未运行"）
- 参数：`-march` / `-mabi` / `-mattr` / `-target-feature` / profile / `-O` / code model / gem5 参数

## 复现（最小复现输入 + 可复制命令）

1. 最小输入（文件名 + sha256；正文若短则直接贴）
2. 精确命令（可复制）
3. 预期输出（规范原文 + 位置，或独立 oracle 输出）
4. 实际输出（完整报错 / 错误输出；退出码）
5. 可复现性：重复 N/N 次；时间、目录、rc

## 证据位置

- 日志：`<path>`
- 汇编 / 目标文件 / ELF：`<path>` + sha256（ELF/`.o` 本体不入 `bugs/`，只记路径与哈希）
- 执行轨迹（若运行了 gem5）：`<path>`
- 双后端：Buddy 侧结果 / Ruyi 侧结果（分别写；**不得用"两个后端一致"替代正确性证明**）

## 最小化过程（Phase 6 第 5–8 条）

单条指令隔离 → 固定 seed 与原始输入 → 逐步缩减（矩阵元素 / 索引 / shift / descriptor）→ 最小失败用例。逐步写删减了什么、保留了什么。

## 分析

- 哪一层出错、依据是什么；哪些是推测（标 `UNKNOWN`）
- 是否双后端都复现；是否与 profile / shape / dtype 相关
- 被排除的替代解释及排除依据

## 影响与建议

- 影响范围（哪些指令 / dtype / 路径；多少 case；哪些结论因此**不成立**）
- 建议（给上游的修复方向或给测试的规避方式）；issue 草稿 `bugs/R7-NNN_issue_draft.md`（是否提交由管理员决定）

## 根因和修复证据

- 根因：一句话 + 证据引用
- 修复：未修复 / 已修复（提交哈希）/ 验证方式
