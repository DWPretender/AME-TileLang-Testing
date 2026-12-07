# 06 — Phase 6 失败隔离、最小化与 Bug 归档（Failure Triage）

- 工作区：`/home/dw/AME_Dialect_verification_v2`（隔离副本；旧项目 `/home/dw/AME_Dialect_testing` 只读）
- 阶段开始时 HEAD：`ba5c58089`；任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` Phase 6（ln 675–714）、§18 Phase 6 补充（ln 1337–1353）、§8 停止条件
- 决策：D-055（D-037 根因勘误 + R7-001 归档分类）、D-056（勘误 E-2：`mid.ew` → `mcolid.ew` / `mrowid.ew`）；实验：R7-EXP-001；Bug 条目：`bugs/R7-001.md`

## 1. 处理对象全量盘点（从 manifest 程序计数，不凭记忆）

| 阶段 | 对象 | 计数 | 来源 |
|---|---|---|---|
| Phase 2 | 用例总数 | 1258 | `data/test_case_manifest.jsonl` |
| Phase 2 | `status` | {'INCONCLUSIVE': 1258} | 同上 |
| Phase 2 | `phase2_status` | {'COMPILED_RUN': 1238, 'UN_OBSERVED': 20} | 同上 |
| Phase 2 | Buddy / Ruyi 编译 | OK 1258 / OK 1258 | 同上 |
| Phase 2 | **Buddy 对象链接** | OK 1255 / **FAIL 3** | 同上 |
| Phase 2 | Ruyi 对象链接 | OK 3；未运行（Buddy ELF 已执行）1255 | 同上 |
| Phase 2 | 函数级机器码 | IDENTICAL 1255 / **DIFF_FUNC 3** | `backend_compare_func_verdict` |
| Phase 2 | 段级机器码 | {'DIFF_SIZE': 1258} | `backend_compare_verdict`（D-039：函数间对齐填充差异，非内容差异） |
| Phase 2 | gem5 实际执行的后端 | {'Buddy-LLVM': 1255, 'Ruyi-LLVM': 3} | `gem5_backend` |
| Phase 3 | Oracle | {'PASS': 1258}（1258 例） | `data/test_case_manifest.phase3.jsonl` |
| Phase 3 | 比较方法 | {'EXACT_BITWISE': 668, 'EXACT_BITWISE+FP_SPECIAL': 432, 'AMESTATUS_ONLY': 20, 'FP_ASSOC_SET': 138} | 同上 |
| Phase 4 | 压力用例 Oracle | {'PASS': 2322}（2322 例） | `data/stress_case_manifest.phase4.jsonl` |
| Phase 5 | 操作符变异 | {'KILLED': 388}（388） | `data/mutant_manifest.jsonl` |
| Phase 5 | MLIR dtype 变异（最终） | {'EQUIVALENT': 60, 'KILLED': 56}（116） | `data/mutant_mlir_dtype_final.jsonl` |
| Phase 5 | MLIR dtype 变异（follow-up） | {'KILLED': 11}（11） | `data/mutant_mlir_dtype_followup_results.jsonl` |

**失败的唯一来源**：Phase 2 的 3 例 Buddy 对象链接失败（= DIFF_FUNC 的同一批 case）。Phase 3–5：Oracle FAIL 0、SURVIVED 0、STILLBORN 0、INCONCLUSIVE 0——**没有需要隔离的语义失败**。因此 Phase 6 的 10 步流程只对这一组对象完整执行；其余对象为观察项（§3）与历史引用（§4）。

## 2. R7-001：Buddy 对象链接失败（CONFIRMED，harness 侧）

按任务书 Phase 6 的 10 步逐条记录（完整证据在 `bugs/R7-001.md`）：

| 步骤 | 执行情况 |
|---|---|
| 1 重跑未变异基线 | 不适用（非变异体；基线即历史 Phase 2 run）。隔离实验 A 组从历史 `buddy.ll` 重新生成的 `buddy.o` 与历史 **SHA-256 相同**（3/3）= 对历史管线的逐字节忠实复现。未重跑完整套件、未跑 gem5（用户约束）。 |
| 2 核对输入合法性 | LEGAL（3 例 `legality=LEGAL`，Ruyi 路径在 gem5 上 Oracle PASS）。 |
| 3 核对 oracle | 不适用（失败在链接阶段，无 oracle 比较发生）；3 例的 Ruyi 路径 Oracle 结果：EXACT_BITWISE, EXACT_BITWISE, EXACT_BITWISE+FP_SPECIAL。 |
| 4 确认失败阶段 | **link**。lower / translate / llc / assemble 全部 rc=0；失败信息来自 `ld.lld`。 |
| 5 单条指令隔离 | 3 例各含 1 条 AME 指令；两后端差异定位到 probe 函数的 **1 个指令单元**（`000006b7` `lui a3, 0` vs `00000697` `auipc a3, 0`），AME 指令逐字节相同。 |
| 6 固定 seed 和原始输入 | 直接使用历史 `buddy.ll`（sha256 记录于 `experiment.json` 与 R7-001）；seed 2026120800, 2026121800, 2026122850。 |
| 7 逐步缩减 | 无需缩减矩阵元素 / 索引 / shift / descriptor：触发条件与 AME 操作数无关（见 R7-001"最小化过程"，含一条被 18 个反例否决的自拟规则）。 |
| 8 保留最小失败用例 | 任一含 8 字节常量池的 `buddy.ll` + 默认 code model 的 `buddy-llc` + `link.ld`；产物保存在 `results/phase6_isolation/R7-EXP-001/<case>/A_default/`。 |
| 9 重复执行确认可复现 | 历史运行 1 次 + 隔离实验 A 组 3/3（`buddy.o` 哈希与历史相同）；对照组 3 例 A/B 均链接成功。 |
| 10 判断问题层 | **harness**（`src/runner/run_phase2.py` 两条编译路径 code model 选项不对称）。不是规范 / Dialect / lowering / 后端 / 编码 / gem5 / oracle 问题；**不是 AME 指令实现 Bug**。 |

| case | dtype | 规范 | seed | 历史 gem5 后端 | Phase 3 方法 | A 链接 rc | B 链接 | A `.o` == 历史 |
|---|---|---|---|---|---|---|---|---|
| `R7-mcolshift_ew_x-i32.random0` | i32 | §6.27 | 2026120800 | Ruyi-LLVM | EXACT_BITWISE | 1 | OK | 是 |
| `R7-mcolshift_ew_x-u32.random0` | u32 | §6.27 | 2026121800 | Ruyi-LLVM | EXACT_BITWISE | 1 | OK | 是 |
| `R7-mrowshift_ew_x-f32.random0` | f32 | §6.109 | 2026122850 | Ruyi-LLVM | EXACT_BITWISE+FP_SPECIAL | 1 | OK | 是 |

- 根因（§18 字段）：`ORACLE_OR_TEST_HARNESS`。`buddy-llc` 无 code model 参数 → 默认 small（medlow，绝对 `lui %hi`）；`link.ld` 的 `ORIGIN = 0x80000000` 使任何绝对 HI20 重定位超范围（`(S + 0x800) >> 12 = 524289 > 524287`，S = 常量池绝对地址 `0x80000e20`，经判别性验证，见 WORKLOG Phase 6-3）。
- 对照实验（唯一变量 `--code-model=medium`）：B 组生成 `auipc %pcrel_hi` 并链接成功；probe / acquire / release 三个函数与历史 `ruyi.o` **逐字节相同**；3 个负向对照（无常量池）A/B `.o` 哈希相同 → code model 不影响 AME 指令编码。
- **影响（必须带入 Phase 7）**：这 3 例的 **Buddy 机器码从未在 gem5 上执行**；"函数级 IDENTICAL" 的正确表述是 **1255 IDENTICAL + 3 DIFF_FUNC（差异与 AME 无关，已证明）**，不得写成 1258 IDENTICAL。
- 状态：**CONFIRMED**（可复现、有证据、根因已定位）。修复：未执行（用户要求不重跑完整套件、不改历史结果；建议见 R7-001）。

## 3. 观察项（不是 Bug；Phase 7 统计与报告必须区分）

| 编号 | 观察 | 为何不是 Bug | 证据 |
|---|---|---|---|
| OBS-1 | FP `mreduceadd` 的结合树为左深树（70 行非平凡输出全部吻合） | Ztt §6.100 / §6.101 原文：FP reduce-add 的结合顺序为 implementation-defined association tree（D-023 引用）；任务书 §6.100 仅列指令名。Oracle 以集合比较（`FP_ASSOC_SET`） | Phase 4 报告（`data/assoc_tree_observation.phase4.json`，`scripts/analyze_assoc_tree.py`）；`comparison_method` 含 FP_ASSOC_SET 138 例 |
| OBS-2 | `mcolid.ew` / `mrowid.ew` 的 int→fp 变异体在 gem5 上 `amestatus.UN=1`（输出保持哨兵） | 规范定义行为（id 指令的 FP 目的不支持，Ztt §6.26 / §6.108），非实现差异 | Phase 5 `data/mutant_mlir_dtype_final.jsonl`：4 例 `kill_mechanism=AMESTATUS_UN_AND_OUTPUT`（`mcolid_ew` / `mrowid_ew` 的 i32→f32、u32→f32），**不是 `mid.ew`**（见 §5 勘误 E-2） |
| OBS-3 | gem5 上 reduce / scatter 的语义由寄存器 **descriptor 字段**决定（机器编码不含类型位） | **架构观察，非符合性判定**（Phase 5 报告原文措辞）。Ztt §2.4 / §2.4.1 定义的是 descriptor 编码与"M 寄存器类型由 `msettyp` 写入的 descriptor 决定"；本观察与之**一致**，但不构成规范要求，也未被登记为任何 Bug | Phase 5：follow-up 11/11 输出精确等于 mutant 类型 oracle（WORKLOG ln 574）；`records/phase_reports/05_phase_report.md` |
| OBS-4 | 30 个 dtype 格 UN=1（SPEC_UNSUPPORTED） | 规范不支持的组合，UN=1 是正确行为 | `data/datatype_support_matrix.final.csv` |

## 4. 历史引用：旧项目 `issues/buddy-mlir/` 的 4 个 Buddy-MLIR issue（**本工作区未执行**）

- 来源：旧项目 `/home/dw/AME_Dialect_testing/issues/buddy-mlir/`（v0.1.8 / v0.1.9 上复现；**未提交**到 GitHub）。12 个文件与 `baseline_snapshot/old_project_full.sha256` 全部一致（只读核对，0 差异）。
- **与 R7 的关系**：本工作区测试语料的 shape 100% 为 4×4、元素 dtype 为 i32 / u32 / f32 / f16 / bf16、`tests/negative/` 为空——即这 4 个 issue 的输入形态（非 4×4、`i64` 元素、未类型化寄存器、零 descriptor）**在本工作区从未执行**。
- **处置**：按任务书"尚未定位的差异登记 `suspected`"，在本工作区内它们是 **OPEN（suspected）引用条目**，不计入本工作区的 CONFIRMED 数；不复现（用户要求不扩大范围）、不复制 repro、不提交 issue。是否在新工作区复现由用户决定（见 §6 待决）。

| 引用 | 文件 | 现象 | 本工作区证据 | 状态 | 根因类别 | 文件 sha256[:16] |
|---|---|---|---|---|---|---|
| H-01 | `01-translate-segv-non-4x4-shape.md` | `buddy-translate` 对任何非 4×4 的 `riscv.ztt.matrix` 类型段错误（rc 139） | 未执行（语料不含该输入形态） | OPEN（suspected） | `DIALECT_PARSE_OR_VERIFY`（历史草案的分类，未在本工作区验证） | `f507f7373c3c44fb` |
| H-02 | `02-llc-abort-8x8-shape.md` | `buddy-llc` 对 8×8 矩阵 SIGABRT（rc 134）而非给出诊断 | 未执行（语料不含该输入形态） | OPEN（suspected） | `DIALECT_PARSE_OR_VERIFY`（历史草案的分类，未在本工作区验证） | `287cb84539435ca6` |
| H-03 | `03-element-type-i64-ignored.md` | 矩阵元素类型被忽略：`i64` 与混合 `i32`/`i64` 静默按 `i32` 编译 | 未执行（语料不含该输入形态） | OPEN（suspected） | `DIALECT_PARSE_OR_VERIFY`（历史草案的分类，未在本工作区验证） | `2f758324d244ce4b` |
| H-04 | `04-untyped-load-and-zero-descriptor.md` | 未类型化寄存器的 `mls.rm` 与零 `msettyp` descriptor 可编译，运行时静默无操作 | 未执行（语料不含该输入形态） | OPEN（suspected） | `DIALECT_PARSE_OR_VERIFY`（历史草案的分类，未在本工作区验证） | `5cc6d1dc2a2f0785` |

## 5. 本阶段对既有记录的勘误（append-only，旧行不改）

| 对象 | 原表述 | 更正 | 依据 |
|---|---|---|---|
| D-037 | "`link.ld` 把常量池放在距 `.text` 524289 字节处" | 524289 是常量池**绝对地址** `0x80000e20` 的 HI20 页号 `(S+0x800)>>12`；S 距 `auipc` 仅 942 / 934 字节。根因 = medlow 绝对重定位与 `0x80000000` 布局不兼容 | D-055；R7-EXP-001 B 组 ELF 判别性验证 |
| D-037 | 暗示"给 `buddy-llc` 加 `-mcmodel`"即可 | `-mcmodel` 是 clang 驱动参数，`llc` 不接受；llc 的选项是 `--code-model=medium` | R7-EXP-001 第一次运行被拒（已记录为设计更正） |
| E-2：Phase 5 文档中的 `mid.ew` | `records/05_mutation_testing.md`（ln 125/126/140）、`records/phase_reports/05_phase_report.md`（ln 14/23/86/88）、`docs/mutation_methodology.md`（ln 95/101/103）、D-053、WORKLOG 中的 "`mid.ew`" | **R7 没有 `mid.ew` 这条指令**。正确名称是 `mcolid.ew`（Ztt §6.26）/ `mrowid.ew`（§6.108）；文档里的 `mid.ew` 是二者的错误缩写。**数据无误**（4 EQUIVALENT i32↔u32 + 4 KILLED int→fp 均属 `mcolid.ew` / `mrowid.ew`，已从 `mutant_mlir_dtype_final.jsonl` 核实）。传播范围另含 `README.md` 1 处与 `scripts/check_phase5_closeout.py` 的 2 条断言。**已更正**：非 append-only 文件直接改名（数值一字不动），WORKLOG / decisions 旧行按 append-only 不回改；`scripts/check_phase5_closeout.py` 原 2 条断言锁定的是错误字符串，已改为正确名称并新增负向检查。D-056，WORKLOG Phase 6-5 | 任务书 §1.2 指令清单（20 条，无 `mid.ew`）；`data/mutant_mlir_dtype_final.jsonl` |
| WORKLOG Phase 6-0 | "§18 的 10 类根因字段" | **11 类**（任务书 ln 1341–1351） | 任务书原文 |
| `bugs/README.md`、`BUG_TEMPLATE.md`（Phase 0 版） | 旧根因名、旧状态值、按目录组织 | 已重写为任务书 v1.1 的 11 类字段、`OPEN/CONFIRMED/FIXED/VERIFIED/INVALIDATED`、`bugs/R7-NNN.md` 单文件 | Phase 6 输出要求 |

## 6. 待用户决定（不强行归档）

1. **R7-001 的修复建议是否执行**：在 `run_phase2.py` 的 `buddy-llc` 调用加 `--code-model=medium`，对 3 例（或全部 1258 例）重跑 Buddy 路径 llc → 链接 → gem5，以补齐"Buddy 机器码在 gem5 上执行"的证据。已证明该参数对无常量池代码零影响。
2. **4 个历史 Buddy-MLIR issue**：是否在新工作区复现（需新增非 4×4 / `i64` / 未类型化输入，超出 R7 规范范围）；否则保持 OPEN（suspected）引用。
3. **OBS-1（FP reduce 结合树）**：是否升级为 Bug——当前证据指向 implementation-defined，不建议。

## 7. Phase 6 结论

- CONFIRMED Bug：**1**（R7-001，`ORACLE_OR_TEST_HARNESS`，Toolchain-limitation）；OPEN（suspected）：本工作区内 **0**，历史引用 **4**（未执行）；**AME 指令实现 Bug：0**。
- Phase 3–5 没有语义失败需要隔离；没有差异需要登记为 suspected。
- 本阶段未运行 gem5、未重跑完整测试套件；未修改任何历史 run 目录、数据、测试、工具链、环境与旧项目（提交前核对：旧项目 10525 文件与 `baseline_snapshot/old_project_full.sha256` 一致，`records/environment_snapshot.sha256` 15 项一致）。全部实验输出在新目录 `results/phase6_isolation/`。
- 本阶段**改动过的既有文件**（均为文档 / 复核脚本 / 勘误注册表，经 errata 机制登记）：`README.md`、3 份 Phase 5 文档（仅指令名，D-056）、`records/phase_files.errata.json`、`scripts/check_phase5_closeout.py`；Phase 0 的 `bugs/README.md`、`bugs/BUG_TEMPLATE.md` 按任务书 v1.1 重写。
