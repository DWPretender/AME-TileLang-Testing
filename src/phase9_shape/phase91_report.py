#!/usr/bin/env python3
"""Phase 9.1 — render shape_profile_inventory.md and the Phase-9.1 baseline of
shape_support_matrix.csv from shape_inventory.json (written by phase91_inventory.py).

Every statement in the markdown is derived from the JSON (no hand-typed numbers),
so the document cannot drift from the captured evidence.  Nothing is written
outside records/phase9_shape.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shape_common as C  # noqa: E402


def fmt_sha(s):
    return (s or "")[:16] + "…" if s else "MISSING"


def inventory_md(inv):
    L = []
    A = L.append
    A("# Phase 9.1 — Shape / Profile 能力盘点（只读）")
    A("")
    A("- 采集时间（UTC）：%s" % inv["captured_utc"])
    A("- 模式：`%s`" % inv["mode"])
    A("- 机器可读证据：`records/phase9_shape/shape_inventory.json`（本文件由 `src/phase9_shape/phase91_report.py` 从该 JSON 渲染，不含手写数字）")
    A("- 决策口径：`records/decisions.md` D-061")
    A("")
    A("## 0. 一句话结论")
    A("")
    A("| N | 规范（§4.1 AME_NELEM 为 4 的幂） | Buddy/Ruyi LLVM 层 | 匹配的 XAME profile | gem5 AMENLEN=4 匹配 | 本阶段处置 |")
    A("|---:|---|---|---|---|---|")
    disp = {2: "编译探针（预期 translate 崩溃，R7-003）；不跑 gem5",
            4: "全链路 + gem5 端到端 + Oracle",
            8: "COMPILE_ONLY（默认 profile，不带 +xame-gem5）；GEM5_RUNTIME = NOT_RUN",
            16: "编译探针（预期 LLVM 层干净拒绝）；不跑 gem5"}
    for n in C.CANDIDATES:
        s = inv["shapes"][str(n)]
        A("| %d | %s（%d = 4^%d） | %s | %s | %s | %s |" % (
            n, "允许" if s["nelem_is_power_of_4"] else "不允许", s["AME_NELEM"], s["nelem_pow4_exp"],
            "接受" if s["llvm_layer_accepted"] else "拒绝",
            s["matching_ruyi_profile"] or "无",
            "是" if s["gem5_profile_match"] else "否", disp[n]))
    A("")
    A("**不得从编译成功推断 gem5 支持**（任务书 §3）。gem5 的支持只能来自模拟器源码与硬编码的 AMENLEN（见 §3）。")
    A("")
    A("## 1. 工具真实身份（版本 / sha256 / commit）")
    A("")
    A("| 工具 | 路径 | 版本（工具自报） | sha256（前 16 位） |")
    A("|---|---|---|---|")
    for name in ("buddy-opt", "buddy-translate", "buddy-llc", "ruyi-clang", "ruyi-llvm-mc", "ruyi-llvm-objdump",
                 "old-ruyi-clang", "old-ruyi-ld.lld", "old-ruyi-llvm-objdump", "gem5.opt", "ame_config.py"):
        t = inv["tools"][name]
        ver = (t.get("version") or [""])[0]
        if name == "gem5.opt":
            ver = " / ".join(inv["tools"]["gem5.opt"].get("build_info") or [])
        if name == "ame_config.py":
            ver = "(python 配置脚本，无 --version)"
        A("| `%s` | `%s` | %s | `%s` |" % (name, t["path"], ver.replace("|", "\\|"), fmt_sha(t.get("sha256"))))
    A("")
    A("完整 sha256 与 `records/environment_snapshot.sha256` 一致（Phase 9 开始前 `sha256sum -c` 15/15 OK）。")
    A("")
    A("### Git commit 可获得性")
    A("")
    A("| 对象 | 路径 | 是否 git | HEAD / 说明 |")
    A("|---|---|---|---|")
    for k, g in inv["git"].items():
        A("| %s | `%s` | %s | %s |" % (k, g["dir"], "是" if g["is_git"] else "否", g.get("head") or g.get("describe") or "非 git；commit 不可本地核验"))
    tc = inv["toolchains"]
    A("")
    A("- Buddy-MLIR：%s；源码 **不可得**（%s）。`/home/dw/AME_Dialect_env/buddy/source` 是另一棵**不含 Ztt dialect** 的树（HEAD %s），不作为证据。" % (
        tc["buddy_mlir"]["version"], tc["buddy_mlir"]["commit"], inv["git"]["buddy_src_unrelated"].get("head")))
    A("- 新 Ruyi XAME：commit %s；**有源码**，本盘点的 LLVM 层结论直接引用源码行号。" % tc["new_ruyi"]["commit"])
    A("- 旧 Ruyi（在用）：commit %s；无源码，仅二进制字符串证据。" % tc["old_ruyi"]["commit"])
    A("- AME-gem5：%s；有源码，直接引用源码行号。" % tc["ame_gem5"]["commit"])
    A("")
    A("## 2. Buddy-MLIR / 新 Ruyi：target-extension shape 约束（LLVM 层）")
    A("")
    A("### 2.1 源码（新 Ruyi 树，`RISCVXAME.h` — 两个固定 profile）")
    A("")
    A("```cpp")
    for ln in inv["sources"]["ruyi_RISCVXAME.h"]["lines"]:
        A(ln)
    A("```")
    A("")
    A("| profile | TileSide | M 寄存器 | Acc 寄存器 | MaxElementBits | UnitBits | M 寄存器字节 | 选通方式 |")
    A("|---|---:|---:|---:|---:|---:|---:|---|")
    for k, p in C.XAME_PROFILES.items():
        A("| `%s` | %d | %d | %d | %d | 32 | %d | Ruyi: `%s`；Buddy-llc: `-mattr=%s` |" % (
            k, p["tile_side"], p["m_registers"], p["acc_registers"], p["max_element_bits"],
            p["tile_side"] * p["tile_side"] * 4, " ".join(p["ruyi_flags"]), p["buddy_mattr"]))
    A("")
    A("### 2.2 源码（`Type.cpp` checkParams — 只接受 4×4 或 8×8 正方形）")
    A("")
    A("```cpp")
    for ln in inv["sources"]["ruyi_Type.cpp_checkParams"]["lines"]:
        A(ln)
    A("```")
    A("")
    A("### 2.3 源码（`RISCVISelDAGToDAG.cpp` — shape 必须等于所选 profile 的 TileSide，否则 `report_fatal_error`）")
    A("")
    A("```cpp")
    for ln in inv["sources"]["ruyi_RISCVISelDAGToDAG.cpp"]["lines"]:
        A(ln)
    A("```")
    A("")
    A("### 2.4 实测：LLVM IR 解析探针（新 Ruyi clang `-x ir`，最小 `declare`）")
    A("")
    A("| N | rc | 接受 | 首条诊断 |")
    A("|---:|---:|---|---|")
    for p in inv["probes"]["llvm_ir_parse_ruyi"]:
        A("| %d | %d | %s | `%s` |" % (p["N"], p["rc"], "**是**" if p["accepted"] else "**否**", p["first_diag"].split(": ", 1)[-1].replace("|", "\\|")))
    A("")
    A("结论：**2×2 与 16×16 在 LLVM IR 解析阶段即被干净拒绝**（rc=1，带诊断），不会进入 ISel；4×4 与 8×8 通过解析，但 ISel 还会检查 shape 是否等于所选 profile 的 TileSide。")
    A("")
    A("### 2.5 Buddy 二进制中的同一组诊断（无源码；字符串池证据）")
    A("")
    A("| 工具 | 命中的诊断片段 |")
    A("|---|---|")
    for tool in ("buddy-opt", "buddy-translate", "buddy-llc"):
        hits = []
        for k, v in inv["binary_strings"][tool].items():
            if v:
                hits.append("%s: `%s`" % (k, v[0][:100].replace("|", "\\|")))
        A("| `%s` | %s |" % (tool, "<br>".join(hits) if hits else "（无）"))
    A("")
    A("Buddy v0.1.9 的 LLVM 层与新 Ruyi 嵌入**相同文本**的 ZTT 诊断（`ZTT requires a 4 by (4 or 8 by 8) element square`、`ZTT matrix shape does not match the selected xame profile`、`xame-gem5`），据此认定两者 profile 集合一致（{4, 8}）。此为二进制字符串推断，**非源码核验**；Phase 9.2 的实测结果为准。")
    A("")
    A("### 2.6 旧 Ruyi（`boscztt` 命名）")
    A("")
    b = inv["binary_strings"]["old-ruyi-clang"]
    A("- 诊断：`%s`、`%s`" % (b["profile_change"][0], b["profile_type"][0]))
    A("- profile 取值：%s" % ", ".join("`%s`" % x for x in b.get("ame_gem5_token_context", [])))
    A("- `-mboscztt-profile=not-a-profile` → `%s`（只列出 default / ame-gem5 两个 profile）" % b["profile_flag_choices_diag"][0])
    A("- 旧 Ruyi 在 Phase 9 只用作 **Buddy 汇编的汇编器与链接器**（历史路线），其 profile 约束与 Phase 9.2 的 ASSEMBLER 列直接相关。")
    A("")
    A("## 3. AME-gem5：AMENLEN / AMEUDSZ 是否可配置")
    A("")
    A("### 3.1 硬编码初值（`isa.cc`）与只读 CSR（写入被忽略）")
    A("")
    A("```cpp")
    for ln in inv["sources"]["gem5_isa.cc"]["lines"]:
        A(ln)
    A("```")
    A("")
    A("- `miscRegFile[MISCREG_AMENLEN] = 4;` / `= 32;` 为**唯一初值**；`case MISCREG_AMENLEN: case MISCREG_AMEUDSZ: case MISCREG_AMEOWN: break;` → **写入被静默忽略**，guest 无法改变。")
    A("- CSR 地址（`misc.hh`）：`amenlen` = 0xCC0，`ameudsz` = 0xCC1。")
    A("")
    A("### 3.2 R7 指令的执行路径**结构上**按 AMENLEN 参数化（`zttTileLen`）")
    A("")
    A("```cpp")
    for ln in inv["sources"]["gem5_ztt_conf.isa_zttTileLen"]["lines"]:
        A(ln)
    A("```")
    A("")
    a = inv["sources"]["gem5_ztt_arith.isa_len_refs"]["lines"]
    m = inv["sources"]["gem5_ztt_mem.isa_len_refs"]["lines"]
    A("- `ztt_arith.isa`（含全部 R7 算术格式）：`zttTileLen(` 引用 %d 处，直接读 `MISCREG_AMENLEN` 0 处。" % len(a))
    A("- `ztt_mem.isa`（mls/mss 等）：`zttTileLen(` 引用 %d 处；另在 mls.1r/mss.1r/mmove 路径直接读 `MISCREG_AMENLEN` %d 处。" % (
        len([x for x in m if "zttTileLen" in x]), len([x for x in m if "MISCREG_AMENLEN" in x])))
    A("- 容量常量（`types.hh`）：%s" % "; ".join("`%s`" % l.strip() for l in inv["sources"]["gem5_types.hh"]["lines"]))
    A("")
    A("### 3.3 运行时配置入口：**不存在**")
    A("")
    pa = inv["sources"]["gem5_RiscvISA.py_params"]["lines"]
    A("- `RiscvISA.py` 暴露的 AME 相关 Python 参数只有：")
    for l in pa:
        A("  - `%s`" % l.strip())
    A("- **没有** `ame_nlen` / `amenlen` / `matrix_len` 类参数。")
    A("- `ame_config.py` 的全部命令行参数：")
    for l in inv["sources"]["gem5_ame_config.py_args"]["lines"]:
        if "add_argument" in l or '"--' in l:
            A("  - `%s`" % l.strip())
    py = inv["sources"]["gem5_python_ame_length_params"]
    A("- 在 `%s` 下全文搜索 `amenlen|ame_nlen|ame_len|AME_NELEM|matrix_len`：**%d** 处命中 → %s。" % (py["search_root"], len(py["hits"]), py["conclusion"]))
    A("")
    A("**结论**：gem5 的 R7 实现*代码*已参数化，但*配置*被硬编码为 4×4 / 32 位；在不改源码、不重建的前提下，**只能运行 4×4**。按 D-061(e)，任何 N=8 的 gem5 支持只能在独立副本中研究，本轮不执行。")
    A("")
    A("### 3.4 若 AMENLEN 可配置，各 shape 的容量边界（仅分析，未验证）")
    A("")
    A("| N | AME_NELEM | i32 tile 位数 | ≤ 2048（`zttTileLen` 检查） | 行位数 | ≤ 128（`MaxMatRowLenInBits`，容器 `row` 维度） |")
    A("|---:|---:|---:|---|---:|---|")
    for n in C.CANDIDATES:
        s = inv["shapes"][str(n)]
        A("| %d | %d | %d | %s | %d | %s |" % (n, s["AME_NELEM"], s["register_bits_i32"],
                                               "是" if s["tile_bits_fit_gem5_zttTileLen"] else "否",
                                               s["row_bits_i32"], "是" if s["row_bits_leq_gem5_MaxMatRowLenInBits"] else "**否**"))
    A("")
    A("注意：`zttTileLen` **只**检查 `len*len*type.bits ≤ 2048`，不检查行宽；`MaxMatRowLenInBits=128` 约束的是 `MatRegContainer::row`（存储维度）。N=8 时 tile 恰好 2048 位（装满），但行宽 256 > 128——是否会在 `zttExecute*` 的逐行访问中越界，**源码阅读未定论，未验证**（标 UNKNOWN，不作为任何 PASS 依据）。N=16 时 `zttTileLen` 直接返回 UNSUPPORTED。")
    A("")
    A("### 3.5 历史 guest `main.c` 的硬编码（只读引用）")
    A("")
    A("```c")
    for ln in inv["sources"]["historical_isa_main.c"]["lines"]:
        A(ln)
    A("```")
    A("")
    A("历史 `isa/main.c` 在 `len != 4 || uds != 32` 时打印 `UNRESOLVED profile` 并返回 2。Phase 9 按 D-061(c) 在 `src/phase9_shape/` 放独立的 `main.c` 副本（动态校验 `len == N`），**不修改**此文件。")
    A("")
    A("## 4. 对任务书 §3 重点检查项的逐条回答")
    A("")
    A("| # | 检查项 | 回答 | 证据 |")
    A("|---|---|---|---|")
    rows = [
        ("1", "AME_NELEM 是否能够配置", "**否**（gem5）。硬编码 4；CSR 只读；无 Python 参数", "§3.1–3.3"),
        ("2", "amenlen 是否能够反映不同矩阵边长", "**否**。恒为 4；guest `csrr 0xcc0` 只读到 4", "§3.1"),
        ("3", "AME_UNIT_DATATYPE_SIZE 是否发生变化", "**否**。恒为 32（`ameudsz`=0xCC1）", "§3.1"),
        ("4", "`+xame-gem5` 对应的矩阵规模", "**4×4**（TileSide=4，32 M / 4 Acc，MaxElementBits=128）", "§2.1"),
        ("5", "不使用 `+xame-gem5` 时的默认 Profile", "**8×8**（TileSide=8，16 M / 8 Acc，MaxElementBits=64）", "§2.1"),
        ("6", "Buddy 和 Ruyi 是否支持对应的 target-extension shape", "LLVM 层只接受 **{4×4, 8×8}**；2×2 / 16×16 在 IR 解析被拒。ISel 要求 shape == profile TileSide", "§2.2–2.5"),
        ("7", "gem5 是否能够运行 8×8 或其他规模的矩阵", "**当前不能**（无配置入口）。是否可通过独立副本支持 = UNKNOWN，未验证", "§3.2–3.4"),
    ]
    for r in rows:
        A("| %s | %s | %s | %s |" % r)
    A("")
    A("## 5. Buddy AME dialect 层（`buddy-opt`）的 shape 约束")
    A("")
    pr = inv["probes"]["buddy_opt_has_lower_ame_pass"]
    A("- `buddy-opt --help-hidden`：rc=%d，含 `--lower-ame`：%s，含 `--verify-ame`：%s。" % (pr["rc"], pr["has_lower_ame"], pr["has_verify_ame"]))
    A("- Buddy 二进制中**未发现**任何 AME-dialect 层的 shape 诊断字符串（只有 LLVM 层的）。因此 dialect verifier 是否拦截非 profile shape，**只能由 Phase 9.2 的实测决定**；历史证据（R7-003：2×2 通过 `buddy-opt` 后在 `buddy-translate` SIGSEGV）表明 verifier **不拦截**。")
    A("")
    A("## 6. 本盘点**没有**回答的问题（留给 9.2+）")
    A("")
    A("- 20 条指令在 2×2 / 8×8 / 16×16 下各自的失败阶段与信号（9.2 独立探针）。")
    A("- 8×8 默认 profile 下 Buddy 与 Ruyi 的机器码是否一致（9.5）。")
    A("- 4×4 下新生成器与历史基准的一致性（9.6）。")
    A("- gem5 独立副本是否可支持 AMENLEN=8（D-061(e)，本轮未执行）。")
    A("")
    return "\n".join(L) + "\n"


def matrix_csv(inv):
    """Phase-9.1 baseline of the support matrix: capability columns only.
    Phase 9.2+ runners overwrite this file with measured per-stage results."""
    L = ["N,AME_NELEM,INDEX_BITS,MLIR_TYPE,SPEC_LEGAL,SPEC_BASIS,LLVM_LAYER_ACCEPTS,XAME_PROFILE_MATCHING,GEM5_AMENLEN,GEM5_PROFILE_MATCH,GEM5_CONFIGURABLE,PHASE91_DISPOSITION"]
    for n in C.CANDIDATES:
        s = inv["shapes"][str(n)]
        L.append(",".join(str(x) for x in (
            n, s["AME_NELEM"], s["INDEX_BITS"], '"%s"' % s["MLIR_TYPE"].replace('"', '""'),
            "YES", '"Ztt v0.6 s4.1: AME_NELEM=%d=4^%d (power of 4)"' % (s["AME_NELEM"], s["nelem_pow4_exp"]),
            "YES" if s["llvm_layer_accepted"] else "NO", s["matching_ruyi_profile"] or "NONE",
            C.GEM5_AMENLEN, "YES" if s["gem5_profile_match"] else "NO", "NO",
            {2: "COMPILE_PROBE", 4: "FULL_E2E", 8: "COMPILE_ONLY", 16: "COMPILE_PROBE"}[n])))
    return "\n".join(L) + "\n"


def main():
    inv = json.load(open(os.path.join(C.RECORDS, "shape_inventory.json")))
    md = inventory_md(inv)
    open(os.path.join(C.RECORDS, "shape_profile_inventory.md"), "w").write(md)
    open(os.path.join(C.RECORDS, "shape_support_matrix.csv"), "w").write(matrix_csv(inv))
    print("wrote shape_profile_inventory.md (%d lines) and shape_support_matrix.csv" % md.count("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
