# Phase 1 阶段报告 — 规范语义与数据类型支持矩阵

- 日期：2026-12-05（操作时间 08:03–09:1x UTC；逐条见 `records/WORKLOG.md`）
- 任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` §4 Phase 1、§18 Phase 1 补充
- 状态：**Phase 1 完成，停止，等待人工确认（B4）后进入 Phase 2。**
- 基线：正式 Ruyi = 新 Ruyi XAME @ `542365c9`（`OFFICIAL_BASELINE_CONFIRMED`，D-020）；对比后端 Buddy-MLIR v0.1.9；模型 AME-gem5（二进制哈希未变）

## 1. 完成事项

| # | 任务书要求 | 产出 | 结果 |
|---|---|---|---|
| 1 | 20 条指令逐项记录（§4 Phase 1 的 16 项） | `docs/instruction_semantics.md`、`data/instruction_manifest.csv`（20 行） | 16/16 项；Operation 公式、操作数、dtype 规则逐条对照原文；节号/印刷页/PDF 页/fulltext 行号程序化核对 20/20 |
| 2 | dtype 矩阵区分 5 个角色 | `data/datatype_support_matrix.csv`（106 行） | `matrix_element_dtype` / `index_element_dtype` / `scalar_shift_dtype` / `descriptor_encoding` / `result_dtype` 五列；i32、u32、FP16、BF16、FP32 全覆盖；另 6 行 index u32 |
| 3 | 状态词汇（§4） | 同上 `spec_support` … `gem5_runtime`、`oracle_status` | 严格使用 `SPEC_SUPPORTED/SPEC_UNSUPPORTED/UNCLEAR`、`DIALECT_ACCEPTED`、`LOWER_SUPPORTED`、`BACKEND_SUPPORTED`、`GEM5_SUPPORTED`；**未使用 `PASS`**（D-026） |
| 4 | FP16/BF16/FP32 逐指令、逐角色 7 个确认点 | `records/01_spec_and_dtype_review.md` §2.2 | 完成；"ODS 是否支持"为 `EVIDENCE_MISSING`（Buddy 源不可得）；"gem5 正确执行"仅完成接受性，数值正确性 → Phase 2/3（D-027） |
| 5 | §18 双后端拆列 | 矩阵 `buddy_backend` / `ruyi_backend` / `backend_compare` | 130/130 两后端 `BACKEND_SUPPORTED`；`.o` 代码字节 **130/130 `IDENTICAL`**（对比器自测 12/12，D-025） |
| 6 | 编译链矩阵 | `results/phase1_dtype_probe/run/`（130 探针，`stages.tsv`） | 7 阶段 rc 全 0；intrinsic 130/130；dtype 在任何阶段不被检查（F-02） |
| 7 | gem5 执行证据 | `results/phase1_dtype_probe/gem5/`（106 + 8 + 12 + 18 探针） | `ApplicationExit` ×144，0 trap；`amestatus` 与规范层**零冲突** |
| 8 | 对照与归因 | `gem5/ctrl/`（load/store only ×8 dtype）、`gem5/operand_order/`（12） | UN 全部由目标指令置位；scatter 操作数顺序行为实证 |
| 9 | 判断事项登记 | `records/decisions.md` D-021…D-028 | 含替代解释与证据；两项待用户知悉（D-021、D-023） |
| 10 | 复核记录 | `records/01_spec_and_dtype_review.md` | §4 Phase 1 逐项 + 发现 F-01…F-09 + 过程差错 |

未做（按规则）：未安装/升级/重编译任何工具；未修改任何旧文件、历史脚本、环境变量；未修改工具链以"打通"任何组合；未创建变异体；未运行 Phase 2 的 contract 测试。

## 2. 核心结论

1. **规范层与模型零冲突**：`SPEC_SUPPORTED` 70 格 ↔ `GEM5_SUPPORTED`；`SPEC_UNSUPPORTED` 30 格 ↔ `amestatus.UN=1`；反向两格均为 0。
2. **工具链对 dtype 零检查**：106 个 (指令, dtype) 组合——含 30 个规范不支持的——全部 `DIALECT_ACCEPTED`/`LOWER_SUPPORTED`/两后端 `BACKEND_SUPPORTED`/assembler rc=0。dtype 只以 `msettyp` 立即数存在。
3. **packed 判定是实现参数相关**：本机 unit=32 → FP16/BF16 为 packed；gather/shift/zip/scatter 明文不支持；reduce 受 §2.3.2 通用规则**允许**（D-021）；id 要求整数目的。
4. **F-01**：历史手写 scatter 探针的 ms1/ms2 相对规范互换（D-022）。Dialect 正确顺序 `(dst, values, indices)` 已由行为判别实证。
5. 数值正确性（FP32 全族、NaN payload、signed zero、重复索引暂存、Illegal Instruction 路径）本阶段**未**系统验证，全部列为 Phase 2 覆盖点。

## 3. 未完成事项 / 证据缺口

| # | 缺口 | 影响 | 计划 |
|---|---|---|---|
| P1-1 | Buddy `AME.td`/ODS 源本机不可得 | "ODS 是否支持"仅经验记录 | 保持 `EVIDENCE_MISSING` |
| P1-2 | FP32 数值正确性未验证；FP16/BF16 仅 reduce 有观测（18 探针，2 输入） | Phase 1 的"gem5 正确执行"仅接受性 | Phase 2/3 |
| P1-3 | zip `ms1==ms2` → Illegal Instruction、scatter 重复索引、shift 越界：规范已抄录，行为未测 | 属 contract 测试 | Phase 2 |
| P1-4 | 索引 dtype 仅 i32/u32；<32 位整数零扩展未测 | 覆盖边界 | Phase 2 视范围 |
| P1-5 | 双后端比较每 dtype 一个探针、一个优化级别；`.o` 来源不对称 | 结论限于"指令选择相同" | Phase 4 |
| — | Phase 0 遗留 G1、G2、G4、G5、G6、G9、G10 仍开；G3 对本对比器关闭 | 见 `00_phase_report.md` §3 | 各自阶段 |

## 4. 新增/修改文件（全部在新工作区；旧项目 0 修改）

- `scripts/`（7）：`gen_dtype_probe.py`、`run_dtype_probe.sh`、`build_gem5_probe.py`、`run_gem5_probe.sh`、`gen_reduce_fp_quickcheck.py`、`build_phase1_data.py`、`compare_backends.py`
- `docs/`：`instruction_semantics.md`、`SPEC_EXTRACT.md`（说明 + 哈希）；`_spec_extract/Ztt-v0.6.fulltext.txt`（只读，**不入库**，D-028）
- `data/`：`instruction_manifest.csv`、`datatype_support_matrix.csv`
- `results/phase1_dtype_probe/`：`mlir/`、`run/`、`gem5/{full,ctrl,operand_order,reduce_fp_quickcheck}/`、`gem5/full_src/`（`build_gem5_probe.py --src` 的输入快照，106 个 `.mlir` 与 `mlir/` 逐字节相同——运行时证据与编译证据同源的实物依据）、`_superseded_v1_indices_first/`（v1 原样 + README + trace 哈希 manifest）
- `records/`：`decisions.md`（追加 D-021…D-028）、`WORKLOG.md`（追加 14 条）、`01_spec_and_dtype_review.md`、`01_phase_report.md`（本文件）
- `README.md`：进度表 Phase 1 行

`.o/.elf/m5out` 不入库（`.gitignore`）：`.o`/`.ll` 哈希在 `backend_compare.json`；trace 哈希在 `m5out-trace.manifest.sha256`。

## 5. 测试数量及状态

| 类别 | 数量 | 状态 |
|---|---|---|
| 编译链探针 | 130 | 全 rc=0；`DIALECT_ACCEPTED`/`LOWER_SUPPORTED`/`BACKEND_SUPPORTED` ×130 ×2 后端；对比 `IDENTICAL` ×130 |
| gem5 接受性探针 | 106 | `GEM5_SUPPORTED` 76 / `UNSUPPORTED(UN=1)` 30；`ApplicationExit` ×106 |
| 对照（load/store only） | 8 | 全 `UN=0` |
| 操作数顺序判别 | 12 | 8 个有判别力（结论明确）；4 个 scatmax values=7 无判别力（已标注） |
| reduce FP 快查（观测） | 18 | 960/960 格一致；**不记为 PASS** |
| 变异体 | 0 | — |
| Bug | 0 | — |
| FAIL | 0 | — |
| INCONCLUSIVE | 0 | — |
| `EVIDENCE_MISSING` | 1 | P1-1（ODS 源） |

## 6. 对旧文件的哈希复核

```
cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet
→ rc=0  （09:0x 提交前；10525/10525 未变；文件数 10525 不变）
sha256sum -c AME_Dialect_verification_v2/records/environment_snapshot.sha256 --quiet
→ rc=0  （14 个工具链文件未变；gem5.opt 230da6a0… 与 ztt_arith.isa 源码核对时一致）
baseline_snapshot/manifest.sha256 四列复核 → 233/233 copied == original；0 个可写文件
提交后复核：见 WORKLOG 的提交条目
```

## 7. Git

- 本地仓库 `/home/dw/AME_Dialect_verification_v2`，分支 `main`，无远程（D-019：推送由用户另机处理）。
- Phase 1 提交 SHA 记录在 WORKLOG（提交后追加一条）。
- 提交前检查：待提交 7102 个文本文件（27 MB）；密钥扫描 0；无 PDF/xlsx/ELF/`.o`/m5out；`git diff --cached --check` 结果见 WORKLOG。
- 推送前提醒（D-017，不阻塞）：`records/`、`scripts/*.sh|py` 含本机绝对路径，推送前须由管理员决定是否脱敏。规范 PDF/xlsx（D-017）及其全文提取件（D-028）均已被 `.gitignore` 排除，不进入历史。

## 8. 待用户知悉 / 确认事项

| # | 事项 | 需要 |
|---|---|---|
| B1 | D-021：reduce × FP16/BF16 = `SPEC_SUPPORTED`（§2.3.1/§2.3.2 通用规则；条目未设限）。影响 Phase 3 oracle 是否必须为 packed reduce 建模 | 知悉或异议 |
| B2 | D-023：FP reduce-add 结合顺序为实现定义 → oracle 只在结合顺序无关的输入上做精确比较，或接受全部合规顺序的结果集合 | 知悉或异议 |
| B3 | F-01：历史 scatter 4 条的"20/20 PASS"含义收窄为"按互换语义自洽"；Phase 2 按规范顺序 `(dst, values, indices)` 重建 | 知悉 |
| B4 | D-028：规范全文提取件 `docs/_spec_extract/Ztt-v0.6.fulltext.txt` **不进 Git**（`.gitignore`；与 D-017 对 PDF 的决定同等对待），本地保留只读。若用户希望它入库（本地或私有仓库），可撤销——它尚未进入任何历史 | 知悉或异议 |
| B5 | 是否批准进入 **Phase 2**（指令专属测试设计与覆盖点） | 确认 |

## 9. 下一阶段进入条件

- B5 得到人工确认；
- 四个 Phase 1 输出文件存在且与证据一致（`instruction_semantics.md`、`instruction_manifest.csv` 20 行、`datatype_support_matrix.csv` 106 行、`01_spec_and_dtype_review.md`）；
- 旧项目哈希复核 rc=0、工具链哈希 rc=0（已满足，进入 Phase 2 前再执行一次）；
- 对比器自测 12/12（`backend_compare.json` `self_test_all_pass: true`）。
