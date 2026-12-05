# Phase 1 记录 — 规范语义与数据类型支持矩阵复核

- 日期：2026-12-05（操作时间 08:03–09:0x UTC；逐条操作见 `WORKLOG.md`）
- 任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` §4 Phase 1（ln 266–328）、§18 Phase 1 补充（ln 1275–1288）
- 规范：Ztt v0.6（Built 2026-08-16，commit `8d27acd`），`baseline_snapshot/docs/Ztt-v0.6.pdf`；文本提取 `docs/_spec_extract/Ztt-v0.6.fulltext.txt`
- 正式 Ruyi 基线：新 Ruyi XAME @ `542365c9`（D-020）；对比后端：Buddy-MLIR v0.1.9；模型：AME-gem5（`gem5.opt` sha256 `230da6a0…`，未改动）
- 交付物：`docs/instruction_semantics.md`、`data/instruction_manifest.csv`（20 行）、`data/datatype_support_matrix.csv`（106 行）、本文件
- 状态：**Phase 1 完成，停止，等待人工确认后进入 Phase 2。**

## 0. 一句话结论

20 条指令的规范语义逐条抄录并与原文核对；dtype 矩阵按 **5 个 operand role** 分列。规范层与 AME-gem5 运行时**零冲突**（`SPEC_SUPPORTED` 70 格全部执行；`SPEC_UNSUPPORTED` 30 格全部 `amestatus.UN=1`）。工具链在**任何编译阶段都不检查 dtype**——106/106 组合全部 `DIALECT_ACCEPTED`、`LOWER_SUPPORTED`、两个后端 `BACKEND_SUPPORTED`、assembler rc=0，其中 30 个是规范不支持的组合。数值正确性本阶段**未**验证（除 18 个 reduce 快查探针的观测），留给 Phase 2/3。

## 1. 任务书 §4 Phase 1 逐项

| # | 要求 | 产出 | 结果 |
|---|---|---|---|
| 1 | 规范编号和原文位置 | manifest `spec_section`/`spec_page`/`spec_pdf_page`/`spec_fulltext_line` | 20/20：节号、印刷页（页脚 `x.y. name | Page N`）、PDF 物理页、fulltext 行号；已程序化核对标题行与页脚。**PDF 页 = 印刷页 + 6** 对 20 条全部成立 |
| 2 | 指令语义 | `docs/instruction_semantics.md` §1 | 20/20，Operation 公式逐条对照原文（ln 1982–2116、3695–3861、3887–4016、4052–4172） |
| 3 | operand 数量、顺序、类型 | manifest `spec_operands`、`dialect_operands_mlir_order` | 20/20。scatter 顺序见 §4 F-01 |
| 4 | 输入/输出矩阵角色 | manifest `spec_operands`（`dst/src+dst` 标注）、`spec_result_regs` | 20/20：zip/unzip 两操作数均为 src+dst；scatter md 为 src+dst |
| 5 | index/scalar/descriptor 类型 | matrix `index_element_dtype`/`scalar_shift_dtype`/`descriptor_encoding`；docs §0、§2 | 索引：低 32 raw bits → U32 → 低 log2(N) 位；shift 标量：X 寄存器低 32 位有符号补码、不读 `amestype`；descriptor：Int32 `0x40000020`、Uint32 `0x00000020`、FP16 `0x14300110`、BF16 `0x20300110`、FP32 `0x20300120`（§2.4.2 Table 3 / §2.4.3 Table 5） |
| 6 | 矩阵元素类型 | matrix `matrix_element_dtype`、`mlir_element_type` | i32/u32/f16/bf16/f32；u32 与 i32 共用 MLIR `i32`，以 descriptor 为键 |
| 7 | 结果元素类型 | matrix `result_dtype` | 与数据类型相同（reduce：`Md[md]`；id：索引以 `Md[md]` 表示）。规范未为 R7 定义独立"累加器类型"（accumulator 概念仅出现在 GEMM，§7） |
| 8 | shape/维度限制 | manifest `shape` | 每操作数恰一个 N×N 逻辑方块（§2.3.2）；zip 的索引局部于方块（p.17 ln478）；packed 见 D-021 |
| 9 | 对齐和 stride/layout | manifest `alignment_stride_layout` | R7 指令只读写 M 寄存器中的整块逻辑方块，**无**子块 stride/对齐约束；内存对齐/stride 属 `mls/mss`，不在本组指令范围 |
| 10 | 重复索引、越界索引 | manifest `index_rule_spec`；docs §1.1/1.6/1.10 | 越界：高位截断（mod N），**永不异常**（原文 "never raises an exception"）。重复：gather 未述（每元素独立，不存在冲突）；scatter **明确**：升序行主序，首个贡献读指令前 md，后续读前一贡献的暂存结果 |
| 11 | 溢出/NaN/Inf/signed zero | manifest `overflow_nan_inf_signed_zero`、`fp_legality_spec` | **仅在规范定义处填写**：zip/unzip 逐位复制保留 NaN payload 与 signed zero；reduce max/min：NaN → canonical qNaN，−0/+0 并列 max 选 +0、min 选 −0；reduce add：实现定义结合树；scatter add：每个二元加法舍入到 `Md[md]`；scatter max：同 reduce max。gather/shift/id：规范未定义 → 记为"未定义"，不推断 |
| 12 | 是否有合法的浮点支持 | matrix `spec_support`；docs §2 | FP32：reduce/scatter/gather/shift/zip 合法，id 不合法；FP16/BF16（本机 unit=32 → packed）：仅 reduce 合法（D-021） |
| 13 | 对应 AME Dialect op | manifest `dialect_op` | `ame.<mnemonic>`，20 个互异；op 与 lowering 的 MLIR 类型见 docs §1 |
| 14 | LLVM intrinsic 名称 | manifest `intrinsic` | `llvm.riscv.ztt.<mnemonic>`，130/130 探针在 lowered.mlir 中出现（`stages.tsv` `intrinsic=YES`） |
| 15 | Buddy 后端匹配/汇编指令 | manifest `i32_buddy_backend`；matrix `buddy_backend` | `buddy-llc -mattr=+m,+xame,+xame-gem5` 生成目标助记符 **130/130 各 1 次**（`stages.tsv` `buddy_insn=1`） |
| 16 | gem5 执行支持证据 | matrix `gem5_runtime`/`gem5_amestatus`/`evidence`；§3 | 106 探针：lower/llc/asm/link/gem5 rc 全 0，`ADP_Stopped_ApplicationExit` ×106，0 trap；`amestatus` 0x1 ×30、0x0 ×76；每次运行 `N=4 UDS=32 owner=0 MS=1` |

未做（按规则）：未修改任何工具链；未运行 Phase 2 的 contract 测试；未创建变异体；未重跑历史批次。

### 数据类型矩阵的五个角色（任务书硬性要求）

| 角色 | 列名 | 本轮取值 |
|---|---|---|
| 1 matrix element dtype | `matrix_element_dtype` | i32, u32, f16, bf16, f32 |
| 2 index element dtype | `index_element_dtype` | gather/scatter：i32（默认行）与 u32（追加 6 行，data=i32）；其余 n/a |
| 3 scalar/shift operand dtype | `scalar_shift_dtype` | shift：规范 = X 寄存器低 32 位有符号补码（固定类型控制标量）；Dialect = MLIR `i64`；其余 n/a |
| 4 descriptor/encoding | `descriptor_encoding` | 上表 5 个 32 位编码（含规范表号） |
| 5 accumulator/result dtype | `result_dtype` | = 数据类型；规范对 R7 无独立累加器类型（已注明） |

规范还定义 Int4/8/16/64/128、FP64、OCP E4M3/E5M2、`*_Sat`、四种舍入模式——**已记录**（`gen_dtype_probe.py` `DTYPES` 含 i8/i16/i64/f64 编码），**未扩大执行范围**。

## 2. 双后端 dtype 能力矩阵（§18 补充）

列：`spec_support, dialect_verifier, lowering_intrinsic, buddy_backend, ruyi_backend, assembler, gem5_runtime, gem5_amestatus, backend_compare, oracle_status`（`data/datatype_support_matrix.csv`）。

### 2.1 编译链（130 探针 = 20 指令 × 5 dtype + 6 gather/scatter × idx u32）

| 阶段 | 结果 | 计数 |
|---|---|---|
| Dialect verifier（`buddy-opt` 无 pass） | `DIALECT_ACCEPTED` | 130/130，rc=0 |
| lowering（`--lower-ame` 管线）→ intrinsic | `LOWER_SUPPORTED` | 130/130，`llvm.riscv.ztt.<op>` 出现 |
| Buddy-LLVM（`buddy-llc`） | `BACKEND_SUPPORTED` | 130/130，目标助记符 ×1 |
| Ruyi-LLVM (XAME)（新 Ruyi `clang -x ir`，同一 `.ll`） | `BACKEND_SUPPORTED` | 130/130，目标助记符 ×1 |
| assembler | 接受 | `buddy.s` → 旧 Ruyi rc=0；`ruyi.s` → 新 Ruyi rc=0，130/130 |
| Buddy `.o` vs Ruyi `.o` | `IDENTICAL` | 130/130（`scripts/compare_backends.py`，自测 12/12，D-025） |

**解释（重要）**：以上"全部接受"**不**说明任何 dtype 被支持。dtype 只以 `msettyp` 的 i64 立即数形式出现在代码中（如 FP32 = `lui a4,0x20300; addi a4,a4,0x120`），verifier/lowering/后端/assembler 没有任何一个阶段把它与指令关联。`DIALECT_ACCEPTED ≠ SPEC_SUPPORTED`（任务书原文）在本机上是 106/106 的直接体现。

### 2.2 FP16 / BF16 / FP32 逐指令族、逐角色

每格：`spec / gem5_runtime`。编译链三列（dialect/lower/buddy/ruyi/asm）对**全部** FP 组合均为 accepted，不再重复。

| 族 | FP16 | BF16 | FP32 |
|---|---|---|---|
| gather（2） | UNSUPPORTED / UN=1（packed） | UNSUPPORTED / UN=1（packed） | SUPPORTED / GEM5_SUPPORTED |
| id（2） | UNSUPPORTED / UN=1（非整数） | UNSUPPORTED / UN=1（非整数） | UNSUPPORTED / UN=1（非整数） |
| shift（2） | UNSUPPORTED / UN=1（packed） | UNSUPPORTED / UN=1（packed） | SUPPORTED / GEM5_SUPPORTED |
| zip/unzip（4） | UNSUPPORTED / UN=1（packed） | UNSUPPORTED / UN=1（packed） | SUPPORTED / GEM5_SUPPORTED |
| reduce（6） | **SUPPORTED**（D-021）/ GEM5_SUPPORTED | **SUPPORTED**（D-021）/ GEM5_SUPPORTED | SUPPORTED / GEM5_SUPPORTED |
| scatter（4） | UNSUPPORTED / UN=1（packed） | UNSUPPORTED / UN=1（packed） | SUPPORTED / GEM5_SUPPORTED |

任务书对 FP 要求的 7 个确认点：

| 确认点 | FP16 | BF16 | FP32 | 证据 |
|---|---|---|---|---|
| 规范是否允许 | 见上表 | 见上表 | 见上表 | docs §2；原文条目 |
| descriptor / element encoding | `0x14300110`（exp 5、mant 10、RNE、Inf=1、Denorm=1、size 16） | `0x20300110`（exp 8、mant 7） | `0x20300120`（exp 8、mant 23、size 32） | §2.4.3 Table 5；与 gem5 `zttDecodeType`（`ztt_conf.isa:726` 起）交叉核对；`msettyp` 立即数在每个探针的 `manual-dialect.s` 中可见：FP16 `lui a4,82688; addi a4,a4,272`（`0x14300<<12 + 0x110`）、BF16 `lui 131840; addi 272`、FP32 `lui 131840; addi 288`；Int32 `lui 262144; addi 32`；Uint32 索引 `addi a0,a0,32` |
| `AME.td`/Dialect ODS 是否支持 | **`EVIDENCE_MISSING`**：Buddy v0.1.9 为二进制发行，本机无 `AME.td` 源；verifier 的接受只能经验性地记录为 `DIALECT_ACCEPTED`（106/106） | 同左 | 同左 | `records/00_baseline_inventory.md` §5；本轮未下载源码（不安装/升级） |
| lowering 是否产生正确 intrinsic | 是（`LOWER_SUPPORTED`） | 是 | 是 | `run/<probe>/lowered.mlir` |
| 后端是否有合法指令选择 | Buddy/Ruyi 均生成目标指令 | 同 | 同 | `run/<probe>/{buddy,ruyi}.s` |
| assembler 是否接受 | 是（两套汇编器 rc=0） | 是 | 是 | `run/<probe>/{buddy,ruyi}_asm.log` |
| gem5 是否正确执行 | **接受性已确认**（UN 位）；数值正确性 `PENDING` → Phase 2/3（D-027） | 同 | 同；另 reduce × FP32 有 18 探针快查的**观测**（§3.3） | `gem5/full/out/<probe>/run.log` |

没有任何一个环节"失败"，因此没有"修改工具链以打通"的诱惑点；但也**没有**任何环节替规范做了 dtype 检查。

## 3. 运行时矩阵（AME-gem5，106 探针）

### 3.1 `amestatus.UN`

| 族 | i32 | u32 | FP16 | BF16 | FP32 | idx u32（data i32） |
|---|---|---|---|---|---|---|
| gather（2） | 0 | 0 | **1** | **1** | 0 | 0 |
| id（2） | 0 | 0 | **1** | **1** | **1** | — |
| shift（2） | 0 | 0 | **1** | **1** | 0 | — |
| zip/unzip（4） | 0 | 0 | **1** | **1** | 0 | — |
| reduce（6） | 0 | 0 | 0 | 0 | 0 | — |
| scatter（4） | 0 | 0 | **1** | **1** | 0 | 0 |

- 对照实验（`gem5/ctrl/`，8 探针）：仅 `msettyp + mls.rm + mss.rm`（无 R7 指令）对 i8/i16/i32/i64/u32/f16/bf16/f32 均不置 UN 且数据原样往返（`OUT0=0x3f803f80`，packed FP16 两个 1.0）→ 矩阵中的 UN **全部由目标指令置位**。
- 与规范层交叉表：`SPEC_SUPPORTED`×`GEM5_SUPPORTED` = 70；`SPEC_UNSUPPORTED`×`UNSUPPORTED(UN=1)` = 30；**反向两格均为 0**。

### 3.2 gem5 模型源码对照（只读，`/home/dw/AME_gem5-ztt/src/arch/riscv/`）

| 族 | 判定代码 | 与规范 |
|---|---|---|
| gather | `ztt_arith.isa:437-439` `destRaw == lhsRaw && !rhsType.isFloating`；`:2369-2380` `fixedSquareOp`：三 pack==1 且索引非 FP | 一致 |
| scatter | `:440-445` `!rhsType.isFloating`；同受 `fixedSquareOp` | 一致（规范对 scatter 也只约束 ms2） |
| reduce | `:446-447` `destType.isFloating == lhsType.isFloating`；unary 路径 `:2291` `squareCount = max(destPack, srcPack)`，无 pack 检查 | 一致（§2.3.2） |
| zip/unzip | `:3067-3069` `MS1==MS2 → IllegalInstFault`；`:3080-3084` 类型不同或 `packFactor != 1 → UN` | 一致 |
| shift | `:2722-2724` 类型不同 → UN；`:2732-2734` pack≠1 → UN | 一致 |
| id | `ztt_mv.isa:202-207` FP 或 N−1 不可表示 → UN | 一致 |

发现并已记录的事实：(a) `amestatus=0x800`，bit0 为 UN，sticky，软件写 0 清除；(b) gem5 解码器枚举名与助记符**交叉**（`decoder.isa:2133-2136`：`ztt_mrowscatadd_ew(ScatterAddCol)`、`ztt_mcolscatadd_ew(ScatterAddRow)`），`zttExecuteScatter` 以 `column` 标志选择 `destRow`/`destCol`（`:2022-2023`、`:2427-2429`）——纯命名约定，行列语义已由 §4 的行为判别实证与规范一致。

### 3.3 reduce × FP 快查（观测，非 contract 测试；D-023、D-026）

18 探针（6 指令 × {FP16, BF16, FP32}），每组 2 个输入、2 个逻辑方块（packed 类型才有方块 1）：

- 输入 A（方块 0）行值 `[1, NaN, −0, +0]`；A 方块 1 行值 `[+0, −0, NaN, 1]`；B（方块 0）行值 `[2, 4, 8, 16]`，B 方块 1 `[16, 8, 4, 2]`。
- 结果：960/960 输出格与规范规则的预期**逐位相同**：含 NaN 的列/行归约 → canonical qNaN（FP16 `7e00`、BF16 `7fc0`、FP32 `7fc00000`）；行归约 add → `4, qNaN, −0, +0`；max/min 的 ±0 并列规则；精确和 30/8/16/32/64。FP32 的"方块 1"（非逻辑方块）保持 dst 初值 0（已记录，不作判定）。`UN=0` ×18。
- **限制**：(1) 加法输入使结合顺序无关（小整数精确和），因此**不能**由此推断 gem5 的 FP 结合顺序；(2) 只覆盖 2 组输入；(3) 运行时 printf 不支持 `%g`（输出 `<fp>`），判定使用十六进制原值。
- `oracle_status` 列保持 `PENDING`。

## 4. 发现

| # | 发现 | 分类 | 处理 |
|---|---|---|---|
| F-01 | **历史手写 scatter 探针操作数互换**：`baseline_snapshot/handwritten_mlir/6.113–6.116*.mlir` 写 `ame.m*scat*.ew %dst, %indices, %values`；规范与 Dialect 的正确顺序均为 `(dst, values, indices)`（D-022，行为判别实证：`mrowscatadd` values_first → row1=0x80、indices_first → row3=0x68；`mcolscatadd` → col1=0x80 / col3=0x68）。历史用例只用 i32，类型层不可见 | 历史证据语义缺陷 | 不改历史文件；Phase 2 重建 scatter 用例按规范顺序；历史 scatter 的 oracle 期望须重审。Phase 0 的"20/20 PASS"对 scatter 4 条的含义因此**收窄**为"按互换语义自洽"，在 Phase 2 报告中更新 |
| F-02 | 工具链零 dtype 检查（§2.1） | 设计事实 | 记录；Phase 2 的 dtype 用例必须由 gem5 `amestatus` 与 oracle 把关，不能靠编译成功 |
| F-03 | reduce × packed 在规范层**允许**（D-021；早先误记为 `SPEC_UNCLEAR`） | 规范解释修订 | 决策已登记，待用户知悉 |
| F-04 | reduce-add FP 结合顺序实现定义 → oracle 约束（D-023） | oracle 设计约束 | Phase 2 用例设计原则 |
| F-05 | 新 Ruyi `llvm-objdump` 拒绝 Buddy `.o`（`.riscv.attributes` 扩展属性）；旧 Ruyi objdump 可读两者 | 环境事实 | 对比器改为不依赖反汇编器（D-025） |
| F-06 | `backend_compare.json` 早先无可复现脚本 → 已替换为 `scripts/compare_backends.py` 并做变异自测 | 过程缺陷已纠正 | 本提交 |
| F-07 | v1 探针集（scatter 顺序错）原样保留于 `_superseded_v1_indices_first/`，其 `scatter×f32 UN=1` 是 gem5 **正确拒绝** FP 索引操作数 | 过程记录 | README 注明不得用于 scatter dtype 状态 |
| F-08 | 运行时 printf 不支持浮点格式（`<fp>`） | 环境事实 | check 程序打印十六进制原值 |
| F-09 | FP 数值正确性在 Phase 1 未系统验证（D-027） | 范围边界 | Phase 2 覆盖点：FP32 全族数值、FP16/BF16 reduce 数值、NaN payload / signed zero 的 zip 逐位保留 |

### 过程差错（如实登记，均未产生提交或对外结论）

1. 生成脚本的 `%` 格式化残留（`%%`、`%(`、`{{`）多次导致生成失败——已加生成后残留断言。
2. `spec_status` 用首字母判浮点，`bf16` 被误判（D-024），由交叉表暴露并修正。
3. reduce 快查脚本三处自伤：`math.h` 在 `-nostdlib` 不可用；`ldexp_` 辅助函数只放进一个模板块；数组扩到 32 后正则删除未生效。最终版本干净（无残留），结果 960/960。
4. `mv m5out-trace m5out` 因目标已存在而嵌套（superseded 目录内），已写哈希 manifest 说明，不影响证据内容。
5. `compare_backends.py` 自测样例字节串手打错一位、期望值写错一处；自测本身把这两处都抓了出来。
6. 多次 `edit` 调用漏 `path` 参数（工具拒绝，无副作用）。

## 5. 未完成事项 / 证据缺口

| # | 缺口 | 影响 | 计划 |
|---|---|---|---|
| P1-1 | Buddy `AME.td`/ODS 源本机不可得 | "ODS 是否支持"只能经验记录 | 保持 `EVIDENCE_MISSING`；不下载 |
| P1-2 | FP32 数值正确性未验证；FP16/BF16 仅 reduce 有观测 | Phase 1 "gem5 是否正确执行"仅完成接受性 | Phase 2/3 |
| P1-3 | zip `ms1==ms2 → Illegal Instruction`、scatter 重复索引的暂存语义、shift 越界零填充：**规范已抄录，行为未测** | 属 Phase 2 contract | Phase 2 |
| P1-4 | 索引 dtype 只测 i32/u32；规范允许任意整数（含 <32 位零扩展） | 覆盖边界 | Phase 2 视范围决定 |
| P1-5 | Phase 0 遗留 G1–G6、G9、G10 仍开 | 见 `00_phase_report.md` §3；G3 对本对比器关闭（D-025） | 各自阶段 |
| P1-6 | 双后端比较每个 dtype 只有一个探针、一个优化级别；`.o` 来源不对称（Buddy asm 经旧 Ruyi 汇编） | 结论限于"指令选择相同" | Phase 4 双后端专项 |

## 6. 新增/修改文件（全部在新工作区；旧项目 0 修改）

- `scripts/`：`gen_dtype_probe.py`、`run_dtype_probe.sh`、`build_gem5_probe.py`、`run_gem5_probe.sh`、`gen_reduce_fp_quickcheck.py`、`build_phase1_data.py`、`compare_backends.py`
- `docs/`：`instruction_semantics.md`、`SPEC_EXTRACT.md`；`_spec_extract/Ztt-v0.6.fulltext.txt`（只读，**不入库**——未公开 ISA 文档全文，与 PDF 同等对待，D-028）
- `data/`：`instruction_manifest.csv`、`datatype_support_matrix.csv`
- `results/phase1_dtype_probe/`：`mlir/`（130，编译矩阵的输入 MLIR）、`run/`（130 × {lowered.mlir, buddy.ll, buddy.s, ruyi.s, *.words, 日志} + `stages.tsv` + `backend_compare.{json,txt}`）、`gem5/{full,ctrl,operand_order,reduce_fp_quickcheck}/`、`gem5/full_src/`（106 个 `.mlir` + `probe_index.json`：v2 重跑时作为 `build_gem5_probe.py --src` 输入的中间目录；**与 `mlir/` 同名文件逐字节相同 106/106**，是"gem5 运行的输入 = 编译矩阵的输入"的实物证据，无独有内容，保留以完整呈现溯源链）、`_superseded_v1_indices_first/`（v1 原样 + README + trace 哈希 manifest）（v1 原样 + README + trace 哈希 manifest）。`.o/.elf/m5out` 由 `.gitignore` 排除（哈希：`backend_compare.json` 记 `.o`/`.ll`；trace 记 manifest）
- `records/`：`decisions.md`（D-021…D-028）、`WORKLOG.md`（追加）、本文件、`01_phase_report.md`（Phase 1 阶段报告）

## 7. 测试数量及状态

| 类别 | 数量 |
|---|---|
| 编译链探针 | 130（全部 rc=0；无 FAIL） |
| gem5 接受性探针 | 106（`ApplicationExit` ×106；`GEM5_SUPPORTED` 76 / `UNSUPPORTED(UN=1)` 30） |
| 对照探针（load/store only） | 8（全部 UN=0） |
| 操作数顺序判别探针 | 12（4 个 scatmax values=7 无判别力，已标注） |
| reduce FP 快查（观测） | 18（960/960 格一致；不记为 PASS） |
| 变异体 / Bug | 0 / 0 |
| FAIL / INCONCLUSIVE | 0 / 0（P1-1 `EVIDENCE_MISSING` 不是 inconclusive） |
| 证据溯源 | gem5 完整矩阵的 106 个 `input.with-ownership.mlir` = `mlir/<探针>.mlir` 在模块闭括号前**插入**固定 11 行 `ame_test_acquire/release`（逐字节重构 106/106）；`gem5/full_src/*.mlir` 与 `mlir/*.mlir` 逐字节相同 106/106 → 编译证据与运行时证据对应**同一份输入** |

## 8. 对旧文件的哈希复核

见 `records/01_phase_report.md` §6（提交前后各一次的 `sha256sum -c` 实际数值）。

## 9. 待用户知悉 / 确认事项

| # | 事项 | 需要 |
|---|---|---|
| B1 | D-021：reduce × FP16/BF16 判为 `SPEC_SUPPORTED`（依据 §2.3.1/§2.3.2），影响 Phase 3 oracle 范围 | 知悉或异议 |
| B2 | D-023：FP reduce-add 的 oracle 只在结合顺序无关的输入上做精确比较 | 知悉或异议 |
| B3 | F-01：历史 scatter 4 条的"20/20 PASS"含义收窄；Phase 2 按规范顺序重建 | 知悉 |
| B4 | D-028：规范全文提取件不入库（与 D-017 同等对待），本地保留只读；`manifest` 的 `spec_fulltext_line`/`spec_pdf_page` 两列在无该文件的克隆中不可复核 | 知悉或异议 |
| B5 | 是否批准进入 **Phase 2**（指令专属测试设计与覆盖点） | 确认 |

## 10. 下一阶段进入条件

- B4 得到人工确认；
- 四个 Phase 1 输出文件存在且与证据一致（`instruction_semantics.md`、`instruction_manifest.csv` 20 行、`datatype_support_matrix.csv` 106 行、本文件）；
- 旧项目哈希复核 rc=0、工具链哈希 rc=0（提交前后各一次）；
- 对比器自测 12/12（`backend_compare.json` `self_test_all_pass: true`）。
