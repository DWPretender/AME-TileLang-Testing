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

## 2026-12-05 08:03 — Phase 1 — 开始：规范文本提取与逐条阅读

- 操作目的：§4 Phase 1 第 1–2 项——规范编号、原文位置、语义。
- 检查的文件（只读）：`baseline_snapshot/docs/Ztt-v0.6.pdf`（sha256 见 `baseline_snapshot/manifest.sha256`）。
- 执行命令：pypdf 逐页提取 → `docs/_spec_extract/Ztt-v0.6.fulltext.txt`（202 页，`===== PAGE n =====` = PDF 物理页）；`grep`/`awk` 定位 20 个条目。
- 新增文件：`docs/_spec_extract/Ztt-v0.6.fulltext.txt`（只读）。
- 结果：20 条指令正文全部读毕（§6.25–6.29、6.100–6.105、6.107–6.111、6.113–6.116）；**PDF 物理页 = 规范印刷页 + 6**，对 20 条全部成立（页脚 `x.y. name | Page N`）。
- 发现的问题：规范对 reduce 六条**未写** packed 限制（当时记为 `SPEC_UNCLEAR`，后在 08:43 修订为 `SPEC_SUPPORTED`，D-021）。
- 是否影响旧文件：否。

## 2026-12-05 08:12 — Phase 1 — v1 探针生成与编译矩阵（scatter 顺序沿用历史，后被证伪）

- 操作目的：20 指令 × {i32,u32,f16,bf16,f32}（gather/scatter 另加 idx u32）的 7 阶段编译矩阵。
- 新增文件：`scripts/gen_dtype_probe.py`（130 探针 + `probe_index.json`；descriptor 编码单一来源）、`scripts/run_dtype_probe.sh`（verify / lower / intrinsic / translate / buddy_llc / ruyi_ir / buddy_asm / ruyi_asm，各阶段独立记录 rc）。
- 执行命令：`python3 scripts/gen_dtype_probe.py --index-dtypes i32,u32`；`bash scripts/run_dtype_probe.sh`。
- 结果：verify/lower/translate/buddy_llc/ruyi_ir/buddy_asm/ruyi_asm rc 全 0，130/130；intrinsic YES 130/130；Buddy 与 Ruyi 各生成目标指令 1 次 130/130。**dtype 在任何编译阶段都不被检查**（F-02）。
- 发现的问题：(a) 生成器多次因 Python `%` 格式化残留（`%%`、`{{`、C 格式串）失败——自伤，逐步改为显式模板 + 生成后残留断言；(b) v1 的 scatter 探针沿用历史手写 MLIR 的操作数顺序 `(dst, indices, values)`——**此时未察觉**。
- 是否影响旧文件：否。

## 2026-12-05 08:15 — Phase 1 — gem5 runner 与 v1 运行矩阵

- 操作目的：§4 Phase 1 第 16 项——gem5 执行支持证据（`amestatus.UN`）。
- 新增文件：`scripts/build_gem5_probe.py`（每个探针生成 `input.with-ownership.mlir` + `check.c`，复用历史 `isa/main.c`/`trap.S`/`runtime` 的契约）、`scripts/run_gem5_probe.sh`（lower → llc → 旧 Ruyi 汇编 → 链接 → `gem5.opt … --cpu minor --mem-size 128MiB`；所有外部文件只读）。
- 执行命令：`bash scripts/run_gem5_probe.sh results/phase1_dtype_probe/gem5/full`（v1：106 探针）。
- 结果：lower/llc/asm/link/gem5 rc 全 0，`ADP_Stopped_ApplicationExit` ×106，0 trap；`N=4 UDS=32 owner=0 MS=1` ×106。
- 发现的问题：**v1 中 scatter × FP32 `amestatus.UN=1`**，而规范支持 scatter × FP32 → 启动归因（08:18–08:24）。
- 是否影响旧文件：否。

## 2026-12-05 08:22 — Phase 1 — 对照实验：仅 load/store 不置 UN

- 操作目的：确认 UN 由目标指令置位，而非 `msettyp`/`mls`/`mss` 阶段。
- 执行命令：`python3 scripts/build_gem5_probe.py --ops none …`（8 dtype：i8/i16/i32/i64/u32/f16/bf16/f32）→ `results/phase1_dtype_probe/gem5/ctrl/`。
- 结果：8/8 `UN=0`，数据原样往返（`OUT0=0x3f803f80`，含 packed FP16 的两个 1.0）→ **UN 归因于目标指令**成立。
- 是否影响旧文件：否。

## 2026-12-05 08:24 — Phase 1 — 归因二分与 Exec trace（v1，superseded）

- 操作目的：定位 scatter × FP32 的 UN 触发时刻。
- 执行命令：bisect 探针（逐步加入 `msettyp`/load/目标指令）；一次 `--debug-flags=Exec --debug-file=exec.log` 的 trace（3115 行，616 K）。
- 结果：UN 在**目标指令提交时**置位；结合 gem5 源码 `ztt_arith.isa:440-445`（`!rhsType.isFloating`）与 `:2369-2380`（`fixedSquareOp`）——**gem5 正确地拒绝了位于 ms2（索引槽）的 FP 操作数**。
- 新增认识：Buddy lowering 按位置映射（asm：`m1 ← a1`、`m2 ← a2`），故 v1 的 `(dst, indices, values)` 把 values 放进了 ms2。**规范 §6.113–6.116 的顺序是 `md, ms1(values), ms2(indices)`** → 历史手写探针与规范**互换**（F-01 / D-022）。
- 处理：v1 的 mlir/run/gem5/bisect/smoke_src 原样移入 `results/phase1_dtype_probe/_superseded_v1_indices_first/`，附 README（不得用于 scatter dtype 状态）；trace 目录因 `mv` 目标已存在而嵌套为 `m5out/m5out-trace/`，已写 `m5out-trace.manifest.sha256`（6 文件）。
- 是否影响旧文件：否（只读历史 MLIR 用于对照）。

## 2026-12-05 08:30 — Phase 1 — 操作数顺序行为判别（gem5）

- 操作目的：用行为而非源码推断，确认 Dialect 的 scatter 操作数顺序。
- 执行命令：`gem5/operand_order/`（12 探针：4 scatter × {values_first, indices_first}，scatmax 另加 values=200 的 `.v200` 判别版；4 个 `.v200` 初次为陈旧产物，已重建并核对）。
- 结果（run.log）：`mrowscatadd` values_first → row1 = `0x80`(128)；indices_first → row3 = `0x68`(104)。`mcolscatadd` → col1 = `0x80` / col3 = `0x68`。`mrowscatmax.v200` → row1 = `0xc8`；`mcolscatmax.v200` → col1 = `0xc8`；indices_first（idx=200 mod 4=0，max(100,1)）→ 无变化。12/12 `UN=0`、`ApplicationExit`。4 个 values=7 的 scatmax 探针无判别力（已标注）。
- 结论：**Dialect 顺序 = `(dst, values, indices)`，与规范一致**；同时实证 `mrowscat*` 索引选行、`mcolscat*` 索引选列（gem5 解码器枚举名与助记符交叉，仅命名）。
- 是否影响旧文件：否。

## 2026-12-05 08:32 — Phase 1 — v2 重跑（scatter 顺序修正）

- 操作目的：以正确顺序重新生成并重跑全部矩阵。
- 修改的文件：`scripts/gen_dtype_probe.py`、`scripts/build_gem5_probe.py`（`OP_SIGNATURES` → `[dst, values, indices]`）。
- 执行命令：`gen_dtype_probe.py --index-dtypes i32,u32` → 130；`run_dtype_probe.sh`；`build_gem5_probe.py` → 106；`run_gem5_probe.sh`。
- 结果（v2，**现行证据**）：编译 130/130 全 rc=0、intrinsic YES、两后端各 1 条目标指令；gem5 106/106 `ApplicationExit`、0 trap；`amestatus` 0x1 ×30、0x0 ×76。按族：gather/shift/zip/scatter f16=1、bf16=1、f32=0；id f16/bf16/f32 = 1；reduce 全 0；idx u32（data i32）6/6 = 0。
- 与规范交叉表：`SPEC_SUPPORTED`×`GEM5_SUPPORTED` 70、`SPEC_UNSUPPORTED`×`UN=1` 30，**零冲突**。
- 是否影响旧文件：否。

## 2026-12-05 08:43 — Phase 1 — 规范层判定修订：reduce × packed

- 操作目的：核实 reduce 条目"未写 packed 限制"是否等于"未定义"。
- 检查的文件（只读）：`docs/_spec_extract/Ztt-v0.6.fulltext.txt` 全文 `packed` 检索（§2.3 p.14、§2.3.1 p.15 ln403、§2.3.2 p.16 ln437/454、p.17 ln477–480）。
- 结果：§2.3.1 "Packed datatypes can be used directly as operands in compute instructions"；§2.3.2 "applies uniformly to both 1D … and 2D instructions"，1D 例外仅 mpack/munpack 与四个 zip/unzip；p.17 "reduction instructions apply their documented N x N transformation independently to each of the N_sq logical squares"。→ reduce × FP16/BF16 = **`SPEC_SUPPORTED`**（D-021，早先 `SPEC_UNCLEAR` 保留为被取代文本）。
- 发现的问题：`build_phase1_data.py` 以 `dt[0]=="f"` 判浮点，`bf16` 被误判为整数（`mcolid/mrowid × bf16` 错标 `SPEC_SUPPORTED`，与 gem5 UN=1 冲突）→ 改为名称集合（D-024），重生成后零冲突。
- 是否影响旧文件：否。

## 2026-12-05 08:46 — Phase 1 — reduce × FP 快查（观测）

- 操作目的：对 packed reduce 做一次数值层面的观察（规范 p.17：每个逻辑方块独立归约）。
- 新增文件：`scripts/gen_reduce_fp_quickcheck.py`（18 探针：6 reduce × {f16,bf16,f32}；两个逻辑方块，方块 1 用镜像数据 `[+0,−0,NaN,1]` / `[16,8,4,2]`）。
- 执行命令：`python3 scripts/gen_reduce_fp_quickcheck.py --out results/phase1_dtype_probe/gem5/reduce_fp_quickcheck && bash scripts/run_gem5_probe.sh …/probes`。
- 结果：link/gem5 rc 全 0；**960/960 输出格与规范预期逐位相同**（canonical qNaN：`7e00`/`7fc0`/`7fc00000`；add 行归约 `4, qNaN, −0, +0`；max/min ±0 并列；精确和）。FP32 的"方块 1"保持 dst 初值 0（非逻辑方块，已记录不判定）。`UN=0` ×18。
- 限制（如实）：加法输入使结合顺序无关 → 不能推断 gem5 的 FP 结合顺序（D-023）；仅 2 组输入；不记为 `PASS`（D-026）。
- 过程问题（自伤，三次重生成）：`math.h` 在 `-nostdlib` 不可用；`ldexp_` 辅助只进了一个模板块；数组扩到 32 后正则删除未生效——最终以行号精确删除并验证无残留。运行时 printf 不支持 `%g`（输出 `<fp>`，F-08）。
- 是否影响旧文件：否。

## 2026-12-05 08:53 — Phase 1 — 双后端对比器正式化与变异自测

- 操作目的：`backend_compare.json` 早先由一次性内联脚本生成、无脚本留存 → 可复现化（D-007/G3、D-015）。
- 新增文件：`scripts/compare_backends.py`。
- 事实：新 Ruyi `llvm-objdump -d` **拒绝** Buddy `.o`（`'b' is missing version number`，`.riscv.attributes`）；旧 Ruyi objdump（`+boscztt,+boscztt-ame-gem5`）可读两者；Buddy `.o` 含 `.eh_frame`，Ruyi `.o` 不含。
- 方法：Python 标准库解析 ELF64，比较全部 `SHF_EXECINSTR` 节原始字节（按 RISC-V 16/32 位单位切分），verdict 不依赖反汇编器；objdump 只产出 `.words` 证据。自测 12 项，含对真实 `buddy.o` 副本翻转 1 个指令字 → 必须 `DIFF_WORDS`。
- 执行命令：`python3 scripts/compare_backends.py`。
- 结果：自测 **12/12 PASS**；**130/130 `IDENTICAL`**（`.text` 22–50 字节逐字节相同）；每探针记 `buddy.o`/`ruyi.o`/`buddy.ll` SHA-256；260 个 `.words`。
- 过程问题（自伤）：初版把 `SHF_ALLOC` 当"代码"→ `.eh_frame` 导致 130 × `ONLY_BUDDY`（比较器设计错误，自测暴露）；自测样例字节串手打少一位、期望值写错一处（均为自测样例错误，`riscv_units` 本身正确）。修正后干净。期间多次 `edit` 漏 `path` 参数（工具拒绝，无副作用）。
- 是否影响旧文件：否。

## 2026-12-05 09:00 — Phase 1 — 数据交付物生成与独立复核

- 操作目的：生成 `data/instruction_manifest.csv`、`data/datatype_support_matrix.csv`，并与原始证据逐格核对。
- 修改/新增的文件：`scripts/build_phase1_data.py`（scatter 操作数顺序、20 条 Operation 文本、印刷页/PDF 页/fulltext 行号、五个 dtype 角色、index u32 追加行、gem5 列按任务书词汇、FP 判定按名称、读取对比器结果前检查自测）；`data/instruction_manifest.csv`（20 行）；`data/datatype_support_matrix.csv`（106 行）。
- 执行命令：`python3 scripts/build_phase1_data.py`；独立校验脚本（逐格对照 `stages.tsv`/`gem5.tsv`；证据路径存在性；20 行的节号/标题行/页脚/PDF 页）。
- 结果：106 行矩阵**0 处不一致**；证据路径全部存在；20 行规范引用全部核对通过。
- 发现的问题：一次 edit 误删 `docs/instruction_semantics.md` 表格中的换行（reduce 与 zip 行合并），随即发现并修复。
- 是否影响旧文件：否。

## 2026-12-05 09:0x — Phase 1 — 记录：decisions D-021…D-027、复核记录、语义文档

- 新增/修改的文件：`records/decisions.md`（追加 D-021 reduce×packed、D-022 scatter 操作数顺序、D-023 reduce-add FP oracle 约束、D-024 bf16 判定更正、D-025 对比器方法与自测、D-026 `GEM5_SUPPORTED` 口径、D-027 FP "正确执行"项的完成度）；`records/01_spec_and_dtype_review.md`；`docs/instruction_semantics.md`（规范层 + 实测附注；gem5 源码锚点逐条对文件核实：`ztt_arith.isa:437-447, 2369-2380, 2291, 2722-2734, 3067-3084`、`ztt_mv.isa:202-207`、`decoder.isa:2125-2136, 2576-2586, 2631-2632`、`ztt_conf.isa:726`、`isa.cc:511-512`）。
- 结果：见 `records/01_spec_and_dtype_review.md`。
- 是否影响旧文件：否。
- 下一步：提交前核查（哈希、密钥、暂存清单），提交 Phase 1，写阶段报告，**停止，等待人工确认（B4）**。

## 2026-12-05 09:0x — Phase 1 — 提交前核查

- 执行命令：`cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet`；`sha256sum -c records/environment_snapshot.sha256 --quiet`；`baseline_snapshot/manifest.sha256` 四列复核（Python）；`find … -perm /u+w`；密钥模式 `grep` 于待提交清单；`git add -A --dry-run` 按扩展名/目录统计；`rm -rf scripts/__pycache__`。
- 结果：旧项目 **rc=0，10525/10525**（文件数 10525 不变）；工具链 **rc=0**；快照 **233/233** copied == original；快照与 `_spec_extract` 0 个可写文件；密钥命中 **0**；待提交 **7102** 个文本文件（27 MB），无 `.o/.elf/.pdf/xlsx/m5out/.exec.log/__pycache__`。
- 过程问题：首次 manifest 复核脚本把 4 行注释头当数据行、且 original 路径未按 `/home/dw/AME_Dialect_testing` 解析，报出 "230 mismatches"——**是校验脚本的错误，不是快照损坏**；用 `len==4 && 64 位哈希` 过滤并解析相对路径后 233/233 通过。记录在案以免误读。
- 是否影响旧文件：否。

## 2026-12-05 09:04 — Phase 1 — 提交前复核：规范全文提取件不入库（D-028）与阶段报告

- 操作目的：提交前对照 `.gitignore` 与 D-017 复核待提交清单。
- 发现的问题：`docs/_spec_extract/Ztt-v0.6.fulltext.txt`（202 页，PDF 的逐页全文提取）**未被忽略**——`.gitignore` 只挡 `*.pdf`。它是未公开 ISA 文档的全文，与 D-017 排除 PDF 的理由（"Git 历史难以彻底清除"、任务书 §7.1 ln 877）相同。阶段报告初稿曾把它列为"待用户决定"（B4）——若先 `git add -A`，该决定会在用户作答前成为既成事实。
- 修改的文件：`.gitignore`（新增 `docs/_spec_extract/*.fulltext.txt`）；新增 `docs/SPEC_EXTRACT.md`（说明、哈希、再生成方法）；`records/decisions.md`（追加 D-028）；`records/01_phase_report.md`（B4 由"决定"改为"知悉或异议"；§4/§7 同步）；`records/01_spec_and_dtype_review.md`（§6 文件清单）；`scripts/build_phase1_data.py`（头部注释）；新增 `records/01_phase_report.md`（§6.3 七项）。
- 执行命令：`git check-ignore -v` → `.gitignore:32` 命中；`python3 scripts/build_phase1_data.py` 在提取件被忽略后重跑 → 20/106 行、页脚断言通过（文件本地仍在）。
- 结果：提取件 sha256 `7d66f377a1453129be1728ad7c072ae952a254fb29f96f3ae4219183e67988ce`（由 shell 注入）；manifest 的 `spec_fulltext_line`/`spec_pdf_page` 两列在无该文件的克隆中不可复核（已注明）。
- 过程问题（自伤）：在 `docs/SPEC_EXTRACT.md` 手打哈希错 1 位，核对时发现，改为由文件写入；`docs/_spec_extract/` 目录为只读，README 无法写入（保护措施，非故障），说明改放 `docs/SPEC_EXTRACT.md`。
- 是否影响旧文件：否。
- 下一步：最终暂存审计 → 提交 → 记录 SHA → 哈希复核 → **停止，等待人工确认（B5）**。

## 2026-12-05 09:07 — Phase 1 — 提交前审计：暂存清单差异归因与 `gem5/full_src/` 溯源

- 操作目的：暂存清单从 7102 变为 7105，且 `results/phase1_dtype_probe/gem5/full_src/`（107 个文件）未出现在任何记录中——提交前必须弄清。
- 执行命令：`git add -A --dry-run` 清单与上一份逐项 `comm`；`filecmp.cmp(shallow=False)`；`diff`；Python 逐字节重构。
- 结果：
  - 7105 = 7102 − 1（`Ztt-v0.6.fulltext.txt` 已忽略）+ 4（`.gitignore`、`README.md`、`docs/SPEC_EXTRACT.md`、`records/01_phase_report.md`；前两者在上一份清单生成后才有改动）。清单内 0 个二进制/PDF/ELF/`.o`/m5out，密钥 0。
  - `gem5/full_src/`：v2 重跑时作为 `build_gem5_probe.py --src` 输入的中间目录（生成器与 runner 都不写它）。`full_src/*.mlir` 与 `mlir/*.mlir` **逐字节相同 106/106** → 冗余副本，但是"gem5 运行的输入 = 编译矩阵的输入"的实物证据，**保留并记录**，不删除。
  - 证据溯源（新增到复核记录 §7）：106 个 `gem5/full/<探针>/input.with-ownership.mlir` = `mlir/<探针>.mlir` 在模块闭括号前**插入**固定 11 行 `ame_test_acquire/release`（逐字节重构 106/106）。
- 过程问题（自伤，如实记录）：我先假设 ownership 文件是 `mlir/` 的"尾部追加"，于是把行前缀/字节前缀检查报出的 106 个"非前缀"误判为**脚本 bug**，连续写了三个更复杂的脚本去"修复"一个并不存在的脚本错误；直到定位到首个不同字节（偏移 1095：`  }\n}\n` 对 `  }\n\n  func.func @ame_test_acquire`）才确认——**检查是对的，假设是错的**（是"插入在闭括号前"，不是"追加在末尾"；`diff` 之所以只显示追加，是因为 `}` 行在两边都有而被对齐）。教训与 D-024 同类：先定位第一个不同点，再下结论。
- 修改的文件：`records/01_spec_and_dtype_review.md`（§6 文件清单、§7 溯源行）、`records/01_phase_report.md`（§4）。
- 是否影响旧文件：否。

## 2026-12-05 09:08 — Phase 1 — 提交与提交后复核

- 执行命令：`git add -A`；`git diff --cached --check`；`git commit`；随后重跑全部哈希复核。
- 提交：**`e4d2f9c`**（`e4d2f9ce2f23921abbb324b4fe77316008c91465`）——Phase 1 主提交，**7105** 个文件、+303862/−1 行，全部为文本；无 `.o/.elf/.pdf/xlsx/m5out`。
- 提交前检查结果：暂存 7105（与 dry-run 一致）；索引中 `fulltext` 0 个；密钥 0；`diff --check` 仅两类非实质提示——(a) 两个 CSV 的 `\r\n` 行尾（Python `csv` 默认，RFC 4180），(b) `buddy-opt` 输出的 `lowered.mlir` 末尾空行（工具原样输出，证据文件不修剪）；无冲突标记；无 >1 MB 文件。
- 提交后复核：旧项目 `sha256sum -c old_project_full.sha256` → **rc=0，10525/10525**，文件数 10525；工具链 `environment_snapshot.sha256` → **rc=0**；快照 manifest → **233/233**；`Ztt-v0.6.fulltext.txt` 仍在本地（只读，sha256 `7d66f377a1453129…`）、已被忽略、`git log --all` 中 **0 次**提交；`*.pdf` 历史 0 次；仓库 5 个提交、0 个 remote。
- 是否影响旧文件：否。
- 状态：**Phase 1 完成。停止。等待人工确认（B1–B5）后再进入 Phase 2。**

<!-- Phase 2 (2026-12-07 02:36 – ) -->

## 2026-12-07 02:43 — Phase 2 — 开工：范围核定、基线复核与规范原文回核

- 操作目的：用户批准进入 Phase 2（B5）。开工前重读任务书 Phase 2 原文（ln 330–467）、§18 Phase 2 补充（ln 1290–1303）、§16.2 gem5 证据要求（ln 1222–1239）、§17 ownership（ln 1241–1254）、§6 记录规范（ln 822–869）；复核仓库与哈希状态；把 Phase 1 中"规范已抄录、行为未测"的条款回原文逐字核实。
- 检查的文件：任务书 v1.1（上述行号）；`git log`（6 个提交，工作树干净，无 remote）；旧项目全量哈希 **rc=0，10525/10525**；工具链 `environment_snapshot.sha256` **rc=0**；`docs/instruction_semantics.md`；`records/01_spec_and_dtype_review.md` §5；`records/00_phase_report.md` §3。
- 回核的规范原文（`docs/_spec_extract/Ztt-v0.6.fulltext.txt`，行号）：§6.27 shift（2028–2050）`D[i,j] = (0 <= j+c < N) ? A[i,j+c] : zero(Md[md])`；§6.25 gather（1982–2006）dtype 不一致 → unsupported-datatype-tuple（UN，非异常）；§6.113 scatter（4052–4073）"ascending logical row-major order … reads the result staged by the preceding contribution"；§6.100 reduce-add（3695–3723）"No semantic-zero term is introduced"、FP 结合树实现定义；§6.28 unzip（2050–2082）"ms1 and ms2 must name distinct M registers; an equal pair raises an Illegal Instruction exception before any register is read or written"。
- 新增文件：无（本条之前）。
- 执行命令：`sha256sum -c … --quiet`；`git status/log`；`sed -n` 读原文；一次 MLIR 探针 `/tmp/opencode/p2_alias_probe/alias.mlir`（见下）。
- 使用的工具版本：buddy-opt LLVM 24.0.0git；新 Ruyi clang 24.0.0git（`ruyi-xame/build/bin`，tarball 快照 `542365c9`，无 .git——这是 Phase 0 记录的既定事实，非环境变化）；旧 Ruyi clang 24.0.0git `d51ccae5`；gem5 25.1.1.1-dev（compiled Nov 18 2026）；Python 3.12.14。
- 输入/输出 run_id：n/a（尚未运行用例）。
- 结果：
  1. **Ruyi 基线虚惊**：`git rev-parse` 对 `ruyi-xame` 无输出——因该目录从来不是 git 仓库（tarball），与 D-020 第 3 条一致；目录时间戳仍为 12 月 3 日。已查实，非问题。
  2. **Phase 1 语义文档措辞更正**（`docs/instruction_semantics.md` §1.5）："No semantic-zero term is introduced" 原译"不引入语义零项"未说明后果；更正为"不以语义零作初值/附加项"，并写明后果（FP 列 `[−0,−0,−0,−0]` 的和须为 `−0`）。这是 Phase 3 oracle 的硬约束。
  3. **规范核实结论**：scatter 重复索引的顺序**规范已定义**（不是 `SPEC_UNCLEAR`）→ D-031；gather/shift 的 dtype 不一致走 UN 而非异常；zip 的 `ms1==ms2` 是 20 条指令中**唯一**的 Illegal Instruction 路径。
  4. **`ms1==ms2` 不可经 Dialect 构造**（D-032）：探针 `ame.mcolunzip.ew %x, %x`（同一 SSA 值）verify/lower rc=0；Buddy 与 Ruyi 两个后端都把它物化为两个**不同**的物理寄存器（`mcolunzip.ew m0, m1`）。后端不会产生相同寄存器号的编码。该负向用例登记为 `NOT_CONSTRUCTIBLE_VIA_DIALECT`。
  5. **gem5 执行轨迹可用**（关闭 Phase 0 的 G2 缺口方法）：`gem5.opt -d <m5out> --debug-flags=Exec --debug-file=exec.log ame_config.py …`（debug 选项必须在 Python 脚本**之前**，否则 `argparse` 报 unrecognized arguments、rc=2——首次尝试即如此，已改正）。BF16 reduce 探针实测：rc=0，`exec.log` 28660 行 / 3.3 MB / 1.4 s；目标 PC `0x80000b08` 命中 2 次，轨迹行含 `ztt_mreducemin_col : Matrix : D={…}`（连结果矩阵都有）。
- 发现的问题：本条 1（虚惊）、4（不可构造）、5（参数位置）均为过程发现；无工具链缺陷。
- 修改的文件：`docs/instruction_semantics.md`（§1.5 措辞更正）；`records/decisions.md`（追加 D-029…D-033）。
- 是否影响旧文件：否（探针与轨迹输出均在 `/tmp/opencode/p2_*`，旧项目 0 写入）。
- 下一步：实现用例设计规格模块（每条指令专属 coverpoints + directed cases）→ 生成器 → 双后端编译 + gem5 执行 harness → 覆盖矩阵与用例清单 → 设计记录与阶段报告。

## 2026-12-07 03:00 — Phase 2 — 用例设计规格与结构自检

- 操作目的：实现 Phase 2 的核心交付——每条指令**专属**的 coverpoint 目录与 directed / constraint-based random 用例（任务书 ln 332–353：`不能只套一个通用矩阵模板`）。
- 新增文件：`src/generators/design_base.py`（dtype/descriptor、由 `struct` 推导并在 import 时断言的 FP 位模式常量、4×4 矩阵与 packed 打包模型、索引模式、86 个 coverpoint 目录）；`src/generators/case_builders.py`（6 个族各自的 builder；1266 个用例）；`src/generators/selfcheck_design.py`（S1–S9 + G1–G4 结构不变量自检）。
- 执行命令：`cd src/generators && python3 selfcheck_design.py` → **PASS，0 errors，12 warnings**。
- 结果：
  - 用例数 **1266**（20 条指令；gather 2×60、id 2×3、shift 2×45、zip 4×29、reduce 6×90–99、scatter 4×94）；其中 random **150**（全部带 seed）、负向 **14**（gather/scatter 的 FP 索引 ×12、id 的 FP 目的 ×2）。
  - coverpoint **86 个全部被命中**（G1）；每条指令在其每个规范支持的 dtype 上均有用例（G2）；row/column 伙伴的用例后缀集合完全一致（G3）。
  - 输入全部以**原始位模式**构造（`u32` 字），FP 常量由 `struct` 推导（`fp_encode` 对不可精确表示的值抛错），`rnd_elems` 禁止对 FP dtype 使用整数专用约束（防止"把整数当位模式"这类错误进入期望值）。
- 过程问题（自伤，如实记录）：
  1. 首版 `case_design.py` 一次写得过长，`build_reduce` 之后出现大量语法垃圾——**已删除并重写**为三个小文件，改为"写一小段、立即用解释器校验"。
  2. FP 常量手算错误 2 处（f16 2^-11、bf16 2^-63），被 import 时自检与 `struct` 交叉核对抓到；随后自检**断言式子本身**又错了两次（尾数掩码算错、把"最大有限数"的指数条件写成"指数全 1"）——用 Python 逐子表达式打印定位后改正。常量本身最终 24/24 与 `struct` 一致。
  3. 机械替换 `pack(idx_elems(...))` → `pack_idx(...)` 时括号配对反复出错，用正则盲改 4 次无效；最终用 `edit` 的 `replaceAll` 对具体字符串精确替换解决。教训：括号类修改不做盲改正则。
  4. `edit` 工具 3 次漏传 `path` 参数（与 Phase 1 同一坑）。
  5. builder 的真实缺陷（由自检抓到）：scatter `mixed_sign` 的负数未掩码为 u32（72 例）；引用了不存在的 `CP-SCATTER-MAG_MIX`（10 例）；oracle 说明文字误传进 `oracle=`（6 例）；reduce FP `add_order_dep` 与 scatter `staged_rounding` 对位模式做 Python 取负 `-C["big"]`（得到错误位模式）——新增 `neg(dt, v)`（翻转符号位）修正。全部修复后自检 PASS。
- 发现的问题：无工具链缺陷。
- 12 条 G2 警告（shift/zip/reduce 无负向用例）：这三族对 i32/u32/f32 在规范层**没有可构造的非法 tuple**；其唯一非法情形（FP16/BF16 packed）已由 Phase 1 的 30 个 UN 探针覆盖。作为设计判断登记 → D-034。
- 是否影响旧文件：否。
- 下一步：登记 D-034 → 生成器（MLIR + check.c + 输入字节）→ 双后端编译 + gem5 执行 harness → 覆盖矩阵 / 用例清单 → 设计记录。

## 2026-12-07 03:30 — Phase 2 — 生成器 / 运行 harness / 正式全量运行（1258 例）

- 操作目的：把 1258 个用例规格变成可执行探针，双后端编译、链接、gem5 执行并采集 §16.2/§17/§18 证据。
- 新增文件：`src/generators/gen_cases.py`（用例 → MLIR + check.c + inputs.json + case.json；签名单一来源 `probe_params()`）；`src/runner/run_phase2.py`（并行 runner：lower/translate/llc/旧 Ruyi 汇编/新 Ruyi IR→asm→obj/链接/objdump/gem5+Exec 轨迹；每例 `result.json`；`run_meta.json` 含工具版本、gem5/配置/runtime glue 哈希、完整命令）；`tests/phase2/cases/{gather_id_shift,zip_unzip,reduction,scatter}/<case_id>/`（5033 文件）。
- 修改文件：`scripts/compare_backends.py`（新增函数级对比层，段级方法与结论不变，D-039）。
- 执行命令：`python3 src/generators/gen_cases.py --out tests/phase2`；`python3 src/runner/run_phase2.py --cases tests/phase2 --run results/phase2_runs/r7-p2-20261207T032243Z --jobs 24`；`python3 scripts/compare_backends.py --run results/phase2_runs/r7-p2-20261207T032243Z`。
- 工具版本：Buddy-MLIR v0.1.9（buddy-opt LLVM 24.0.0git）；新 Ruyi clang 24.0.0git（tarball 542365c9）；旧 Ruyi clang 24.0.0git（AME_llvm d51ccae5）；gem5 25.1.1.1-dev（sha256 与 `records/environment_snapshot.sha256` 一致）。全部记录于 `run_meta.json`。
- run_id：`r7-p2-20261207T032243Z`（结果目录 `results/phase2_runs/r7-p2-20261207T032243Z/`，约 543 MB，含未入库的 .o/.elf/m5out）。
- 结果：
  - **1258/1258 完成**：`COMPILED_RUN` 1238，`UN_OBSERVED` 20（全部负向用例，amestatus 恰为 0x1，md 未写）；0 个 COMPILE/LINK/RUN FAIL。耗时 114 s（24 并发）。
  - 证据交叉核对（1258 例）：DUT 在 Exec 轨迹中恰好命中 1 次 ×1258；轨迹 PC 与静态反汇编 PC 一致 ×1258；无 trap；profile 行 `N=4 UDS=32 owner=0 MS=1` ×1258；acquire 后 owner=1、release 后 ameown=0 ×1258；输入数组回读与设计字节一致（id 指令无输入，记 N/A_NO_INPUTS）。
  - `gem5_backend`：Buddy-LLVM ×1255，**Ruyi-LLVM ×3**（D-037 回退：Buddy 对象 `R_RISCV_HI20 out of range` 链接失败，lld 错误原文保留在 `result.json`）。
  - 双后端机器码：段级 `DIFF_SIZE` ×1258（纯对齐填充，D-039）；**函数级 `IDENTICAL` ×1255，`DIFF_FUNC` ×3**（即 D-037 的 3 例，各差 1 条常量池寻址指令）。
- 发现的问题：
  1. **harness 自伤（已修）**：check.c 调用顺序与 MLIR 签名分别推导，gather 三个指针轮转错位，所有阶段 rc=0 仍"成功"——由每族抽样解码对照抓到（D-038）。改为 `probe_params()` 单一来源后修正。
  2. `const` 输入数组传给 `uint32_t *` 触发 `-Werror`（改用显式转换，同 Phase 1 模板）。
  3. `input_integrity` 对无输入的 id 指令误报 False（改 N/A_NO_INPUTS；6 条派生字段已按正确逻辑重算，原始证据未动）。
  4. 后端差异（非 bug，D-037/D-039）：Buddy-llc 默认 small code model 的常量池绝对寻址 vs Ruyi medany 的 PC 相对寻址；以及函数对齐 4 vs 2 字节。
  5. 设计文字错误（已修，D-038）：scatter `expected_behavior` 曾把坐标写反；`staged_rounding`/`max_chain` 的"同一坐标四元素"需按方向选取。
- 是否影响旧文件：否（全部输出在新工作区；工具链/旧目录只读）。
- 下一步：生成 `data/coverage_matrix.csv`、`data/test_case_manifest.jsonl`、`docs/test_strategy.md`、`records/02_test_design.md`；入库策略（.o/.elf/m5out 不入库，hash 入 manifest）；Phase 2 报告与提交。

## 2026-12-07 03:42 — Phase 2 — 数据产品（coverage matrix / manifest / test_strategy / 02_test_design）与元数据修正

- 操作目的：把 1258 例的设计与运行证据聚合成任务书要求的 4 个交付物；交叉核对文档中的每个数字。
- 新增文件：`scripts/build_phase2_data.py`；`data/coverage_matrix.csv`、`data/coverage_matrix.md`、`data/test_case_manifest.jsonl`（1258 行 × 70 键）；`docs/test_strategy.md`；`records/02_test_design.md`。
- 执行命令：`python3 scripts/build_phase2_data.py --cases tests/phase2 --run results/phase2_runs/r7-p2-20261207T032243Z` → exit 0，87/87 COVERED，0 PROBLEM。
- 结果：
  - manifest 的 §6 `status` 对全部 1258 例取 `INCONCLUSIVE`（oracle 未建，D-040）；Phase 2 执行词汇在 `phase2_status`。
  - **元数据修正（D-041）**：`s_-9223372036854775808`（6 例）的 c = 0 而非 INT32_MIN，coverpoint 改 `SHIFT_ZERO`（gem5 实测与 `s_0` 逐字相同，实现正确）；12 个随机 shift 用例的 coverpoint 按实际 c 分类；scatter `tie_signed_zero`（4 例）描述按 add/max 区分。重新生成后 MLIR/check.c/inputs.json **0 字节差异**（逐文件比对），只同步 case.json 到 `tests/phase2` 与运行目录副本（180 文件，副本与真值 0 差异）。
  - 负向 20 例验证：md 未写 & amestatus==1 & 无 trap & owner 正常 = 20/20；gather 负向常量输入保持 6/6。
- 发现的问题：随机 seed 跨族重合 6 处（gather row vs shift row，见 02_test_design §5 #3），不影响可复现性，本轮不改；`inputs.json` 不自含 seed（02_test_design §5 #4）。
- 是否影响旧文件：否。
- 下一步：提交前检查（secret / 大文件 / __pycache__）、旧项目哈希复核、Phase 2 报告、提交并等待用户确认。

## 2026-12-07 — Phase 2 — 过程差错登记：Phase 1 证据文件被回归检查无意改写（已修复）

- 现象：为确认 `compare_backends.py` 新增函数级层不破坏 Phase 1 结论，执行了 `python3 scripts/compare_backends.py --run results/phase1_dtype_probe/run --out /tmp/opencode/p1_regress`。该脚本除写 `--out` 指定的 JSON/TXT 外，**还会把 `buddy.words` / `ruyi.words` 重写到 `--run` 目录**（每个探针 2 个文件，共 260 个）。因为我从仓库根目录以相对路径调用，objdump 头部行从绝对路径变成相对路径；指令字节行完全相同，但文件不再是 Phase 1 提交（`bff2e4c`）时的字节。
- 该改动随 Phase 2 主提交（`0aa6ebb7`）进入历史——`git status` 显示 265 个 `M` 时发现（预期只有 5 个已跟踪文件被改）。
- 修复：`git checkout bff2e4c -- results/phase1_dtype_probe/`，追加提交 `dcd9172b`（不改写历史）。`git diff bff2e4c -- results/phase1_dtype_probe` 为 0 字节。
- 回归结论本身有效：Phase 1 130/130 在段级与函数级均 `IDENTICAL`（输出在 `/tmp/opencode/p1_regress.json`，不入库）。
- 根因：`compare_backends.py` 对 `--run` 目录不是只读的。任务书规则要求历史证据不可变。**后续规则**：对已提交的运行目录只能用其副本做任何会写文件的检查；Phase 3 前给 `compare_backends.py` 加 `--words-dir` 或改为只在 `--out` 旁写 `.words`。
- 是否影响旧项目文件：否（旧项目哈希复核 rc=0，10525/10525）。影响的是新工作区内 Phase 1 的证据副本，已恢复。
- 决策人：OpenCode。用户知悉即可。

## 2026-12-07 03:45 — Phase 2 — 提交记录与阶段停止

- 提交（git main，本地，无远程）：`0aa6ebb7` Phase 2 主体；`dcd9172b` 恢复 260 个 Phase 1 `*.words`；`df501080` WORKLOG 登记；`cba2d519` Phase 2 报告 + README 进度。
- 提交后复核：旧项目 `sha256sum -c baseline_snapshot/old_project_full.sha256` rc=0（10525/10525）；工具链 `records/environment_snapshot.sha256` rc=0；证据链核对 1258 例运行目录副本 == 设计真值、5032 个 sha256 全部匹配。
- 阶段报告：`records/phase_reports/02_phase_report.md`。
- **Phase 2 停止，等待用户确认后进入 Phase 3**（待知悉事项 5 项见报告 §8）。

## 2026-12-07 04:10 — Phase 3 — 开始：只读证据盘点

- 用户指令：正式确认 Phase 2 完成，开始 Phase 3（独立参考模型与 Oracle）；只执行 Phase 3，完成后停止。
- 起始状态：git `main` @ `6ae1ab07`，工作区干净；`src/reference/` 为空目录；`tests/reference/` 不存在。
- 依据文件实况（不凭文件名假设）：`records/02_phase_report.md` **不存在**——Phase 2 报告实际位于 `records/phase_reports/02_phase_report.md`（提交 `cba2d519`，§5 规定的 `phase_reports/` 目录）。其余依据（任务书 v1.1、`records/02_test_design.md`、`docs/instruction_semantics.md`、`data/test_case_manifest.jsonl`、运行目录 `run_meta.json`/`result.json`/`inputs.json`）均存在。
- 已完成的只读检查：1258 用例的输入角色/输出数/链式结构；1238 合法用例输入+输出+gem5 证据齐全；20 负向用例 amestatus==1；**case.json 无数值形式 expected output（0/1258）**，只有文字 `expected_behavior`；精读规范原文 20 条指令的 Description/Operation（`docs/_spec_extract/Ztt-v0.6.fulltext.txt`，只读，不进 git）；规范 §6.2.3 canonical NaN、§2.4.3 FP 类参数（E5M10/E8M7/E8M23，RNE，Inf=1，Denorm=1）。
- 结果：`records/03_oracle_inventory.md`。
- 是否影响旧文件：否（全部只读）。
- 下一步：实现 `src/reference/`（dtype 编解码 + 20 条指令 + FP_ASSOC_SET）。

## 2026-12-07 04:20 — Phase 3 — 子任务 1：独立 IEEE 算术核心（`src/reference/ame_fp.py`）+ 独立交叉验证（`tests/reference/check_ame_fp.py`）

- 目的：Oracle 的数值地基。按 IEEE 754-2019 + Ztt §2.4.3/表 5 参数（FP16 E5M10、BF16 E8M7、FP32 E8M23；RNE；Inf=1；Denorm=1）用 `fractions.Fraction` 精确有理数实现，结果路径**不经 Python float**，每种 dtype 单独舍入一次（不统一转 FP32）。
- 文件：`src/reference/ame_fp.py`（classify / to_exact / from_exact(RNE) / fp_add / fp_max / fp_min / signed_value / to_signed；crosscheck 助手）；`tests/reference/check_ame_fp.py`（独立整数算术编码器 + 边界表）。
- 命令：`python3 src/reference/ame_fp.py 200000` → f32 add vs host binary32 0/200000；f16/bf16 全部 131072 个有限位模式精确 roundtrip + 与 host float32 widening 有理数相等；f16 add vs host 0/200000。exit 0。
  `python3 tests/reference/check_ame_fp.py` → 独立整数编码器：f16 0/10094、bf16 0/10451、f32 0/10451（边界表 × 边界表 + 欠溢/溢出偏置随机 + 精确 tie 构造）；特殊值规则 0 失败；溢出阈值/微小量/tie-even 0 失败。exit 0。
- 开发中发现并修正（均在提交前，由自检抓出）：
  1. `from_exact` 的"先在次正规量子网格舍入再 renormalise"假设错误 → 对某些输入断言失败/悄悄返回 Inf。改为在目标指数自身的网格上做 RNE。
  2. `fp_max`/`fp_min` 用 **绝对值** 比较（`to_exact` 返回 |v|）→ `max(-Inf,-0)` 得 -Inf。改用带符号值。
  3. `(-0,-0)` 的 max 返回 +0：规范只定义 "-0/+0 tie → +0"，同号零应保持。修正。
  4. 测试侧：max-normal 位模式构造错（得到 NaN 模式）、独立编码器 scale 方向反——这些是测试/参照的 bug，Oracle 结果未受影响；按原样记录以示交叉验证不是同义反复。
- 关键解释项（待写入 `docs/oracle_policy.md`）：canonical qNaN = RISC-V 定义（正号、指数字段全 1、尾数仅 MSB）：f16 `0x7E00`、bf16 `0x7FC0`、f32 `0x7FC00000`；溢出 → ±Inf；(-0)+(-0) = -0；x+(-x) = +0。
- 是否影响旧文件：否（仅新增文件）。
- 下一步：实现 20 条指令的参考模型（`src/reference/ame_model.py`）。

## 2026-12-07 04:31 — Phase 3 — 子任务 2：20 条指令参考模型（`src/reference/ame_model.py`）+ 黄金样例（`tests/reference/test_golden.py`）+ NumPy 差分（`tests/reference/check_model_vs_numpy.py`）

- 目的：按 Ztt v0.6 各指令 Operation 原文（§6.25–6.29、§6.100–6.116）逐元素实现 20 条指令；packed（f16/bf16，unit=32）按 §2.3/§2.3.2：寄存器 = sq0|sq1，reduce 逐方块独立。
- 文件：`src/reference/ame_model.py`（from_words/to_words、gather/id/shift/zip/unzip、reduce_line/reduce_square、scatter_add/scatter_max、association trees、evaluate(instruction, dtype, operands, shift, chain)）；`tests/reference/test_golden.py`（41 个手算黄金样例，覆盖 20 条指令、row/col 方向区分、重复索引、shift 0/边界、zip↔unzip 往返、整数正负零极值、FP 舍入/NaN/Inf/signed zero、packed f16/bf16、原始 bit pattern）；`tests/reference/check_model_vs_numpy.py`。
- 命令与结果：
  - `python3 -m pytest tests/reference/test_golden.py -q` → **41 passed**。
  - `python3 tests/reference/check_model_vs_numpy.py 20000` → int add/max/min 0/40000；f32 add/max/min 0/20000；f16 0/20000；f32 FP_ASSOC_SET（5 棵树用 NumPy 独立求值）0/20000；f16 0/20000；gather/shift/zip/unzip/scatter 与公式 0/5000。exit 0。
- 开发过程（如实）：黄金样例初版 18 个失败。逐个判定后：**1 个模型 bug**（reduce mnemonic 解析 `split(".")` 期望 3 段）已修；**其余全部是测试期望的手算错误**——row-gather 的恒等索引写成了 col 模式、row shift 方向写反、f16 常量记错（0x4400=4.0 非 8.0）、scatter 忘加 dst 初值、行列模式混淆、signed-zero 列/行混淆、reduce 的 lines 形状（[sq][line]）。模型在所有分歧中均正确；这些错误本身说明"手工可核对"的期望也需独立验证，因此追加了 NumPy 随机差分。
- 规范解释（进入 oracle_policy）：`effective_index` = 低 32 raw bits → U32 → 低 log2(N) 位；shift c = rs1 低 32 位有符号；`zero(Md[md])` = 全零位（FP 的 +0）；scatter 顺序升序行主序、首贡献读指令前 md；scatter-max "interpreting each in its own datatype" 在 md/ms1 同 dtype 时与目的域等价。
- 是否影响旧文件：否。
- 下一步：核实 FP_ASSOC_SET 的 5 棵树是否全部为规范允许；实现比较 harness `src/reference/compare_oracle.py`。

## 2026-12-07 04:45 — Phase 3 — 子任务 3：比较 harness（`src/reference/compare_oracle.py`）+ 判别力验证（`tests/reference/check_harness_discrimination.py`）

- 目的：对 Phase 2 的 1258 个用例，用独立 Oracle 与 gem5 实际输出比较；负向用例按契约单独判定；输出 Phase 3 manifest。
- 检查/修改的文件：只读 Phase 2 的 `case.json`/`result.json`/`check.c`/`*.mlir`；修改仅限 Phase 3 新文件。
- 新增文件：`src/reference/compare_oracle.py`、`tests/reference/check_harness_discrimination.py`、`data/test_case_manifest.phase3.jsonl`、`data/oracle_comparison.phase3.csv`、`data/oracle_mismatches.phase3.json`、`results/phase3_oracle/compare_log.txt`。
- 执行命令：
  - `python3 src/reference/compare_oracle.py --jobs 24`（全量 1258）
  - `python3 tests/reference/check_harness_discrimination.py`（对全部 1238 合法用例 + 20 负向用例做内存内变异，不写任何文件）
- 结果：
  - 全量：PASS 1258 / FAIL 0 / INCONCLUSIVE 0 / UNSUPPORTED 0 / NOT_RUN 0。
  - 判别力：5373 个有效变异全部检出（0 漏检），917 个为恒等变异（交换本来就相等的行/列）；负向 20×5=100 个契约破坏全部 FAIL。
  - `json_expected_match` = `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2` ×1258：Phase 2 的 case.json **不含数值期望**（只有文字 `expected_behavior`），不得伪造。
- 发现的问题（如实）：
  1. **harness 自身 bug（已修）**：初版 `compare_negative` 用 `dict(ins_after)` 且对 gather/id 用例 `pre=None` 时 md 检查退化为空检查（恒真）。修正：md pre-image = 探针 `mls.rm` 加载的内存——scatter 为 `case.inputs.dst`，其余为 check.c 的 `out0[]` 哨兵（从文件解析，并与 case.inputs.dst 交叉核对，不一致则拒绝判定）。修正后 20 个负向用例的 6 项检查均为真实证据。
  2. `--only` 匹配 0 个用例时曾静默输出空统计，已加保护（返回码 2）。
  3. **Phase 2 元数据与 Oracle 不一致**：Phase 2 声明 `oracle_method=FP_ASSOC_SET` 的 18 个 FP reduce-add 用例中，17 个在 Oracle 独立计算下 5 棵树结果全同（单值）；138 个 FP reduce-add 中仅 **1 个**（`R7-mreduceadd_col-bf16.add_order_dep`）集合真正非单值（{0, 1.0, 2.0}，已用精确分数独立复算）。即 Phase 2 的"顺序相关"分类是设计期保守声明，未实际计算——属测试设计期声明问题，非 DUT 语义问题。
  4. 唯一非单值用例：gem5 输出 0，对应左深树 `(((a+b)+c)+d)`，在集合内 → PASS；但不能据此宣称 gem5 的树已确定（单点证据）。
- 是否影响旧文件：否。
- 下一步：`docs/oracle_policy.md`、`records/03_oracle_validation.md`、decisions.md 追加 Phase 3 决策、阶段报告。

## 2026-12-07 04:50 — Phase 3 — 子任务 4：比较策略文档（`docs/oracle_policy.md`）+ Phase 2 文字期望交叉核对（`tests/reference/check_prose_claims.py`）

- 目的：把比较规则、容差来源、规范未明确事项（E1–E10）成文；用 Oracle 逐条核对 Phase 2 `expected_behavior` 文字中可机器核验的具体声明（E9 承诺的交叉核对）。
- 规范核实（`docs/_spec_extract/Ztt-v0.6.fulltext.txt` 只读）：
  - ln 568–600 Table 4/5：rounding_mode 在描述符 bits 25:22；解码 Phase 2 探针实际使用的 7 个描述符：FP16 `0x14300110` E5M10、BF16 `0x20300110` E8M7、FP32 `0x20300120` E8M23，均 rnd=0000(RNE)、Inf=1、Denorm=1，与 `ame_fp.FMT` 一致。
  - ln 1313–1316 §6.2.3："rounds a finite result once using the destination datatype's rounding mode"（对 reduce-add 不适用：§6.100 每节点各自舍入，§6.2.3 明示不覆盖累加行为）；"Any NaN input or invalid operation produces the destination datatype's canonical quiet NaN"——**未给位模式**（E1）。
  - ln 1982–2006 §6.25："low 32 raw bits … form an unsigned U32 value … effective column index is the low log2(N) bits"。
- 执行命令：`python3 tests/reference/check_prose_claims.py` → 10 条声明 / 2263 个（声明,用例）对：PASS 2159、NOT_EXERCISED 313、FAIL 4（全部是同一条**Phase 2 文字声明错误**，见下）、EXC 0。exit 0。
- 发现的问题：
  1. **Phase 2 文字声明错误**：`R7-m{col,row}{zip,unzip}_ew-i32.same_value` ×4 的 `expected_behavior` 写 "[inputs identical -> outputs identical]"。按 Ztt §6.28/6.29，ms1 装 A、B 的**前半**，ms2 装**后半**，A==B 时 ms1≠ms2（每个元素与自身交错）。Oracle 与 gem5 一致（如 col zip A=[101..404] → ms1=[101,101,102,102,…]，ms2=[103,103,104,104,…]）。Oracle 按规范判定；Phase 2 文件不改，记为声明错误。
  2. 本脚本初版 3 个错误（已修）：`Format` 对象误用下标；shift 未取 rs1 低 32 位有符号（18 例假 FAIL——反证了"只用低 32 位"规则）；same_value 按错误 prose 写的检查。均通过重新按规范推导修正，未改任何期望以迁就模型。
  3. 证据覆盖缺口：E4 "No semantic-zero term" 的直接证据只有 3 例（`mreduceadd_col-{f16,bf16,f32}.all_neg_zero`，gem5 输出 −0）；`row` 方向没有全 −0 线的用例，`signed_zero` 用例是 −0 与 +1.0 混合（−0 被吸收，不检验该项）。
- 是否影响旧文件：否。
- 下一步：`records/03_oracle_validation.md`、decisions.md 追加 D-042+、`records/phase_reports/03_phase_report.md`、README、SHA-256 清单、提交。

## 2026-12-07 04:56 — Phase 3 — 子任务 5：验证报告、阶段报告、决策、哈希复核、提交

- 目的：按任务书 §九/§6.3 出具 Phase 3 报告；登记决策；提交前保护性核验。
- 新增/修改：`records/03_oracle_validation.md`、`records/phase_reports/03_phase_report.md`、`records/decisions.md`（追加 D-042…D-047）、`README.md`（进度表）、`docs/oracle_policy.md`（E1/E4 补证据、§9.2 补 same_value）、`records/phase3_files.sha256`（16 个新文件，程序计算，`sha256sum -c` rc=0）。
- 最终一次全量复跑（文档定稿后、提交前）：
  - `python3 -m pytest tests/reference/test_golden.py -q` → 41 passed
  - `python3 tests/reference/check_ame_fp.py` → ALL PASS
  - `python3 tests/reference/check_model_vs_numpy.py 20000` → ALL PASS
  - `python3 src/reference/compare_oracle.py --jobs 24` → 1258 PASS / non-PASS 0
  - `python3 tests/reference/check_harness_discrimination.py` → undetected 0, ALL DETECTED
  - `python3 tests/reference/check_prose_claims.py` → ALL SPEC-CORRECT CLAIMS HOLD
- 保护性核验：
  - 旧项目 `cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` → rc=0（10525 项）
  - `sha256sum -c records/environment_snapshot.sha256 --quiet` → rc=0
  - `git diff bff2e4c -- results/phase1_dtype_probe | wc -c` → 0
  - Phase 2 manifest / cases / run dir / generators / runner / Phase 0–2 记录：`git status --porcelain` 0 行
  - 秘密扫描：无；`__pycache__` 已删除（0 残留）；`git add -A --dry-run` 20 个文件全部为 Phase 3 产物或 append-only 记录；无 spec PDF/fulltext。
- 发现的问题（本子任务）：首版报告的 Ztt 章节号多处写错（zip/unzip 互换、reducemax/min、id），已按规范目录 ln 99–105 / 185–189 更正；D-046 误引 D-016 已改为 D-026。`ame_model.SPEC_SECTION` 经核对一直正确。
- 是否影响旧文件：否。
- 下一步：**停止，等待用户确认后再进入 Phase 4**（不自动进入）。

## 2026-12-07 05:50 — Phase 4 开始 — 输入压力测试与数据类型测试：任务书阅读、输入盘点、范围决策

- 用户指令："接着开始Phase 4吧"。任务书 Phase 4（ln 500–556）、§18 Phase 4 补充（ln 1315–1327）、§8 停止条件、§9 首轮门槛已重新阅读。
- 任务书要求摘要：(1) 独立 stress-policy 库（27 个可选策略，按指令语义选择）；(2) dtype 执行顺序 7 步（先 Phase 1 矩阵 → 只对 SPEC_SUPPORTED 做正向 → 明确不支持的只做有限负向且不计语义 FAIL → 未明确的暂停并记录 → **每个 dtype 分别记录 Dialect/lowering/backend/assembler/ELF/gem5 各阶段结果** → FP16/BF16/FP32 不可互相替代、分别记录 descriptor/encoding 与 oracle → gem5 不支持记 GEM5_UNSUPPORTED，不改 gem5/工具链）；(3) §18：同一 MLIR → 同一 .ll → Buddy + Ruyi → 机器码比较 → 选 ELF 跑 gem5 → 分阶段归档，不把编译失败混为语义失败；(4) 输出 src/generators/、tests/dtype/、data/datatype_support_matrix.csv、records/04_stress_and_dtype_runs.md。
- 输入盘点（只读，以仓库当前版本为准）：
  - `data/datatype_support_matrix.csv` **已存在**（Phase 1 产物，commit bff2e4c）：106 行；spec_support = SPEC_SUPPORTED 76 / SPEC_UNSUPPORTED 30；SPEC_UNCLEAR 0；dialect_verifier 106 DIALECT_ACCEPTED；lowering 106 LOWER_SUPPORTED；buddy/ruyi backend 106 BACKEND_SUPPORTED；gem5_runtime 76 GEM5_SUPPORTED / 30 UNSUPPORTED(UN=1)；oracle_status 106 "PENDING (Phase 3 reference model)"。该文件是 Phase 1 受保护文件 → **不得覆盖**。
  - 规范明确不支持的组合：gather/shift/zip/unzip/scatter 的 FP16、BF16；mcolid/mrowid 的 FP32、FP16、BF16；gather/scatter 的 FP 索引矩阵；索引元素类型 i16/u8（本机 packed，D-036）。
  - 可复用流水线（只 import，不修改 Phase 2 文件）：`src/generators/gen_cases.py` 的 render_mlir / render_check_c / OWNERSHIP_MLIR（纯函数，只依赖 case dict 字段）；`src/runner/run_phase2.py`（参数化 --cases/--run，不绑定 Phase 2 生成器；自动做 Buddy + Ruyi 双后端编译、链接、gem5、trace 抽取）；`scripts/compare_backends.py`（会把 *.words 写进 --run 目录 → 只对副本运行）；`src/reference/compare_oracle.py` 的 compare_case（只依赖 manifest 行的 case_dir/run_dir）。
  - HEAD = 529e9280，工作区干净。
- 范围决策（D-048 起，详见 records/decisions.md）：
  - Phase 4 的矩阵输出取 `data/datatype_support_matrix.phase4.csv`：继承 Phase 1 的 106 行（spec_support 逐行继承、不重判），增量添加 Phase 4 的逐阶段列与逐 dtype 的 oracle/stress 统计；Phase 1 文件原样保留。
  - 策略库是**新的独立模块** `src/generators/stress_policies.py`（27 个策略全部实现，带按指令族的适用性声明与自检），不复用 Phase 2 的 case_builders 模式；探针模板复用 gen_cases 的渲染函数以保证与 Phase 1/2 逐字一致。
  - 测试目录 `tests/dtype/`（任务书指定）；运行目录 `results/phase4_runs/<run_id>`（新建，唯一）。
- 是否影响旧文件：否（本条目之前未做任何修改）。

## 2026-12-07 05:57 — Phase 4 — 子任务 1：独立 stress-policy 库（`src/generators/stress_policies.py`）

- 目的：任务书 Phase 4 要求的独立策略库——26 个策略名逐一实现（20 value + 5 index + 1 scatter，与任务书 ln 504–531 的列表一一对应）+ 17 个 shift 标量值；策略按指令族选择（`APPLIES` / `policies_for(family, dt)`）。
- 设计：每个策略是纯函数 `(dtype, rng) -> 原始元素位模式`（32 位 dtype 16 个元素；packed f16/bf16 32 个 = 2 个逻辑方块）。不调用 DUT/Dialect/后端/gem5。FP 值按 dtype 分别精确编码（f16 用 `struct 'e'`、bf16 用"f32 低 16 位必须为 0"的精确性检查、f32 用 `struct 'f'`）——**f16/bf16 的值不经 FP32 中转**；不精确的值抛异常，绝不静默舍入。
- **import 时 / `__main__` 自检**：每个策略 × 每个 dtype × 20 个 seed 都必须满足其名字声明的性质（`CHECKS` 表），结果 ALL PASS。
- 自检在开发中抓出的真实错误（全部在策略库自身，均已修）：
  1. `all_positive` bf16 的 pool 含 1e8——不是 bf16 精确值（需要 27 位有效数字）。改为用 `_is_exact` 在构建 pool 时过滤，并换成 2^26 等精确值。
  2. u32 的"负数"：`all_negative` / `alternating_sign` 对 u32 无意义 → 在 `policies_for` 中排除（抛异常而非悄悄产出别的）。
  3. `near_zero` u32 的 `randint(-3, 3)` 会回绕成 0xFFFFFFFD → u32 分支改为 0..3。
  4. `large_magnitude` f16：big×2 = 65536 > maxf 65504 → 溢出；pool 改为由格式上限过滤（f16 只有 2^15 本身可用）。
  5. `large_magnitude` 的 pool 含 big/2（低于声明的门槛 |x| >= 2^(bias-1)）→ 去掉。
  6. `near_overflow` u32 pool 误含 0x7FFFFFFF / 0x80000000（到两端都 ≈ 2^31）→ 去掉。
  7. `reduction_adversarial` u32 序列改为 [MAX, 1, 2, 1]（3 个不同值；精确和 2^32+3 → 回绕到 3）。
- 规范核实（只读 `docs/_spec_extract/Ztt-v0.6.fulltext.txt`）：§6.25 ln 1993–1995 "Packed datatypes are unsupported"；§6.27 "Packed datatypes are unsupported and are handled according to the unsupported-datatype-tuple contract"；§6.29 ln 2001–2006 同。→ gather/shift/zip/unzip × FP16/BF16 = **SPEC_UNSUPPORTED（规范明文）**，非 SPEC_UNCLEAR。与 Phase 1 矩阵一致。
- 运行：`python3 src/generators/stress_policies.py` → "stress_policies self-check: ALL PASS"，exit 0。
- 是否影响旧文件：否。

## 2026-12-07 06:00 — Phase 4 — 子任务 2：stress 用例生成器（`src/generators/gen_stress_cases.py`）+ Oracle 纯软件预检

- 目的：对每条指令的每个 SPEC_SUPPORTED dtype，按 `stress_policies.policies_for(family, dt)` 生成策略全覆盖的用例；探针模板复用 Phase 2 的 `gen_cases.render_mlir / render_check_c / OWNERSHIP_MLIR`（import，不复制、不修改），输出结构与 Phase 2 相同以供 `run_phase2.py` 直接消费。
- 组合规则（按指令语义选择，避免无意义的笛卡尔积膨胀）：
  - gather：每个值策略 × 5 个索引策略（Int32）；u32 索引 dtype 只配 `index_random_legal`（唯一使 i32/u32 原始位不同的策略）。
  - id：每个整数 dtype 1 例（无数据输入）。
  - shift：17 个标量 × 可识别 ramp；其余每个值策略 × 3 个代表性标量（0 / +1 / |c|>=N）。首版 17×全部策略 = 799/指令属设计膨胀，已收敛。
  - zip/unzip：(A, B) = 相邻策略配对，保证每个策略作为 ms1/ms2 各出现；另加 1 例 A==B（D-045）。
  - reduce：每个值策略 1 例（两方向）。
  - scatter：dst = uniform_constant（每次写入可见），values = 每个值策略；索引 `index_repeated` / `index_random_legal`（u32 只配后者）；另加 `scatter_collision_heavy`。
- 合法性由规范层推导（`design_base.SPEC_SUPPORTED` + `IDX_LEGAL`），不手写断言；生成器与规范层不一致会直接抛错。
- 结果：`python3 src/generators/gen_stress_cases.py --out tests/dtype/stress_v1` → **2322 例**（gather 564、id 4、shift 366、zip 200、reduce 576、scatter 612；f32 746 / i32 708 / u32 628 / bf16 120 / f16 120）。每个 (指令, dtype) 格的适用策略全覆盖，程序核对无缺口。
- 发现并修正的策略库问题：`reduction_adversarial` 首版按行写 [B,1,1,-B]，对 **col 归约每列是 4 个相同值**（顺序无关）→ 改为 M[i][j] = seq[(i+j) mod 4]（每行每列都是 seq 的旋转），自检新增"每行每列 ≥3 个不同值"性质。SHIFT_AMOUNTS 两个 tag 重名（out_neg）→ 改名并加 tag 唯一性自检。
- **Oracle 纯软件预检**（不跑 gem5）：Phase 3 的 `ame_model.evaluate` 对 2322 例全部产出期望、0 异常。FP reduce-add 的 5 棵树集合分析：**29 / 120 例非单值**（`reduction_adversarial` 在 f16/bf16/f32 × row/col **6 格全部非单值**）——Phase 3 报告缺口 M1（Phase 2 仅 1/138 非单值、无法区分结合树）由此补上。

## 2026-12-07 06:20 — Phase 4 — 子任务 3：全量 gem5 运行 + §18 双后端对比 + Oracle 判定 + 结合树观察

- **冒烟**（`results/phase4_runs/smoke_v1`，14 例覆盖每个指令族 + packed dtype）：14/14 COMPILED_RUN，Oracle 14/14 PASS。端到端管线（生成器 → Phase 2 runner → Phase 3 Oracle）打通。
- **全量**（`results/phase4_runs/stress_v1`，2322 例，`--jobs 24`）：runner exit 0，217 s，**2322/2322 COMPILED_RUN**；0 编译/链接/运行失败。注意 runner 的 run_id 前缀是 `r7-p2-`（硬编码，D-049），Phase 4 以目录名标识。
- **§18 双后端对比**（`compare_backends.py`，在本轮新建的 run 目录上运行；自检 12/12 PASS）：**函数级 2322/2322 IDENTICAL**（Buddy-LLVM 与 Ruyi-LLVM 对同一 .ll 的探针函数机器码逐字相同）；段级 DIFF_SIZE 2322 为 D-039 已解释现象（对齐填充/.eh_frame）。与 Phase 2 的 3 例 DIFF_FUNC（D-037 shift 常量池）不同，Phase 4 的 shift 用例全部 IDENTICAL——Phase 4 未触发链接回退，2322 例的 ELF 全部由 Buddy-LLVM 产出（`gem5_backend = Buddy-LLVM` 2322）。
- **Oracle 判定**（`scripts/build_phase4_data.py`，复用 Phase 3 的 `compare_oracle.compare_case`）：**PASS 2322 / FAIL 0 / INCONCLUSIVE 0 / UNSUPPORTED 0 / NOT_RUN 0**；阶段失败 0；§18 的 18 个绑定字段缺失 0。判定方法分布：EXACT_BITWISE 1336、EXACT_BITWISE+FP_SPECIAL 866、FP_ASSOC_SET 120。
- 产物：`data/stress_case_manifest.phase4.jsonl`、`data/stress_policy_coverage.phase4.csv`、`data/datatype_support_matrix.phase4.csv`（D-048）、`results/phase4_runs/stress_v1/phase4_summary.json`。
- **FP_ASSOC_SET 的判别力**：120 例中 **29 例非单值**（bf16 11 / f16 13 / f32 5；非平凡线 bf16 27 / f16 34 / f32 9），其余 91 例为单值集合（顺序无关，不构成结合树检验——如实区分，D-044 口径）。Phase 2 为 1/138 非单值。
- **结合树观察**（`scripts/analyze_assoc_tree.py` → `data/assoc_tree_observation.phase4.json`）：在全部 **70 条非平凡线**上，DUT 的实际值都与左深树 `(((L+L)+L)+L)`（按升序索引逐个累加）一致，**0 反例**；其中 8 条线左深树是**唯一**匹配的树形（其它线有多棵树恰好算出同一值）。规范 §6.100 将树形定义为 implementation-defined → 这是 **DUT 行为刻画（观察）**，不是符合性判定；它回答了 Phase 3 报告 §7 的"DUT 结合树形不可判定"。
- 分析过程中我自己的一个错误：首个临时分析脚本把 `all_association_results` 返回的 `[(shape, result)]` 元组直接与整数比较，得出"没有任何树匹配"的假结论，与 Oracle 的 PASS 矛盾；核对模型函数的返回形状后修正。教训：临时分析脚本与已验证的 Oracle 矛盾时，先怀疑分析脚本，再去读被调用函数的实际契约。
- WORKLOG 自身的一次写入事故：本条目第一次追加时用了非引用 heredoc 且正文含反引号，bash 把反引号当命令替换执行，写入了 15 行损坏文本；已截断（保留第 1–492 行完好内容，备份在 /tmp/opencode/WORKLOG.damaged.bak）并用引用 heredoc 重新追加。此后 WORKLOG 追加一律使用 `<<'EOF'`。
- 是否影响旧文件：否（Phase 1/2/3 文件零修改）。

## 2026-12-07 06:25 — Phase 4 — 子任务 4：数据产品（manifest / 覆盖表 / dtype 矩阵）审计与运行记录

- `scripts/build_phase4_data.py`：生成 `data/stress_case_manifest.phase4.jsonl`（2322 行）、`data/stress_policy_coverage.phase4.csv`（1744 行）、`data/datatype_support_matrix.phase4.csv`（106 行 × 38 列）；exit 0，problems 0。
- 矩阵审计：106 行 = Phase 1 的 106 行（逐行继承）；76 个 SPEC_SUPPORTED 行**全部**有 Phase 4 证据（0 空格）；30 个 SPEC_UNSUPPORTED 行标注 NOT_RUN_PHASE4 且不计语义 FAIL；Phase 1 的 `datatype_support_matrix.csv` 未修改（sha256 668f5d46…03ebc，git status 无变化）。
- 矩阵行语义澄清：DATA 行 sum(phase4_cases) = 2322（精确）；6 个 INDEX (ms2) 行（data i32 × index u32）是同一批 u32 索引用例（100 例）的交叉视图，不是额外用例。INDEX 行的 `phase4_policies` 改为显示 index_policy；docstring 写明行语义，防止读者把矩阵求和误读为用例总数。
- 任务书第 6 步（FP16/BF16/FP32 分别记录）：manifest 新增结构化字段 `descriptor_encoding / mlir_element_type / spec_dtype_name / element_bits / packed_16bit / fp_format`；矩阵新增 `phase4_fp_format`（FP16 E5M10 packed / BF16 E8M7 packed / FP32 E8M23）与 `phase4_oracle_method_split`（按 dtype 分开的 oracle 方法分布）。策略库 `stress_policies.DTYPES` 与规范层 `design_base.DTYPES` 的 descriptor 编码一致（5 dtype × 全部用例）。
- 覆盖表审计：26 个任务书策略名**全部**在 gem5 上真实执行（无一遗漏）；每个格对 `policies_for()` 无缺口；状态列求和 2322 PASS。
- `records/04_stress_and_dtype_runs.md`：运行记录（结论摘要、环境与 run 标识、设计规则、用例数矩阵、策略覆盖、Oracle 方法按 dtype 分布、FP_ASSOC_SET 判别力、结合树观察、UNSUPPORTED 格的规范原文依据、矩阵、§18 对比、归档类别、自我纠正清单）。所有数字由脚本从数据文件读出；文档中 3 个截断哈希已用脚本核对与真实值一致。
- 运行证据摘要（2322 例全部一致）：`EXECUTED_DUT_HIT`、`amestatus=0`、DUT 命中 1 次、trace PC 与静态反汇编一致、owner 获取/释放 OK 且释放后清零、输入完整性 True（4 个 id 用例无输入 = N/A_NO_INPUTS）、8 阶段 rc 全 0。
- 是否影响旧文件：否。

## 2026-12-07 06:35 — Phase 4 — 子任务 5：阶段报告、哈希复核、再生一致性、提交

- `records/phase_reports/04_phase_report.md`（与 Phase 3 同构的 8 节）、README Phase 表更新（Phase 4 行；"4–7" → "5–7"）。
- 提交前保护性检查（全部通过）：旧项目 10525 文件 `sha256sum -c` rc=0；环境快照 rc=0；`results/phase1_dtype_probe` 对 bff2e4c 零字节差异；Phase 2/3 的全部受跟踪文件（run 目录、manifest、src/reference、Phase 2 生成器与 runner、Phase 1 矩阵）`git status` 零修改。已跟踪文件改动仅 README / WORKLOG / decisions 的追加。
- 秘密扫描：新增源码 / 脚本 / 数据 / 记录文件 0 命中；`__pycache__` 已清除。
- **再生一致性**：从源码重新生成 2322 例到临时目录，MLIR / check.c / case.json / inputs.json 共 9288 个文件与已运行用例逐字节相同（0 不一致）；manifest 的 `mlir_sha256` 与磁盘上 MLIR 的实际哈希 2322/2322 一致（运行的确实是源码生成的探针）。
- `records/phase4_files.sha256`：2341 条（19 个主文件 + 2322 个 case.json），`sha256sum -c` rc=0。
- 提交内容审计：`results/phase4_runs` 将提交 53710 个文本证据文件（log/json/asm/words/mlir/probe_fn dis/ll/c），与 Phase 2 同构；`.o`/`.elf`/完整 `.dis`/exec.log 被 .gitignore 排除；无 >1 MB 文件。
- 下一步：**停止，等待用户确认后再进入 Phase 5**（不自动进入）。

## 2026-12-07 06:50 — Phase 5 开始 — 语义变异测试：任务书阅读、输入盘点、方案决策

- 用户指令："开始Phase 5测试"。Phase 5 结束后停止，等待确认后再进入 Phase 6。
- 任务书阅读（只读 `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`）：Phase 5 ln 557–673（5.1 安全边界 / 5.2 R7 变异算子目录 23 个 / 5.3 结果分类与 mutation score / 5.4 三方对照 A-B-C / 5.5 八项检查与五个输出）；§18 Phase 5 补充 ln 1328–1335（语义 mutation 与后端差分严格分开，`SAME_LENGTH_DIFFERENT` / `DIFFERENT_LENGTH` 不是自动 KILLED）；§8 停止条件 ln 924–935（"变异操作无法证明是有效、非等价 fault"必须暂停）；§9 首轮门槛第 6 项（至少四类指令各一组语义 mutant）。
- 输入盘点：`src/mutation/`、`results/mutation/`、`tests/mutation/` 仅为 Phase 0 的 `.gitkeep` 骨架；旧项目的"4 种变异均被抓到"无留证（D-007，不引用）。现有测试集 = Phase 2 的 1258 例 + Phase 4 的 2322 例，全部已在 gem5 执行且基线 Oracle PASS（A = PASS 已成立）。
- **方案决策（D-052，详见 decisions.md）**：
  1. 变异对象 = 新工作区中的**测试语义层副本**（§5.1 允许）：`src/mutation/operators/` 下的 mutant DUT 模型，按 §5.2 目录逐算子实现错误语义；**不修改** Buddy/LLVM/gem5、TableGen/ODS/lowering、任何历史 MLIR/JSON/reference model/结果。
  2. mutant 的错误计算路径由算子**显式定义**（如 axis swap = 用 row 原语代替 col 原语），正确原语来自 Phase 3 已验证模型（import，不复制）；mutant **不是**"oracle 结果 + 篡改"。
  3. **非等价性门**：每个算子必须附构造性 witness（具体输入上 mutant 输出 ≠ oracle 输出）；无 witness 的算子不进入 campaign（§5.2 第 5 条 / §8 停止条件的应对）。
  4. 判定 = §5.4 三方对照：A（gem5 基线 vs oracle，已有）→ B（mutant vs oracle）→ C（基线 vs mutant 逐位）。测试输入 = Phase 2/4 的真实 gem5 输入（3580 例）。
  5. `M-DTYPE-01`（descriptor 错误）在模型层无对应物 → 作为 **MLIR 层 mutant**（mutant MLIR 副本，改 descriptor 属性）单独处理，走真实后端 + gem5；不与模型层 mutant 混算。
  6. 后端差分（§18）与 mutation score 严格分开：本阶段的 KILLED 只来自"mutant 输出 vs 独立 oracle"。

## 2026-12-07 07:10 — Phase 5 — 子任务 1：变异算子目录 + mutant DUT 模型 + 非等价性门

- `src/mutation/operators/catalog.py`：任务书 §5.2 的 23 个算子 ID 逐一处理——20 个建模（每个有唯一 ID、定义、适用指令、预期影响、legality 谓词、示例，`check_catalog` 结构自检通过）；2 个如实记录为模型层不适用：`M-DTYPE-01`（descriptor 错误，模型层无对应物 → 转 MLIR 层 mutant 单独处理）、`M-DTYPE-02`（累加精度降级：R7 的算术只有 FP reduce-add / scatadd，其精度固定为 Md[md]、只有结合树形 implementation-defined，不存在合法的"其它精度" → UNRESOLVED）。
- `src/mutation/operators/mutant_model.py`：mutant DUT（语义层副本，D-052）。每个算子类是**显式的错误计算路径**，调用 Phase 3 模型的已验证原语（import，不复制、不修改）：M-AXIS-01 = 用 AXIS_TWIN 指令的原语；M-INDEX-01 = 索引 (idx+1) mod N；M-RED-03 = 折叠 vals[1:]；M-SCAT-01 = 覆盖而非累加；M-SCAT-03 = 重复索引只保留首个贡献；M-STORE-02 = 首个输出寄存器保留指令前镜像……mutant **不是**"oracle 输出 + 篡改"。
- `M-RED-04` 的适用范围收窄为 max/min（add 用首元素初始化，"改初值为 0 并折叠全部 4 个"与原语义等价 → 不能进分母，已在目录 definition 中写明 EQUIVALENT 论证）。
- FP reduce-add 上漏元素的 mutant（M-RED-03）只有 3 个叶子：Phase 3 模型的 5 树函数正确地断言 4 叶子并拒绝；mutant 侧用模型自己的通用树枚举（`_trees` / `evaluate_tree`）对 3 叶子枚举 Catalan(2)=2 棵树（`_fold_any`），不改模型。
- **非等价性门** `src/mutation/operators/witness.py` → `data/mutant_witnesses.json`：对每个 (算子 × 指令 × SPEC_SUPPORTED dtype) 三元组用定向探针（ramp / identity / 转置 identity / 26 个 stress 策略 / 索引策略 / 17 个 shift 标量 / 随机填充）搜索构造性 witness。结果：**388 / 388 有 witness，0 UNRESOLVED**。witness 记录 probe 序号、首个差异元素、输入/oracle 输出/mutant 输出的 sha256。
- **门的反向验证**：把 oracle 自身当作 null mutant 喂给门 → 388 个三元组 **0 个** witness（门对恒等情况不误报）。
- 开发中我自己的错误（均已修）：(a) `mutant_applies` 用空 case 调 legality，导致全部 shift 算子被误判为不适用（门首次运行报 18 个 UNRESOLVED）——先怀疑门本身，逐层调试后发现；(b) `find_witness` 的 `max_probes` 按枚举索引而非实际尝试数计，shift 探针排在末尾被截断；(c) M-STORE-02 对 packed dtype 只取了第一个逻辑方块（16 元素而非 32），形状断言抓到；(d) witness 对 packed FP reduce-add 的输出误做了 unpack（模型返回的已是元素列表）；(e) 两次 edit 的 oldString 范围大于意图（删掉了相邻函数头），重读发现并修复——再次印证"编辑后必须重读"。
- 是否影响旧文件：否（Phase 3 模型、Phase 4 策略库均只读 import）。

## 2026-12-07 07:40 — Phase 5 — 子任务 2：模型层 campaign（3548 个真实 gem5 输入 × 388 mutant）+ 审计

- `src/mutation/run_campaign.py` → `data/mutant_manifest.jsonl`（每 mutant 一行：status / 三方对照计数 / killing case 的 id·seed·input hash·首个差异字 / 存活样本）、`data/mutant_summary.json`。
- 测试集 = 现有测试集的真实 gem5 输入：Phase 3 manifest 1238 合法例（去 12 个 chain 例）= 1226 + Phase 4 manifest 2322 例 = **3548**，A（gem5 基线 vs oracle）全部 PASS。
- B 判定**复用 Phase 3 Oracle 的同一组函数**（`compare_exact` / `compare_assoc_set` / `to_output_words` / `inputs_hash`，import，不改），不存在第二套判定标准。C = 基线输出 vs mutant 输出的逐 32 位字比较（NaN 以原始模式比较）。
- 结果：**388 mutant：KILLED 388 / SURVIVED 0 / STILLBORN 0 / EQUIVALENT 0 / INCONCLUSIVE 0 / UNRESOLVED 0；Mutation Score = 388 / 388 = 1.0000**。(mutant × input) 对：SPEC_VIOLATION 16411，INDISTINGUISHED 4297，EXACT_DIVERGENCE_ONLY 0。
- 对"满分"的审计（不直接采信）：(a) 只有 58/388 个 mutant 在**每个**合法输入上都被杀，其余 330 个在部分输入上 INDISTINGUISHED（对称源、identity 索引、常数源、scatter 的恒等写入）——判定不是无条件 FAIL；(b) kill 方法分布 EXACT_BITWISE 1766 / FP_ASSOC_SET 150；(c) 各 dtype 均有 kill（bf16/f16/f32/i32/u32）；(d) M-STORE-02 的 229 个 INDISTINGUISHED 全部是"dst 镜像 == 期望输出"的输入（scatmax 的 dst 已 ≥ 全部 values、scatadd 的 values 全 0、zip/unzip 的 all_zero 类），是真实的不可区分输入，不是判定错误。
- 本轮修复的自身 bug（修复前的首轮结果 70 STILLBORN / 测试集只有 Phase 4——未采信，先查原因）：(1) `_idx()` 未调用 `effective_index`：Phase 4 stress case 的索引高位是可忽略垃圾位（如 `ce35abbf`），scatter 算子越界、index 算子语义偏离目录定义——已改为先取有效索引；**该修复改变了 M-INDEX-*/M-SCAT-* 的实际语义，witness 门与 campaign 均在修复后重跑**；(2) `operands_of()` 未装入 `dst` 镜像（M-STORE-02 需要指令前镜像）；(3) Phase 3 manifest 的 oracle 判定在顶层而非 `oracle` 子字典——统一两种结构后 Phase 2 的 1226 例进入测试集；(4) witness 输出路径少了一级（写到 `src/data/`），已移到 `data/` 并删除误建目录。
- 是否影响旧文件：否。Phase 2/3/4 的 manifest、case.json、结果目录全部只读。

## 2026-12-07 07:55 — Phase 5 — 子任务 3：MLIR 层 M-DTYPE-01（mutant MLIR 副本，真实后端 + gem5）

- `src/mutation/gen_mlir_dtype_mutants.py` → `tests/mutation/mlir_dtype/`（116 个 mutant case，Phase 2 runner 的目录布局）+ `data/mutant_mlir_dtype_manifest.json`（每个 mutant 的 pre/post MLIR sha256、unified diff sha256、harness 与源 case 逐字节相同的断言）。构造：复制一个已执行的 Phase 2 case，只替换 `ame.msettyp` 的 data descriptor 立即数（i32↔u32↔f32，每种 (指令 × dtype) 取一个代表 case × 2 个目标类型 = 58 × 2 = 116），指令、`!m` 元素类型、check.c、输入全部不变。机器码对比确认：mutant 与源 case 的 DUT 指令序列除 `lui/addi` 装入的 descriptor 外完全相同。
- 真实管线运行 `results/mutation/mlir_dtype_v2/`（`src/runner/run_phase2.py` 原样使用）：116/116 COMPILED_RUN，gem5 rc 0、无 trap、DUT 命中 1、owner OK → 无 STILLBORN。
- 首轮代表 case 用了 `all_zero`（`results/mutation/mlir_dtype_v1_all_zero_inputs/`，保留作记录）：全零输入下 int/fp 的 add/max/min 结果相同，36 个 reduce mutant 全部"等价"——这是**我的选例缺陷**（输入无判别力），不是等价证明。改用有判别力的输入（`random1` / `dst_mixed_sign` / `s_1` / `sentinel`）重做 v2。
- v2 判定 `src/mutation/judge_mlir_dtype.py`（复用 Phase 3 oracle 函数，判 mutant 输出 vs **原始 dtype** 的 oracle）：KILLED 45，首轮不可区分 71。
  - KILLED 45 = 4 个 `mid.ew` int→fp（**amestatus.UN = 1，输出保持哨兵**——硬件拒绝 FP 目的，与 Phase 1 矩阵 "FP dst for id = SPEC_UNSUPPORTED" 一致）+ 41 个输出不同。
  - 不可区分 71 = 36 个纯数据移动（gather/shift/zip/unzip，预期等价）+ 8 个 i32↔u32 的 add（预期等价）+ 27 个 reduce/scatter 的其它组合。
- **单输入不可区分 ≠ EQUIVALENT**（§5.4）：对 27 个中的 19 个 arithmetic 组合做定向反例搜索 `src/mutation/search_dtype_counterexample.py`：oracle 在 400 个探针内能区分的 11 个 → 生成 follow-up 真实 case（`tests/mutation/mlir_dtype_followup/`）；不能区分的 8 个全部是 i32↔u32 的 add（**真等价**：模 2^32 加法与符号无关；搜索中加了断言守卫该论证）。另 8 个 mrowscatmax 等价候选中，oracle 自身在该输入下 i32/u32/f32 三种类型结果相同（已验证）→ 属于输入性质，归入 19 个搜索对象。
- **作废一次 follow-up 运行**（`results/mutation/mlir_dtype_followup_v0_INVALID_old_harness/`，保留作记录）：首版 follow-up 只改了 `inputs.json`、原样复制了 `check.c`，而 **guest 侧 check.c 硬编码输入**（历史契约 isa/main.c）——gem5 实际跑的是旧输入，11 个"KILLED"无效（信号：`dut==oracle(new)` 全部为 False）。修正为用 Phase 2 的 `gen_cases.render_check_c` 重新渲染 harness，并在判定脚本里加 harness 完整性检查。
- 有效 follow-up `results/mutation/mlir_dtype_followup_v1/`：11/11 COMPILED_RUN、UN=0；**11/11 KILLED 且 DUT 输出 == mutant dtype 的 oracle**（闭环证据：故障确实注入并生效，且 ≠ 原类型 oracle）。
- 最终 `src/mutation/finalize_mlir_dtype.py` → `data/mutant_mlir_dtype_final.jsonl`：**116 mutant：KILLED 56 / SURVIVED 0 / EQUIVALENT 60（52 纯位搬运 + 8 整数 add，均有证明）/ STILLBORN 0 / INCONCLUSIVE 0 / UNRESOLVED 0**。MLIR 层 mutation score = 56 / 56 = 1.0000，与模型层分数、后端差分**分开报告**（§18）。
- 架构观察（非符合性判定）：gem5 的 reduce/scatter 语义由寄存器 descriptor 字段决定（follow-up 11/11 输出精确等于 mutant 类型 oracle），与 Ztt 机器编码不含类型位的设计一致。
- 是否影响旧文件：否。历史 Phase 2 case 只读；`run_phase2.py`、`gen_cases.py` 只读 import。

## 2026-12-07 08:05 — Phase 5 — 子任务 4：单指令隔离 + 最小化（§5.5 第 7 条）

- `src/mutation/minimise_kills.py` → `data/mutant_minimal_counterexamples.json`：对 20 个算子类各取一个代表 KILLED mutant（优先 i32），从真实 killing case 出发逐字简化输入（0 → 1 → 2 → 3，保留 kill 的替换才接受），得到最小反例。
- 结果：非零字数 16–44 → **0–2**；每条记录含单条指令、变异定义、shift、最小输入、首个差异字。M-RED-04 的最小输入是全零（oracle max = 0，mutant 错误种子 = INT_MAX）；M-STORE-02 的最小化表明其 kill **不依赖哨兵**（dst 原值 0 ≠ gather 结果 1）。
- 本轮自身 bug（首版结果 18/20 全零且 first_diff=None，未采信）：`killed()` 沿用了**原始输入**的 oracle 去判**简化后输入**的 mutant 输出——判定标准与输入不一致，全零输入被误判为"仍被杀"。修正为对每个 trial 输入重算同一输入的 oracle，并加断言"最小输入必须 kill"。新增 `src/mutation/common.py`（first_diff / fmt_diff / n_diff）消除三处手写的 `next((...))` 表达式（此前因括号写错三次）。

## 2026-12-07 2026-12-07 07:37 — 勘误（Phase 3 prose 核对统计）— 用户核对问题 2

- 用户指出：Phase 3 报告 prose 检查"总计 2263 对，PASS 2159 + NOT_EXERCISED 313 + FAIL 4 = 2476"不自洽。
- 复跑 `python3 tests/reference/check_prose_claims.py`，实际 TOTAL 行：`n=2263  PASS=2263  FAIL=4  N_EX=313  EXC=0`。恒等式 `n = PASS + FAIL + N_EX + EXC` 对 10 条声明逐行成立（3+0+135=138、12+0+104=116、4=4、2+0+62=64、1238、78+0+12=90、4、0+4=4、558、364）。
- 结论：**报告文字错误，脚本与数据无误**。"2159" = 2263 − 104（chained 声明的 NOT_EXERCISED 数），是 TOTAL 行 n 减去一个分项，没有任何一列等于它；真实 PASS 为 2263。03 阶段报告 §5 与 `records/03_oracle_validation.md` 已就地勘误（这两份是本工作区文档，非历史文件）；WORKLOG 按append-only 规则不改旧行，仅追加本条。脚本 `check_prose_claims.py` 零修改。

## 2026-12-07 07:37 — 对上一条勘误条目自身的更正

- 上一条标题的时间戳重复（脚本把 `date` 输出又套进了一个日期模板），正确时间是 2026-12-07 07:37 UTC。按 append-only 规则不改旧行，在此更正。
- 上一条写"'2159' = 2263 − 104，是 TOTAL 行 n 减去一个分项"——这是把一个数值巧合当成了因果解释，撤回。准确表述：**2159 无法从脚本输出复现，脚本没有任何一列等于它；当初如何算出该数已无法确认。** 可确认的只有：真实 PASS = 2263，n = PASS + FAIL + N_EX + EXC 对 10 条声明逐行成立。03 阶段报告中的同一句话已同步改为"来源不明"。

## 2026-12-07 07:39 — 哈希清单说明：Phase 3 清单中 2 个文档条目因勘误而失效（非数据损坏）

- 现象：提交 `ec260bf88` 后 `sha256sum -c records/phase3_files.sha256` rc=1，失败项恰为 `records/03_oracle_validation.md` 与 `records/phase_reports/03_phase_report.md`——即本次勘误（prose 核对统计 PASS 2159 → 2263）修改的两份文档。Phase 3 的脚本、manifest、CSV、JSON、run 目录全部仍通过。
- 处理：按规则不改写历史清单 `phase3_files.sha256`。本条登记勘误后的新哈希，供日后复核：
  - `records/03_oracle_validation.md`  ebf02ad393374d7cf86afdd85ea562ce242e494f51f3126b34f926debdcdf97b
  - `records/phase_reports/03_phase_report.md`  ea7e93f3b7550794b9782f85151ee394f314b333573d61110fa9488cf7b34235
- 复核 Phase 3 清单时的预期结果：**仅此 2 项 FAILED 即为已知状态**；出现任何第 3 项才是异常。

## 2026-12-07 08:15 — Phase 5 收尾（用户确认原始数据复核后的 6 项指示）— 完成

触发：用户“Phase 5 的原始数据复核结果我已经确认”，要求 6 项收尾，约束：不重跑已有测试、不修改历史版本文件、不重新执行 gem5、不改 LLVM/Ruyi/gem5 环境、不覆盖已有结果。本条记录全部 6 项的做法与核实结果；细节决策见 D-054。

### 第 1 项 — Phase 3 prose claim 统计（2159）
- 只读复跑 `tests/reference/check_prose_claims.py`（脚本不写任何文件；仅它自己读 manifest/oracle）。实跑 TOTAL 行：n 列打印为空、PASS=2263、FAIL=4、N_EX=313、EXC=0。
- **发现第一次勘误（提交 `ec260bf88`）仍有两处错**：(a) 当时说“n = PASS+FAIL+N_EX+EXC 成立”是对的，但沿用了“2263 对”这个错误前提；(b) 本次我第一次改写时又把恒等式错写成 `n = PASS+FAIL+EXC`（N_EX 正交）——程序逐条核对 10 条声明后撤回。**正确口径**：n 是 (声明,用例) 对数；`n = PASS+FAIL+NOT_EXERCISED+EXC` 逐声明成立（10/10）；10 条声明 n 之和 **2580**；2263 是 PASS 总数；2159 不可复现、来源不明。
- 改动（就地勘误，文档类）：`records/phase_reports/03_phase_report.md` §5 表格行改为“2580（声明,用例）对 | PASS 2263 / FAIL 4 / NOT_EXERCISED 313 / EXC 0”，并新增口径说明段 + 逐声明构成表（10 行 + 合计，数字由程序从脚本输出解析）；`records/03_oracle_validation.md` 第 6 项同步。
- **提交记录更正**：`ec260bf88` 的 message 写 `(n = PASS+FAIL+N_EX+EXC = 2263)`，其中 n 应为 2580（2263 是 PASS）。Git 历史不改写；以本条与随后的收尾提交 message 为准。

### 第 2 项 — 12 个 zip/unzip round-trip 用例的排除
- 在 05 报告新增 §3.1 专段、`records/05_mutation_testing.md` §2、方法论 §13 中明确记录：是哪 12 个（`R7-m{col,row}{zip,unzip}_ew-{i32,u32,f32}.{rt_uz,rt_zu}`）、为什么排除（单指令 mutant 模型；链上非等价性不可用现有 witness 门证明；两条都变异无 fault model）、由谁排除（`run_campaign.load_cases()` 读 `case.json` 的 `chain`）。
- **范围声明**：Mutation Score 1.0000 不证明“测试集能发现往返恒等性的破坏”。核实：zip/unzip 单指令输入 304 个（Phase 2: 104，Phase 4: 200）已进入测试集，作用于 zip/unzip 的 6 个算子（M-AXIS-01、M-ZIP-01/02/03、M-STORE-01/02，60 个 mutant）全部 KILLED；MLIR 层 58 个源 case 不含 round-trip。
- 自我更正：专段初稿写了“M-AXIS-01 式轴互换可能被逆操作抵消”——这是未验证的推测，已删除，只保留可验证论证。

### 第 3 项 — 3548 / 388 / 20708 三个计数
- 05 报告 §1 第 4 条、§5 数量表（新增“评估对 20708”“若为笛卡尔积会是 1 376 624”“每 mutant 评估输入数规则”“最多/最少”四行）、`records/05` §2 与 §3.1 表（新增 (指令,dtype) 格 / 评估对 / SV / IND 四列，由 manifest 程序生成并断言：每行 mutant 数与指令数同原表、对数 = SV+IND、总和 20708 = 16411 + 4297）、方法论 §1/§2/§8、README Phase 5 行。全部明确写出“不是完整笛卡尔积”。

### 第 4 项 — 支持矩阵过期 oracle_status
- 发现：`datatype_support_matrix.phase4.csv` 的 `oracle_status` 列也全部是 “PENDING”——它原样继承了 Phase 1 的 20 列。两个历史文件都不改（`.phase4.csv` 在 `phase4_files.sha256` 中；原始文件 sha256 仍为 668f5d46…）。
- 新增 `data/datatype_support_matrix.final.csv`（106 行 × 39 列）由 `scripts/build_final_support_matrix.py` **计算**得出（不手填）：SPEC_SUPPORTED 的 70 个 DATA 行 `PASS=n3+n4 (phase2 n3 + phase4 n4)`，和为 **3560 = 1238 + 2322**（含 12 个 round-trip 的 Oracle PASS；3560 是 Oracle PASS 用例数，不是 Phase 5 变异测试集的 3548——我最初把断言写成 3548，被脚本拦下后更正）；30 个 UNSUPPORTED 行 `UNSUPPORTED (UN=1; no numeric oracle)`；6 个 INDEX 交叉视图行按 index u32 子集计数；新增 `oracle_status_source` 列。除 `oracle_status` 外所有列与 `.phase4.csv` 逐字相同（已程序核对）；PENDING 行 0。

### 第 5 项 — 哈希清单已知差异
- `records/phase3_files.sha256` **不改写**。新增机器可读登记 `records/phase_files.errata.json`（Phase 3 清单 2 项：`03_oracle_validation.md`、`03_phase_report.md`；Phase 5 清单 3 项：`docs/mutation_methodology.md`、`records/05_mutation_testing.md`、`records/phase_reports/05_phase_report.md`——均为本次收尾的文档勘误），记录原哈希、当前哈希与变更原因。
- 新增 `scripts/check_phase_errata.py`：对 `records/` 下所有 `phase*_files.sha256` 统一检查——FAILED 集合必须恰等于登记集合；登记路径再次漂移 = 异常；清单被改写使 rc=0 而登记非空 = 异常；登记项只允许文档（data/results/scripts 的变化永不登记）。当前结果：phase3 16 条 FAILED=2（登记 2）、phase4 2341 条 FAILED=0、phase5 8149 条 FAILED=3（登记 3）→ rc=0。
- 反向控制（在临时副本上，不触碰仓库）全部 rc=1：第三个 FAILED 路径；登记路径再次漂移；登记文档回退为 Phase 5 提交内容（同时触发两条异常）；results/ 条目被改；数据文件被伪登记；历史清单被改写。
- 自我更正：核对脚本初版从 stderr 读 FAILED 行（实际在 stdout）、WARNING 数字取错 token 位——都被真实运行暴露后改为正则；临时副本缺目录导致一次反向控制“没测到目标分支”，已换完整副本重测。

### 第 6 项 — 一致性检查
- 新增 `scripts/check_phase5_closeout.py`（33 项）：从原始数据重算每个数字并断言文档引用一致——测试集 3548 = 1226 + 2322（12 个 chain 由 `case.json` 重新数出）；388 mutant KILLED/SURVIVED；评估对 20708 = 16411 + 4297 + 0；58/388 全输入 killed；MLIR 116 = 56 + 60；EQUIVALENT 60 = 48 + 4 + 8；kill 机制 4 + 52；follow-up 11/11 KILLED 且 DUT == 新 dtype oracle；首轮搜索 11 + 8；witness 388；最终矩阵 106 行 / 0 PENDING / 3560；git：`data/results/tests/src` 自 `2effc88f2` 起无任何已跟踪文件变化、data 下仅新增 `datatype_support_matrix.final.csv`。
- 检查过程中的一致性修正：(A) **EQUIVALENT 60 的分解**：文档原写“52 纯位搬运 + 8 整数 add”，实际首轮 71 个候选 = 48 纯位搬运 + 4 `mid.ew` i32↔u32 + 8 整数 add + 19 待搜索。id 的输出不是输入的置换（它不读源操作数）；正确依据是 Ztt §6.26/§6.108——id 只写 j/i ∈ {0,1,2,3}，i32 与 u32 位模式相同、与输入无关。已改为 48 + 4 + 8（总数 60 不变）；`data/mutant_mlir_dtype_final.jsonl` 中这 4 条的 `reason` 仍是旧措辞，数据产物不改写，文档注明。(B) 方法论 §11 的“19 个”补全为 71 = 48+4+8+19、19 = 11 + 8。(C) 检查脚本自身 4 项误报（把我新写的否定句“不是 388 × 3548”和引述原错误的句子当成违规）——改为只禁止旧的肯定句式，并用 3 组反向控制验证检查仍有效。
- 提交记录：`2effc88f2`、`ec260bf88`、`d8563a527` 的 subject 与文档一致；仅 `ec260bf88` message 中的 n 值需更正（见第 1 项）。

### 未做 / 边界
- 未重新执行 gem5；未改 LLVM/Ruyi/gem5/Buddy；未改任何历史文件（三个历史清单、两份历史矩阵、全部 data/results）；`tests/reference/check_prose_claims.py` 未改。
- README 进度表 Phase 5 行仍为“完成，停止，等待用户确认后进入 Phase 6”。

### 2026-12-07 08:16 — 收尾提交前保护性检查（补记）
- 旧项目 `baseline_snapshot/old_project_full.sha256` → rc=0，10525/10525。
- 工具链 `records/environment_snapshot.sha256` → rc=0（15 项）。
- 快照 `baseline_snapshot/manifest.sha256` → 233/233 快照副本完好。**注意**：该文件是 4 列清单（sha256_after_copy / snapshot_path / sha256_original / original_path），**不是 `sha256sum -c` 格式**；直接喂给 `sha256sum -c` 会 233 行全部 “FAILED open or read”，这不是异常。必须按列 1 == sha256(列 2) 校验。
- 三张阶段清单经 `scripts/check_phase_errata.py`：phase3 FAILED=2（登记 2）、phase4 FAILED=0、phase5 FAILED=3（登记 3）→ rc=0。`scripts/check_phase5_closeout.py` → 33/33。
- `__pycache__` 已清理；中间产物 `records/phase3_files.errata.json`、`scripts/check_phase3_errata.py` 已被通用版本取代并删除（未提交过，不构成历史）。

### 2026-12-07 08:17 — 收尾提交 `3975de655` 后复核：一处检查脚本缺陷及修正
- 提交后复核：旧项目 10525 rc=0；工具链 `records/environment_snapshot.sha256` rc=0；快照 manifest 233/233；三张阶段清单经 errata 核对 rc=0（phase3 FAILED=2 / phase4 0 / phase5 3，均恰等于登记集合）；`sha256sum -c` 原始 rc：phase3=1、phase4=0、phase5=1（与登记一致）。
- **`scripts/check_phase5_closeout.py` 提交前 33/33、提交后 2 项失败**——已查明，不是数据问题：两条 git 断言把“唯一变化 = 新增 final.csv”绑定在提交前的表现形式（未跟踪 → diff 为空、status 为 `??`）上；提交后同一真实状态表现为“新增的已跟踪文件”，断言写法失效。数据零变化。
- 修正：改为 3 条描述**已提交收尾状态**的断言（自 `2effc88f2` 起 data/results/tests/src 下唯一已跟踪差异 = 新增 `final.csv`；无已修改/删除的已跟踪文件；无未跟踪文件），并在 docstring 与注释中明确该脚本应在收尾提交**之后**运行。完整副本（`git clone`）上的反向控制：数据被改、results 被改、多出未跟踪文件 → 全部 rc=1；真实提交后状态 34/34 rc=0。
- 我一度把新断言描述为“与提交状态无关”，控制 B（`git rm --cached` 模拟未跟踪）证明该说法不成立，已撤回并改为上述明确前提。
- 本次仅修改 `scripts/check_phase5_closeout.py` 与追加 WORKLOG；脚本不在任何阶段哈希清单中。

## 2026-12-07 09:18 — Phase 6 开始：失败隔离、最小化与 Bug 归档

### Phase 6-0 重读任务书与盘点处理对象
- 重读任务书 v1.1 Phase 6（ln 675–714）、§18 Phase 6 补充（ln 1337–1353，10 类根因字段）、§8 停止条件。工作区干净，HEAD `ba5c58089`。
- 盘点前五阶段遗留的全部"失败 / 差异 / 观察"（从 manifest 与 run 目录数出，不凭记忆）：
  - Phase 2：1258 例 Buddy/Ruyi 编译全部 rc=0；**Buddy 对象链接失败 3 例**（`R7-mcolshift_ew_x-{i32,u32}.random0`、`R7-mrowshift_ew_x-f32.random0`，`R_RISCV_HI20 out of range: 524289`），runner 按既定决策 D-037 回退为 Ruyi 对象链接并上 gem5（`gem5_backend=Ruyi-LLVM`，`buddy_link_status=FAIL` 如实记录）；函数级机器码 DIFF_FUNC 3 例 = 同一批 case，每例恰 1 个指令单元不同。
  - Phase 3/4/5：Oracle FAIL 0；无 SURVIVED；无 STILLBORN。
  - 观察项（非 Bug）：FP reduce-add 结合树 = 左深树（implementation-defined，§6.100）；`mid.ew` FP 目的 UN=1；gem5 reduce/scatter 语义由寄存器 descriptor 字段决定；30 个 SPEC_UNSUPPORTED 格 UN=1。
  - 旧项目 `issues/buddy-mlir/` 4 个 Buddy-MLIR 负向探针 issue（本工作区未复现）。
- Phase 2 报告 §8 第 1 条曾把"D-037 是否在 `bugs/` 立项"留给用户决定 → 本阶段处理。

### Phase 6-1 对 D-037 的根因复核（只读，先于实验）
- 逐指令比对两个 `.o`：3 例差异均为同一对字节 `000006b7`（`lui a3, 0`）vs `00000697`（`auipc a3, 0`），**AME 指令（msettyp / mls.rm / mcolshift.ew.x / mss.rm）逐字节相同**；3 例在 gem5 上 Oracle 全 PASS。
- 恰好这 3 例的 `buddy.s` 含常量池 `.LCPI0_0`（1258 例中仅此 3 例）：随机 64 位 shift 标量不能由少量指令合成，llc 把它放进常量池。
- **发现 D-037 的根因表述有误**：原文"link.ld 把常量池放在距 .text 524289 字节处"。实测（历史 `probe_ruyi.elf`）：probe 在 `0x80000a72`，常量池目标 `0x80000e20`，相距仅 942 字节。524289 实为 lld 对 `R_RISCV_HI20` 的计算值 `(S + 0x800) >> 12`（S = 常量池**绝对地址** `0x80000e20`）——`R_RISCV_HI20` 是 medlow **绝对**重定位，要求符号绝对地址在 ±512 KiB 内；`link.ld` 把一切链接到 `0x80000000`（2 GiB），任何绝对 `lui %hi` 寻址在该布局下都超范围，与"距离"无关。该表述会误导修复方向（调整常量池位置无效，须改 code model）。
- 关键事实：Buddy 路径的 `buddy-llc` 调用**没有** code model 参数（runner 第 211 行，照搬历史管线），而 Ruyi 路径（`NEW_MARCH`）与链接命令（`LINK_FLAGS`）都带 `-mcmodel=medany`。两条路径编译选项**不对称**。

### Phase 6-2 隔离复现实验 R7-EXP-001（用户批准；不跑 gem5；全新目录；不改历史文件）
- 用户指示 8 条：默认参数一次 + `-mcmodel=medany` 对照一次；独立输出目录；不改原始 MLIR/IR/工具链/历史结果；不跑 gem5；保存 `.o`/链接日志/重定位/反汇编；记录输入 SHA-256/工具链版本/结果；**结果与原结论不一致则暂停归档、不得强行得出原结论**。
- 脚本 `src/isolation/exp_001_buddy_mcmodel.py`；输出 `results/phase6_isolation/R7-EXP-001/`。输入 = 历史 run 目录中现成的 `buddy.ll`（只读）；llc → strip `.attribute 5` → 旧 Ruyi clang 汇编 → 旧 Ruyi clang 链接，参数逐字照搬 `src/runner/run_phase2.py`。对象：3 个链接失败例 + 3 个无常量池的负向对照（`R7-mcolshift_ew_x-i32.s_0`、`…-i32.random1`、`R7-mrowshift_ew_x-f32.s_1`，历史均 IDENTICAL）。
- **预测在实验前写定**：P1 A 组复现 `lui %hi` + 链接失败 HI20 超范围；P2 B 组 `auipc %pcrel_hi` + 链接成功；P3 B 的 probe 函数机器码 == 历史 `ruyi.o`；P4 对照组 A == B == 历史 `buddy.o` 且都链接成功。
- **实验设计错误（已更正，如实记录）**：第一次运行时 B 组用的是 `-mcmodel=medany`——那是 clang 驱动的参数，`buddy-llc` 报 `Unknown command line argument`。llc 自己的选项是 `--code-model=<tiny|small|kernel|medium|large>`（RISC-V：small = medlow，medium = medany）。这次失败本身暴露了 D-037 的一个**未经验证的隐含假设**——"给 buddy-llc 加 `-mcmodel` 即可修复"从未成立，不能用这种方式表述修复路径。更正为 `--code-model=medium` 后整体重跑；第一次运行的半成品目录（仅含该次自身输出）已删除。按用户第 8 条，此处曾暂停分析，确认是实验设计错误而非原结论错误后才继续。
- 另一处自我更正：实验脚本最初自带一个 ELF 函数读取器，与已验证的 `scripts/compare_backends.py::elf_functions` 在 12 个历史对象上**全部不一致**（按地址范围找段而非 `st_shndx`，可重定位对象各执行段地址均为 0，取错偏移）。在用它判定前被等值测试拦下，已删除并改为 import 已验证实现（单一真值来源）。
- **结果：4 条预测全部成立（rc=0）**
  | 组 | llc | 常量池寻址 | 重定位 | 链接 |
  |---|---|---|---|---|
  | A 默认（3 例） | 0 | `lui a3, %hi(.LCPI0_0)` | `R_RISCV_HI20` / `R_RISCV_LO12_I` | **失败**，`524289 is not in [-524288, 524287]` |
  | B `--code-model=medium`（3 例） | 0 | `auipc a3, %pcrel_hi(.LCPI0_0)` | `R_RISCV_PCREL_HI20` / `R_RISCV_PCREL_LO12_I` | **成功** |
  | 对照 A / B（3 例） | 0 / 0 | 无常量池 | — | 0 / 0 |
- 复现的忠实度（文件级 SHA-256）：A 组重新生成的 `buddy.o` 与历史 `buddy.o` **哈希完全相同**（6/6）；对照组 A 与 B 的 `.o` 哈希相同且等于历史 `buddy.o`（3/3）→ `--code-model=medium` 对无常量池代码**零影响**，AME 指令编码与 code model 无关。
- P3 的精确界定：B 的 `.o` 与历史 `ruyi.o` **整文件哈希不同**，但全部 3 个函数（probe / acquire / release）**逐字节相同**；差异仅在 `.riscv.attributes`、`.eh_frame`、`.llvm_addrsig` 和函数间对齐填充（.text 58 vs 54 字节）——即 Phase 2 D-039 已记录的"段级 DIFF_SIZE / 函数级 IDENTICAL"。因此 P3 的正确表述是**函数级机器码相同**。
- 根因数值的最终验证：B 组链接成功的 ELF 中常量池符号地址 S = `0x80000e20`，`(S + 0x800) >> 12 = 524289` = A 组与历史链接错误中的数值。D-037 的"距离 524289 字节"表述被实验否定，"绝对地址超出 HI20 范围"表述被实验证实。
- 工具链版本（记录于 `experiment.json`）：buddy-llc LLVM 24.0.0git；旧 Ruyi clang 24.0.0git（AME_llvm d51ccae5a843）。gem5 未执行。

### 2026-12-07 09:22 — Phase 6-3 根因数值的判别性验证（含一次被拦下的"巧合当证据"）
- 缺口：Phase 6-2 中写了"B 组 ELF 中常量池符号地址 S = 0x80000e20"，但该验证当时**并未成功执行**（`.LCPI0_0` 是局部符号，链接后不在 ELF 符号表里，按符号名查找得到 None）。在把数字写进 Bug 条目之前补做，并用**有判别力**的方式。
- 第一次尝试（无判别力，已作废）：在整个 ELF 中取第一对 `auipc`+`ld` → 抓到的是启动代码（`0x800007fe`），S = `0x80000ea8`，`(S+0x800)>>12` 也等于 524289。原因：链接地址 `0x80000xxx` 的**任何**地址都落在同一页，该算式对它们全部成立——"数字对上"在这里不能证明 S 是常量池。同时该位置的 8 字节 ≠ case 的 shift 值，暴露了抓错位置。若只看"524289 对上了"就会把巧合当证据。
- 正确做法（有判别力）：(1) 只在 `<probe_*>:` 函数范围内取 `auipc a3` 与 `ld a2, imm(a3)`，S = PC + imm(auipc) + imm(ld)；(2) 在 ELF 全文件搜索 case 的 64 位 shift 值的 8 字节模式，经段表映射到 vaddr；(3) 要求二者相等。另记一次实现错误：`objdump -h` 的第一个十六进制列是 size 不是 offset，导致第一次按偏移读池内容得到 0，改用 ELF 段头（sh_addr / sh_offset）换算。
- 结果（3/3）：S = `0x80000e20`（probe 内 `auipc` @ `0x80000a74`/`0x80000a6c`，`ld` 偏移 `0x3ac`/`0x3b4`）；该 8 字节模式在 ELF 中**唯一**出现在 vaddr `0x80000e20` = S → S 是常量池槽位；`(S + 0x800) >> 12 = 524289` = 历史链接错误数值 = A 组链接错误数值。
- 结论：**D-037 "距 .text 524289 字节" 的表述被实验否定；"常量池绝对地址的 HI20 页号超出 ±512 KiB 范围" 被实验证实。**
- 教训入档：(a) 一个验证若对其试图区分的假设**双方都给出同一结果**，它就没有判别力（此处"任何 0x80000xxx 地址都算出 524289"）；(b) WORKLOG 里不能写"已验证"而实际验证脚本失败——Phase 6-2 那一句在写时是未验证的断言，本条予以更正。

### 2026-12-07 09:29 — Phase 6-4 归档前的事实核对（4 项断言经程序全量核实，2 处自我更正）
- 目的：R7-001 / README / WORKLOG 中由我写下的断言，在进入 Phase 6 主输出之前逐条回到原始产物核实。
- **核实成立**：(a) 1258 个历史 `buddy.s` 与 `ruyi.s` 全量扫描，含 `.LCPI` 的恰好 3 例，两后端相同；(b) `backend_compare_func_verdict`：IDENTICAL 1255 / DIFF_FUNC 3；(c) 3 例 `spec_section` = §6.27（i32/u32）/ §6.109（f32），seed = 2026120800 / 2026121800 / 2026122850，legality = LEGAL；(d) descriptor 由 IR `msettyp` 立即数算出：i32 `1073741856` = `0x40000020`，f32 `540016928` = `0x20300120`。
- **更正 1（根因类别数）**：Phase 6-0 与 `bugs/README.md` 写"§18 的 10 类根因字段"——**错，任务书 §18（ln 1341–1351）是 11 个类别**（含 `SPEC_INTERPRETATION`）。README 已改为 11；本条更正 WORKLOG 旧行，旧行不改。
- **更正 2（常量池触发条件——一次被全量核对拦下的自拟规则）**：最初在 R7-001 写"随机 64 位 shift 标量不能由少量指令合成"，随即发现反例 `R7-mcolshift_ew_x-f32.random0`（shift `0xffffffff_e0abb73e`，51 个置位，却无常量池：`lui a0, 920251; addi a0, a0, 1854` 即可合成，因为它是符号扩展 32 位值）。改写为"高 32 位不是符号扩展 ⇒ 常量池"后，对 90 个 shift 例全量核对，**仍有 18 个反例**（`s_4294967297` = `0x1_00000001`、`s_9223372036854775807`、`s_-9223372036854775808` × 6 个 instr-dtype 组合）：后端用 `li`+`slli`+`addi`、`li -1`+`srli`、`slli 63` 等短序列合成。最终 R7-001 **不采用任何自拟算术判据**，只陈述直接观察（是否出现 `.LCPI`）与"由后端常量合成能力决定"这一事实，并列出被否决的规则及其反例数。
- **精确化（距离数字）**：D-055 中"实测常量池距 probe 函数 942 字节"附带的算式含糊。精确值（历史 `probe_ruyi.elf`）：`auipc` @ `0x80000a72`，`ld` 偏移 `0x3ae` ⇒ S = `0x80000e20`；S 距 `auipc` 942 字节（u32 例 934），距 probe 符号（`0x80000a62`）958 字节（u32 例 962）。无论取哪一个，都与 524289 相差 5 个数量级——D-037 的"距离"表述不成立这一结论不受影响。
- 教训入档：对"为什么会这样"的解释，如果是从样本归纳的规则，必须对**全量**做核对后才能写进归档；写进去的应当是观察与被否决的规则，而不是一条看起来合理的因果。

### 2026-12-07 09:36 — Phase 6-5 勘误 E-2：Phase 5 文档中的指令名 `mid.ew` 不存在
- 发现途径：核实 triage 文档 OBS-2 的证据引用时，按 `instruction == "mid.ew"` 筛选 `data/mutant_mlir_dtype_final.jsonl` 得 0 行；进一步检索发现 **R7 没有 `mid.ew` 这条指令**——任务书 §1.2 的 20 条清单（§6.25–6.29、§6.100–6.116）里没有它，变异数据里也从未出现。正确的名称是 `mcolid.ew`（Ztt §6.26）/ `mrowid.ew`（§6.108）；"`mid.ew`" 是我在 Phase 5 期间对这两条 id 指令的**错误缩写**。
- **数据无误**：4 个 EQUIVALENT（`mcolid_ew` / `mrowid_ew` 的 i32↔u32）与 4 个 KILLED（int→fp，`kill_mechanism=AMESTATUS_UN_AND_OUTPUT`）逐条从 `mutant_mlir_dtype_final.jsonl` 核实，均属这两条指令；错的只是文档里的名字。
- 传播范围（全仓扫描，含 `results/` 以外全部目录）：Phase 5 产出文档 10 处（`records/05_mutation_testing.md` 3、`records/phase_reports/05_phase_report.md` 4、`docs/mutation_methodology.md` 3）、`README.md` 1 处、**`scripts/check_phase5_closeout.py` 的 2 条断言**（它们断言错误字符串存在——即复核脚本在锁定一个错误）、append-only 日志 5 处（WORKLOG 3、decisions 2）、本阶段新写的 `bugs/README.md` 1 处。
- 处置：(a) Phase 5 三份文档 + `README.md` + `bugs/README.md` 的指令名**更正**为 ``mcolid.ew` / `mrowid.ew``，数值与论证一字未动（每文件替换数程序断言）；三份 Phase 5 文档在 `records/phase5_files.sha256` 中，走 errata 机制（更新 `records/phase_files.errata.json` 的 `sha256_current` 与说明，历史清单不重写）；(b) `check_phase5_closeout.py` 的 2 条断言改为正确名称，并新增负向检查"任何 Phase 5 文档不得含 `mid.ew`"；(c) WORKLOG / decisions 旧行按 append-only **不回改**，以本条与 D-056 为准；(d) triage 文档 §5 登记 E-2。
- 自我更正：更正过程中我把 `docs/mutation_methodology.md` 的预期替换数写成 4（实为 3），被程序断言拦下后核对确认是我数错，不是文件有异常；另外定向搜索 `records/ docs/` 时漏掉了 `README.md`，由全仓扫描补上。
- 教训入档：(a) 指令名要逐字取自规范清单，不能在长流程中"顺手缩写"——一个不存在的名字可以在报告、方法论文档和复核脚本里同时存活而不被任何检查发现，因为检查是照着错误文本写的；(b) 复核脚本的断言若包含专有名词，应同时断言该名词存在于权威清单（指令 manifest）中。

### 2026-12-07 09:38 — Phase 6-6 主输出定稿与提交前核对
- `records/06_failure_triage.md` 定稿（§1 盘点 / §2 R7-001 的 10 步 / §3 观察项 / §4 历史 issue 引用 / §5 勘误 / §6 待决 / §7 结论），全部统计由程序从 manifest 读出后渲染。
- 定稿通读时的自我更正（均为我写下的措辞，核对后修正）：(a) OBS-1 把 "implementation-defined association tree" 归给"任务书 §6.100"——任务书 §6.100 只列指令名，该措辞出自 **Ztt §6.100 / §6.101 原文**（D-023 引用），已改归属；(b) OBS-3 把 "gem5 的 reduce / scatter 语义由 descriptor 字段决定" 写成"规范定义"——Phase 5 报告原文是"**架构观察，非符合性判定**"（证据：follow-up 11/11 输出等于 mutant 类型 oracle），Ztt §2.4 / §2.4.1 定义的是 descriptor 编码；观察与之一致但不构成规范要求，已按原文措辞降回；(c) E-2 一行句子拼接混乱，重写；(d) §7 "未修改任何历史文件"不准确——本阶段更正了 3 份 Phase 5 文档的指令名（经 errata 登记），改为如实列出改动过的既有文件与未触碰的范围；(e) `R7-001.md` 环境段两条重复，合并；补充说明 S 距 `auipc` 的两组数字（B 组 ELF 940 / 948，历史 Ruyi ELF 942 / 934）引用的是不同 ELF。
- 一次显示假象被断言拦下：`read` 工具把表格外的 `{i32, …}` 显示成双花括号，我误判为 f-string 转义残留；字节级检查证实文件里是单括号。断言（count == 1）在写入前失败，没有基于错误前提修改文件。顺手把该集合字面量改为可读形式。
- `records/phase_files.errata.json`：3 个 phase5 条目的 `sha256_current` 更新为更正后内容，`commits_note` 改为如实描述两次变更（close-out 提交 + Phase 6 提交），历史清单 `records/phase5_files.sha256` 未动；`check_phase_errata.py` rc=0（phase3 FAILED 2 / phase4 0 / phase5 3 = 注册集合）。
- 提交前保护性核对：旧项目 10525 文件 `sha256sum -c` rc=0；`records/environment_snapshot.sha256` rc=0；`git status` 显示被修改的 10 个已跟踪文件全部是文档 / 复核脚本 / 勘误注册表，**历史 run 目录、`data/`、`tests/` 零改动**；新增 `results/phase6_isolation/`（124 文件，1.2 MB）、`src/isolation/`、`bugs/R7-001.md`、`records/06_failure_triage.md`。
- `check_phase5_closeout.py`：38 项中 37 通过；唯一 FAIL 为"data/results/tests/src 下无未跟踪文件"，原因是本阶段新增的 `results/phase6_isolation/` 与 `src/isolation/`——该项描述 Phase 5 close-out 的已提交状态，提交后应恢复 38/38（提交后复核）。
- Phase 6 交付物齐备（任务书 ln 709–714）：`bugs/README.md`、`bugs/BUG_TEMPLATE.md`、`bugs/R7-001.md`、`records/06_failure_triage.md`。按 §8 在此停止，等待用户手工检查后再进入 Phase 7。

### 2026-12-07 09:41 — Phase 6 提交后复核（`aad7a7b3f`）与 close-out 检查脚本的一条 git 断言修正
- 提交后复核通过：errata 注册的 3 个 `sha256_current` == 已提交 blob（程序比对）；`mid.ew` 只剩于勘误文本 / append-only 日志 / 负向检查；`environment_snapshot.sha256` rc=0；旧项目 10525 文件 rc=0；无 `__pycache__`。
- `check_phase5_closeout.py` 提交后 38 项中 1 项 FAIL："相对 `2effc88f2`，`data/results/tests/src` 下唯一的已跟踪变化是新增的最终矩阵"。原因：Phase 6 提交把 `results/phase6_isolation/` 与 `src/isolation/` 变成了已跟踪的 `A`，而该断言把允许新增集合写死为 Phase 5 的 1 个文件。这是断言的允许列表过时，不是数据变化（列出条目全为 `A`，无 `M` / `D`）。
- 修正（不变量不放宽）：允许的新增 = Phase 5 最终矩阵 + Phase 6 隔离实验的两个路径前缀；**任何 `M` / `D` 以及前缀之外的 `A` 仍然 FAIL**。真实仓库 38/38。
- 负向对照（临时克隆，每次确认运行的是工作树脚本）：未提交的合法 JSONL 修改 → exit 1（4 FAIL，含新 git 断言与 working-tree 断言）；删除并提交 Phase 5 结果文件 → exit 1；修改并提交 Phase 5 数据文件 → exit 1；在 `results/` 下新增杂散目录并提交 → exit 1；无改动基线 → 38/38。
- 对照过程中两次无效的首次尝试，如实记录：(a) 第一轮克隆运行的是**已提交版本**的脚本（`edit` 未提交），其 FAIL 输出显示旧断言名，对新断言无证明力；(b) 我用"追加空行"制造数据修改，结果文件变成非法 JSONL，脚本在读数据阶段即 `JSONDecodeError` 崩溃（非零退出，未静默通过），但我的 `grep` 过滤漏掉了 traceback 首行，看起来像"没有 FAIL"。结论改为以有效 JSONL 的数值修改重做后才成立。另：`git diff <commit> -- path` **会**看到工作树的未提交修改（我一度推断反了，对照输出直接否定）。
- 教训入档：验证一条检查脚本断言时，必须先确认被测对象是**工作树版本**而不是已提交版本（一个被跟踪的脚本在克隆 + `reset --hard` 之后会悄悄变回旧版），并且要看完整输出而不是被 `grep` 过滤后的摘要。

### 2026-12-07 11:36 — 用户决定“都执行”后：R7-001 修复与重跑、4 个历史 issue 复现、OBS-1 处置（D-057；停在 Phase 6 等待人工检查）

用户对 `records/06_failure_triage.md` §6 的三项待决答复“都执行”。范围解读见 D-057；本节只记过程、数字与自我更正。

**第 1 项 R7-001（状态 CONFIRMED → FIXED → VERIFIED）**
- 修复：`src/runner/run_phase2.py` 的 `buddy-llc` 加 `--code-model=medium`；新参数 `--buddy-code-model`（默认 `medium`，`default` = 历史行为）；run_id 前缀 `r7-p2-cm-{medium,default}-`。写入前重读 runner 注释，拦下两条**无证据的断言**并删除 / 收窄：“default (O2)”（无证据表明 llc 的默认 -O）与“所有越界移位常量都会进常量池”（收窄为“在 R7-001 的 3 例上观察到；哪些常量需要池由 llc 决定”）。
- R7-EXP-002（1258 例仅编译扫描，无链接无 gem5）：default 模式 1258/1258 `buddy.o` == 历史；medium 模式 1255 例逐字节不变、3 例改变；3 例 == 历史链接失败集。独立校验 `verify_exp_002.py` 16/16（自行重哈希历史 `buddy.o`）。**两次无效执行如实保留**：`void_run1_thread_race/`（线程池里猴子补丁模块全局 → 竞态）、`void_run2_truncated_record/`（被拦截命令只存前 300 字符，判定函数却在尾部找 `check.c`）。第三次执行数据有效但脚本 rc=1、`summary.json` 两条 safety 字段误设——**以 `verification.json` 为准**。
- 3 例重跑 `results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/`：3/3 链接 rc 0、`gem5_backend=Buddy-LLVM`、DUT 命中 1、PC == 静态、无 trap、所有权 OK。独立 Oracle **3/3 PASS**（未改动的 `compare_oracle.py`；manifest 执行字段取自**新** `result.json`——否则后端会被误标为 Ruyi，这是我事先识别并在证据里核对过的陷阱）。函数级 vs Ruyi **IDENTICAL 3/3**。唯一变量核验通过（`buddy.ll` / `ruyi.o` / `ruyi.s` / 胶水 / gem5 / 链接参数均与历史逐字节相同）。
- 证据汇总 `R7-001_fix_evidence.json` 由程序生成。第一版 `func_verdict` 全是 `null`——我猜了 `backend_compare.json` 的结构（以为是含 `case_id` 的列表，实际是 `entries` 列表）；读结构后修正并断言非空。**证据文件里不能留 `null`**。
- 历史 run 未改动（`git status` 0 行）。Phase 7 表述：历史 **1255 IDENTICAL + 3 DIFF_FUNC**；重跑 3 例 **IDENTICAL + Buddy 上 gem5 + Oracle PASS**。

**第 2 项 4 个历史 Buddy-MLIR issue（→ R7-003…006，CONFIRMED，编译期）**
- `repro_buddy_mlir_issues.py`：复制 7 个输入（源 / 副本 sha256 相同，12 个旧项目文件对 `old_project_full.sha256` 核对 rc=0），按 issue 原文命令执行，预测先登记。H-01 另构造 4×4 对照（否则 rc=139 无判别力）。
- 范围决定：**只复现编译期**；issue 03 / 04 的运行时声称（gem5 上无信号 / `amestatus`）**未验证**，条目中如实标注——不越出用户许可的 gem5 范围。
- 第一次执行：脚本按设计**停下并报告不一致**（用户第 8 条要求的行为）。逐项分析后确认三项“不一致”**全部是我预测登记的表示缺陷，不是行为差异**：Python `rc=-11/-6` vs shell `139/134`；asm 是 `msettyp<TAB>m0, zero` 而我匹配空格。**没有改数据迎合预测**——第一次记录整体保留为 `void_run1_prediction_notation/`，修正比较方式后第二次独立执行为有效验证：6/6 成立，两次观察一致。
- 结果：H-01 `buddy-translate` **139**（SIGSEGV，无输出），4×4 对照 0/0；H-02 `buddy-llc` **134**（SIGABRT，`ZTT matrix shape does not match the selected xame profile`），翻译出的 `.ll` 与附件逐字节相同；H-03 / H-04 全链 rc 0、stderr 为空，asm 与 issue 描述一致。
- 条目由 `render_buddy_issue_entries.py` 从 `reproduction.json` 渲染（不手敲数字 / 哈希），校验：引用的 sha256 全部真实存在、退出码表与日志一致、工作目录存在、8 个模板小节齐全。渲染过程中拦下并修正了我自己写的 **3 处未核实断言**：(a) “语料元素 dtype 为 i32/u32/f32/f16/bf16”——程序统计发现还有 i16 / i8（索引矩阵），且 u32 用例的 MLIR 类型其实是 `i32` + descriptor `0x20`，改为按统计事实表述；(b) “所有探针以非零 `msettyp` 开始（生成器保证）”——“生成器保证”是我推断的，改为程序统计（1258/1258 含 `msettyp`，零 descriptor 0 例）；(c) “`msettyp` 的 descriptor 就是用户常量”——补了 asm 证据（`lui a1, 262144; addi a1, a1, 32` = `0x40000020`）。另修正：`work/H-03/` 应为 `work/H-03a/`、`H-03b/`；“6 条预测全部成立”应为本条预测成立。
- §18 分类是我的初始判断，与草案在 H-01 / H-02 上不同（按实际失败点归类），已在 D-057 与 triage §8.2 注明**请用户复核**。

**第 3 项 OBS-1（→ R7-002，INVALIDATED，非缺陷）**
- 证据重新用程序核实（不凭记忆）：120 例 `FP_ASSOC_SET` 中 29 例含非平凡行，共 70 行（bf16 27 / f16 34 / f32 9），左深树 70/70 吻合、0 反例、8 行唯一吻合（3 / 3 / 2）。找到并引用 §6.100 原文："implementation-defined association tree"；后半句对非 FP 目的要求顺序求和——整数加法满足结合律，该要求对本观察无判别力。
- 写了“本阶段重跑核对”后发现自己**并没有**重跑，只读了输出 JSON → 实际重跑 `analyze_assoc_tree.py`：数字一致，`data/assoc_tree_observation.phase4.json` 字节不变（`git status data/` 0 行）。陈述此后才有据。
- 状态词汇：模板状态机没有 “NOT_A_BUG”；未私自发明新状态，采用 `INVALIDATED` 并在条目内明确定义（见 D-057 替代解释 A / B）。列为待用户复核项。

**close-out 检查脚本（`scripts/check_phase5_closeout.py`）**
- 预检如预期：35/38，仅 3 条 git 断言因本次合法改动 FAIL。
- 扩展（不变量不放宽）：允许的 `M` 仅 `src/runner/run_phase2.py`；新增一条断言把该文件**钉到已审查的 git blob id**；允许新增前缀加 `results/phase6_repro/`、`results/phase2_runs/r7-p2-cm-medium-`。断言措辞同步改写以反映新不变量。
- 第一版“每条删除行都被改写后出现在新增行里”的 token 子集判定把 7 行合法改写误判为“未交代”——我逐行核对 diff 确认 9 条删除行全部对应 R7-001 修复，**问题在我的判定方式不在 diff**；判定方式换成 blob id 钉住（内容寻址，提交前后一致，比机械“语义等价”判断更诚实）。pin 常量是手敲进脚本的——按“禁止手打哈希”规则用程序核对：第一次核对脚本自己取错了字段（`git ls-files -s` 的 `[0]` 是 mode 不是对象 ID）而报 MISMATCH，修正核对脚本后 pinned == staged == 工作树。
- 负向对照（临时克隆）**第一轮无效**，如实记录：NEG 1 后的 `git checkout 61ff420b6 -- .` 把被跟踪的检查脚本悄悄回退成旧版，NEG 2–5 跑的是旧脚本；NEG 5 的 `git rm` 因 `results/phase5_runs` 不存在（Phase 5 结果在 `results/mutation/`）而失败并被 `2>/dev/null` 吞掉，“删除”场景根本未发生，我却把 FAIL=2 读成“删除被拒”。发现线索是 FAIL 输出里出现**旧断言名**。这正是 Phase 6 提交后复核记下的同一条教训的**再犯**。第二轮每次运行前用 `cmp` 程序确认被测脚本为工作树版本：正对照 39/39；6 个负向场景（已提交数据修改 / runner 多改一行 / 第二个 M / 带历史 run_id 前缀的杂散目录 / 删除已提交结果 / 工作树覆盖结果）**全部被拒**。
- 真实仓库 39/39；`check_phase_errata.py` 3 个清单均与注册一致；`.gitignore` 已排除 m5out / `.o` / `.elf` / 完整 `.dis`（入库最大文件为 3.3 MB 的 `sweep.jsonl` 原始证据）。

**教训入档（本节新增）**
1. 证据文件 / 条目里出现 `null` 或“全部成立”这类占位，说明我在猜结构或猜结论——必须读真实结构、用程序计数。
2. 自己写的每一条“语料如何如何”的断言都要用程序对 1258 例统计核实；统计出来的结果可能比记忆更细（i16 / i8、u32 用 `i32` 类型）。
3. 实验脚本的预测必须用它**实际用来比较的表示**来登记（退出码：Python 原值 vs shell 约定；文本：原始 vs 规范化）；不一致时先逐项判断是“行为差异”还是“表示差异”，原始记录不动。
4. 写下“已核对”之前确认真的执行了那次核对。
5. 临时克隆里做对照，**每次运行前**都要确认被测脚本是工作树版本（`cmp`），负向场景要先确认“破坏确实发生”（删除的文件要真的存在），`2>/dev/null` 会吞掉“破坏未发生”的证据。

**停点**：三项执行完毕，证据归档，待提交（见下一节提交后复核）。按任务书 §8 **停在 Phase 6，等待用户人工检查后再进入 Phase 7**。待用户复核：R7-003 / R7-004 的 §18 分类；R7-002 的状态词汇；4 个上游 issue 是否提交 GitHub（由管理员在另一台机器决定）。

### 2026-12-07 11:39 — “都执行”后续提交后复核（`b697d2e0b`）

- 提交 `b697d2e0b`：145 个新增文件（8.6 MB，最大为 3.3 MB 的 `sweep.jsonl` 原始证据；`.gitignore` 已排除 m5out / `.o` / `.elf` / 完整 `.dis`）+ 7 个修改文件。append-only 证明：WORKLOG `-0 / +32`、decisions `-0 / +14`、triage `-0 / +47`（历史行零删除；R7-001 改 1 行状态、README 改 3 行索引 / 状态段，均经审阅）。提交后工作树干净。
- 在**已提交状态**重跑：`check_phase5_closeout.py` **39/39**（4 条 git 断言逐条 PASS；HEAD 中 `run_phase2.py` 的 blob == pin `87d59db7ae1e0adac71ac80d8bbc8388f1b413f3`）；`check_phase_errata.py` 三个清单均与注册一致（phase3 FAILED=2、phase4 0、phase5 3）；旧项目 10525 / 环境 15 哈希 rc=0；历史 run `r7-p2-20261207T032243Z`、`data/`、`tests/` 零改动；无 `__pycache__` 残留。
- 本节本身是一次仅含 WORKLOG 追加的小提交（append-only）。
- **停点不变**：按任务书 §8 停在 Phase 6，等待用户人工检查后再进入 Phase 7。

## 2026-12-08 — Phase 7：统计、复核与报告（只从已有数据计算；无 gem5；历史文件零改动）

### Phase 7-0 口径与数据源（D-058）
- 一切数字从原始 manifest / run_meta / result.json 程序计算：`src/reporting/build_final_stats.py` → `data/final_stats.json`，内置 **48 条跨来源核对全部通过**（不一致即非零退出）。本阶段被核对拦下并改正的事实错误 1 处（把重跑的 runner 状态当 Oracle 状态，见 D-059 (d)）；被 `check_final_report.py` 拦下的硬写数字若干处，均改为数据驱动。
- 报告 `src/reporting/render_final_report.py` → `records/phase_reports/07_phase_report.md` + `.en.md`（同一 JSON 渲染，**各 585 行**，§0–§12）。`scripts/check_final_report.py`：中英文数字多重集相等、数字可追溯 → **ALL OK**；`--selftest` 7/7 对照检出。曾被它拦下的中英差异 1 处（“第 1–14 条”的范围连字符在英文中被排除），两边改为“1 到 14 / 1 to 14”。

### Phase 7-1 §19 交付物（14 个路径；此前全部缺失，D-058 盘点）
- `src/reporting/build_deliverables.py` 程序导出 13 个文件：`docs/{backend_architecture,ruyi_xame_environment,dual_backend_methodology,backend_comparison_results,gem5_end_to_end}.md`、`data/{backend_compatibility_matrix.csv,backend_run_manifest.jsonl}`、`scripts/{run_dual_backend,run_ruyi_gem5,compare_backend_objects,verify_ownership}.sh`、`records/{07_ruyi_backend_integration,08_dual_backend_regression}.md`；`results/backend_compare/`、`results/ruyi_gem5/` 两个目录已存在。全部内容来自 run_meta / manifest / stats，无手敲数字；每个文件非空否则非零退出。
- 4 个 `.sh` 为现有 Python 流程的薄封装（路径显式环境变量、唯一输出目录、环境快照 + 输入输出 hash + 日志、失败阶段非零、不吞 stderr）。**Phase 7 不运行其中 3 个**（会重跑测试）；`verify_ownership.sh` 只读，实跑一次 3580/3580 OK、同目录二次写入被拒 rc=2。
- 本阶段自身错误（已修）：生成器中凭记忆假定的字段名（`ruyi_ir` / `max_cases_per_ll` / `phase4_distinct`）与真实键不符 → 改为运行前先 `print` 真实键再写；两处列表嵌套括号层级错误。

### Phase 7-2 §12 / §22 完成标准逐项核对
- `scripts/check_completion.py` → `records/phase_reports/07_completion_checklist.md`：**MET 8 / PARTIAL 14 / NOT_MET 0**（22 条）。每条 PARTIAL 都带限制文本并与报告 §12 对应。负对照 387/388 witness → NOT_MET rc=1。
- 初版含 `or True`、`if False else` 永真检查，运行前自查发现并全部改真；4 处因字段 / 路径假设错误报的 NOT_MET 逐一核实为脚本错而非数据错（`witnesses` 是字典；后端 verdict 覆盖两个 run 共 3580；Phase 0/1 报告在 `records/` 根目录）。

### Phase 7-3 close-out 检查器（`scripts/check_phase5_closeout.py`）
- `ALLOWED_ADDED` 显式加 Phase 7 四个前缀；匹配器由 `startswith` 收紧为“目录前缀 / run_id 前缀 / 精确相等”并内联自检——负对照发现原实现对 `.bak` / `.jsonx` 近似名放行（Phase 7 之前即存在的漏洞）；新增 4 个包装器的 `bash -n` / 无参拒绝 / 无 `|| true` `2>/dev/null` / 可执行位检查（先误报注释里的字面串，改为只看非注释行；三个负对照各被抓）。当前 **41/41，rc=0**。

### 本阶段新增 / 修改文件
- 新增：`src/reporting/{build_final_stats,render_final_report,build_deliverables}.py`、`data/final_stats.json`、`data/backend_compatibility_matrix.csv`、`data/backend_run_manifest.jsonl`、`docs/` 5 份、`scripts/{check_final_report,check_completion}.py`、`scripts/` 4 个 `.sh`、`records/07_ruyi_backend_integration.md`、`records/08_dual_backend_regression.md`、`records/phase_reports/07_phase_report.md`、`07_phase_report.en.md`、`07_completion_checklist.md`。
- 修改：`scripts/check_phase5_closeout.py`（允许列表 + 匹配器 + 包装器检查）、`records/decisions.md`（追加 D-059）、`records/WORKLOG.md`（本条）。
- **历史文件：零改动**。dtype 矩阵、各阶段 manifest、`results/` 下已提交 run、Phase 0–6 报告均未触碰。

### 测试数量与状态（本阶段未新增测试运行；以下为对已有结果的统计口径）
- 用例 3580（Phase 2 1258 + Phase 4 2322），Oracle PASS 3580；20 指令全部有设计 / 执行 / PASS；coverpoint 87/87。变异：模型层 388/388 KILLED（分母 388，score 1.0）；MLIR M-DTYPE-01 KILLED 56 / EQUIVALENT 60（分母 56，score 1.0）；M-DTYPE-02 UNRESOLVED。双后端函数级 IDENTICAL 3577 / DIFF_FUNC 3（覆盖 232 份不同 `.ll`）。
- 失败 / inconclusive：Oracle FAIL 0；R7-001 VERIFIED（历史 3 例 DIFF_FUNC 不改写，修复后重跑另存新目录）；R7-002 INVALIDATED；R7-003…006 CONFIRMED（仅编译期）。待复核 3 项（Phase 6 停点）继续开放。

### 旧文件哈希复核 / 提交前核对
- 提交前执行：旧项目 10525 文件 `sha256sum -c`、环境 15 哈希、`check_phase_errata.py`、`check_phase5_closeout.py`、`__pycache__` 清理；结果见下一节提交后复核。

### 2026-12-08 — Phase 7 提交 `9f500fd3b` 后复核，及一次有据修订（核对 48 → 49）
- 提交后对**已提交状态**复核：`check_phase5_closeout.py` 41/41 rc=0；`check_phase_errata.py` 一致；`check_completion.py` 可复现（MET 8 / PARTIAL 14 / NOT_MET 0）；`check_final_report.py` ALL OK + selftest 7/7；4 个包装器以 `100755` 入库；工作树干净、无 `__pycache__`。旧项目 10525 哈希 rc=0（提交前执行）、环境 15 哈希 rc=0。
- 通读报告 §0 / §12 时核实一个表面巧合：§0 的“3,577 IDENTICAL”与 §12 的“Buddy ELF 运行 3,577 例”是**两个不同的量、同一个原因**——3 个 DIFF_FUNC 例正是 Buddy 对象链接失败、改用 Ruyi 链接 ELF 运行的 3 例。此前这个关系只靠读者推断。新增一条跨来源核对（Ruyi ELF 运行集 == R7-001 subjects == DIFF_FUNC 三例；Buddy 运行数 == IDENTICAL 数 == N − |Ruyi 集|），**49/49**。报告中的核对数由占位符渲染，自动变为 49。
- **被自己的不变量拦下一次（预期行为，记录在此）**：重新生成后 `check_phase5_closeout.py` 报 1 FAIL——“data/ 下已提交文件被修改”（`final_stats.json`、`build_final_stats.py`）。这是“`data/` 零修改”不变量在正确工作，**不放宽**（不把 Phase 7 生成物加进 `ALLOWED_MODIFIED`——`final_stats.json` 恰是最不该可随意改的文件）。处理方式：本次修订作为独立、有据的提交入库；提交后不变量恢复绿。此后任何对 Phase 7 生成物的再生成都按同样方式处理。
- 渲染器的行数标签此前数的是列表元素（563）而非文件行数（585），已改为数真实行数；不影响文件内容。
- 提交前 / 后核对结果见下一节。

### 2026-12-08 — Phase 0–7 复查修订（D-060）

- 补充逐阶段勘误和证据边界，见 `records/phase_reports/07_post_review.md`。修复历史首次链接失败漏计、四档函数比较漏分、历史轮与合计混用、浮点特殊值标签的误读，以及 Buddy 版本与复现范围表述。
- §19 导出保留逐例工具配置、哈希和修复后独立比较；dtype 交付矩阵提供可加总列。新包装器不用历史 runner 去写已有结果目录。隔离测试覆盖归档对象只读比较、显式路径、真实链接参数结构、非零退出和 stderr、输出目录保护、ownership 缺失记录以及哈希。
- 中文与英文报告由同一份统计重新生成；报表检查增加差异档和逐次链接失败两组反向对照。原始输入、各阶段运行与历史哈希清单均保留；无实际编译器、链接器或 gem5 重跑。
