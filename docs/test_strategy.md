# Phase 2 测试策略与逐指令测试计划（R7 · 20 条 Ztt/AME 指令）

状态：Phase 2 完成（设计与证据采集）；**所有用例的 §6 `status` 均为 `INCONCLUSIVE`**——Phase 2 不建 oracle，不得判定 PASS（decisions D-030 / D-035 / D-040）。

| 项 | 值 |
|---|---|
| 用例总数 | **1258**（directed 1120 + constraint-based random 138） |
| 合法性 | LEGAL 1238 · ILLEGAL 20（负向） |
| coverpoint 目录 | **87**（gather 17 · id 5 · shift 11 · zip 12 · reduce 22 · scatter 20 = 87；见 `data/coverage_matrix.csv`） |
| 覆盖 | 87 / 87 `COVERED`，0 `PARTIAL`，0 `NOT_COVERED` |
| 正式运行 | run_id `r7-p2-20261207T032243Z`（`results/phase2_runs/`）；`COMPILED_RUN` 1238 · `UN_OBSERVED` 20 · 0 失败 |
| `gem5_backend` | Buddy-LLVM 1255 · Ruyi-LLVM 3（D-037） |
| 双后端机器码 | 函数级 `IDENTICAL` 1255 · `DIFF_FUNC` 3（D-039，与 D-037 同 3 例） |
| 数据文件 | `data/test_case_manifest.jsonl`（1258 行，§4 全部字段 + §18 全部字段）· `data/coverage_matrix.csv` / `.md` |

配套文件：语义真值 `docs/instruction_semantics.md`；决策 `records/decisions.md`（D-001…D-040）；设计记录 `records/02_test_design.md`；用例规格 `tests/phase2/cases/<族>/<case_id>/case.json`；可执行产物 `input.with-ownership.mlir` + `check.c` + `inputs.json`（同目录）。

---

## 0. 公共约定（适用于所有指令；逐指令差异在各节）

### 0.1 实现参数与合法 dtype（Phase 0/1 结论）

- 目标实现 AME-gem5：**N = 4，AME_NELEM = 16，AME_UNIT_DATATYPE_SIZE = 32**（运行时 `main.c` 校验 `N=4 UDS=32`，1258/1258 通过）。
- 32 位类型 `i32 / u32 / f32` 为**非 packed**；`f16 / bf16` 为 **packed**（pack_factor = 2）。
- 规范写明 "Packed datatypes are unsupported" 的指令：gather / id / shift / zip / unzip / scatter → 在 unit=32 上 **f16/bf16 = `SPEC_UNSUPPORTED`**。
- 归约 6 条**未写**该句，受 §2.3.2 通用操作数形成规则管辖 → **reduce × f16/bf16 = `SPEC_SUPPORTED`**（D-021；一个 packed 寄存器承载 2 个逻辑方块）。
- 规范 §2.4：dtype 不编码在指令中，由 `Md` 类型寄存器（`msettyp`）决定；本工程一律通过 Dialect 的 `!m = !llvm.target<"riscv.ztt.matrix", ElemTy, 4, 4>` 让 `msettyp` 由 lowering 生成，**不手写编码**。

### 0.2 每条指令的 dtype 合法性（Phase 2 实际使用的 tuple）

| 指令族 | i32 | u32 | f32 | f16 | bf16 | 依据 |
|---|---|---|---|---|---|---|
| gather（数据 md/ms1） | ✓ | ✓ | ✓ | ✗ UNSUPPORTED | ✗ UNSUPPORTED | §6.25 / §6.107 "packed unsupported"；md/ms1 同类型 |
| gather / scatter 索引 ms2 | ✓ | ✓ | ✗ **非法**（"shall be an integer datatype"） | ✗ UNSUPPORTED | ✗ UNSUPPORTED | §6.25 / §6.113；D-036 |
| id | ✓ | ✓ | ✗ **非法**（"受支持整数类型且 N-1 可表示"） | — | — | §6.26 / §6.108 |
| shift | ✓ | ✓ | ✓ | ✗ | ✗ | §6.27 / §6.109 |
| zip / unzip | ✓ | ✓ | ✓ | ✗ | ✗ | §6.28–6.111 |
| reduce | ✓ | ✓ | ✓ | **✓** | **✓** | §6.100–6.105；D-021 |
| scatter（md/ms1） | ✓ | ✓ | ✓ | ✗ | ✗ | §6.113–6.116 |

> "✗"（非加粗）= 规范不支持的 tuple，在 unit=32 上**不可由 Dialect 路径单独构造为新的负向**：Phase 1 已有 30 个 packed `UN` 探针覆盖（`results/phase1_dtype_probe/`），Phase 2 不重复（D-034）。

### 0.3 每用例的执行 harness（全部 1258 例相同）

- MLIR：`func.func @probe_<op>`，`ame.msettyp` 建立各操作数的类型寄存器，执行一条目标指令，`mls.rm`/`mss.rm` 装载/写回；ownership helper `ame_test_acquire`（`ame.acquire`）/ `ame_test_release`（`ame.release`）在同一模块（§17）。
- 签名**单一来源** `probe_params()`：操作数顺序 = 规范/Dialect 顺序，输出随后；`check.c` 的调用由同一函数派生（D-038 教训：两者曾分别推导导致指针错位）。
- `check.c` 流程：`acquire` → 打印 owner → `csrw 0x800, zero`（清 UN）→ 调用 probe → `fence` → `csrr amestatus` → `release` → `csrr 0xcc3`（AMEOWN_AFTER）→ 打印 `ACQUIRE owner= / AMESTATUS= / AMEOWN_AFTER= / RELEASE_DONE / OUT<k>= / IN_<ROLE>=`。
- 读 dst 的指令（gather/id/shift/zip/unzip/scatter）out0 **预填 sentinel `0xDEADBEEF`**，以便 Phase 3 oracle 判定"完整写回 / 未写位置"。
- 编译路线（§18 双后端，两条路线都从**同一 `.ll`** 出发）：Buddy-opt lowering → `buddy-translate` → `.ll` →（A）`buddy-llc` → 旧 Ruyi 汇编 → `buddy.o`；（B）新 Ruyi clang `-x ir -O2 -mcmodel=medany` → `ruyi.s` → 新 Ruyi 汇编 → `ruyi.o`。两 `.o` 经 `scripts/compare_backends.py` **段级 + 函数级**对比（D-039）。
- 链接 + gem5：历史 runtime glue（`crt0.S runtime.c main.c trap.S link.ld`，sha256 记入 `run_meta.json`），`gem5.opt --debug-flags=Exec`；每例 `result.json` 记录 §16.2/§17/§18 全部字段。

### 0.4 Phase 2 状态词汇（不与 §6 用例状态混用）

| 字段 | 词汇 | 含义 |
|---|---|---|
| `status`（§6） | `INCONCLUSIVE` | 已执行，**无 oracle 判定**（Phase 3 才判） |
| `phase2_status` | `COMPILED_RUN` | 证据链完整（lower/translate/llc/asm/IR/asm/link/gem5 rc=0，DUT 在轨迹中命中，输入完整，owner 正确）——**不是正确性** |
| | `UN_OBSERVED` | 负向用例观察到 `amestatus.UN = 1`——**不是 PASS** |
| | `COMPILE_FAIL_*` / `LINK_FAIL*` / `RUN_FAIL` / `NOT_RUN` | 失败阶段（本轮 0 例） |
| `legality` | `LEGAL` / `ILLEGAL` | 规范层判定；`UNKNOWN` 本轮无 |

### 0.5 Oracle 方法（Phase 3 实现；此处仅声明每用例的判定方式）

| `oracle_method` | 适用 | Phase 3 判定 |
|---|---|---|
| `EXACT_BITWISE` | id / shift / zip / unzip / reduce(max,min) / reduce-add 整数 / scatter | 参考模型按规范 Operation 逐元素算出期望 **32 位原始位**，与 gem5 `OUT` 逐字精确相等 |
| `FP_ASSOC_SET` | reduce-add × f32/f16/bf16 的 `order_dep` 用例 | 结果 ∈ 所有可能结合树的结果集合（D-023/D-033） |
| `AMESTATUS_ONLY` | 20 个负向用例 | `amestatus == 0x1`（恰 bit0 UN）、md **保持**指令前内容、无 trap、owner 流程正常 |

### 0.6 索引模式（gather / scatter 共用；N = 4，有效索引 2 位）

| 名称 | 16 元素模式（行主序） | 用途 |
|---|---|---|
| `identity` | 每行 `0 1 2 3` | 无重复、正序 |
| `reverse` | 每行 `3 2 1 0` | 无重复、逆序 |
| `all_zero` / `all_max` / `all_two` | 全 0 / 全 3 / 全 2 | 全部索引相同（最小 / 最大 / 中间） |
| `per_line` | 行 i 全为 i | 每行不同索引 |
| `interleave` | `0 2 0 2 / 1 3 1 3 / …` | 交错 |
| `sparse` | `0 0 3 0 / 1 0 0 0 / …` | 稀疏分布 |
| `perm_2_0` | 每行 `2 3 0 1` | 非平凡置换 |
| `dup_pair` | `0 0 1 1` | 两次重复索引 |
| `triple` | `0 0 0 1` | 多次重复索引 |
| `all_to_one` | 全 1 | 所有元素集中到同一目标行/列 |
| `trunc_high` | 高位非零、低 2 位有效 | 高位忽略 |
| `trunc_neg` | 负数（有符号 i32） | 低 32 位按 U32 解释后取低 2 位 |
| `trunc_32` | 仅 u32：`0xFFFFFFFF` 等 | 高位忽略 |

### 0.7 随机用例策略（constraint-based，seed + 最终字节保存）

- 每条指令每 dtype 2–3 例（shift 每方向 2 例/dtype 含 64 位随机标量），共 138 例；`seed` 与 `inputs.json` 最终字节都写入用例目录和 manifest。
- 约束：索引按 `mod 4` 保证可预期重复；数据在 "small" 范围以保持整数精确；shift 标量取 `[-12, 12]` / 32 位 / 64 位三档。

---

## 1. Gather / ID / Shift（`tests/phase2/cases/gather_id_shift/`）

### 1.1 `mcolgather.ew` — §6.25（p.63）· 56 例（directed 47 + random 9）

- **语义**：`D[i,j] = A[i, idx[i,j]]`——索引选**同一行**内的列。
- **Operand**：`md, ms1(data), ms2(indices)`；Dialect `ame.mcolgather.ew dst, src, indices`。
- **dtype 合法性**：`Md[ms1] == Md[md]`（i32/u32/f32）；`Md[ms2]` 整数 i32/u32。packed 全部 UNSUPPORTED。
- **索引形成**：元素低 32 raw bits → U32 → 低 log2(N)=2 位；高位忽略，**永不异常**。
- **Coverpoints（17，全部 COVERED）**：

| coverpoint | 命中 | 说明 |
|---|---|---|
| `IDX_MIN` / `IDX_MAX` | 3 / 3 | `all_zero` / `all_max` × 3 dtype |
| `IDX_ALL_SAME` | 9 | all_zero / all_two / all_max |
| `IDX_ASC` / `IDX_DESC` | 3 / 6 | identity / reverse + perm_2_0 |
| `IDX_INTERLEAVE` / `IDX_SPARSE` | 3 / 3 | 交错 / 稀疏 |
| `IDX_PER_LINE` | 14 | 每行不同索引 |
| `IDX_DTYPE` | 5 | 索引 u32（含 trunc_32）|
| `IDX_TRUNC_HIGH` / `IDX_TRUNC_NEG` | 16 / 4 | 高位忽略（含随机 32 位索引） |
| `SRC_FIRST_LAST` | 3 | 只在首/末位置改变源 |
| `SRC_SPLIT` | 50 | 源值可识别来源（方向对照用） |
| `DST_SENTINEL` | 48 | dst 预填 0xDEADBEEF |
| `DIR_PAIR` | 53 | 与 `mrowgather.ew` 成对 |
| `DTYPE` | 53 | i32 / u32 / f32 |
| `NEG_FP_IDX` | 3 | **负向**：FP 索引 → UN |

- **边界**：NaN payload / signed zero / subnormal 源值（位级搬运）、负源值、首/末元素单点变异、单点非零索引。
- **负向（ILLEGAL，3 例）**：`neg_fp_index`（f32 索引）→ UN=1；`neg_idxdt_i16` / `neg_idxdt_u8`（packed 索引，D-036）→ UN=1。
- **Oracle**：`EXACT_BITWISE`（参考模型 `D[i,j] = A[i, idx[i,j] & 3]`）；负向 `AMESTATUS_ONLY`。
- **不可构造**：f16/bf16 数据（packed）——Phase 1 已覆盖；索引 > 32 位不存在。

### 1.2 `mrowgather.ew` — §6.107（p.145）· 56 例

与 §6.25 **逐字相同**的 dtype 规则与索引形成，仅方向不同：`D[i,j] = A[idx[i,j], j]`（索引选**同一列**内的行）。Coverpoint 命中数与 1.1 完全对称（17 个，53 对 `DIR_PAIR`）。独立用例集，**不与列方向共用 case**。Oracle `D[i,j] = A[idx[i,j] & 3, j]`。

### 1.3 `mcolid.ew` — §6.26（p.64）· 3 例（i32/u32 合法 + f32 负向）

- **语义**：`D[i,j] = j`（列索引），每行 `0 1 2 3`。
- **dtype**：`Md[md]` 必须是受支持整数且 N-1 可表示 → **FP 目的 = SPEC_UNSUPPORTED**（规范明确；Phase 1 矩阵 f16/bf16/f32 均 UN）。
- **Coverpoints（5）**：`VAL_PATTERN`（值模式 0..3）、`DST_SENTINEL`、`DTYPE`（i32/u32）、`DIR_PAIR`（与 mrowid）、`NEG_FP_DEST`（负向）。
- **无输入矩阵**：`input_integrity = N/A_NO_INPUTS`。
- **Oracle**：`EXACT_BITWISE`（`D[i,j] = j` 的 dtype 编码；u32/i32 位相同）。负向 `AMESTATUS_ONLY`。

### 1.4 `mrowid.ew` — §6.108（p.146）· 3 例

`D[i,j] = i`（行索引），其余同 1.3。Coverpoint 5 个，与 mcolid 对称。

### 1.5 `mcolshift.ew.x` — §6.27（p.65）· 45 例（directed 39 + random 6）

- **语义**：`c` = rs1 **低 32 位有符号补码**；`D[i,j] = (0 ≤ j+c < N) ? A[i, j+c] : zero(Md[md])`。**无回绕**。
- **Operand**：`md, rs1(i64), ms2`；Dialect `ame.mcolshift.ew.x dst, shift(i64), src`。rs1 为固定类型控制标量，不读 `amestype`（§6.2.4）。
- **dtype**：`Md[ms2] == Md[md]`；i32/u32/f32。packed UNSUPPORTED。
- **Shift 标量边界（14 个，全部单值命中）**：

| c | 预期 | coverpoint |
|---|---|---|
| `0` | 恒等 | `SHIFT_ZERO` |
| `+1` / `-1` | 最小非零位移 | `SHIFT_MIN_NZ` |
| `+3` / `-3` | 最大合法位移（只剩一条对角线） | `SHIFT_MAX` |
| `+4` / `-4` / `+7` | `|c| ≥ N` → 全零 | `SHIFT_OUT` |
| `INT32_MIN` | `|c| = 2^31` → 全零；同时是最负 c | `SHIFT_INT32_MIN` |
| `INT32_MAX` | 全零 | `SHIFT_LOW32` |
| `2^32 + 1` | 高 32 位忽略 → `c = +1` | `SHIFT_LOW32` |
| `INT64_MAX` | 低 32 位 = `-1` → `c = -1` | `SHIFT_LOW32` |
| `INT64_MIN` | 低 32 位 = `0` → **`c = 0`，恒等**（bit 63 是高位，被忽略）。gem5 实测输出与 `s_0` 逐字相同，与规范一致。此用例的 coverpoint 曾误标为 `SHIFT_OUT + SHIFT_INT32_MIN`，已更正为 `SHIFT_ZERO`（D-041） | `SHIFT_LOW32` + `SHIFT_ZERO` |
| 随机 64 位 | 常量池路径 | `SHIFT_LOW32` |

- **Coverpoints（11，全部 COVERED；命中数见 `data/coverage_matrix.csv`）**：`SHIFT_ZERO` 12 · `SHIFT_MIN_NZ` 25 · `SHIFT_MAX` 14 · `SHIFT_OUT` 39 · `SHIFT_SIGN` 34 · `SHIFT_LOW32` 42 · `SHIFT_INT32_MIN` 6（仅真正的 INT32_MIN）· `SRC_IDENT` 90 · `DST_SENTINEL` 90 · `DTYPE` 90 · `DIR_PAIR` 90。随机用例的 coverpoint 按**实际 c**（low32）分类（builder 内有断言保证 `c==0 ⇔ SHIFT_ZERO`、`|c|≥N ⇔ SHIFT_OUT`）。
- **负向**：无 dtype 负向（唯一非法 tuple 是 packed，Phase 1 已覆盖，D-034）；shift **超范围不是异常**（规范定义为零填充），故无"非法 shift"用例。
- **Oracle**：`EXACT_BITWISE`。
- **后端备注（D-037/D-039）**：3 个随机 64 位标量用例（`i32.random0`、`u32.random0`、`f32.random0`（row 方向））的常量被 llc 放入常量池；Buddy-llc 默认 small code model 生成绝对寻址导致链接 `R_RISCV_HI20 out of range`，这 3 例以 Ruyi 对象链接上 gem5（`gem5_backend=Ruyi-LLVM`），`buddy_link_status=FAIL` 原文保留。函数级机器码对比 `DIFF_FUNC`（各差 1 条寻址指令），其余 1255 例 `IDENTICAL`。

### 1.6 `mrowshift.ew.x` — §6.109（p.147）· 45 例

行方向：`D[i,j] = (0 ≤ i+c < N) ? A[i+c, j] : zero`。Shift 标量边界、coverpoint 与 1.5 对称（11 个，45 `DIR_PAIR`）。后端备注中的 `f32.random0` 属本指令。

---

## 2. Zip / Unzip（`tests/phase2/cases/zip_unzip/`）

### 2.1 公共设计（4 条指令 × 29 例 = 116；directed 23 + random 6 每条）

- **语义**：两个逻辑方块（A = ms1，B = ms2）的列（或行）解交织 / 交织；**每个操作数既是源也是目的**。
  - `mcolunzip.ew`：`ms1[i,j]=A[i,2j]`；`ms1[i,N/2+j]=B[i,2j]`；`ms2[i,j]=A[i,2j+1]`；`ms2[i,N/2+j]=B[i,2j+1]`（`j ∈ [0, N/2)`）
  - `mcolzip.ew`：`ms1[i,2j]=A[i,j]`；`ms1[i,2j+1]=B[i,j]`；`ms2[i,2j]=A[i,N/2+j]`；`ms2[i,2j+1]=B[i,N/2+j]`
  - `mrowunzip.ew` / `mrowzip.ew`：行方向的同一组等式（i ↔ j）。
- **Operand**：`ms1, ms2`（都是 src+dst）；Dialect `ame.mcol{un,}zip.ew dst0, dst1` → `!llvm.struct<(matrix, matrix)>`。
- **dtype**：`Md[ms1] == Md[ms2]`；i32/u32/f32；packed UNSUPPORTED。
- **规范明确的特殊值规则**：按公共 dtype 表示**逐位复制**，"preserves floating-point NaN payloads and signed zeros" → **oracle 比较原始位**，不做 FP 转换（任务书 §4.2.2 要求）。
- **Coverpoints（12 / 指令，全部 COVERED）**：

| coverpoint | 命中 | 说明 |
|---|---|---|
| `SRC_ALL_ZERO` | 3 | 全零 |
| `SRC_CONST` | 3 | 常量（两输入不同常量） |
| `SRC_INC_DEC` | 3 | 递增 / 反向递减（两输入数值范围不重叠） |
| `SRC_EVEN_ODD` | 3 | 偶/奇行列分别不同模式 |
| `SRC_SPLIT` | 13 | 两输入值域不重叠、可识别来源 |
| `SENTINEL_FL` | 3 | 首项 / 末项 sentinel |
| `SAME_VALUE` | 1 | 两输入相同（不同寄存器；仅 i32） |
| `FP_SPECIAL_BITS` | 3 | qNaN / sNaN payload、-0/+0、±Inf、subnormal（f32） |
| `RT_ZIP_UNZIP` | 3（仅 zip 指令） | `zip → unzip` round-trip，i32/u32/f32 各 1 |
| `RT_UNZIP_ZIP` | 3（仅 unzip 指令） | `unzip → zip` round-trip，i32/u32/f32 各 1 |
| `DTYPE` | 29 | i32/u32/f32 |
| `DIR_PAIR` | 25 | row/col 成对 |

- **负向**：无 dtype 负向（D-034）。**`ms1 == ms2` 的 Illegal Instruction 不可经 Dialect 构造**（D-032）——是 Phase 2 的已知缺口，记录于 `records/02_test_design.md`。
- **Oracle**：`EXACT_BITWISE`；round-trip 用例的期望 = 原始输入位。
- **随机用例**：f32 随机 **32 位位模式**（含 NaN/Inf payload），验证位级搬运。

---

## 3. Reduction（`tests/phase2/cases/reduction/`）

### 3.1 公共设计（6 条指令；add 99 例/条，max/min 90 例/条；共 558）

- **语义**：沿列（`.col`，每列一个结果广播到该列）或行（`.row`）归约。
- **Operand**：`md, ms1`；Dialect `ame.mreduce{add,max,min}.{col,row} dst, src`。
- **dtype 规则（规范原文要点）**：
  - 源元素先**转换为 `Md[md]`**；"No semantic-zero term is introduced"——第一个转换后的元素直接初始化结果（→ FP 列 `[-0,-0,-0,-0]` 的和必须是 `-0`；Phase 1 快查实测一致；**Phase 3 oracle 硬约束**）。
  - **FP add**：元素是一棵**实现定义的结合树**的叶子，每个节点加法舍入到 `Md[md]` → 结合顺序实现定义（D-023 / D-033）。oracle：`FP_ASSOC_SET`。
  - **FP max/min**：第一个元素为 fold 种子，其余升序消费；任一 NaN → canonical quiet NaN；`-0/+0` 并列：max 选 `+0`，min 选 `-0`。
  - **整数**：第一个元素初始化，升序消费，**精确**（wrap mod 2^32）。
  - **packed f16/bf16 = SPEC_SUPPORTED**（D-021）：一个寄存器 16 字 = 2 个逻辑方块，逐方块归约。
- **Coverpoints（add 22 / max·min 19，全部 COVERED）**：

| coverpoint | add | max/min | 说明 |
|---|---|---|---|
| `ALL_ZERO` | 7 | 7 | 全零 |
| `ALL_POS` / `ALL_NEG` | 5 / 5 | 5 / 5 | 全正 / 全负 |
| `ALT_SIGN` | 5 | 5 | 正负交替 |
| `CONST` | 5 | 5 | 常量矩阵 |
| `EXT_FIRST` / `EXT_MID` / `EXT_LAST` | 5/5/5 | 5/5/5 | 单个极值位于每线 首/中/末 |
| `EXT_TIE` | 5 | 5 | 每线两个相同极值 |
| `MUT_FIRST_LAST` | 5 | 5 | 首末元素单点变异 |
| `PER_LINE_DIFF` | 51 | 51 | 不同行/列不同结果 |
| `MAG_MIX` | 3 | — | 大幅值与小幅值混合（order_dep） |
| `NEAR_OVERFLOW` | 7 | 7 | 近溢出 / carry_wrap |
| `NEAR_ZERO` | 5 | 5 | 近零 / 次正规 |
| `FP_NAN` | 9 | 6 | qNaN / sNaN |
| `FP_INF` | 9 | 6 | Inf / +Inf 与 -Inf 同线 |
| `FP_SIGNED_ZERO` | 6 | 6 | 全 -0 列、混合符号零 |
| `FP_ORDER_INDEP` | 9 | — | 和与结合顺序无关（精确和） |
| `FP_ORDER_DEP` | 3 | — | 结果依赖结合树（f32） |
| `PACKED_SQ1` | 46 | 40 | f16/bf16 第二个逻辑方块被归约 |
| `DTYPE` | 99 | 90 | i32/u32/f32/f16/bf16 |
| `DIR_PAIR` | 99 | 90 | `.col` ↔ `.row` 成对 |

- **边界**：carry_wrap（整数溢出回绕）、`inf_sum`、`all_neg_zero`、`snan`、大幅/小幅混合。
- **负向**：无（reduce 唯一的不支持 tuple 是不存在的类型组合；所有 5 个 dtype 合法）。
- **Oracle**：max/min → `EXACT_BITWISE`（含 canonical NaN 规则、-0/+0 tie）；add 整数 → `EXACT_BITWISE`；add FP → 精确可表示和 `EXACT_BITWISE`，否则 `FP_ASSOC_SET`。
- **随机用例**：小整数（和精确），10 例/条。

---

## 4. Scatter（`tests/phase2/cases/scatter/`）

### 4.1 公共设计（4 条指令 × 94 例 = 376；directed 88 + random 6）

- **语义（规范 Operation 原文）**：
  - `mrowscatadd.ew md, ms1, ms2`：`D[idx[i,j], j] += A[i,j]`（索引选目的**行**）
  - `mcolscatadd.ew`：`D[i, idx[i,j]] += A[i,j]`（索引选目的**列**）
  - `mrowscatmax.ew` / `mcolscatmax.ew`：同坐标规则，运算为 max
- **Operand**：`md(src+dst), ms1(values), ms2(indices)`；Dialect 顺序与规范**一致**：`ame.m{row,col}scat{add,max}.ew dst, values, indices`（D-022；Phase 1 行为判别探针实测，§3.2）。
- **dtype**：`Md[ms2]` 必须整数（i32/u32）；md/ms1 为 i32/u32/f32；packed UNSUPPORTED。
- **重复索引（规范明确，D-031）**：源元素按**升序逻辑行主序**处理；某坐标的第一个贡献读指令前 md 值，后续贡献读**前一个贡献暂存的结果**；ms1/ms2 全程不变。→ **LEGAL，oracle 精确**（不是 SPEC_UNCLEAR）。FP add：每个二元加法在使用前**舍入到 `Md[md]`**。
- **Coverpoints（add 20 / max 19，全部 COVERED）**：

| coverpoint | 命中(add/max) | 说明 |
|---|---|---|
| `IDX_NO_DUP` | 43 / 43 | identity / trunc_neg（无重复） |
| `IDX_DUP_PAIR` | 14 / 14 | 两次重复 |
| `IDX_DUP_MULTI` | 33 / 33 | triple / all_to_one（多次重复） |
| `IDX_ALL_TO_ONE` | 13 / 13 | 全部集中到同一目标行/列 |
| `IDX_ORDER` | 38 / 38 | 正序 / 逆序 / 交错 / perm_2_0 |
| `IDX_TRUNC` | 21 / 21 | 高位忽略（trunc_high / trunc_neg） |
| `IDX_DTYPE` | 2 / 2 | 索引 u32 |
| `DST_ALL_ZERO` | 23 / 23 | 目标初值全零 |
| `DST_ALL_NONZERO` | 25 / 25 | 目标初值全非零 |
| `DST_MIXED_SIGN` | 29 / 29 | 目标正负混合 |
| `DST_SRC_CMP` | 12 / 11 | 值 < / > / == 目标 |
| `EXT_IN_SRC_DST` | 8 / 8 | 极值分别在输入与目标 |
| `MUT_ONE_ELEM` | 2 / 2 | 单个输入元素改变 (1,1) |
| `STAGED_ORDER` | 11 / 11 | 重复索引的暂存顺序 |
| `FP_ADD_ROUND` | 1 / — | 同一坐标 4 次累加逐步舍入 |
| `FP_NAN` | 1 / 1 | qNaN / sNaN 输入值 |
| `FP_TIE` | 1 / 2 | -0/+0 tie |
| `DTYPE` / `DIR_PAIR` | 91 / 91 | i32/u32/f32；row/col 成对 |
| `NEG_FP_IDX` | 3 / 3 | **负向**：FP 索引 → UN |

- **边界**：`-0 + -0 = -0`、`+0 + -0 = +0`（add）；`max(-0,+0)=+0`、`max(-0,-0)=-0`（max）；同一坐标四贡献 `big, big, 1, -big` 逐步舍入（`1e8+1e8=2e8; 2e8+1→2e8; 2e8-1e8=1e8`）；max 链 `-0, +0, -Inf, +Inf` 在同一坐标；qNaN/sNaN 输入值。
- **负向（ILLEGAL，3 例/指令，共 12）**：`neg_fp_index`；`neg_idxdt_i16` / `neg_idxdt_u8`（packed 索引，D-036）。
- **Oracle**：`EXACT_BITWISE`，参考模型按升序行主序逐贡献模拟（FP add 每步舍入到 f32；max 按规范 NaN/tie 规则）。负向 `AMESTATUS_ONLY`。

---

## 5. 负向用例汇总（20 例，全部 `UN_OBSERVED`，`amestatus == 0x1`）

| 指令 | 用例后缀 | 非法 tuple | 规范依据 | 数量 |
|---|---|---|---|---|
| mcolgather / mrowgather | `neg_fp_index` | f32 索引 | "Md[ms2] shall be an integer datatype" | 2 |
| mcolgather / mrowgather | `neg_idxdt_i16` / `neg_idxdt_u8` | packed 索引 | "Packed datatypes are unsupported"（D-036） | 4 |
| mcolid / mrowid | `neg_fp_dest` | f32 目的 | "Md[md] 受支持整数类型" | 2 |
| scatter ×4 | `neg_fp_index` | f32 索引 | 同 gather | 4 |
| scatter ×4 | `neg_idxdt_i16` / `neg_idxdt_u8` | packed 索引 | 同 gather | 8 |
| **合计** | | | | **20** |

精确清单：`grep '"legality": "ILLEGAL"' data/test_case_manifest.jsonl`。每例 Phase 2 观察：`amestatus == 0x1`（恰 bit0 UN，无其他位）、md 保持指令前内容（sentinel / 设计初值）、无 trap、owner 流程正常。

---

## 6. 已知缺口与 Phase 3 进入条件

### 6.1 Phase 2 未覆盖（有意，已记录）

1. **`ms1 == ms2` zip/unzip Illegal Instruction**：不可经 Dialect 构造（D-032），无 e2e 用例。
2. **shift/zip/reduce 的 packed dtype 负向**：唯一非法 tuple 已由 Phase 1 的 30 个 UN 探针覆盖（D-034），Phase 2 不重复。
3. **trap / early-exit 路径的 ownership 释放**：历史 `trap.S` 不执行 `ame.release`（§17 要求"若不能保证安全释放则标记 pending"）——所有 1258 例无 trap，该项为 **pending**。
4. **oracle 未建**：全部 1258 例 §6 `status = INCONCLUSIVE`。

### 6.2 Phase 3 进入条件（任务书 §4.3）

- 独立参考模型（不依赖 Dialect 产物）覆盖 20 条指令的规范 Operation，含 FP 规则（RNE、canonical NaN、-0/+0、packed f16/bf16 解码）。
- `FP_ASSOC_SET` oracle：枚举结合树集合（D-033）。
- 与 DUT 比较的 harness：读 `result.json` 的 `outs`/`ins_after`，逐字比较，输出 PASS/FAIL/INCONCLUSIVE 并回写 manifest `status`。

---

## 附：coverpoint 命名与命中明细

- 机器可读：`data/coverage_matrix.csv`（87 行：coverpoint_id, family, name, description, cases, cases_legal, cases_illegal, cases_executed, instructions, status, example_cases）。
- 人读：`data/coverage_matrix.md`。
- 目录定义：`src/generators/design_base.py::COVERPOINTS`。
