# 02 — Phase 2 测试设计记录（指令专属 test plan、覆盖点、双后端证据采集）

日期：2026-12-07（UTC）。工作区：`/home/dw/AME_Dialect_verification_v2`。任务书：`OPENCODE_TASK_SPEC_AME_R7_MUTATION_TESTING_v1.1.md` §4.2（ln 330–467）。

## 0. 一句话结论

20 条指令全部建立**指令专属** test plan，**1258 例**（directed 1120 + constraint-based random 138）在双后端编译链上 1258/1258 走通、在 gem5 上 1258/1258 执行并采集 §16.2/§17/§18 证据；**87/87 coverpoint COVERED**；20 个负向用例全部观察到 `UN=1`。**没有任何用例被判定 PASS**——Phase 2 不建 oracle，全部 §6 `status = INCONCLUSIVE`（D-035 / D-040）。正确性判定留待 Phase 3。

## 1. 任务书 §4.2 逐项

| 任务书要求 | 做法 | 证据 |
|---|---|---|
| 为每条指令建立 test plan，不能只套通用模板 | 6 个族 builder，各自独立的 coverpoint 目录与边界表（`src/generators/case_builders.py`）；`docs/test_strategy.md` 逐指令 | §1–§4 各指令 plan；`src/generators/design_base.py::COVERPOINTS`（87 个，族间不共享名字） |
| 用例字段 ≥ 16 个 | manifest 每行 70 个键：§4 全部 16 字段 + `index_dtype`、`category`、`design_status`、`status_reason` + §18 全部 18 字段 + 执行证据 | `data/test_case_manifest.jsonl` |
| 先 directed，再 constraint-based random | directed 1120 先建并自检；random 138 后加，每例 `seed` + 最终字节（`inputs.json`，sha256 入 manifest） | `category` 字段；`tests/phase2/cases/*/*/inputs.json` |
| 合法组合 pairwise / covering-array；关键边界单独命中 | 不是笛卡尔积：边界模式 × dtype 为 covering 设计（每个 coverpoint 至少被每个适用 dtype 的 1 例命中）；shift 标量 14 个边界值逐个单独成例；scatter 索引模式 × dst 初值按矩阵子集 | `data/coverage_matrix.csv` 的 `cases` / `cases_legal` 列 |
| 每个随机用例保存 seed 和最终输入字节 | `seed` 在 `case.json` 与 manifest；`inputs.json` 为最终 32 位字序列；`result.json.inputs_json_sha256` | 见 §5 已知事项 #3（`inputs.json` 不自含 seed） |
| Gather/ID/Shift coverpoints（任务书 12 条） | 全部落到 `CP-GATHER-*` / `CP-ID-*` / `CP-SHIFT-*` | `docs/test_strategy.md` §1 |
| Zip/Unzip coverpoints（9 条） | `CP-ZIP-*` 12 个；位级比较（不转 FP32） | §2 |
| Reduction coverpoints（14 条） | `CP-REDUCE-*` 22 个；FP add 关联性按 D-023/D-033 | §3 |
| Scatter coverpoints（13 条） | `CP-SCATTER-*` 20 个；重复索引按 D-031 为规范定义 | §4 |
| 对 id 不假定 FP 支持 | FP 目的 = `SPEC_UNSUPPORTED`（规范明确），作负向 `neg_fp_dest` | §1.3 |
| gather 区分数据 dtype 与索引 dtype | `dtype`（数据）与 `index_dtype` 分列；packed 索引为非法（D-036） | manifest |
| 输出 4 个文件 | `docs/test_strategy.md`、`data/coverage_matrix.csv`、`data/test_case_manifest.jsonl`、本文件 | — |

## 2. 设计方法

### 2.1 目录与用例命名

- `case_id = R7-<mnemonic>_<dtype>-<boundary>`，mnemonic 中 `.` → `_`（`R7-mcolshift_ew_x-i32.s_-1`）。
- `tests/phase2/cases/<族目录>/<case_id>/`，族目录按任务书 §5：`gather_id_shift/`（gather+id+shift 208 例）、`zip_unzip/`（116）、`reduction/`（558）、`scatter/`（376）。每目录 4 文件：`case.json`（规格）、`input.with-ownership.mlir`、`check.c`、`inputs.json`。
- 运行结果 `results/phase2_runs/<run_id>/<case_id>/`（平铺，含 case 输入副本与全部阶段产物）。

### 2.2 输入生成（不手算位常量）

- 所有常量经 `struct`（`CONST`）、`fp_encode`/`fp_decode`、`neg(dt, v)` 生成；FP 输入一律编码后的浮点位；禁止用 Python 负号对位模式取反（D-013 过程规则）。
- 索引模式见 `docs/test_strategy.md` §0.6；packed f16/bf16 用 `pack_elems` 以 2 元素/字打包，第二个逻辑方块用不同值以确保 `PACKED_SQ1` 真的被观测。
- 随机：`random.Random(seed)`；gather/scatter 的索引取完整 32 位随机（高位由 mod N 截断）；reduce 随机为小整数（和精确，可 `EXACT_BITWISE`）；zip 随机为 32 位位模式（含 NaN payload）；shift 随机标量三档（`[-12,12]` / 32 位 / 64 位）。

### 2.3 探针与 harness

- 签名单一来源 `gen_cases.py::probe_params()`（D-038 后强制）；MLIR 操作数顺序 = 规范 mnemonic 顺序，输出紧随。
- `check.c` 固定流程：acquire → `csrw 0x800, zero` → probe → `fence` → `csrr amestatus` → release → `csrr 0xcc3`；out0 预填 `0xDEADBEEF`（读 dst 的指令）。
- 编译：Buddy-opt → `buddy-translate` → `.ll` →（A）Buddy-llc → 旧 Ruyi 汇编；（B）新 Ruyi `-x ir -O2` → 新 Ruyi 汇编。两 `.o` 段级 + 函数级对比（D-039）。
- 链接：旧 Ruyi clang/lld + 历史 runtime glue；Buddy 对象优先，链接失败则以 Ruyi 对象回退并记 `gem5_backend=Ruyi-LLVM`（D-037）。
- gem5 `--debug-flags=Exec`，提取 AME 指令行为 `trace_extract.txt`，完整 `exec.log` 删除但保留 sha256 与字节数。

## 3. 覆盖矩阵（87 coverpoint）

| 族 | coverpoint 数 | 用例 | COVERED |
|---|---|---|---|
| gather | 17 | 112 | 17 |
| id | 5 | 6 | 5 |
| shift | 11 | 90 | 11 |
| zip | 12 | 116 | 12 |
| reduce | 22 | 558 | 22 |
| scatter | 20 | 376 | 20 |
| **合计** | **87** | **1258** | **87** |

机器可读明细（每 coverpoint 的命中数、指令、示例用例）：`data/coverage_matrix.csv`；人读：`data/coverage_matrix.md`。

## 4. 正式运行（run_id `r7-p2-20261207T032243Z`）

| 项 | 值 |
|---|---|
| 命令 | `python3 src/runner/run_phase2.py --cases tests/phase2 --run results/phase2_runs/r7-p2-20261207T032243Z --jobs 24` |
| 耗时 | 114.4 s（32 核机器，24 并发） |
| `phase2_status` | `COMPILED_RUN` 1238 · `UN_OBSERVED` 20 · 其他 0 |
| §6 `status` | `INCONCLUSIVE` 1258（D-040） |
| `gem5_backend` | Buddy-LLVM 1255 · Ruyi-LLVM 3 |
| DUT 轨迹命中 | 恰好 1 次 ×1258；轨迹 PC == 静态反汇编 PC ×1258 |
| app exit | `ADP_Stopped_ApplicationExit` ×1258；trap 0 |
| profile | `N=4 UDS=32 owner=0 MS=1` ×1258 |
| ownership | acquire 后 owner=1、release 后 ameown=0 ×1258 |
| 输入完整性 | 回读 == 设计字节（有输入的 1252 例）；id 6 例 `N/A_NO_INPUTS` |
| 负向 | 20/20 `amestatus == 0x1`、md 保持指令前内容、常量输入保持 |
| 双后端 | 段级 `DIFF_SIZE` 1258（对齐填充）；函数级 `IDENTICAL` 1255 · `DIFF_FUNC` 3（D-039） |
| 对比器 | 自测 12/12 + 函数级自测 3/3 |

## 5. 已知事项 / 缺口（如实登记）

1. **`ms1 == ms2` zip/unzip Illegal Instruction 不可经 Dialect 构造**（D-032）→ 无 e2e 用例。该路径属规范 §6.1.1 第 2 级（Illegal Instruction，异常），不是 `UN`。Phase 2 无证据；需在 Phase 3+ 以手写编码（违反"不手写机器码"规则，需用户授权）或 gem5 单元测试覆盖，或记 `NOT_VERIFIED`。
2. **trap / early-exit 路径的 ownership 释放**：历史 `trap.S` 不执行 `ame.release`。1258 例无 trap，此路径**未测**，按 §17 记 **pending**。
3. **随机 seed 跨族重合 6 处**：`mrowgather.ew-{i32,u32,f32}.random{0,1}` 与 `mrowshift.ew.x-{i32,u32,f32}.random{0,1}` 的 seed 相同（gather row 偏移 100 与 shift row 偏移 50 在 u32 档相差 1000 后重合：`2026121800/801`、`2026122800/801`，i32 档 `2026120800/801`）。不影响可复现性（每例最终字节已保存且 hash 入 manifest），但 seed 不全局唯一。**本轮不改**（改 seed 会使已运行证据失效）；如 Phase 3 重新生成，先修 builder 基址。
4. **`inputs.json` 不自含 seed**（seed 在 `case.json`/manifest）。已运行，`inputs_json_sha256` 已入 `result.json`，本轮不改文件。
5. **packed dtype 负向（shift/zip/reduce）无 Phase 2 e2e 用例**（D-034）：Phase 1 的 30 个 UN 探针已覆盖同 tuple，证据在 `results/phase1_dtype_probe/`。
6. **`gem5_backend=Ruyi-LLVM` 的 3 例**（D-037）：Buddy ELF 未在 gem5 上运行，不得声称 Buddy 路径运行验证。两 `.o` 都在，机器码对比仍有效（`DIFF_FUNC`，差 1 条常量池寻址指令）。
7. **Buddy-llc 默认 code model 与 `link.ld` 的交互**是一个真实的工具链发现（未修改历史管线，按规则只记录）。是否在 `bugs/` 立项待用户决定。
8. **harness 自伤史**（D-038）：首版 check.c 与 MLIR 参数顺序不一致，所有 rc=0 仍"成功"——靠每族抽样解码发现。这是 Phase 2 最重要的一条教训，已固化为 `probe_params()` 单一来源 + 自动交叉核对。

## 6. 对规范"未明确事项"的处理（任务书 §6.2 末段）

| 事项 | 处理 | 决策 |
|---|---|---|
| dtype 支持（packed） | gather/id/shift/zip/scatter 的 f16/bf16 = UNSUPPORTED（规范明文）；reduce 的 f16/bf16 = SUPPORTED（§2.3.2 通用规则） | D-021 |
| 重复 scatter 索引顺序 | **规范已定义**（升序行主序、暂存结果）→ LEGAL，精确 oracle | D-031 |
| FP 舍入（reduce-add 关联） | 实现定义的结合树 → oracle 为集合判定 `FP_ASSOC_SET`；精确可表示和仍 `EXACT_BITWISE` | D-023 / D-033 |
| FP 舍入（scatter-add 重复索引） | 规范明确：每个二元加法使用前舍入到 `Md[md]` → 精确 oracle | `staged_rounding` 用例 |
| NaN | zip：位级保留；reduce max/min：canonical quiet NaN；scatter max：同 | 用例 `nan`/`snan`/`nan_values` |
| 越界索引 | mod N，永不异常（规范明确） | `trunc_*` 用例 |
| 溢出 | 整数 wrap mod 2^32 | `carry_wrap` / `near_overflow` |
| packed 索引元素类型 | UNSUPPORTED（D-036，gem5 实测 UN=1） | 负向 `neg_idxdt_*` |

## 7. 新增/修改文件（Phase 2，全部在新工作区）

| 类型 | 文件 |
|---|---|
| 生成器 | `src/generators/design_base.py`、`case_builders.py`、`selfcheck_design.py`、`gen_cases.py` |
| 运行器 | `src/runner/run_phase2.py` |
| 脚本 | `scripts/compare_backends.py`（函数级对比层）、`scripts/build_phase2_data.py`（新） |
| 用例 | `tests/phase2/cases/**`（5033 文件）+ `tests/phase2/case_index.json` |
| 数据 | `data/coverage_matrix.csv`、`data/coverage_matrix.md`、`data/test_case_manifest.jsonl` |
| 文档 | `docs/test_strategy.md`、本文件、`docs/instruction_semantics.md` §1.5 措辞 |
| 记录 | `records/WORKLOG.md`、`records/decisions.md` D-029…D-041 |
| 结果 | `results/phase2_runs/r7-p2-20261207T032243Z/`（`.o`/`.elf`/`m5out/`/完整 `.dis` 不入库，hash 入 manifest） |
| 配置 | `.gitignore`（Phase 2 运行目录条目） |

## 8. 下一阶段进入条件（Phase 3）

1. 独立参考模型（不依赖 Dialect 产物）覆盖 20 条指令的规范 Operation，含 RNE、canonical NaN、-0/+0、packed f16/bf16 解码、"No semantic-zero term"。
2. `FP_ASSOC_SET` oracle：枚举 4 叶子的全部结合树（Catalan(3) = 5 棵）并对每棵逐步舍入。
3. 比较 harness：读 `result.json` 的 `outs`/`ins_after`，逐字比较，输出 PASS/FAIL/INCONCLUSIVE，回写 manifest `status`。
4. 用户对 §5 已知事项（尤其 #1 D-032、#7 Buddy-llc code model）的知悉或指示。
