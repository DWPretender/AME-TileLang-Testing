# 03 — Phase 3 Oracle 证据盘点（只读）

日期：2026-12-07（UTC）。仓库状态：`main` @ `6ae1ab07`（Phase 2 完成）。本文件只记录**实际检查到的事实**，每项附检查方法；数字均由脚本从 `data/test_case_manifest.jsonl` + `case.json` + `result.json` 统计得出。

## 0. 盘点结论一览

| 分类 | 数量 | 说明 |
|---|---|---|
| 可直接进行 Oracle 计算 | **1238**（合法用例） | 输入字节、dtype、layout、标量、gem5 实际输出全部齐备 |
| 需要单独处理的负向用例 | **20** | 不计算数值；核对 contract：`amestatus == 1`、md 未写、无 trap |
| 缺少输入数据的用例 | **0** | — |
| 缺少实际输出的用例 | **0** | 1258/1258 `result.json.outs` 完整，gem5 均正常退出 |
| **缺少数值形式历史 expected 的用例** | **1258（全部）** | 见 §3——本轮最重要的盘点事实 |
| 规范语义为集合（非单值）的用例 | **≤ 138**（reduce-add × FP，两条指令各 69） | Oracle 一律算 5 棵树的集合；单值用例由 Oracle 自行证实 |
| 链式（2 条指令）用例 | **12**（zip/unzip 4 条指令 × 3 dtype 的 round-trip） | 输出 4 个矩阵：out0/out1 = 第 1 条指令结果，out2/out3 = 第 2 条 |

## 1. 依据文件实况

| 文件 | 实况 |
|---|---|
| `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` | 存在（68 KB）；Phase 3 原文 ln 469–498；§18 补充 ln 1305–1313 |
| `records/02_phase_report.md` | **不存在**。Phase 2 报告实际在 `records/phase_reports/02_phase_report.md`（提交 `cba2d519`，任务书 §5 规定的目录）。本轮以该文件为准 |
| `records/02_test_design.md` | 存在（12 KB） |
| `docs/instruction_semantics.md` | 存在（24 KB）——Phase 1 的二手结论；Oracle 以规范原文为准，此文件只用于交叉核对 |
| `data/test_case_manifest.jsonl` | 存在（5.6 MB，1258 行 × 70 键） |
| `results/phase2_runs/r7-p2-20261207T032243Z/` | 存在；每例 `result.json`、`inputs.json`、`case.json`（副本）、`buddy.ll`、`trace_extract.txt`、`probe_fn*.dis`；`.o`/`.elf`/`m5out/` 在磁盘（未入库） |
| 规范原文 `docs/_spec_extract/Ztt-v0.6.fulltext.txt` | 存在（只读，不进 git，D-028）；sha256 见 `records/decisions.md` D-028 |

## 2. 用例数据结构（从 case.json / result.json 实查）

- **输入**：`case.json.inputs` = 角色名 → 16 个 32 位字（行主序）。角色：gather `{dst, src, indices}`；shift `{dst, src}` + 顶层 `shift`（i64）；id `{dst}`；zip/unzip `{dst0, dst1}`；reduce `{dst, src}`；scatter `{dst, values, indices}`。
- **packed 索引负向**：`indices` 为 8 字（i16）或 4 字（u8），是正确的窄元素打包表示，**不是缺失**。
- **实际输出**：`result.json.outs` = 输出矩阵列表，每个 16 字；`result.json.ins_after` = 回读的常量输入。
- **链式**：`case.json.chain` = 第 2 条指令；`out_shape.n_out = 4`。`trace_ame_counts` 显示两条指令各执行 1 次。
- **dtype**：`dtype`（数据/目的）；`index_dtype`；`layout`（252 例 packed f16/bf16："packed x2 (16-bit elements)"）。
- **描述符（Phase 1 矩阵，独立来源）**：i32 `0x40000020`、u32 `0x00000020`、f16 `0x14300110`、bf16 `0x20300110`、f32 `0x20300120`。按规范 §2.4.3 解码：FP16 exp_width=5 → **E5M10**；BF16 exp_width=8 → **E8M7**；FP32 exp_width=8 → **E8M23**；三者 RNE、Inf=1、Denorm=1。

## 3. "历史 JSON expected" 实况（关键）

检查方法：遍历 1258 个 `case.json` 的全部键，查找数值形式的期望输出字段（`expected*`、`golden*`）。

结果：**0 / 1258**。Phase 2 的 case.json 只有：

- `expected_behavior`：**文字**形式的规范语义描述（如 `D[i,j] = A[i, idx[i,j]] (col gather ...)`）；
- `oracle_method`：设计期声明的判定方式（`EXACT_BITWISE` / `FP_ASSOC_SET` / `AMESTATUS_ONLY`）；
- `boundary_category` / `note`：部分含具体预期（如 `max(-0, +0) = +0`、`1e8+1e8=2e8`）。

**处理**：

1. 本轮**没有**"数值 expected"可与 Oracle 比较；`json_expected_match` 字段对全部用例取 `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2`，不编造。
2. 可做且有意义的交叉检查（独立于 Oracle 实现）：
   - Oracle 结果与 `expected_behavior`/`boundary_category`/`note` 中**文字声明的具体预期**的一致性（人工核对，抽样）；
   - Oracle 自己计算的"5 棵树是否全同"与 Phase 2 声明的 `oracle_method`（reduce-add FP 138 例：120 例 `EXACT_BITWISE` / 18 例 `FP_ASSOC_SET`）的一致性——Oracle **不信任**该声明，对全部 138 例都算集合。
3. Phase 3 产生的数值 expected 另存 `data/test_case_manifest.phase3.jsonl`，原始 manifest 不改。

## 4. 逐指令：规范原文依据、数据齐备性、Oracle 可判定性

| 指令 | 规范 | Operation（原文） | 用例 | 数据 | Oracle 可判定 | 备注 |
|---|---|---|---|---|---|---|
| mcolgather.ew | §6.25 p.63 | `D[i,j] = A[i, idx[i,j]]`；idx = 低 32 raw bits → U32 → 低 log2(N) 位 | 56 (53+3⁻) | ✓ | 单值，位级搬运 | packed 索引/FP 索引 → 负向 |
| mrowgather.ew | §6.107 p.145 | `D[i,j] = A[idx[i,j], j]` | 56 (53+3⁻) | ✓ | 单值 | 同上 |
| mcolid.ew | §6.26 p.64 | `D[i,j] = j`，目的须为整数 | 3 (2+1⁻) | ✓ | 单值 | FP 目的 → 负向 |
| mrowid.ew | §6.108 p.146 | `D[i,j] = i` | 3 (2+1⁻) | ✓ | 单值 | |
| mcolshift.ew.x | §6.27 p.65 | `D[i,j] = (0 ≤ j+c < N) ? A[i,j+c] : zero(Md[md])`；c = rs1 低 32 位有符号 | 45 | ✓ | 单值，位级 | zero = +0（FP）/ 0（int） |
| mrowshift.ew.x | §6.109 p.147 | 同上，行方向 | 45 | ✓ | 单值 | |
| mcolzip.ew | §6.29 p.67 | `ms1[i,2j]=A[i,j]; ms1[i,2j+1]=B[i,j]; ms2[i,2j]=A[i,N/2+j]; ms2[i,2j+1]=B[i,N/2+j]` | 29 | ✓ | 单值，**bit-for-bit** | 3 例链 unzip（i32/u32/f32） |
| mcolunzip.ew | §6.28 p.66 | `ms1[i,j]=A[i,2j]; ms1[i,N/2+j]=B[i,2j]; ms2[i,j]=A[i,2j+1]; ms2[i,N/2+j]=B[i,2j+1]` | 29 | ✓ | 单值，bit-for-bit | 3 例链 zip |
| mrowzip.ew | §6.111 p.149 | 行方向同 zip | 29 | ✓ | 单值 | 3 例链 |
| mrowunzip.ew | §6.110 p.148 | 行方向同 unzip | 29 | ✓ | 单值 | 3 例链 |
| mreduceadd.col | §6.100 p.138 | `D[:,j] = sum(A_D[k,j])`；FP：实现定义结合树，每节点舍入；非 FP：首元素初始化、升序 | 99 | ✓ | int 单值；FP **集合** | "No semantic-zero term is introduced" |
| mreduceadd.row | §6.101 p.139 | 行方向 | 99 | ✓ | 同上 | |
| mreducemax.col | §6.102 p.140 | `D[:,j] = max(A_D[k,j])`；首元素 seed，升序，目的域；NaN → canonical qNaN；-0/+0 → +0 | 90 | ✓ | 单值（"selects one converted value exactly"） | |
| mreducemax.row | §6.103 p.141 | 行方向 | 90 | ✓ | 单值 | |
| mreducemin.col | §6.104 p.142 | 同 max；-0/+0 → **-0** | 90 | ✓ | 单值 | |
| mreducemin.row | §6.105 p.143 | 行方向 | 90 | ✓ | 单值 | |
| mrowscatadd.ew | §6.113 p.151 | `D[idx[i,j], j] += A[i,j]`；升序行主序；首贡献读指令前 md，后续读暂存；FP 每步舍入 | 94 (91+3⁻) | ✓ | 单值（顺序规范定义） | |
| mcolscatadd.ew | §6.114 p.152 | `D[i, idx[i,j]] += A[i,j]` | 94 (91+3⁻) | ✓ | 单值 | |
| mrowscatmax.ew | §6.115 p.153 | `D[idx[i,j], j] = max(D[idx[i,j], j], A[i,j])`；NaN 输入 → canonical qNaN；-0/+0 → +0 | 94 (91+3⁻) | ✓ | 单值 | "interpreting each in its own datatype"（md 与 ms1 同 dtype 时不可区分） |
| mcolscatmax.ew | §6.116 p.154 | `D[i, idx[i,j]] = max(...)` | 94 (91+3⁻) | ✓ | 单值 | |

## 5. 负向用例（20）

| 类别 | 用例 | 非法 tuple | 规范 | Phase 2 观察 | Phase 3 判定方式 |
|---|---|---|---|---|---|
| FP 索引 | gather ×2、scatter ×4 的 `neg_fp_index` | Md[ms2] 非整数 | "shall be an integer datatype" → UN | `amestatus == 0x1` | `AMESTATUS_ONLY`：UN=1 ∧ md == 指令前 ∧ 无 trap ∧ owner 流程正常 |
| packed 索引 | gather ×2、scatter ×4 的 `neg_idxdt_{i16,u8}` | Md[ms2] packed | "Packed datatypes are unsupported" → UN | `amestatus == 0x1` | 同上（D-036） |
| FP 目的 | id ×2 `neg_fp_dest` | Md[md] FP | "must be a supported integer datatype" → UN | `amestatus == 0x1` | 同上 |

负向用例的 PASS 条件是**contract 判定**（不是数值），与合法用例分开统计。

## 6. 规范需要解释的点（进入 `docs/oracle_policy.md`）

| # | 问题 | 规范原文 | Oracle 处理 |
|---|---|---|---|
| E1 | canonical quiet NaN 的位模式 | §6.2.3 "the destination datatype's canonical quiet NaN"——**未给位模式** | 采用 RISC-V canonical NaN（正号、指数全 1、mantissa 仅 MSB）：f16 `0x7E00`、bf16 `0x7FC0`、f32 `0x7FC00000`。来源：RISC-V ISA（Ztt 是 RISC-V 扩展）。登记为解释项；若 DUT 输出不同则**先判 FAIL 再调查**，不得放宽 |
| E2 | `zero(Md[md])` | §6.27 "filled with zero"；目的为 FP 时 | `+0`（全零位）。规范 §6.2.3 语境下 "zero" 默认正零 |
| E3 | FP add 结合树 | §6.100 "implementation-defined association tree" | 4 叶子的全部 5 棵二叉树（Catalan(3)），每节点 RNE 到 Md[md]；**任一节点** NaN/Inf 规则按 §6.2.3 |
| E4 | "No semantic-zero term" | §6.100 "No semantic-zero term is introduced" | 不加 +0 初值；`[-0,-0,-0,-0]` 的和 = `-0`（IEEE：(-0)+(-0) = -0）。若实现用 +0 初值会得 +0 → FAIL |
| E5 | 源→目的转换 | §6.100 "ms1[i,j] converted to Md[md]" | Phase 2 全部用例 md 与 ms1 同 dtype → 恒等转换（位不变） |
| E6 | scatter-max "own datatype" vs reduce-max "destination domain" | §6.115 vs §6.102 | Phase 2 全部 scatter 用例 md/ms1 同 dtype → 无差别；记录 |
| E7 | FP16/BF16 舍入 | §2.4.3 + 表 5 | 自行实现 E5M10 / E8M7 的 RNE（含次正规、tie-even），**不经 float32 中转** |
| E8 | 溢出 | §6.2.3 "rounds a finite result once"；表 5 Inf=1 | 溢出为 ±Inf（非饱和） |

## 7. 不可判定 / 本轮不覆盖（如实）

- `ms1 == ms2` zip/unzip（D-032）：无 e2e 用例，Oracle 无对象。
- trap 路径 ownership：无 trap 用例。
- 1258 例之外无数据。
