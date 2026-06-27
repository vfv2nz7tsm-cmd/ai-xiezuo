#!/usr/bin/env python3
"""Patch common.js: sessionStorage -> localStorage, keep compat token on probe ok"""
from pathlib import Path
import shutil
from datetime import datetime

STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path("/opt/jingrui-daily-v2")

for rel in ("html/static/common.js", "html/common.js"):
    p = BASE / rel
    if not p.exists():
        continue
    shutil.copy2(p, p.with_suffix(p.suffix + f".bak.fix401_{STAMP}"))
    t = p.read_text(encoding="utf-8")
    t = t.replace("sessionStorage", "localStorage")
    # After localStorage migration, remove the line that deletes compat token on probe success
    t = t.replace(
        "      if (probe.ok) {\n        try { localStorage.removeItem('jr_compat_token'); } catch (e) {}\n        params.delete('token');",
        "      if (probe.ok) {\n        params.delete('token');",
    )
    p.write_text(t, encoding="utf-8")
    print("patched", p)
