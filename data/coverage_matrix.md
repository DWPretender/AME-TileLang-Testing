# Phase 2 coverage matrix (coverpoint x cases)

Source: `tests/phase2`, run `r7-p2-20261207T032243Z`.  COVERED = >=1 case and every hitting case executed on gem5; PARTIAL = some hitting case not executed; NOT_COVERED = no case (gap).

## gather (17 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-GATHER-IDX_MIN` | 索引最小合法值 0 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-IDX_MAX` | 索引最大合法值 N-1 = 3 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-IDX_ALL_SAME` | 全部索引相同 | 18 (18/0) | 18 | COVERED |
| `CP-GATHER-IDX_ASC` | 索引正序 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-IDX_DESC` | 索引逆序 | 12 (12/0) | 12 | COVERED |
| `CP-GATHER-IDX_INTERLEAVE` | 索引交错 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-IDX_SPARSE` | 索引稀疏分布 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-IDX_PER_LINE` | 每行/列使用不同索引（含非单调置换） | 28 (28/0) | 28 | COVERED |
| `CP-GATHER-IDX_TRUNC_HIGH` | 索引高位被忽略：有效索引 = 低 log2(N) 位（mod 4） | 32 (32/0) | 32 | COVERED |
| `CP-GATHER-IDX_TRUNC_NEG` | i32 负值索引：按原始位取无符号后截断，永不异常 | 8 (8/0) | 8 | COVERED |
| `CP-GATHER-IDX_DTYPE` | 索引元素 dtype 广度：i32 / u32 合法（32 位非 packed）；i16 / u8 在本机为 packed → UNSUPPORTED（D-036） | 10 (6/4) | 10 | COVERED |
| `CP-GATHER-SRC_FIRST_LAST` | 只在第一个或最后一个位置改变输入 | 6 (6/0) | 6 | COVERED |
| `CP-GATHER-SRC_SPLIT` | 源矩阵数值可识别来源（每行/列不同） | 100 (100/0) | 100 | COVERED |
| `CP-GATHER-DST_SENTINEL` | 目标预填非零 sentinel：整体写回，sentinel 必须全部被覆盖 | 96 (96/0) | 96 | COVERED |
| `CP-GATHER-DTYPE` | 数据 dtype：i32 / u32 / f32 | 106 (106/0) | 106 | COVERED |
| `CP-GATHER-DIR_PAIR` | row / column 方向对照 | 106 (106/0) | 106 | COVERED |
| `CP-GATHER-NEG_FP_IDX` | 负向：FP 索引矩阵 → UN=1，目的不写（规范：shall be integer） | 6 (0/6) | 6 | COVERED |

## id (5 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-ID-VAL_PATTERN` | 输出 = 行/列零基索引 0..3（精确） | 4 (4/0) | 4 | COVERED |
| `CP-ID-DST_SENTINEL` | 目标预填非零 sentinel：整体写回 | 4 (4/0) | 4 | COVERED |
| `CP-ID-DTYPE` | 整数 dtype：i32 / u32 | 4 (4/0) | 4 | COVERED |
| `CP-ID-DIR_PAIR` | row / column 方向对照 | 4 (4/0) | 4 | COVERED |
| `CP-ID-NEG_FP_DEST` | 负向：FP 目的 → UN=1，目的不写（规范：must be integer） | 2 (0/2) | 2 | COVERED |

## shift (11 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-SHIFT-SHIFT_ZERO` | shift = 0（恒等） | 12 (12/0) | 12 | COVERED |
| `CP-SHIFT-SHIFT_MIN_NZ` | 最小非零 shift（±1） | 25 (25/0) | 25 | COVERED |
| `CP-SHIFT-SHIFT_MAX` | 最大合法 shift（±(N-1)）：仅一条对角线非零 | 14 (14/0) | 14 | COVERED |
| `CP-SHIFT-SHIFT_OUT` | |shift| >= N：整体填零（规范定义，非异常） | 39 (39/0) | 39 | COVERED |
| `CP-SHIFT-SHIFT_SIGN` | 负 shift：向相反方向移动 | 34 (34/0) | 34 | COVERED |
| `CP-SHIFT-SHIFT_LOW32` | shift 标量只取低 32 位（有符号）：高位被忽略 | 42 (42/0) | 42 | COVERED |
| `CP-SHIFT-SHIFT_INT32_MIN` | shift = INT32_MIN：绝对值 >= N，整体填零 | 6 (6/0) | 6 | COVERED |
| `CP-SHIFT-SRC_IDENT` | 源使用可识别来源的值，验证移动方向 | 90 (90/0) | 90 | COVERED |
| `CP-SHIFT-DST_SENTINEL` | 目标预填非零 sentinel：整体写回，含填零位 | 90 (90/0) | 90 | COVERED |
| `CP-SHIFT-DTYPE` | dtype：i32 / u32 / f32（FP 的 zero = +0） | 90 (90/0) | 90 | COVERED |
| `CP-SHIFT-DIR_PAIR` | row / column 方向对照 | 90 (90/0) | 90 | COVERED |

## zip (12 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-ZIP-SRC_SPLIT` | 两个输入数值范围不重叠（来源可识别） | 52 (52/0) | 52 | COVERED |
| `CP-ZIP-SRC_EVEN_ODD` | 偶数/奇数行列分别使用不同数值模式 | 12 (12/0) | 12 | COVERED |
| `CP-ZIP-SRC_ALL_ZERO` | 全零输入 | 12 (12/0) | 12 | COVERED |
| `CP-ZIP-SRC_CONST` | 常量输入（两个不同常量） | 12 (12/0) | 12 | COVERED |
| `CP-ZIP-SRC_INC_DEC` | 递增 / 反向递减 | 12 (12/0) | 12 | COVERED |
| `CP-ZIP-SENTINEL_FL` | 第一项 / 最后一项 sentinel | 12 (12/0) | 12 | COVERED |
| `CP-ZIP-RT_ZIP_UNZIP` | zip -> unzip round-trip 恢复原输入 | 6 (6/0) | 6 | COVERED |
| `CP-ZIP-RT_UNZIP_ZIP` | unzip -> zip round-trip 恢复原输入 | 6 (6/0) | 6 | COVERED |
| `CP-ZIP-DTYPE` | 所有规范支持的 dtype（i32 / u32 / f32） | 116 (116/0) | 116 | COVERED |
| `CP-ZIP-DIR_PAIR` | row / column 方向对照 | 100 (100/0) | 100 | COVERED |
| `CP-ZIP-SAME_VALUE` | 两个输入内容相同（不同寄存器）：合法且结果确定 | 4 (4/0) | 4 | COVERED |
| `CP-ZIP-FP_SPECIAL_BITS` | f32 NaN payload / signed zero / Inf / 次正规：逐位保留，不规范化 | 12 (12/0) | 12 | COVERED |

## reduce (22 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-REDUCE-ALL_ZERO` | 全零 | 42 (42/0) | 42 | COVERED |
| `CP-REDUCE-ALL_POS` | 全正数 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-ALL_NEG` | 全负数 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-ALT_SIGN` | 正负交替 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-CONST` | 常量矩阵 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-EXT_FIRST` | 单个最大/最小值位于首位置 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-EXT_MID` | 单个最大/最小值位于中间位置 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-EXT_LAST` | 单个最大/最小值位于末位置 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-EXT_TIE` | 多个相同最大/最小值 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-MUT_FIRST_LAST` | 首元素 / 末元素单点变异 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-PER_LINE_DIFF` | 不同 row/column 使用不同结果 | 306 (306/0) | 306 | COVERED |
| `CP-REDUCE-MAG_MIX` | 大幅值与小幅值混合 | 6 (6/0) | 6 | COVERED |
| `CP-REDUCE-NEAR_OVERFLOW` | 近溢出（整数进位/回绕；FP max finite） | 42 (42/0) | 42 | COVERED |
| `CP-REDUCE-NEAR_ZERO` | 近零 / 次正规数 | 30 (30/0) | 30 | COVERED |
| `CP-REDUCE-FP_NAN` | FP NaN → canonical quiet NaN | 42 (42/0) | 42 | COVERED |
| `CP-REDUCE-FP_INF` | FP Inf 参与 | 42 (42/0) | 42 | COVERED |
| `CP-REDUCE-FP_SIGNED_ZERO` | FP signed zero：max 选 +0 / min 选 -0；add 的 [-0]*4 = -0 | 36 (36/0) | 36 | COVERED |
| `CP-REDUCE-FP_ORDER_INDEP` | FP add：顺序无关输入（D-033 A 类，可精确判定） | 18 (18/0) | 18 | COVERED |
| `CP-REDUCE-FP_ORDER_DEP` | FP add：顺序相关输入（D-033 B 类，仅校验属于合规结合顺序的结果集合） | 6 (6/0) | 6 | COVERED |
| `CP-REDUCE-DTYPE` | dtype：i32 / u32 / f16 / bf16 / f32 | 558 (558/0) | 558 | COVERED |
| `CP-REDUCE-DIR_PAIR` | row / column 方向对照 | 558 (558/0) | 558 | COVERED |
| `CP-REDUCE-PACKED_SQ1` | packed（f16/bf16）：逻辑方块 1 独立归约 | 252 (252/0) | 252 | COVERED |

## scatter (20 coverpoints)

| coverpoint | description | cases (legal/illegal) | executed | status |
|---|---|---|---|---|
| `CP-SCATTER-IDX_NO_DUP` | 无重复索引（置换） | 172 (172/0) | 172 | COVERED |
| `CP-SCATTER-IDX_DUP_PAIR` | 两次重复索引 | 56 (56/0) | 56 | COVERED |
| `CP-SCATTER-IDX_DUP_MULTI` | 多次重复索引（3 次 / 4 次到同一目标） | 132 (132/0) | 132 | COVERED |
| `CP-SCATTER-IDX_ALL_TO_ONE` | 所有输入集中到同一目标行/列 | 52 (52/0) | 52 | COVERED |
| `CP-SCATTER-IDX_ORDER` | 索引正序 / 逆序 / 交错 | 152 (152/0) | 152 | COVERED |
| `CP-SCATTER-IDX_TRUNC` | 索引高位截断（mod 4）后形成重复 | 84 (84/0) | 84 | COVERED |
| `CP-SCATTER-IDX_DTYPE` | 索引元素 dtype 广度：i32 / u32 合法；i16 / u8 在本机为 packed → UNSUPPORTED（D-036） | 8 (0/8) | 8 | COVERED |
| `CP-SCATTER-DST_ALL_ZERO` | 目标矩阵初值全零 | 92 (92/0) | 92 | COVERED |
| `CP-SCATTER-DST_ALL_NONZERO` | 目标矩阵初值全非零 | 100 (100/0) | 100 | COVERED |
| `CP-SCATTER-DST_MIXED_SIGN` | 目标矩阵正负混合 | 116 (116/0) | 116 | COVERED |
| `CP-SCATTER-DST_SRC_CMP` | 输入值与目标初值大小关系（输入大 / 目标大 / 相等） | 46 (46/0) | 46 | COVERED |
| `CP-SCATTER-EXT_IN_SRC_DST` | 最大值/最小值分别在输入和目标矩阵 | 32 (32/0) | 32 | COVERED |
| `CP-SCATTER-MUT_ONE_ELEM` | 单个输入元素改变 | 8 (8/0) | 8 | COVERED |
| `CP-SCATTER-STAGED_ORDER` | 重复索引：按规范升序行主序逐步累积（FP add 逐步舍入） | 44 (44/0) | 44 | COVERED |
| `CP-SCATTER-FP_NAN` | FP scatmax：NaN 输入 → canonical quiet NaN | 4 (4/0) | 4 | COVERED |
| `CP-SCATTER-FP_TIE` | FP scatmax：-0/+0 并列选 +0 | 6 (6/0) | 6 | COVERED |
| `CP-SCATTER-FP_ADD_ROUND` | FP scatadd：加法结果舍入到 Md[md] | 2 (2/0) | 2 | COVERED |
| `CP-SCATTER-DTYPE` | dtype：i32 / u32 / f32 | 364 (364/0) | 364 | COVERED |
| `CP-SCATTER-DIR_PAIR` | row / column 方向对照 | 364 (364/0) | 364 | COVERED |
| `CP-SCATTER-NEG_FP_IDX` | 负向：FP 索引矩阵 → UN=1，目的不写 | 12 (0/12) | 12 | COVERED |

