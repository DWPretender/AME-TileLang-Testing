# decisions — 需要判断的事项登记

格式：规范原文和位置 / 当前解释 / 替代解释 / 证据 / 决策 / 决策人 / 日期。
规则：规范未明确事项（dtype 支持、重复 scatter 索引、浮点舍入、NaN、越界索引、溢出）**不得静默假设**。

---

## D-001 — 新工作区路径

- 依据：任务书 §2.2"建议在原项目同级新建独立目录，例如 `/home/dw/AME_Dialect_verification_v2/`"。
- 事实：同级目录 `/home/dw/` 可写；建议路径不存在。
- 决策：采用建议路径 `/home/dw/AME_Dialect_verification_v2`，独立 `git init -b main`。
- 决策人：OpenCode（任务书明确建议，无需另议）。日期：2026-12-05。

## D-002 — 任务书 v1.0 文件不存在

- 依据：§13.1"将本文件作为 v1.1 任务书使用；原 v1.0 文件保留，不覆盖、不删除"。
- 事实：本机只有 v1.1 单文件；`find /home/dw -name 'OPENCODE_TASK_SPEC*'` 仅此一份。v1.1 自述"保留 v1.0 全部正文并追加增补章节"，其 §0–12 即 v1.0 正文。
- 替代解释 A：等待用户提供 v1.0 原件。替代解释 B：按 v1.1 单文件执行。
- 决策：B。v1.1 已完整包含 v1.0 要求；记录差异，不阻塞。
- 决策人：OpenCode。日期：2026-12-05。**待用户知悉**（若 v1.0 原件另有不同内容，请提供）。

## D-003 — `R7_结论登记.md` 以哪份为准

- 事实：根目录版（42942 B，11-24）与 `isa/` 版（98644 B，12-03）内容不同。任务书 §13.2 引用"现有 `R7_结论登记.md`（2026-12-03）"。
- 决策：以 `isa/R7_结论登记.md`（12-03）为历史声明来源；根目录版作为更早的基础/变化例登记一并快照（改名 `R7_结论登记.root.20261124.md`）。
- 决策人：OpenCode。日期：2026-12-05。

## D-004 — 新 Ruyi 基础例 REPORT_DIR 位于 `/tmp`

- 事实：`isa/results/r7-xame/r7-batch.20261203-095358/summary.tsv` 的 20 个 REPORT_DIR 在 `/tmp/opencode/r7-xame/llvm.*`；原因是 `run-llvm-xame.sh` 第 41 行 `results="${ZTT_RESULTS:-$lab/results}"`，批次运行时 `ZTT_RESULTS` 指向 `/tmp`。文件当前**全部存在**。
- 替代解释 A：视为证据缺失。替代解释 B：视为证据存在但位置易失。
- 决策：B。本次记录其路径与哈希；后续阶段**复制**（非移动）到新工作区 `results/`。不改旧脚本。
- 决策人：OpenCode。日期：2026-12-05。

## D-005 — shift 两条指令"三方一致"的前提

- 事实：`r7_targets.S` 用 `mcolshift.ew.x m0, a0, m1`（rs1=x10）；JSON 用例 `fields.rs1=11`（a1）。`0x6815002b` vs `0x6815802b` 差为 rs1 bit 15。
- 解释：这是对照输入不同，不是编码不一致；每条链内部一致。
- 决策：历史"20/20 一致"结论**成立但需加注**；本工作区文档一律注明"同一操作数下"。后续 Phase 1 manifest 中 shift 的 operand 以规范为准，不沿用任一历史值作为"正确"值。
- 决策人：OpenCode。日期：2026-12-05。

## D-006 — 反向退出码验证（`return 1` → gem5 退出 1）

- 事实：`/tmp/opencode/e2e/main_fail.c`、`fail.elf`、`m5out-fail/` 存在，但无任何文件记录 gem5 退出码。`stats.txt` 不含 semihosting 退出码。
- 替代解释 A：采信 `README.md` 的文字声明。替代解释 B：记 `EVIDENCE_MISSING`。
- 决策：B。Phase 0 不运行测试；后续阶段在新工作区重跑并把 console stdout（含 `gem5 exit: …`）和进程退出码写入文件。
- 决策人：OpenCode。日期：2026-12-05。

## D-007 — 对比器自测证据

- 事实：`isa/R7_结论登记.md` 声明 4 种变异均被抓到，但无自测输入/输出文件留存；`/tmp/opencode/cmp-*` 仅正常对比产物。
- 依据：§14.3"若比较器自测未通过，不得使用该轮比较结果支持'后端一致'的结论"。
- 决策：143/143 IDENTICAL 与 1/1 IDENTICAL 作为**历史记录**登记；在本工作区重做自测并留存文件前，**不引用**它们作为本轮结论。
- 决策人：OpenCode。日期：2026-12-05。

## D-008 — Ruyi 正式来源 commit（`OFFICIAL_BASELINE_PENDING`）

- 依据：§13.3"Ruyi 来源待管理员确认"。
- 事实：三套来源——`RuyiAI-Stack @ 4c96d4cc`（`环境准备.md`，本地 `ruyi-build`，无 xame）；`OpenXiangShan/AME_llvm @ d51ccae5`（在用 `toolchain/install`，`boscztt` 命名）；`RuyiAI-Stack @ 542365c9`（新 `ruyi-xame`，tarball 快照，无 git）。
- 决策：三者并存记录；不替换、不改默认、不改环境变量；新 Ruyi 仅作对比后端；最终报告标记 `OFFICIAL_BASELINE_PENDING`。
- 决策人：**待管理员**。日期：2026-12-05（登记）。状态：OPEN。

## D-009 — `isa/run-llvm-r7-var-xame.sh` 为 0 字节

- 事实：该文件存在（12-03 10:00）但 0 字节；实际使用的是 `run-llvm-r7var-xame.sh`（3397 B）。
- 决策：视为误建空文件，仅登记；不删除、不修改（§2.1）。
- 决策人：OpenCode。日期：2026-12-05。

## D-010 — `ame_run.S` 异常路径的 release 行为

- 事实（2026-12-05 对照源码重新核实，sha256 `3a0f837b9619f517…`）：
  - `ame.acquire` 失败（bit0=0）→ 跳 `.Lunavailable` → 返回 77，**不 release**（此时未获得所有权）。
  - 获得所有权后执行 `ame_matmul`，`csrr amestatus` 取 bit0 → **先 `ame.release`** → bit0 非零再跳 `.Lunavailable` 返回 77。
- **修订记录**：本条早先（07:37）版本只写了 acquire 失败分支，并把"失败路径不 release"整体登记为待确认。经逐行重新核对源码：该描述仅对 acquire 失败分支成立；**操作失败路径是先 release 再返回**。以本修订为准；早先文本保留在下方折叠块中。
- 依据：§17"对异常/提前退出路径，记录是否能够安全释放；如果当前接口无法保证，标记为待确认"。
- 决策：
  1. 正常路径与"操作失败"路径均有 release：**已核实**。
  2. `ame.acquire` 失败不 release：未获得所有权时不 release 与"无残留"不冲突，但 ownership 协议是否要求/允许该行为，**规范本阶段未核对** → 保留为 `待确认`（Phase 1 核对规范后关闭）。
  3. `ame_matmul` 内部若发生 trap/异常（非正常返回），`ame_run` 的 release 不会执行 → 接口无法保证异常路径释放 → 按 §17 标记 **待确认**，不自行假设。
  - 决策人：OpenCode（登记）。状态：OPEN（第 2、3 点）。
- 日期：2026-12-05（登记 07:37，修订 07:5x）。

<details><summary>早先文本（07:37，已被上方修订取代；保留以符合"不删除旧记录"）</summary>

- 事实：`ruyi-xame-e2e/ame_run.S` 在 `ame.acquire` 失败（`.Lunavailable`）时直接返回 77，不执行 `ame.release`；正常路径先 `csrr amestatus` 再 `ame.release`。
- 依据：§17"对异常/提前退出路径，记录是否能够安全释放；如果当前接口无法保证，标记为待确认"。
- 决策：登记为**待确认**。acquire 失败时未获得所有权，不 release 是否正确取决于 ownership 协议（规范未在本阶段核对）。不改写该 glue。
- 决策人：OpenCode（登记）。状态：OPEN，Phase 3/4 核对规范后关闭或升 Bug。

</details>

## D-011 — Phase 0 是否运行任何测试

- 依据：§4 Phase 0"Phase 0 未完成前，不得运行新测试"；§21"不要无目的重跑"。
- 决策：Phase 0 **不运行**任何编译/模拟命令；所有核对仅解析既有文件（`summary.tsv`、`probe.dis`、`actual.txt`、`exec.log`、`.words`）。`buddy-opt`/`clang`/`gem5` 仅执行 `--version`/`--build-info`。
- 决策人：OpenCode。日期：2026-12-05。

## D-012 — `lean-performance-coding` skill

- 依据：§20.1"先检查本机或工作区是否有该 skill 的实际内容"。
- 事实：本会话可用 skill 列表仅 `opencode`、`report`，**无** `lean-performance-coding`。
- 决策：记录 `SKILL_CONTENT_UNAVAILABLE`；按 §20.1 第 3 条（如实、不夸大、结论可指向证据）执行写作。
- 决策人：OpenCode。日期：2026-12-05。

## D-013 — 快照 `cases/base/` 含 10 个非 R7 JSON

- 事实：复制时用 `isa/examples/*.json` 通配，得到 29 个 + `my_mcolunzip.json` = 30 个；其中 R7 基线集仅 20 个（以 `r7-batch.20261124-025802/summary.tsv` CASE_FILE 为准）。另 10 个（`ame.acquire`、`madd.ew`、`mand.ew`、`mls.rm`、`mmov.m.m`、`mmulacc.2d`、`msqrt.ew`、`mss.rm`、`mss.st`、`ownership-trap`）属早期指令。`cases/variation/` 含 `manifest.json`（说明清单）。
- 替代解释 A：从只读快照中删除多余 10 个。替代解释 B：保留（它们是真实历史文件且哈希正确），在使用处标注 R7 清单。
- 决策：B。快照的职责是"冻结历史文件"，R7 归属在 `records/00_baseline_inventory.md` §1 与后续 `data/instruction_manifest.csv` 中界定。快照文件一经冻结不再增删。
- 决策人：OpenCode。日期：2026-12-05。

## D-014 — GitHub CLI / remote 权限（更正早先口头结论）

- 事实：`gh` **已安装**（`/usr/bin/gh`），但 `gh auth status` → "You are not logged into any GitHub hosts"（rc=1）；`GH_TOKEN`/`GITHUB_TOKEN`/`GITHUB_PAT` 均未设置；`~/.config/gh` 不存在；`git config --global credential.helper` 未设置；`ssh -T git@github.com` → "Host key verification failed"（BatchMode）；新工作区无 remote。**更正**：此前会话摘要记"无 gh CLI"，不准确——是"有 gh、未登录"。
- 依据：§7.1 第 1–2 条。
- 决策：GitHub 仓库**未创建**，不伪造。按 §7.1 默认仅本地独立仓库；创建 private 远程仓库所需命令写入 `records/00_phase_report.md`，由管理员执行。不写入任何 token 到工作区。
- 决策人：OpenCode（记录）；创建动作：**待管理员**。日期：2026-12-05。状态：OPEN。

## D-015 — 历史双后端对比的输入/输出哈希缺失

- 事实：`isa/results/backend-compare/` 保存了 `ame-operations.ll`（sha256 `a8497947…`）与 4 份 `compare.txt`，但 (a) `ame-matmul-4x4.O2.compare.txt` 对应的输入 `.ll` 不在该目录；(b) 两侧 `.o` 哈希、编译命令行、工具二进制哈希均未保存；(c) 对比器自测无文件。
- 依据：§14.1"每次比较必须记录输入 `.ll` 的绝对路径、SHA-256、生成命令和生成工具版本；两后端二进制路径、版本、SHA-256；…两边输出 `.o` 的 SHA-256"。
- 替代解释 A：采信历史 143/143、1/1 为本轮有效证据。替代解释 B：仅作历史登记，本轮引用前须在新工作区重跑并完整记录。
- 决策：B（与 D-007 一致）。历史数值在最终报告中标注为"历史记录，未按 §14.1 完整留证"。
- 决策人：OpenCode。日期：2026-12-05。

## D-016 — 手写 Dialect 轨迹标签

- 事实：手写路由的 gem5 `exec.log` 中目标标签为 `@probe_<mnemonic>`（函数名由 MLIR 生成），ISA/JSON 路由的标签为 `@ztt_target`。核对脚本若只用 `@ztt_target` 会得到手写 20/20 "未命中"的**假阴性**。
- 决策：本工作区的 runner 必须把"目标函数名/目标 PC"写入每个 case 的 manifest，轨迹核对按 manifest 取标签，不硬编码。本次 Phase 0 的 20/20 命中结论已按 `@probe_*` 重核。
- 决策人：OpenCode。日期：2026-12-05。

## D-017 — 规范 PDF/xlsx 不进 Git

- 规范原文：§7.1"不得将公司内部工具链、**未公开 ISA 文档**、内部日志、凭据、绝对路径或未经授权的源代码推送到公共 GitHub"。
- 事实：`资料/Ztt-v0.6.pdf`（2.1 MB，版权 BOSC & ICT, CAS）与 `Ztt_v0.6_Instructions_list.xlsx` 是未公开 ISA 文档。已复制到只读 `baseline_snapshot/docs/`（哈希在 `manifest.sha256`），`.gitignore` 的 `*.pdf`/`*.xlsx` 规则使其**不进入 Git 历史**。
- 替代解释 A：一并提交（当前只有本地仓库，无泄漏风险）。替代解释 B：排除。
- 决策：B。理由：Git 历史难以彻底清除；一旦未来加 remote，A 会把 ISA 文档带出去。快照目录本地保留，哈希可追溯。
- 附带说明：`.gitignore` 同时排除 `*.o/*.elf/*.tar.gz/*.zst/*.opt`（构建产物/工具链二进制，§7.1 第 6 条）。**本机绝对路径**（`/home/dw/...`）在 `records/`、`README.md`、`AGENTS.md`、`environment_snapshot.json` 中大量出现——任务书 §20.1 第 6 条**要求**报告记录实际路径，与 §7.1"不推送绝对路径"并存：本地提交允许，**推送前须由管理员决定是否脱敏**。登记为推送前检查项。
- 决策人：OpenCode。日期：2026-12-05。推送前检查：OPEN（待管理员）。

## D-018 — 用户决定：只按 v1.1 执行（关闭 D-002）

- 规范原文：§13.1 第 1 条"原 v1.0 文件保留"。
- 用户决定（2026-12-05，本会话）："只用考虑任务书 V1.1，V1.0 版本在本机不存在因为存在一点问题"。
- 决策：v1.1 为唯一任务书；不再等待 v1.0 原件。G7 关闭。
- 决策人：**用户**。日期：2026-12-05。状态：CLOSED。

## D-019 — 用户决定：GitHub 远程暂不处理（关闭 D-014 的"创建"项）

- 用户决定："关于 Github 远程权限先不用管，后面我通过另一台电脑上传到 github 上面，现在你需要将所有的改动通过 git 保存"。
- 决策：本机只做**本地 Git 提交**，每个阶段结束提交；不创建远程、不 `gh auth`。推送由用户在另一台电脑完成。
- 遗留提醒（不阻塞，推送前由用户知悉）：`records/`、`README.md`、`AGENTS.md`、`environment_snapshot.json` 含本机绝对路径（任务书 §20.1 第 6 条要求记录实际路径）；规范 PDF/xlsx 已被 `.gitignore` 排除（D-017）。
- 决策人：**用户**。日期：2026-12-05。状态：CLOSED（远程创建不再需要）。

## D-020 — 用户决定：Ruyi 正式基线采用最新版本（关闭 D-008，解除 `OFFICIAL_BASELINE_PENDING`）

- 规范原文：§13.3"管理员确认正式测试基线前……新 Ruyi 只作为独立对比后端使用……最终报告明确标记 `OFFICIAL_BASELINE_PENDING`"。
- 用户决定："对于 Ruyi 正式基线采用最新版本即可"。
- 解释："最新版本" = 本机三套 Ruyi 中最新的 **新 Ruyi XAME**：`/home/dw/AME_Dialect_env/ruyi-xame/build/bin/`，`clang 24.0.0git`，来源 `RuyiAI-Stack/llvm-project @ 542365c9`（tarball 快照 `ruyi-xame-542365c9.tar.gz`，2026-12-03 构建）。替代解释：`d51ccae5`（旧在用）——它是 `OpenXiangShan/AME_llvm`，日期与来源均早于新 Ruyi，不是"最新"；`4c96d4cc`——无 xame 后端，不可能为基线。
- 决策：**正式 Ruyi 基线 = 新 Ruyi XAME @ 542365c9**。`OFFICIAL_BASELINE_PENDING` → **`OFFICIAL_BASELINE_CONFIRMED`**（确认人：用户，2026-12-05）。
- 仍然保留的约束（不因确认而放松）：
  1. 三套来源的记录**保留**，旧 Ruyi（`d51ccae5`）不替换、不删除，仍用于历史批次对照；
  2. 新 Ruyi **不得重建/升级/覆盖**；二进制哈希以 `records/environment_snapshot.sha256` 为准，每次使用前复核；
  3. `542365c9` 的 commit **本地仍无法用 git 验证**（tarball 无 `.git`）——这是事实记录，不是待确认项；最终报告写明"来源由 tarball 文件名与 xame 源文件支持，无 git 元数据"；
  4. 双后端比较继续要求同一份 `.ll`、完整哈希记录、对比器自测；"基线确认"不等于"双后端一致即正确"。
- 决策人：**用户**。日期：2026-12-05。状态：CLOSED。
