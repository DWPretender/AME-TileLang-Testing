# AME Dialect R7 指令验证

本项目面向 Ztt v0.6 中的 R7 AME 矩阵指令，开展 Dialect 语义验证、编译链路验证、gem5 执行测试、独立 Oracle 比较，以及多指令组合和双后端一致性验证。

项目以 Buddy MLIR 的 AME Dialect 为前端，通过 Buddy LLVM 与 Ruyi LLVM XAME 两条后端路径生成 RISC-V 目标程序，并在 AME-gem5 环境中执行。测试结果结合独立 Python 参考模型、指令执行 Trace、运行状态和目标函数机器码比较进行检查。


\---

## 1\. 项目范围与验证流程

当前 R7 验证子集包含 20 条已建模操作，分为四类：

|指令族|指令数量|
|-|-:|
|Column Operations|5|
|Reduction Operations|6|
|Row Operations|5|
|Scatter Operations|4|
|**合计**|**20**|

项目验证分为三个相互衔接的部分：

1. **单指令验证**：通过手写 Dialect 和自动生成案例检查指令语义、数据类型及边界行为。
2. **独立 Oracle 验证**：根据 Ztt v0.6 的操作语义建立 Python 参考模型，计算预期结果并与 gem5 实际输出比较。
3. **组合指令与双后端验证**：将指令输出作为后续指令的输入，分别通过 Buddy LLVM 和 Ruyi LLVM 生成目标程序，执行 gem5 并比较运行结果。

### 1.1 总体编译与验证链路

```text
                  Test Manifest / MLIR
                           |
                           v
                  buddy-opt / AME Dialect
                    Verify + Lowering
                           |
                           v
                    buddy-translate
                           |
                           v
                    Shared LLVM IR (.ll)
                           |
             +-------------+-------------+
             |                           |
             v                           v
        Buddy LLVM                  Ruyi LLVM XAME
         buddy-llc                    ruyi-clang
             |                           |
             v                           v
       Buddy Object                 Ruyi Object
             |                           |
             v                           v
       Buddy Linker                 Ruyi Linker
             |                           |
             v                           v
         Buddy ELF                   Ruyi ELF
             |                           |
             v                           v
          AME-gem5                    AME-gem5
             |                           |
             v                           v
       Buddy Guest Output          Ruyi Guest Output
             |                           |
             +-------------+-------------+
                           |
                           v
                 Compare Each Output
                    Against Oracle
                           ^
                           |
Test Manifest / Case Inputs -> Python Reference Model
                           |
                           v
                  Oracle Expected Results

       Buddy Object + Ruyi Object
                    |
                    v
        Function-level Code Comparison
                    |
                    v
              IDENTICAL / DIFF

      Semantic Verdict + Code Verdict
                    |
                    v
               Final Summary
```

共同前端先完成 MLIR 验证、Lowering 和 LLVM IR 生成；随后 Buddy LLVM 与 Ruyi LLVM 使用同一份 LLVM IR，分别完成目标代码生成、链接和 gem5 执行。Oracle 根据测试案例和参考模型独立计算预期结果，不依赖两个后端的实际运行输出。两条后端的运行结果分别与 Oracle 比较，同时对被测函数的目标机器码进行比较。

\---

## 2\. R7 单指令验证工作

### 2.1 手写 Dialect 基线验证

项目初期首先针对 R7 的 20 条代表性操作编写手写 MLIR 测试案例，通过手动构造 Dialect 程序，依次验证：

* Buddy MLIR 对 AME Dialect 的解析与验证；
* AME Dialect 到 LLVM IR 的 Lowering；
* LLVM IR 到 RISC-V 汇编的转换；
* 汇编和链接生成 ELF；
* AME-gem5 加载并执行目标程序；
* 目标指令执行情况、输出数据及运行状态检查；
* AME ownership 获取与释放。

**基线验证结果：**

|测试项目|结果|
|-|-:|
|手写 R7 指令案例|20|
|执行成功|20|
|执行失败|0|

该阶段确认手写 Dialect 可以经过完整编译链路生成可执行程序，并在 gem5 中完成目标指令执行，为后续自动化测试提供基础。

### 2.2 自动化单指令测试

在手写 Dialect 验证完成后，进一步构建自动化测试生成器，围绕指令语义设计不同输入数据和测试场景。Phase 2 共构建 1,258 条案例：

|测试类型|数量|
|-|-:|
|Directed Cases|1,120|
|Constraint-based Random Cases|138|
|合法案例|1,238|
|负向案例|20|
|覆盖点|87|

测试主要覆盖：

* **Gather**：正序、逆序、重复索引及索引边界。
* **ID**：行列索引生成及后续数据使用。
* **Shift**：正负位移、零位移和标量解释。
* **Zip/Unzip**：交织、解交织及往返恢复。
* **Reduction**：整数边界、浮点特殊值和归约行为。
* **Scatter**：重复索引、更新冲突及累加场景。

通过自动化生成方式，将逐条手动编写的测试扩展为可批量构建、执行和统计的测试体系。

### 2.3 独立 Python Oracle

项目实现独立 Python 参考模型，用于计算指令预期结果，并与 gem5 实际输出进行比较。

主要实现：

* `src/reference/ame_fp.py`：浮点格式、位级转换和舍入规则；
* `src/reference/ame_model.py`：R7 操作的参考语义；
* `src/reference/compare_oracle.py`：预期结果与实际结果比较。

Oracle 根据 Ztt v0.6 中的 Operation 描述实现，通过与Oracle 比较，进一步检查实际输出是否满足预期语义。

Phase 3 对 1,238 条合法案例进行 Oracle 比较，并对 20 条负向案例执行对应契约检查。该阶段记录的 FAIL 和 INCONCLUSIVE 均为 0。

参考模型自身也进行了多种交叉检查：

* 手工推导 Golden Samples：41/41 PASS。
* 整数 NumPy 差分测试：40,000 次，0 mismatch。
* FP32 NumPy 差分测试：20,000 次，0 mismatch。
* FP16 NumPy 差分测试：20,000 次，0 mismatch。
* BF16 NumPy 差分测试：20,000 次，0 mismatch。
* 比较器变异检测：5,373 次，0 次漏检。

独立 Oracle 使测试能够从编译器是否接受输入、程序是否正常退出进一步推进到实际输出是否符合规范语义的检查。

### 2.4 数据类型与压力测试

Phase 4 扩展不同数据类型和输入边界，覆盖 76 个规范支持的数据类型/指令组合，共执行 2,322 条案例。

|数据类型|案例数量|
|-|-:|
|i32|708|
|u32|628|
|FP16|120|
|BF16|120|
|FP32|746|
|**合计**|**2,322**|

测试内容包括整数边界和溢出、NaN、Inf、正负零及次正规数、浮点舍入和归约顺序、Scatter 重复索引及高碰撞场景，以及不同输入数据分布。

**Phase 4 测试结果：**

|检查项目|结果|
|-|-:|
|测试案例|2,322|
|gem5 执行成功|2,322|
|Oracle PASS|2,322|
|Buddy/Ruyi 函数级机器码 IDENTICAL|2,322|
|FAIL|0|

Phase 4 的 2,322 个用例覆盖全部 76 个规范支持组合。30 个 SPEC\_UNSUPPORTED 组合单独记录为规范不支持状态，不计入正向测试通过数量。

### 2.5 语义变异测试

Phase 5 通过构造语义变异，检查测试集识别预设语义错误的能力。模型层和 MLIR descriptor 层分别开展测试、独立统计。

#### Mutation Score 定义与计算

Mutation Score（变异得分）用于衡量测试集检测人为注入错误的能力。测试过程中，通过修改参考模型或 MLIR 输入生成 Mutant（变异版本）；如果现有测试能够检测出变异版本与原始版本之间的行为差异，则该变异记为 `KILLED`。如果变异版本未被测试检测出来，则记为 `SURVIVED`。

本项目按可判定的有效变异计算 Mutation Score：

$$
\text{Mutation Score} =
\frac{\text{KILLED}}
{\text{Total} - \text{EQUIVALENT} - \text{STILLBORN} - \text{INCONCLUSIVE}}
$$

其中：

* `Total`：本轮生成的全部 Mutant 数量。
* `KILLED`：被测试用例成功检测出的变异数量。
* `SURVIVED`：执行了测试但未被检测出的变异数量。
* `EQUIVALENT`：与原始程序语义等价的变异，不存在可由测试区分的行为差异；有等价性论证的此类变异不计入分母。
* `STILLBORN`：无法进入有效测试流程的变异，不计入分母。
* `INCONCLUSIVE`：现有证据不足以判定是否被检测出的变异，单独报告，不作为 `KILLED` 计入得分，也不计入本次可判定分母。

因此，有效变异分母等于本轮能够明确判定为 `KILLED` 或 `SURVIVED` 的变异数量。若不存在其他未分类状态，也可以写成 `KILLED + SURVIVED`。Mutation Score 越高，表示当前测试集对本轮所设计的有效变异检测能力越强；该指标只针对本轮变异集合，不代表所有潜在错误均已覆盖。

**模型层变异测试：**

|变异结果|数量|
|-|-:|
|KILLED|388|
|SURVIVED|0|
|STILLBORN|0|
|EQUIVALENT|0|
|INCONCLUSIVE|0|
|有效变异分母|388|
|Mutation Score|1.0000（100%）|

模型层有效变异分母为 `388 - 0 - 0 - 0 = 388`，因此：

$$
\text{Mutation Score}_{\text{model}}
=
\frac{388}{388}
=
1.0000
$$

模型层测试使用 3,548 个真实测试输入，其中 Phase 2 输入 1,226 个、Phase 4 输入 2,322 个。

#### MLIR Descriptor 变异测试

MLIR 层变异测试针对 `ame.msettyp` 操作中的 data descriptor 立即数开展。测试通过修改 descriptor 立即数生成不同 Mutant，再使用现有测试检查这些变异是否能够被识别，从而评估 MLIR 层测试对该类 descriptor 变化的检测能力。

**测试结果：**

|变异结果|数量|说明|
|-|-:|-|
|MLIR Mutants|116|生成的变异版本总数|
|KILLED|56|被测试成功检测出的变异|
|EQUIVALENT（有证明）|60|有对应等价性论证，不计入有效变异分母|
|SURVIVED|0|未被测试检测出的有效变异|
|STILLBORN|0|无法进入有效测试流程的变异|
|INCONCLUSIVE|0|无法明确判定的变异|
|有效变异分母|56|排除不参与得分计算的变异后，剩余可判定变异数|
|Mutation Score|1.0000（100%）|56 个有效变异全部被检测出|

本轮 MLIR Descriptor 变异测试的有效变异分母计算如下：

$$
116 - 60 - 0 - 0 = 56
$$

其中依次扣除 `EQUIVALENT`、`STILLBORN` 和 `INCONCLUSIVE`。因此：

$$
\text{Mutation Score}_{\text{MLIR}}
=
\frac{56}{56}
=
1.0000
$$

本次结果表示，针对本轮 `ame.msettyp` data descriptor 立即数所构造的 56 个有效变异，现有测试均成功检测到，没有出现 `SURVIVED`。60 个 `EQUIVALENT` mutant 均有对应等价性论证，因此不进入得分分母。

\---

## 3\. 多指令组合验证工作

### 3.1 Zip/Unzip 组合测试

Zip/Unzip 组合测试用于检查多条数据搬运指令连续执行时的数据交织、解交织及中间结果传递。

|组合长度|案例数量|
|-|-:|
|2 条指令|16|
|3 条指令|64|
|4 条指令|256|
|**合计**|**336**|

测试结果：Buddy 后端 336/336 PASS；Ruyi 后端 336/336 PASS；函数级机器码 336/336 IDENTICAL；比较错误 0。

### 3.2 Cross-Family 最小指令子集

在单指令和 Zip/Unzip 组合测试基础上，进一步构建跨指令族组合测试。当前最小子集选取已建立参考模型的 20 条操作，按 Column、Reduction、Row 和 Scatter 四个指令族组织。

|项目|配置|
|-|-|
|指令数量|20|
|指令族|4|
|数据类型|i32|
|索引类型|i32|
|矩阵规模|4×4|
|组合长度|2 条指令|
|指令关系|不同指令族的有序组合|
|数据依赖|后一条指令可直接消费前一条指令的输出|

本阶段枚举得到 284 种不同的有序指令对，并结合输入输出兼容关系生成 720 条组合案例。

示例：

```text
mcolid.ew
    |
    | output\[0]
    v
mcolshift.ew.x
```

后一条指令消费前一条指令的实际输出。该绑定关系会写入案例描述，并在 Oracle 计算和 MLIR 生成过程中保持一致。对于具有两个输出的 Zip/Unzip 操作，也考虑了双输出向第二条指令不同输入位置传递的情况。

|项目|数量|
|-|-:|
|不同有序指令对|284|
|组合案例|720|
|代表性 Pilot|5|

每个案例均包含指令序列、数据绑定、输入数据、MLIR 程序和 Oracle 预期结果。

### 3.3 Pilot 与全量测试

全量执行前先选取 5 条代表性案例进行 Pilot：

|案例|指令组合|
|-|-|
|1|`mcolgather.ew` → `mreduceadd.col`|
|2|`mcolid.ew` → `mcolgather.ew`|
|3|`mcolshift.ew.x` → `mrowzip.ew`|
|4|`mcolzip.ew` → `mrowscatadd.ew`|
|5|`mrowscatmax.ew` → `mrowgather.ew`|

Pilot 结果：5/5 Functional PASS、Buddy Oracle PASS、Ruyi Oracle PASS、Code IDENTICAL。

随后执行 720 条组合案例的全量测试。

**原始全量测试统计：**

|检查项目|结果|
|-|-:|
|总案例|720|
|Buddy Oracle PASS|720|
|Ruyi Oracle PASS|720|
|Code IDENTICAL|720|
|Comparison Errors|0|
|原始汇总 PASS|704|
|原始汇总 FAIL\_OR\_INCOMPLETE|16|

针对最后 16 条案例，进一步检查发现，它们均属于无外部输入的数据依赖组合：第一条指令生成的数据直接传递给第二条指令。原始验收逻辑要求必须存在输入回读记录，因此将这类案例归类为输入完整性失败。随后调整验收规则：

* 有外部输入的案例，正常执行输入完整性检查。
* 无外部输入的案例，标记为 `N/A\_NO\_INPUTS`。
* Buddy 和 Ruyi 两侧采用相同的适用性判定方式。

对原始运行记录进行离线证据审计后：

```text
N/A CASES: 16
EVIDENCE PASS: 16
EVIDENCE FAIL: 0
FAILED CASES: \[]
```

最终 720 条案例均有对应的执行、Trace、Oracle、ownership 和后端比较证据。



\---

## 4\. Buddy LLVM 与 Ruyi LLVM 双后端比较

本项目采用两条后端路径进行交叉验证。两条路径共享同一份 LLVM IR，分别完成目标代码生成和执行，再对编译结果、运行结果及函数级机器码进行比较。

### 4.1 共同前端：生成共享 LLVM IR

两条后端使用相同的前端处理结果，避免将前端 Lowering 差异混入后端比较。

1. 使用 `buddy-opt` 读取 MLIR，执行 AME Dialect Verify。
2. 执行 AME Dialect Lowering，将 AME 操作转换为后续 LLVM IR 表示。
3. 使用 `buddy-translate --buddy-to-llvmir` 生成 LLVM IR。
4. 保存共享 LLVM IR，例如 `buddy.ll`，供两条后端路径使用。

```text
Input MLIR
    |
    v
buddy-opt
    |
    | Verify + Lowering
    v
Lowered MLIR
    |
    v
buddy-translate
    |
    v
Shared LLVM IR (buddy.ll)
    |
    +---------------------------+
    |                           |
    v                           v
Buddy LLVM Backend         Ruyi LLVM Backend
```

### 4.2 路径 A：Buddy LLVM 后端

Buddy LLVM 使用共享 LLVM IR 生成 RISC-V 目标代码。

```text
Shared LLVM IR
      |
      v
  buddy-llc
      |
      v
RISC-V Assembly / Object
      |
      v
  Assembler + Linker
      |
      v
   Buddy ELF
      |
      v
   AME-gem5
      |
      v
Guest Output / Trace / CSR
```

主要工具：`buddy-llc`、RISC-V 汇编器及链接工具、`llvm-objdump`、AME-gem5。

Buddy 后端的目标指令选择配置使用：

```text
-mtriple=riscv64
-target-abi=lp64d
-mattr=+m,+xame,+xame-gem5
```

### 4.3 路径 B：Ruyi LLVM XAME 后端

Ruyi LLVM 读取同一份共享 LLVM IR，独立完成后端代码生成。

```text
Shared LLVM IR
      |
      v
  Ruyi Clang
      |
      v
RISC-V Assembly / Object
      |
      v
 Ruyi Linker
      |
      v
    Ruyi ELF
      |
      v
   AME-gem5
      |
      v
Guest Output / Trace / CSR
```

Ruyi 后端使用启用 XAME 的工具链，目标配置包括：

```text
-march=rv64gc\_ztt
-mabi=lp64d
```

具体编译和链接参数由对应批次的执行脚本统一管理。

### 4.4 双后端结果比较

两条后端分别生成 ELF 后，执行以下检查：

|比较维度|检查内容|
|-|-|
|编译结果|LLVM IR 是否能够正常生成目标汇编和目标文件|
|链接结果|是否成功生成可执行 ELF|
|Instruction Trace|目标 AME 指令是否实际执行、执行次数是否符合预期|
|AMESTATUS|AME 运行状态是否符合预期|
|Ownership|acquire、release 及 release 后 owner CSR 是否正确|
|Input Integrity|外部输入是否保持完整；无外部输入的组合按适用性标记|
|Oracle|gem5 实际输出是否与独立参考模型一致|
|Code Comparison|Buddy 与 Ruyi 被测函数机器码是否一致|

Oracle 比较检查程序实际执行结果是否符合指令语义；机器码比较检查两个后端对同一份 LLVM IR 的代码生成结果是否一致；Trace 检查确认目标指令确实在 gem5 中执行；AMESTATUS 与 Ownership 检查补充验证 AME 运行状态及资源管理过程。



### 4.5 3,580 条自动化案例的双后端比较口径

Phase 2 与 Phase 4 共包含 3,580 条自动化案例。Buddy 与 Ruyi 对同一份 LLVM IR 分别编译，累计完成 3,580 次函数级机器码比较，对应 232 份不同 LLVM IR 和 232 对不同对象文件。

原始函数级比较结果：

|函数级比较结果|数量|
|-|-:|
|IDENTICAL|3,577|
|SAME\_INSNS\_DIFF\_WORDS|0|
|SAME\_LENGTH\_DIFFERENT|3|
|DIFFERENT\_LENGTH|0|
|**合计**|**3,580**|

其中 3 条历史差异归入 R7-001。采用 `--code-model=medium` 进行独立复测后，3 条案例的 Buddy 链接均成功，函数级机器码 3/3 IDENTICAL，Oracle 3/3 PASS。



### 4.6 720 条 Cross-Family 案例的双后端执行与比较

Cross-Family 阶段的**720条案例都分别经过 Buddy LLVM 和 Ruyi LLVM 两条后端路径**。因此，每条案例都有一份 Buddy 侧执行结果和一份 Ruyi 侧执行结果，两侧均在相同的 AME-gem5 环境和对应运行配置下验证。

#### 单条案例的双后端执行流程

1. **生成共同输入。** 根据案例描述读取指令序列、外部输入和步骤间的数据绑定关系。共同前端使用 `buddy-opt` 完成 AME Dialect Verify 与 Lowering，再由 `buddy-translate` 生成该案例的共享 LLVM IR。
2. **执行 Buddy LLVM 路径。** 将共享 LLVM IR 输入 `buddy-llc`，生成 RISC-V 目标代码；随后汇编、链接生成 Buddy ELF，并在 AME-gem5 中运行，保存 guest 输出、Instruction Trace、AMESTATUS 和 Ownership 等记录。
3. **执行 Ruyi LLVM 路径。** 将同一份共享 LLVM IR 输入启用 XAME 的 Ruyi LLVM 工具链，生成 Ruyi 目标代码；随后完成汇编和链接生成 Ruyi ELF，并在相同 AME-gem5 环境中运行，保存对应的 guest 输出和运行记录。
4. **分别进行 Oracle 比较。** Python 参考模型根据同一份案例输入和步骤间绑定关系独立计算预期结果。Buddy 的 gem5 输出与 Oracle 比较一次，Ruyi 的 gem5 输出也与同一份 Oracle 预期结果独立比较。这样可以分别判断两个后端生成的程序是否符合指令语义。
5. **比较目标函数机器码。** 从 Buddy 和 Ruyi 对应的目标文件中提取被测函数，进行函数级机器码比较，记录 `IDENTICAL` 或差异类别。该项检查用于观察两个后端对同一份 LLVM IR 的代码生成结果是否一致，与 Oracle 语义比较分别统计。

整体流程可以概括为：

```text
                 One Cross-Family Case
                          |
                          v
                 Shared Frontend
          buddy-opt Verify + Lowering
                          |
                          v
                  buddy-translate
                          |
                          v
                  Shared LLVM IR
                    /       \\
                   /         \\
                  v           v
          Buddy LLVM       Ruyi LLVM
            buddy-llc       Ruyi Clang
                |               |
          Buddy Object      Ruyi Object
                |               |
          Buddy Linker      Ruyi Linker
                |               |
            Buddy ELF         Ruyi ELF
                |               |
                v               v
             AME-gem5        AME-gem5
                |               |
          Buddy Output      Ruyi Output
                |               |
                v               v
           Buddy vs Oracle  Ruyi vs Oracle

          Buddy Object <----> Ruyi Object
              Function-level Code Comparison
```

#### 720 条案例的比较结果

由于每条案例都分别执行两个后端，本批次分别形成 720 份 Buddy 侧执行记录和 720 份 Ruyi 侧执行记录。验收结果如下：

|检查项目|结果|含义|
|-|-:|-|
|Cross-Family 组合案例|720|本批次不同的两指令组合案例数|
|Buddy gem5 执行证据|720/720|720 条案例均有 Buddy 后端运行证据|
|Ruyi gem5 执行证据|720/720|同样的 720 条案例均有 Ruyi 后端运行证据|
|Buddy Oracle|720/720 PASS|Buddy 输出逐条与独立 Oracle 比较，全部通过|
|Ruyi Oracle|720/720 PASS|Ruyi 输出逐条与独立 Oracle 比较，全部通过|
|函数级机器码|720/720 IDENTICAL|每条案例对应的 Buddy/Ruyi 被测函数机器码均一致|
|Comparison Errors|0|后端比较过程未记录比较错误|
|最终证据审计|720/720 PASS|按修正后的验收规则复核后，全部案例通过|

这些结果分别回答三个问题：

* **程序是否正确执行：** Buddy 和 Ruyi 两侧均有 720/720 的 gem5 执行证据，且目标指令 Trace、AMESTATUS 和 Ownership 等检查纳入验收。
* **执行结果是否符合语义：** 两侧输出分别与独立 Oracle 比较，均为 720/720 PASS。
* **两个后端生成的代码是否一致：** 720 条案例的被测函数机器码比较结果均为 `IDENTICAL`。

需要区分的是，`IDENTICAL` 只说明本批次中两个后端生成的被测函数机器码一致；语义正确性由两侧各自与 Oracle 的比较结果确认。机器码一致本身不能替代 Oracle 验证。

其中 16 条无外部输入案例通过 `N/A\_NO\_INPUTS` 适用性规则完成离线证据复核，具体统计见第 3.3 节。

\---

## 5\. 测试环境

项目主要在 Linux 服务器环境中开展。不同测试批次使用的工具版本以对应运行环境配置为准。

|环境项目|配置|
|-|-|
|OS|Ubuntu 26.04.1 LTS|
|Kernel|7.0.0-43-generic|
|Architecture|x86\_64|
|CPU|Hygon C86-4G|
|CPU Cores|32|
|Python|3.12.14|
|NumPy|2.1.2|
|Buddy MLIR|v0.1.9|
|LLVM|24.0.0git|
|Ruyi LLVM|启用 XAME 的 Ruyi 工具链|
|AME-gem5|25.1.1.1-dev|
|RISC-V ABI|`lp64d`|

主要工具：`buddy-opt`、`buddy-translate`、`buddy-llc`、Ruyi Clang、RISC-V 汇编及链接工具、`llvm-objdump` 和 AME-gem5。

常用目标配置：

```text
Buddy LLVM:
-mtriple=riscv64
-target-abi=lp64d
-mattr=+m,+xame,+xame-gem5

Ruyi LLVM:
-march=rv64gc\_ztt
-mabi=lp64d
```

测试运行前后均执行环境及历史工程哈希检查，以记录测试环境的一致性。

\---

## 6\. 负向测试、问题定位与 Enhancement 提交

除正向语义验证外，项目还对 AME Dialect 的非法输入处理、矩阵配置检查和运行时状态检查开展了独立负向测试。

该部分测试主要检查：

1. 不符合当前 XAME profile 的矩阵形状能否得到明确诊断；
2. 矩阵元素类型及同一操作的操作数类型不一致时，编译器能否进行检查；
3. 矩阵寄存器未初始化或 descriptor 非法时，能否在编译阶段识别并给出诊断。

### 6.1 负向测试设计与总体结果

本阶段构造了 20 条非法 AME Dialect MLIR 输入，覆盖操作数结构、操作名称、矩阵形状、元素类型、结果类型、指针类型、descriptor、矩阵状态及操作数别名等场景。

编译阶段结果：

|结果分类|数量|判定方式|
|-|-:|-|
|DIAG|12|编译器正常输出错误诊断并拒绝输入|
|SIGNAL|2|工具进程发生 SIGSEGV 或 SIGABRT|
|ACCEPT|6|非法输入通过编译链并生成汇编|
|TIMEOUT|0|编译过程超时|
|**Total**|**20**||

对于 6 条 ACCEPT 案例，进一步使用 AME Clang、LLD 和 AME-gem5 执行运行时检查。

|运行时结果|数量|
|-|-:|
|GUEST\_PASS|4|
|GUEST\_FAIL|2|
|TRAP|0|
|GEM5\_FAIL|0|
|STAGE\_FAIL|0|
|**Total**|**6**|

GUEST\_FAIL 表示 guest checker 检测到 AMESTATUS 或矩阵输出与预期不符，guest 本身正常退出，并非 gem5 模拟器崩溃。

### 6.2 矩阵形状与 XAME Profile 检查

当前负向测试环境使用 TileSide=4、UDS=32 的 XAME profile，正向测试矩阵形状为 4×4。

**N05：8×8 矩阵**

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
```

|阶段|结果|
|-|-|
|Verify|PASS|
|Lowering|PASS|
|Translate|PASS|
|LLC|SIGABRT|
|Exit Code|134|

核心错误信息：

```text
LLVM ERROR:
ZTT matrix shape does not match the selected xame profile
```

该输入通过前端检查和 LLVM IR 转换，在后端指令选择阶段因矩阵形状与所选 profile 不匹配而异常终止。

**N06：2×2 矩阵**

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
```

|阶段|结果|
|-|-|
|Verify|PASS|
|Lowering|PASS|
|Translate|SIGSEGV|
|Exit Code|139|

该输入在 LLVM IR 转换阶段触发段错误，没有产生正常的编译诊断。

**改进方向：** 在 Dialect Verify 或适当的编译阶段检查矩阵形状与目标 XAME profile 的匹配关系；对不支持的矩阵形状给出明确诊断；避免在 Translate 或 LLC 阶段因非法形状输入导致异常退出。

### 6.3 矩阵元素类型与操作数一致性检查

**N04：i64 矩阵**

```mlir
!m = !llvm.target<"riscv.ztt.matrix", i64, 4, 4>
```

测试 profile 的 UDS 为 32 位。该案例通过 Verify、Lowering、Translate 和 LLC，但后端仍生成 i32 对应指令；`msettyp` 使用的 descriptor 为 `0x40000020`，gem5 结果与合法 i32 控制案例一致。

该结果表明，当前编译链没有将 MLIR 声明中的 i64 元素类型作为有效的指令类型约束进行检查。

**N11：混合 i32/i64 矩阵操作数**

该案例将 `mcolgather.ew` 的一个矩阵操作数设置为 i64，其他矩阵操作数保持 i32。

观察结果：

* LLVM IR 保留了混合类型的 intrinsic 签名。
* 后端仍生成标准 i32 `mcolgather.ew` 指令。
* gem5 结果与合法 i32 控制案例一致。
* 编译过程中没有给出矩阵元素类型不一致的诊断。

该结果说明同一矩阵操作的输入元素类型一致性缺少有效约束。

**改进方向：** 加强矩阵元素类型与当前 XAME profile 的一致性检查；检查同一 AME 操作的矩阵输入和输出元素类型是否满足约束；对不支持的类型组合给出明确的编译诊断。

### 6.4 矩阵寄存器初始化与 Descriptor 检查

**N08：未设置矩阵类型直接加载**

正常矩阵使用流程为：

```text
ame.msettyp
      |
      v
   ame.mls.rm
      |
      v
  Matrix Register
      |
      v
   ame.mss.rm
```

N08 故意省略目标矩阵寄存器的 `ame.msettyp`，编译器仍接受输入并生成：

```asm
mls.rm m0, a0
```

gem5 运行结果：AME acquire/release 检查通过；`amestatus = 0x0000000000000001`；目标矩阵 m0 的 16 个 word 均保持为零；没有触发 trap；Guest checker 检查失败。

**N20：Descriptor 为零**

该案例将 `msettyp` 的 descriptor 设置为零，编译器仍接受并生成：

```asm
msettyp m0, zero
```

随后执行矩阵加载、`mcolgather.ew` 和存储操作。gem5 运行结果同样表现为：AME acquire/release 检查通过；`amestatus = 0x0000000000000001`；目标矩阵输出为全零；没有触发 trap；Guest checker 检查失败。

**改进方向：** 检查矩阵寄存器在首次使用前是否完成有效的数据类型初始化；对缺少初始化状态的矩阵操作提供诊断；对非法或零值 descriptor 增加适用的合法性检查。

### 6.5 上游 Enhancement Issue

针对矩阵形状、矩阵元素类型一致性以及矩阵状态/descriptor 检查这三类问题，已将相关测试观察、触发条件、编译阶段结果、gem5 运行结果和改进建议合并提交至 Buddy MLIR 上游。

**GitHub Issue：**

[Enhancement #1111 — Improve AME Dialect validation and diagnostics for matrix configurations](https://github.com/buddy-compiler/buddy-mlir/issues/1111)

Issue 使用 `enhancement` 和 `AME` 标签，覆盖以下内容：

|问题类别|对应案例|主要观察|
|-|-|-|
|矩阵形状与 Profile 检查|N05、N06|不支持的形状通过前端检查，随后在 LLC/Translate 阶段异常退出|
|矩阵元素类型检查|N04、N11|i64 矩阵或混合 i32/i64 操作数缺少有效类型诊断|
|矩阵状态与 Descriptor 检查|N08、N20|非法矩阵状态通过编译，运行时 AMESTATUS 非零且输出矩阵全零|

该 Issue 的目标是完善 AME Dialect 对矩阵配置的静态检查和错误诊断，使非法输入能够在合适的编译阶段被识别，并提供可定位的错误信息。

**相关复现文件：**

```text
AME\_Dialect\_testing/
└── Negative\_AME\_Dialect\_Probes/
    ├── manifest.tsv
    └── mlir/
        ├── N04\_elem\_i64.mlir
        ├── N05\_shape\_8x8.mlir
        ├── N06\_shape\_2x2.mlir
        ├── N08\_load\_untyped.mlir
        ├── N11\_mixed\_elem\_type.mlir
        └── N20\_descriptor\_zero.mlir
```

相关运行结果：

```text
AME\_Dialect\_testing/results/
├── negative-dialect-r7.20261209-010535/
└── negative-dialect-gem5-r7.20261209-010659/
```



### 6.6 其他失败隔离与复现结果

Phase 6 还对前期测试中的链接行为和浮点 Reduction 结果开展了单变量隔离与最小复现。

|编号|测试内容|结果|
|-|-|-|
|R7-001|Buddy LLVM 默认 small code model 与 medium code model 的链接行为|3 个 subject 默认配置链接失败；medium 配置下 3/3 链接成功|
|R7-002|FP `mreduceadd` 归约结合树结果对比|70 条非平凡线与左深树结果一致，其中 8 条仅匹配左深树结果|
|R7-003|2×2 矩阵最小输入|`buddy-translate` SIGSEGV，退出码 139|
|R7-004|8×8 矩阵输入|`buddy-llc` 指令选择阶段 SIGABRT，退出码 134|
|R7-005|i64 矩阵、Int32 descriptor 和混合 i32/i64 操作数|记录 Verify、Lowering、LLVM IR 与汇编阶段的接受情况|
|R7-006|未类型化矩阵寄存器加载和零 `msettyp` descriptor|记录编译阶段接受情况及运行时状态|

R7-001 采用单变量对照，比较默认 small code model 与显式 `--code-model=medium` 的行为。3 个 subject 在默认配置下链接返回码为 1，在 medium 配置下返回码为 0。独立复测中，Buddy 链接 3/3 成功、函数级机器码 3/3 IDENTICAL、Oracle 3/3 PASS。

R7-002 对 FP `mreduceadd` 的输出开展结合树比较，用于记录浮点归约结果与计算顺序之间的关系。相关观察作为独立测试记录，不与矩阵配置类 Enhancement 问题混为一类。

\---

## 7\. 项目阶段性成果与后续计划

### 7.1 主要测试成果

|阶段|测试内容|案例数量|主要结果|
|-|-|-:|-|
|手写 Dialect|R7 基础指令验证|20|全部执行成功|
|Phase 2|自动化单指令测试|1,258|1,238 条合法案例、20 条负向案例|
|Phase 3|独立 Oracle 验证|1,258|合法案例 Oracle 比较及负向案例契约检查通过|
|Phase 4|数据类型及压力测试|2,322|全部 Oracle PASS|
|Phase 5|语义变异测试|模型层 388；MLIR 层 56 个有效变异|两层 Mutation Score 均为 1.0000|
|Phase 6|失败隔离与问题归档|R7-001 至 R7-006|完成分类、复现和证据归档|
|Ruyi 后端比较|Phase 2/4 双后端编译及函数级比较|3,580|3,577 IDENTICAL；3 项经 R7-001 复测后 3/3 IDENTICAL|
|Zip/Unzip|多指令组合测试|336|双后端通过|
|Cross-Family|跨指令族两指令组合|720|最终证据审查 720/720 PASS|
|负向 Dialect|非法输入编译与运行时检查|20|12 DIAG、2 SIGNAL、6 ACCEPT；其中 2 条运行时检查失败|

注：上述批次具有不同的测试目的和案例范围，部分测试范围存在重叠，不能直接相加作为互不重复的测试案例总数。3,580 条自动化案例的 gem5 执行后端分布及 720 条 Cross-Family 的离线复核口径，见第 4 节和第 3.3 节。

### 7.2 主要技术成果

**1. 建立 R7 指令验证链路**

完成手写 Dialect 到 AME-gem5 的端到端验证，建立后续自动化测试的执行基础。

**2. 建立独立参考模型**

通过 Python 实现指令语义和浮点计算模型，为单指令及组合指令提供独立的预期结果。

**3. 建立自动化测试生成机制**

实现针对不同指令、数据类型、边界条件和指令组合的案例生成，降低大规模测试的人工构建成本。

**4. 实现双后端比较**

通过共享 LLVM IR 的方式对 Buddy LLVM 和 Ruyi LLVM 进行独立后端测试，并对生成的目标函数机器码进行比较。

**5. 扩展跨指令族组合验证**

从单指令执行扩展到具有真实数据依赖的两指令组合，建立不同指令族之间的组合验证流程。

**6. 形成上游问题反馈**

通过负向 Dialect 测试发现矩阵形状、元素类型一致性和矩阵状态/descriptor 检查方面的问题，并整理为 Buddy MLIR Enhancement Issue #1111，提供对应复现案例和测试证据。

### 7.3 当前工作范围与后续计划

目前已经完成的测试主要集中在 R7 已建模的 20 条操作及其相关组合。Cross-Family 阶段采用 i32、4×4 矩阵和两条不同指令族的组合配置，已经形成案例生成、Oracle 计算、双后端执行及结果审查流程。

后续可以从以下几个方向继续推进：

**扩展数据类型**

在当前 i32 组合测试基础上，逐步增加 u32、FP16、BF16、FP32 及其他规范支持的数据类型组合，重点关注输入输出兼容性、数据解释和浮点舍入行为。

**扩展矩阵规模**

从当前 4×4 矩阵逐步扩展到其他合法矩阵规模，重点检查索引行为、数据搬运边界、行列方向操作及不同规模下的指令组合结果。

**扩展组合长度**

从两指令组合扩展到三条、四条甚至更长的指令序列，增加中间结果复用和多级数据依赖场景。

**增加复杂语义组合**

重点关注 Gather 与 Scatter、Reduction 与后续数据搬运、Shift 与 Zip/Unzip、多输出指令与后续操作，以及重复索引和特殊浮点数据在组合场景中的传播。

**持续完善自动化验收**

进一步完善输入输出完整性检查、Oracle 比较、Trace 检查及双后端差异分析，确保测试结果能够通过原始运行记录进行复核。

\---

## 8\. 复现测试

以下命令以 Linux 服务器环境为例。执行前请根据实际安装位置设置工具链路径。

### 8.1 配置环境变量

```bash
export BUDDY\_BIN="$HOME/AME\_Dialect\_env/buddy-v0.1.9/bin"
export AME\_GEM5="$HOME/AME\_gem5-ztt"

export CLANG="$AME\_GEM5/toolchain/install/bin/clang"
export LLVM\_OBJDUMP="$AME\_GEM5/toolchain/install/bin/llvm-objdump"
export GEM5\_BIN="$AME\_GEM5/build/RISCV/gem5.opt"

export RUYI\_CLANG="$HOME/AME\_Dialect\_env/ruyi-build/bin/clang"

export PATH="$BUDDY\_BIN:$PATH"
```

如果某个测试批次使用了不同版本的 Buddy 工具，请按该批次记录的环境配置调整 `BUDDY\_BIN`。

### 8.2 负向 Dialect 测试

进入负向测试脚本所在目录：

```bash
cd \~/AME\_Dialect\_testing
```

设置环境：

```bash
export BUDDY\_BIN="$HOME/AME\_Dialect\_env/buddy-v0.1.9/bin"
export AME\_GEM5="$HOME/AME\_gem5-ztt"
export LLVM\_ROOT="$AME\_GEM5/toolchain/install"
export GEM5\_BIN="$AME\_GEM5/build/RISCV/gem5.opt"
```

执行编译阶段负向测试：

```bash
./run\_negative\_dialect\_r7.sh
```

对编译阶段接受的案例继续执行 gem5 运行时检查：

```bash
./run\_negative\_dialect\_gem5\_r7.sh
```

结果目录：

```text
results/negative-dialect-r7.20261209-010535/
results/negative-dialect-gem5-r7.20261209-010659/
```

### 8.3 Cross-Family 生成器测试

进入验证仓库：

```bash
cd \~/gem5\_verification

python3 -m py\_compile scripts/cross\_family/\*.py
python3 scripts/cross\_family/test\_cross\_family\_generator.py
```

生成器单元测试覆盖指令目录、有序指令组合数量、代表性 Pilot、MLIR ownership helper、跨步骤输出绑定，以及 C 函数参数数量与 MLIR 函数签名一致性。

### 8.4 生成 720 条组合案例

```bash
cd \~/gem5\_verification

DESIGN\_RUN="r7-xf-design-$(date -u +%Y%m%dT%H%M%SZ)"

python3 scripts/cross\_family/run\_cross\_family\_batch.py \\
  --repo-root "$PWD" \\
  --out "$PWD/results/r7\_cross\_family/$DESIGN\_RUN" \\
  --seed 20261211
```

生成结果保存在：

```text
results/r7\_cross\_family/<DESIGN\_RUN>/
```

### 8.5 执行 Pilot

```bash
PILOT\_RUN="r7-xf-pilot-$(date -u +%Y%m%dT%H%M%SZ)"

python3 scripts/cross\_family/execute\_cross\_family\_batch.py \\
  --repo-root "$PWD" \\
  --cases-root "$PWD/results/r7\_cross\_family/$DESIGN\_RUN" \\
  --run-root "$PWD/results/r7\_cross\_family\_runs/$PILOT\_RUN" \\
  --pilot-only
```

确认 Pilot 案例的编译、执行、Trace、Oracle 和双后端比较结果后，再进行全量执行。

### 8.6 执行全量组合测试

```bash
FULL\_RUN="r7-xf-full-$(date -u +%Y%m%dT%H%M%SZ)"

python3 scripts/cross\_family/execute\_cross\_family\_batch.py \\
  --repo-root "$PWD" \\
  --cases-root "$PWD/results/r7\_cross\_family/$DESIGN\_RUN" \\
  --run-root "$PWD/results/r7\_cross\_family\_runs/$FULL\_RUN"
```

全量结果保存在：

```text
results/r7\_cross\_family\_runs/<FULL\_RUN>/
```

主要结果文件：

```text
summary.csv
summary.json
summary\_stats.json
```

每条案例还会保留独立的编译日志、gem5 运行记录、Trace、Oracle 比较结果及后端比较信息。

### 8.7 检查代码变更

```bash
python3 -m py\_compile scripts/cross\_family/execute\_cross\_family\_batch.py

git diff --check
git status --short
```

\---

## 9\. 结果判定与项目总结

### 9.1 结果判定

|检查项|含义|
|-|-|
|Compile|MLIR、LLVM IR、汇编及目标文件生成状态|
|Link|ELF 链接状态|
|gem5|目标程序仿真执行状态|
|Trace|目标指令是否实际执行及执行记录|
|Oracle|实际输出与独立参考结果的比较|
|AMESTATUS|AME 运行状态检查|
|Ownership|AME 资源获取、释放及释放后状态|
|Input Integrity|适用输入的完整性检查|
|Code Comparison|Buddy 与 Ruyi 目标函数机器码比较|

最终功能验收结合适用的执行记录、Trace、运行状态、输入输出检查和 Oracle 结果进行判定。

### 9.2 总结

本项目围绕 AME Dialect R7 指令，逐步建立了从手写 Dialect 基线验证、自动化单指令测试、独立 Oracle 建模，到多指令组合测试和双后端比较的验证体系。

在单指令层面，完成了 20 条 R7 操作的基础验证，并通过 Phase 2、Phase 3 和 Phase 4 扩展测试案例、语义判定和数据类型覆盖。Phase 5 进一步通过模型层与 MLIR descriptor 层的语义变异测试，检查测试集识别预设错误的能力。

在组合验证层面，完成了 Zip/Unzip 多长度组合测试，并进一步构建了覆盖 20 条已建模操作、284 种不同有序指令对的 Cross-Family 测试设计，生成并执行 720 条两指令组合案例。

在后端验证层面，通过共享 LLVM IR 对 Buddy LLVM 和 Ruyi LLVM XAME 进行独立编译与 gem5 执行，并结合 Oracle、Instruction Trace、AMESTATUS、Ownership 和函数级机器码比较，形成多维度的验证证据。

在问题定位方面，通过 20 条负向 Dialect 输入检查编译器对非法矩阵形状、元素类型不一致和矩阵状态配置的处理行为，并将相关发现整理为 Buddy MLIR 上游 Enhancement Issue #1111，提供复现输入和运行证据。

