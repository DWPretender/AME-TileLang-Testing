# Phase 0 阶段报告 — 只读盘点与基线冻结

- 日期：2026-12-05（操作时间 07:27–07:5x UTC）
- 任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（sha256 `65fe7ac6…`）
- 状态：**Phase 0 完成，停止，等待人工确认后进入 Phase 1。**
- `OFFICIAL_BASELINE_PENDING`：Ruyi 正式来源未由管理员确认。

## 1. 完成事项

| # | 任务书要求 | 产出 | 结果 |
|---|---|---|---|
| 1 | 原项目路径、Git 状态、旧文件清单（§4-1） | `records/00_baseline_inventory.md` §1 | `/home/dw/AME_Dialect_testing`，**非 git**；10525 文件 / 680 MB，全量 SHA-256 |
| 2 | 20 手写 MLIR、JSON、脚本、结果、报告定位（§4-2） | 同上 §1、§3.8 | 20 MLIR ✓；20 基础 JSON ✓；21 变化 JSON ✓；脚本全在 ✓ |
| 3 | 历史 20/20 手写 Dialect gem5 run 的目录/summary/证据（§4-3） | §3.8 | `results/manual-dialect-gem5-r7.20261127-042912/`：20 PASS、20/20 轨迹命中、20/20 ownership、20/20 ApplicationExit |
| 4 | 工具链版本与环境变量（§4-4） | `records/environment_snapshot.json` + `.sha256` | 6 组件、14 个哈希、7 个环境变量（3 个未设置） |
| 5 | 复用源文件 SHA-256（§4-5） | `baseline_snapshot/manifest.sha256` | **233 文件，233/233 复制后 == 原始** |
| 6 | 独立工作区 + `baseline_snapshot/`（§4-6） | `/home/dw/AME_Dialect_verification_v2`（独立 `git init -b main`） | 快照只读（0 可写文件） |
| 7 | 旧文件哈希未变（§4-7） | 本报告 §6 | **rc=0，10525/10525**（07:37 与 07:5x 两次） |
| 8 | §13.2 八项历史基线核对 | §3.1–3.6 | 见 §2 |
| 9 | §18 Phase 0 补充清单八项 | §2、§4、§7 | 全部覆盖；§13.3 四条路径/版本**全部一致** |
| 10 | 三套 Ruyi 来源分开记录（§13.3） | `decisions.md` D-008 | `4c96d4cc` / `d51ccae5` / `542365c9`，未替换任何一个 |
| 11 | GitHub CLI/remote 权限（§7.1） | `decisions.md` D-014 | `gh` 已安装但**未登录**，无凭据 → 未创建远程，未伪造 |
| 12 | `lean-performance-coding` skill（§20.1） | `decisions.md` D-012 | `SKILL_CONTENT_UNAVAILABLE` |
| 13 | 目录骨架（§5 + §19） | `docs/ data/ tests/ src/ scripts/ bugs/ results/` | 仅骨架 + `bugs/README.md`、`BUG_TEMPLATE.md`；**无测试代码** |

未做（按规则）：未安装/升级/重编译任何工具；未修改任何旧文件、脚本、结果、环境变量；**未运行任何编译/汇编/模拟**（工具链仅执行 `--version`/`--build-info`）；未创建变异体；未重跑历史批次。

## 2. 历史基线核对结论（§13.2 逐项）

| 项目 | 历史声明 | 本次核对 | 分类 |
|---|---|---|---|
| 新 Ruyi XAME 构建 | `clang 24.0.0git` @ `542365c9` | 路径/版本一致；`RISCVInstrInfoXAME.td` 等存在；4c96d4cc 树无 xame | 路径版本 `VERIFIED_NOW`；commit `PENDING_ADMIN`（tarball 快照无 git） |
| 机器码三方一致 | 20/20 | 五源重核：18 条完全一致；2 条 shift 为 rs1=a0 与 a1 的**对照输入差异**（各自链内一致） | `VERIFIED_NOW`（附精确化，D-005） |
| 基础例 | 20/20 PASS | 旧 Ruyi 批次与新 Ruyi 批次各 20 PASS/exit 0；exec 命中 20/20 + 20/20 | `VERIFIED_NOW` |
| 变化例 | 21/21 PASS | 21 PASS/exit 0/exec 命中 21/21 | `VERIFIED_NOW` |
| 新旧 Ruyi 对照 | 基础 20/20 逐位；变化按原边界 | 基础 actual 20/20 逐字节同；变化 **20/21** 逐位同，**v06 无旧产物**（expect=actual + 指令字） | `VERIFIED_NOW` + 1 项 `EVIDENCE_MISSING`（边界如实） |
| MLIR→Ruyi→ELF→gem5 | 4×4 matmul 通过，返回 0 | 文件齐全（13 个，含 `.ll/.o/.elf/.dis/main.c/ame_run.S/stats.txt`）；源码级核对通过条件 | 输入/guard/amestatus `VERIFIED_NOW`；**退出码与轨迹命中 `EVIDENCE_MISSING`**（无 console 日志、无 `exec.log`） |
| 反向退出码 | `return 1` → gem5 退出 1 | `/tmp/opencode/e2e/{main_fail.c,fail.elf,m5out-fail}` 在，但**无文件记录退出码** | `EVIDENCE_MISSING`（D-006） |
| 双后端对比 | 143 ×3 + 1/1 IDENTICAL | `compare.txt` verdict 列逐行统计：143/143/143/1 全 IDENTICAL；`.words` sha256 相同 | 结果 `VERIFIED_NOW`；**对比器自测 `EVIDENCE_MISSING`**；输入 `.ll` 哈希（matmul 次）/`.o` 哈希/参数未保存（D-015） |

## 3. 未完成事项 / 证据缺口

| # | 缺口 | 影响 | 计划阶段 |
|---|---|---|---|
| G1 | 反向退出码无文件记录 | §16.1 最后一条通过条件无证据 | Phase 1 之后的 e2e 阶段重跑并保存 console.log + 退出码 |
| G2 | e2e 无 `exec.log` | "目标指令命中"仅有静态反汇编证据 | 同上 |
| G3 | 对比器自测无留存文件 | §14.3 / §22 条件未满足；143/143 暂不可作本轮证据 | 双后端阶段重做自测 |
| G4 | 新 Ruyi 基础例 20 个 REPORT_DIR 在 `/tmp/opencode/r7-xame/` | 易失位置；目前 20/20 存在 | 只读复制到 `results/`（不改旧文件） |
| G5 | v06 旧 Ruyi 单跑产物缺失 | 变化例对照边界 20/21 | 如实记录，不补造 |
| G6 | 新 Ruyi / gem5 commit 无 git 证据 | 可追溯性 | `PENDING_ADMIN` |
| G7 | v1.0 任务书文件不存在 | 无独立 v1.0 对照 | 按 v1.1 单文件执行（D-002） |
| G9 | 历史双后端对比缺输入/`.o` 哈希与参数 | 不满足 §14.1 | 重跑时补齐 |
| G10 | 手写 20/20 run 无每 case 命令行/环境快照；退出码数值无文件 | §16.2 第 6 条部分缺失 | 重跑时补齐 |

非阻塞观察：`isa/run-llvm-r7-var-xame.sh` 为 0 字节（D-009）；`pilot/run.sh` 残留 `-march=rv64gc_ztt`/`-mztt-profile`/`--mattr=+ztt`（仅登记，不改）；快照 `cases/base/` 含 10 个非 R7 JSON（D-013）。

## 4. 新增/修改文件（全部在新工作区；旧项目 0 修改）

- `baseline_snapshot/`：`manifest.sha256`（233 行数据）、`old_project_full.sha256`（10525 行）、`README.md`、`scripts/`(20)、`cases/base/`(30)、`cases/variation/`(22)、`handwritten_mlir/`(23)、`docs/`(10，其中 PDF/xlsx 不进 Git)、`probes_negative/`(22)、`evidence_text/`(107)。全部只读。
- `records/`：`WORKLOG.md`、`decisions.md`（D-001…D-017）、`00_baseline_inventory.md`、`environment_snapshot.json`、`environment_snapshot.sha256`、`00_phase_report.md`（本文件）。
- 根：`README.md`、`AGENTS.md`、`.gitignore`；`bugs/README.md`、`bugs/BUG_TEMPLATE.md`；25 个 `.gitkeep`。

修改说明（按"不删除旧记录"）：`decisions.md` D-010 经核实后**追加修订**并保留早先文本；`00_baseline_inventory.md` 在写报告前做了事实更正（JSON 数量、e2e 退出码约定、`ame_run.S` 流程、手写 run 专项）。过程差错已如实记入 WORKLOG：首次轨迹核对用错标签得到假阴性 0/20，更正后 20/20。

## 5. 测试数量及状态

| 类别 | 数量 |
|---|---|
| 新运行测试 | **0**（Phase 0 禁止运行） |
| 新建变异体 | 0 |
| 新 Bug | 0 |
| 失败 / inconclusive（新） | 0 / 0 |
| 历史证据核对 | 20（手写）+ 20（基础旧 Ruyi）+ 20（基础新 Ruyi）+ 21（变化）+ 4（双后端 compare 文件）+ 1（e2e 目录） |

## 6. 对旧文件的哈希复核

```
cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet
→ rc=0  （07:37 与 07:5x 各一次；10525/10525 未变；文件数 10525 不变）
sha256sum -c AME_Dialect_verification_v2/records/environment_snapshot.sha256 --quiet
→ rc=0  （14 个工具链文件未变）
baseline_snapshot/manifest.sha256 复核 → 233/233 copied == original；0 个可写文件
```

## 7. Git

- 本地仓库 `/home/dw/AME_Dialect_verification_v2`，分支 `main`，无远程。
- 提交：`675337b` `chore: create isolated R7 verification workspace`（264 文件）；`a9efc80` `docs: record baseline and environment inventory`（7 文件）；其后一个小提交记录这两个 SHA 到 WORKLOG。完整 SHA 见 WORKLOG。
- 提交前检查：`git status --short` 已审；`git diff --cached --check`：`records/` 与新写文件 **rc=0**，告警仅出现在 `baseline_snapshot/` 内的历史文件原样副本（有意不修改，保持哈希）；密钥扫描 0 命中；无 PDF/xlsx/ELF/`.o`/tarball 入库（`.gitignore`）。
- **远程仓库未创建**（无 GitHub 权限）。管理员可执行（仓库须 private）：

```bash
gh auth login                      # 或由管理员在本机配置凭据
cd /home/dw/AME_Dialect_verification_v2
gh repo create ame-r7-verification --private --source=. --remote=origin
# 推送前请先处理 decisions.md D-017 的"绝对路径脱敏"检查项；不要 --public。
```

## 8. 待管理员确认事项

| # | 事项 | 需要 |
|---|---|---|
| A1 | **Ruyi 正式测试基线**：`4c96d4cc`（环境准备.md）/ `d51ccae5`（旧在用）/ `542365c9`（新 XAME，tarball）——以哪个为正式基线？新 Ruyi 的 commit `542365c9` 能否提供 git 来源或签名校验？ | 决定 + 证据 |
| A2 | 是否批准进入 **Phase 1**（规范语义与 dtype 支持矩阵） | 确认 |
| A3 | v1.0 任务书原件是否存在？（本机只有 v1.1） | 提供或确认按 v1.1 执行 |
| A4 | GitHub 远程：是否创建 private 仓库；`records/` 中绝对路径是否需脱敏 | 决定 |
| A5 | `OFFICIAL_BASELINE_PENDING` 标记保持，直至 A1 确认 | 知悉 |

## 9. 下一阶段进入条件

- A2 得到人工确认；
- Phase 0 四个输出文件存在且完整（`00_baseline_inventory.md`、`environment_snapshot.json`、`manifest.sha256`、`00_phase_report.md`）；
- 旧项目哈希复核 rc=0（已满足，进入 Phase 1 前再执行一次）。
