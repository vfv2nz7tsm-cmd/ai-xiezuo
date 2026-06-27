# 办公文档处理环境

用途：给 Codex / Cursor 处理 Word、Excel、PPT、PDF、HTML 成品时使用，避免每次临时发现缺包。

## 已覆盖能力

- Word：`python-docx` 生成/读取 `.docx`
- Excel：`pandas`、`openpyxl`、`xlrd`、`xlsxwriter`
- PPT：`python-pptx`
- PDF：`pypdf`、`pdfplumber`、`pymupdf`、`reportlab`、`qpdf`、`ghostscript`、`mupdf-tools`、`poppler`
- HTML/Markdown：`jinja2`、`markdown`、`beautifulsoup4`、`lxml`、`pandoc`
- 图表/图片：`matplotlib`、`seaborn`、`Pillow`、`ImageMagick`
- OCR：`tesseract`
- 幻灯片/网页转 PDF：`@marp-team/marp-cli`、`decktape`

## 使用方式

```sh
/Volumes/Lexar2T/AI协作/脚本/office_tools/.venv/bin/python \
  /Volumes/Lexar2T/AI协作/脚本/office_tools/office_healthcheck.py
```

重建 Python 环境：

```sh
python3 -m venv /Volumes/Lexar2T/AI协作/脚本/office_tools/.venv
/Volumes/Lexar2T/AI协作/脚本/office_tools/.venv/bin/python -m pip install -U pip wheel setuptools
/Volumes/Lexar2T/AI协作/脚本/office_tools/.venv/bin/python -m pip install -r /Volumes/Lexar2T/AI协作/脚本/office_tools/requirements.txt
```

## LibreOffice 状态

已安装：`/Applications/LibreOffice.app`

已验证：

- `soffice --headless` 可执行
- `.docx` -> PDF
- `.xlsx` -> PDF
- `.pptx` -> PDF

补充说明：

- Homebrew cask 当前指向的 `25.2.3` Apple Silicon 下载地址返回 404，因此本次改为官方 `26.2.4` DMG 直装。
- 安装包保留在 `暂存/installers/`，后续可按需删除。

如需重装，可使用：

```sh
mkdir -p /Volumes/Lexar2T/AI协作/暂存/installers
curl -L --fail -o /Volumes/Lexar2T/AI协作/暂存/installers/LibreOffice_26.2.4_MacOS_aarch64.dmg \
  https://download.documentfoundation.org/libreoffice/stable/26.2.4/mac/aarch64/LibreOffice_26.2.4_MacOS_aarch64.dmg
hdiutil attach /Volumes/Lexar2T/AI协作/暂存/installers/LibreOffice_26.2.4_MacOS_aarch64.dmg -nobrowse
cp -R /Volumes/LibreOffice/LibreOffice.app /Applications/
hdiutil detach /Volumes/LibreOffice
```
