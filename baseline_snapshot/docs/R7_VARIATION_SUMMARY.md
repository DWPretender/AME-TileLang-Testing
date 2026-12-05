# R7 AME Dialect Variation 测试汇总

- 生成时间：2026-11-26
- 批次目录：`ame/results/r7-ame-variations.20261126-044736`
- 用例来源：`isa/r7-variations/manifest.json`（21 条 variation）
- 编译链：AME MLIR → `buddy-opt --lower-ame` → `buddy-translate` → LLVM IR → `buddy-llc` (`+m,+f,+d,+xame,+xame-gem5`) → Ruyi clang (harness) + `ld.lld` → `program.elf` → `AME_gem5`
- Buddy-MLIR：v0.1.8（LLVM version 24.0.0git）；Ruyi：clang version 24.0.0git (https://github.com/RuyiAI-Stack/llvm-project.git 4c96d4ccc681202e1c845f5b65b73fc12c3e9d89)
- 模拟器：`AME_gem5-ztt/build/RISCV/gem5.opt` + `example/ame_config.py`，minor CPU，128MiB，`--debug-flags=Exec`
- 判定方法：guest 断言 `PASS case` **且** host 侧 `ame/compare.py` 对 `case.json` 的 expect 逐格 MATCH **且** exec.log 在目标地址执行了正确 mnemonic。三者缺一不算 PASS。
- 预期值：全部直接使用 variation JSON 内的 `expect`，**未做任何修改**。

## 总览

| 状态 | 数量 |
|---|---:|
| PASS | 21 |
| FAIL | 0 |
| BLOCKED | 0 |

## 逐条结果

| # | Variation | 指令 | 结果 | 目标地址 | 执行 mnemonic | gen | lower | LLVM IR | asm | ELF | gem5 | actual/expect | 变化点 |
|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `v01_mcolgather.rev` | `mcolgather.ew` | **PASS** | `0x8000096c` | `ztt_mcolgather_ew` | OK | OK | OK | OK | OK | OK | MATCH | gather：每列含反序段与重复索引，源含负数，u32 索引 |
| 2 | `v02_mrowgather.rev` | `mrowgather.ew` | **PASS** | `0x8000096c` | `ztt_mrowgather_ew` | OK | OK | OK | OK | OK | OK | MATCH | rowgather：行索引反序+重复，验证行轴语义 |
| 3 | `v03_mcolid.sentinel` | `mcolid.ew` | **PASS** | `0x80000918` | `ztt_mcolid_ew` | OK | OK | OK | OK | OK | OK | MATCH | colid：目的预填非零 888，验证全写 |
| 4 | `v04_mrowid.sentinel` | `mrowid.ew` | **PASS** | `0x80000920` | `ztt_mrowid_ew` | OK | OK | OK | OK | OK | OK | MATCH | rowid：目的预填非零 888，验证全写 |
| 5 | `v05_mcolshift.zero` | `mcolshift.ew.x` | **PASS** | `0x800009f8` | `ztt_mcolshift_ew_x` | OK | OK | OK | OK | OK | OK | MATCH | colshift：位移 0 边界 → 原样复制，源不动 |
| 6 | `v06_mcolshift.three` | `mcolshift.ew.x` | **PASS** | `0x800009f8` | `ztt_mcolshift_ew_x` | OK | OK | OK | OK | OK | OK | MATCH | colshift：位移 3 边界，末列补零 |
| 7 | `v07_mrowshift.three` | `mrowshift.ew.x` | **PASS** | `0x800009f8` | `ztt_mrowshift_ew_x` | OK | OK | OK | OK | OK | OK | MATCH | rowshift：位移 3 边界，末行补零 |
| 8 | `v08_mcolzip.bands` | `mcolzip.ew` | **PASS** | `0x800009e4` | `ztt_mcolzip_ew` | OK | OK | OK | OK | OK | OK | MATCH | colzip：100s/500s 区间区分来源（列对交错） |
| 9 | `v09_mrowzip.bands` | `mrowzip.ew` | **PASS** | `0x800009e4` | `ztt_mrowzip_ew` | OK | OK | OK | OK | OK | OK | MATCH | rowzip：行对交错，区分列/行语义 |
| 10 | `v10_mcolunzip.roundtrip` | `mcolunzip.ew` | **PASS** | `0x800009e4` | `ztt_mcolunzip_ew` | OK | OK | OK | OK | OK | OK | MATCH | colunzip：输入=colzip 输出，往返还原 A/B |
| 11 | `v11_mrowunzip.roundtrip` | `mrowunzip.ew` | **PASS** | `0x800009e4` | `ztt_mrowunzip_ew` | OK | OK | OK | OK | OK | OK | MATCH | rowunzip：输入=rowzip 输出，往返还原 A/B |
| 12 | `v12_mreduceadd.col.point` | `mreduceadd.col` | **PASS** | `0x80000940` | `ztt_mreduceadd_col` | OK | OK | OK | OK | OK | OK | MATCH | reduceadd.col：单点(1,2) 3→100，仅第 2 列和变化(26→123) |
| 13 | `v13_mreduceadd.row.point` | `mreduceadd.row` | **PASS** | `0x80000940` | `ztt_mreduceadd_row` | OK | OK | OK | OK | OK | OK | MATCH | reduceadd.row：同矩阵，仅第 1 行和变化(18→115) |
| 14 | `v14_mreducemax.col.point` | `mreducemax.col` | **PASS** | `0x8000093c` | `ztt_mreducemax_col` | OK | OK | OK | OK | OK | OK | MATCH | reducemax.col：单点后第 2 列 max 12→100，负数矩阵 |
| 15 | `v15_mreducemax.row.point` | `mreducemax.row` | **PASS** | `0x8000093c` | `ztt_mreducemax_row` | OK | OK | OK | OK | OK | OK | MATCH | reducemax.row：第 1 行 max 11→100 |
| 16 | `v16_mreducemin.col.neg` | `mreducemin.col` | **PASS** | `0x80000938` | `ztt_mreducemin_col` | OK | OK | OK | OK | OK | OK | MATCH | reducemin.col：负数矩阵，验证带符号比较 |
| 17 | `v17_mreducemin.row.neg` | `mreducemin.row` | **PASS** | `0x80000938` | `ztt_mreducemin_row` | OK | OK | OK | OK | OK | OK | MATCH | reducemin.row：负数矩阵，验证带符号比较 |
| 18 | `v18_mrowscatadd.staged` | `mrowscatadd.ew` | **PASS** | `0x8000096c` | `ztt_mrowscatadd_ew` | OK | OK | OK | OK | OK | OK | MATCH | scatadd：列内 3 次命中同一行（staged 累加，规范 §6.113 顺序语义） |
| 19 | `v19_mrowscatmax.staged` | `mrowscatmax.ew` | **PASS** | `0x80000954` | `ztt_mrowscatmax_ew` | OK | OK | OK | OK | OK | OK | MATCH | scatmax：负初值 + 同位置多值（staged max，规范 §6.115） |
| 20 | `v20_mcolscatadd.staged` | `mcolscatadd.ew` | **PASS** | `0x8000096c` | `ztt_mcolscatadd_ew` | OK | OK | OK | OK | OK | OK | MATCH | colscatadd：列方向重复索引累加 |
| 21 | `v21_mcolscatmax.staged` | `mcolscatmax.ew` | **PASS** | `0x8000095c` | `ztt_mcolscatmax_ew` | OK | OK | OK | OK | OK | OK | MATCH | colscatmax：负初值+正索引值，列方向重复命中（staged max，修正版） |

## 按变化类型的覆盖核对

| 变化类型 | Variations | 结果 |
|---|---|---|
| Gather 反序 / 重复索引（u32 索引） | `v01_mcolgather.rev`, `v02_mrowgather.rev` | PASS / PASS |
| ID 非零初始值覆盖（sentinel 888） | `v03_mcolid.sentinel`, `v04_mrowid.sentinel` | PASS / PASS |
| Shift 边界 0 与 3 | `v05_mcolshift.zero`, `v06_mcolshift.three`, `v07_mrowshift.three` | PASS / PASS / PASS |
| Zip / Unzip 交错与往返 | `v08_mcolzip.bands`, `v09_mrowzip.bands`, `v10_mcolunzip.roundtrip`, `v11_mrowunzip.roundtrip` | PASS / PASS / PASS / PASS |
| Reduction 单点变化与有符号比较 | `v12_mreduceadd.col.point`, `v13_mreduceadd.row.point`, `v14_mreducemax.col.point`, `v15_mreducemax.row.point`, `v16_mreducemin.col.neg`, `v17_mreducemin.row.neg` | PASS / PASS / PASS / PASS / PASS / PASS |
| Scatter 重复索引 / staged 累加 / staged max | `v18_mrowscatadd.staged`, `v19_mrowscatmax.staged`, `v20_mcolscatadd.staged`, `v21_mcolscatmax.staged` | PASS / PASS / PASS / PASS |

## 类型处理

- 20 条基础例全部 i32。21 条 variation 中 6 条含 **u32 索引矩阵**（`m2`），其余为 i32 数据矩阵。
- 含 u32 的 variation：`v01_mcolgather.rev`, `v02_mrowgather.rev`, `v18_mrowscatadd.staged`, `v19_mrowscatmax.staged`, `v20_mcolscatadd.staged`, `v21_mcolscatmax.staged`。
- 每个 M 寄存器按 JSON `types` 独立下发描述符：i32 → `msettyp 0x40000020`，u32 → `msettyp 0x20`。静态 SSA 类型只表达 32 位宽，有符号性由运行时描述符决定，与直接指令路线的 `TYPES` 编码一致。
- 没有把 u32 矩阵当 i32 处理：汇编里可见 `li a0, 32` 后 `msettyp m2`，与 `m0/m1` 的 `0x40000020` 不同。

## AME Dialect 合规性

- 21/21 目标指令写成正式方言 op `ame.<mnemonic>`，`case.mlir` 中 `ame.intr.*` / `llvm.call_intrinsic` / 裸 `@llvm.riscv.ztt.*` 出现次数为 **0**。
- 21/21 经过 `--lower-ame`，`lowered.mlir` 中为 `llvm.call_intrinsic "llvm.riscv.ztt.<mnemonic>"`。
- 21/21 经过 `buddy-llc` 出 Ztt 机器码，`ame_case.s` 含目标指令且在 `ame_case` 函数内恰好一次。
- 唯一的非方言操作是每个 kernel 固定 2 行 CSR inline asm（`csrw amestatus, zero` / `csrr amestatus`），用于状态位清零与读回；AME Dialect 无对应 op，与上游 `examples/AMEDialect/ame-matmul-demo.mlir` 做法一致。

## 对基础测试的影响

- `ame/gen_case.py` 扩展后，基础 20 条生成的 `case.mlir` 与 `case_data.h` 与扩展前**逐字节一致**（20/20 `cmp` 通过）。
- 扩展后重跑 `ame/run-r7.sh`：基础 20 条 **20/20 PASS**。

## 每条产物清单

每条 variation 独立目录（批次下 `cases/ame.XXXXXX/`），含：`case.json`、`case.mlir`、`lowered.mlir`、`buddy.ll`（LLVM IR）、`ame_case.s`（汇编）、`program.elf`、`program.dis`、`run.log`（gem5）、`m5out/exec.log`、`actual.txt`、`expect`（在 `case.json` 与 `case_data.h`）、`compare.txt`（actual/expect 逐格比对）、`target.log`、`target-pc.txt`、`build.log`。

| Variation | 报告目录 |
|---|---|
| `v01_mcolgather.rev` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.nrXhcr` |
| `v02_mrowgather.rev` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.Zre81i` |
| `v03_mcolid.sentinel` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.iPWQhV` |
| `v04_mrowid.sentinel` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.Zya6Fo` |
| `v05_mcolshift.zero` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.s50tQW` |
| `v06_mcolshift.three` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.scfUUD` |
| `v07_mrowshift.three` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.jUKWno` |
| `v08_mcolzip.bands` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.3HDBmS` |
| `v09_mrowzip.bands` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.Cl9WND` |
| `v10_mcolunzip.roundtrip` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.gkNS17` |
| `v11_mrowunzip.roundtrip` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.P3RVkL` |
| `v12_mreduceadd.col.point` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.RTYrUa` |
| `v13_mreduceadd.row.point` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.tZD4ga` |
| `v14_mreducemax.col.point` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.uyU4YR` |
| `v15_mreducemax.row.point` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.FTyI0R` |
| `v16_mreducemin.col.neg` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.6kaJFg` |
| `v17_mreducemin.row.neg` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.o7SVG6` |
| `v18_mrowscatadd.staged` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.1fhjFO` |
| `v19_mrowscatmax.staged` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.XOrBqW` |
| `v20_mcolscatadd.staged` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.2MHnsk` |
| `v21_mcolscatmax.staged` | `/home/dw/AME_Dialect_testing/ame/results/r7-ame-variations.20261126-044736/cases/ame.hANf0y` |

## 复现命令

```bash
cd /home/dw/AME_Dialect_testing
export AME_GEM5=/home/dw/AME_gem5-ztt
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.8/bin
export RUYI_CLANG=/home/dw/AME_Dialect_env/ruyi-build/bin/clang
bash ame/run-r7-variations.sh    # 21 条 variation
bash ame/run-r7.sh               # 20 条基础
```

## 遇到并记录的问题

- 无 FAIL / BLOCKED。本次未发现 AME 类型系统、操作定义或 Lowering 缺口。
- 说明：v0.1.8 发布包不含 `.td` 源码，op 注册情况通过 `buddy-opt` 二进制符号核实（`ame.<mnemonic>` 与 `ame.intr.<mnemonic>` 均存在）。
