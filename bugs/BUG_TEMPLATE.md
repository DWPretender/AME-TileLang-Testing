# BNNN — <一句话标题>

| 字段 | 值 |
|---|---|
| 状态 | OPEN / CONFIRMED / NOT_REPRODUCIBLE / FIXED_UPSTREAM / WONTFIX / DUPLICATE |
| 严重性 | Crash / Wrong-result / Silent-miscompile / Diagnostic-quality / Doc |
| 根因分类 | DIALECT_VERIFIER / LOWERING / LLVM_IR / BUDDY_BACKEND / RUYI_BACKEND / ASSEMBLER / GEM5_MODEL / ORACLE / TEST_HARNESS / UNKNOWN |
| 发现阶段 / run_id | Phase N / `<run_id>` |
| 首次发现时间 | YYYY-MM-DD HH:MM |

## 环境

- Buddy-MLIR：版本、二进制路径、sha256
- Ruyi LLVM：来源 commit、路径、sha256（新 Ruyi / 旧 Ruyi 注明哪一个）
- gem5：版本、`--build-info`、`ame_config.py` sha256
- 参数：`-march` / `-mabi` / `-mattr` / `-target-feature` / profile / `-O` / gem5 参数

## 复现

1. 最小输入（文件名 + sha256；正文若短则直接贴）
2. 精确命令（可复制）
3. 期望（规范原文 + 位置，或独立 oracle 输出）
4. 实际（完整报错/错误输出；gem5 退出码）

## 证据

- 关键中间产物：MLIR → lowered MLIR → LLVM IR → 机器码/反汇编 → gem5 轨迹（只贴必要行，文件存本目录）
- 最小化过程：原始用例 → 每步删减 → 最小复现

## 分析

- 哪一层出错、依据是什么；哪些是推测（标 `UNKNOWN`）
- 是否双后端都复现；是否与 profile/shape 相关

## 影响与建议

- 影响范围（哪些指令/dtype/路径）
- 建议（给上游的修复方向或给测试的规避方式）；issue 草稿链接 `issue_draft.md`
