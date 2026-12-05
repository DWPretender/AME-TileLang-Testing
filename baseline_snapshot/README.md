# baseline_snapshot — 历史文件只读快照

来源：`/home/dw/AME_Dialect_testing`（历史项目，只读基线）。
创建：2026-12-05，Phase 0。

## 规则

- 本目录所有文件**只读**（`a-w`）。如需修改，另存为新文件到工作区其他目录，并在
  `records/decisions.md` 写明 parent file 和变更原因。
- `manifest.sha256`：四列 `sha256_after_copy  snapshot_path  sha256_original  original_path`，
  每行第 1 列必须等于第 3 列（创建时已验证 233/233）。
- `old_project_full.sha256`：历史项目**全部** 10525 个文件的 SHA-256（路径相对 `/home/dw`），
  用于每个 Phase 结束后复核旧项目未变：
  `cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet`

## 内容

| 子目录 | 内容 | 来源 |
|---|---|---|
| `scripts/` | 旧执行脚本（原样复制，**不修改**）：`run-llvm*.sh`、`backend-compare.sh`、`encode.py`、`pilot/*`、`gen_case.py` | `isa/`、`pilot/`、`ame/`、根目录 |
| `cases/base/` | 20 基础例 JSON | `isa/examples/*.json` + `isa/my_mcolunzip.json` |
| `cases/variation/` | 21 变化例 JSON | `isa/r7-variations/` |
| `handwritten_mlir/` | 20 条手写 AME Dialect MLIR + manifest | `R7_Manual_AME_Dialect_Probes/` |
| `docs/` | 规范 PDF、指令清单 xlsx、`R7_结论登记.md`（两版）、`环境准备.md`、设计表、历史报告 | `资料/`、`isa/`、`docs/`、`pilot/` |
| `probes_negative/` | 20 条负向探针（历史证据） | `Negative_AME_Dialect_Probes/` |
| `evidence_text/` | 历史结果的**文本类**证据（summary、日志、`.ll`/`.mlir`/`.dis`、对比器输出） | `isa/results/...`、`results/...` |

未复制（只记录路径和哈希于 `old_project_full.sha256`）：ELF、`.o`、gem5 `m5out/` 大文件、
`exec.log`（每个 ~1MB）、`stats.txt`。
