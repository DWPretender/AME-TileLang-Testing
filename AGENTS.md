# AGENTS.md — 给在本工作区工作的自动化代理

## 边界

- 本仓库是**新**工作区。历史项目 `/home/dw/AME_Dialect_testing` 及工具链目录
  （`/home/dw/AME_Dialect_env/*`、`/home/dw/AME_gem5-ztt`）**只读**：不写入、不改名、不删除、不 `git` 操作。
- 不安装、不升级、不重编译工具链；不改 `PATH`/环境变量；不使用 `sudo`。
- `baseline_snapshot/` 是只读冻结快照。需要修改旧脚本时：复制到 `scripts/`，改副本，在 `records/decisions.md`
  登记 parent 文件（路径 + sha256）与变更原因，并保留 diff。
- 不运行任何会把输出写到旧项目或 `/tmp` 下已有历史目录的命令。历史 REPORT_DIR 若位于 `/tmp/opencode/`
  （见 `records/00_baseline_inventory.md` G4），只能**读取/复制**，不能在那里重跑。

## 流程

1. 严格按任务书 Phase 顺序：0 → 1 → 2 → 3 → 4 → 5 → 6 → 7。每个 Phase 结束写 `records/NN_phase_report.md`，
   更新 `records/WORKLOG.md`（追加，不改旧条目），做旧项目哈希复核，**停止并等待人工确认**。
2. 规范未明确的事项（dtype 支持、重复 scatter 索引、浮点舍入、NaN、越界索引、溢出）→ 先写 `records/decisions.md`，
   不静默假设。
3. 新脚本：工具路径、输出目录由参数/环境变量显式传入；每次运行唯一 `run_id`（如 `r7-xxx-20261205T083000`），
   不复用结果目录；失败返回非零；不用 `|| true`；不把 `UNSUPPORTED/NOT_RUN/INCONCLUSIVE` 写成 PASS。
4. 双后端比较必须消费**同一份** `.ll`，并记录输入 sha256、两侧工具 sha256、参数、`.o` sha256；否则标 `INVALID_COMPARISON_SETUP`。
5. 引用对比器结论前，先做对比器自测（改操作数 / 删指令 / 只改机器码 / 调顺序）并留存文件。

## 工具路径（以 `records/environment_snapshot.json` 为准）

- Buddy：`/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/{buddy-opt,buddy-translate,buddy-llc}`
- 新 Ruyi：`/home/dw/AME_Dialect_env/ruyi-xame/build/bin/{clang,ld.lld,llvm-objdump,llvm-mc}`
- 旧 Ruyi：`/home/dw/AME_gem5-ztt/toolchain/install/bin/clang`
- gem5：`/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` + `/home/dw/AME_gem5-ztt/example/ame_config.py`
- 哈希：`records/environment_snapshot.sha256`；使用前先 `sha256sum -c` 该文件，不符则停止。

## 记录用词

`PASS/FAIL/INCONCLUSIVE`、`KILLED/SURVIVED/STILLBORN/EQUIVALENT/UNRESOLVED/INVALID_INPUT/BASELINE_FAIL`、
`IDENTICAL/SAME_INSNS_DIFF_WORDS/SAME_LENGTH_DIFFERENT/DIFFERENT_LENGTH`、`EVIDENCE_MISSING`。

## 已确认事项（用户，2026-12-05）

- 任务书只按 v1.1 执行（D-018）。
- 正式 Ruyi 基线 = 新 Ruyi XAME @ 542365c9（`OFFICIAL_BASELINE_CONFIRMED`，D-020）；旧 Ruyi 保留用于历史对照。
- GitHub 远程由用户在另一台电脑处理；本机只做本地提交（D-019）。
