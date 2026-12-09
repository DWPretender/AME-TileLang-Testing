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

---

<!-- Phase 1 (2026-12-05 08:03 – ) -->

## D-021 — reduce × packed（FP16/BF16）的规范层判定

- 规范原文和位置：
  - §6.100–6.105（p.138–143）六条 reduce 条目**均无** "Packed datatypes are unsupported" 一句（全文检索：条目内 `pack*` 出现 0 次；对照 §6.25/6.27/6.28/6.113 各 1 次）。
  - §2.3.1（p.15，fulltext ln403–404）："Packed datatypes can be used directly as operands in compute instructions; see the operand-formation rules…"
  - §2.3.2（p.16，ln454–455）："This rule applies uniformly to both 1D (element-wise) and 2D instructions. For 1D instructions, each operand processes N_sq squares element-wise"；点名的 1D 例外仅 `mpack/munpack` 与四个 zip/unzip。
  - §2.3.2（p.17，ln477–480）："Prefix and reduction instructions apply their documented N x N transformation independently to each of the N_sq logical squares…"
- 当前解释：reduce 的 packed 操作数被通用规则允许；一个 packed 寄存器承载 2 个逻辑方块，对每个方块独立做 N×N 归约 → **`SPEC_SUPPORTED`**。
- 替代解释 A：reduce 条目未提 packed，属"文本无法确认" → `SPEC_UNCLEAR`。（本条早先采用此解释，见下方修订记录。）
- 替代解释 B：仅 gather/shift/zip/scatter 明文禁止，reduce 隐含同样限制 → `SPEC_UNSUPPORTED`。
- 证据：(1) 上述原文；(2) gem5 模型 `ztt_arith.isa:446-447` 只检查 `destType.isFloating == lhsType.isFloating`，unary 路径 `squareCount = max(destPack, srcPack)`（`:2291`）无 pack==1 检查；(3) 实测 12 个 reduce×{FP16,BF16} 探针 `amestatus.UN=0`（`results/phase1_dtype_probe/gem5/full/`）；(4) 18 探针快查（`gem5/reduce_fp_quickcheck/`）：两个 packed 方块的输出均与规范规则逐位一致（960/960 格）。A 被 §2.3.1/§2.3.2 的明文否定；B 无原文支持。
- 决策：**`SPEC_SUPPORTED`**（依据 A→现解释的修订；D 由 OpenCode 作出，**待用户知悉**，因其影响 Phase 3 oracle 是否必须为 packed reduce 建模）。
- 对 oracle 的含义：FP reduce-add 的结合顺序是"implementation-defined association tree"（§6.100/6.101 原文）→ 参考模型**不得**假设一种顺序为唯一正确；见 D-023。
- 决策人：OpenCode（登记）；用户知悉：待。日期：2026-12-05。状态：OPEN（知悉项）。

<details><summary>早先解释（08:43，已被上方修订取代；保留以符合"不删除旧记录"）</summary>

- 早先把 reduce × FP16/BF16 登记为 `SPEC_UNCLEAR（packed 未述）`，理由仅为"条目未写限制"。经检索 §2.3.1/§2.3.2 全文，规范对 1D 指令的 packed 操作数有**一般性允许**条款，"未写"不等于"未定义"。以修订为准。

</details>

## D-022 — scatter 的 Dialect 操作数顺序（F-01）

- 规范原文和位置：§6.113–6.116（p.151–154）Mnemonic 均为 `<op> md, ms1, ms2`；Operation：`mrowscat*` `D[idx[i,j], j] (+/= max) A[i,j]`，`mcolscat*` `D[i, idx[i,j]] (+/= max) A[i,j]`，其中 idx 来自 **ms2**（B），A 为 **ms1**。→ **ms1 = values，ms2 = indices**。
- 当前解释：AME Dialect `ame.m{row,col}scat{add,max}.ew` 的 MLIR 操作数为 `(dst, values, indices)`，lowering **按位置**映射第 2 操作数 → ms1、第 3 → ms2，与规范一致。
- 替代解释：Dialect 顺序为 `(dst, indices, values)`（历史手写探针 `baseline_snapshot/handwritten_mlir/6.113–6.116*.mlir` 的写法）。
- 证据（行为判别，`results/phase1_dtype_probe/gem5/operand_order/`，dst=100，gem5 run.log）：
  - `mrowscatadd.ew (dst, values=7, indices=1)` → **row 1 = 0x80**(128 = 100+4×7)；`(dst, indices=7, values=1)` → **row 3 = 0x68**(104 = 100+4×1；idx = 7 mod 4 = 3)。
  - `mcolscatadd.ew`：values_first → **col 1 = 0x80**；indices_first → **col 3 = 0x68**。
  - `mrowscatmax.ew (dst, 200, 1)` → row 1 = 0xc8；`mcolscatmax.ew` → col 1 = 0xc8；`indices_first`（idx=200 mod 4=0，max(100,1)）→ 无变化。
  - Buddy asm：`m1 ← a1`、`m2 ← a2`（位置映射）；12 探针 `UN=0`、`ApplicationExit`。
  - `values=7` 的 4 个 scatmax 探针无判别力（max(100,7)=max(100,1)=100），已在记录中标注，不作为依据。
- 决策：**Dialect 顺序 = `(dst, values, indices)`**。Phase 2+ 的 scatter 用例一律按此顺序生成。
- 遗留影响（F-01）：历史手写 scatter 探针把 ms1/ms2 **互换**；因历史用例只用 i32（两操作数同类型），类型层不可见，但**语义层**执行的是互换后的运算。历史 scatter 的 oracle 期望须在 Phase 2 重建时重新审视（D-023 的约束不变：不改历史文件）。
- 决策人：OpenCode。日期：2026-12-05。状态：CLOSED（事实判定）；F-01 的处理见 `01_spec_and_dtype_review.md`。

## D-023 — reduce FP 结合顺序的 oracle 策略

- 规范原文和位置：§6.100/6.101（p.138–139）："For a standard floating-point destination, the converted elements … are the leaves of an **implementation-defined association tree**. Every tree node adds two Md[md] values, rounds the result to Md[md]…"
- 当前解释：规范**有意**不固定结合顺序；任一结合顺序都是合规实现。oracle 不能把"按 k 升序累加"或某种树形当作唯一正确。
- 替代解释 A：oracle 采用某一固定顺序并要求 DUT 逐位相同 → 会把合规实现误判为 FAIL。
- 替代解释 B：只在"所有顺序结果相同"的输入上做精确比较（选择使结合顺序无关的数据：无舍入的精确和、或全相同元素）。
- 决策：**B 为 Phase 2 的默认设计原则**（reduce-add FP 用例的输入须使结合顺序不影响结果，例如本阶段快查所用的小整数和）；若需测"非精确"输入，oracle 必须接受**全部合规结合顺序的结果集合**（或按规范判 `INCONCLUSIVE` 并说明）。max/min 不受此影响（规范固定"第一个元素为种子、升序消费"）。
- 证据：本阶段 18 探针快查只用了顺序无关的输入（2+4+8+16=30 精确），因此 gem5 的逐位一致**不能**证明其结合顺序与任何特定顺序相同——记录为观测，不作推论。
- 决策人：OpenCode（登记）；**待用户知悉**（涉及 Phase 2 用例设计约束）。日期：2026-12-05。状态：OPEN（知悉项）。

## D-024 — FP 判定与"首字母"错误（过程更正）

- 事实：`build_phase1_data.py` 早先用 `dt[0] == "f"` 判定浮点，使 `bf16`（以 `b` 开头）被误判为整数 → `mcolid/mrowid × bf16` 被错标为 `SPEC_SUPPORTED`，而 gem5 置 `UN=1`。该错误由交叉表的"规范支持但 gem5 拒绝 = 2 行"暴露。
- 决策：改为按名称集合 `FLOAT_DT = (f16, bf16, f32, f64)` 判定；重新生成后 `SPEC_SUPPORTED`×`GEM5_SUPPORTED` = 70、`SPEC_UNSUPPORTED`×`UN=1` = 30，**零冲突**。
- 说明：此为生成脚本缺陷，非规范/实现差异；期间未产生任何提交或对外结论。登记以保持记录完整。
- 决策人：OpenCode。日期：2026-12-05。状态：CLOSED。

## D-025 — 双后端对比器的方法与自测（部分关闭 G3 / D-015）

- 事实：
  - `results/phase1_dtype_probe/run/backend_compare.json` 早先由一次性内联脚本生成，**无脚本留存**，且结论 "IDENTICAL 130/130" 不可复现。
  - 新 Ruyi `llvm-objdump -d` **拒绝** Buddy `.o`（`error: 'b' is missing version number`——`.riscv.attributes` 旧式扩展属性）；旧 Ruyi `llvm-objdump`（`+boscztt,+boscztt-ame-gem5`）是本机唯一能同时读两个 `.o` 的反汇编器。
  - Buddy `.o` 含 `.eh_frame`（CFI），Ruyi `.o` 不含——不是指令差异。
- 决策：
  1. 对比 verdict **不依赖任何反汇编器**：`scripts/compare_backends.py` 用 Python 标准库解析 ELF64，取所有 `SHF_EXECINSTR` 节的原始字节，按 RISC-V 指令单位（低 2 位 `11` → 32 位，否则 16 位压缩）比较；排除 `.eh_frame` 与非 alloc 元数据。
  2. 自测**强制**：12 项（含对真实 `buddy.o` 副本翻转 1 个指令字 → 必须报 `DIFF_WORDS`；逐字节相同的副本 → `IDENTICAL`）。自测不通过则 `build_phase1_data.py` **拒绝**使用该结果。
  3. 每个探针记录 `buddy.o`、`ruyi.o`、`buddy.ll` 的 SHA-256；260 个 `.words` 文件（旧 Ruyi objdump）作为可读证据。
  4. verdict 词汇：`IDENTICAL / DIFF_WORDS / DIFF_SIZE / ONLY_BUDDY / ONLY_RUYI / MISSING_OBJECT`。
- 结果：自测 12/12 PASS；**130/130 `IDENTICAL`**（`.text` 22–50 字节逐字节相同）。
- 仍然保留的限制（与 D-020 第 4 条一致）：两个 `.o` 的来源**不对称**——`buddy.o` = 旧 Ruyi 汇编 Buddy 的 asm，`ruyi.o` = 新 Ruyi 从同一 `.ll` 生成并汇编自己的 asm。"后端一致"指**指令选择与寄存器分配结果相同**，不等于"运行正确"（后者需 Phase 2/3 的 gem5 + oracle）。另：本比较只覆盖 Buddy 的 `-O` 默认级别一次、每种 dtype 一个探针；历史 143×3 优化级别不在本轮范围。
- 决策人：OpenCode。日期：2026-12-05。状态：CLOSED（方法）；G3 对本对比器关闭，历史对比器自测仍为 `EVIDENCE_MISSING`（不改写历史）。

## D-026 — `UNSUPPORTED(UN=1)` 与 `GEM5_SUPPORTED` 的判定口径

- 依据：任务书 Phase 1 状态词汇——`GEM5_SUPPORTED`："当前 gem5 能执行"；`PASS`："在明确 contract 下运行结果通过"；"不得把编译成功等同于运行正确"。
- 当前解释：Phase 1 的 gem5 列**只**回答"tuple 是否被接受（`amestatus.UN` 位 0 是否置位）且程序正常退出"，因此取值为 `GEM5_SUPPORTED` / `UNSUPPORTED(UN=1)` / `INCONCLUSIVE`（任一阶段非 0 或无 amestatus）。**不使用 `PASS`**——`PASS` 需要 contract 与 oracle（Phase 3）。
- 替代解释：把 `UN=0` 直接记为 `PASS`。否定：`UN=0` 只说明指令执行，不说明结果正确。
- 决策：按当前解释。18 探针 reduce 快查的逐位一致只记为 `observation`，`oracle_status` 列保持 `PENDING (Phase 3 reference model)`。
- 决策人：OpenCode。日期：2026-12-05。状态：CLOSED。

## D-027 — Phase 1 的 FP16/BF16 "gem5 正确执行"项只能记为部分完成

- 依据：任务书 Phase 1："对 FP16/BF16/FP32，必须分别确认 … gem5 是否正确执行。"
- 事实：对 FP16/BF16，gather/shift/zip/scatter/id 规范即为 `SPEC_UNSUPPORTED`（packed 或非整数），gem5 置 `UN=1`——"不执行"本身是与规范一致的**正确行为**，但不存在"正确执行结果"可验证；对 FP32，本阶段 106 探针只读 `amestatus`，**未**对 FP32 结果做数值比对。唯一做了数值比对的是 reduce × {FP16,BF16,FP32} 的 18 探针快查（2 组输入）。
- 决策：`records/01_spec_and_dtype_review.md` 对该项**按指令族逐项标注**完成度——"接受性已确认；数值正确性 `PENDING`（Phase 2/3）"，不笼统写"已确认"。FP32 的数值正确性检查列为 Phase 2 的必做覆盖点。
- 决策人：OpenCode。日期：2026-12-05。状态：CLOSED（口径）；数值验证：OPEN → Phase 2/3。

## D-028 — 规范全文提取件不进 Git（与 D-017 同等对待）

- 规范原文和位置：任务书 §7.1（ln 877）"不得将公司内部工具链、**未公开 ISA 文档**、内部日志、凭据、绝对路径或未经授权的源代码推送到公共 GitHub"；§2（ln 87）"不得把内部源代码、**未公开规范**、工具链二进制、日志或凭据上传到未经授权的公共仓库"。
- 事实：`docs/_spec_extract/Ztt-v0.6.fulltext.txt`（202 页，sha256 `7d66f377a1453129be1728ad7c072ae952a254fb29f96f3ae4219183e67988ce`）是 `Ztt-v0.6.pdf`（sha256 `2314c35c…`）的**逐页全文提取**。D-017 以"Git 历史难以彻底清除"为由让 PDF 不进历史，但 `.gitignore` 只按扩展名挡住了 `*.pdf`，没有挡住其内容。
- 当前解释：全文提取在"未公开 ISA 文档"这一点上与 PDF **性质相同**（内容相同，仅容器不同），应沿用 D-017 的决定，而不是沿用 D-017 对"本机绝对路径"的宽松处理（后者本地提交允许）。本地提交虽无泄漏风险（无 remote），但 D-017 的理由是面向未来的，同样适用。
- 替代解释 A：本地仓库无 remote，先提交、推送前再脱敏。否定：与 D-017 对 PDF 的决定不一致；且 Phase 1 报告曾把该项列为"待用户决定（B4）"——若先 `git add -A`，决定就在用户作答前成为既成事实。
- 替代解释 B：提交提取件、推送时再从历史中清除。否定：D-017 原文已指出历史难以彻底清除。
- 决策：`.gitignore` 增加 `docs/_spec_extract/*.fulltext.txt`；文件本地保留、只读；说明与哈希写入 `docs/SPEC_EXTRACT.md`。`data/instruction_manifest.csv` 的 `spec_fulltext_line`/`spec_pdf_page` 与 `scripts/build_phase1_data.py` 的页脚断言读取该文件——在本机有效，在无该文件的克隆中这两列不可复核（已在 `docs/SPEC_EXTRACT.md` 注明）。语义结论所依赖的原文片段已抄录在 `docs/instruction_semantics.md`，随仓库入库。
- 过程记录：登记哈希时手打错 1 位（`…ae452…`），经与文件核对发现并改为由文件写入。登记在案。
- 决策人：OpenCode（依据 D-017 的一致解释）；用户若希望提取件入库（本地或私有仓库），可撤销本条——届时它尚未进入任何历史。日期：2026-12-05。状态：CLOSED（口径）；推送前检查项沿用 D-017（OPEN，待管理员）。

---

<!-- Phase 2 (2026-12-07 02:36 – ) -->

## D-029 — 用户决定：批准进入 Phase 2；B1–B4 按已知悉处理

- 事实：Phase 1 报告列出 B1（D-021 reduce×packed）、B2（D-023 FP reduce-add oracle 约束）、B3（F-01 历史 scatter 顺序）、B4（D-028 全文提取件不入库）、B5（批准 Phase 2）。用户回复"开始Phase2吧"（2026-12-07），未对 B1–B4 提出异议。
- 解释：B5 = 批准。B1–B4 = 用户已知悉且未反对；Phase 2 按 D-021 / D-023 / D-022 / D-028 执行。
- 替代解释：B1–B4 仍为 OPEN，等逐条确认。否定：用户在收到完整列表后直接批准进入下一阶段，逐条阻塞与用户意图不符。
- 保留：B1、B2 涉及 oracle 范围，若用户后续提出异议，受影响的用例在 Phase 3 调整（Phase 2 只产出用例规格，不产出判定）。
- 决策人：用户（B5）；OpenCode 登记 B1–B4 状态。日期：2026-12-07。状态：CLOSED。

## D-030 — Phase 2 的范围：用例规格 + 编译/运行证据，不做数值判定

- 规范原文和位置：任务书 §4 Phase 2（ln 330–467）："为每条指令建立 test plan……每条测试用例至少包含 `case_id`…`status`"；输出 `docs/test_strategy.md`、`data/coverage_matrix.csv`、`data/test_case_manifest.jsonl`、`records/02_test_design.md`。§18 Phase 2 补充（ln 1290–1303）：每个用例新增 `mlir_sha256`…`owner_release_status`。Phase 3（ln 469–498）才建 reference model 与 oracle。
- 当前解释：Phase 2 交付**可执行的用例规格**（含输入字节、期望行为的文字/算式描述、coverpoints、legality），并为满足 §18 把每个用例**实际生成、过双后端编译链、链接、在 gem5 上执行一次**，以取得各项哈希与状态。Phase 2 **不**用参考模型判定数值对错；gem5 一栏只记录"是否执行/是否 trap/amestatus/输出字节"，判定留给 Phase 3。
- 替代解释 A：Phase 2 只写文档，不执行。否定：§18 要求的 `mlir_sha256`/`buddy_object_sha256`/`backend_compare_verdict`/`gem5_status` 只有真正编译运行后才有，写不出来只能填 `NA`，违背"每个 case 绑定双后端证据"。
- 替代解释 B：Phase 2 顺带写参考模型并判定。否定：任务书把 oracle 明确放在 Phase 3，且要求"每个 Phase 结束停止等待确认"；提前判定会绕过 Phase 3 的 gate。
- 决策：按当前解释。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-031 — scatter 重复索引不是 `SPEC_UNCLEAR`：规范已定义确定顺序

- 规范原文和位置：§6.113–6.116（fulltext ln 4061、4094、4127、4161）："Source elements are processed in **ascending logical row-major order**. The first contribution to a destination coordinate reads that coordinate's pre-instruction md value; a later contribution to the same coordinate reads the result **staged by the preceding contribution**. ms1 and ms2 retain their pre-instruction source values throughout." add 另有："every binary addition is rounded to Md[md] before its result is used by a later contribution to the same destination coordinate."
- 任务书原文：§4.2.4（ln 460）："重复索引场景必须依据规范定义累积/冲突语义。若规范未定义并发冲突顺序，不得假定固定执行顺序；将该场景列为 `SPEC_UNCLEAR`，先做规范澄清。"
- 当前解释：规范**已经**定义了冲突顺序（升序行主序 + 前一贡献的暂存结果），因此重复索引场景是**确定的**，`legality = LEGAL`，期望行为可精确写出；oracle 必须按该顺序逐贡献累加（整数：模 2^32；FP：每步舍入到 `Md[md]`）。不触发任务书的 `SPEC_UNCLEAR` 分支。
- 替代解释 A：任何重复索引都列 `SPEC_UNCLEAR`。否定：任务书的条件是"**若**规范未定义"，而此处已定义。
- 替代解释 B：实现可以按任意顺序处理重复贡献。否定：与原文"ascending logical row-major order……reads the result staged by the preceding contribution"直接矛盾；该句正是为了消除顺序自由度。
- 证据：原文；gem5 源码 `zttExecuteScatter` 逐行主序循环（`ztt_arith.isa` 2014–2160 一带，Phase 1 只读核对）。
- 对 oracle 的含义：整数 scatadd 的重复索引结果与顺序**无关**（模加可交换），但 FP scatadd 的结果**与顺序有关**（每步舍入）→ FP 重复索引用例必须按规范顺序建模，且可用于区分"是否逐步舍入"。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-032 — `ms1 == ms2` 的 Illegal Instruction 用例无法经 Dialect 路径构造

- 规范原文和位置：§6.28/6.29/6.110/6.111（fulltext ln 2065、2098、3970、4002）："ms1 and ms2 must name distinct M registers; an equal pair raises an Illegal Instruction exception before any register is read or written." §6.1.1：仅由编码字段决定的约束 → Illegal Instruction（第 2 级），先于 dtype 检查。
- 事实（本轮实测，`/tmp/opencode/p2_alias_probe/alias.mlir`）：MLIR 中给 zip 的两个操作数传**同一个 SSA 值**（`ame.mcolunzip.ew %x, %x`），`buddy-opt` verify/lower rc=0，intrinsic `llvm.riscv.ztt.mcolunzip.ew(%3, %3)`；Buddy 与 Ruyi 两个后端都把它物化为**两个不同的物理寄存器**（`mcolunzip.ew m0, m1`，m1 由 `mls.1r` 重新加载）。即：后端不会生成 `ms1 == ms2` 的编码。历史负向清单 N21（`operand_alias`）的 `expect_stage` 也为 `-`。
- 当前解释：该约束针对**编码字段**（寄存器编号），而 Dialect → LLVM → 后端这条链没有表达"同一寄存器号"的手段；寄存器分配器不会把两个操作数分到同一寄存器。因此**在不得手写机器码、不得修改工具链的前提下，该 Illegal Instruction 用例不可构造**。
- 替代解释 A：在汇编层手写 `.word`/`.insn` 构造该编码再链接运行。否定：这绕过了被测的 Dialect 路径（任务书的对象是 Dialect 工具链，不是手写汇编），且属于"自行构造工具链不产生的输入"——若要做应单列为**手写汇编专项**并由用户决定，不在 Phase 2 默认范围。
- 替代解释 B：用 `llvm.inline_asm` 在 MLIR 内嵌该指令。否定：同 A；且 intrinsic/内联汇编混合会改变"双后端对比"的含义。
- 决策：在用例清单中登记该 coverpoint，`legality = ILLEGAL`（规范层），`status = NOT_CONSTRUCTIBLE_VIA_DIALECT`，`priority = P3`，并在 `02_test_design.md` 列为证据缺口；**不**记为"已覆盖"。同值不同寄存器的 zip（`m0, m1` 内容相同）作为**合法**用例覆盖（规范允许，结果确定）。
- 附带发现（供用户知悉）：两个后端对"同一 SSA 值用作两个操作数"的处理一致——都重新物化到第二个寄存器，代码字节是否相同由 Phase 2 的双后端对比给出。
- 决策人：OpenCode；A/B 两个替代方案是否另立专项 → **待用户决定**。日期：2026-12-07。状态：CLOSED（Phase 2 范围内）；OPEN（手写汇编专项）。

## D-033 — FP reduce-add 的 Phase 2 用例分两类：顺序无关（可精确判定）与顺序相关（仅记录）

- 规范原文和位置：§6.100/6.101（ln 3695–3723 一带）："For a standard floating-point destination, the converted elements … are the leaves of an **implementation-defined association tree**. Every tree node adds two Md[md] values, rounds the result to Md[md]…For every other accepted destination, the first converted element initializes the running result and the remaining converted elements are consumed in ascending row-index order."
- 关联：D-023（Phase 1 登记，B2 已知悉）。
- 当前解释：FP reduce-add 用例按输入是否使**所有结合顺序结果相同**分两类：
  - **A 类（顺序无关）**：输入使任意结合树得到逐位相同的结果（例：小整数精确和；全部为同一符号的零；含 NaN 的列——任一顺序都得 canonical qNaN）。这类用例 Phase 3 可**精确判定**。
  - **B 类（顺序相关）**：输入使不同结合顺序产生不同舍入结果（例：大幅值与小幅值混合、`1e8 + (-1e8) + 1` 型）。这类用例 Phase 3 **不判定单一期望值**，只记录 DUT 输出，并校验它属于"全部合规结合顺序的结果集合"（Phase 3 用穷举 5 种二叉树形状计算集合）；集合外才判 FAIL。
- 替代解释：给 B 类设固定容差。否定：任务书 Phase 3 原文"不得用过窄容差误报……不可仅为消除 FAIL 而调大容差"；且规范未给数值误差预算，容差无来源。
- 证据：Phase 1 快查 18 探针（仅 A 类输入）960/960 一致——不能据此推断 gem5 的结合顺序。
- 整数 reduce-add（i32/u32）：规范确定（首元素初始化、升序消费、模 2^32），Phase 3 精确判定，不分两类。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED（Phase 2 分类口径）；B 类的集合校验实现 → Phase 3。

## D-034 — shift / zip / reduce 三族不设 dtype 负向用例（Phase 1 的 UN 探针即为其证据）

- 规范原文和位置：§6.27/6.109（shift）与 §6.28/6.29/6.110/6.111（zip）："Packed datatypes are unsupported"；§6.100–6.105（reduce）未写 packed 限制（D-021 判为支持）。dtype 违规一律走 unsupported-datatype-tuple（UN），**不是异常**。
- 当前解释：在本机（unit=32）上，shift/zip/reduce 对 i32/u32/f32 的全部组合都是规范支持的；唯一非法的 dtype 情形是 16 位 packed 类型（FP16/BF16/Int16）用于 shift/zip。这类"packed 用于 1D 非 reduce 指令 → UN=1"的行为已由 Phase 1 的 30 个 gem5 探针实测（`results/phase1_dtype_probe/gem5/full/`，30/30 UN=1，与规范零冲突）。Phase 2 不重复生成这些负向用例，而是在覆盖矩阵中把对应 coverpoint 的证据**引用**到 Phase 1 的探针。
- 替代解释：Phase 2 为 shift/zip 各补 FP16/BF16 负向用例。否定：与 Phase 1 证据完全重复（同一 MLIR 结构、同一 descriptor、同一 gem5 模型），只增加运行量不增加信息；任务书要求"降低组合爆炸"。
- 注意：reduce **没有** packed 负向（packed 对它合法）；zip 的 `ms1==ms2` Illegal Instruction 不可经 Dialect 构造（D-032）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-035 — 用例的 `status` 词汇与 Phase 2 结束时的取值

- 任务书 §8（ln 911 一带）与 Phase 6 定义 case 状态：\`PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN\`；§6.3 要求"不得把 UNSUPPORTED/NOT_RUN/INCONCLUSIVE 写成 PASS"。
- 当前解释：Phase 2 **不做数值判定**（D-030），因此 Phase 2 结束时**任何用例都不得为 PASS**。取值口径：
  - \`DESIGNED\`：已生成、尚未编译/执行；
  - \`COMPILED_RUN\`：双后端编译成功、gem5 执行完成、输出了 OUT 行与轨迹命中（**仅表示证据齐备，不表示正确**）；
  - \`COMPILE_FAIL_BUDDY\` / \`COMPILE_FAIL_RUYI\`：某后端编译失败（记录阶段）；
  - \`RUN_FAIL\`：gem5 未正常退出 / 未命中目标指令 / 无 OUT；
  - \`NOT_RUN\`：未执行；
  - 负向用例另有 \`UN_OBSERVED\`（amestatus.UN=1 已观测，**不是** PASS；PASS/FAIL 判定属 Phase 3）。
  \`PASS/FAIL/INCONCLUSIVE\` 由 Phase 3 的 oracle 写入。
- 替代解释：Phase 2 直接把"gem5 输出与手算期望一致"写成 PASS。否定：Phase 2 没有独立参考模型（Phase 3 才建），手算不是 oracle；且会把"编译成功"与"正确"混为一谈。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-036 — P1-4 修正：packed 索引元素类型（Int16 / Uint8，本机 unit=32）对 gather/scatter 是 `SPEC_UNSUPPORTED`

- 规范原文和位置：§6.25（fulltext ln 1993–1994）：**"md, ms1, and ms2 each contain exactly one logical square. Packed datatypes are unsupported."** Md[ms2] shall be an integer datatype；随后（ln 1996–1998）"The low 32 raw bits of each ms2 index element form an unsigned U32 value; higher element bits are ignored, and an element narrower than 32 bits is zero-extended." §6.107、§6.113–6.116 同构。
- Phase 1 的记录（P1-4）："索引 dtype 只测 i32/u32；规范允许任意整数（含 <32 位零扩展）→ 覆盖边界，Phase 2 视范围决定"。
- 当前解释（修正）："Packed datatypes are unsupported" 这一句适用于**全部三个操作数**，包括索引操作数 ms2。在本机（AME_UNIT_DATATYPE_SIZE=32）上，Int16 与 Uint8 是 packed（pack_factor 2 / 4），因此它们作为索引矩阵是 **unsupported datatype tuple → UN=1，目的不写**。"an element narrower than 32 bits is zero-extended" 描述的是**非 packed 的窄整数**（例如 unit=16 实现上的 Int16、unit=8 上的 Int8）如何形成 U32，不是对 packed 索引的许可。
- 证据（本轮实测，`/tmp/opencode/p2_idxdt/`，MLIR `!llvm.target<"riscv.ztt.matrix", i16|i8, 4, 4>` 作索引）：Dialect verify/lower/translate/llc 全部 rc=0（即 Dialect 层**可以构造** packed 索引），生成 `mcolgather.ew m0, m1, m2`；gem5 执行：**i16 → AMESTATUS=0x1，u8 → AMESTATUS=0x1**，dst 16 格全部保持 sentinel `deadbeef`（目的未写）。与规范一致，零冲突。
- 替代解释 A：窄索引类型合法，"零扩展"即其语义。否定：与同段第一句"Packed datatypes are unsupported"直接矛盾；且 gem5 实测 UN=1。
- 替代解释 B：本机无法构造"非 packed 的窄整数索引"，因此"窄于 32 位零扩展"这一 coverpoint 在本机 **不可构造**（unit=32 下不存在非 packed 的 <32 位整数类型）。**采纳为事实记录**：该 coverpoint 标 `NOT_CONSTRUCTIBLE_ON_UNIT32`，不记为已覆盖。
- 决策：Phase 2 中 gather/scatter 的 i16 / u8 索引用例全部改为**负向用例**（`legality=ILLEGAL`，`oracle=AMESTATUS_ONLY`，期望 UN=1 且目的不写），coverpoint 归入 `IDX_DTYPE`（索引 dtype 广度：i32/u32 合法；i16/u8 为 packed → 不支持）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-037 — Buddy 对象链接失败时回退到 Ruyi 对象链接 + gem5（`gem5_backend=Ruyi-LLVM`），两种链接状态分别记录

- 现象：Phase 2 首次全量试运行（1258 例）中 **3 例**（`R7-mcolshift_ew_x-i32.random0`、`R7-mcolshift_ew_x-u32.random0`、`R7-mrowshift_ew_x-f32.random0`）Buddy 对象**链接失败**：`ld.lld: error: buddy.o:(function probe_mcolshift_ew_x: .text+0x10): relocation R_RISCV_HI20 out of range: 524289 is not in [-524288, 524287]; references '.LCPI0_0'`。
- 根因（只读分析 `buddy.s` / `ruyi.s` / `link.ld`）：这 3 例的随机 64 位 shift 标量无法由 `lui/addi/slli` 序列在少量指令内合成，llc 把它放进常量池 `.LCPI0_0`。**Buddy-llc**（历史管线 `-mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5`，无 `-mcmodel` → 默认 small code model）生成**绝对寻址** `lui a3, %hi(.LCPI0_0)` / `ld a2, %lo(.LCPI0_0)(a3)`，需要 `R_RISCV_HI20`（±512 KiB）；`link.ld` 把常量池放在距 `.text` 524289 字节处 → 超范围。**新 Ruyi**（`-mcmodel=medany`）生成 PC 相对 `auipc a3, %pcrel_hi(.LCPI0_0)` → 正常链接。能链接的随机 shift（如 383583363）是因为该值可被指令序列合成，未进常量池。
- 当前解释：这是 **Buddy-llc 默认 code model 与历史 `link.ld` 布局的交互**，不是规范问题、不是 Dialect 问题、不是这 3 个 shift 值的语义问题（规范只看低 32 位）。不修改历史管线（`pilot/run.sh` 的 llc 参数不加 `-mcmodel`），不修改 `link.ld`。
- 替代解释 A：给 Buddy-llc 加 `-mcmodel=medium`。否定：偏离被冻结的历史编译管线，且会改变所有 1258 例的 Buddy 机器码基线。替代解释 B：把这 3 例标 `LINK_FAIL` 结案。否定：Ruyi 对象可链接可运行，有证据可用，不应用"未运行"掩盖。替代解释 C：改随机 shift 的生成约束避开常量池。否定：随机 64 位标量正是 `SHIFT_LOW32` coverpoint 的要义。
- 决策：runner 的链接阶段**先试 Buddy 对象**（历史路线，`gem5_backend=Buddy-LLVM`）；若链接失败且 Ruyi 对象已编译，则用**同一旧 Ruyi 链接器与同一链接参数**链接 Ruyi 对象并上 gem5，`gem5_backend=Ruyi-LLVM`。result.json 同时保留 `buddy_link_status=FAIL`（含 lld 错误原文）与 `ruyi_link_status=OK`；按 §16.2，**不得**声称 Buddy ELF 完成了 gem5 验证。status 仍按 D-035 取 `COMPILED_RUN`（证据齐备），`gem5_backend` 字段是区分依据。
- 证据：`/tmp/opencode/p2_run_fb/`（scratch）；正式证据见 Phase 2 正式运行目录。Ruyi 对象与旧 Ruyi 链接器 ABI 兼容（`rv64gc_xame` 对象被 `rv64gcv_boscztt` 链接命令接受，rc=0）。
- 后续（Phase 3+ 待定）：是否把这 3 例的 Buddy 侧机器码对比结果单独标注（`backend_compare_verdict` 仍可比，两 `.o` 都在）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED（实现）；用户知悉即可。

## D-038 — Phase 2 的 harness 健全性检查不等于 oracle 判定

- 背景：runner 首版把 check.c 的调用顺序 `(out0, src, indices)` 与 MLIR 签名 `(src, indices, out0)` 分别推导，导致 gather 的三个指针**轮转错位**（dst 寄存器读到 indices、src 读到 sentinel、结果写到 `in_indices`），而所有阶段 rc=0、status=COMPILED_RUN——**编译成功 ≠ 运行正确**的活例子。
- 当前解释：Phase 2 虽不做数值判定（D-030），但必须对**harness 自身**做健全性核对，否则 1258 例的证据全部无效。采取的做法：(a) 签名单一来源 `probe_params()`，MLIR 与 check.c 都从它派生；(b) 每族抽样 1–3 例，把 OUT 解码后与规范语义的**直觉预期**对照（id 的 0..3 广播、shift 的补零方向、zip 的交错与 round-trip 还原、reduce 的每线归约与 packed 双方块、scatter 的 `D[idx[i,j], j]` / `D[i, idx[i,j]]` 坐标）；(c) 自动化交叉核对（PC 匹配、输入完整性、owner 状态、LEGAL 用例 UN=0、ILLEGAL 用例 UN=1、DUT 命中恰 1 次、app exit）。
- 替代解释：这些抽样对照就是 oracle，可据此写 PASS。**否定**：抽样 + 人眼 + 直觉不是独立参考模型，Phase 3 才建 oracle；Phase 2 任何用例不得为 PASS（D-035）。
- 顺带修正：scatter 的 `expected_behavior` 文本曾把坐标写反（`D[idx[i,j], i]`），对照 §6.113 Operation 原文 `D[idx[i,j], j] += A[i,j]` 后改正；`staged_rounding` / `max_chain` 的"四个贡献落到同一坐标"在 col 方向应取行 0 的 4 个元素、row 方向应取列 0 的 4 个元素，已按方向分别构造。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-039 — 多函数对象的段级机器码对比把"函数对齐填充差异"判为 DIFF_SIZE；增加函数级（STT_FUNC）对比层

- 现象：Phase 2 正式运行（1258 例）用 Phase 1 的 `scripts/compare_backends.py` 段级对比，结果 **1258/1258 `DIFF_SIZE`**（`.text` 58 vs 54），而 Phase 1 的 130 个探针是 130/130 `IDENTICAL`。
- 根因（只读分析 `buddy.o` / `ruyi.o` 的反汇编与符号表）：两后端对**同一 `.ll`** 生成的**所有真实指令逐字节相同**。差异全部是**函数间对齐填充**：Buddy-llc 把函数对齐到 4 字节，在 `ame_test_acquire` 的 `c.ret`（2 字节）后插入 2 字节 `nop`（`0x0001`），并补齐 `.text` 尾部；Ruyi 对齐到 2 字节，不填充。Phase 1 的 `.o` 只含**一个**函数（`probe_*`，ownership helper 未编入对比对象）→ 无函数间填充 → IDENTICAL；Phase 2 的 MLIR 按 §17 含 ownership helper → `.o` 有 3 个函数 → 出现填充差异。
- 当前解释：段级对比的 `DIFF_SIZE` 在多函数对象上**不能区分手指令差异与对齐差异**。这不是后端语义差异，也不改变 Phase 1 的结论（单函数对象无此问题）。
- 决策：`compare_backends.py` **新增函数级对比层** `compare_functions()`（按 ELF 符号表的 `STT_FUNC` 符号切出 `st_size` 字节，逐函数比较，天然不含对齐填充），每条记录同时保留段级 `verdict` 与函数级 `func_verdict`，JSON 中分别汇总。原段级方法与结论**原样保留**，不改写历史。函数级层自测 3/3：(a) 对 `ruyi.o` 副本翻转 probe 内一个字 → `DIFF_FUNC`；(b) 原始对象对 → `IDENTICAL`；(c) 与 Phase 1 单函数对象比 → `MISSING_FUNC`。
- 结果：函数级 **1255/1258 `IDENTICAL`**，3 例 `DIFF_FUNC`（各差 1 条指令）——恰为 D-037 的 3 个 shift 常量池用例（Buddy `lui %hi(.LCPI0_0)` vs Ruyi `auipc %pcrel_hi(.LCPI0_0)`）。同一根因同时解释了机器码差异与 Buddy 侧链接失败。
- 替代解释：把段级 `DIFF_SIZE` 直接当作"后端机器码不一致"上报。否定：会掩盖 1255 例指令完全一致的事实，且与 Phase 1 结论表面矛盾而无解释。
- 口径：`IDENTICAL`（任一层级）只证明两后端对同一 IR 的机器码相同，**不等于** gem5 语义正确（§16.2）；Phase 2 的 status 不因此改变（D-035）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-040 — Phase 2 结束时 manifest 的 §6 `status` 取 `INCONCLUSIVE`；Phase 2 执行词汇放 `phase2_status`

- 规范原文：任务书 ln 723「case 状态：PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN」；ln 308「`INCONCLUSIVE`：环境、oracle 或执行原因无法判定」；ln 1407「不将 `UNSUPPORTED`、`NOT_RUN`、`INCONCLUSIVE` 伪装为 PASS」。
- 当前解释：Phase 2 不建 oracle（D-030），但 1258 例已在 gem5 上**实际执行**并采集完整证据——取 `NOT_RUN` 不实（已运行）；取 `PASS` 违反 D-035；`INCONCLUSIVE` 的定义"oracle … 无法判定"精确描述当前状态（oracle 未建）。
- 替代解释 A：用自造词 `DESIGNED` / `COMPILED_RUN` 作 §6 `status`。否定：不在规范词汇内，下游统计（§19 的 PASS/FAIL/INCONCLUSIVE 计数）无法消费。替代解释 B：全部 `NOT_RUN`。否定：与运行证据矛盾。
- 决策：`data/test_case_manifest.jsonl` 的 `status` 字段按 §6 词汇取值：已执行用例（Phase 2 词汇 `COMPILED_RUN` / `UN_OBSERVED`）→ **`INCONCLUSIVE`**，`status_reason` 写明"oracle not built yet (Phase 3)"；若 Phase 2 词汇为 `NOT_RUN` / `*_FAIL` → `NOT_RUN`。设计期词汇 `DESIGNED` 移入 `design_status`；Phase 2 执行词汇保留在 `phase2_status`（D-035）。`tests/phase2/.../case.json` 内的 `status=DESIGNED` 是设计产物原值，**不改写**，以 `scripts/build_phase2_data.py` 的映射为准。
- 负向用例（20 例）同样 `INCONCLUSIVE`：观察到 UN=1 是预期行为的**观察**，不是 oracle 判定；Phase 3 用 `AMESTATUS_ONLY` oracle 判定。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-041 — shift 用例 coverpoint 元数据修正（INT64_MIN → `SHIFT_ZERO`；随机用例按实际 c 分类）；scatter `tie_signed_zero` 描述按 add/max 区分

- 现象 1：`R7-m{col,row}shift.ew.x-<dt>.s_-9223372036854775808`（6 例）的 `boundary_category` 写 "low 32 bits = 0 -> INT32_MIN"（自相矛盾），coverpoint 标 `SHIFT_OUT + SHIFT_INT32_MIN`。规范 §6.27：c = rs1 **低 32 位**有符号解释；INT64_MIN 的低 32 位 = 0 → **c = 0（恒等）**。gem5 实测输出与 `s_0` 逐字相同、`amestatus=0`——**实现正确，设计元数据错误**。
- 现象 2：随机 shift 用例（12 例）coverpoint 硬编码 `SHIFT_OUT`，但随机 c 可能落在 `[-N, N)`。
- 现象 3：scatter `f32.tie_signed_zero`（4 例）的 `boundary_category` 对 max 指令也写成 add 的公式。
- 当前解释：三处均为**纯元数据错误**；输入字节、MLIR、check.c、case_id、运行证据全部不受影响（重新生成后 MLIR/check.c/inputs.json **0 字节差异**，已逐文件比对）。
- 决策：修正 builder（并在 builder 内加断言：`c==0 ⇔ SHIFT_ZERO`、`|c|≥N ⇔ SHIFT_OUT`；随机用例按实际 c 计算 coverpoint；`note` 写出 rs1 原值与 c），重新生成 case.json，同步到 `tests/phase2`（设计真值）与运行目录副本（`result.json` 不含这些字段，无需改）。运行目录副本与设计真值逐文件一致（0 差异）。修正后 coverpoint 87/87 仍 COVERED；`SHIFT_INT32_MIN` 现在精确地只由 6 个真正的 INT32_MIN 用例命中。
- 替代解释：不修正，在文档里加注。否定：coverpoint 是 Phase 3 oracle 与变异测试的选择依据，错的 coverpoint 会让 `SHIFT_ZERO`/`SHIFT_OUT` 的"覆盖"声明失真。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-042 — Phase 2 不含数值期望：`json_expected_match` 记 `N/A`，不伪造数值期望

- 规范原文和位置：任务书 Phase 3「比较 Oracle 与历史 JSON expected」「不得通过修改 expected values 使测试通过」；§6 ln 1407「不将 … 伪装为 PASS」。
- 事实：`tests/phase2/cases/**/case.json` 只有 `expected_behavior`（文字）、`oracle_method`、`boundary_category`、`note`——**0 / 1258** 例有数值期望输出。
- 当前解释：没有可比较的数值历史期望。字段 `json_expected_match` 对全部 1258 例取 `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2`；交叉核对改为「Oracle 逐条核对文字期望中可机器核验的具体声明」（`tests/reference/check_prose_claims.py`）。
- 替代解释 A：用 gem5 实际输出回填一份"历史期望"再与 Oracle 比。否定：这是用 DUT 生成 expected（任务书禁止），且制造"两个独立来源一致"的假象。替代解释 B：按文字期望手写数值常量。否定：1258 例手写常量无独立来源，且与 Oracle 同源。
- 证据：`records/WORKLOG.md` 子任务 3；`data/oracle_comparison.phase3.csv` 的 `json_expected_match` 列。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-043 — FP reduce-add 的允许集合 = 固定叶序的 5 棵二叉树；叶序可变作为更宽集合只用于 INCONCLUSIVE

- 规范原文和位置：§6.100（ln 3695–3723）"the converted elements A_D[k,j], for k = 0 .. N-1, are the leaves of an implementation-defined association tree. Every tree node adds two Md[md] values, rounds the result to Md[md]…"；§6.2.3（ln 1310–1313）"does not override the implementation-defined product and accumulation behavior"。
- 当前解释：叶子按 k = 0..N−1 列出，只有**树形**是 implementation-defined。4 叶二叉树共 Catalan(3) = 5 种；每个节点按目的 dtype RNE 舍入。允许集合 S = 5 棵树结果之集。S 为单值时该规则退化为精确比较——这是数据性质，不是放宽。
- 替代解释：叶序也可变（24 排列 × 5 树形）。规范没有明文禁止。处理：同时计算宽集合 S_wide；实际值 ∉ S 但 ∈ S_wide → **INCONCLUSIVE**（解释分歧），不判 FAIL 也不判 PASS。1258 例中 0 例触发。
- 替代解释 B：对顺序相关用例设数值容差。否定：D-033 已否定；规范无数值误差预算。
- 证据：138 例 FP reduce-add 全部计算 5 棵树；唯一非单值例 `R7-mreduceadd_col-bf16.add_order_dep` 的集合 {0, 1.0, 2.0} 用精确分数 + 独立 RNE 编码器复算一致（WORKLOG 子任务 3/4）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED（叶序问题留待 Phase 4 用真正顺序相关的数据观察）。

## D-044 — Phase 2 的 `oracle_method` 分类不可作为 Oracle 依据；Oracle 对全部 138 例 FP reduce-add 计算集合

- 事实：Phase 2 标 `oracle_method=FP_ASSOC_SET`（"顺序相关"）的 18 例中，**17 例**在 5 棵树下结果全同；标 `EXACT_BITWISE` 的 120 例全部单值。真正非单值仅 1 例（bf16 col `add_order_dep`）。Phase 2 分类是设计期声明，未实际计算（D-033）。
- 当前解释：Oracle 不信任 Phase 2 标签，对所有 FP reduce-add 用例计算集合（成本可忽略），`comparison_method` 一律 `FP_ASSOC_SET`，并在 `detail` 中记录 `set_size_max` / `lines_with_nontrivial_set`。
- 影响：Phase 4 若要用"顺序相关"数据区分结合树，现有 `add_order_dep` 输入（f16/f32 及全部 row 方向）**无效**，需新设计（见 `records/03_oracle_validation.md` §7）。
- 决策：Phase 2 标签不改写；Phase 3 manifest 保留两列并列。决策人：OpenCode。日期：2026-12-07。状态：CLOSED（记录）；新用例设计 → Phase 4。

## D-045 — Phase 2 文字期望错误：`same_value` zip/unzip 的 "[inputs identical -> outputs identical]"

- 规范原文和位置：§6.28/6.29（及 §6.110/6.111）：zip 的 ms1 装 A、B 的**前半**，ms2 装**后半**（`ms1[i,2j]=A[i,j]; ms1[i,2j+1]=B[i,j]; ms2[i,2j]=A[i,N/2+j]; …`）。
- 事实：`R7-m{col,row}{zip,unzip}_ew-i32.same_value` ×4 的 `expected_behavior` 末尾写 "[inputs identical -> outputs identical]"。A == B 时 ms1 与 ms2 **不相等**（各装 A 的不同半部，每个元素与自身交错）。
- 证据：Oracle 与 gem5 输出一致（如 col zip A=[0x101..0x404] → ms1=[101,101,102,102,…]，ms2=[103,103,104,104,…]）。`check_prose_claims.py` 对该文字形式报 4 FAIL（预期），对规范形式报 4 PASS。
- 当前解释：Phase 2 文字声明错误；输入/MLIR/check.c/gem5 结果均正确且有价值（它检验的是 A==B 的交错复制）。决策：**不改 Phase 2 文件**；Phase 3 报告与 `check_prose_claims.py` 注释记录。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-046 — 负向用例"md 未写"的证据 = OUT0 等于探针加载进 md 的像；该像从 check.c / case.json 读出并交叉核对

- 规范原文和位置：unsupported-datatype-tuple contract（Phase 1 判定口径见 D-026）：UN=1、md 不写、无 trap。
- 事实：探针 MLIR 恒为 `%dst = mls.rm <mem>; %r = op %dst …; mss.rm %r, out0`。scatter 的 `<mem>` 是独立内存操作数 `in_dst`（= case.inputs.dst）；其余指令 `<mem>` 是 `out0` 自身（初值哨兵 0xDEADBEEF，Phase 2 也记为 case.inputs.dst）。
- 发现：harness 初版对 gather/id 负向例因 `pre=None` 使 md 检查恒真（空检查）。修正：从 `check.c` 解析 `out0[16]` 初值；若 case.inputs.dst 存在且非 scatter，必须与哨兵相等，否则拒绝判定（抛错→不 PASS）。
- 替代解释：硬编码哨兵 0xDEADBEEF。否定：手写常量违反"不手打常量"规则，且哨兵若变化会静默失效。
- 结果：20/20 负向例 6 项检查均为真实证据；100/100 注入的契约破坏被检出。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-047 — Oracle 的解释项 E1–E10 登记（canonical NaN 位模式、zero(Md)、semantic-zero、源→目转换等）

- 规范原文和位置：见 `docs/oracle_policy.md` §5 每条 E-item 的引文（§6.2.3 ln 1313–1316；§6.25 ln 1996–2000；§6.100 ln 3695–3723；§6.102/6.104/6.115 ln 3595–3856；§6.113–6.116 ln 4132–4211）。
- 当前解释（摘要）：E1 canonical qNaN 取 RISC-V 约定（f32 7FC00000 / bf16 7FC0 / f16 7E00）——规范只给名称；**证据**：466 个 FP 算术例中 DUT 产生的 NaN 0 例非 canonical。E2 `zero(Md[md])` = 全零位。E4 "No semantic-zero term" = 树只由 N 个输入构成，`[-0]*4 → -0`；证据仅 3 例（col 方向），row 方向无用例。E5/E6 混合 dtype 不可区分（Phase 2 无此类用例）。E7 每节点在目的精度 RNE，无 FP32 中间。E8 溢出 → ±Inf（描述符 Inf=1）。E9 见 D-042。E10 见 D-046。
- 替代解释：见 policy 表各行的 Alternative 列。
- 决策：按 policy 采用；若 DUT 与采用读法不符，先判 FAIL 再调查，**不放宽**。决策人：OpenCode。日期：2026-12-07。状态：CLOSED（E3 叶序、E4 row 方向、E5/E6 留待后续数据）。

## D-048 — Phase 4 的 dtype 矩阵输出到 `data/datatype_support_matrix.phase4.csv`；Phase 1 矩阵原样保留

- 规范原文和位置：任务书 Phase 4「输出：…`data/datatype_support_matrix.csv`…」；§2 保护规则「不得修改历史文件」。
- 事实：`data/datatype_support_matrix.csv` 是 Phase 1 的提交产物（commit bff2e4c，106 行，受保护）。任务书 Phase 1 与 Phase 4 把同一路径列为两个阶段的输出。
- 当前解释：Phase 4 不覆盖该文件；生成 `data/datatype_support_matrix.phase4.csv`：逐行继承 Phase 1 的 106 行（`spec_support` 等列原样继承、不重判），增量添加 `phase4_*` 列（逐阶段 lower / translate / llc / assemble / ruyi_ir / ruyi_asm / link / gem5 状态、gem5 后端、函数级后端对比、Oracle 判定、证据路径）。
- 替代解释：直接追加列到原文件。否定：违反历史文件保护规则，且会改写 Phase 1 的 `oracle_status = PENDING` 历史记录。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-049 — Phase 4 复用 Phase 2 的 runner 与探针模板（import，不修改）；策略库独立

- 规范原文和位置：§18「从同一份 MLIR 生成同一份 .ll；分别运行 Buddy 和 Ruyi 编译；比较机器码并记录差异分类；按已确认的 gem5 Profile 选择一个明确的 ELF 后端执行」；Phase 4「针对 AME 指令实现独立策略库」。
- 事实：`src/runner/run_phase2.py` 只依赖 `--cases` / `--run` 参数，不绑定 Phase 2 生成器，已实现 §18 的全部双后端步骤；`gen_cases.render_mlir / render_check_c / OWNERSHIP_MLIR` 是纯函数。
- 当前解释：Phase 4 生成器 `gen_stress_cases.py` **import** 这些渲染函数（保证探针与 Phase 1/2 逐字同模板），runner 原样复用；**输入完全来自新的独立策略库** `stress_policies.py`（不复用 Phase 2 的 case_builders 模式）。Phase 2 文件零修改。
- 副作用：runner 的 `run_id` 前缀硬编码为 `r7-p2-`（不修改它）。Phase 4 的记录以**目录名**（`results/phase4_runs/<name>`）+ `run_meta.json` 标识，报告中注明此前缀仅为 runner 的历史命名。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-050 — Phase 4 的 SPEC_UNCLEAR 格：本轮范围内为 0；SPEC_UNSUPPORTED 格只做有限负向、不计语义 FAIL

- 规范原文和位置：Phase 4 第 2–4 步；§6.25 ln 1993「Packed datatypes are unsupported」；§6.27 同；§6.29 ln 2001–2006 同；§6.26/6.108「destination datatype must be a supported integer datatype」。
- 事实：Phase 1 矩阵 106 行中 SPEC_SUPPORTED 76、SPEC_UNSUPPORTED 30、SPEC_UNCLEAR 0。gather/shift/zip/unzip/scatter × FP16/BF16 与 id × FP32/FP16/BF16 均为规范**明文**不支持（packed / 非整数）。
- 当前解释：Phase 4 对 76 个 SPEC_SUPPORTED 格做正向 stress 测试 + Oracle 判定；30 个 SPEC_UNSUPPORTED 格在矩阵中记 `NOT_RUN_PHASE4 (SPEC_UNSUPPORTED: limited negative check only)`——其 UN=1 证据沿用 Phase 1 探针与 Phase 2 的 20 个负向用例（均已 Oracle 契约判定），**不重跑、不计语义 FAIL**。SPEC_UNCLEAR = 0 → 第 4 步「暂停正式判定并记录」在本轮无触发对象，如实记录。
- 替代解释：为 30 个 UNSUPPORTED 格再生成 stress 负向用例。否定：任务书写明「有限负向 verifier/backend 检查」，Phase 1/2 已覆盖每个格至少一次 UN=1；重复运行不增加信息。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-051 — `reduction_adversarial` 必须对 row 与 col 两个方向都对抗（M[i][j] = seq[(i+j) mod 4]）

- 事实：策略首版按行写 [B, 1, 1, −B]；对 `.col` 归约每列的 4 个元素处于同一 j，是 4 个相同的数 → 顺序无关，col 方向的 6 个格全部退化为单值集合。
- 当前解释：对抗方阵 M[i][j] = seq[(i+j) mod 4]——每行、每列都是 seq 的旋转。Phase 4 的 Oracle 预检：`reduction_adversarial` 在 f16/bf16/f32 × row/col **6 格全部非单值**（set_size_max = 3）。
- 影响：Phase 3 报告 §7 的「结合树形不可判定」现在有了可观察的数据；DUT 的实际输出落在集合的哪个元素上，将作为**观察**记录（规范 implementation-defined，不构成 FAIL）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-052 — Phase 5 变异对象：新工作区的 mutant DUT 模型（语义层副本），不改后端

- 规范原文和位置：§5.1「第一轮只允许在新工作区生成独立的 mutant case、mutant reference model 或 mutant MLIR 副本。禁止修改：Buddy / LLVM / Clang / gem5 源码或二进制；当前 AME 后端 TableGen、Dialect ODS、lowering 源码；历史正确 MLIR 和 JSON；历史 reference model 和历史结果」；§5.2「上述是候选 fault model，不代表每个变异都一定合法、可编译或在规范中有定义」。
- 事实：§5.2 的 23 个算子描述的是指令语义层错误（axis swap / index off-by-one / operator swap …）。真实 DUT（Buddy/Ruyi 后端产出的机器码）在 gem5 中执行；对真实后端注入 fault 需要 §5.1 的单独方案 + 用户批准，不在本轮范围。
- 当前解释：变异对象 = `src/mutation/operators/` 下的 mutant DUT 模型。每个算子**显式定义错误的计算路径**（如 M-AXIS-01 对 `mcolgather.ew` = 用 `gather_row` 代替 `gather_col`），正确原语 import 自 Phase 3 模型（不复制、不修改）。mutant 不是"oracle 输出 + 篡改"。判定走 §5.4 三方对照，测试输入为 Phase 2/4 的真实 gem5 输入。
- 非等价性门（§5.2 第 5 条、§8 停止条件"变异操作无法证明是有效、非等价 fault"）：每个算子必须附构造性 witness——一个具体输入使 mutant 输出 ≠ oracle 输出；witness 由程序搜索并写入 manifest。无 witness 的算子归 `UNRESOLVED`，不进入分母。
- 替代解释 A：复制整个模型再注入错误。否定：500 行重复代码使"mutant 与 oracle 是否独立"难以审计。替代解释 B：对真实后端打补丁。否定：§5.1 明确禁止。
- M-DTYPE-01（descriptor 错误）在模型层无对应物 → 作为 MLIR 层 mutant（§5.1 允许的"mutant MLIR 副本"）单独处理，走真实后端 + gem5，不与模型层 mutant 混算。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-053 — Phase 5：MLIR 层 M-DTYPE-01 的分类规则

- 规范原文和位置：§5.3「Unparseable/uncompilable → STILLBORN（不计入 kill）；等价 → EQUIVALENT（不入分母）；无法判定 → UNRESOLVED」；§5.4「单输入 INDISTINGUISHED ≠ EQUIVALENT」；Ztt §2.4.4「It discovers whether an exact operation/datatype tuple is supported by executing that operation and checking amestatus.UN」。
- 事实：(a) `mid.ew` 的 int→fp mutant 在 gem5 上 amestatus.UN=1、输出保持哨兵；(b) 纯数据移动指令（gather/shift/zip/unzip）的 32 位 descriptor 互换在真实运行中输出逐位不变；(c) i32↔u32 的 `reduceadd`/`scatadd` 在真实运行中输出逐位不变，且 oracle 搜索 400 探针 0 可区分；(d) 若干 reduce/scatter mutant 在代表输入上不可区分，但在 oracle 搜索到的判别性输入上被真实 gem5 杀死，且 DUT 输出精确等于 mutant dtype 的 oracle。
- 当前解释：
  1. amestatus.UN=1 + 输出 ≠ 原类型 oracle → **KILLED**，`kill_mechanism=AMESTATUS_UN_AND_OUTPUT`。理由：mutant 编译通过、在 gem5 上执行到 DUT（可达），硬件按规范机制拒绝了错误 tuple，测试集（oracle + 状态位）识别出它；不属于 §5.3 的 STILLBORN（可编译）/ INCONCLUSIVE（有明确判定）。
  2. **EQUIVALENT（证明）**仅授予：(i) 纯 32 位数据移动族（输出字是输入位的置换，与 descriptor 无关，对所有输入成立）；(ii) i32↔u32 的整数加法（模 2^32 回卷与符号无关，对所有输入成立，oracle 搜索 0 可区分 + 断言守卫）。
  3. 其它首轮不可区分的 arithmetic mutant 一律做定向反例搜索 + 真实 follow-up 运行，不以单输入 PASS 判 EQUIVALENT。
- 替代解释 A：把 UN=1 归为 INVALID_INPUT。否定：输入本身合法（源 case 是 LEGAL 且基线 PASS），非法的是 mutant 注入的 tuple，这正是被测的 fault。替代解释 B：把首轮 PASS 全部记 EQUIVALENT。否定：§5.4 明文禁止。
- 教训入档：guest 侧 `check.c` 硬编码输入（`inputs.json` 仅是记录）——生成新输入的 case 必须用 `gen_cases.render_check_c` 重新渲染 harness；首版 follow-up 因此作废一次（`results/mutation/mlir_dtype_followup_v0_INVALID_old_harness/` 保留）。
- 决策人：OpenCode。日期：2026-12-07。状态：CLOSED。

## D-054 — Phase 5 收尾（用户确认原始数据复核后的 6 项）：计数口径、round-trip 排除的范围声明、等价论证修正、矩阵修订版、哈希清单处理

- 触发：用户核对 5 项（12 个 Phase 2 输入、prose 统计、UN_OBSERVED 与负向 PASS、支持矩阵、数字复现）并确认后，要求完成 6 项收尾；约束：不重跑测试、不改历史文件、不改环境、不覆盖结果。
- 规范原文和位置：§5.3「Mutation Score = KILLED / (KILLED + SURVIVED)」；§5.4「单输入 INDISTINGUISHED ≠ EQUIVALENT」；§5.5 第 7、8 条；§8 停止条件「历史文件哈希变化」；Ztt §6.26 / §6.108（id 指令 Operation 文本：只写零基索引，不读源）。
- 当前解释（逐项）：
  1. **Phase 3 prose 统计口径**：`check_prose_claims.py` 的 n 是 (声明, 用例) 对数，恒等式 `n = PASS + FAIL + NOT_EXERCISED + EXC` 逐声明成立；10 条声明 n 之和 2580，PASS 2263 / FAIL 4 / N_EX 313 / EXC 0。原报告"2263 对，PASS 2159"两个数都错：2263 是 PASS 总数（TOTAL 行 n 列打印为空），被误当对数；2159 不可复现，来源不明。第一次勘误时我一度把恒等式写成 `n = PASS + FAIL + EXC`（N_EX 正交）——错，程序逐条核对后撤回。
  2. **12 个 zip/unzip round-trip 用例（`rt_uz` / `rt_zu` × 3 dtype）主动排除**：每个探针执行两条指令，超出单指令 mutant 模型（D-052）。只变异第一条指令的链式 mutant，其非等价性无法用现有单指令 witness 门证明；两条都变异无对应 fault model。**范围声明**：Mutation Score 1.0000 不证明"测试集能发现往返恒等性的破坏"。zip/unzip 单指令用例 304 个已进入测试集，相关 6 个算子（M-AXIS-01、M-ZIP-01/02/03、M-STORE-01/02，60 个 mutant）全部 KILLED——族级单指令语义无漏洞的结论成立，依据是单指令用例。MLIR 层 58 个源 case 不含 round-trip。
  3. **三个计数分开表述**：输入 3548、mutant 388、(mutant, 输入) 评估对 20708。评估**不是**完整笛卡尔积（1 376 624）：每个 mutant 只在其指令 × dtype 匹配且通过算子 legality 的输入上评估；逐 mutant 核对评估数 = 匹配合法输入数（0 不符、0 空跑）。报告中原"3548 个输入 × 388 mutant"的写法废止。
  4. **EQUIVALENT 60 的论证修正**：原写"52 纯位搬运 + 8 整数 add"，把 4 个 `mid.ew` i32↔u32 并入了位搬运类。id 的输出不是输入的置换（它不读源操作数）。正确依据：Ztt §6.26/§6.108，id 只把 j / i ∈ {0,1,2,3} 写入每个元素，i32 与 u32 下位模式相同、与输入无关，对所有输入等价。修正为 48 + 4 + 8；总数不变。`data/mutant_mlir_dtype_final.jsonl` 中这 4 条的 `reason` 字段仍是旧措辞，该文件是已提交的数据产物，不改写，以文档为准。**D-053 第 2 条 (i) 中"id 的 int↔int"的归类据此更正**。
  5. **支持矩阵修订版**：Phase 1 的 `datatype_support_matrix.csv` 与 Phase 4 的 `.phase4.csv` 的 `oracle_status` 列全部仍是 "PENDING (Phase 3 reference model)"（后者原样继承了前者的 20 列）。历史文件不改；新增 `data/datatype_support_matrix.final.csv`（由 `scripts/build_final_support_matrix.py` 从两份 manifest **计算**得出，含 `oracle_status_source` 列）：SPEC_SUPPORTED 的 70 个 DATA 行 `PASS=n3+n4`，和为 1238 + 2322 = 3560（含 12 个 round-trip；注意 3560 是 Oracle PASS 用例数，不是 Phase 5 变异测试集的 3548）；30 个 UNSUPPORTED 行 `UNSUPPORTED (UN=1; no numeric oracle)`。
  6. **哈希清单**：`records/phase3_files.sha256` 不改写。因勘误，其中 2 个文档条目（`03_oracle_validation.md`、`03_phase_report.md`）的哈希已变，`sha256sum -c` rc=1 且**仅此 2 项**为已知状态；新哈希已登记于 WORKLOG。同理 Phase 5 清单中本阶段收尾改动的文档条目也会变化，按同规则登记。
- 替代解释 A：把 12 个 round-trip 用例以"只变异第一条指令"的方式纳入。否定：非等价性不可证明（见第 2 条），纳入会把未证明的 fault 混入分母。替代解释 B：直接把 `oracle_status` 更新写回 Phase 4 矩阵文件。否定：`datatype_support_matrix.phase4.csv` 在 `phase4_files.sha256` 中，是已提交的历史产物；用户要求"保留原始文件并另存修订版本"。替代解释 C：重写 `phase3_files.sha256` 使其 rc=0。否定：用户明确要求保留已知差异记录、不覆盖历史清单；重写会使清单失去"历史快照"的意义。
- 教训入档：(a) 表格脚本 TOTAL 行的 n 列打印空串，读数时必须逐列对照表头，不能凭印象；(b) "对数 / PASS 数 / 已执行数"是三个不同的量，写报告前用程序从脚本输出重建；(c) 等价论证必须按指令语义分类，不能用一个"位搬运"标签覆盖语义不同的指令；(d) 断言里的期望值要先想清楚它属于哪个集合（3560 vs 3548）。
- 决策人：OpenCode（按用户 2026-12-07 指示执行）。日期：2026-12-07 08:10。状态：CLOSED。

## D-055 — Phase 6：D-037 根因表述勘误 + Buddy 对象链接失败的归档分类（R7-EXP-001 实验结论）

- 触发：Phase 6 盘点发现 Phase 2 报告 §8 第 1 条留下"D-037 是否在 `bugs/` 立项"待定；用户批准隔离复现（8 条约束，见 WORKLOG Phase 6-2）。
- 规范原文和位置：§4 Phase 6 第 10 条「判断是规范理解问题、Dialect 问题、lowering 问题、后端问题、编码问题、gem5 问题还是 oracle 问题」；「Bug 只有在可复现且有证据时才能登记为 confirmed」；§18 Phase 6 补充的根因字段 `ORACLE_OR_TEST_HARNESS`、`BUDDY_INSTRUCTION_SELECTION`；§16.2（不得声称未运行的 ELF 完成了 gem5 验证）。
- **对 D-037 的勘误（原文不改，以本条为准）**：
  1. 原文「`link.ld` 把常量池放在距 `.text` 524289 字节处」——**错**。实测常量池距 probe 函数 942 字节（`0x80000e20` − `0x80000a72` − …）。524289 是 lld 对 `R_RISCV_HI20` 的计算值 `(S + 0x800) >> 12`，S = 常量池绝对地址 `0x80000e20`。根因是 **medlow 绝对重定位与 `0x80000000` 链接地址不兼容**（HI20 要求符号绝对地址在 ±512 KiB 内），与常量池的"距离"无关；在该布局下 medlow **没有任何**可链接的常量池位置。R7-EXP-001 的 B 组 ELF 直接验证：S = `0x80000e20` → 524289。
  2. 原文「Buddy-llc … 无 `-mcmodel` → 默认 small code model」——事实部分正确（默认 small = medlow），但措辞暗示修复路径是"给 buddy-llc 加 `-mcmodel`"。**该参数对 llc 无效**（`Unknown command line argument`）；llc 的选项是 `--code-model=medium`。D-037 替代解释 A 中"给 Buddy-llc 加 `-mcmodel=medium`"同样不是合法的 llc 调用。
  3. 原文的结论（不是规范/Dialect/语义问题；不改历史管线；回退到 Ruyi 对象并如实记录）——**成立**，并被实验证实。
- 当前解释（归档分类）：根因 = **测试 harness 的两条编译路径选项不对称**（`src/runner/run_phase2.py`：Ruyi 路径 `NEW_MARCH` 与链接 `LINK_FLAGS` 带 `-mcmodel=medany`，Buddy 路径 `buddy-llc` 无 code model 参数，照搬了历史管线）→ 根因字段 `ORACLE_OR_TEST_HARNESS`。**不是** `BUDDY_INSTRUCTION_SELECTION`：buddy-llc 在给定参数下行为正确且可复现（A 组 `.o` 哈希 == 历史），其默认 small code model 是文档化行为。
- 影响（必须如实登记）：3 例的 **Buddy 机器码从未在 gem5 上执行**（`gem5_backend=Ruyi-LLVM`）；§18 双后端"函数级机器码 IDENTICAL"在这 3 例上为 **DIFF_FUNC**（1255/1258 IDENTICAL）。差异已被证明与 AME 指令无关（唯一差异是一条标量寻址指令；B 组在 `--code-model=medium` 下全部 3 个函数与 Ruyi 逐字节相同），但"这 3 例的 Buddy 机器码经过 gem5 验证"这一命题**不成立**，Phase 7 统计必须分开写。
- 替代解释 A：归为 Buddy-llc 的缺陷（`BUDDY_INSTRUCTION_SELECTION`）。否定：工具在被给定的参数下行为正确；缺陷在调用方。替代解释 B：修改 runner 给 `buddy-llc` 加 `--code-model=medium` 并重跑 1258 例。否定：用户明确要求不重跑完整测试套件、不改历史结果；且会改变全部 1258 例的 Buddy 机器码基线（D-037 已否决同类方案）。作为**建议**记入 Bug 条目，由用户决定是否在后续轮次执行。替代解释 C：把这 3 例标 `LINK_FAIL` 结案。否定：Ruyi 路径的 gem5 证据完整有效（Oracle PASS），不应丢弃。
- 教训入档：(a) "修复路径"的表述也必须有依据——D-037 写"加 -mcmodel"时并未验证 llc 是否接受该参数；(b) 根因里的数字（524289）要回到原始产物核对它的**含义**（是距离？是地址？是页号？），不能因为数字对上就默认解释正确；(c) 自己写的辅助读取器必须先与已验证实现做等值测试再用于判定。
- 决策人：OpenCode（实验方案由用户批准）。日期：2026-12-07 09:18。状态：CLOSED（实验完成）；Bug 条目状态 = CONFIRMED，详见 `bugs/R7-001.md`。

## D-056 — Phase 6：勘误 E-2——Phase 5 记录中的指令名 `mid.ew` 不存在，更正为 `mcolid.ew` / `mrowid.ew`

- 触发：Phase 6 核实 triage 观察项 OBS-2 的证据引用（WORKLOG Phase 6-5）。
- 规范原文和位置：任务书 §1.2 R7 指令清单（ln 48–70）：§6.26 `mcolid.ew`、§6.108 `mrowid.ew`；20 条指令中**无 `mid.ew`。Ztt §6.26 / §6.108 为两条 id 指令的 Operation 条目。
- 事实：Phase 5 文档（`records/05_mutation_testing.md`、`records/phase_reports/05_phase_report.md`、`docs/mutation_methodology.md`）、`README.md`、`scripts/check_phase5_closeout.py`（2 条断言）以及 D-053 / D-054 与 WORKLOG 的若干行使用了 `mid.ew`，它是上述两条指令的错误缩写。**底层证据与判定不受影响**：`data/mutant_mlir_dtype_final.jsonl` 中 4 个 EQUIVALENT（i32↔u32）与 4 个 KILLED（int→fp，`AMESTATUS_UN_AND_OUTPUT`）的 `instruction` 字段始终是 `mcolid.ew` / `mrowid.ew`；EQUIVALENT 60 = 48 + 4 + 8、KILLED 56 = 45 + 11 等数值不变。
- 决策：(1) 非 append-only 文档与复核脚本更正名称，数值不动；(2) 已在 phase5 哈希清单中的三份文档按 Phase 5 close-out 建立的 errata 机制处理——`records/phase_files.errata.json` 的 `sha256_current` 更新为更正后内容，`sha256_in_list` 与历史清单保持原样；(3) D-053 / D-054 / WORKLOG 旧行不回改，以本条为准；(4) `check_phase5_closeout.py` 新增负向检查，防止该名字再次进入 Phase 5 文档。
- 替代解释 A：保留 `mid.ew` 作为"两条 id 指令的合称"并在首次出现处加注。否定：它不是规范术语，且已被复核脚本当作事实锁定；一个需要注解才能成立的缩写不如直接写规范名。替代解释 B：回改 D-053 / D-054 / WORKLOG 旧行。否定：违反本工作区 append-only 规则；追加勘误可以达到同样的"读者不被误导"的效果且保留历史。
- 影响范围：仅文档措辞与一条复核断言；Phase 5 的全部统计、判定、KILLED / EQUIVALENT 归类与证明均不变。Phase 7 报告须使用 `mcolid.ew` / `mrowid.ew`。
- 决策人：OpenCode。日期：2026-12-07 09:36。状态：CLOSED（文档与脚本已更正；errata 注册随本阶段提交更新）。

## D-057 — 用户决定“都执行”（§6 三项）：R7-001 修复 + 3 例 gem5 重跑 + 1258 例仅编译扫描；4 个历史 Buddy-MLIR issue 复现（编译期）；OBS-1 登记与处置

- 触发：`records/06_failure_triage.md` §6 的三项待决；用户 2026-12-07 答复“**都执行**”。
- 范围解读（已向用户说明，未被否定）：(1) gem5 **只跑 R7-001 的 3 例**，另对全部 1258 例做**仅编译**（无链接、无 gem5）扫描证明修复零影响；(2) 只复现 4 个历史 issue 的**编译期**行为，不对其输入运行 gem5——issue 03 / 04 的运行时声称在本工作区**未验证**，条目中如实标注；(3) OBS-1 登记为 Bug 条目并给出证据支撑的处置，不预设结论。Phase 5 收尾的约束（不重跑已有测试、不改历史文件、不覆盖已有结果）在上述窄范围之外全部继续有效。所有输出写入**新目录**：`results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/`、`results/phase6_isolation/R7-EXP-002/`、`results/phase6_repro/buddy-mlir-issues/`。历史 run `r7-p2-20261207T032243Z` 未改动（`git status` 0 行）。
- R7-001 修复：`src/runner/run_phase2.py` 的 `buddy-llc` 命令追加 `--code-model=medium`（新 CLI 参数 `--buddy-code-model`，默认 `medium`；`default` 保留历史行为以便复现）；run_id 前缀 `r7-p2-cm-medium-` / `r7-p2-cm-default-`，新 run 不可能与历史 `r7-p2-*` 混淆；`run_meta.json` 记录实际选项列表。llc **没有** `-mcmodel`（实测 rc=1 "Unknown command line argument"），正确拼写是 `--code-model=`（D-055 的勘误在实现中落实）。
- 修复零影响的证明（R7-EXP-002，仅编译）：对全部 1258 例的历史 `buddy.ll` 以 default / medium 两种模式重新 lower → translate → llc → assemble。default 模式 1258/1258 `buddy.o` 与历史 **SHA-256 相同**（证明选项列表重构忠实于历史命令）；medium 模式 1255 例（无 `.LCPI` 常量池）`buddy.o` **逐字节不变**，恰好 3 例改变（`lui %hi(.LCPI` → `auipc %pcrel_hi`），该集合 == 历史 Buddy 链接失败集。独立校验 `src/isolation/verify_exp_002.py` **16/16**（自行重哈希历史 `buddy.o`，不信任记录值）。两次**无效执行**保留并标注 VOID：(a) 线程池内猴子补丁模块全局 `run_phase2.run` 的竞态；(b) 被拦截命令只记录前 300 字符，导致判定函数在被截断的尾部查找 `check.c` 而误判。第三次执行的数据有效，但实验脚本自身的判定函数缺陷使其 rc=1 且 `summary.json` 两条 safety 字段为误设值——**以 `verification.json` 为准**（其 `supersedes` 字段逐条说明），判定函数已修正。
- R7-001 重跑结果（状态 `CONFIRMED → FIXED → VERIFIED`）：3/3 `link_buddy` rc 0、`gem5_backend = Buddy-LLVM`、DUT 命中 1 且 PC == 静态反汇编、`ADP_Stopped_ApplicationExit`、无 trap、输入完整、所有权 OK。**独立 Oracle 3/3 PASS**（EXACT_BITWISE ×2、EXACT_BITWISE+FP_SPECIAL ×1）——用**未改动的** `compare_oracle.py`，3 行 manifest 的执行字段取自**新** `result.json`（否则 `gem5_backend` 会被误标为 Ruyi）。与 Ruyi 对象函数级机器码 **IDENTICAL 3/3**（历史 DIFF_FUNC）。唯一变量核验：`buddy.ll` / `ruyi.o` / `ruyi.s`、运行时胶水、gem5 二进制与配置、链接参数均与历史 run 逐字节相同。
- 历史记录不改写：历史 run 对这 3 例仍是 `gem5_backend=Ruyi-LLVM` / `DIFF_FUNC`。**Phase 7 表述**：历史 run **1255 IDENTICAL + 3 DIFF_FUNC**；修复后重跑的 3 例 **IDENTICAL + Buddy 机器码已上 gem5 + Oracle PASS**。两者不得混写，不得写成“1258 IDENTICAL”。
- 4 个历史 issue 的 §18 分类是我的**初始判断**，与历史草案不同处已注明：H-01 崩在 `buddy-translate --buddy-to-llvmir` → `LOWERING_OR_INTRINSIC`（草案写 `DIALECT_PARSE_OR_VERIFY`，描述的是“verifier 未拦”这一诱因；本条按**实际失败点**归类）；H-02 崩在 `buddy-llc` ISel → `BUDDY_INSTRUCTION_SELECTION`；H-03 / H-04 为 verifier 缺检查 → `DIALECT_PARSE_OR_VERIFY`。**请用户复核**。归属：全部是 Buddy-MLIR 上游编译器问题，不是 AME 指令实现 Bug，不是 Ruyi 问题，不影响 R7 的 1258 例结论（语料 shape 100% 为 4×4；矩阵元素类型无 i64；1258 例全部含显式非零 `msettyp`——均为程序统计）。是否向 GitHub 提交由管理员决定，本工作区不提交。
- 复现的预测登记缺陷（如实记录）：首次执行按 shell 约定登记预期退出码（139 / 134），比较时却用了 Python 的 `-11` / `-6`，且汇编匹配未规范化制表符，三条预测因此误判为 False。**观察未被改动**——记录保留在 `void_run1_prediction_notation/`，修正的是比较方式，随后第二次独立执行为有效验证（6/6 成立，两次观察一致）。
- OBS-1 的处置（R7-002）：Ztt §6.100 / §6.101 原文——"For a standard floating-point destination, the converted elements … are the leaves of an **implementation-defined association tree**"。证据：70/70 非平凡行左深树吻合、0 反例、8 行左深树为唯一吻合形状；`analyze_assoc_tree.py` 本阶段重跑核对，输出字节不变。结论：**不是缺陷**，`SPEC_INTERPRETATION`。
- 替代解释 A：把 R7-002 记为 `VERIFIED`（“已验证不是 Bug”）。否定：`VERIFIED` 在状态机里表示“修复已验证”，会错误暗示曾存在缺陷与修复。替代解释 B：发明新状态 `NOT_A_BUG` / `OBSERVATION`。否定：任务书 §18 的状态集合是封闭的，私自扩充状态词汇会使 Phase 7 统计口径与任务书不一致。**采用**：`INVALIDATED`，并在条目中明确定义为“‘这是一个缺陷’的假设被规范原文与观察共同推翻；观察本身成立”。这是对任务书状态的解释而非扩充——若用户认为应为别的状态，条目内容不变，只改状态字段。
- gem5 选左深树的原因、是否与硬件 RTL 一致：**UNKNOWN**。本工作区无硬件 / RTL 数据，**不得**把 gem5 的选择外推为真实硬件行为。下游注意（非缺陷）：以 gem5 为位级参考对比真实硬件 FP reduce 必须沿用集合比较（`FP_ASSOC_SET`）。
- close-out 检查脚本的 git 断言显式扩展（不变量不放宽）：允许的 `M` **仅** `src/runner/run_phase2.py`，且该文件内容被**钉到已审查的 git blob id**（`87d59db7ae1e0adac71ac80d8bbc8388f1b413f3`，pin 经程序核对 == 暂存 == 工作树）——runner 日后任何改动都使检查 FAIL，须显式复审；允许新增前缀增加 `results/phase6_repro/` 与 `results/phase2_runs/r7-p2-cm-medium-`；`data/` / `results/` / `tests/` 下任何 M / D 仍然 FAIL。真实仓库 **39/39**。负向对照（临时克隆，**每次运行前用 `cmp` 确认被测脚本为工作树版本**）：正对照 39/39；已提交的 Phase-3 数据修改 → FAIL；runner 多改一行 → FAIL；第二个被修改的跟踪文件 → FAIL；带历史 run_id 前缀的杂散目录 → FAIL；删除已提交的 Phase-5 结果文件 → FAIL；工作树覆盖 Phase-5 结果文件 → FAIL。**第一轮对照无效**，如实记录：NEG 1 之后的 `git checkout 61ff420b6 -- .` 把被跟踪的检查脚本悄悄回退成旧版（NEG 2–5 跑的是旧脚本，对新断言无证明力），且 NEG 5 的 `git rm` 因路径不存在而失败、被 `2>/dev/null` 吞掉，“删除”场景根本未发生——我一度把 FAIL=2 误读为“删除被拒”。第二轮逐项修正后才成立。这正是 Phase 6 提交后复核时记下的同一条教训的再犯，已入 WORKLOG。
- 决策人：OpenCode（范围解读与分类判断）；用户决定“都执行”。日期：2026-12-07。状态：CLOSED（三项执行完毕，证据已归档；**停在 Phase 6，等待用户人工检查后再进入 Phase 7**——任务书 §8 每阶段后的人工检查要求）。待用户复核项：R7-003 / R7-004 的 §18 分类；R7-002 的状态词汇；是否提交 4 个上游 issue。

## D-058 — Phase 7 启动：统计口径、§19 缺失交付物的补齐方式、历史 run 不改写

- 触发：用户 2026-12-08 “开始 Phase 7 吧”。Phase 6 停点的三项待复核（R7-003 / R7-004 的 §18 分类、R7-002 状态词汇、是否提交上游 issue）**未收到复核意见**，用户直接指示进入 Phase 7——视为对 Phase 6 结果的接受，但三项在最终报告中**继续列为待复核项**，不因进入 Phase 7 而视为已确认。
- Phase 7 的计算性质：**只从已有数据计算**，不重跑 gem5（延续 Phase 5 / D-057 约束：不重新运行已有测试、不修改历史文件、不覆盖已有结果）。所有新增文件位于此前为空的 `src/reporting/`、新文件 `data/final_stats.json`、新文档。
- 统计方式（§7 Phase 7 十项 + §18 Phase 7 补充）：`src/reporting/build_final_stats.py` 从原始 manifest 计算 → `data/final_stats.json`；内置跨来源核对（不一致即非零退出）；报告由 `render_final_report.py` 从同一 JSON 渲染中 / 英两版（§20.1 第 4 条“两版一致”由**同一数据源**结构性保证，再由 `check_final_report.py` 独立核对）。任何数字不手敲。
- **IR 多样性（本阶段新发现的报告限制）**：`.ll` 由 (指令, dtype, 索引 dtype, 操作数契约) 决定，激励在 `inputs.json` 而不在 IR 中 → 3580 次后端比较只覆盖 **232 份不同 `.ll`**（Phase 2 190 / Phase 4 184 / 重叠 142），最大一份 `.ll` 被 102 个用例共享；同一 `.ll` 总产出同一对 (buddy.o, ruyi.o)（0 例外）。§18 的“双后端有效比较数”按用例计 3580，但报告**必须并列**写明 232 份不同 IR，不得把 3580 当作独立 IR 数。
- **§19 交付物缺失（本阶段盘点发现，此前任何阶段与决策均未处理）**：`docs/{backend_architecture,ruyi_xame_environment,dual_backend_methodology,backend_comparison_results,gem5_end_to_end}.md`、`data/{backend_compatibility_matrix.csv,backend_run_manifest.jsonl}`、`scripts/{run_dual_backend,run_ruyi_gem5,compare_backend_objects,verify_ownership}.sh`、`records/{07_ruyi_backend_integration,08_dual_backend_regression}.md` 共 14 个路径全部不存在。处理原则：
  - 数据 / 表格部分**程序导出**自 Phase 2 / 4 manifest 与 run_meta（不手敲）；
  - 文字部分**只陈述有记录的事实**，每条指向证据路径；
  - 4 个 `.sh` 为现有 Python 流程的薄封装，满足 §19 脚本条款（路径显式、唯一输出目录、记录命令 / hash、失败非零、不吞 stderr）。**本阶段不实际运行它们重跑 gem5**（违反“不重跑”约束），仅做语法与参数解析自检，并在文档中如实标注“Phase 7 未执行，历史运行由 `src/runner/run_phase2.py` 完成”；
  - 若某项文档内容无证据支撑，写 `UNKNOWN` / `NOT_VERIFIED`，不补造。
- close-out 检查脚本的允许新增前缀须再次**显式扩展**（含负向对照）后才能提交 Phase 7 文件——不变量不放宽，仅显式登记新前缀。
- `lean-performance-coding` skill：本会话可用 skill 列表仅 `opencode`、`report`，工作区 `docs/` 无该 skill 内容 → 沿用 `SKILL_CONTENT_UNAVAILABLE`（§20.1 第 1 条），不虚构规则。
- 决策人：OpenCode（方法与范围）；用户指示进入 Phase 7。日期：2026-12-08。状态：OPEN（Phase 7 执行中）。

## D-059 — Phase 7 执行中的五项数据发现、close-out 检查器的显式扩展与允许列表匹配器的收紧

- 触发：Phase 7 统计脚本 `src/reporting/build_final_stats.py` 的跨来源核对（48/48）在把历史 manifest 的原始字段逐项对照时，暴露出以下**历史数据本身的性质**。它们不是新错误，但最终报告必须按真实口径陈述；历史矩阵 / manifest / 阶段报告**不改写**（延续“不修改历史文件”约束），只在本决策与最终报告中登记。
- **(a) Phase 4 manifest 的方法标签**：FP 特殊值比较被记为 `EXACT_BITWISE`（`status_reason` 里写明 NaN / Inf / 有符号零）。最终报告按 **EXACT_BITWISE+FP_SPECIAL** 归一化呈现；Phase 4 原始记录 EXACT_BITWISE 2202 / FP_ASSOC_SET 120 → 归一化 1336 / 866 / 120；两阶段合计 2004 / 1298 / 258 / 20（AMESTATUS_ONLY）= 3580。
- **(b) 最终 dtype 矩阵的 Phase 4 列重复计数**：6 个 `INDEX (ms2)` 行（100 例）是数据行的子集，按全行求和 2422 ≠ 2322 个用例。历史矩阵不重写；报告与 `check_completion.py` 均按**数据行**计 2322。
- **(c) 30 个 SPEC_UNSUPPORTED 格被静默接受**：dialect verifier / lowering / 两个后端 / 汇编器**全部接受**（0 个被工具链诊断），只有 gem5 以 `amestatus.UN=1` 报告。即“规范不支持”与“工具链不支持”在本项目中**不同时成立**——报告的七类区分按此如实写：这 30 格属“规范不支持、工具链接受、gem5 报告 UN=1”，不得写成工具链不支持。
- **(d) 报告中的每个数字必须程序来源**：由 `scripts/check_final_report.py` 强制（中英文数字多重集相等 + 可追溯到 `final_stats.json` / 证据文件 / 显式推导；`--selftest` 7 个对照全部检出）。本阶段多次被该核对拦下硬写数字（如 R7-001 行、`UN_OBSERVED` 行），均改为数据驱动。**执行中的一次事实错误**：曾把修复后重跑的 `run_summary.status`（runner 状态 `COMPILED_RUN`）当成 Oracle 状态；跨来源核对拦下后改为读 `oracle/oracle_mismatches.phase3.json`（PASS 3）。教训：runner 状态、Oracle 状态、两种后端比较是三件不同的事，必须分开记录。
- **(e) profile / opt-level 单值**：按 `len(by_profile)` / `len(by_opt_level)` 条件渲染，不写“唯一的 profile”这种未经核对的断言。
- **close-out 检查器（`scripts/check_phase5_closeout.py`）**：(1) `ALLOWED_ADDED` **显式**加入 Phase 7 的四个前缀（`src/reporting/`、`data/final_stats.json`、`data/backend_compatibility_matrix.csv`、`data/backend_run_manifest.jsonl`），不做目录通配；(2) **收紧**匹配器——原实现用 `startswith` 匹配所有前缀，负对照发现 `data/final_stats.json.bak` / `.jsonx`、`datatype_support_matrix.final.csv.bak` 这类近似名会被放过（Phase 7 之前对 `datatype_support_matrix.final.csv` 就已存在此漏洞，此前未被发现）。现在：以 `/` 结尾 = 目录前缀；run_id 前缀（`RUN_ID_PREFIXES`）= 其下恰好一层目录分量；其余**精确相等**。匹配器自带 7 接受 / 11 拒绝的内联自检（每次运行都跑）。（3）新增对 4 个 §19 包装脚本的检查：`bash -n`、无参拒绝（非零 + usage）、代码行无 `|| true` / `2>/dev/null`、可执行位——此前包装脚本头注释声称的“已自检”并无脚本支撑，现已有。负对照（临时克隆）：5 个探针全部被抓、rc=1；代码行 `|| true`、`2>/dev/null`、去可执行位各被抓；运行前后 `cmp` 确认检查器未被改动。该脚本不在任何历史 sha256 列表中，无需 errata 登记。
- `scripts/check_completion.py`（新）：§12 的 12 条 + §22 的 10 条逐项绑定机器可核验的证据，判定 MET / PARTIAL / NOT_MET；任何 NOT_MET 非零退出；PARTIAL 必须带已登记的限制文本。结果 **MET 8 / PARTIAL 14 / NOT_MET 0**。负对照：把 witness 数改坏（387/388）→ NOT_MET、rc=1。**本阶段自身错误**：初版含 `or True` / `if False else` 这类永真“检查”，运行前自查发现并全部改为真检查。
- `scripts/verify_ownership.sh` 是 4 个包装器中唯一只读的（不碰 gem5 / 工具链），对已提交的 `result.json` 实跑一次：**3580 条记录 0 条不 OK**，第二次写同一目录被拒（rc=2）。其余 3 个包装器 Phase 7 **未执行**（会重跑测试，违反约束）。
- 决策人：OpenCode。日期：2026-12-08。状态：CLOSED（各项已落实到最终报告与检查脚本；提交前复核见 WORKLOG）。

## D-060 — 复查修订：用既有证据更正交付，不补造历史运行

- 依据用户要求修复各阶段复查问题。以原始 manifest、日志、哈希、归档反汇编为依据；只修新工作区 Bug 记录、报告、派生数据和交付脚本。逐阶段处置见 `records/phase_reports/07_post_review.md`。
- 主语料中的 `stages.tsv:link` 是回退后的出口状态；首次 Buddy 链接失败按 `result.json:stages` 独立统计。§14.3 四档值由已有 `DIFF_FUNC` 函数长度及归档反汇编推导，保持历史比较器记录和修复后运行独立。
- 缺少的历史日志、guard、时间明细、未运行用例标出限制，不检查性补写。R7-003/004 只确认复现的编译阶段和形状；R7-005/006 只确认无诊断接受，不宣称运行时错编。
- 四个 §19 包装器改为独立维护的入口，输出必须是允许的 results 父目录下的新目录。模拟验证命令、失败日志和工件，不重跑 gem5 或工具链。未改历史 runner、比较器和工作区原始测试数据。

## D-061 — Phase 9 shape/profile 盘点的判定口径（用户确认，2026-12-08）

- **背景**：Phase 9 研究不同矩阵规模（N ∈ {2,4,8,16}）下 20 条 R7 指令的编译 / 代码生成 / 运行正确性。所有新代码与结果只在 `src/phase9_shape/`、`tests/phase9_shape/`、`records/phase9_shape/`、`results/phase9_shape_<UTC>/` 下；历史 Phase 0–8 结果、`baseline_snapshot/`、Phase 2/4 生成器、工具链均不修改。
- **(a) 8×8 的 SPEC_LEGAL = YES**。Ztt v0.6 §4.1 要求 AME_NELEM 为 4 的幂；N=8 时 AME_NELEM = 64 = 4³，满足要求。**更正**：盘点初期 OpenCode 曾误判 64 不是 4 的幂（写成"4²·4^0.5"），用户指出算术错误后更正；4 的幂序列为 1, 4, 16, 64, 256，四个候选 N（2,4,8,16 → 4,16,64,256）全部规范允许。报告中不得把 8×8 标为 ILLEGAL。
- **(b) 8×8 做 COMPILE_ONLY**：使用 Buddy/Ruyi 默认 XAME profile（`TileSide=8`，不带 `+xame-gem5`），执行 dialect verify / lower / translate / Buddy 后端 / Ruyi 后端 / 汇编器；保存命令、日志、机器码、sha256。`GEM5_PROFILE_MATCH = NO`，`GEM5_RUNTIME = NOT_RUN`（原因 = 模拟器 profile 不匹配，不是规范不支持）。不得用 4×4 gem5 强行执行 8×8 ELF。
- **(c) gem5 端到端仅对 4×4 执行**，并使用 Phase 9 目录内独立的 `main.c` 副本（动态校验 `amenlen == N`），不修改历史 `/home/dw/AME_Dialect_testing/isa/main.c`（它硬编码 `len != 4` 即拒绝）。
- **(d) 崩溃规模的处理**：若 2×2 / 16×16 在某阶段 SIGSEGV / SIGABRT，仍对 20 条指令**逐一**运行到崩溃阶段，逐指令记录失败阶段与日志；崩溃不得当作"正常的 shape 不支持"，不修改工具链，不继续该规模的 gem5。
- **(e) 后续扩展**：调查现有 gem5 是否可通过配置支持 AME_NELEM=64 / amenlen=8；若需改 gem5，只能在独立副本进行，不得改现有 4×4 基准环境，不得重建模拟器。
- **(f) 记录**：Phase 9 结束后追加 `records/WORKLOG.md` 与本 decisions 文件，执行前后做历史项目 sha256 复核；**不做 git 提交**（由用户审阅后决定）。
- 决策人：用户。日期：2026-12-08。状态：CLOSED。
