# Phase 4 阶段报告 — 输入压力测试与数据类型测试

> 任务书 v1.1 Phase 4（ln 500–556）+ §18 Phase 4 补充（ln 1315–1327）。工作区 `/home/dw/AME_Dialect_verification_v2`。
> 详细运行记录：`records/04_stress_and_dtype_runs.md`。决策：D-048…D-051。

## 1. 完成事项

1. **独立 stress 策略库** `src/generators/stress_policies.py`：任务书列出的 26 个策略名逐一实现（20 值 + 5 索引 + 1 scatter）+ 17 个 shift 标量值。每个策略是纯函数 `(dtype, rng) → 原始位模式`，不调用 DUT / Dialect / 后端 / gem5；FP 值按 dtype **分别**精确编码（f16 / bf16 / f32 互不经由对方中转），不精确值抛异常。import 时自检：每个策略 × 每个 dtype × 20 seed 必须满足其名字声明的性质 → ALL PASS。
2. **按指令语义选择策略**：`APPLIES[family]` / `policies_for(family, dtype)`（gather → 索引边界 / 重复 / 逆序 / 可忽略高位；reduce → 全正 / 全负 / 交替 / 极值位置 / 混合量级 / 对抗；scatter → 碰撞密度 + dst 初值 + 索引排列；zip/unzip → 可识别置换 + A==B；id → dtype + 全写回哨兵；shift → 17 标量 × 值策略）。u32 排除"负数"策略，`denormals` 仅 FP。
3. **生成器** `src/generators/gen_stress_cases.py` → `tests/dtype/stress_v1/`：**2322 例**，覆盖 Phase 1 矩阵中**全部 76 个 SPEC_SUPPORTED 格**，每格对 `policies_for()` 无缺口（程序核对）。探针模板 import 自 Phase 2 的 `gen_cases`（逐字同模板，Phase 2 文件零修改）；合法性由规范层推导。
4. **gem5 全量执行**：`results/phase4_runs/stress_v1/`，2322/2322 `EXECUTED_DUT_HIT`，`amestatus=0`，DUT 命中 1 次，trace PC 与静态反汇编一致，8 个阶段 rc 全 0。
5. **§18 双后端对比**：同一 `.ll` → Buddy-LLVM 与 Ruyi-LLVM → 函数级机器码 **2322/2322 IDENTICAL**（比较器自检 12/12）；ELF 后端明确为 Buddy-LLVM。
6. **Oracle 判定**（Phase 3 独立参考模型）：**PASS 2322 / FAIL 0 / INCONCLUSIVE 0**。EXACT_BITWISE 1336、EXACT_BITWISE+FP_SPECIAL 866、FP_ASSOC_SET 120。
7. **dtype 矩阵** `data/datatype_support_matrix.phase4.csv`（D-048：Phase 1 的矩阵文件不覆盖）：106 行继承 + 18 个 `phase4_*` 列（8 个阶段分别记录、gem5 后端、后端对比、Oracle 按 dtype 分开、FP 格式）。
8. 任务书 7 步 datatype 顺序逐条落实：① Phase 1 矩阵已完成；② 正向语义测试只对 SPEC_SUPPORTED；③ 30 个 UNSUPPORTED 格只做有限负向、**不计语义 FAIL**；④ SPEC_UNCLEAR = 0 格（如实记录，无触发对象）；⑤ 逐阶段逐 dtype 分别记录；⑥ FP16 / BF16 / FP32 的 descriptor / encoding / oracle **分别**记录；⑦ gem5 不支持的格只出现在 UNSUPPORTED 集合中，未修改 gem5 / 工具链。

## 2. 核心结论

- **没有发现语义差异。** 在压力策略（边界值、极值、NaN / Inf / ±0 / 次正规、碰撞密集的 scatter、可忽略高位的索引与 shift 标量）下，20 条指令在全部受支持 dtype 上的 DUT 行为与独立参考模型逐位一致。
- **FP reduce-add 的结合树**：120 例中 29 例为非单值集合（Phase 2：1/138）。在全部 70 条非平凡线上，DUT 的输出与**左深树** `(((L+L)+L)+L)`（升序逐个累加）一致，0 反例；8 条线上它是唯一匹配的树形。规范 §6.100 将树形定义为 implementation-defined → 这是 **DUT 行为观察**，不是符合性判定；它回答了 Phase 3 报告 §7 的"DUT 结合树形不可判定"。
- **Oracle ≠ 后端一致 ≠ gem5 能跑**：本阶段的 PASS 全部来自 DUT 与参考模型的比较；Buddy / Ruyi 机器码一致仅作 §18 的补充证据，未用于替代正确性证明。
- 策略库的自检在开发中抓出 7 个真实错误（bf16 非精确值、u32 回绕、f16 溢出、pool 违反自身声明等）——每一个都是"按 dtype 分别定义"原则必要性的实证。

## 3. 未完成事项 / 证据缺口

- 无 FAIL / INCONCLUSIVE / UNKNOWN 项。
- 结合树形是 implementation-defined：本阶段只**观察**到左深累加，不能也不应把它写成规范要求。若后续阶段需要把"左深"作为回归基线，应由用户决定是否升格为断言（当前不建议：规范未要求）。
- 91 / 120 个 FP_ASSOC_SET 用例是单值集合（顺序无关，不检验结合逻辑）；已如实与 29 个非单值用例区分。
- `SPEC_UNCLEAR` 格为 0；`BACKEND_UNSUPPORTED` / `GEM5_UNSUPPORTED`（SPEC_SUPPORTED 格上）为 0。

## 4. 新增 / 修改文件

| 文件 | 性质 |
|---|---|
| `src/generators/stress_policies.py` | 新增 |
| `src/generators/gen_stress_cases.py` | 新增 |
| `scripts/build_phase4_data.py` | 新增 |
| `scripts/analyze_assoc_tree.py` | 新增 |
| `tests/dtype/stress_v1/` | 新增（2322 用例 + `case_index.json` + `design_summary.json`） |
| `results/phase4_runs/stress_v1/`、`results/phase4_runs/smoke_v1/` | 新增 |
| `data/stress_case_manifest.phase4.jsonl` | 新增 |
| `data/stress_policy_coverage.phase4.csv` | 新增 |
| `data/datatype_support_matrix.phase4.csv` | 新增 |
| `data/assoc_tree_observation.phase4.json` | 新增 |
| `records/04_stress_and_dtype_runs.md` | 新增 |
| `records/phase_reports/04_phase_report.md` | 新增 |
| `records/decisions.md` | 追加 D-048…D-051 |
| `records/WORKLOG.md` | 追加 |
| `README.md` | Phase 表更新 |
| `records/phase4_files.sha256` | 新增（SHA-256 清单） |

**未修改**：`data/datatype_support_matrix.csv`（Phase 1）、Phase 2 的 `gen_cases.py` / `case_builders.py` / `design_base.py` / `run_phase2.py`、Phase 3 的 `src/reference/*`、任何 `results/phase1_*` / `phase2_runs` / `phase3_oracle` 目录。

## 5. 测试数量及状态

| 维度 | 数量 |
|---|---:|
| 用例总数 | 2322 |
| PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN | 2322 / 0 / 0 / 0 / 0 |
| 指令族：gather / id / shift / zip+unzip / reduce / scatter | 564 / 4 / 366 / 200 / 576 / 612 |
| dtype：i32 / u32 / f16 / bf16 / f32 | 708 / 628 / 120 / 120 / 746 |
| 任务书 26 个策略中已真实执行 | 26 / 26 |
| 覆盖的 (指令, dtype) 格 | 76 / 76 SPEC_SUPPORTED |
| 双后端函数级 IDENTICAL | 2322 / 2322 |
| gem5 `EXECUTED_DUT_HIT` / `amestatus=0` | 2322 / 2322 |

逐指令 × dtype 的用例数、每个策略的格数 / 用例数见 `records/04_stress_and_dtype_runs.md` §3.3–3.4。

## 6. 失败与 inconclusive

0 FAIL，0 INCONCLUSIVE。30 个 `SPEC_UNSUPPORTED` 格按任务书第 3 步不计语义 FAIL（规范明文：packed dtype 对 gather / shift / zip / unzip / scatter 不支持 §6.25/6.27/6.29；id 的 destination 必须是整数 §6.26/6.108）。

## 7. 对旧文件的哈希复核

见提交前检查（本报告提交时执行）：旧项目 10525 文件 `sha256sum -c` rc=0；环境快照 rc=0；Phase 1 `results/phase1_dtype_probe` 对 `bff2e4c` 零差异；Phase 2 / 3 的 manifest 与 run 目录零差异；`data/datatype_support_matrix.csv` 零差异。

## 8. 下一阶段进入条件

- **停止，等待用户确认后再进入 Phase 5**（不自动进入）。
- 用户需知悉的观察项（不需要行动）：DUT 的 FP reduce-add 在全部 70 条非平凡线上表现为升序左深累加（implementation-defined，仅观察）。
EOF
