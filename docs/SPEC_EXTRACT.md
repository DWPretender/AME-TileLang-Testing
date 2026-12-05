# 规范文本提取（`docs/_spec_extract/`）

`docs/_spec_extract/Ztt-v0.6.fulltext.txt` 是 `baseline_snapshot/docs/Ztt-v0.6.pdf`
（Ztt v0.6，Built 2026-08-16，commit `8d27acd`；PDF sha256 `2314c35c…`）的逐页文本
提取，仅用于 Phase 1 的条目定位与原文核对。

- 提取件：202 页，sha256 `7d66f377a1453129be1728ad7c072ae952a254fb29f96f3ae4219183e67988ce` 的核对值见
  `records/decisions.md` D-028；`===== PAGE n =====` 为 PDF 物理页，印刷页 = n − 6。
- **不进入 Git**（`.gitignore` 规则 `docs/_spec_extract/*.fulltext.txt`，D-028）：它是未公开
  ISA 文档的全文，与 PDF 本体同等对待（D-017、任务书 §7.1）。文件本地保留、只读。
- `data/instruction_manifest.csv` 的 `spec_fulltext_line` / `spec_pdf_page` 列与
  `scripts/build_phase1_data.py` 的标题行/页脚断言都读取该文件：在本机有效；在没有该
  文件的克隆中，这些列**不可复核**（其余列不受影响）。
- `docs/instruction_semantics.md` 抄录了本阶段 20 条指令所需的原文片段（条目正文、
  dtype 规则、页码），这些片段随仓库入库，是 Phase 1 语义结论的可审计依据。
- 重新生成（只读源，不改动任何工具）：

  ```bash
  python3 - <<'PY'
  import pypdf
  r = pypdf.PdfReader("baseline_snapshot/docs/Ztt-v0.6.pdf")
  with open("docs/_spec_extract/Ztt-v0.6.fulltext.txt", "w") as f:
      for i, pg in enumerate(r.pages, 1):
          f.write("===== PAGE %d =====\n" % i)
          f.write(pg.extract_text() or "")
          f.write("\n")
  PY
  ```
