# pdf_tools · PDF 抽取

依赖：`pdfplumber`、`pypdfium2`、系统 `tesseract`（OCR 用）。

**注意：** 默认路径指向外置盘 `Lexar2T`，运行前确认盘已挂载或修改脚本内 `BASE`/`OUT`。

---

## extract_pdf_text.py

| 项 | 说明 |
|----|------|
| 用途 | 批量从 PDF 抽取纯文本（pdfplumber） |
| 输入 | `BASE` 目录下 `*.pdf` |
| 输出 | `OUT` 目录下 `.txt` |
| 运行 | `python3 脚本/pdf_tools/extract_pdf_text.py` |
| 风险 | 只读 PDF；写 txt 到暂存 |

## ocr_pdf_sample.py

| 项 | 说明 |
|----|------|
| 用途 | 对扫描版 PDF 抽样页 OCR（tesseract） |
| 输入 | `BASE` 下 PDF |
| 输出 | `OUT` 下 OCR 文本 |
| 运行 | `python3 脚本/pdf_tools/ocr_pdf_sample.py` |
| 风险 | 慢；需 `tessdata`；仅样例页非全书 |

---

## 风险边界

- 版权教材 PDF 仅内部学习用，勿外传抽取全文
- Lexar 未挂载时会失败——改 `BASE` 到本机路径或跳过
