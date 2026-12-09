# OpenCode 执行任务书：AME R7 指令正确性、边界覆盖与变异测试

- 文档版本：v1.1（保留 v1.0 全部正文并追加增补章节）
- 编写日期：2026-12-03
- 执行对象：OpenCode
- 项目范围：Ztt v0.6 R7 的 20 条 AME 指令
- 工作性质：在现有测试基线上新增测试体系；不替换、不覆盖历史成果
- 首要原则：先审查和记录，再设计和执行；任何环境变更和历史文件修改均禁止

---

## 0. 给 OpenCode 的执行总指令

你需要在现有 AME_Dialect_testing 项目基础上，完成 R7 指令正确性测试体系的增量建设。任务不只是增加若干 MLIR 文件，而是建立一套有规范依据、可复现、可审计的测试流程，至少覆盖：

1. R7 每条指令的操作语义和合法操作数；
2. 指令专属的边界输入与组合场景；
3. 指令支持的数据类型，重点调查 FP16、BF16、FP32；
4. 基于 MutaKernel V2 思路的语义变异测试；
5. 独立参考结果、自动判定、失败用例缩减；
6. 测试过程记录、Bug 归档、覆盖率统计；
7. 新版本独立目录和 Git 版本管理。

**不得把本任务理解为“复制 MutaKernel V2 并安装运行”。** MutaKernel V2 的公开说明明确指出，其现有实现主要面向 PyTorch callable、CUDA/Triton 工作负载，没有现成的 TileLang、RISC-V Tensor 或 AME 后端。本任务只迁移其可复用的方法和实验纪律，AME 的解析、lowering、编译、链接及 gem5 执行仍使用当前已有工具链。

开始时先阅读本文件全部内容。随后按阶段执行。每个阶段完成后先更新记录文件，再继续下一阶段。若发现信息不足、规范未定义、工具链不支持或结果无法判定，必须记录为 `UNKNOWN` / `UNSUPPORTED` / `INCONCLUSIVE`，不得猜测或把它记为 PASS。

## 1. 项目背景与已知基线

### 1.1 当前已完成的 R7 工作

历史工作已完成以下内容（执行时仍须在本机检查文件是否存在，并核对实际路径和哈希，不得仅凭本说明假定文件完整）：

- 20 条 R7 手写 AME Dialect MLIR 正向用例；
- 正向全链路通过记录：`results/manual-dialect-gem5-r7.20261127-042912/`；
- 历史汇总：Total=20、PASS=20、FAIL=0、MISSING=0；
- 手写 Dialect 到 Buddy lowering、LLVM intrinsic、Buddy 后端汇编、AME Clang 汇编、ELF 链接及 AME-gem5 运行的流程；
- AME ownership acquire/release 辅助逻辑；
- 旧的 `pilot/run.sh`、`run_manual_dialect_gem5_r7.sh`、`prepare.py`、`check.c`、`ztt_bridge.c` 及相关 JSON 数据用例；
- 既有负向探针和测试报告（若本机存在，均作为历史证据保留）。

历史 20/20 PASS 只说明当时那批输入、数据类型、工具链和模拟器配置下的用例通过。**不得据此声称已经完成每条指令的全面边界覆盖、所有数据类型验证或变异测试。**

### 1.2 R7 指令清单

按 Ztt v0.6 R7 范围建立 manifest，逐条核对规范名称和操作数：

| 规范条目 | 指令 |
|---:|---|
| §6.25 | `mcolgather.ew` |
| §6.26 | `mcolid.ew` |
| §6.27 | `mcolshift.ew.x` |
| §6.28 | `mcolunzip.ew` |
| §6.29 | `mcolzip.ew` |
| §6.100 | `mreduceadd.col` |
| §6.101 | `mreduceadd.row` |
| §6.102 | `mreducemax.col` |
| §6.103 | `mreducemax.row` |
| §6.104 | `mreducemin.col` |
| §6.105 | `mreducemin.row` |
| §6.107 | `mrowgather.ew` |
| §6.108 | `mrowid.ew` |
| §6.109 | `mrowshift.ew.x` |
| §6.110 | `mrowunzip.ew` |
| §6.111 | `mrowzip.ew` |
| §6.113 | `mrowscatadd.ew` |
| §6.114 | `mcolscatadd.ew` |
| §6.115 | `mrowscatmax.ew` |
| §6.116 | `mcolscatmax.ew` |

规范编号、指令名称、operand 顺序、矩阵维度、索引类型、descriptor 编码及异常行为，均以项目实际使用的 Ztt v0.6 规范文本和当前工具链定义为准。若表中信息与规范不一致，应先记录差异，不要自行修订规范含义。

## 2. 绝对保护规则：不得破坏当前环境和历史版本

### 2.1 禁止事项

未经用户明确批准，不得执行以下操作：

- 不得升级、降级、重装或替换 Buddy、LLVM、Clang、LLD、gem5；
- 不得修改 conda 环境、Python 包、系统包、驱动、PATH、LD_LIBRARY_PATH；
- 不得修改 `.bashrc`、`.profile`、系统配置或现有环境变量持久化配置；
- 不得在原项目中覆盖、删除、重命名历史 `.mlir`、`.json`、脚本、报告、日志、ELF 或结果目录；
- 不得直接修改 `pilot/run.sh`、`run_manual_dialect_gem5_r7.sh`、`prepare.py`、`check.c`、`ztt_bridge.c` 等历史执行文件；
- 不得在现有项目根目录执行可能重写历史 Git 历史的操作，例如 `git reset --hard`、`git clean -fdx`、强制 checkout 或 force push；
- 不得为了让测试通过而修改参考结果、放宽比较容差、跳过失败项或把 inconclusive 改成 pass；
- 不得自动执行 `sudo`、`apt install`、`pip install`、`conda install` 或 `git submodule update`；
- 不得把内部源代码、未公开规范、工具链二进制、日志或凭据上传到未经授权的公共仓库。

若缺少依赖或权限，先记录阻塞原因并停止相应步骤，不要自行修复环境。

### 2.2 新旧版本隔离

先确认原项目绝对路径和 Git 状态。建议在原项目同级新建独立目录，例如：

```text
/home/dw/AME_Dialect_testing/                 # 历史项目：只读基线
/home/dw/AME_Dialect_verification_v2/         # 新工作区：新增内容
```

若同级目录不合适，先提出路径建议并记录，不得直接把新文件写入历史目录。

新工作区必须独立初始化 Git。不得在旧项目中重新 `git init`，不得更改旧仓库 remote、branch 或 commit。

对历史文件的使用方式：

1. 首先生成历史文件清单和 SHA-256；
2. 需要复用的文本测试文件、JSON 输入和脚本，复制到新工作区的 `baseline_snapshot/`，保留原文件名，并在 manifest 记录来源路径、原始 SHA-256、复制后 SHA-256；
3. 历史大体积 ELF、对象文件和 gem5 输出可先只记录路径和 SHA-256，不必重复复制；
4. 对复制到新工作区的基线文件设为只读；如需修改，必须另存为新文件，并在记录中写明 parent file 和变更原因；
5. 旧目录任何文件在执行前后都应保持 SHA-256 不变。

建议新文件命名使用 `v2`、`extended`、`mutation` 或唯一 run ID 后缀。禁止使用原文件名覆盖旧版本。

### 2.3 环境只读检查

第一阶段只采集信息，不安装或改动任何内容。记录：

- OS、kernel、CPU；
- Python 版本和当前解释器路径；
- 当前 conda 环境名称（如有）；
- `BUDDY_BIN`、`RUYI_CLANG`、`AME_GEM5`、`GEM5_BIN` 的实际值；
- `buddy-opt --version`、`buddy-translate --version`、`buddy-llc --version`（若工具支持）；
- Clang、LLD、llvm-objdump 版本；
- gem5 版本；
- 当前项目 Git commit、branch、dirty 状态；
- 关键工具的绝对路径和 SHA-256；
- 测试 profile、`-march`、`-mabi`、`-mattr` 和 gem5 配置参数。

只允许执行只读命令，例如 `pwd`、`git status`、`git rev-parse`、`which`、`command -v`、`--version`、`sha256sum`、`find`、`grep`、`sed`、`cat`。运行测试前须确认命令不会覆盖旧结果。

## 3. 方法依据及迁移原则

### 3.1 MutaKernel V2：主要变异测试参考

仓库：

- https://github.com/ZIYUANLI-star/MutaKernel_v2
- 本任务调研时检查的 `main` commit：`693e407893c0ffb66dc1fb4661dea6e02506be77`
- 重点文件：`README.md`、`docs/BACKEND_ADAPTATION.md`、`src/stress/policy_bank.py`、`src/stress/policy_metadata.py`、`src/experiments/contract.py`、`src/mutengine/equivalent_detector.py`、`src/cse/verdict.py`

可迁移的方法：

1. **Contract-aware validation：** 先定义合法输入、支持的数据类型、shape、layout、执行配置和 oracle，再执行比较；
2. **Controlled mutation probes：** 对目标语义构造受控错误变体，观察测试能否检测；
3. **Stress input construction：** 用有目标的输入分布，而不是只依赖普通随机数；
4. **Counterexample search：** 对存活变异体寻找能够区分正确语义与错误语义的输入；
5. **Equivalent-mutant handling：** 不把语义等价或不可判定的变异体错误计入普通存活/杀死统计；
6. **Reproducible records：** 记录源码哈希、contract、测试 ID、工具版本、输入数据、执行结果和成本。

MutaKernel V2 当前不是 AME 后端。它面向 PyTorch callable 和 CUDA/Triton 工作负载；其 Backend Adaptation 文档明确说明没有现成的 TileLang、RISC-V Tensor 或 AME driver。因此：

- 不要把 MutaKernel V2 安装进当前 AME 环境；
- 不要假定其 CUDA/Triton mutation parser 可以解析 AME MLIR；
- 不要直接复制其 GPU worker 或修改其核心代码来适配；
- 只迁移测试思想、contract、变异分类、输入压力策略、结果判定和证据记录；
- AME 执行适配器使用现有 Buddy / AME Clang / gem5 工具链，独立实现并单独测试。

MutaKernel V2 的五维压力思路包括 value、dtype、config、repeated-run、training stress。对 AME 的适配不是照搬五维名称：

| MutaKernel 维度 | AME 中的处理 |
|---|---|
| Value | 迁移：数值分布、索引分布、稀疏/稠密、极值、边界位置 |
| Dtype | 迁移：先按规范确认支持，再测试 FP16/BF16/FP32 及整数类型 |
| Config | 迁移：合法矩阵 shape、descriptor、stride/layout、编译 profile、配置组合 |
| Repeated-run | 迁移：重复执行、ownership acquire/release、状态残留和确定性 |
| Training stress | 不适用时不迁移；AME ISA 测试不能为了凑维度而引入 ML 训练模式 |

MutaKernel V2 的 `policy_bank.py` 提供了可借鉴的输入策略，例如 `large_magnitude`、`near_overflow`、`near_zero`、`denormals`、`all_negative`、`all_positive`、`mixed_extremes`、`alternating_sign`、`sparse`、`uniform_constant`、`structured_ramp`、`boundary_last_element`、`head_heavy`、`tail_heavy`、`reduction_adversarial` 等。迁移时必须根据 AME 指令语义重写生成器，不能照搬 CUDA tensor 假设，也不能把所有策略应用于所有指令。

### 3.2 RVVTS：指令生成、负向测试、失败隔离

论文：

Manfred Schlägl and Daniel Große, “Single Instruction Isolation for RISC-V Vector Test Failures,” ICCAD 2024, DOI: 10.1145/3676536.3676755.

- 论文：https://ics.jku.at/files/2024ICCAD_Single-Instruction-Isolation-for-RISC-V-Vector-Test-Failures.pdf
- 项目：https://github.com/ics-jku/RVVTS

迁移方法：

- grammar/constraint-guided test generation；
- positive 与 negative testing 分开；
- functional coverage 记录；
- Single Instruction Isolation；
- Code Minimization：失败后缩减为最小可复现指令和输入。

AME 适配：

- 以一条 AME 指令为最小测试主体，先单指令测试，再做必要的组合测试；
- 失败时保留 ownership、load/store、descriptor 等必要前置条件，删除无关操作；
- 对失败矩阵、索引和标量逐步缩减；
- 将非法 MLIR、合法 MLIR 但后端不支持、运行时异常分开记录。

### 3.3 RISC-V Architectural Certification Tests：规范到覆盖点

- 仓库：https://github.com/riscv/riscv-arch-test
- Test Plan：https://riscv.github.io/riscv-arch-test/ctp.html

迁移方法：

- 从规范中的 normative requirement 提取 coverpoint；
- 每个 coverpoint 关联至少一个测试；
- 每个测试声明实际命中的 coverpoint；
- 使用自检测试和独立 expected value；
- 覆盖率报告说明哪些条件被执行，哪些仍未覆盖。

注意：覆盖点被命中不等于结果正确；PASS 和 coverage 必须同时报告。ACT 的认证测试也不是完整的设计验证。本任务只借鉴规范驱动覆盖方法，不声称 R7 测试构成 RISC-V 官方认证。

### 3.4 MicroTESK：约束随机与组合测试生成

论文：

A. Kamkin et al., “Test Program Generator MicroTESK for RISC-V,” IEEE MTV 2018, DOI: 10.1109/MTV.2018.00011.

链接：https://ieeexplore.ieee.org/abstract/document/8746054

迁移方法：

- 用指令语义和操作数约束生成合法测试；
- 采用 directed、random、combinatorial 三类生成方式；
- 先定义覆盖目标，再生成输入；
- 对合法参数空间使用约束随机，避免生成大量无效测试。

### 3.5 FP-RVVTS：浮点指令验证方法

参考：

Katharina Ruep, Manfred Schlägl and Daniel Große, “FP-RVVTS: Sail-guided Verification of RISC-V Floating-Point Implementations,” FDL 2026.

项目和论文信息：https://github.com/ics-jku/RVVTS

迁移方法：

- 浮点语法/格式感知测试数据；
- 参考模型与 DUT 差分比较；
- 浮点特殊值和舍入语义检查；
- 单指令隔离和失败缩减。

限制：FP-RVVTS 面向 RISC-V F/D/Zfh，不等于 AME 自动支持 FP16/BF16/FP32。AME 每条指令的类型支持必须从 Ztt 规范、AME Dialect 定义、LLVM intrinsic 和后端实现分别核实。

## 4. 阶段化执行计划

OpenCode 必须按顺序推进。每阶段完成后更新日志和报告，禁止一次性生成大量代码后再补记录。

### Phase 0：只读盘点和基线冻结

任务：

1. 确认原项目路径、Git 状态、旧文件清单；
2. 找出 20 条 R7 手写 MLIR、JSON 用例、历史运行脚本、历史结果和报告；
3. 记录历史 20/20 gem5 run 的目录、summary 和证据文件；
4. 采集当前工具链版本和环境变量；
5. 对所有要复用的历史源文件计算 SHA-256；
6. 创建独立新工作区和 `baseline_snapshot/`；
7. 验证旧文件哈希未变化。

输出：

- `records/00_baseline_inventory.md`
- `records/environment_snapshot.json`
- `baseline_snapshot/manifest.sha256`
- `records/00_phase_report.md`

Phase 0 未完成前，不得运行新测试，不得安装依赖，不得创建变异体。

### Phase 1：规范语义与数据类型支持矩阵

逐条检查 20 条指令，至少记录：

- 规范编号和原文位置；
- 指令语义；
- operand 数量、顺序、类型；
- 输入矩阵和输出矩阵角色；
- index/scalar/descriptor 的类型；
- 矩阵元素类型；
- 结果元素类型；
- shape/维度限制；
- 对齐和 stride/layout 限制；
- 重复索引、越界索引的规范行为；
- 溢出、NaN、Inf、signed zero 等行为（仅在规范定义时填写）；
- 是否有合法的浮点支持；
- 对应 AME Dialect op；
- LLVM intrinsic 名称；
- Buddy 后端匹配/汇编指令；
- gem5 执行支持证据。

数据类型矩阵必须区分以下角色，不可只列一个“dtype”字段：

1. matrix element dtype；
2. index element dtype；
3. scalar/shift operand dtype；
4. descriptor/encoding；
5. accumulator/result dtype（仅适用于规范定义该概念的操作）。

至少调查 `i32`、`u32`、FP16、BF16、FP32。若规范或工具链还定义其他类型，也记录，但不擅自扩大本轮执行范围。

每个 dtype/指令组合使用以下状态之一：

- `SPEC_SUPPORTED`：规范明确支持；
- `SPEC_UNSUPPORTED`：规范明确不支持；
- `SPEC_UNCLEAR`：规范文本无法确认；
- `DIALECT_ACCEPTED`：Buddy Dialect verifier 接受；
- `LOWER_SUPPORTED`：lowering 生成预期 intrinsic；
- `BACKEND_SUPPORTED`：后端能生成目标指令；
- `GEM5_SUPPORTED`：当前 gem5 能执行；
- `PASS`：在明确 contract 下运行结果通过；
- `FAIL`：有可复现的语义差异；
- `INCONCLUSIVE`：环境、oracle 或执行原因无法判定。

不得把 `DIALECT_ACCEPTED` 等同于 `SPEC_SUPPORTED`，也不得把编译成功等同于运行正确。

对 FP16/BF16/FP32，必须分别确认：
- 数据类型在规范中是否允许；
- 对应 descriptor/element encoding；
- `AME.td`/Dialect ODS 是否支持；
- lowering 是否产生正确 intrinsic；
- 后端是否有合法指令选择；
- assembler 是否接受；
- gem5 是否正确执行。

如某一环节失败，记录失败阶段，不要修改工具链以“打通”支持。

输出：

- `docs/instruction_semantics.md`
- `data/instruction_manifest.csv`
- `data/datatype_support_matrix.csv`
- `records/01_spec_and_dtype_review.md`

### Phase 2：指令专属测试设计和覆盖点

为每条指令建立 test plan。不能只套一个通用矩阵模板。

每条测试用例至少包含：

- `case_id`
- `instruction`
- `spec_section`
- `operand_contract`
- `dtype`
- `shape`
- `layout`
- `input_generation_policy`
- `seed`
- `boundary_category`
- `expected_behavior`
- `oracle_method`
- `coverpoints`
- `legality`（LEGAL / ILLEGAL / UNKNOWN）
- `priority`
- `status`

先实现 directed cases，再实现 constraint-based random cases。对合法组合采用 pairwise/covering-array 降低组合爆炸；对关键边界条件必须单独保证命中。每个随机用例保存 seed 和最终输入字节，确保可以复现。

#### 4.2.1 Gather / ID / Shift

指令：

- `mcolgather.ew`
- `mrowgather.ew`
- `mcolid.ew`
- `mrowid.ew`
- `mcolshift.ew.x`
- `mrowshift.ew.x`

建议 coverpoints（先根据规范判定合法性）：

- 索引最小合法值、最大合法值；
- 全部索引相同；
- 索引正序、逆序；
- 索引交错、稀疏分布；
- 每行/列使用不同索引；
- 只在第一个或最后一个位置改变输入；
- shift=0、最小非零 shift、最大合法 shift；
- shift 超出合法范围的负向输入（仅当规范/工具接口允许构造并能定义预期行为时）；
- 目标矩阵预填非零 sentinel，检查未写位置/完整写回语义；
- row/column 方向对照；
- 不同支持 dtype。

对 `mcolid.ew` / `mrowid.ew`，确认 index/id 输出的元素类型是否固定，不要假定它们支持 FP dtype。对 gather，区分被搬运数据的 dtype 和索引矩阵 dtype。

#### 4.2.2 Zip / Unzip

指令：

- `mcolzip.ew`
- `mcolunzip.ew`
- `mrowzip.ew`
- `mrowunzip.ew`

建议 coverpoints：

- 输入矩阵使用不对称、可识别来源的值；
- 偶数/奇数行列分别使用不同数值模式；
- 两个输入矩阵数值范围不重叠；
- 全零、常量、递增、反向递减；
- 第一项/最后一项 sentinel；
- row 与 column 方向差异；
- `zip -> unzip` round-trip；
- `unzip -> zip` round-trip（仅当语义和数据布局定义支持）；
- 所有规范支持的 dtype。

对于纯排列/搬运类操作，如果规范定义为位级搬运，应优先比较原始 bit pattern，而不是先转 FP32 再比较。NaN payload、signed zero 等检查必须依据规范是否要求保留。

#### 4.2.3 Reduction

指令：

- `mreduceadd.col`
- `mreduceadd.row`
- `mreducemax.col`
- `mreducemax.row`
- `mreducemin.col`
- `mreducemin.row`

建议 coverpoints：

- 全零；
- 全正数；
- 全负数；
- 正负交替；
- 常量矩阵；
- 单个最大值/最小值分别位于首、中、末位置；
- 多个相同最大值/最小值；
- 首元素/末元素单点变异；
- 不同 row/column 使用不同结果；
- 大幅值与小幅值混合；
- 近溢出、近零、次正规数；
- FP NaN/Inf/signed-zero 仅在规范有定义时；
- row/column reduction 方向对照；
- dtype 与 accumulator/result 类型组合。

浮点加法归约可能受到运算顺序影响。必须先确认 Ztt 对精度、累加方式和舍入的规定。若规范允许多种结果，不得用过窄容差误报。若规范要求确定结果，应采用与规范一致的独立 oracle。

#### 4.2.4 Scatter

指令：

- `mrowscatadd.ew`
- `mcolscatadd.ew`
- `mrowscatmax.ew`
- `mcolscatmax.ew`

建议 coverpoints：

- 无重复索引；
- 两次重复索引；
- 多次重复索引；
- 所有输入集中到同一目标行/列；
- 索引正序、逆序、交错；
- 目标矩阵初值全零；
- 目标矩阵初值全非零；
- 目标矩阵正负混合；
- 输入值与目标初值大小关系；
- 最大值/最小值分别在输入和目标矩阵；
- 单个输入元素改变；
- row/column 方向对照；
- dtype 与运算结果类型组合。

重复索引场景必须依据规范定义累积/冲突语义。若规范未定义并发冲突顺序，不得假定固定执行顺序；将该场景列为 `SPEC_UNCLEAR`，先做规范澄清。

输出：

- `docs/test_strategy.md`
- `data/coverage_matrix.csv`
- `data/test_case_manifest.jsonl`
- `records/02_test_design.md`

### Phase 3：独立参考模型与 Oracle

为每条指令建立独立 reference semantics。参考模型不得简单调用相同的 AME intrinsic 或复制 DUT 输出。

建议：
- 使用 Python/NumPy 或纯 Python 逻辑实现 4×4 矩阵语义；
- 参考模型按规范描述实现 row/column、index、shift、zip/unzip、reduction、scatter；
- 参考模型需单元测试；
- 输入和输出保留 dtype、shape、layout、raw bytes；
- 记录 oracle 版本和 SHA-256；
- 对每个 case 保存 expected output。

比较策略：

1. 整数结果：按规范使用精确比较；
2. 纯搬运/排列：若规范保证 bit-preserving，按原始 bit pattern 比较；
3. 浮点算术：采用规范允许的数值语义和按 dtype 配置的容差；
4. NaN/Inf/signed-zero：单独比较位置、符号和规范要求的行为；
5. 不得将所有输出统一转换成 FP32 后再比较；
6. 不得未经论证地套用 MutaKernel 的 PyTorch 默认 tolerance；
7. 参考模型无法表达规范语义时，case 标记 `INCONCLUSIVE` 并记录原因。

浮点容差必须记录来源：规范要求、硬件/指令定义、已批准的数值误差预算或独立参考模型分析。不可仅为消除 FAIL 而调大容差。

输出：

- `src/reference/`
- `tests/reference/`
- `docs/oracle_policy.md`
- `records/03_oracle_validation.md`

### Phase 4：输入压力测试与数据类型测试

基于 MutaKernel V2 的 stress-policy 思路，针对 AME 指令实现独立策略库。

可选 value policies：

- `zero`
- `one`
- `all_positive`
- `all_negative`
- `alternating_sign`
- `uniform_constant`
- `structured_ramp`
- `reverse_ramp`
- `sparse`
- `dense_nonzero`
- `large_magnitude`
- `near_overflow`
- `near_zero`
- `denormals`
- `mixed_extremes`
- `head_heavy`
- `tail_heavy`
- `boundary_first_element`
- `boundary_last_element`
- `reduction_adversarial`
- `index_all_zero`
- `index_max_legal`
- `index_repeated`
- `index_reverse`
- `index_random_legal`
- `scatter_collision_heavy`

策略必须按指令语义选择。举例：
- gather 优先索引边界、重复索引、反序索引；
- reduce 优先全正/全负、正负交替、极值位置变化、混合幅值；
- scatter 优先碰撞密度、目标初值和索引排列；
- zip/unzip 优先可识别排列和 round-trip；
- ID 优先检查输出索引值和完整写回。

数据类型执行顺序：

1. 先完成 Phase 1 的支持性矩阵；
2. 只对 `SPEC_SUPPORTED` 的 dtype 执行正常正向语义测试；
3. 对规范明确不支持的 dtype，可执行有限负向 verifier/backend 检查，但不得将其记为语义 FAIL；
4. 对规范未明确的 dtype，暂停正式判定并记录；
5. 对每个受支持 dtype 分别记录 Dialect、lowering、backend、assembler、ELF、gem5 各阶段结果；
6. FP16、BF16、FP32 不能互相替代；分别记录 descriptor/encoding 和 oracle；
7. 如果 gem5 不支持某 dtype，记录 `GEM5_UNSUPPORTED`，不要改 gem5 或工具链来强行支持。

输出：

- `src/generators/`
- `tests/dtype/`
- `data/datatype_support_matrix.csv`
- `records/04_stress_and_dtype_runs.md`

### Phase 5：语义变异测试（Mutation Testing）

这是本任务重点。必须区分两件事：

- **输入变异 / Stress testing：** 改变合法输入数据，寻找边界输入；
- **语义变异 / Mutation testing：** 构造已知错误的语义变体，验证现有测试集能否识别错误。

仅有输入随机化，不得称为 mutation testing。

#### 5.1 变异测试安全边界

第一轮只允许在新工作区生成独立的 mutant case、mutant reference model 或 mutant MLIR 副本。禁止修改：

- Buddy / LLVM / Clang / gem5 源码或二进制；
- 当前 AME 后端 TableGen、Dialect ODS、lowering 源码；
- 历史正确 MLIR 和 JSON；
- 历史 reference model 和历史结果。

变异对象应为新工作区中的测试语义层副本。若后续确需对真实后端实现注入 fault，必须先单独提出方案，明确源代码分支、编译隔离环境、回滚方式和用户批准；不得在当前工具链上直接打补丁。

#### 5.2 R7 专属语义变异算子目录

每个变异算子必须有唯一 ID、定义、适用指令、预期影响、合法性检查和示例。先实现小而可靠的变异算子，不要追求变异数量。

| Mutant ID | 变异类型 | 适用指令 | 示例错误语义 |
|---|---|---|---|
| M-AXIS-01 | row/column axis swap | row/column 对应的 gather、ID、zip/unzip、reduce、scatter | 将按行操作错误地按列执行 |
| M-INDEX-01 | index off-by-one | gather、scatter | 合法索引整体偏移 1 |
| M-INDEX-02 | index reverse | gather、scatter | 将索引顺序反转 |
| M-INDEX-03 | index source swap | gather/scatter | 误用另一索引输入 |
| M-SHIFT-01 | shift direction swap | col/row shift | 左/右或前/后方向相反（按规范术语定义） |
| M-SHIFT-02 | shift amount off-by-one | col/row shift | shift 值加 1 或减 1 |
| M-SHIFT-03 | shift fill mutation | col/row shift | 越界填充值错误 |
| M-ZIP-01 | even/odd order swap | zip/unzip | 奇偶行/列顺序颠倒 |
| M-ZIP-02 | source matrix swap | zip | 两个输入来源交换 |
| M-ZIP-03 | output destination swap | unzip | 两个输出矩阵交换 |
| M-RED-01 | reduction axis swap | reduce | row 与 column 方向互换 |
| M-RED-02 | reduction operator swap | reduceadd/max/min | add、max、min 之间错误替换 |
| M-RED-03 | omit first/last element | reduce | 归约漏掉首元素或末元素 |
| M-RED-04 | wrong initialization | reduce | max/min 初值错误 |
| M-SCAT-01 | scatter accumulation to overwrite | scatadd | 将累加错误地变成覆盖 |
| M-SCAT-02 | scatter max to min | scatmax | max 语义错误替换为 min |
| M-SCAT-03 | collision dropped | scatter | 重复索引时丢失一个或多个贡献 |
| M-SCAT-04 | scatter axis swap | row/column scatter | 行列索引解释互换 |
| M-DTYPE-01 | descriptor/type mismatch | 所有适用指令 | 元素类型 descriptor 错误 |
| M-DTYPE-02 | accumulator precision downgrade | 算术指令且规范允许区分时 | 使用错误累加精度 |
| M-STORE-01 | wrong output pointer | 多输出指令 | 输出写入目标交换 |
| M-STORE-02 | missing output store | 所有有输出指令 | 省略一个输出写回 |

上述是候选 fault model，不代表每个变异都一定合法、可编译或在规范中有定义。每个 mutant 必须先经过：
1. 变异前后 diff 审查；
2. 语法/verify；
3. 变异有效性检查；
4. 运行可达性检查；
5. 与原语义非等价性论证。

若变异后 MLIR 无法解析或后端无法编译，归类为 `STILLBORN`，不能算作测试集成功杀死的 mutant。若变异语义与原始语义等价，归类为 `EQUIVALENT`，不进入 mutation score 分母。若无法判断等价性，归类为 `UNRESOLVED`。

#### 5.3 变异体结果分类

每个 mutant 至少使用以下状态：

- `KILLED`：正确基线在合法输入上通过，且该测试输入使有效 mutant 与规范 oracle 产生明确不符合规范的结果；
- `SURVIVED`：mutant 可执行，测试集已执行，但未检测到差异；
- `STILLBORN`：mutant 无法通过语法、verify、编译或构造有效测试；
- `EQUIVALENT`：有充分证据表明 mutant 与原语义等价；
- `INCONCLUSIVE`：环境故障、超时、oracle 不确定、模拟器不支持或证据不完整；
- `INVALID_INPUT`：该 case 不满足已冻结的合法输入 contract；
- `BASELINE_FAIL`：未变异的正确基线本身未通过 oracle。

只有有效、非等价、可执行的 mutant 可以进入 mutation score 的分母。建议报告：

`Mutation Score = KILLED / (KILLED + SURVIVED)`

并同时报告 `STILLBORN`、`EQUIVALENT`、`UNRESOLVED`、`INCONCLUSIVE` 的数量。禁止把 STILLBORN 或 INCONCLUSIVE 算作 KILLED。

#### 5.4 三方对照判定（借鉴 MutaKernel V2）

对每个合法测试输入，记录：

- A：未变异基线是否符合独立规范 oracle；
- B：mutant 是否符合独立规范 oracle；
- C：基线与 mutant 的输出是否逐位相同（NaN-aware，保留 dtype/shape）。

解释：

| A | B | C | 结论 |
|---|---|---|---|
| PASS | FAIL | 任意 | `SPEC_VIOLATION`：有效 mutant 被测试区分 |
| PASS | PASS | false | `EXACT_DIVERGENCE_ONLY`：两者不同，但在 oracle contract 下均通过；需调查 |
| PASS | PASS | true | `INDISTINGUISHED`：当前输入未区分两者，不等于全局等价 |
| FAIL | FAIL | 任意 | `INVALID_INPUT` 或 `BASELINE_FAIL`，检查输入/基线 |
| FAIL | PASS | 任意 | `ACCIDENTAL_REPAIR`：原基线失败而 mutant 通过，不能算正常 kill |
| 任意 | INCONCLUSIVE | 任意 | `INCONCLUSIVE` |

不要把单个输入上的 `INDISTINGUISHED` 直接宣布为 `EQUIVALENT`。等价性需要静态证明或足够强的语义分析。

#### 5.5 变异测试如何证明测试方案有效

至少执行以下检查：

1. 先跑未变异基线，确保 case 和 oracle 正常；
2. 每个 mutant 单独运行，不能把多个 mutant 混在同一个 case；
3. 每个 mutant 记录变异前后文件、diff、hash；
4. 验证 mutant 的错误语义确实会影响目标输出；
5. 对每个 KILLED 记录杀死它的具体 case、seed、输入和输出差异；
6. 对 SURVIVED 做定向 counterexample search；
7. 对每个失败做 Single Instruction Isolation 和 Code Minimization；
8. 对 STILLBORN 和 EQUIVALENT 单独审计，不能用它们抬高或压低分数。

输出：

- `src/mutation/operators/`
- `data/mutant_manifest.jsonl`
- `results/mutation/<run_id>/`
- `docs/mutation_methodology.md`
- `records/05_mutation_testing.md`

### Phase 6：失败隔离、最小化和 Bug 归档

失败后按以下顺序处理：

1. 重跑未变异基线；
2. 核对输入是否合法；
3. 核对 oracle 是否独立且正确；
4. 确认失败阶段（verify/lower/translate/llc/assembler/link/gem5/runtime/oracle）；
5. 单条指令隔离；
6. 固定 seed 和原始输入；
7. 对矩阵元素、索引、shift、descriptor 逐步缩减；
8. 保留最小失败用例；
9. 至少重复执行确认可复现性；
10. 判断是规范理解问题、Dialect 问题、lowering 问题、后端问题、编码问题、gem5 问题还是 oracle 问题。

Bug 只有在可复现且有证据时才能登记为 confirmed。尚未定位的差异先登记为 `suspected`，不要直接宣称发现硬件 Bug。

每条 Bug 使用：

- Bug ID；
- 指令和规范条目；
- dtype / descriptor；
- mutant ID（若适用）；
- case ID / seed；
- 合法性；
- 预期输出和实际输出；
- 最小复现输入；
- 失败阶段；
- 日志、汇编、ELF、执行轨迹位置；
- 工具链版本；
- 严重程度；
- 状态（OPEN / CONFIRMED / FIXED / VERIFIED / INVALIDATED）；
- 根因和修复证据。

输出：

- `bugs/README.md`
- `bugs/BUG_TEMPLATE.md`
- `bugs/R7-*.md`
- `records/06_failure_triage.md`

### Phase 7：统计、复核和报告

最终至少统计：

- 指令覆盖率：已设计/已执行/通过的指令数；
- coverpoint 覆盖率：命中、未命中、不可适用；
- dtype 支持矩阵：规范、Dialect、lowering、backend、assembler、gem5、runtime 各阶段；
- case 状态：PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN；
- mutant 状态：KILLED / SURVIVED / STILLBORN / EQUIVALENT / UNRESOLVED / INCONCLUSIVE；
- mutation score 及分母定义；
- 每条指令的测试数量和边界类别；
- 已发现 Bug 数量、确认状态和根因分类；
- 编译时间、运行时间和超时；
- 失败用例是否已缩减和复现。

最终报告必须明确区分：
- 规范不支持；
- 工具链不支持；
- gem5 不支持；
- 测试尚未执行；
- 测试已执行但 inconclusive；
- 测试失败且已确认；
- 测试通过。

禁止将“未测”写成“通过”，禁止将“工具链不支持”直接写成“指令规范不支持”。

## 5. 新工作区建议目录

在独立新目录中建立以下结构。可以按实际工程微调，但不能删除过程记录目录：

```text
AME_Dialect_verification_v2/
├── README.md
├── AGENTS.md
├── docs/
│   ├── task_spec.md
│   ├── literature_review.md
│   ├── instruction_semantics.md
│   ├── test_strategy.md
│   ├── oracle_policy.md
│   ├── datatype_support.md
│   ├── mutation_methodology.md
│   └── final_report.md
├── baseline_snapshot/
│   ├── manifest.sha256
│   └── README.md
├── data/
│   ├── instruction_manifest.csv
│   ├── datatype_support_matrix.csv
│   ├── coverage_matrix.csv
│   ├── test_case_manifest.jsonl
│   └── mutant_manifest.jsonl
├── tests/
│   ├── handwritten_baseline/
│   ├── gather_id_shift/
│   ├── zip_unzip/
│   ├── reduction/
│   ├── scatter/
│   ├── datatype/
│   ├── negative/
│   └── mutation/
├── src/
│   ├── reference/
│   ├── generators/
│   ├── mutation/
│   ├── runner/
│   └── reporting/
├── scripts/
│   ├── inventory_environment.sh
│   ├── run_verify.sh
│   ├── run_lower.sh
│   ├── run_backend.sh
│   ├── run_gem5.sh
│   ├── run_dtype_matrix.sh
│   ├── run_mutation.sh
│   └── summarize.py
├── records/
│   ├── WORKLOG.md
│   ├── decisions.md
│   ├── 00_baseline_inventory.md
│   ├── 01_spec_and_dtype_review.md
│   ├── 02_test_design.md
│   ├── 03_oracle_validation.md
│   ├── 04_stress_and_dtype_runs.md
│   ├── 05_mutation_testing.md
│   ├── 06_failure_triage.md
│   └── phase_reports/
├── bugs/
│   ├── README.md
│   └── BUG_TEMPLATE.md
├── results/
│   ├── baseline/
│   ├── directed/
│   ├── random/
│   ├── datatype/
│   ├── negative/
│   └── mutation/
└── .gitignore
```

每次运行使用唯一 `run_id`，例如：

`r7-boundary-20261203T163000`

不得复用已有结果目录。运行结果保存 manifest、命令行、环境摘要、case ID、seed、输入 hash、输出 hash、日志、summary 和必要的反汇编/执行轨迹。大文件可以按策略忽略，但必须保留可追溯的 hash 和归档位置。

## 6. 工作过程记录规范（强制）

**记录不是最后的文档工作，而是每个阶段的交付物。**

### 6.1 WORKLOG.md

每次操作后追加一条，不得删除或重写旧记录：

```markdown
## YYYY-MM-DD HH:MM — Phase N — 简短标题

- 操作目的：
- 检查/修改的文件：
- 新增文件：
- 执行命令：
- 使用的工具版本：
- 输入/输出 run_id：
- 结果：
- 发现的问题：
- 是否影响旧文件：否（必须为否）
- 下一步：
```

### 6.2 decisions.md

所有需要判断的事项均记录：
- 规范原文和位置；
- 当前解释；
- 替代解释；
- 证据；
- 决策；
- 决策人/待确认人；
- 决策日期。

尤其是 dtype 支持、重复 scatter 索引、浮点舍入、NaN、越界索引、溢出等规范未明确事项，不得静默作出假设。

### 6.3 每阶段结束报告

每阶段必须生成：
- 完成事项；
- 未完成事项；
- 新增/修改文件；
- 测试数量及状态；
- 失败与 inconclusive；
- 对旧文件的哈希复核；
- 下一阶段进入条件。

如果阶段未通过，不得跳过 gate 继续扩大测试量。

## 7. GitHub 仓库与版本管理

### 7.1 仓库策略

建议新仓库名：`ame-instruction-verification` 或 `ame-r7-verification`。

默认先建立本地独立 Git 仓库。远程仓库优先 private，除非用户/管理员明确批准公开。不得将公司内部工具链、未公开 ISA 文档、内部日志、凭据、绝对路径或未经授权的源代码推送到公共 GitHub。

OpenCode 需要：
1. 检查 GitHub CLI/remote 权限是否可用；
2. 如无权限，记录并提供创建仓库所需命令，不要伪造已创建成功；
3. 若可创建，先创建 private repository；
4. 首次提交前运行 secret scan 和文件清单审查；
5. 每个 Phase 结束做一次小提交；
6. commit message 说明阶段和变更，不提交构建产物；
7. 不 force push，不重写已发布历史。

### 7.2 建议提交节奏

```text
chore: create isolated R7 verification workspace
docs: record baseline and environment inventory
docs: add R7 instruction semantics and dtype matrix
test: add directed boundary cases for gather and shift
test: add zip and unzip property tests
test: add reduction adversarial cases
test: add scatter collision cases
test: add dtype-specific supported cases
test: add semantic mutation operators
test: add failure minimization and bug records
docs: publish R7 coverage and mutation results
```

每个提交前：
- `git status --short`
- `git diff --check`
- 确认旧项目未变化；
- 确认没有密钥、工具链二进制或无关大文件；
- 记录 commit SHA 到 WORKLOG。

## 8. 执行顺序与停止条件

按以下顺序执行，不得跳步：

1. Phase 0：只读盘点和基线冻结；
2. Phase 1：规范语义和 dtype 支持矩阵；
3. Phase 2：测试设计与 coverage points；
4. Phase 3：独立 oracle；
5. Phase 4：输入压力和 dtype 测试；
6. Phase 5：语义 mutation；
7. Phase 6：失败隔离和 Bug 归档；
8. Phase 7：汇总和报告。

必须暂停并报告的情况：

- 找不到权威 Ztt v0.6 规范文本；
- 现有环境路径和本说明不一致；
- 旧文件在盘点前后 hash 发生变化；
- 测试需要安装或升级工具；
- 某条指令的语义或 dtype 支持不明确；
- oracle 与规范存在冲突；
- 变异操作无法证明是有效、非等价 fault；
- gem5 运行出现异常终止或状态不稳定；
- 需要修改工具链源码或二进制；
- GitHub 仓库公开性或上传内容存在权限疑问。

## 9. 首轮最小交付门槛

不要一开始就生成数千条测试。首轮先交付：

1. 基线清单和环境快照；
2. 20 条 R7 指令 manifest；
3. 20 条指令的语义/operand 记录；
4. dtype 支持矩阵的初步证据；
5. 每条指令至少一个 directed boundary test plan；
6. 至少为四类指令各设计一组语义 mutant；
7. 一套独立 reference model 的小规模单元测试；
8. 一条端到端新版本 smoke run；
9. WORKLOG 和阶段报告；
10. 新工作区 Git 初始提交。

只有首轮门槛通过后，再扩展随机测试、dtype 交叉组合和 mutation campaign。

## 10. OpenCode 首次执行提示词

将本文件放在新工作区根目录后，在 OpenCode 中执行以下任务：

> 请严格遵循 `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING.md`。先只执行 Phase 0，只读检查当前 AME 项目、工具链、历史 R7 测试和 Git 状态，建立独立新工作区、基线清单、SHA-256 manifest、环境快照和 WORKLOG。不要安装依赖，不要修改任何旧文件，不要运行会覆盖历史结果的命令。完成 Phase 0 后停止，输出阶段报告和发现的问题，等待确认后再进入 Phase 1。所有记录必须在操作发生时写入，不能事后补造。

后续每个 Phase 通过人工检查后，再要求 OpenCode 继续下一阶段。

---

## 11. 参考资料与实际使用边界

1. **MutaKernel V2** — Ziyuan Li et al., maintained repository.  
   https://github.com/ZIYUANLI-star/MutaKernel_v2  
   本任务主要参考 contract-aware differential validation、controlled mutation probes、stress input policies、counterexample search、equivalent mutant handling 和 reproducible records。其当前代码不是 AME 后端，需独立适配。

2. **MutaKernel V2 Backend Adaptation Guide**  
   https://github.com/ZIYUANLI-star/MutaKernel_v2/blob/main/docs/BACKEND_ADAPTATION.md  
   明确当前实现面向 PyTorch callable 与 CUDA/Triton，未提供现成 AME backend。

3. **Schlägl and Große, “Single Instruction Isolation for RISC-V Vector Test Failures,” ICCAD 2024.**  
   DOI: https://doi.org/10.1145/3676536.3676755  
   https://ics.jku.at/files/2024ICCAD_Single-Instruction-Isolation-for-RISC-V-Vector-Test-Failures.pdf  
   参考 positive/negative testing、coverage-guided generation、single-instruction isolation 和 code minimization。

4. **RISC-V Architectural Certification Tests / Certification Test Plan**  
   https://github.com/riscv/riscv-arch-test  
   https://riscv.github.io/riscv-arch-test/ctp.html  
   参考 normative requirement 到 coverpoint/test 的映射、自检测试和 coverage gap 报告。

5. **Kamkin et al., “Test Program Generator MicroTESK for RISC-V,” IEEE MTV 2018.**  
   DOI: https://doi.org/10.1109/MTV.2018.00011  
   参考约束随机、组合测试、指令语义约束和 test template。

6. **Ruep, Schlägl and Große, “FP-RVVTS: Sail-guided Verification of RISC-V Floating-Point Implementations,” FDL 2026.**  
   https://ics.jku.at/files/2026FDL_FP-RVVTS.pdf  
   参考浮点格式感知生成、独立参考模型差分、失败隔离。其目标是 RISC-V F/D/Zfh，不代表 AME 对应类型支持。

---

## 12. 完成标准

只有同时满足以下条件，才可以在最终报告中称本轮 R7 扩展测试任务完成：

- 20 条指令的规范语义、操作数和支持类型均有证据或明确标注未知；
- 每条指令均有独立测试方案和 coverpoint；
- 所有声称支持的 dtype 均有阶段性证据；
- 正向测试使用独立 oracle；
- mutation campaign 的 mutant 有效性经过检查；
- mutation score 分母排除了 stillborn、equivalent 和 inconclusive；
- 所有 FAIL 均有证据，已知问题没有被静默跳过；
- 失败用例尽可能完成单指令隔离和最小化；
- 过程记录、运行 manifest、结果和 Bug 清单完整；
- 旧项目、旧工具链和历史结果未被修改；
- 新工作区 Git 状态清楚，提交可追溯；
- 报告明确列出未覆盖范围和限制。

**最终原则：宁可如实报告未支持、未执行和无法判定，也不能为了得到漂亮的 PASS 数字而改变环境、放宽 oracle 或覆盖历史记录。**
---

# v1.1 增补：Ruyi LLVM（XAME）接入与 Buddy / Ruyi 双后端验证

> 本增补与上文 v1.0 全部内容共同生效。v1.0 的第 0–12 节、R7 指令清单、环境保护规则、Phase 0–7、变异算子、Bug 归档、Git 管理、首轮门槛和完成标准均继续保留，不得删除、缩写或以本增补替代。  
> 本次只增加新版 Ruyi LLVM 和双后端验证要求，并把已经完成的工作登记为历史基线。**不要为了“重新执行任务”而重复构建工具链或覆盖已经得到的结果。**

## 13. v1.1 变更范围与执行原则

### 13.1 版本管理

1. 将本文件作为 v1.1 任务书使用；原 v1.0 文件保留，不覆盖、不删除。
2. v1.1 是增量扩展，不是新任务：原任务中的所有约束、阶段顺序和完成标准继续有效。
3. 新增的双后端工作必须在独立新工作区内进行。不得为了接入 Ruyi 而修改旧项目中的 `pilot/run.sh`、`isa/run-llvm.sh`、`run_manual_dialect_gem5_r7.sh` 或其他历史脚本。
4. 对已完成的测试，先核对已有证据和哈希；只有发现证据缺失、版本不一致或测试输入发生变化时，才提出有明确理由的补测。不得无目的地重复跑完整批次。
5. 本任务新增的工具链是**已经独立构建完成的新 Ruyi XAME 工具链**。执行时先检查现有二进制、版本和哈希；不得重新下载、安装、升级、重编译或覆盖它。若路径不存在或版本不符，记录阻塞并停止，不自行修复。

### 13.2 本轮已经取得的结果（作为待核验的历史基线）

以下内容来自现有 `R7_结论登记.md`（2026-12-03）。OpenCode 必须在本机核对对应文件、目录、日志和哈希；不能只凭本节文字就声称重新执行成功。若历史证据找不到，标记 `EVIDENCE_MISSING`，不要伪造补齐。

| 项目 | 已记录结果 | 执行要求 |
|---|---|---|
| 新 Ruyi XAME 独立构建 | `clang 24.0.0git`，RuyiAI-Stack/llvm-project `542365c9` | 只读核对现有二进制和源码来源 |
| R7 目标指令机器码 | 新 Ruyi、旧 Ruyi、`isa/encode.py` 三方 20/20 一致 | 核对 `r7_targets.S`、反汇编和比对记录 |
| R7 基础用例 | 20/20 PASS | 核对原始批次、summary、actual 和执行轨迹 |
| R7 变化用例 | 21/21 PASS | 核对 expect/actual 和历史对照证据 |
| 新旧 Ruyi 结果对照 | 基础用例 20/20 与旧批次逐位一致；变化用例的历史对照按原报告记录 | 保留逐项对照边界，不扩大结论 |
| MLIR → Ruyi → ELF → gem5 | 4×4 i32 矩阵乘法端到端通过，guest 返回 0 | 核对输入、输出、guard、退出码和 gem5 日志 |
| 反向退出码验证 | 强制 guest `return 1` 后 gem5 退出码为 1 | 核对证据，确认退出码来自 guest |
| Buddy / Ruyi 后端对比 | ZTT v0.6 143 函数、R7 20 条指令达到 `IDENTICAL`；4×4 gem5 Profile 的 matmul O2 为 1/1 `IDENTICAL` | 核对对比器版本、输入 IR 哈希和对比报告 |

对变化用例的表述必须忠于原始证据：原报告说明 21 个变化用例均 PASS；其中与旧 Ruyi 结果逐位对照的数量及单个缺少旧版单跑产物的用例，按原报告中 `expect = actual` 和机器码核对的方式分别记录。不得把“有通过证据”改写成“所有用例都与旧版历史 actual 一一对照”，除非本机证据确实支持。

### 13.3 当前工具链与版本记录

下表是报告中记录的路径和版本。实际执行前必须重新查询真实路径、版本、Git commit 和 SHA-256；路径不一致时先记录，不得擅自改 PATH 或替换工具。

| 组件 | 已记录路径 / 来源 | 已记录版本 |
|---|---|---|
| 新 Ruyi XAME | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/` | `RuyiAI-Stack/llvm-project @ 542365c9`，`clang 24.0.0git` |
| 旧 Ruyi（现有在用版本） | `/home/dw/AME_gem5-ztt/toolchain/install/bin/` | `OpenXiangShan/AME_llvm @ d51ccae5` |
| Buddy-MLIR | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/` | v0.1.9，commit `20d3a10` |
| AME-gem5 | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` | commit `6677b2c8`，25.1.1.1-dev |

**Ruyi 来源待管理员确认：** 现有 `环境准备.md` 记录的 Ruyi 来源为 `RuyiAI-Stack` 固定提交 `4c96d4cc`；当前新构建实际记录为 `RuyiAI-Stack/llvm-project @ 542365c9`；原来在用的工具链则来自 `OpenXiangShan/AME_llvm @ d51ccae5`。这三者不得混为一个版本。管理员确认正式测试基线前：

- 保留三套来源和版本记录；
- 不替换旧 Ruyi，不改默认工具链，不修改现有环境变量；
- 新 Ruyi 只作为独立对比后端使用；
- 在 `records/decisions.md` 中登记待确认事项、证据和确认人；
- 最终报告明确标记 `OFFICIAL_BASELINE_PENDING`，不得宣称已正式切换。

## 14. 双后端验证的目标架构

### 14.1 统一前端、双后端

新增的标准差分流程如下。**两套后端必须消费同一份 Buddy 生成的 LLVM IR 文件**，而不是分别从不同 MLIR、不同源代码或不同 lowering 流程开始编译。

```text
手写 AME Dialect MLIR
        |
        v
Buddy-opt：verify / --lower-ame
        |
        v
Buddy-translate：生成同一份 LLVM IR（.ll）
        |
        +-------------------------------+
        |                               |
        v                               v
Buddy-LLVM                         Ruyi LLVM (XAME)
 buddy-llc                           clang -x ir
        |                               |
        v                               v
 Buddy .o                           Ruyi .o
        |                               |
        +---------------+---------------+
                        |
                        v
           统一 llvm-objdump 反汇编
                        |
                        v
          逐函数、逐指令机器码比较
                        |
                        v
       选择明确记录的后端产物链接 ELF
                        |
                        v
                 AME-gem5 执行
                        |
                        v
       独立 Oracle / actual / guard / 状态核对
```

统一 LLVM IR 的 SHA-256 是双后端比较的关键证据。每次比较必须记录：

- 输入 `.ll` 的绝对路径、SHA-256、生成命令和生成工具版本；
- Buddy LLVM 与 Ruyi LLVM 的二进制路径、版本、SHA-256；
- 两边使用的 target triple、`-march`、ABI、CPU、feature、profile 和优化级别；
- 两边输出 `.o` 的 SHA-256；
- 反汇编工具及版本；
- 对比器版本、逐函数结果和汇总结果。

如果两边输入 `.ll` 的哈希不相同，或编译参数无法建立公平对照，该次结果不得标记为有效双后端比较，应标记 `INVALID_COMPARISON_SETUP` 并先修正测试设置。

### 14.2 两个后端的调用方式

以实际核对过的本地工具链为准，以下是报告中记录的参数模板。OpenCode 应先检查 `--help` 和版本，不得自行猜测新参数。

**Buddy-LLVM：**

```bash
buddy-llc \
  -mtriple=riscv64 \
  -mattr=+m,+a,+f,+d,+c,+xame \
  -filetype=obj \
  input.ll -o buddy.o
```

使用 gem5 的 4×4 XAME Profile 时，按已验证配置增加 `+xame-gem5`：

```bash
-mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5
```

**新 Ruyi LLVM (XAME)：**

```bash
ruyi-clang \
  --target=riscv64 \
  -march=rv64gc_xame \
  -x ir -c input.ll -o ruyi.o
```

使用 gem5 的 4×4 XAME Profile 时，按已验证方式增加：

```bash
-Xclang -target-feature -Xclang +xame-gem5
```

关键限制：

1. `xame` 是 RISC-V 架构扩展，必须通过 `-march=rv64gc_xame` 启用；不得把 `+xame` 当作普通 `-target-feature` 单独传入。报告已记录错误传法会触发 `ZTT matrix values require xame`。
2. 新版参数不再使用旧版 `boscztt` 命名；不得把 `-march=rv64gcv_boscztt`、`-mboscztt-profile=ame-gem5` 和 `+boscztt` 参数复制到新版 Ruyi 命令中。
3. 反汇编特性按新版本使用 `--mattr=+xame,+xame-gem5`；普通 profile 与 gem5 profile 必须分别记录。
4. 对比两后端时，标量基础特性集必须对齐。已有对比器曾因一侧含 C 扩展、另一侧不含而将 `c.ret` 与 `jalr` 误报为差异；应按当前对比目标统一 `+m,+a,+f,+d,+c` 等基础特性，再解释 XAME 差异。
5. 不得仅因汇编文本不同就判定机器码不同；必须提取并比较机器码字节，同时保留汇编文本供人工定位。
6. 不得为了得到 `IDENTICAL` 而删除真实差异或放宽比较逻辑。任何归一化规则都必须有明确理由、独立测试和记录。

### 14.3 双后端比较结果分类

继续使用现有 `isa/backend-compare.sh` 已记录的四类判定语义；新实现可以在独立工作区复制后扩展，不得直接修改旧脚本：

| 判定 | 含义 | 后续动作 |
|---|---|---|
| `IDENTICAL` | 对应函数机器码逐字节一致 | 记录为后端一致，不代表运行语义已自动证明正确 |
| `SAME_INSNS_DIFF_WORDS` | 指令文本相同但机器码不同 | 检查编码、重定位、提取逻辑和特性配置 |
| `SAME_LENGTH_DIFFERENT` | 指令数量/长度相同但指令或顺序不同 | 检查指令选择、寄存器分配、调度及语义差异 |
| `DIFFERENT_LENGTH` | 机器码长度或指令数量不同 | 检查合法优化差异、ABI/函数序言尾声和实际 XAME 指令差异 |

对比器本身必须保留变异自测：修改操作数、删除指令、只改机器码、调换指令顺序，分别验证比较器能检测相应差异。若比较器自测未通过，不得使用该轮比较结果支持“后端一致”的结论。

## 15. Ruyi XAME Profile 与形状边界

当前报告已经实证了两种 profile 的边界，新增测试必须保留这一约束：

- 默认 profile 对应 8×8 的 `!llvm.target<"riscv.ztt.matrix", i32, 8, 8>`；
- `+xame-gem5` 对应当前 gem5 配置的 4×4 矩阵形状；
- 8×8 的 IR 与 4×4 gem5 profile 不匹配时，两后端均应报告 shape/profile 不匹配，不能将该结果当成随机编译失败或语义 Bug。

每个 case 的 manifest 必须明确记录 `matrix_shape`、`profile`、`march`、`feature_set`。不得只记录一个模糊的 `xame=true`。

对每个 dtype/shape/profile 组合，分别记录规范是否支持、Dialect verifier 是否接受、LLVM IR 是否能表达、Buddy 后端是否支持、Ruyi 后端是否支持、assembler 是否接受、gem5 是否能执行。某一层不支持不得推断其他层也不支持。

## 16. MLIR → Ruyi → ELF → gem5 端到端验证

### 16.1 已有 smoke test 作为基线

已有报告使用上游 `examples/AMEDialect/ame-matmul-4x4.mlir`，语义为 4×4 i32 矩阵乘加 `C += A*B`。已记录链路：

```bash
buddy-opt ame-matmul-4x4.mlir \
  --lower-ame --convert-func-to-llvm --reconcile-unrealized-casts

buddy-translate --buddy-to-llvmir

ruyi-clang --target=riscv64 \
  -march=rv64gc_xame \
  -Xclang -target-feature -Xclang +xame-gem5 \
  -O2 -c ame-matmul.ll -o ame-matmul-ruyi.o

# 再由 Ruyi clang + lld 链接 crt0.S、runtime.c、main.c、ame_run.S 和对象文件

 gem5.opt example/ame_config.py \
  --cpu minor --mem-size 128MiB --cmd ame-matmul.elf
```

实际执行时必须以项目中的 README、脚本和日志为准，补齐省略的工作目录、源文件参数、链接脚本及完整命令。上面是流程说明，不是可以不经核对直接复制的完整构建脚本。

已记录的通过条件：

- gem5 退出码为 0；
- guest `main` 对 4×4 矩阵每个元素与独立标量参考结果进行核对；
- 输入矩阵未被篡改；
- guard 区域完整；
- 目标 AME 指令确实在 gem5 执行轨迹中命中；
- `amestatus` 等运行状态按当前测试 contract 检查；
- 强制 guest `return 1` 后 gem5 返回 1，作为退出码通路的反向验证。

### 16.2 新增 R7 case 的 gem5 证据要求

每个纳入端到端执行的 case，至少保存：

1. 原始手写 MLIR 和 SHA-256；
2. verify、lower、translate 的命令与日志；
3. `.ll` 和 SHA-256；
4. Buddy `.o`、Ruyi `.o`、反汇编和机器码对比结果；
5. ELF、链接脚本、runtime glue 的版本和 SHA-256；
6. gem5 命令行、配置文件、版本、退出码和完整日志；
7. 目标指令执行轨迹及目标 PC；
8. 独立 Oracle 的 expected、gem5 actual 和逐元素比较结果；
9. guard、输入完整性、owner 状态及相关运行状态；
10. 唯一 `run_id` 和结果目录。

`IDENTICAL` 只证明两个后端对同一 IR 生成的机器码相同，不等于 gem5 语义正确。gem5 通过也不能替代规范、dtype 和覆盖点分析。两类证据必须分别报告。

如果当前阶段只对 Ruyi 生成的 ELF 进行 gem5 执行，就明确写 `gem5_backend=Ruyi-LLVM`；不得声称 Buddy ELF 也完成了 gem5 验证。若 Buddy 产物能够在相同 ABI/runtime 下独立链接和运行，可另设测试；不能链接时记录具体阶段和原因。

## 17. AME ownership acquire/release 的保留与验证

原有手写 Dialect 测试和 runtime glue 中的 AME ownership acquire/release 辅助逻辑是历史测试链路的一部分，必须保留，不能因切换到 Ruyi 直接编译 `.ll` 就省略。

新增或迁移的每个端到端 case 都必须：

- 明确记录 owner acquire/release 由哪一层、哪个 helper 或 runtime 组件完成；
- 在访问 AME 矩阵状态前执行项目现有的 owner acquire 流程；
- 在正常结束路径执行 release；
- 检查重复运行时没有 owner 状态残留或跨 case 污染；
- 对异常/提前退出路径，记录是否能够安全释放；如果当前接口无法保证，标记为待确认，不要自行假设；
- 保存 ownership 相关源码、汇编、运行日志和版本信息。

不得擅自重写 ownership 协议或改变其 ABI。若新 Ruyi 的链接方式要求调整 runtime glue，先在新工作区复制后修改，保留原件、diff、hash 和独立测试；需要改变现有环境或旧文件时必须先取得用户批准。

## 18. 对原 Phase 0–7 的增量要求

原 Phase 0–7 顺序不变。以下内容是每个阶段的补充，不得删除原阶段任务。

### Phase 0 补充：Ruyi / 双后端基线冻结

在原有只读盘点基础上，新增：

- 新 Ruyi clang、lld、llvm-objdump 的路径、版本、SHA-256；
- 新 Ruyi 来源 commit `542365c9` 的本地证据；
- 旧 Ruyi 来源 `d51ccae5` 的证据；
- 环境准备文档中固定 commit `4c96d4cc` 的记录；
- Buddy v0.1.9、gem5 版本和对应 hash；
- 现有 `isa/backend-compare.sh`、`isa/run-llvm-xame.sh`、`isa/run-llvm-r7-xame.sh`、`isa/run-llvm-r7var-xame.sh` 的路径、hash 和作用；
- `R7_结论登记.md` 中 41 个用例和双后端比较的结果目录及证据文件；
- 原 `pilot/run.sh` 中旧参数残留的记录。

不得重建新 Ruyi，不得改动原有 `PATH`、环境变量和旧脚本。完成 Phase 0 后仍按原要求停止并提交阶段报告。

### Phase 1 补充：双后端 dtype 能力矩阵

在原有规范 / Dialect / lowering / backend / assembler / gem5 维度中，将后端明确拆为 `Buddy-LLVM` 和 `Ruyi-LLVM (XAME)` 两列。至少记录：

- `spec_support`；
- `dialect_verifier`；
- `lowering_intrinsic`；
- `buddy_backend`；
- `ruyi_backend`；
- `assembler`；
- `gem5_runtime`；
- `oracle_status`。

FP16、BF16、FP32 仍须逐条指令、逐 operand role 调查。不能因为新 Ruyi 可以直接编译 LLVM IR，就推断它支持所有 dtype；也不能因为一个后端拒绝某类型，就推断规范不支持该类型。

### Phase 2 补充：每个测试用例绑定双后端证据

在原有 `case_id` 等字段之外，新增或关联：

- `mlir_sha256`、`llvm_ir_sha256`；
- `buddy_toolchain_id`、`ruyi_toolchain_id`；
- `buddy_compile_status`、`ruyi_compile_status`；
- `buddy_object_sha256`、`ruyi_object_sha256`；
- `backend_compare_verdict`；
- `profile`、`march`、`mattr`、`abi`、`opt_level`；
- `gem5_backend`、`gem5_status`；
- `owner_acquire_status`、`owner_release_status`。

每个 case 仍需声明独立 Oracle 和 coverpoints。机器码一致不能替代独立 Oracle。

### Phase 3 补充：Oracle 与后端差分的职责分离

独立 Oracle 仍以规范语义为依据，不得使用 Buddy 和 Ruyi 的输出相互生成 expected。双后端对比只是额外的 compiler differential evidence：

- Oracle 判断实际语义是否正确；
- Buddy/Ruyi 比较判断两个后端对同一 IR 的代码生成是否一致；
- gem5 判断所选 ELF 在当前模拟器配置下是否执行出预期结果。

三者必须独立汇报，禁止用“两个后端结果一致”替代正确性证明。

### Phase 4 补充：dtype / stress 用例的双后端执行

对规范明确支持且 Oracle 已验证的 dtype：

1. 从同一份 MLIR 生成同一份 `.ll`；
2. 分别运行 Buddy 和 Ruyi 编译；
3. 比较机器码并记录差异分类；
4. 按已确认的 gem5 Profile 选择一个明确的 ELF 后端执行；
5. 对关键 case 优先执行 gem5 验证；
6. 记录各阶段支持状态，不把编译失败混为语义失败。

对 `SPEC_UNSUPPORTED`、`SPEC_UNCLEAR`、`BACKEND_UNSUPPORTED`、`GEM5_UNSUPPORTED` 分别归档。不得为了增加 PASS 数而强行转换 dtype 或跳过失败阶段。

### Phase 5 补充：语义 mutation 与后端差分严格分开

原有 MutaKernel V2 风格语义变异测试全部保留。另增加后端差分检查，但两者不得混为一个 mutation score：

- **Semantic mutation：** 通过受控错误语义验证测试集能否发现规范违规，沿用原有 `KILLED / SURVIVED / STILLBORN / EQUIVALENT / UNRESOLVED / INCONCLUSIVE` 判定。
- **Backend differential：** 同一 `.ll` 的 Buddy/Ruyi 机器码比较，使用 `IDENTICAL` 等四档分类。

`SAME_LENGTH_DIFFERENT` 或 `DIFFERENT_LENGTH` 不是自动 `KILLED`；它只是后端差异信号，需要 Oracle、指令语义和 gem5 证据继续定位。

### Phase 6 补充：Bug 根因分类

在原 Bug 模板基础上增加根因字段：

- `DIALECT_PARSE_OR_VERIFY`；
- `LOWERING_OR_INTRINSIC`；
- `BUDDY_INSTRUCTION_SELECTION`；
- `RUYI_INSTRUCTION_SELECTION`；
- `ENCODING_OR_ASSEMBLER`；
- `BACKEND_DIFFERENTIAL`；
- `ABI_OR_LINKER`；
- `OWNERSHIP_OR_RUNTIME_GLUE`；
- `GEM5_MODEL_OR_EXECUTION`；
- `ORACLE_OR_TEST_HARNESS`；
- `SPEC_INTERPRETATION`。

这些只是初始分类。根因未确认时登记 `suspected`，不得仅凭两个后端机器码不同就宣称发现 AME 指令实现 Bug。

### Phase 7 补充：双后端和端到端统计

最终报告新增以下指标：

- Buddy 编译成功数 / 失败数 / 未执行数；
- Ruyi 编译成功数 / 失败数 / 未执行数；
- 双后端有效比较数及四档 verdict 分布；
- 输入 `.ll` 哈希一致的比较数；
- 按指令、dtype、profile、优化级别统计的后端一致性；
- Ruyi ELF 的 gem5 运行数及结果；
- Buddy ELF 的 gem5 运行数及结果（仅统计实际执行的部分）；
- ownership acquire/release 检查数；
- Oracle PASS / FAIL / INCONCLUSIVE 数；
- semantic mutation score（单独计算，不与 backend differential 合并）。

## 19. 新增目录、脚本和交付物

在 v1.0 建议目录结构上增量增加以下文件；允许按项目实际情况调整目录，但不得删除原有 `records/`、`bugs/`、`baseline_snapshot/` 和 `results/`。

```text
AME_Dialect_verification_v2/
├── docs/
│   ├── backend_architecture.md
│   ├── ruyi_xame_environment.md
│   ├── dual_backend_methodology.md
│   ├── backend_comparison_results.md
│   └── gem5_end_to_end.md
├── data/
│   ├── backend_compatibility_matrix.csv
│   └── backend_run_manifest.jsonl
├── scripts/
│   ├── run_dual_backend.sh
│   ├── run_ruyi_gem5.sh
│   ├── compare_backend_objects.sh
│   └── verify_ownership.sh
├── records/
│   ├── 07_ruyi_backend_integration.md
│   └── 08_dual_backend_regression.md
└── results/
    ├── backend_compare/
    └── ruyi_gem5/
```

脚本要求：

- 所有新脚本只写入新工作区；
- 参数显式传入工具链路径和输出目录，不依赖隐式 PATH；
- 默认只读旧结果，不覆盖任何已存在的 `run_id`；
- 每次运行创建唯一输出目录；
- 保存完整命令、环境快照、输入/输出 hash 和日志；
- 失败时返回非零状态，并准确记录失败阶段；
- 不吞掉 stderr，不以 `|| true` 掩盖失败；
- 不将 `UNSUPPORTED`、`NOT_RUN`、`INCONCLUSIVE` 伪装为 PASS；
- 不在脚本中硬编码只有当前机器才有的临时路径，路径由配置文件或环境变量显式传入；
- 不修改旧的 `pilot/run.sh`。其中残留的 `-march=rv64gc_ztt`、`-mztt-profile`、`--mattr=+ztt` 只登记为旧脚本问题，在新工作区实现新版流程。

## 20. 文档与交付报告要求（原要求继续有效并补充）

### 20.1 写作和模板

1. 延续用户此前指定的 `lean-performance-coding` 写作要求：先检查本机或工作区是否有该 skill 的实际内容；可读取时按其要求执行。若无法读取，明确记录 `SKILL_CONTENT_UNAVAILABLE`，不得虚构 skill 规则。
2. 交付报告结构参照 `https://github.com/buddy-compiler/buddy-mlir/issues/859` 的工程问题记录方式，重点写清问题背景、环境与版本、复现配置、测试输入、关键中间产物、实际结果和结论。
3. 如实记录，不夸大、不堆砌、不写过度防御性解释。所有结论都必须能指向命令、日志、文件、hash 或测试结果。
4. 正式交付报告提供中文和英文版本；两版测试数量、版本、结论、限制和证据路径必须一致。内部 WORKLOG 可以中文。
5. 保留原有手写 AME Dialect 测试案例和结果。不能用 JSON 自动生成用例替代手写 Dialect 证据；两种测试形式如同时存在，必须区分来源和用途。
6. 报告需要记录完整运行配置、OS、工具链版本/commit、`-march`、`-mabi`、feature、profile、gem5 参数、依赖版本和实际路径。不能只写“环境已配置”。
7. 报告展示必要的 MLIR、lowered MLIR、LLVM IR、机器码/反汇编、ELF 和 gem5 执行证据；避免复制冗长无关日志。
8. 对没有证据的结论写 `UNKNOWN`、`NOT_VERIFIED` 或 `INCONCLUSIVE`，不得用推测补全。

### 20.2 必须交付的报告内容

- 项目目标和 R7 测试范围；
- 20 条手写 Dialect 用例清单和每条测试结论；
- 历史 20/20 手写 Dialect 结果与原始证据位置；
- ownership acquire/release 的实现位置和测试方式；
- Buddy LLVM 与新 Ruyi LLVM 的版本、参数和差异；
- 双后端对同一 `.ll` 的机器码比较方法及结果；
- Ruyi 直接编译 Buddy `.ll`、链接 ELF、运行 gem5 的端到端过程；
- dtype 支持矩阵、边界覆盖矩阵和未覆盖项；
- 独立 Oracle 的来源、验证方式和限制；
- semantic mutation 设计、有效性检查和 mutation score；
- Bug 清单及失败最小化记录；
- 可复现命令、运行 ID、环境快照和证据目录；
- 未解决事项，尤其是 Ruyi 正式来源 commit 待管理员确认。

## 21. v1.1 首次执行提示词（供 OpenCode 直接使用）

> 请完整阅读 `OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md`。本文件由原 v1.0 任务书增量升级，原第 0–12 节全部有效，后续 v1.1 增补章节也必须执行。不得删除、缩写或替换任何旧要求。
>
> 本轮已经完成新版 Ruyi XAME 独立构建、R7 41 个用例复核、MLIR → Ruyi → ELF → gem5 smoke test，以及 Buddy LLVM / Ruyi LLVM 双后端比较。先检查并核对现有证据，不要重复构建工具链，不要无目的重跑所有历史测试。
>
> **第一步只执行 Phase 0 的增量盘点：**
> 1. 只读检查旧项目、原任务书、`R7_结论登记.md`、新 Ruyi、旧 Ruyi、Buddy、gem5、双后端对比器和现有结果目录；
> 2. 记录真实路径、版本、commit、SHA-256、Git 状态和环境变量；
> 3. 核对 20/20 基础、21/21 变化、20 条指令机器码三方一致、MLIR→Ruyi→gem5 和双后端比较的证据；
> 4. 明确区分已经有历史证据、当前重新核验、证据缺失和待管理员确认；
> 5. 建立或更新独立工作区的 baseline manifest、environment snapshot 和 WORKLOG；
> 6. 不安装、不升级、不重编译、不替换任何工具链；不修改任何旧文件、旧脚本、历史结果和环境变量；不运行会覆盖历史结果的命令。
>
> 完成 Phase 0 后停止，输出阶段报告、文件差异、哈希复核、证据缺口和待管理员确认事项，等待人工确认后再进入 Phase 1。所有记录必须在操作发生时写入，不得事后补造。

后续仍按原任务书要求逐阶段执行：每个 Phase 完成、记录更新并通过人工检查后，才进入下一阶段。

## 22. v1.1 追加完成标准

除原第 12 节全部完成标准外，只有同时满足以下条件，才可声称“双后端接入与 Ruyi XAME 扩展验证完成”：

- 新 Ruyi 的实际来源、commit、版本、路径和 hash 已核对；正式基线是否切换已由管理员确认，或明确标记待确认；
- Buddy 与 Ruyi 使用同一份 `.ll`，且输入 hash、编译配置和输出对象均有记录；
- 对比器自身变异自测通过；
- 双后端比较结果按四类 verdict 统计，没有把机器码差异直接等同于语义 Bug；
- Ruyi 直接编译 Buddy LLVM IR、链接 ELF、运行 gem5 的链路有完整可复现证据；
- gem5 的实际输出由独立 Oracle 核对，包含必要的 guard、输入完整性、运行状态和目标指令执行轨迹；
- ownership acquire/release 在新测试链路中得到保留并有证据；
- dtype、profile、shape 和各工具链阶段的支持状态分开记录；
- 原 v1.0 的保护规则、Phase 0–7、语义 mutation、Bug 管理、Git 和报告要求全部仍然有效；
- 原项目、旧工具链、旧脚本和历史结果未被修改。

**最终原则不变：双后端一致不是正确性的充分证明，单次 gem5 PASS 也不是全面覆盖的证明。必须以规范 contract、独立 Oracle、可复现执行和明确覆盖矩阵共同支撑结论。宁可如实报告未支持、未执行和无法判定，也不能为了得到漂亮的 PASS 数字而改变环境、放宽 Oracle 或覆盖历史记录。**
