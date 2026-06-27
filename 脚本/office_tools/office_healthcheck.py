#!/usr/bin/env python3
from __future__ import annotations

import importlib
import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "healthcheck_out"

PY_MODULES = {
    "pandas": "pandas",
    "openpyxl": "openpyxl",
    "xlrd": "xlrd",
    "xlsxwriter": "xlsxwriter",
    "python-docx": "docx",
    "python-pptx": "pptx",
    "pypdf": "pypdf",
    "pdfplumber": "pdfplumber",
    "pymupdf": "fitz",
    "Pillow": "PIL",
    "beautifulsoup4": "bs4",
    "lxml": "lxml",
    "weasyprint": "weasyprint",
    "playwright": "playwright",
    "matplotlib": "matplotlib",
    "numpy": "numpy",
    "jinja2": "jinja2",
    "markdown": "markdown",
    "reportlab": "reportlab",
    "tabula-py": "tabula",
    "camelot-py": "camelot",
}

BINARIES = [
    "pandoc",
    "qpdf",
    "gs",
    "mutool",
    "pdftotext",
    "pdftoppm",
    "magick",
    "tesseract",
    "marp",
    "decktape",
    "soffice",
    "libreoffice",
]


def check_modules() -> dict[str, str]:
    result = {}
    for label, module in PY_MODULES.items():
        try:
            importlib.import_module(module)
        except Exception as exc:
            result[label] = f"MISS: {type(exc).__name__}: {exc}"
        else:
            result[label] = "OK"
    return result


def check_bins() -> dict[str, str]:
    result = {}
    for name in BINARIES:
        path = shutil.which(name)
        if path:
            result[name] = path
            continue
        if name == "soffice":
            lo_path = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
            result[name] = str(lo_path) if lo_path.exists() else "MISS"
            continue
        if name == "libreoffice":
            lo_app = Path("/Applications/LibreOffice.app")
            result[name] = str(lo_app) if lo_app.exists() else "MISS"
            continue
        result[name] = "MISS"
    return result


def run_sample() -> dict[str, str]:
    OUT.mkdir(exist_ok=True)
    status = {}

    from docx import Document
    from pptx import Presentation
    from reportlab.pdfgen import canvas
    import openpyxl
    import pandas as pd
    import pdfplumber
    import pypdf

    docx_path = OUT / "sample.docx"
    doc = Document()
    doc.add_heading("办公环境体检", level=1)
    doc.add_paragraph("Word 文档生成正常。")
    doc.save(docx_path)
    status["write_docx"] = "OK" if docx_path.exists() else "MISS"

    xlsx_path = OUT / "sample.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "体检"
    ws.append(["项目", "状态"])
    ws.append(["Excel 生成", "OK"])
    wb.save(xlsx_path)
    df = pd.read_excel(xlsx_path)
    status["write_read_xlsx"] = "OK" if df.shape == (1, 2) else f"WARN shape={df.shape}"

    pptx_path = OUT / "sample.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "办公环境体检"
    slide.placeholders[1].text = "PPT 生成正常。"
    prs.save(pptx_path)
    status["write_pptx"] = "OK" if pptx_path.exists() else "MISS"

    pdf_path = OUT / "sample.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(72, 720, "PDF generation OK")
    c.save()
    reader = pypdf.PdfReader(str(pdf_path))
    with pdfplumber.open(str(pdf_path)) as pdf:
        text = pdf.pages[0].extract_text() or ""
    status["write_read_pdf"] = "OK" if len(reader.pages) == 1 and "PDF generation OK" in text else "WARN"

    html_path = OUT / "sample.html"
    html_path.write_text("<!doctype html><meta charset='utf-8'><h1>HTML 生成正常</h1>", encoding="utf-8")
    status["write_html"] = "OK" if html_path.exists() else "MISS"

    if shutil.which("pandoc"):
        out_html = OUT / "sample_from_pandoc.html"
        cmd = ["pandoc", str(docx_path), "-o", str(out_html)]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        status["pandoc_docx_to_html"] = "OK" if out_html.exists() else "MISS"
    else:
        status["pandoc_docx_to_html"] = "SKIP: pandoc missing"

    soffice = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    if soffice.exists():
        lo_dir = OUT / "libreoffice_pdf"
        lo_dir.mkdir(exist_ok=True)
        conversions = [
            (docx_path, lo_dir / "sample_docx.pdf"),
            (xlsx_path, lo_dir / "sample_xlsx.pdf"),
            (pptx_path, lo_dir / "sample_pptx.pdf"),
        ]
        for source, target in conversions:
            temp_source = lo_dir / source.name
            temp_source.write_bytes(source.read_bytes())
            subprocess.run(
                [str(soffice), "--headless", "--convert-to", "pdf", "--outdir", str(lo_dir), str(temp_source)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            produced = lo_dir / f"{temp_source.stem}.pdf"
            if produced.exists():
                if target.exists():
                    target.unlink()
                produced.rename(target)
            temp_source.unlink(missing_ok=True)
        status["libreoffice_to_pdf"] = (
            "OK"
            if all((lo_dir / name).exists() for name in ["sample_docx.pdf", "sample_xlsx.pdf", "sample_pptx.pdf"])
            else "WARN"
        )
    else:
        status["libreoffice_to_pdf"] = "SKIP: soffice missing"

    return status


def main() -> None:
    report = {
        "root": str(ROOT),
        "python_modules": check_modules(),
        "binaries": check_bins(),
        "sample": run_sample(),
    }
    report_path = OUT / "healthcheck_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\n报告: {report_path}")


if __name__ == "__main__":
    main()
