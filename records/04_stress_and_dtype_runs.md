# 04 — Phase 4：输入压力测试与数据类型测试运行记录

> 范围：R7 任务书 v1.1 Phase 4（ln 500–556）+ §18 Phase 4 补充（ln 1315–1327）。
> 判定依据：Phase 3 的独立参考模型与 Oracle（`src/reference/`），**不是** Buddy/Ruyi 之间的差分，也不是 gem5 自身。
> 本文所有数字均由脚本从数据文件读出（`data/stress_case_manifest.phase4.jsonl` 等），不手抄。

## 1. 结论摘要

| 项目 | 结果 |
|---|---|
| 正向 stress 用例（全部 `SPEC_SUPPORTED` 的 (指令, dtype) 格） | **2322** |
| Oracle PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN | **2322 / 0 / 0 / 0 / 0** |
| gem5 执行 | 2322/2322 `EXECUTED_DUT_HIT`，`amestatus = 0`，DUT 命中 1 次，trace PC 与静态反汇编一致 |
| §18 双后端机器码对比（函数级） | 2322/2322 `IDENTICAL`（Buddy-LLVM vs Ruyi-LLVM，同一 `.ll`） |
| gem5 实际执行的 ELF 后端 | Buddy-LLVM 2322/2322（本轮未触发 D-037 的链接回退） |
| 阶段结果（lower / translate / llc / assemble / ruyi_ir / ruyi_asm / link / gem5） | 8 个阶段 rc 全 0，0 失败 |
| 任务书 26 个 stress 策略 | 全部在 gem5 上真实执行（§3.4） |
| `SPEC_UNSUPPORTED` 格（30） | 不生成正向用例；标注 `NOT_RUN_PHASE4`；**不计语义 FAIL**；负向证据沿用 Phase 1（每格 UN=1）与 Phase 2（20 个负向用例） |
| `SPEC_UNCLEAR` 格 | **0**（本轮 20 指令 × 5 dtype 范围内没有需要暂停判定的格） |
| `BACKEND_UNSUPPORTED` / `GEM5_UNSUPPORTED`（针对 SPEC_SUPPORTED 格） | **0** |

**Oracle ≠ 两个后端一致 ≠ gem5 能跑**（§18 ln 1305–1313）。本阶段的 PASS 全部来自 DUT 输出与独立参考模型的逐位比较；"Buddy 与 Ruyi 机器码相同"只作为 §18 要求的补充证据记录，**没有被用来替代正确性证明**。

## 2. 执行环境与运行标识

| 项目 | 值 |
|---|---|
| 用例目录 | `tests/dtype/stress_v1/`（2322 个 `case.json` + MLIR + check.c；47 MB） |
| 运行目录 | `results/phase4_runs/stress_v1/`（官方全量）、`results/phase4_runs/smoke_v1/`（冒烟 14 例，不计入统计） |
| runner | `src/runner/run_phase2.py --cases tests/dtype/stress_v1 --run results/phase4_runs/stress_v1 --jobs 24`，exit 0，217.2 s |
| runner `run_id` | `r7-p2-20261207T060253Z` — 前缀 `r7-p2-` 为 runner 的历史硬编码命名（D-049），**不代表这是 Phase 2 的运行**；Phase 4 以目录名标识 |
| Buddy | Buddy-MLIR v0.1.9（`/home/dw/AME_Dialect_env/buddy-v0.1.9/bin`），LLVM 24.0.0git，`march=rv64gcv_boscztt` |
| Ruyi（正式基线，最新版） | Ruyi XAME clang 24.0.0git，tarball 542365c9（`/home/dw/AME_Dialect_env/ruyi-xame/build/bin`），`march=rv64gc_xame` |
| gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt`，sha256 `230da6a0…f14eb`；配置 sha256 `8f7b55f8…347a6` |
| profile / mattr / abi | `ame-gem5`（`+xame-gem5`）/ `+m,+xame,+xame-gem5` / `lp64d` |
| 优化级别 | buddy_llc default；link `-O2`；ruyi_ir `-O2` |
| 运行时间 | 2026-12-07 06:02–06:06 UTC |

## 3. 用例设计（按任务书 Phase 4「策略必须按指令语义选择」）

### 3.1 策略库

独立模块 `src/generators/stress_policies.py`（不复用 Phase 2 的 `case_builders` 模式）。每个策略是纯函数 `(dtype, rng) → 原始元素位模式`，不调用 DUT / Dialect / 后端 / gem5。FP 值按 dtype **分别**精确编码：f16 用 `struct 'e'`，bf16 要求 f32 低 16 位为 0，f32 用 `struct 'f'`——**f16 / bf16 的值不经 FP32 中转**，不精确的值抛异常而不是静默舍入。库在 import 时对每个策略 × 每个 dtype × 20 个 seed 运行其名字所声明性质的自检（`python3 src/generators/stress_policies.py` → ALL PASS）。

任务书的 26 个策略名与实现的对应：

| 类别 | 策略 | 数量 |
|---|---|---|
| 值 | zero, one, all_positive, all_negative, alternating_sign, uniform_constant, structured_ramp, reverse_ramp, sparse, dense_nonzero, large_magnitude, near_overflow, near_zero, denormals, mixed_extremes, head_heavy, tail_heavy, boundary_first_element, boundary_last_element, reduction_adversarial | 20 |
| 索引 | index_all_zero, index_max_legal, index_repeated, index_reverse, index_random_legal | 5 |
| scatter | scatter_collision_heavy | 1 |
| shift 标量（指令族专属维度） | 17 个 rs1 值：0、±1、±(N−1)、±N、2N+1、−7、INT32_MAX/MIN、带被忽略高位的 64 位值、INT64_MAX/MIN | 17 |

### 3.2 按指令族的组合规则

| 指令族 | 值策略 | 额外维度 | 语义依据 |
|---|---|---|---|
| gather | `policies_for("gather", dt)` 全部 | × 5 个索引策略（Int32 索引）；u32 索引 dtype 只配 `index_random_legal`（唯一使 i32/u32 原始位模式不同的策略） | §6.25：纯元素移动 + 索引边界 / 重复 / 逆序 / 可忽略高位 |
| id | 无数据输入 | 每个整数 dtype 1 例（dst 哨兵 0xDEADBEEF） | §6.26：全写回 |
| shift | `policies_for("shift", dt)` 全部 | 17 个标量 × 可识别 ramp；其余每个值策略 × 3 个代表标量（0 / +1 / \|c\|≥N） | §6.27：零填充 + 低 32 位有符号解释 |
| zip / unzip | `policies_for("zip", dt)` 全部 | (A, B) 相邻策略配对，每个策略作为 ms1 / ms2 各出现；另加 1 例 A==B | §6.28–6.29：可识别置换 + 逐位复制 |
| reduce | 全部 20 个值策略 | — | §6.100–6.105：全正 / 全负 / 交替符号 / 极值位置 / 混合量级 |
| scatter | `policies_for("scatter", dt)` 全部 | dst = uniform_constant（每次写入可见）；索引 index_repeated / index_random_legal；另加 scatter_collision_heavy | §6.113–6.116：碰撞密度 + dst 初值 + 索引排列 |

对 u32 排除 `all_negative` / `alternating_sign`（该 dtype 没有负数）；`denormals` 仅 FP。合法性由规范层推导（`design_base.SPEC_SUPPORTED` + `IDX_LEGAL`），生成器与之不一致时直接抛错。

### 3.3 用例数（指令 × dtype）

| instruction | i32 | u32 | f16 | bf16 | f32 | total |
|---|---:|---:|---:|---:|---:|---:|
| `mcolgather.ew` | 96 | 84 | — | — | 102 | 282 |
| `mrowgather.ew` | 96 | 84 | — | — | 102 | 282 |
| `mcolid.ew` | 1 | 1 | — | — | — | 2 |
| `mrowid.ew` | 1 | 1 | — | — | — | 2 |
| `mcolshift.ew.x` | 62 | 56 | — | — | 65 | 183 |
| `mrowshift.ew.x` | 62 | 56 | — | — | 65 | 183 |
| `mcolunzip.ew` | 17 | 15 | — | — | 18 | 50 |
| `mrowunzip.ew` | 17 | 15 | — | — | 18 | 50 |
| `mcolzip.ew` | 17 | 15 | — | — | 18 | 50 |
| `mrowzip.ew` | 17 | 15 | — | — | 18 | 50 |
| `mreduceadd.col` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mreduceadd.row` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mreducemax.col` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mreducemax.row` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mreducemin.col` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mreducemin.row` | 19 | 17 | 20 | 20 | 20 | 96 |
| `mcolscatadd.ew` | 52 | 46 | — | — | 55 | 153 |
| `mcolscatmax.ew` | 52 | 46 | — | — | 55 | 153 |
| `mrowscatadd.ew` | 52 | 46 | — | — | 55 | 153 |
| `mrowscatmax.ew` | 52 | 46 | — | — | 55 | 153 |
| **total** | **708** | **628** | **120** | **120** | **746** | **2322** |

"—" = `SPEC_UNSUPPORTED`（见 §5）。按指令族：gather 564、id 4、shift 366、zip/unzip 200、reduce 576、scatter 612。

### 3.4 策略执行覆盖（26 个策略各自真实执行的格数 / 用例数）

| 策略 | (指令, dtype) 格 | 用例 | 策略 | (指令, dtype) 格 | 用例 |
|---|---:|---:|---|---:|---:|
| zero | 66 | 132 | mixed_extremes | 66 | 132 |
| one | 66 | 132 | head_heavy | 30 | 30 |
| all_positive | 66 | 132 | tail_heavy | 30 | 30 |
| all_negative | 48 | 92 | boundary_first_element | 66 | 132 |
| alternating_sign | 48 | 92 | boundary_last_element | 66 | 132 |
| uniform_constant | 66 | 132 | reduction_adversarial | 42 | 66 |
| structured_ramp | 66 | 228 | index_all_zero | 6 | 94 |
| reverse_ramp | 66 | 132 | index_max_legal | 6 | 94 |
| sparse | 66 | 132 | index_repeated | 18 | 294 |
| dense_nonzero | 66 | 132 | index_reverse | 6 | 94 |
| large_magnitude | 66 | 132 | index_random_legal | 18 | 588 |
| near_overflow | 66 | 132 | scatter_collision_heavy | 12 | 12 |
| near_zero | 66 | 132 | | | |
| denormals | 30 | 52 | | | |

`head_heavy` / `tail_heavy` 只用于 reduce（半行为零的结构对归约的可识别性有意义，对纯移动指令与 sparse 重复）；`denormals` 仅 FP dtype（6 指令 × 5 FP 格 = 30）。程序核对：每个格对 `policies_for()` 的策略集合**无缺口**；26 个策略**无一未执行**。

## 4. Oracle 判定（任务书第 2 步：只对 SPEC_SUPPORTED 做正向语义判定）

| 比较方法 | 用例 | 含义 |
|---|---:|---|
| EXACT_BITWISE | 1336 | DUT 输出与参考模型逐位相同（全部整数 dtype + FP 的 max/min 等） |
| EXACT_BITWISE+FP_SPECIAL | 866 | 逐位相同，且输入含 NaN / Inf / ±0 / 次正规（按规范处理） |
| FP_ASSOC_SET | 120 | FP reduce-add：DUT 输出属于 5 棵结合树的集合（§6.100 implementation-defined） |

按 dtype 分开（第 6 步：FP16 / BF16 / FP32 的 descriptor、encoding 与 oracle 分别记录，互不借用）：

| dtype | descriptor | MLIR 类型 | 格式 | 用例 | oracle 方法分布 |
|---|---|---|---|---:|---|
| i32 | 0x40000020 | i32 | Int32 | 708 | EXACT_BITWISE 708 |
| u32 | 0x00000020 | i32 | Uint32 | 628 | EXACT_BITWISE 628 |
| f16 | 0x14300110 | f16 | FP16 E5M10（packed ×2） | 120 | EXACT_BITWISE+FP_SPECIAL 80；FP_ASSOC_SET 40 |
| bf16 | 0x20300110 | bf16 | BF16 E8M7（packed ×2） | 120 | EXACT_BITWISE+FP_SPECIAL 80；FP_ASSOC_SET 40 |
| f32 | 0x20300120 | f32 | FP32 E8M23 | 746 | EXACT_BITWISE+FP_SPECIAL 706；FP_ASSOC_SET 40 |

每例的 descriptor / MLIR 类型 / 格式 / packed 标志在 `data/stress_case_manifest.phase4.jsonl` 中为结构化字段（`descriptor_encoding`、`mlir_element_type`、`fp_format`、`packed_16bit`）。

### 4.1 FP_ASSOC_SET 的判别力（如实区分）

120 个 FP reduce-add 用例中 **29 个**的 5 棵树集合是非单值（bf16 11 / f16 13 / f32 5；非平凡线 bf16 27 / f16 34 / f32 9），其余 91 个是单值集合——顺序无关，**不构成结合树检验**（Phase 2 的对应数字是 1 / 138 非单值，见 D-044）。

### 4.2 结合树观察（不是符合性判定）

`scripts/analyze_assoc_tree.py` → `data/assoc_tree_observation.phase4.json`：在全部 **70 条非平凡线**上，DUT 的实际值都与**左深树** `(((L+L)+L)+L)`（按升序索引逐个累加）一致，**0 反例**；其中 8 条线左深树是**唯一**匹配的树形（其它线有多棵树恰好算出同一值）。

规范 §6.100 把树形定义为 implementation-defined，所以这**不是** PASS/FAIL 的依据（PASS 只由集合成员关系决定），而是对 DUT 行为的刻画。它回答了 Phase 3 报告 §7 中"DUT 的结合树形不可判定"的问题：在 f16 / bf16 / f32 × row / col 六个格上，DUT 的行为与升序左深累加一致。`reduction_adversarial` 策略（M[i][j] = seq[(i+j) mod 4]，每行每列都是 [B, 1, 1, −B] 的旋转，D-051）保证了两个方向都有非平凡线。

## 5. 明确不支持的 dtype（任务书第 3 步：有限负向检查，不计语义 FAIL）

30 个格为 `SPEC_UNSUPPORTED`，依据均为规范**明文**（非 SPEC_UNCLEAR）：

| 不支持组合 | 格数 | 规范原文 |
|---|---:|---|
| gather / shift / zip / unzip / scatter × FP16 / BF16 | 20 | §6.25 ln 1993 "Packed datatypes are unsupported"；§6.27 同；§6.29 ln 2001–2006 同 |
| `mcolid.ew` / `mrowid.ew` × FP32 / FP16 / BF16 | 6 | §6.26 / §6.108：destination datatype must be a supported integer datatype |
| gather / scatter × FP 索引矩阵 | 4 | 索引必须是 Int32 / Uint32 |

Phase 4 对这些格：不生成正向 stress 用例；矩阵标注 `NOT_RUN_PHASE4 (SPEC_UNSUPPORTED: limited negative check only, Phase 1 UN=1 evidence)`；**不计语义 FAIL**。它们的逐阶段证据（Phase 1，继承列）：Dialect `DIALECT_ACCEPTED`、lowering `LOWER_SUPPORTED`、Buddy / Ruyi `BACKEND_SUPPORTED`、assembler rc=0、gem5 `UNSUPPORTED(UN=1)`、`amestatus=0x1`。Phase 2 的 20 个负向用例已由 Oracle 按契约判定（md 不被改写）。

`SPEC_UNCLEAR`：本轮 **0 格** → 任务书第 4 步（暂停正式判定并记录）无触发对象，如实记录。

## 6. dtype 矩阵（任务书输出）

`data/datatype_support_matrix.phase4.csv`（D-048）：逐行继承 Phase 1 的 106 行（`data/datatype_support_matrix.csv` **未修改**，sha256 `668f5d46…03ebc`），`spec_support` 等列原样继承、不重判；新增 18 个 `phase4_*` 列：用例数、策略、8 个阶段（lower / translate / llc_buddy / assemble_buddy / ruyi_ir / ruyi_asm / link / gem5）各自的状态、gem5 后端、函数级后端对比、Oracle 状态 / 方法（按 dtype 分开）、FP 格式、run 目录、证据路径。

行语义（继承 Phase 1）：DATA 行（100）描述数据操作数的元素 dtype，`sum(phase4_cases)` = 2322；INDEX (ms2) 行（6）是同一批用例按索引 dtype 的交叉视图（u32 索引 100 例），**不是额外用例**。76 个 SPEC_SUPPORTED 行全部有 Phase 4 证据（0 个空格）。

## 7. §18 双后端对比（同一 MLIR → 同一 .ll → Buddy 与 Ruyi → 机器码对比）

`scripts/compare_backends.py --run results/phase4_runs/stress_v1`（在本轮新建的 run 目录上运行；自检 12/12 PASS）：

| 层级 | 结果 | 说明 |
|---|---|---|
| 函数级（探针函数的机器码） | **IDENTICAL 2322 / 2322** | Buddy-LLVM 与 Ruyi-LLVM 对同一 `.ll` 产出的指令字逐字相同 |
| 段级 | DIFF_SIZE 2322 | D-039 已解释：多函数对象的对齐填充 / `.eh_frame`（Buddy 有、Ruyi 无），不是指令差异 |

差异分类：本轮没有 `DIFF_FUNC`。与 Phase 2 的 3 例 `DIFF_FUNC`（D-037：shift 常量池 + Buddy-llc 链接回退）不同，Phase 4 的 shift 标量走 `arith.constant` 直接内联，未触发常量池，2322 例的 ELF 全部由 **Buddy-LLVM** 产出并在 gem5 上执行（§18 "选择一个明确的 ELF 后端"）。

§18 的 18 个绑定字段（mlir / llvm_ir / 对象哈希、两个工具链 id、两个编译状态、后端对比、profile、march、mattr、abi、opt_level、gem5 后端 / 状态、owner 获取 / 释放）在 manifest 中缺失 0。

## 8. 归档类别

| 类别 | 数量 | 归档位置 |
|---|---:|---|
| PASS（SPEC_SUPPORTED，已判定） | 2322 | `data/stress_case_manifest.phase4.jsonl`、`results/phase4_runs/stress_v1/` |
| FAIL / INCONCLUSIVE | 0 / 0 | — |
| SPEC_UNSUPPORTED（不计语义 FAIL） | 30 格 | `data/datatype_support_matrix.phase4.csv` 的 `phase4_oracle_status` 列 |
| SPEC_UNCLEAR | 0 格 | — |
| BACKEND_UNSUPPORTED（SPEC_SUPPORTED 格上） | 0 | — |
| GEM5_UNSUPPORTED（SPEC_SUPPORTED 格上） | 0 | — |

没有强制 dtype 转换，没有跳过失败阶段，没有修改 gem5 / 工具链。

## 9. 本阶段的发现与自我纠正（全部记录于 WORKLOG）

1. 策略库自检在开发中抓出 7 个真实错误：bf16 的 1e8 不是精确值；u32 的"负数"与 `randint(-3,3)` 回绕；f16 `large_magnitude` 溢出；`large_magnitude` pool 含低于门槛的值；`near_overflow` u32 pool 误含中段值；`reduction_adversarial` u32 序列；SHIFT_AMOUNTS 两个 tag 重名。每一个都是"按 dtype 分别定义、不经 FP32 中转"原则的具体体现。
2. `reduction_adversarial` 首版只对 row 方向对抗（col 归约每列是 4 个相同值）→ 改为 `(i+j) mod 4` 旋转（D-051）。
3. shift 首版 17 × 全部策略 = 799 / 指令，属设计膨胀 → 收敛为"17 标量 × ramp + 每策略 × 3 代表标量"。
4. 一个临时分析脚本把 `all_association_results` 返回的 `(shape, result)` 元组与整数比较，得出"无树匹配"的假结论，与 Oracle 的 PASS 矛盾；核对模型函数契约后修正——**与已验证的 Oracle 矛盾时先怀疑分析脚本**。
5. WORKLOG 一次追加事故（非引用 heredoc 中的反引号被 bash 当作命令替换）：截断并重新追加，此后一律使用 `<<'EOF'`。

## 10. 产物清单

| 路径 | 说明 |
|---|---|
| `src/generators/stress_policies.py` | 独立 stress 策略库（26 策略 + 17 shift 标量 + 自检） |
| `src/generators/gen_stress_cases.py` | Phase 4 生成器（import Phase 2 的探针渲染函数，不修改） |
| `tests/dtype/stress_v1/` | 2322 个用例目录 + `case_index.json` + `design_summary.json` |
| `results/phase4_runs/stress_v1/` | 全量运行（result.json、stages.tsv、对象、asm、trace、`backend_compare.json`、`phase4_summary.json`） |
| `results/phase4_runs/smoke_v1/` | 冒烟 14 例 |
| `data/stress_case_manifest.phase4.jsonl` | 2322 行 manifest（设计字段 + §18 证据 + 逐阶段 + Oracle 判定） |
| `data/stress_policy_coverage.phase4.csv` | (指令, dtype, 策略, 索引策略) → 用例数 / 状态 |
| `data/datatype_support_matrix.phase4.csv` | Phase 4 dtype 矩阵（106 行继承 + 18 列） |
| `data/assoc_tree_observation.phase4.json` | 结合树观察 |
| `scripts/build_phase4_data.py` | 数据产品生成脚本 |
| `scripts/analyze_assoc_tree.py` | 结合树观察脚本 |
| `records/decisions.md` D-048…D-051 | 决策 |
