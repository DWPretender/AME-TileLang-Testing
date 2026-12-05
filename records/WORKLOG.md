# WORKLOG — AME R7 扩展验证（v2 工作区）

规则：每次操作后追加；不删除、不重写旧记录。时间为本机 UTC。

---

## 2026-12-05 07:27 — Phase 0 — 读取任务书、只读探查

- 操作目的：完整阅读 `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`（1473 行），按 §21 只执行 Phase 0 增量盘点。
- 检查/修改的文件：只读检查旧项目根目录、`isa/`、`results/`、`docs/`、`pilot/`、`资料/`、`/home/dw/AME_Dialect_env/`、`/home/dw/AME_gem5-ztt/`。**未修改任何文件。**
- 新增文件：无。
- 执行命令：`ls`、`stat`、`find`、`read`、`git rev-parse`、`--version`、`--build-info`、`grep`、`diff`（`run-llvm.sh` vs `run-llvm-xame.sh`）。
- 工具版本：见 `records/environment_snapshot.json`。
- run_id：无（Phase 0 不运行测试）。
- 结果：定位到 `isa/R7_结论登记.md`（12-03 版）、`pilot/环境准备.md`、`isa/results/buddy-v0.1.9-r7/r7_targets.S`；v1.0 任务书文件不存在；旧项目非 git 仓库；`ruyi-xame/llvm-project` 非 git。
- 发现的问题：见 `records/00_baseline_inventory.md` §5 G1–G8。
- 是否影响旧文件：否。
- 下一步：哈希冻结。

## 2026-12-05 07:31 — Phase 0 — 创建独立工作区

- 操作目的：按 §2.2 建立新工作区与独立 Git。
- 执行命令：`mkdir -p /home/dw/AME_Dialect_verification_v2 && git init -q -b main`；`git config user.name/email`（仅本仓库局部配置）。
- 结果：分支 `main`，无提交。
- 是否影响旧文件：否。

## 2026-12-05 07:32 — Phase 0 — 全量哈希冻结

- 操作目的：§2.2 第 1、5 条——历史文件清单 + SHA-256，用于事后复核。
- 执行命令：`find AME_Dialect_testing -type f -print0 | sort -z | xargs -0 sha256sum > baseline_snapshot/old_project_full.sha256`
- 结果：**10525 文件，10525 行哈希，0 读取失败**。
- 新增文件：`baseline_snapshot/old_project_full.sha256`。
- 是否影响旧文件：否（只读）。

## 2026-12-05 07:33 — Phase 0 — 工具链哈希

- 执行命令：`sha256sum` 于新 Ruyi（clang/ld.lld/llvm-objdump/llvm-mc）、旧 Ruyi（clang/ld.lld/llvm-objdump）、RuyiAI 4c96d4cc 构建 clang、Buddy v0.1.9（buddy-opt/translate/llc）、`gem5.opt`、`ame_config.py`、两个 tarball。
- 新增文件：`records/environment_snapshot.sha256`（14 行）。
- 是否影响旧文件：否。

## 2026-12-05 07:34 — Phase 0 — 复制基线文件到 `baseline_snapshot/`

- 操作目的：§2.2 第 2 条——复用文件复制（保留原名），记录来源与双重哈希。
- 执行命令：`cp -p`（保留 mtime）于脚本 22 个、JSON 41、手写 MLIR 20、文档 12、负向探针 22、证据文本（e2e 8、buddy-v0.1.9 6、backend-compare 9、5 个批次的 summary+logs）。
- 结果：233 文件，5.4 MB。`manifest.sha256` 四列（after-copy / snapshot path / original / original path）；**233/233 after == original**（`sha256sum -c` 通过）。全部 `chmod a-w`。
- 过程问题：首次生成 manifest 时两处映射 bug（`full` 字典键前缀、`probes_negative/` 多一层目录），修正后 0 mismatch、0 unmapped。
- 新增文件：`baseline_snapshot/{manifest.sha256,README.md,scripts,cases,handwritten_mlir,docs,probes_negative,evidence_text}`。
- 是否影响旧文件：否。

## 2026-12-05 07:35 — Phase 0 — 环境快照与盘点记录

- 新增文件：`records/environment_snapshot.json`、`records/00_baseline_inventory.md`、`records/decisions.md`（D-001…D-012）。
- 核对方法：解析既有 `summary.tsv`/`probe.dis`/`actual.txt`/`exec.log`/`.words`/`r7-compile-summary.json`，用 Python 重算（不运行工具链，仅 `--version`）。
- 结果摘要：
  - 基础例 20/20：五源指令字一致（18 条完全相同；2 条 shift 为 rs1=a0 vs a1 对照输入差异，D-005）；exec.log 命中 20/20（旧、新 Ruyi）；actual 旧=新 20/20。
  - 变化例 21/21 PASS、exec 命中 21/21；旧新逐位对照 20/21（v06 无旧产物）。
  - 双后端：143/143 ×3 优化级别 + 1/1，`.words` 逐字节同；**对比器自测无留存证据**（D-007）。
  - e2e：文件齐全；退出码 0 与反向退出码 1 **无文件记录**（D-006）；无 `exec.log`（G2）。
- 是否影响旧文件：否。

## 2026-12-05 07:37 — Phase 0 — 旧项目哈希复核

- 执行命令：`cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet`
- 结果：**rc=0，10525/10525 未变**；文件数 10525 不变。
- 是否影响旧文件：否。
- 下一步：写 `00_phase_report.md`，Git 初始提交，**停止，等待人工确认**。

## 2026-12-05 07:38 — Phase 0 — 事实复核与记录更正

- 操作目的：`00_baseline_inventory.md` 初稿中有若干数值来自被截断的终端输出；逐项对照原文件核实，并补做任务书 §4 Phase 0 第 3 项（历史手写 Dialect 20/20 run）的专项核对。
- 检查的文件（只读）：`isa/results/ruyi-xame-e2e/{main.c,ame_run.S,buddy.dis,ruyi.dis,ame-matmul.elf.dis,README.md}`、`isa/results/backend-compare/*`、`isa/results/r7-var-xame/r7-batch.20261203-100044/*`、`results/manual-dialect-gem5-r7.20261127-042912/*`（20 case 的 `summary.tsv`/`run.log`/`m5out/exec.log`/`input.with-ownership.mlir`）、`isa/examples/*.json`、`isa/r7-variations/*`；任务书 §4–§9、§13–§22。
- 执行命令：`cat`、`cmp`、`diff`、`sha256sum`、`wc`、Python 只读解析脚本、`gh auth status`。
- 结果与更正：
  1. `gh` **已安装**（`/usr/bin/gh`）但未登录、无凭据 → 早先"无 gh"的口头结论不准确，D-014 已更正。
  2. `ame_run.S`：操作失败路径**先 `ame.release` 再返回 77**；仅 `ame.acquire` 自身失败不 release → D-010 追加修订（旧文本保留）。
  3. `isa/examples/` 有 29 个 JSON，R7 基线集只有 20 个；快照 `cases/base/` 含 10 个非 R7 → §1 更正、D-013。
  4. 变化例完整表：21 PASS/exit 0/轨迹命中；20 old==new；v06 无旧产物，expect=actual（`m0=[44,0,0,0,88,0,0,0,133,0,0,0,177,0,0,0]`，`m2=777×16`）。
  5. e2e `buddy.dis` vs `ruyi.dis`：`ret` 为 `00008067` vs `8082`，11 条 XAME 指令一致（与 README 一致）。
  6. 手写 20/20 run：STATUS 20 PASS；阶段列全 0/YES；**轨迹命中 20/20**（标签为 `@probe_<mnemonic>`，不是 `@ztt_target`——第一次用错模式得到假阴性 0/20，已更正，D-016）；gem5 ApplicationExit 20/20；acquire CSR=1→release CSR=0 20/20。
  7. 双后端：4 份 `compare.txt` verdict 列全 IDENTICAL（143/143/143/1）；`.words` sha256 相同；历史缺输入 `.ll`（matmul 次）/`.o` 哈希/参数 → G9、D-015。
  8. §13.3 四条路径/版本与任务书**全部一致** → §8"路径不一致"停止条件不触发。
- 新增文件：`README.md`、`AGENTS.md`、`.gitignore`、`bugs/README.md`、`bugs/BUG_TEMPLATE.md`、25 个 `.gitkeep`；目录骨架 `docs/ data/ tests/ src/ scripts/ bugs/ results/`。
- 决策新增：D-013、D-014（更正）、D-015、D-016、D-017（规范 PDF/xlsx 不进 Git）。
- 发现的问题：G1–G5、G9、G10（见 `00_phase_report.md` §3）。
- run_id：无（未运行测试）。
- 是否影响旧文件：否。

## 2026-12-05 07:47 — Phase 0 — 提交前核查与清理

- 执行命令：`sha256sum -c … --quiet`（旧项目全量、工具链、快照 manifest）；`find -perm /u+w`；密钥模式 `grep`；`git add -A --dry-run`；`chmod u+w . && rmdir runtime_glue && chmod u-w .`。
- 结果：旧项目 **rc=0，10525/10525**；工具链 rc=0；快照 0 可写、233/233；密钥命中 0；待提交 269 文件，无 PDF/xlsx/二进制。
- 清理：移除自建的空目录 `baseline_snapshot/runtime_glue/`（从未有文件，非历史文件；目录只读保护生效，临时放开后移除并恢复 `dr-xr-xr-x`）。
- 过程问题：首次 `rmdir` 因目录只读被拒，`&&` 链中断导致 WORKLOG 未追加（无重复写入）；确认尾部后重新追加本条与上一条。
- 是否影响旧文件：否。

## 2026-12-05 07:47 — Phase 0 — Git 初始提交

- 操作目的：§7.1 第 5 条"每个 Phase 结束做一次小提交"、§7.2 提交节奏。
- 提交前检查：`git status --short` 已审（271 文件）；`git diff --cached --check` 的空白告警**全部位于 `baseline_snapshot/`**（历史文件原样副本，有意不修改以保持哈希），`records/` 与新文件 rc=0；密钥扫描 0 命中；无 PDF/xlsx/ELF/`.o`/tarball 入库。
- commit SHA：
  - `675337be24de587dad2e329c94f31972e503b4a5` — `chore: create isolated R7 verification workspace`（264 文件：快照 230 + 骨架 + README/AGENTS/.gitignore/bugs）
  - `a9efc800e4863c3cb916a3f4e7a7e06a48ab13c7` — `docs: record baseline and environment inventory`（7 文件：`records/*`）
- 远程：**未创建**（无 GitHub 权限，D-014）。本地 `main` 共 2 个提交，未 force push、无历史改写。
- 是否影响旧文件：否。
- 下一步：**停止。等待人工确认（A2）后进入 Phase 1。**

## 2026-12-05 08:03 — Phase 0 → 1 — 登记用户决定并提交

- 操作目的：记录用户对 Phase 0 待确认事项 A1/A3/A4 的决定。
- 修改的文件（仅新工作区）：`records/decisions.md`（追加 D-018、D-019、D-020）、`records/environment_snapshot.json`（`ruyi_official_baseline` 节）、`README.md`、`AGENTS.md`（基线状态改为 `OFFICIAL_BASELINE_CONFIRMED`）。
- 决定：只按 v1.1；远程由用户另机处理；**正式 Ruyi 基线 = 新 Ruyi XAME @ 542365c9**。
- 是否影响旧文件：否。
- 下一步：提交，然后开始 Phase 1（规范语义与 dtype 支持矩阵）。
