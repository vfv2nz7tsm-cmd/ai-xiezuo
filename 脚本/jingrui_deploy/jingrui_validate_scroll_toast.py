#!/usr/bin/env python3
"""填报页校验失败时 scrollTo(0) + toast，修复底部看不到 fixed toast 的 UX 问题。"""
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
HTML = BASE / "html"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
SUFFIX = f".bak.validate_scroll_{STAMP}"

SCROLL = "window.scrollTo({ top: 0, behavior: 'smooth' }); "

REPLACEMENTS = [
    # performSubmit (consult / coach)
    (
        "if (err) { toast('errorToast', err); return; }",
        f"if (err) {{ {SCROLL}toast('errorToast', err); return; }}",
    ),
    # coach confirm-modal gate
    (
        "if (err || !runFieldValidation()) { if (err) toast('errorToast', err); return; }",
        f"if (err || !runFieldValidation()) {{ if (err) {{ {SCROLL}toast('errorToast', err); }} return; }}",
    ),
    # principal direct submit
    (
        "if(err)return toast('errorToast',err);",
        f"if(err){{ {SCROLL}return toast('errorToast',err);}}",
    ),
    # principal / consult confirm-modal gate (no toast on err today)
    (
        "if(err||!runFieldValidation())return;",
        f"if(err||!runFieldValidation()){{if(err){{ {SCROLL}toast('errorToast',err);}}return;}}",
    ),
]


def patch_file(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    for old, new in REPLACEMENTS:
        if old in text:
            text = text.replace(old, new, 1)
    if text == original:
        print(f"SKIP (no match): {path.name}")
        return False
    backup = path.with_suffix(path.suffix + SUFFIX)
    shutil.copy2(path, backup)
    path.write_text(text, encoding="utf-8")
    print(f"patched {path.name} -> {backup.name}")
    return True


def main() -> int:
    if not HTML.is_dir():
        print(f"HTML dir missing: {HTML}")
        return 1
    ok = False
    for name in ("principal.html", "coach.html", "consult.html"):
        p = HTML / name
        if patch_file(p):
            ok = True
    if not ok:
        print("No files patched")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
