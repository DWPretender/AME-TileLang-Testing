# bugs/

每个 Bug 一个目录：`bugs/BNNN_<short-slug>/`，内含 `BUG.md`（按 `BUG_TEMPLATE.md`）及最小复现产物
（MLIR/`.ll`/`.S`、命令、日志、hash）。不得放入 ELF/`.o`/工具链二进制（只记 hash 与归档位置）。

规则（任务书 §0、§4 Phase 6、§18 Phase 6）：

- 一个 Bug 一个最小复现；先最小化，再归档；复现失败则标 `NOT_REPRODUCIBLE`，不得写成已确认。
- 根因分类必须从证据出发：`DIALECT_VERIFIER` / `LOWERING` / `LLVM_IR` / `BUDDY_BACKEND` / `RUYI_BACKEND` /
  `ASSEMBLER` / `GEM5_MODEL` / `ORACLE` / `TEST_HARNESS` / `UNKNOWN`（允许在证据不足时写 `UNKNOWN`）。
- **后端机器码差异 ≠ 语义 Bug**；gem5 通过 ≠ 覆盖充分。两类证据分开写。
- 不自动向 GitHub 提交 issue；issue 草稿放 `bugs/BNNN_*/issue_draft.md`，由管理员决定是否提交。
- 历史上已归档的 4 个 Buddy-MLIR 负向探针问题在旧项目 `issues/buddy-mlir/`（未提交），本目录不重复复制，
  需要时在 Phase 6 以引用方式登记。

状态：Phase 0 结束时 **0 个新 Bug**。
