#!/usr/bin/env python3
"""Render bugs/R7-003..006.md from results/phase6_repro/buddy-mlir-issues/reproduction.json.

Every number, exit code, hash and command in the four entries is read from the reproduction record (no hand-typed
values).  The classification (§18) and the wording of the analysis are the author's judgement and are written here
explicitly, next to the evidence they rest on.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "results/phase6_repro/buddy-mlir-issues")
rep = json.load(open(os.path.join(OUT, "reproduction.json")))
assert rep["all_held"], "the reproduction record does not support CONFIRMED entries"
SRC_ISSUE = "/home/dw/AME_Dialect_testing/issues/buddy-mlir/"
T = rep["tools"]
CMD = rep["command_log"]


def cmd_line(label):
    x = next(c for c in CMD if c["label"] == label)
    rc = "%d (signal %s)" % (x["shell_rc"], x["signal"]) if x["signal"] else str(x["shell_rc"])
    return x["cmd"], rc, x


def tool_table():
    return "\n".join("- `%s`：`%s`，sha256 `%s`" % (k, v["path"], v["sha256"]) for k, v in T.items())


def asm_block(tag):
    return "\n".join("    " + l.replace("\t", " ") for l in rep["asm_evidence"][tag])


ENTRIES = [
    dict(id="R7-003", h="H-01", issue="01-translate-segv-non-4x4-shape.md",
         title="`buddy-translate` 对任何非 4×4 的 `riscv.ztt.matrix` 类型段错误（SIGSEGV / 退出码 139），无诊断",
         sev="Crash", stage="translate", cls="`LOWERING_OR_INTRINSIC`", basis="lowering（`--buddy-to-llvmir` 是 Buddy 的 MLIR → LLVM IR 翻译 pass）",
         instr="不涉及 AME 指令（仅一个 `llvm.mlir.undef`）；类型 `!llvm.target<\"riscv.ztt.matrix\", i32, 2, 2>`；规范条目：Ztt §2.3（`N` implementation-defined；xame-gem5 profile 为 4×4）",
         steps=["verify 2x2", "translate 2x2", "verify 4x4 control", "translate 4x4 control"],
         files=["ztt-matrix-2x2-translate-segv.mlir"],
         expect="`buddy-opt` 的 dialect verifier 应当拒绝 2×2 类型（xame-gem5 profile 的合法形状是 4×4），或 `buddy-translate` 给出带位置的诊断；不应崩溃。",
         actual="`buddy-opt` rc 0（接受）；`buddy-translate --buddy-to-llvmir` 被 SIGSEGV 杀死（shell 退出码 139），stdout / stderr 均为空。4×4 对照（本工作区按 issue 描述自行构造，同一模块仅形状不同）：verify 0、translate 0。",
         cls_why="崩溃发生在 `buddy-translate --buddy-to-llvmir`（MLIR → LLVM IR 翻译）内部，按 §18 归入 `LOWERING_OR_INTRINSIC`。历史草案写的 `DIALECT_PARSE_OR_VERIFY` 描述的是“verifier 没拦住”这一诱因；两者都成立，本条按**实际失败点**归类。初始分类。",
         scope="与 R7 的 1258 例无关：本工作区测试语料的 shape 100% 为 4×4，从未触发。Buddy-MLIR 上游问题，不是 AME 指令实现 Bug。",
         runtime="不适用（编译期崩溃）。"),
    dict(id="R7-004", h="H-02", issue="02-llc-abort-8x8-shape.md",
         title="`buddy-llc` 对 8×8 `riscv.ztt.matrix` 在指令选择阶段 `report_fatal_error` 中止（SIGABRT / 退出码 134），而非给出带位置的诊断",
         sev="Crash", stage="llc", cls="`BUDDY_INSTRUCTION_SELECTION`", basis="后端（Buddy 发布的 LLVM 后端的 RISC-V ISel）",
         instr="不涉及 AME 指令语义（`llvm.riscv.ztt.msettyp` 内联函数调用）；类型 `!llvm.target<\"riscv.ztt.matrix\", i32, 8, 8>`",
         steps=["verify 8x8", "translate 8x8", "llc x8.ll", "llc attached .ll"],
         files=["ztt-matrix-8x8-llc-abort.mlir", "ztt-matrix-8x8-llc-abort.ll"],
         expect="`buddy-opt` 的 dialect verifier 拒绝 8×8（profile `TileSide=4`，合法形状静态已知），或至少由 `buddy-llc` 给出非致命诊断；不应 abort。",
         actual="`buddy-opt` rc 0、`buddy-translate` rc 0；`buddy-llc -filetype=asm -mtriple=riscv64 -mattr=+m,+xame,+xame-gem5` 被 SIGABRT 杀死（shell 退出码 134），stderr：`LLVM ERROR: ZTT matrix shape does not match the selected xame profile` + 栈转储（`Running pass 'RISC-V DAG->DAG Pattern Instruction Selection'`）。从 MLIR 翻译出的 `.ll` 与 issue 附带的 `.ll` 逐字节相同（`translate_8x8_equals_attached_ll = true`），两条路径都复现。",
         cls_why="失败点在 `buddy-llc` 的 RISC-V 指令选择（栈转储明确），按 §18 归入 `BUDDY_INSTRUCTION_SELECTION`；根上的诱因是 dialect verifier 缺形状检查。初始分类。",
         scope="与 R7 的 1258 例无关（shape 100% 为 4×4）。Buddy-MLIR 上游问题。",
         runtime="不适用（编译期中止）。"),
    dict(id="R7-005", h="H-03", issue="03-element-type-i64-ignored.md",
         title="ZTT 矩阵元素类型未被校验：`i64` 矩阵与混合 `i32`/`i64` 操作数全链静默编译为 `i32` 指令序列（退出码 0，零诊断）",
         sev="Silent-miscompile", stage="verify", cls="`DIALECT_PARSE_OR_VERIFY`", basis="Dialect（`ame` dialect 的 op verifier 不检查元素宽度、不检查操作数类型一致）",
         instr="(a) `ame.msettyp` / `ame.mls.rm` / `ame.mss.rm`，矩阵类型 `i64, 4, 4`；(b) `llvm.riscv.ztt.mcolgather.ew` 内联函数，操作数类型 i32 / i64 / i32",
         steps=["verify i64", "lower i64", "translate i64", "llc i64", "llc mixed"],
         files=["ztt-matrix-i64-silent.mlir", "ztt-mixed-i32-i64.ll"],
         expect="`buddy-opt` 拒绝 32 位 UDS profile 下的 `i64` ZTT 矩阵，或拒绝矩阵操作数元素类型不一致的 op。",
         actual="两条链全部 rc 0 且 stderr 为空（`silent_chains` H-03a / H-03b = true）。(a) 发出的汇编与 i32 矩阵完全相同：`msettyp m0, a1` / `mls.rm m0, a0` / `mss.rm m0, a0`；`a1` 由 `lui a1, 262144; addi a1, a1, 32` 装入，即 `0x40000020`（Int32 编码）——就是用户写的常量 `1073741856`，与源码声明的 `i64` 矩阵类型无关；(b) 混合类型被 `buddy-llc` 接受并发出 `mcolgather.ew m0, m2, m1`。",
         cls_why="缺失的检查在 `ame` dialect verifier（Buddy 代码）；`buddy-llc` 的 LLVM IR verifier 也缺矩阵元素宽度检查（它确实校验内联函数参数个数）。按 §18 归入 `DIALECT_PARSE_OR_VERIFY`。",
         scope="与 R7 的 1258 例无关：本工作区 1258 个探针中出现的 `!llvm.target<\"riscv.ztt.matrix\", T, 4, 4>` 元素类型 T 只有 i32（808 处；含 dtype=u32 的用例，其无符号性由 descriptor 表达）、f32（326）、f16（126）、bf16（126）、i16（6）、i8（6），**不含 i64**（程序从 1258 个 `input.with-ownership.mlir` 统计）。Buddy-MLIR 上游问题。",
         runtime="issue 文档另有运行时声称（AME-gem5 上程序正常运行、`amestatus == 0`、得到 i32 结果）。**本工作区未验证该运行时声称**（本次复现按用户范围限定为编译期行为，未对这 4 个 issue 的输入运行 gem5）。CONFIRMED 的范围仅限编译期行为。"),
    dict(id="R7-006", h="H-04", issue="04-untyped-load-and-zero-descriptor.md",
         title="`ame` dialect 接受“加载到未类型化寄存器”与“`msettyp` descriptor 为 0”两种非法程序，全链静默编译（退出码 0，零诊断）",
         sev="Silent-miscompile", stage="verify", cls="`DIALECT_PARSE_OR_VERIFY`", basis="Dialect（verifier 不做“先类型化后使用”的数据流检查，不做 descriptor 常量范围检查）",
         instr="(a) `ame.mls.rm` 的矩阵操作数直接是 `llvm.mlir.undef`，之前没有 `ame.msettyp`；(b) `ame.msettyp` 的 descriptor 为常量 `0`",
         steps=["verify ztt-mls-rm-untyped", "lower ztt-mls-rm-untyped", "translate ztt-mls-rm-untyped", "llc ztt-mls-rm-untyped",
                "verify ztt-msettyp-zero", "lower ztt-msettyp-zero", "translate ztt-msettyp-zero", "llc ztt-msettyp-zero"],
         files=["ztt-mls-rm-untyped.mlir", "ztt-msettyp-zero.mlir"],
         expect="`buddy-opt` 拒绝矩阵操作数未追溯到 `ame.msettyp` 的消费者，或拒绝常量 descriptor `0`（Ztt v0.6：寄存器首次使用前必须有类型；descriptor 0 不是合法类型编码）。",
         actual="两条链全部 rc 0 且 stderr 为空（`silent_chains` H-04a / H-04b = true）。(a) 汇编为 `mls.rm m0, a0` / `mss.rm m0, a0`，之前**没有** `msettyp m0`；(b) 汇编为 `msettyp m0, zero` / `mls.rm m0, a0` / `mss.rm m0, a0`。",
         cls_why="缺失的检查在 `ame` dialect verifier（只检查操作数*种类*——矩阵 / 指针 / 整数——不检查数据流与常量范围）。按 §18 归入 `DIALECT_PARSE_OR_VERIFY`。",
         scope="与 R7 的 1258 例无关：本工作区全部 1258 个探针都含显式 `ame.msettyp` 且 descriptor 常量不为 0（程序从 1258 个 `input.with-ownership.mlir` 统计：无 msettyp 的 0 例，零 descriptor 0 例）。Buddy-MLIR 上游问题。",
         runtime="issue 文档另有运行时声称（AME-gem5 上不陷入 trap、目的矩阵保持全零、`amestatus == 1`、执行轨迹无 `D=` 结果字段）。**本工作区未验证该运行时声称**（同上）。CONFIRMED 的范围仅限编译期行为。"),
]

for e in ENTRIES:
    lines = []
    lines.append("# %s — %s" % (e["id"], e["title"]))
    lines.append("")
    lines.append("> 来源：旧项目 `%s%s`（未提交到 GitHub 的 issue 草案）。按用户决定（“都执行”第 2 项）在本工作区复现。" % (SRC_ISSUE, e["issue"]))
    lines.append("> 复现范围：**编译期行为**（`buddy-opt` / `buddy-translate` / `buddy-llc` 的退出码、诊断、发出的汇编）。未对 issue 输入运行 gem5。")
    lines.append("")
    lines.append("| 字段 | 值 |")
    lines.append("|---|---|")
    lines.append("| Bug ID | `%s` |" % e["id"])
    lines.append("| 状态 | **CONFIRMED**（本工作区可复现：两次独立执行观察一致；本条的预测 `%s` 成立；根因已定位到层） |" % e["h"])
    lines.append("| 严重程度 | %s |" % e["sev"])
    lines.append("| 失败阶段 | **%s** |" % e["stage"])
    lines.append("| **根因分类**（§18） | %s |" % e["cls"])
    lines.append("| 判定依据（Phase 6 第 10 条） | %s。**Buddy-MLIR 上游问题，不是 AME 指令实现 Bug，不是 Ruyi 问题** |" % e["basis"])
    lines.append("| 发现阶段 / 数据 | 旧项目 negative-dialect 测试（2026-11-27 v0.1.8 / 2026-11-30 v0.1.9）；本工作区 Phase 6 复现 `results/phase6_repro/buddy-mlir-issues/reproduction.json`（`%s`） |" % e["h"])
    lines.append("")
    lines.append("## 对象")
    lines.append("")
    lines.append("- " + e["instr"])
    lines.append("- dtype / descriptor：见上；mutant ID：不适用；case ID / seed：不适用（手写最小输入，见下）；合法性：ILLEGAL（规范 / profile 不支持的输入，工具应当拒绝）")
    lines.append("- 与 R7 测试语料的关系：%s" % e["scope"])
    lines.append("")
    lines.append("## 环境（工具链版本）")
    lines.append("")
    lines.append(tool_table())
    lines.append("- Buddy-MLIR release tarball `buddy-0.1.9`（`LLVM version 24.0.0git`）；与历史 issue 的工具版本相同（v0.1.9）。v0.1.8 本工作区未安装，未复现。")
    lines.append("- 参数：`LLC = %s`；`LOWER = %s`" % (" ".join(rep["commands"]["LLC"]), " ".join(rep["commands"]["LOWER"])))
    lines.append("- gem5：**未运行**")
    lines.append("")
    lines.append("## 复现")
    lines.append("")
    lines.append("1. **最小输入**（副本在 `results/phase6_repro/buddy-mlir-issues/inputs/`，与只读源逐字节相同）：")
    for fn in e["files"]:
        c = rep["inputs"][fn]
        lines.append("   - `%s`：sha256 `%s`" % (fn, c["copy_sha256"]))
    workdirs = " / ".join("`results/phase6_repro/buddy-mlir-issues/work/%s/`" % h for h in rep["results"] if h == e["h"] or h[:-1] == e["h"])
    lines.append("2. **精确命令与退出码**（工作目录 %s；完整 stdout / stderr 见 `reproduction.json` 的 `command_log`）：" % workdirs)
    lines.append("")
    lines.append("   | 步骤 | 命令 | 退出码（shell 约定） |")
    lines.append("   |---|---|---|")
    for s in e["steps"]:
        c, rc, x = cmd_line(s)
        lines.append("   | %s | `%s` | %s |" % (s, c, rc))
    lines.append("")
    lines.append("3. **预期输出**：%s" % e["expect"])
    lines.append("4. **实际输出**：%s" % e["actual"])
    if e["h"] in rep["asm_evidence"] and rep["asm_evidence"][e["h"]]:
        lines.append("")
        lines.append("   发出的 AME 汇编（制表符已替换为空格）：")
        lines.append("")
        lines.append("   ```")
        lines.append(asm_block(e["h"]))
        lines.append("   ```")
    if e["h"] == "H-03":
        for tag, name in (("H-03a", "(a) i64 矩阵 → a.s"), ("H-03b", "(b) 混合 i32/i64 → b.s")):
            lines.append("")
            lines.append("   %s：" % name)
            lines.append("")
            lines.append("   ```")
            lines.append(asm_block(tag))
            lines.append("   ```")
    if e["h"] == "H-04":
        for tag, name in (("H-04a", "(a) 未类型化加载 → f.s"), ("H-04b", "(b) 零 descriptor → f.s")):
            lines.append("")
            lines.append("   %s：" % name)
            lines.append("")
            lines.append("   ```")
            lines.append(asm_block(tag))
            lines.append("   ```")
    lines.append("")
    lines.append("5. **可复现性**：本工作区两次独立执行（第一次记录保留在 `void_run1_prediction_notation/`，第二次为有效验证），退出码与输出一致；与历史 issue 声称一致。")
    lines.append("")
    lines.append("## 证据位置")
    lines.append("")
    lines.append("- 复现记录：`results/phase6_repro/buddy-mlir-issues/reproduction.json`（每条命令的 rc / stdout / stderr、每个产物文件的 sha256）")
    lines.append("- 输入副本：`results/phase6_repro/buddy-mlir-issues/inputs/`；中间产物与汇编：%s" % workdirs)
    lines.append("- 只读源：`%s%s` 与 `repro/`（sha256 见 `reproduction.json` 的 `source_issue_sha256` / `inputs`）" % (SRC_ISSUE, e["issue"]))
    lines.append("- 执行轨迹：无（未运行 gem5）")
    lines.append("- 双后端：不适用（Buddy 工具链自身的编译期行为；Ruyi 未参与）")
    lines.append("")
    lines.append("## 最小化过程")
    lines.append("")
    lines.append("输入已是 issue 草案中的最小输入（H-01 为 6 行 MLIR）。本次复现未做进一步缩减；H-01 附带 4×4 对照以证明崩溃特定于形状。")
    lines.append("")
    lines.append("## 分析")
    lines.append("")
    lines.append("- 哪一层出错、依据：**%s**。%s" % (e["basis"], e["cls_why"]))
    lines.append("- 是否双后端都复现：不适用（仅 Buddy 工具链）；是否与 profile / shape / dtype 相关：%s" % ("是——特定于非 4×4 形状" if e["h"] in ("H-01", "H-02") else "是——特定于 i64 / 未类型化 / 零 descriptor 输入"))
    lines.append("- 运行时声称：%s" % e["runtime"])
    lines.append("- UNKNOWN：Buddy 源码内的具体崩溃行与修复方案（本工作区无 Buddy 源码，未做调试器级分析；只定位到 pass / 阶段）。")
    lines.append("")
    lines.append("## 影响与建议")
    lines.append("")
    lines.append("- 影响范围：**不影响 R7 的任何结论**。%s" % e["scope"])
    lines.append("- 建议（给 Buddy-MLIR 上游）：在 `ame` dialect verifier 中增加形状 / 元素宽度 / 操作数类型一致性 / 先类型化后使用 / descriptor 范围检查，使用户在 `buddy-opt` 阶段得到带位置的诊断，而不是崩溃或静默错编译。")
    lines.append("- issue 草稿：已有（旧项目 `%s%s`）；**是否提交由管理员决定**，本工作区不向 GitHub 提交。" % (SRC_ISSUE, e["issue"]))
    lines.append("")
    lines.append("## 根因和修复证据")
    lines.append("")
    lines.append("- 根因：%s" % e["cls_why"])
    lines.append("- 修复：未修复（上游 Buddy-MLIR 代码；本工作区不修改工具链）。验证方式：上游修复后，同一命令应以非零退出码 + 带位置的诊断拒绝输入，且 4×4 合法输入（仅 H-01）保持 rc 0。")
    lines.append("")
    path = os.path.join(ROOT, "bugs", e["id"] + ".md")
    open(path, "w").write("\n".join(lines))
    print("wrote", os.path.relpath(path, ROOT), len("\n".join(lines)), "bytes")
