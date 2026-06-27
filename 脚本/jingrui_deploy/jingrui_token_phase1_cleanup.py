#!/usr/bin/env python3
"""阶段一收尾：清理残留 token 行。"""
from pathlib import Path
import re

HTML = Path("/opt/jingrui-daily-v2/html")
patterns = [
    (r"\nlocalStorage\.setItem\('jingrui_report_token', TOKEN\);\n", "\n"),
    (r"\n  localStorage\.setItem\('jingrui_report_token', TOKEN\);\n", "\n"),
    (
        r"  const token = qs\.get\('token'\) \|\| localStorage\.getItem\('jingrui_report_token'\) \|\| 'jingrui2026@report';\n"
        r"  localStorage\.setItem\('jingrui_report_token', token\);\n",
        "",
    ),
    (r"    p\.set\('token', token\);\n", ""),
]

for p in HTML.rglob("*.html"):
    if "system_backups" in str(p) or "releases" in str(p) or ".bak." in str(p):
        continue
    text = p.read_text(encoding="utf-8")
    orig = text
    for pat, rep in patterns:
        text = re.sub(pat, rep, text)
    text = text.replace("?token=${encodeURIComponent(token)}&", "?")
    text = text.replace("?token=${encodeURIComponent(token)}", "")
    if text != orig:
        p.write_text(text, encoding="utf-8")
        print("cleaned", p)

print("cleanup done")
