# R7 指令语义与数据类型支持矩阵 — 规范语义层（Phase 1）

- 规范来源：`baseline_snapshot/docs/Ztt-v0.6.pdf`（Attached Matrix Extension (Ztt) Version v0.6，Built 2026-08-16 07:35:28 UTC，Commit `8d27acd`；203 页；sha256 见 `baseline_snapshot/manifest.sha256`）。文本提取件：`docs/_spec_extract/Ztt-v0.6.fulltext.txt`（pypdf，202 页；`===== PAGE n =====` 标记为 PDF 物理页）。
- **页码约定**：本文引用 `§x.y（p.N）`，其中 `N` 是规范页脚的印刷页码（`<节号>. <名> | Page N`）。对全部 20 条 R7 指令，**PDF 物理页 = 印刷页 + 6**（已逐条核对，见 `data/instruction_manifest.csv` 的 `spec_page` / `spec_pdf_page` / `spec_fulltext_line` 三列）。
- 本文件第 0–2 节只记录**规范层**语义。工具链层（Dialect / lowering / 两个后端 / assembler / gem5）的实测结果在第 3 节和 `data/datatype_support_matrix.csv`、`records/01_spec_and_dtype_review.md`。
- 规范未定义处一律写 `SPEC_UNCLEAR`，不做推断。

## 0. 适用于全部 20 条指令的公共规则

| 主题 | 规范位置 | 要点 |
|---|---|---|
| 数据类型不编码在指令中 | §2.4（p.17） | dtype 由 `Md`/`Ad` 类型寄存器决定，由 `msettyp`/`asettyp` 写入；值 0 = 未初始化 |
| descriptor 编码 | §2.4.1–2.4.3（p.17–19） | 32 位：bit31 custom；整数类 bit30 sign、bit29 sat、bit28:27 rnd、bit8=0、bit7:0 size；FP 类 bit30:26 exp_width、bit25:22 rnd（0000=RNE）、bit21 Inf、bit20 Denorm、bit8=1、bit7:0 size |
| 实现参数 | §4（p.30–35） | `AME_NELEM`、`AME_UNIT_DATATYPE_SIZE` 等由实现定义；**规范不固定 N** |
| packed 判定 | §2.3（p.8） | `sizeof(dtype) < AME_UNIT_DATATYPE_SIZE` 即 packed；pack_factor = unit / sizeof |
| 校验优先级 | §6.1.1（p.39） | ① 状态/所有权 → ② 仅由编码字段决定的约束（**Illegal Instruction**）→ ③ `(操作, dtype)` tuple（不支持 → `amestatus.UN`，不写目的，**不是异常**） |
| tuple 支持 | §6.1.3（p.40）、§2.4.4（p.20） | 软件只能靠运行后读 `amestatus.UN` 发现不支持 |
| 操作数形成 | §2.3.2（p.9–10） | 1D（element-wise）操作：每个操作数恰好一个逻辑方块；zip/unzip 的两个源同时是目的 |
| 控制标量 | §6.2.4（p.36） | shift 的 `.x` 标量是**固定类型控制标量**，不读 `amestype`、不做类型转换 |
| 索引形成 | §6.25 / §6.107 / §6.113–6.116 | 取索引元素**低 32 位原始位**为无符号 U32（窄于 32 位零扩展），再取**低 log2(N) 位**为有效索引；高位忽略，**永不异常** |
| discovery CSR | §3.2（p.22–24） | `amenlen=0xCC0`、`ameudsz=0xCC1`、`ameown=0xCC3`、`amestatus=0x800`（bit0 = UN） |

### 本机实现参数（AME-gem5，运行时实测）

Phase 1 全部 106 个 gem5 探针的 `run.log` 均打印 `N=4 UDS=32`（历史 `isa/main.c` 每次运行校验），与 gem5 源码 `src/arch/riscv/isa.cc:511-512` 一致。

→ **N = 4，AME_NELEM = 16，AME_UNIT_DATATYPE_SIZE = 32**。由此：
- 32 位类型（Int32/Uint32/FP32）：pack_factor = 1，**非 packed**。
- 16 位类型（FP16/BF16/Int16）：pack_factor = 2，**packed** → 规范写明 "Packed datatypes are unsupported" 的指令为 `SPEC_UNSUPPORTED`。
- gather/scatter 有效索引宽度 = log2(4) = **2 位**（索引值 mod 4）。

## 1. 逐条指令

**Operand** 列按规范 Mnemonic 顺序（`md, ms1, ms2`）；**Dialect** 列给出 AME Dialect op 的 MLIR 操作数顺序。

### 1.1 `mcolgather.ew` — §6.25（p.63；PDF p.69）

- **语义**：对每个元素 `(i,j)`，用 `ms2[i,j]` 的索引选取 `ms1` **同一行**的列，写入 `md[i,j]`。
- **Operand**：`mcolgather.ew md, ms1, ms2`（md = 目的/数据；ms1 = 数据源；ms2 = 索引）。
- **Operation**：`D[i,j] = A[i, idx[i,j]]`；`idx[i,j]` = ms2[i,j] 低 32 raw bits → U32 → 低 log2(N) 位。
- **dtype 规则**：`Md[ms1]` 与 `Md[md]` **必须相同**；`Md[ms2]` **必须是整数**；**packed 不支持**。
- **越界索引**：高位截断（mod N），**永不异常**。
- **溢出/NaN/Inf/signed zero**：规范未为该指令定义（纯元素搬运）→ `SPEC_UNCLEAR`（无额外规则）。
- **FP 合法性**：数据操作数为 FP 时规范未禁止（只要求 md/ms1 同类型、非 packed）→ FP32 合法；FP16/BF16 在 unit=32 下因 packed 不合法。
- **Dialect**：`ame.mcolgather.ew dst, src, indices` → `llvm.riscv.ztt.mcolgather.ew`。

### 1.2 `mcolid.ew` — §6.26（p.64；PDF p.70）

- **语义**：向 `md` 每个元素写入其所在**列**的零基索引。`D[i,j] = j`。
- **Operand**：`mcolid.ew md`。
- **dtype 规则**：`Md[md]` **必须是受支持的整数类型，且 N-1 可精确表示**；否则 UN，不写。→ **FP 目的 = `SPEC_UNSUPPORTED`**（规范明确）。
- **Dialect**：`ame.mcolid.ew dst` → `llvm.riscv.ztt.mcolid.ew`。

### 1.3 `mcolshift.ew.x` — §6.27（p.65；PDF p.71）

- **语义**：按标量偏移对**列**做逐元素移位。
- **Operand**：`mcolshift.ew.x md, rs1, ms2`（rs1 = X 整数寄存器，偏移量；ms2 = 源）。
- **Operation**：`c` = rs1 **低 32 位解释为有符号补码**；`D[i,j] = (0 ≤ j+c < N) ? A[i, j+c] : zero(Md[md])`。**无回绕**。
- **dtype 规则**：`Md[ms2]` 与 `Md[md]` **必须相同**；**packed 不支持**。偏移量是**固定类型控制标量，不读 `amestype`**（§6.2.4）。
- **scalar dtype**：规范只定义 X 寄存器低 32 位的有符号解释；Dialect/LLVM 中该操作数为 `i64`。
- **FP 合法性**：`zero(Md[md])` 对 FP 有定义 → FP32 合法；FP16/BF16 因 packed 不合法。
- **Dialect**：`ame.mcolshift.ew.x dst, shift(i64), src` → `llvm.riscv.ztt.mcolshift.ew.x`。

### 1.4 `mcolunzip.ew` — §6.28（p.66；PDF p.72）；`mcolzip.ew` — §6.29（p.67；PDF p.73）

- **语义**：两个逻辑方块（ms1 后接 ms2）的列解交织 / 交织。**每个操作数既是源也是目的**。
- **Operand**：`mcolunzip.ew ms1, ms2` / `mcolzip.ew ms1, ms2`。
- **Operation**（`j ∈ [0, N/2)`）：
  - unzip：`ms1[i,j]=A[i,2j]`；`ms1[i,N/2+j]=B[i,2j]`；`ms2[i,j]=A[i,2j+1]`；`ms2[i,N/2+j]=B[i,2j+1]`
  - zip：`ms1[i,2j]=A[i,j]`；`ms1[i,2j+1]=B[i,j]`；`ms2[i,2j]=A[i,N/2+j]`；`ms2[i,2j+1]=B[i,N/2+j]`
- **dtype 规则**：`Md[ms1]` 与 `Md[ms2]` **必须相同**，不同 → UN，不写。**packed 不支持**。
- **寄存器约束**：`ms1 == ms2` → **Illegal Instruction**（读写任何寄存器之前；§6.1.1 第 2 级）。
- **特殊值**：规范**明确**：按公共 dtype 表示**逐位复制**，"preserves floating-point NaN payloads and signed zeros"。→ FP32 合法；FP16/BF16 因 packed 不合法。
- **Dialect**：`ame.mcolunzip.ew dst0, dst1` / `ame.mcolzip.ew dst0, dst1`，结果 `!llvm.struct<(matrix, matrix)>`。

### 1.5 归约 6 条 — §6.100–6.105（p.138–143；PDF p.144–149）

| 指令 | 节 | 印刷页 | 语义 |
|---|---|---|---|
| `mreduceadd.col` | 6.100 | 138 | 每列求和，广播到该列所有行 |
| `mreduceadd.row` | 6.101 | 139 | 每行求和，广播到该行所有列 |
| `mreducemax.col` | 6.102 | 140 | 每列最大值 |
| `mreducemax.row` | 6.103 | 141 | 每行最大值 |
| `mreducemin.col` | 6.104 | 142 | 每列最小值 |
| `mreducemin.row` | 6.105 | 143 | 每行最小值 |

- **Operand**：`<op> md, ms1`。
- **dtype 规则**：`A_D[i,j]` = `ms1[i,j]` **转换为 `Md[md]`** 后的值。"被接受的精确 tuple 必须定义源→目的的转换以及两个 `Md[md]` 值之间的运算"，否则 tuple 不支持。**"No semantic-zero term is introduced"**——求和**不以语义零作为初值/附加项**：第一个转换后的元素直接初始化结果。（原文措辞更正于 Phase 2：Phase 1 曾直译为"不引入语义零项"，未说明其后果。后果是 FP 列 `[−0,−0,−0,−0]` 的和必须为 `−0`——若实现用 `+0` 作累加初值会得到 `+0`，违反规范。Phase 1 快查中该列实测为 `−0`，与此一致。此条是 Phase 3 oracle 的硬约束。）
- **整数 / 非 FP 目的**：第一个转换后的元素初始化结果，其余按升序索引消费。
- **FP 目的（add）**：转换后的元素是一棵**实现定义的结合树**的叶子；每个树节点相加、舍入到 `Md[md]`、累积状态标志。→ 结合顺序实现定义（oracle 约束见 `records/decisions.md`）。
- **FP 目的（max/min）**：第一个转换后的元素作为 fold 种子，其余升序消费，比较/选择**完全在目的域**。fold 中任一转换值为 NaN → 结果为 `Md[md]` 的 **canonical quiet NaN**。无 NaN 时精确选取；**`-0/+0` 并列：max 选 `+0`，min 选 `-0`**。
- **packed**：这六条的条目**未写** "Packed datatypes are unsupported"，因此受 §2.3.2（p.16）通用操作数形成规则管辖："This rule applies uniformly to both 1D (element-wise) and 2D instructions. For 1D instructions, each operand processes N_sq squares element-wise"；§2.3.1（p.15）："Packed datatypes can be used directly as operands in compute instructions"。§2.3.2 点名的 1D 例外只有 `mpack/munpack` 与四个 zip/unzip。→ **reduce × FP16/BF16 = `SPEC_SUPPORTED`**（一个 packed 寄存器承载 2 个逻辑方块，对每个方块逐元素归约）。判定与替代解释见 `records/decisions.md` D-021。
- **Dialect**：`ame.mreduce{add,max,min}.{col,row} dst, src`。

### 1.6 `mrowgather.ew` — §6.107（p.145；PDF p.151）

- 对每个 `(i,j)`，用 `ms2[i,j]` 选取 `ms1` **同一列**的行：`D[i,j] = A[idx[i,j], j]`。dtype 规则、索引形成、越界行为与 §6.25 **逐字相同**。
- **Dialect**：`ame.mrowgather.ew dst, src, indices`。

### 1.7 `mrowid.ew` — §6.108（p.146；PDF p.152）

- `D[i,j] = i`（行索引）。dtype 规则与 §6.26 相同 → **FP 目的 `SPEC_UNSUPPORTED`**。
- **Dialect**：`ame.mrowid.ew dst`。

### 1.8 `mrowshift.ew.x` — §6.109（p.147；PDF p.153）

- 对**行**移位：`D[i,j] = (0 ≤ i+c < N) ? A[i+c, j] : zero(Md[md])`。dtype 规则与 §6.27 相同。
- **Dialect**：`ame.mrowshift.ew.x dst, shift(i64), src`。

### 1.9 `mrowunzip.ew` — §6.110（p.148；PDF p.154）；`mrowzip.ew` — §6.111（p.149；PDF p.155）

- 行方向的 unzip / zip：`ms1[i,j]=A[2i,j]`；`ms1[N/2+i,j]=B[2i,j]`；`ms2[i,j]=A[2i+1,j]`；`ms2[N/2+i,j]=B[2i+1,j]`（zip 为逆）。规则与 §6.28/6.29 相同。
- **Dialect**：`ame.mrowunzip.ew dst0, dst1` / `ame.mrowzip.ew dst0, dst1`。

### 1.10 scatter 4 条 — §6.113–6.116（p.151–154；PDF p.157–160）

| 指令 | 节 | 印刷页 | ms1 的元素去往 | Operation（规范原文） |
|---|---|---|---|---|
| `mrowscatadd.ew` | 6.113 | 151 | md 的目的**行**（同一列内） | `D[idx[i,j], j] += A[i,j]` |
| `mcolscatadd.ew` | 6.114 | 152 | md 的目的**列**（同一行内） | `D[i, idx[i,j]] += A[i,j]` |
| `mrowscatmax.ew` | 6.115 | 153 | md 的目的**行** | `D[idx[i,j], j] = max(D[idx[i,j], j], A[i,j])` |
| `mcolscatmax.ew` | 6.116 | 154 | md 的目的**列** | `D[i, idx[i,j]] = max(D[i, idx[i,j]], A[i,j])` |

- **Operand**：`<op> md, ms1, ms2`（md = 源+目的；**ms1 = values（A）**；**ms2 = indices（B）**）。A、B 分别是 ms1、ms2 的指令前逻辑方块。
- **dtype 规则**：`Md[ms2]` **shall be an integer datatype**；**packed unsupported**。规范对 scatter **只明确要求 ms2 为整数**，未像 gather 那样写 `Md[ms1] == Md[md]`；md/ms1 之间的转换由 "exact tuple" 定义。
- **重复索引**（规范明确）：源元素按**升序逻辑行主序**处理。某目的坐标的**第一个**贡献读取该坐标的**指令前 md 值**；后续贡献读取**前一个贡献暂存的结果**。ms1/ms2 全程保持指令前值。
- **FP**（规范明确）：
  - add：每个二元加法在结果被后续贡献使用前**舍入到 `Md[md]`**。
  - max：NaN 输入 → `Md[md]` 的 canonical quiet NaN；否则目的当前值与来源值**各自按自身类型解释后**比较；`-0/+0` 并列选 `+0`。
- **越界索引**：同 gather，mod N，永不异常。
- **Dialect**：`ame.m{row,col}scat{add,max}.ew dst, values, indices`——MLIR 操作数顺序与规范 `md, ms1(values), ms2(indices)` **一致**，lowering 按位置映射（第 2 操作数 → ms1，第 3 → ms2）。此顺序已在 AME-gem5 上用行为判别探针实测确认（见第 3.2 节）。

## 2. 数据类型矩阵的规范层结论（数据元素类型；32 位 unit 实现）

| 族 | i32 | u32 | FP16 | BF16 | FP32 | 依据 |
|---|---|---|---|---|---|---|
| gather（2） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_UNSUPPORTED（packed） | SPEC_UNSUPPORTED（packed） | SPEC_SUPPORTED | §6.25/6.107：md/ms1 同类型，packed 不支持 |
| id（2） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_UNSUPPORTED（非整数） | SPEC_UNSUPPORTED（非整数） | SPEC_UNSUPPORTED（非整数） | §6.26/6.108：目的 must be integer |
| shift（2） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_UNSUPPORTED（packed） | SPEC_UNSUPPORTED（packed） | SPEC_SUPPORTED | §6.27/6.109：md/ms2 同类型，packed 不支持 |
| zip/unzip（4） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_UNSUPPORTED（packed） | SPEC_UNSUPPORTED（packed） | SPEC_SUPPORTED | §6.28/6.29：dtype 相同，packed 不支持 |
| reduce（6） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_SUPPORTED（§2.3.2 通用规则允许 packed） | SPEC_SUPPORTED（§2.3.2 通用规则允许 packed） | SPEC_SUPPORTED（FP 规则明确） | §6.100–6.105 无 packed 限制；§2.3.1/2.3.2 |
| scatter（4） | SPEC_SUPPORTED | SPEC_SUPPORTED | SPEC_UNSUPPORTED（packed） | SPEC_UNSUPPORTED（packed） | SPEC_SUPPORTED | §6.113–6.116：packed 不支持；FP 规则明确 |

说明：
1. "SPEC_UNSUPPORTED（packed）"是**实现参数相关**的结论：规范把 packed 与否交给 `AME_UNIT_DATATYPE_SIZE`。本表按本机 unit = 32 填写；在 unit = 16 的实现上 FP16/BF16 将变为规范允许。
2. 规范还定义 Int4/8/16/64/128、FP64、OCP E4M3/E5M2、`*_Sat` 与四种舍入模式（§2.4.2–2.4.3）。本轮**只调查** i32/u32/FP16/BF16/FP32（任务书 Phase 1 范围）；其余类型不扩大执行范围。
3. **索引元素类型**：规范只要求 `Md[ms2]` 为整数；有效索引只看低 32 raw bits 的低 log2(N) 位。i32 与 u32 作为索引在规范层等价。本轮实测 i32、u32 两种索引。
4. **descriptor/encoding**（§2.4.2 Table 3、§2.4.3 Table 5）：Int32 `0x40000020`、Uint32 `0x00000020`、FP16 `0x14300110`、BF16 `0x20300110`、FP32 `0x20300120`（RNE、Inf=1、Denorm=1）。已与 gem5 `zttDecodeType`（`src/arch/riscv/isa/formats/ztt_conf.isa:726-820`）交叉核对。
5. **u32 与 i32 在 MLIR 中共用 `i32` 元素类型**，仅 `msettyp` 的 i64 立即数不同。因此矩阵以 **descriptor** 为键，而不是 MLIR 类型名。

## 3. 实测附注（Phase 1，AME-gem5）

### 3.1 gem5 运行时 dtype 矩阵（`amestatus.UN`，106 探针）

| 族 | i32 | u32 | FP16 | BF16 | FP32 |
|---|---|---|---|---|---|
| gather（2） | ok | ok | UN | UN | ok |
| id（2） | ok | ok | UN | UN | UN |
| shift（2） | ok | ok | UN | UN | ok |
| zip（4） | ok | ok | UN | UN | ok |
| reduce（6） | ok | ok | ok | ok | ok |
| scatter（4） | ok | ok | UN | UN | ok |

索引 u32（data i32）：gather/scatter 6 条全部 ok。

- `ok` = `GEM5_SUPPORTED`（指令执行，`amestatus.UN = 0`）；`UN` = `UNSUPPORTED(UN=1)`。
- **与规范零冲突**：`SPEC_UNSUPPORTED` 的 30 格全部 UN；`SPEC_SUPPORTED` 的 70 格全部 ok（含 reduce × FP16/BF16 这 12 格——规范层依据 §2.3.2 判为支持，见 D-021）。
- **对照实验**：仅 `msettyp + mls.rm + mss.rm`（不含 R7 指令）对 8 种 dtype（含 packed 的 FP16/BF16/i16/i8）均不置 UN 且数据原样往返 → 上述 UN 均由**目标指令**置位，而非 load 阶段。证据：`results/phase1_dtype_probe/gem5/ctrl/`。
- **`ok` 不等于正确**：`UN=0` 只说明 tuple 被接受。reduce × {FP16, BF16, FP32} 另做了一组 18 探针的快查（含 NaN、±0、精确和），32 个输出格全部与规范预期逐位相同；这是观测，不是 Phase 2 的 contract 测试。证据：`results/phase1_dtype_probe/gem5/reduce_fp_quickcheck/`。

### 3.2 scatter 操作数顺序的实测确认

规范 `md, ms1(values), ms2(indices)`。用 dst = 100、values = 7、indices = 1 在 gem5 上判别两种 MLIR 写法：

| MLIR 操作数顺序 | gem5 行为 | 判定 |
|---|---|---|
| `(dst, values, indices)` | mrowscatadd：**row 1** 每格 = 100 + 4×7 = 128；mcolscatadd：**col 1** = 128 | 与规范一致 ✓ |
| `(dst, indices, values)` | mrowscatadd：**row 3** = 100 + 4×1 = 104（ms2 = values = 7 → idx = 7 mod 4 = 3；ms1 = indices = 1 被当作值） | 操作数被交换 ✗ |

scatmax（values = 200）同样：`values_first` → row/col 1 = 200；`indices_first` → 全部不变（idx = 200 mod 4 = 0，max(100, 1) = 100）。

→ **Dialect op `ame.m*scat*.ew` 的操作数顺序是 `(dst, values, indices)`，与规范一致。** 证据：`results/phase1_dtype_probe/gem5/operand_order/`（12 探针，其中 4 个 `values=7` 的 scatmax 探针无判别力——max(100,7) = max(100,1) = 100——判别依据是 4 个 scatadd + 4 个 scatmax(values=200)）。

**由此引出的历史证据问题（登记于 `records/01_spec_and_dtype_review.md` F-01）**：`baseline_snapshot/handwritten_mlir/6.113–6.116` 写的是 `ame.m*scat*.ew %dst, %indices, %values`，即 ms1/ms2 相对规范**交换**。由于历史探针只用 i32（indices 与 values 同类型），这一差异在类型层不可见，但在**语义层**意味着历史 scatter 探针执行的是交换后的运算。Phase 2+ 重建 scatter 用例时必须使用规范顺序，并重新审视历史 scatter 的 oracle 期望。

### 3.3 规范与 gem5 模型的源码级对照（只读）

| 指令类 | gem5 执行模板 | 源码 tuple 判定（`src/arch/riscv/isa/formats/`） | 与规范 |
|---|---|---|---|
| gather | `ZttArithBinaryOp`（`decoder.isa:2125/2128`） | `zttValidateElementwiseTuple`：`destRaw == lhsRaw && !rhsType.isFloating`（`ztt_arith.isa:437-439`）；`fixedSquareOp` 要求三操作数 pack==1 且索引非 FP（`:2369-2380`） | 一致 |
| scatter | `ZttArithBinaryOp`（`decoder.isa:2133-2136`） | `!rhsType.isFloating`（`:440-445`）；同样受 `fixedSquareOp` 约束（`:2369-2380`）。**未检查 `Md[ms1]==Md[md]`**——与规范一致（规范对 scatter 也只要求 ms2 为整数） | 一致 |
| reduce | `ZttArithUnaryNamedOp`（`decoder.isa:2576-2586`）→ unary 路径 | `destType.isFloating == lhsType.isFloating`（`:446-447`）；unary 路径 `squareCount = max(destPack, srcPack)`（`:2291`），**无 pack==1 检查** → 逐 packed 方块执行 | 一致（规范 §2.3.2 允许 packed） |
| zip/unzip | `ZttInPlaceZipOp`（`ztt_arith.isa:3065`） | `ZTT_MS1 == ZTT_MS2` → `IllegalInstFault`（`:3067-3069`）；`zttFirstType != zttSecondType` 或 `packFactor != 1` → UN（`:3080-3084`） | 一致 |
| shift | `ZttAxisScalarOp`（`decoder.isa:2126/2129`；`ztt_arith.isa:2713`） | `zttDestType != zttSrcType` → UN（`:2722-2724`）；`destPack != 1 || srcPack != 1` → UN（`:2732-2734`） | 一致 |
| id | `ZttIndexOp`（`decoder.isa:2631-2632`；`ztt_mv.isa:195`） | `type.isFloating` 或 N−1 不可精确表示 → UN（`ztt_mv.isa:202-207`） | 一致 |

`amestatus` 位 0 置位由 `zttSetUnsupported` 完成（sticky，`amestatus=0x800`；软件写 0 清除）。实现参数：`isa.cc:511-512` `MISCREG_AMENLEN = 4`、`MISCREG_AMEUDSZ = 32`。以上均为**只读**源码核对；gem5 二进制 sha256 与 `records/environment_snapshot.sha256` 一致（`230da6a0…`），未改动。

gem5 内部枚举名与规范助记符的对应为交叉命名（`decoder.isa:2133-2136`：`ztt_mrowscatadd_ew(ScatterAddCol)`、`ztt_mcolscatadd_ew(ScatterAddRow)`、`ztt_mrowscatmax_ew(ScatterMaxCol)`、`ztt_mcolscatmax_ew(ScatterMaxRow)`）。`zttExecuteScatter` 以 `column = (op == ScatterAddCol || ScatterMaxCol)` 决定 `destRow = index` 还是 `destCol = index`（`ztt_arith.isa:2022-2023, 2427-2429`），即 `mrowscat*` 索引选行、`mcolscat*` 索引选列。行列语义**已由 3.2 的探针实证**：`mrowscatadd.ew` 改变 row 1，`mcolscatadd.ew` 改变 col 1，与规范 `D[idx, j]` / `D[i, idx]` 一致。

### 3.4 运行时 printf 限制

`$RUNTIME/runtime.c` 的 printf 不支持 `%g`/浮点转换（输出 `<fp>`）。后续阶段的 check 程序应打印十六进制原值或自行实现整数格式化。
