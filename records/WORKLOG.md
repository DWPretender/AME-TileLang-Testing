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
