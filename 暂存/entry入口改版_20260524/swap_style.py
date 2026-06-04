#!/usr/bin/env python3
"""Replace the FIRST <style>...</style> block content in an HTML file.

Usage: swap_style.py <html_file> <new_css_file> <output_html>
"""
import re
import sys
from pathlib import Path

if len(sys.argv) != 4:
    print("usage: swap_style.py <html> <css> <out>", file=sys.stderr)
    sys.exit(1)

html_path = Path(sys.argv[1])
css_path = Path(sys.argv[2])
out_path = Path(sys.argv[3])

text = html_path.read_text(encoding="utf-8")
new_css = css_path.read_text(encoding="utf-8")

pattern = re.compile(r"(<style>)(.*?)(</style>)", re.DOTALL)
matches = list(pattern.finditer(text))
if not matches:
    print("no <style> block", file=sys.stderr)
    sys.exit(2)
if len(matches) > 1:
    print(f"WARN: {len(matches)} <style> blocks; replacing first only", file=sys.stderr)

m = matches[0]
new_text = text[: m.start(2)] + "\n" + new_css.rstrip() + "\n    " + text[m.end(2):]
out_path.write_text(new_text, encoding="utf-8")
print(f"OK -> {out_path} ({len(new_text)} bytes)")
