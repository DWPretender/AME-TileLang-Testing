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

> **后续（2026-12-07，用户决定“都执行”第 2 项）**：这 4 个 issue 已在本工作区复现，状态由 OPEN（suspected）变为 **CONFIRMED**，登记为 `bugs/R7-003.md` … `R7-006.md`。本节保留用户决定前的原始记录；执行结果见 **§8.2**。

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

> **已决（2026-12-07）**：用户答复“**都执行**”。三项的执行结果见 **§8**。下列原文保留为决策历史。

1. **R7-001 的修复建议是否执行**：在 `run_phase2.py` 的 `buddy-llc` 调用加 `--code-model=medium`，对 3 例（或全部 1258 例）重跑 Buddy 路径 llc → 链接 → gem5，以补齐"Buddy 机器码在 gem5 上执行"的证据。已证明该参数对无常量池代码零影响。
2. **4 个历史 Buddy-MLIR issue**：是否在新工作区复现（需新增非 4×4 / `i64` / 未类型化输入，超出 R7 规范范围）；否则保持 OPEN（suspected）引用。
3. **OBS-1（FP reduce 结合树）**：是否升级为 Bug——当前证据指向 implementation-defined，不建议。

## 7. Phase 6 结论

- CONFIRMED Bug：**1**（R7-001，`ORACLE_OR_TEST_HARNESS`，Toolchain-limitation）；OPEN（suspected）：本工作区内 **0**，历史引用 **4**（未执行）；**AME 指令实现 Bug：0**。
- Phase 3–5 没有语义失败需要隔离；没有差异需要登记为 suspected。
- 本阶段未运行 gem5、未重跑完整测试套件；未修改任何历史 run 目录、数据、测试、工具链、环境与旧项目（提交前核对：旧项目 10525 文件与 `baseline_snapshot/old_project_full.sha256` 一致，`records/environment_snapshot.sha256` 15 项一致）。全部实验输出在新目录 `results/phase6_isolation/`。
- 本阶段**改动过的既有文件**（均为文档 / 复核脚本 / 勘误注册表，经 errata 机制登记）：`README.md`、3 份 Phase 5 文档（仅指令名，D-056）、`records/phase_files.errata.json`、`scripts/check_phase5_closeout.py`；Phase 0 的 `bugs/README.md`、`bugs/BUG_TEMPLATE.md` 按任务书 v1.1 重写。

## 8. 用户决定“都执行”后的执行记录（2026-12-07；§6 三项全部执行）

范围解读（已向用户说明，未被否定）：第 1 项 gem5 **只跑 3 例**，另对全部 1258 例做**仅编译**扫描证明零影响；第 2 项复现 4 个历史 issue 的**编译期**行为（不对其输入运行 gem5）；第 3 项把 OBS-1 登记为 Bug 条目并给出证据支撑的处置。所有输出在新目录：`results/phase2_runs/r7-p2-cm-medium-20261207T111803Z/`、`results/phase6_isolation/R7-EXP-002/`、`results/phase6_repro/buddy-mlir-issues/`。历史 run 目录、`data/`、`tests/`、工具链、旧项目均未改动（提交前核对见 WORKLOG）。

### 8.1 第 1 项：R7-001 修复 + 3 例重跑 + 1258 例编译扫描 → R7-001 **VERIFIED**

| 步骤 | 做法 | 结果 |
|---|---|---|
| 修复 | `src/runner/run_phase2.py` 的 `buddy-llc` 调用加 `--code-model=medium`；新增 `--buddy-code-model`（默认 `medium`；`default` 保留历史行为）；`run_meta.json` 记录实际选项与 code model；run_id 前缀 `r7-p2-cm-medium-` / `r7-p2-cm-default-` | llc 无 `-mcmodel`（实测被拒 rc=1），`--code-model=medium` 接受 |
| 预检（无链接无 gem5） | 对 3 例分别以 default / medium 跑 lower→translate→llc→assemble | default 模式 `buddy.o` 与历史 **SHA-256 相同**（3/3，证明选项列表重构忠实）；medium 模式 `lui %hi(.LCPI` → `auipc %pcrel_hi` |
| **R7-EXP-002**：1258 例仅编译扫描 | 两种模式各 1258 次 lower→translate→llc→assemble（scratch 目录，产物哈希后删除；链接与 gem5 在 runner 的 `run()` 内被拦截） | 判定 `NO_POOL_FIX_IS_NOOP` **1255** + `POOL_FIX_CHANGES_OBJECT` **3**；含 `.LCPI` 的集合 == 历史 Buddy 链接失败集；default 模式 1258/1258 `buddy.o` == 历史；两模式 `buddy.ll` 相同且 == 历史。四条预测全部成立。独立校验 `src/isolation/verify_exp_002.py` **16/16**（重新哈希历史 `buddy.o`，不信任记录值）：`results/phase6_isolation/R7-EXP-002/verification.json` |
| **3 例重跑**（新 run 目录） | 修复后的 runner，`--only` 3 例，完整 llc → 链接 → gem5（Exec 轨迹） | 3/3 `link_buddy` rc 0、`gem5_backend = Buddy-LLVM`、DUT 命中 1、PC == 静态反汇编、`ADP_Stopped_ApplicationExit`、无 trap、输入完整、所有权 OK |
| 独立 Oracle | 3 行 manifest（执行证据字段取自新 `result.json`）→ 未改动的 `src/reference/compare_oracle.py` | **3/3 PASS**：EXACT_BITWISE ×2、EXACT_BITWISE+FP_SPECIAL ×1；`oracle_output_hash` == 历史 Phase 3 |
| 机器码对比 | `scripts/compare_backends.py`（自检 12/12） | 函数级 **IDENTICAL 3/3**（probe / acquire / release 与 Ruyi 对象逐字节相同；历史为 DIFF_FUNC）；段级仍 DIFF_SIZE（D-039，对齐填充） |
| 唯一变量 | 新旧 run 对比 | `buddy.ll`、`ruyi.o`、`ruyi.s`、运行时胶水 5 项、gem5 二进制与 `ame_config.py`、`LINK_FLAGS` 均逐字节相同 |

| case | dtype | 新 run 后端 | Oracle | 函数级 vs Ruyi | Buddy ELF sha256[:16] |
|---|---|---|---|---|---|
| `R7-mcolshift_ew_x-i32.random0` | i32 | Buddy-LLVM | PASS（EXACT_BITWISE） | IDENTICAL | `aa7fcfd7cd3bf5c0` |
| `R7-mcolshift_ew_x-u32.random0` | u32 | Buddy-LLVM | PASS（EXACT_BITWISE） | IDENTICAL | `ffc7c1b4ebec116d` |
| `R7-mrowshift_ew_x-f32.random0` | f32 | Buddy-LLVM | PASS（EXACT_BITWISE+FP_SPECIAL） | IDENTICAL | `9fc45233c1cce121` |

- **历史记录不改写**：`r7-p2-20261207T032243Z` 对这 3 例仍是 `gem5_backend=Ruyi-LLVM` / `DIFF_FUNC` / Buddy 链接 FAIL。Phase 7 表述：历史 run **1255 IDENTICAL + 3 DIFF_FUNC**；修复后重跑 3 例 **IDENTICAL + Buddy 机器码已上 gem5 + Oracle PASS**。两者不得混写。
- R7-EXP-002 的两次无效执行如实保留（`void_run1_thread_race/`：线程池 + 模块全局猴子补丁的竞态；`void_run2_truncated_record/`：只记录了被拦截命令的前 300 字符）。第三次执行的**数据有效**，但实验脚本自身的安全断言因判定函数缺陷（在被截断的命令尾部查找 `check.c`）返回 rc=1；`summary.json` 的两条 safety 字段因此为误设值，**以 `verification.json` 为准**（其 `supersedes` 字段逐条说明）。实验脚本的判定函数已修正。

### 8.2 第 2 项：4 个历史 Buddy-MLIR issue 在本工作区复现 → **CONFIRMED**（编译期）

`src/isolation/repro_buddy_mlir_issues.py`：7 个 repro 输入从只读旧项目复制（源与副本 sha256 相同），按 issue 原文命令执行，记录每条命令的 rc（Python 原值 + shell 约定）/ stdout / stderr / 产物 sha256。预测先行登记。两次独立执行观察一致；**6/6 预测成立**。

| 条目 | 输入 | 观察（shell 退出码） | 与历史声称 | §18 分类 | 状态 |
|---|---|---|---|---|---|
| R7-003（H-01） | 2×2 类型，仅 `llvm.mlir.undef` | `buddy-opt` 0；`buddy-translate --buddy-to-llvmir` **139**（SIGSEGV，stdout / stderr 为空）；4×4 对照 0 / 0 | 一致 | `LOWERING_OR_INTRINSIC`（实际失败点在翻译 pass；诱因是 verifier 未拦） | CONFIRMED |
| R7-004（H-02） | 8×8 类型 + `msettyp` 内联函数 | opt 0、translate 0；`buddy-llc` **134**（SIGABRT）`LLVM ERROR: ZTT matrix shape does not match the selected xame profile`；由 MLIR 翻译出的 `.ll` 与附件 `.ll` 逐字节相同，两条路径均复现 | 一致 | `BUDDY_INSTRUCTION_SELECTION`（栈：RISC-V DAG→DAG ISel） | CONFIRMED |
| R7-005（H-03） | `i64` 矩阵；混合 i32/i64 操作数 | 全链 rc 0、stderr 为空；汇编与 i32 完全相同（`msettyp m0, a1`，a1 = `0x40000020` = 用户常量）；混合类型被 `buddy-llc` 接受 | 一致（编译期） | `DIALECT_PARSE_OR_VERIFY` | CONFIRMED（编译期） |
| R7-006（H-04） | 未类型化 `mls.rm`；零 descriptor | 全链 rc 0、stderr 为空；汇编 `mls.rm m0, a0`（无 `msettyp`）/ `msettyp m0, zero` | 一致（编译期） | `DIALECT_PARSE_OR_VERIFY` | CONFIRMED（编译期） |

- **未验证**：H-03 / H-04 的**运行时**声称（gem5 上无信号 / `amestatus` 0 或 1 / 目的全零）——按范围限定未对 issue 输入运行 gem5，条目中已如实标注。v0.1.8 未安装，未复现（历史 issue 在 v0.1.8 与 v0.1.9 上均复现）。
- **分类是我按 §18 做的初始判断**，与历史草案的 `DIALECT_PARSE_OR_VERIFY` 在 H-01 / H-02 上不同（草案写的是层级归属，本条按实际失败点归类）。请用户复核。
- **归属**：全部是 Buddy-MLIR 上游编译器问题；不是 AME 指令实现 Bug，不是 Ruyi 问题，**不影响 R7 的 1258 例结论**（语料 shape 100% 为 4×4；矩阵元素类型只有 i32 / f32 / f16 / bf16 / i16 / i8，无 i64；1258 例全部含显式非零 `msettyp`——均为程序统计）。是否向 GitHub 提交由管理员决定，本工作区不提交。
- 首次执行记录保留在 `void_run1_prediction_notation/`：预测按 shell 约定登记（139 / 134），比较时却用了 Python 的 `-11` / `-6`，且汇编匹配未规范化制表符——三条预测因此误判为 False。**观察未被改动**，修正的是比较方式，随后第二次独立执行为有效验证。

### 8.3 第 3 项：OBS-1 登记为 R7-002 → **INVALIDATED**（非缺陷）

- 登记：`bugs/R7-002.md`，`SPEC_INTERPRETATION`。状态 `INVALIDATED` 的含义是“‘这是一个缺陷’的假设被推翻”；**观察本身成立**。
- 依据：Ztt §6.100 / §6.101 原文——"For a standard floating-point destination, the converted elements … are the leaves of an **implementation-defined association tree**"。N=4 共 5 种合法树。
- 证据（`scripts/analyze_assoc_tree.py` 本阶段重跑核对，输出字节不变）：Phase 4 的 120 例 `FP_ASSOC_SET` 中 29 例含非平凡行，共 **70** 行；左深树 `(((L+L)+L)+L)` 在 **70/70** 行吻合，**0** 反例；**8** 行（bf16 3 / f16 3 / f32 2）左深树是**唯一**吻合的形状；其余 4 种树最多吻合 14 / 18 / 5 行。
- 为何 Oracle 的集合比较是正确建模而非漏检：任何单一树作为唯一正确都会把合规实现误判为 FAIL；8 行唯一吻合证明集合比较并非对所有实现都给 PASS。
- 下游注意（非缺陷）：以 gem5 为位级参考对比真实硬件的 FP reduce 必须沿用集合比较；gem5 选左深树的原因以及是否与硬件 RTL 一致——**UNKNOWN**，本工作区无硬件 / RTL 数据，不得外推。

### 8.4 执行后的 Bug 状态

| 状态 | 条目 |
|---|---|
| VERIFIED | R7-001（本工作区 harness，已修复并验证） |
| CONFIRMED | R7-003、R7-004、R7-005、R7-006（Buddy-MLIR 上游，编译期行为） |
| INVALIDATED | R7-002（OBS-1，非缺陷） |
| OPEN / suspected | 无 |

**AME 指令实现 Bug：0。本工作区 harness 缺陷：1（已修复并验证）。Buddy-MLIR 上游编译器问题：4（已复现，未修复，不影响 R7 结论）。**
