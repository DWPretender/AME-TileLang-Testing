# R7 Operation 映射检查记录

检查基准：Buddy-MLIR `AME.td`，commit `3eb2730da284fe38a5c8498a42b69c619c70d0ad`。

文件：
`midend/include/Dialect/AME/AME.td`

检查结果：R7 的 20 个操作名均未出现在该固定版本的 AME Operation 定义中；该文件的 Operation 定义主要覆盖类型/Tile 配置、`mzero`、矩阵加载/存储、矩阵乘加和相关 intrinsic。

| Ztt 节号 | 指令 | AME.td 是否定义 | 结论 |
|---|---|---:|---|
| 6.25 | mcolgather.ew | 否 | 映射缺口 |
| 6.26 | mcolid.ew | 否 | 映射缺口 |
| 6.27 | mcolshift.ew.x | 否 | 映射缺口 |
| 6.28 | mcolunzip.ew | 否 | 映射缺口 |
| 6.29 | mcolzip.ew | 否 | 映射缺口 |
| 6.100 | mreduceadd.col | 否 | 映射缺口 |
| 6.101 | mreduceadd.row | 否 | 映射缺口 |
| 6.102 | mreducemax.col | 否 | 映射缺口 |
| 6.103 | mreducemax.row | 否 | 映射缺口 |
| 6.104 | mreducemin.col | 否 | 映射缺口 |
| 6.105 | mreducemin.row | 否 | 映射缺口 |
| 6.107 | mrowgather.ew | 否 | 映射缺口 |
| 6.108 | mrowid.ew | 否 | 映射缺口 |
| 6.109 | mrowshift.ew.x | 否 | 映射缺口 |
| 6.110 | mrowunzip.ew | 否 | 映射缺口 |
| 6.111 | mrowzip.ew | 否 | 映射缺口 |
| 6.113 | mrowscatadd.ew | 否 | 映射缺口 |
| 6.114 | mcolscatadd.ew | 否 | 映射缺口 |
| 6.115 | mrowscatmax.ew | 否 | 映射缺口 |
| 6.116 | mcolscatmax.ew | 否 | 映射缺口 |

说明：表中的“否”是对指定版本 `AME.td` 中已声明的 AME Operation 名称进行检查的结果；不等于证明 Ztt ISA 本身没有该指令。Ztt 指令在 ISA 中存在，但 Buddy 的 AME Dialect 当前没有对应 Operation 定义。

## 建议登记的验证结论

对每个 `.mlir` 运行 `pilot/run.sh verify`。若报未知/未注册 Operation，应记录为“AME Dialect Operation 未定义，解析阶段未通过”；不要写成“Lowering 不支持”，因为解析尚未通过，Lowering 没有开始。
