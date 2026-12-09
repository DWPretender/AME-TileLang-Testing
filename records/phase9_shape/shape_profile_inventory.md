# Phase 9.1 — Shape / Profile 能力盘点（只读）

- 采集时间（UTC）：2026-12-08T07:59:47.611020+00:00
- 模式：`read-only (version / sha256 / source grep / binary strings / write-free parse probe)`
- 机器可读证据：`records/phase9_shape/shape_inventory.json`（本文件由 `src/phase9_shape/phase91_report.py` 从该 JSON 渲染，不含手写数字）
- 决策口径：`records/decisions.md` D-061

## 0. 一句话结论

| N | 规范（§4.1 AME_NELEM 为 4 的幂） | Buddy/Ruyi LLVM 层 | 匹配的 XAME profile | gem5 AMENLEN=4 匹配 | 本阶段处置 |
|---:|---|---|---|---|---|
| 2 | 允许（4 = 4^1） | 拒绝 | 无 | 否 | 编译探针（预期 translate 崩溃，R7-003）；不跑 gem5 |
| 4 | 允许（16 = 4^2） | 接受 | xame-gem5 | 是 | 全链路 + gem5 端到端 + Oracle |
| 8 | 允许（64 = 4^3） | 接受 | default | 否 | COMPILE_ONLY（默认 profile，不带 +xame-gem5）；GEM5_RUNTIME = NOT_RUN |
| 16 | 允许（256 = 4^4） | 拒绝 | 无 | 否 | 编译探针（预期 LLVM 层干净拒绝）；不跑 gem5 |

**不得从编译成功推断 gem5 支持**（任务书 §3）。gem5 的支持只能来自模拟器源码与硬编码的 AMENLEN（见 §3）。

## 1. 工具真实身份（版本 / sha256 / commit）

| 工具 | 路径 | 版本（工具自报） | sha256（前 16 位） |
|---|---|---|---|
| `buddy-opt` | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/buddy-opt` | LLVM (http://llvm.org/): | `b13e9b148f80558d…` |
| `buddy-translate` | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/buddy-translate` | LLVM (http://llvm.org/): | `7eca2d405552c7ef…` |
| `buddy-llc` | `/home/dw/AME_Dialect_env/buddy-v0.1.9/bin/buddy-llc` | LLVM (http://llvm.org/): | `37814e242994f651…` |
| `ruyi-clang` | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/clang` | clang version 24.0.0git | `56a6ef881bd84536…` |
| `ruyi-llvm-mc` | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/llvm-mc` | LLVM (http://llvm.org/): | `a18be853fa2f96ec…` |
| `ruyi-llvm-objdump` | `/home/dw/AME_Dialect_env/ruyi-xame/build/bin/llvm-objdump` | LLVM (http://llvm.org/): | `2529b82bcc199edd…` |
| `old-ruyi-clang` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/clang` | clang version 24.0.0git (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1) | `147c686e7f16df4f…` |
| `old-ruyi-ld.lld` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/ld.lld` | LLD 24.0.0 (https://github.com/OpenXiangShan/AME_llvm.git d51ccae5a8430cf11c91f5c1a562307e8fd3faf1) (compatible with GNU linkers) | `a9500185dea478ac…` |
| `old-ruyi-llvm-objdump` | `/home/dw/AME_gem5-ztt/toolchain/install/bin/llvm-objdump` | LLVM (http://llvm.org/): | `9317cb20af954baf…` |
| `gem5.opt` | `/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt` | Build information: / gem5 version 25.1.1.1-dev / compiled Nov 18 2026 03:44:44 | `230da6a00e70d15c…` |
| `ame_config.py` | `/home/dw/AME_gem5-ztt/example/ame_config.py` | (python 配置脚本，无 --version) | `8f7b55f8c97f2eb1…` |

完整 sha256 与 `records/environment_snapshot.sha256` 一致（Phase 9 开始前 `sha256sum -c` 15/15 OK）。

### Git commit 可获得性

| 对象 | 路径 | 是否 git | HEAD / 说明 |
|---|---|---|---|
| new_ruyi_src | `/home/dw/AME_Dialect_env/ruyi-xame/llvm-project` | 否 | 非 git；commit 不可本地核验 |
| ame_gem5 | `/home/dw/AME_gem5-ztt` | 否 | 非 git；commit 不可本地核验 |
| buddy_src_unrelated | `/home/dw/AME_Dialect_env/buddy/source` | 是 | 3eb2730da284fe38a5c8498a42b69c619c70d0ad |

- Buddy-MLIR：v0.1.9 release tarball (binaries report only 'LLVM version 24.0.0git')；源码 **不可得**（NOT verifiable locally (release tarball, no .git); release tag per records/environment_snapshot.json = 100cd561b3fd817044f33aa7d235dd7413d49f03）。`/home/dw/AME_Dialect_env/buddy/source` 是另一棵**不含 Ztt dialect** 的树（HEAD 3eb2730da284fe38a5c8498a42b69c619c70d0ad），不作为证据。
- 新 Ruyi XAME：commit 542365c9 (tarball ruyi-xame-542365c9.tar.gz; not git-verifiable locally)；**有源码**，本盘点的 LLVM 层结论直接引用源码行号。
- 旧 Ruyi（在用）：commit d51ccae5a8430cf11c91f5c1a562307e8fd3faf1 (embedded in clang --version)；无源码，仅二进制字符串证据。
- AME-gem5：NOT verifiable locally (not a git repo); claimed 6677b2c8 per environment_snapshot.json；有源码，直接引用源码行号。

## 2. Buddy-MLIR / 新 Ruyi：target-extension shape 约束（LLVM 层）

### 2.1 源码（新 Ruyi 树，`RISCVXAME.h` — 两个固定 profile）

```cpp
19:   unsigned TileSide;
24:   static constexpr unsigned UnitBits = 32;
27:     return TileSide * TileSide * UnitBits / 8;
30:   constexpr unsigned getAccMImages() const { return MaxElementBits / UnitBits; }
33: inline constexpr XAMEProfile XAMEDefaultProfile{8, 16, 8, 64};
34: inline constexpr XAMEProfile XAMEGem5Profile{4, 32, 4, 128};
36: constexpr XAMEProfile getXAMEProfile(bool Gem5) {
37:   return Gem5 ? XAMEGem5Profile : XAMEDefaultProfile;
```

| profile | TileSide | M 寄存器 | Acc 寄存器 | MaxElementBits | UnitBits | M 寄存器字节 | 选通方式 |
|---|---:|---:|---:|---:|---:|---:|---|
| `default` | 8 | 16 | 8 | 64 | 32 | 256 | Ruyi: `-march=rv64gc_xame`；Buddy-llc: `-mattr=+m,+a,+f,+d,+c,+xame` |
| `xame-gem5` | 4 | 32 | 4 | 128 | 32 | 64 | Ruyi: `-march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5`；Buddy-llc: `-mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5` |

### 2.2 源码（`Type.cpp` checkParams — 只接受 4×4 或 8×8 正方形）

```cpp
973:   if (TTy->Name == "riscv.ztt.matrix" || TTy->Name == "riscv.ztt.acc") {
988:           "ZTT element width must be a power of two up to the profile limit");
990:     if ((Side != 4 && Side != 8) || TTy->getIntParameter(1) != Side)
992:           "ZTT requires a 4 by 4 or 8 by 8 element square");
1058:   if (Name == "riscv.ztt.matrix" || Name == "riscv.ztt.acc") {
```

### 2.3 源码（`RISCVISelDAGToDAG.cpp` — shape 必须等于所选 profile 的 TileSide，否则 `report_fatal_error`）

```cpp
41:   const auto Profile = RISCV::getXAMEProfile(Subtarget->hasXAMEGem5());
53:           report_fatal_error("ZTT matrix values require xame");
55:             MT->getIntParameter(0) != Profile.TileSide ||
56:             MT->getIntParameter(1) != Profile.TileSide)
57:           report_fatal_error("ZTT matrix shape does not match the selected "
61:           report_fatal_error("ZTT element width exceeds the selected xame "
```

### 2.4 实测：LLVM IR 解析探针（新 Ruyi clang `-x ir`，最小 `declare`）

| N | rc | 接受 | 首条诊断 |
|---:|---:|---|---|
| 2 | 1 | **否** | `error: ZTT requires a 4 by 4 or 8 by 8 element square` |
| 4 | 0 | **是** | `overriding the module target triple with riscv64-unknown-unknown-elf [-Woverride-module]` |
| 8 | 0 | **是** | `overriding the module target triple with riscv64-unknown-unknown-elf [-Woverride-module]` |
| 16 | 1 | **否** | `error: ZTT requires a 4 by 4 or 8 by 8 element square` |

结论：**2×2 与 16×16 在 LLVM IR 解析阶段即被干净拒绝**（rc=1，带诊断），不会进入 ISel；4×4 与 8×8 通过解析，但 ISel 还会检查 shape 是否等于所选 profile 的 TileSide。

### 2.5 Buddy 二进制中的同一组诊断（无源码；字符串池证据）

| 工具 | 命中的诊断片段 |
|---|---|
| `buddy-opt` | square_rule_frag1: `to the profile limitZTT requires a 4 by 4 or 8 by 8 8 eleme`<br>shape_profile_mismatch: `ZTT matrix shape does not match the selected xame profile`<br>profile_limit: `ionanal square countZTT element width must be a power of two up to the profile limitZTT requires a 4`<br>requires_xame: `ZTT matrix values require xame`<br>feature_xame_gem5: `xame-gem5`<br>square_count_frag1: `y 8 8 element squareZTT square count must form a complete packed r`<br>square_count_frag2: `are count must form a complete packed regd register grouptarget extension typ` |
| `buddy-translate` | square_rule_frag1: `to the profile limitZTT requires a 4 by 4 or 8 by 8 8 eleme`<br>profile_limit: `ionanal square countZTT element width must be a power of two up to the profile limitZTT requires a 4`<br>square_count_frag1: `y 8 8 element squareZTT square count must form a complete packed r`<br>square_count_frag2: `are count must form a complete packed regd register grouptarget extension typ` |
| `buddy-llc` | square_rule_frag1: `to the profile limitZTT requires a 4 by 4 or 8 by 8 8 eleme`<br>shape_profile_mismatch: `ZTT matrix shape does not match the selected xame profile`<br>profile_limit: `ionanal square countZTT element width must be a power of two up to the profile limitZTT requires a 4`<br>requires_xame: `ZTT matrix arguments require xame`<br>feature_xame_gem5: `xame-gem5`<br>square_count_frag1: `y 8 8 element squareZTT square count must form a complete packed r`<br>square_count_frag2: `are count must form a complete packed regd register grouptarget extension typ` |

Buddy v0.1.9 的 LLVM 层与新 Ruyi 嵌入**相同文本**的 ZTT 诊断（`ZTT requires a 4 by (4 or 8 by 8) element square`、`ZTT matrix shape does not match the selected xame profile`、`xame-gem5`），据此认定两者 profile 集合一致（{4, 8}）。此为二进制字符串推断，**非源码核验**；Phase 9.2 的实测结果为准。

### 2.6 旧 Ruyi（`boscztt` 命名）

- 诊断：`a function using boscztt types cannot change the translation unit's matrix profile`、`boscztt type %0 is not available in the %1 profile`
- profile 取值：`ame-gem5I9`, `ame-gem5H3N`, `profile (default or ame-gem5)`
- `-mboscztt-profile=not-a-profile` → `clang: error: unsupported argument 'not-a-profile' to option '-mboscztt-profile='`（只列出 default / ame-gem5 两个 profile）
- 旧 Ruyi 在 Phase 9 只用作 **Buddy 汇编的汇编器与链接器**（历史路线），其 profile 约束与 Phase 9.2 的 ASSEMBLER 列直接相关。

## 3. AME-gem5：AMENLEN / AMEUDSZ 是否可配置

### 3.1 硬编码初值（`isa.cc`）与只读 CSR（写入被忽略）

```cpp
214:     [MISCREG_AMENLEN]       = "AMENLEN",
215:     [MISCREG_AMEUDSZ]       = "AMEUDSZ",
511:     miscRegFile[MISCREG_AMENLEN] = 4;
512:     miscRegFile[MISCREG_AMEUDSZ] = 32;
775:       case MISCREG_AMENLEN:
776:       case MISCREG_AMEUDSZ:
1125:           case MISCREG_AMENLEN:
1126:           case MISCREG_AMEUDSZ:
```

- `miscRegFile[MISCREG_AMENLEN] = 4;` / `= 32;` 为**唯一初值**；`case MISCREG_AMENLEN: case MISCREG_AMEUDSZ: case MISCREG_AMEOWN: break;` → **写入被静默忽略**，guest 无法改变。
- CSR 地址（`misc.hh`）：`amenlen` = 0xCC0，`ameudsz` = 0xCC1。

### 3.2 R7 指令的执行路径**结构上**按 AMENLEN 参数化（`zttTileLen`）

```cpp
848: zttTileLen(ExecContext *xc, const ZttTypeInfo &type, uint32_t &len)
850:     const RegVal configuredLen = xc->readMiscReg(MISCREG_AMENLEN);
857:     const uint64_t tileBits = uint64_t(len) * len * type.bits;
858:     if (tileBits > RiscvISA::MatRegContainer::size() * 8) {
868:     const RegVal configuredUnitBits = xc->readMiscReg(MISCREG_AMEUDSZ);
889:     const RegVal configuredUnitBits = xc->readMiscReg(MISCREG_AMEUDSZ);
925:     return uint64_t(len) * len * xc->readMiscReg(MISCREG_AMEUDSZ);
1005:     const uint64_t tileBits = uint64_t(len) * len * type.bits * factor;
1006:     if (tileBits > RiscvISA::MatRegContainer::size() * 8) {
```

- `ztt_arith.isa`（含全部 R7 算术格式）：`zttTileLen(` 引用 25 处，直接读 `MISCREG_AMENLEN` 0 处。
- `ztt_mem.isa`（mls/mss 等）：`zttTileLen(` 引用 4 处；另在 mls.1r/mss.1r/mmove 路径直接读 `MISCREG_AMENLEN` 3 处。
- 容量常量（`types.hh`）：`194: constexpr unsigned MaxMatLenInBits = 2048;`; `195: constexpr unsigned MaxMatLenInBytes = MaxMatLenInBits >> 3;`; `196: constexpr unsigned MaxMatRowLenInBits = 128;`; `197: constexpr unsigned MaxMatRowLenInBytes = MaxMatRowLenInBits >> 3;`

### 3.3 运行时配置入口：**不存在**

- `RiscvISA.py` 暴露的 AME 相关 Python 参数只有：
  - `590:     ame_backend_state = Param.String(`
  - `597:     ame_max_int_dtype = Param.UInt32(`
- **没有** `ame_nlen` / `amenlen` / `matrix_len` 类参数。
- `ame_config.py` 的全部命令行参数：
  - `63: parser.add_argument(`
  - `68: parser.add_argument("--cpu", choices=("minor",), default="minor")`
  - `69: parser.add_argument("--mem-size", default="128MiB")`
  - `70: parser.add_argument(`
  - `71:     "--matrix-op-lat",`
  - `76: parser.add_argument(`
- 在 `/home/dw/AME_gem5-ztt/src/python` 下全文搜索 `amenlen|ame_nlen|ame_len|AME_NELEM|matrix_len`：**0** 处命中 → NO python parameter sets AMENLEN。

**结论**：gem5 的 R7 实现*代码*已参数化，但*配置*被硬编码为 4×4 / 32 位；在不改源码、不重建的前提下，**只能运行 4×4**。按 D-061(e)，任何 N=8 的 gem5 支持只能在独立副本中研究，本轮不执行。

### 3.4 若 AMENLEN 可配置，各 shape 的容量边界（仅分析，未验证）

| N | AME_NELEM | i32 tile 位数 | ≤ 2048（`zttTileLen` 检查） | 行位数 | ≤ 128（`MaxMatRowLenInBits`，容器 `row` 维度） |
|---:|---:|---:|---|---:|---|
| 2 | 4 | 128 | 是 | 64 | 是 |
| 4 | 16 | 512 | 是 | 128 | 是 |
| 8 | 64 | 2048 | 是 | 256 | **否** |
| 16 | 256 | 8192 | 否 | 512 | **否** |

注意：`zttTileLen` **只**检查 `len*len*type.bits ≤ 2048`，不检查行宽；`MaxMatRowLenInBits=128` 约束的是 `MatRegContainer::row`（存储维度）。N=8 时 tile 恰好 2048 位（装满），但行宽 256 > 128——是否会在 `zttExecute*` 的逐行访问中越界，**源码阅读未定论，未验证**（标 UNKNOWN，不作为任何 PASS 依据）。N=16 时 `zttTileLen` 直接返回 UNSUPPORTED。

### 3.5 历史 guest `main.c` 的硬编码（只读引用）

```c
54:     __asm__ volatile("csrr %0, 0xcc0" : "=r"(len));
55:     __asm__ volatile("csrr %0, 0xcc1" : "=r"(uds));
58:     fprintf(stderr, "N=%lu UDS=%lu owner=%lu MS=%lu\n", len, uds, owner & 1, (mstatus >> 23) & 3);
59:     if (len != 4 || uds != 32 || (owner & 1) || !((mstatus >> 23) & 3)) {
60:         fprintf(stderr, "UNRESOLVED profile or initial state\n");
```

历史 `isa/main.c` 在 `len != 4 || uds != 32` 时打印 `UNRESOLVED profile` 并返回 2。Phase 9 按 D-061(c) 在 `src/phase9_shape/` 放独立的 `main.c` 副本（动态校验 `len == N`），**不修改**此文件。

## 4. 对任务书 §3 重点检查项的逐条回答

| # | 检查项 | 回答 | 证据 |
|---|---|---|---|
| 1 | AME_NELEM 是否能够配置 | **否**（gem5）。硬编码 4；CSR 只读；无 Python 参数 | §3.1–3.3 |
| 2 | amenlen 是否能够反映不同矩阵边长 | **否**。恒为 4；guest `csrr 0xcc0` 只读到 4 | §3.1 |
| 3 | AME_UNIT_DATATYPE_SIZE 是否发生变化 | **否**。恒为 32（`ameudsz`=0xCC1） | §3.1 |
| 4 | `+xame-gem5` 对应的矩阵规模 | **4×4**（TileSide=4，32 M / 4 Acc，MaxElementBits=128） | §2.1 |
| 5 | 不使用 `+xame-gem5` 时的默认 Profile | **8×8**（TileSide=8，16 M / 8 Acc，MaxElementBits=64） | §2.1 |
| 6 | Buddy 和 Ruyi 是否支持对应的 target-extension shape | LLVM 层只接受 **{4×4, 8×8}**；2×2 / 16×16 在 IR 解析被拒。ISel 要求 shape == profile TileSide | §2.2–2.5 |
| 7 | gem5 是否能够运行 8×8 或其他规模的矩阵 | **当前不能**（无配置入口）。是否可通过独立副本支持 = UNKNOWN，未验证 | §3.2–3.4 |

## 5. Buddy AME dialect 层（`buddy-opt`）的 shape 约束

- `buddy-opt --help-hidden`：rc=0，含 `--lower-ame`：True，含 `--verify-ame`：False。
- Buddy 二进制中**未发现**任何 AME-dialect 层的 shape 诊断字符串（只有 LLVM 层的）。因此 dialect verifier 是否拦截非 profile shape，**只能由 Phase 9.2 的实测决定**；历史证据（R7-003：2×2 通过 `buddy-opt` 后在 `buddy-translate` SIGSEGV）表明 verifier **不拦截**。

## 6. 本盘点**没有**回答的问题（留给 9.2+）

- 20 条指令在 2×2 / 8×8 / 16×16 下各自的失败阶段与信号（9.2 独立探针）。
- 8×8 默认 profile 下 Buddy 与 Ruyi 的机器码是否一致（9.5）。
- 4×4 下新生成器与历史基准的一致性（9.6）。
- gem5 独立副本是否可支持 AMENLEN=8（D-061(e)，本轮未执行）。

