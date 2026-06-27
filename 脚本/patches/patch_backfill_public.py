#!/usr/bin/env python3
from pathlib import Path
import shutil
from datetime import datetime

p = Path("/opt/jingrui-daily-v2/app.py")
shutil.copy2(p, str(p) + f".bak.backfill_public_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
t = p.read_text(encoding="utf-8")
needle = '    "/quality_center_content.html",\n'
insert = needle + '    "/backfill_progress.html",\n'
if "/backfill_progress.html" not in t:
    if needle not in t:
        raise SystemExit("needle not found")
    p.write_text(t.replace(needle, insert), encoding="utf-8")
    print("added backfill_progress to PUBLIC_STATIC_PATHS")
else:
    print("already present")
