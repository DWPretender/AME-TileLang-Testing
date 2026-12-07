# Phase 2 阶段报告 — 指令专属测试设计与覆盖点（含双后端 + gem5 证据采集）

日期：2026-12-07（UTC）。工作区：`/home/dw/AME_Dialect_verification_v2`（git `main`，本地提交，无远程——D-019）。
任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` §4.2（ln 330–467）、§5（742–820）、§6.3（855–868）、§16.2/§17/§18。
配套记录：`records/02_test_design.md`（设计细节、已知缺口）、`docs/test_strategy.md`（逐指令 plan）、`records/decisions.md` D-029…D-041、`records/WORKLOG.md`。

## 1. 完成事项

| # | 项 | 结果 |
|---|---|---|
| 1 | 20 条指令逐条 test plan（6 个族 builder，87 个 coverpoint） | `src/generators/case_builders.py`、`design_base.py`；`selfcheck_design.py` PASS |
| 2 | 用例规格 → 可执行探针（MLIR + check.c + inputs.json） | `src/generators/gen_cases.py`；1258 例 / 5033 文件，`tests/phase2/cases/{gather_id_shift,zip_unzip,reduction,scatter}/` |
| 3 | 双后端编译 + 链接 + gem5(Exec 轨迹) 并行 harness | `src/runner/run_phase2.py`；每例 `result.json`（§16.2/§17/§18 全字段）+ `run_meta.json` |
| 4 | 正式运行 run_id `r7-p2-20261207T032243Z` | 1258/1258 执行；`COMPILED_RUN` 1238 · `UN_OBSERVED` 20；0 失败；114.4 s |
| 5 | 双后端机器码对比（段级 + 新增函数级） | `scripts/compare_backends.py`；函数级 `IDENTICAL` 1255 · `DIFF_FUNC` 3（D-039） |
| 6 | `data/coverage_matrix.csv` / `.md` | 87/87 COVERED，0 PARTIAL，0 NOT_COVERED |
| 7 | `data/test_case_manifest.jsonl` | 1258 行 × 70 键（§4 16 字段 + §18 18 字段 + 执行证据） |
| 8 | `docs/test_strategy.md`、`records/02_test_design.md` | 已写；文档内每个数字均从数据文件导出核对 |
| 9 | 决策 D-029…D-041、WORKLOG 31 条 | append-only |
| 10 | 旧项目 / 工具链哈希复核 | 见 §6 |

## 2. 核心结论

1. **20 条指令在 Dialect→Buddy-llc→旧 Ruyi 汇编 与 Dialect→新 Ruyi IR→asm 两条路线上全部走通**（1258 × 2 后端 rc=0）；两 `.o` 的**函数级机器码 1255/1258 逐字节相同**，3 例各差 1 条常量池寻址指令（Buddy `lui %hi` vs Ruyi `auipc %pcrel_hi`，D-037）。
2. **1258/1258 在 gem5 上执行**：DUT 在 Exec 轨迹中恰好出现 1 次、PC 与静态反汇编一致、无 trap、profile `N=4 UDS=32 owner=0 MS=1`、ownership 流程正确、输入回读完整。
3. **20 个负向用例全部观察到 `amestatus == 0x1`（恰 bit0 UN）且 md 未写**——这是**观察**，不是 oracle PASS。
4. **没有任何用例被判定 PASS**：Phase 2 不建 oracle，全部 §6 `status = INCONCLUSIVE`（D-035/D-040）。编译与运行成功 ≠ 运行正确。
5. 发现并登记两项**后端/工具链事实**（非规范问题，未改历史管线）：
   - Buddy-llc 默认 small code model 对 64 位常量池用绝对寻址，在历史 `link.ld` 布局下 3 例 `R_RISCV_HI20 out of range`（D-037）；runner 回退为 Ruyi 对象链接并如实记 `gem5_backend=Ruyi-LLVM`。
   - Buddy-llc 函数对齐 4 字节（插 2 字节 `nop`），Ruyi 2 字节 → 多函数对象段级 `DIFF_SIZE`；函数级对比层解决（D-039）。

## 3. 未完成事项 / 证据缺口

见 `records/02_test_design.md` §5（8 项）。要点：

- `ms1 == ms2` zip/unzip Illegal Instruction 不可经 Dialect 构造（D-032）→ 无 e2e 证据。
- trap / early-exit 的 ownership 释放未测（历史 `trap.S` 不释放）→ §17 **pending**。
- 3 例 `gem5_backend=Ruyi-LLVM`：Buddy ELF 未在 gem5 运行，不得声称 Buddy 路径已运行验证。
- 随机 seed 跨族重合 6 处；`inputs.json` 不自含 seed（均不影响可复现性，本轮不改）。
- packed dtype 负向（shift/zip/reduce）沿用 Phase 1 的 30 个 UN 探针（D-034）。

## 4. 新增/修改文件（全部在新工作区；旧项目 0 修改）

| 类型 | 文件 | 提交 |
|---|---|---|
| 生成器（新） | `src/generators/{design_base,case_builders,selfcheck_design,gen_cases}.py` | `0aa6ebb7` |
| 运行器（新） | `src/runner/run_phase2.py` | `0aa6ebb7` |
| 脚本 | `scripts/compare_backends.py`（改：函数级层）、`scripts/build_phase2_data.py`（新） | `0aa6ebb7` |
| 用例（新） | `tests/phase2/cases/**`（5033）+ `case_index.json` | `0aa6ebb7` |
| 数据（新） | `data/coverage_matrix.{csv,md}`、`data/test_case_manifest.jsonl` | `0aa6ebb7` |
| 文档（新/改） | `docs/test_strategy.md`、`records/02_test_design.md`、`docs/instruction_semantics.md` §1.5 | `0aa6ebb7` |
| 记录（改） | `records/decisions.md`（D-029…D-041）、`records/WORKLOG.md` | `0aa6ebb7`、`df501080` |
| 结果（新） | `results/phase2_runs/r7-p2-20261207T032243Z/`（27684 文件入库；`.o`/`.elf`/`m5out/`/完整 `.dis` hash-only） | `0aa6ebb7` |
| 配置（改） | `.gitignore` | `0aa6ebb7` |
| 修复 | 260 个 Phase 1 `*.words` 恢复（过程差错，见 §5） | `dcd9172b` |

## 5. 测试数量及状态

| 维度 | 数量 / 状态 |
|---|---|
| 用例 | **1258**（directed 1120 · random 138） |
| 合法性 | LEGAL 1238 · ILLEGAL 20 |
| 族 | gather 112 · id 6 · shift 90 · zip 116 · reduce 558 · scatter 376 |
| 每指令 | gather 56/56 · id 3/3 · shift 45/45 · zip 29 ×4 · reduce add 99 ×2、max 90 ×2、min 90 ×2 · scatter 94 ×4 |
| dtype | i32/u32/f32 全指令；f16/bf16 仅 reduce（SPEC_SUPPORTED，D-021） |
| coverpoint | 87/87 COVERED |
| §6 `status` | **INCONCLUSIVE 1258**；PASS 0；FAIL 0；UNSUPPORTED 0；NOT_RUN 0 |
| Phase 2 执行状态 | `COMPILED_RUN` 1238 · `UN_OBSERVED` 20 · COMPILE/LINK/RUN FAIL 0 |
| `gem5_backend` | Buddy-LLVM 1255 · Ruyi-LLVM 3 |
| 双后端 | 函数级 IDENTICAL 1255 · DIFF_FUNC 3 |
| 失败与 inconclusive | 失败 0；inconclusive 1258（全部，因无 oracle——这是设计使然而非故障） |

**失败与 inconclusive 说明**：1258 例 `INCONCLUSIVE` 是 Phase 2 的**预期终态**，不是环境故障；Phase 3 oracle 建成后回写。

**过程差错（如实登记）**：
1. 首版 harness 参数顺序错位（D-038），靠抽样解码发现，已修。
2. shift `INT64_MIN` 用例 coverpoint 误标（D-041），实现正确。
3. 回归检查改写了 260 个 Phase 1 `*.words`，已恢复并登记规则（WORKLOG 2026-12-07 条目，提交 `dcd9172b`）。

## 6. 对旧文件的哈希复核

- `cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` → **rc=0，10525/10525**（Phase 2 结束时）。
- `sha256sum -c records/environment_snapshot.sha256 --quiet` → **rc=0**（工具链/gem5/runtime glue 未变）。
- Phase 1 证据：`git diff bff2e4c -- results/phase1_dtype_probe` → 0 字节。

## 7. Git

| 提交 | 内容 |
|---|---|
| `0aa6ebb7` | Phase 2 主体（生成器、运行器、1258 例、运行证据、数据、文档、决策） |
| `dcd9172b` | 恢复 260 个 Phase 1 `*.words` |
| `df501080` | WORKLOG 登记过程差错 |
| （本次） | 本报告 + README 进度 |

无远程；用户将通过另一台机器上传（D-019）。

## 8. 待用户知悉 / 确认事项

1. **D-037 Buddy-llc code model 发现**：是否在 `bugs/` 立项？（我的建议：立项为 toolchain finding，不改历史管线。）
2. **D-032 `ms1 == ms2` 缺口**：需要手写编码或 gem5 单元级测试才能覆盖，与"不手写机器码"规则冲突——请指示是否授权例外，或接受 `NOT_VERIFIED`。
3. **trap 路径 ownership**：历史 `trap.S` 不释放 owner。Phase 4 压力测试若触发 trap 会跨运行残留 owner——是否允许在新工作区添加一个释放型 trap handler（不改历史文件）？
4. **seed 重合 / inputs.json 不含 seed**：是否在 Phase 3 重新生成用例（会使本次运行证据成为"旧版"），或沿用本轮。
5. `results/phase2_runs/` 入库 27684 文件（~37 MB）——如认为过重，可只保留 manifest+hash 并把运行目录归档到仓库外（任务书 §5 允许"按策略忽略但保留 hash 与归档位置"）。

## 9. 下一阶段进入条件（Phase 3）

1. 用户确认本报告并对 §8 给出指示。
2. 独立参考模型（不依赖 Dialect 产物）：20 条指令的规范 Operation、RNE、canonical NaN、-0/+0、packed 解码、"No semantic-zero term"。
3. `FP_ASSOC_SET` oracle（5 棵结合树，每棵逐步舍入）。
4. 比较 harness + 回写 manifest `status`；`compare_backends.py` 对已提交目录只读。
5. Gate：Phase 2 无 PASS，Phase 3 不得跳过 oracle 直接扩大用例。

**Phase 2 到此停止，等待用户确认后进入 Phase 3。**
