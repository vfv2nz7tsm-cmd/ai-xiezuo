#!/usr/bin/env python3
"""方案 A：/api/my-reports 改为公开只读（花名册校验，同 check-submitted 级别）。

在生产机执行：
  python3 /opt/jingrui-daily-v2/tools/deploy_my_reports_public.py
或从本仓库：
  scp 脚本/jingrui_deploy/routes/my_reports.py root@81.70.174.77:/opt/jingrui-daily-v2/routes/
  scp 脚本/jingrui_deploy/deploy_my_reports_public.py root@81.70.174.77:/opt/jingrui-daily-v2/tools/
  ssh root@81.70.174.77 'python3 /opt/jingrui-daily-v2/tools/deploy_my_reports_public.py'
"""
from __future__ import annotations

import py_compile
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

# 脚本可在 tools/ 或仓库 jingrui_deploy/ 下执行
_HERE = Path(__file__).resolve().parent
SRC_ROUTE = _HERE / "routes" / "my_reports.py"
if not SRC_ROUTE.exists():
    SRC_ROUTE = _HERE.parent / "jingrui_deploy" / "routes" / "my_reports.py"
if not SRC_ROUTE.exists():
    SRC_ROUTE = Path(__file__).resolve().parents[1] / "jingrui_deploy" / "routes" / "my_reports.py"

DEST_ROUTE = BASE / "routes" / "my_reports.py"
INIT = BASE / "routes" / "__init__.py"
SMOKE = BASE / "tools" / "smoke_test.sh"


def backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + f".bak.my_reports_public_{STAMP}"))


def install_route_file() -> None:
    if not SRC_ROUTE.exists():
        raise SystemExit(f"源文件不存在: {SRC_ROUTE}")
    backup(DEST_ROUTE)
    shutil.copy2(SRC_ROUTE, DEST_ROUTE)
    py_compile.compile(str(DEST_ROUTE), doraise=True)
    print("installed", DEST_ROUTE)


def patch_routes_init() -> None:
    if not INIT.exists():
        raise SystemExit(f"缺少 {INIT}")
    backup(INIT)
    text = INIT.read_text(encoding="utf-8")
    import_line = "from . import my_reports  # noqa: F401  # entry 本月核对（公开只读）"

    # 去掉其它文件里对 /api/my-reports 的注册（保留本模块）
    routes_dir = BASE / "routes"
    for py in routes_dir.glob("*.py"):
        if py.name in ("my_reports.py", "__init__.py"):
            continue
        content = py.read_text(encoding="utf-8")
        if "/api/my-reports" not in content:
            continue
        backup(py)
        patched = re.sub(
            r'@register_route\("GET",\s*"/api/my-reports"[^\n]*\)\s*\ndef\s+\w+\([^\)]*\):',
            lambda m: f"# DISABLED by my_reports_public {STAMP}\n# {m.group(0).replace(chr(10), chr(10)+'# ')}",
            content,
            count=1,
        )
        if patched != content:
            py.write_text(patched, encoding="utf-8")
            print("disabled legacy handler in", py.name)

    if import_line not in text:
        # 放在末尾，确保覆盖同路径旧注册
        if not text.endswith("\n"):
            text += "\n"
        text += import_line + "\n"
        INIT.write_text(text, encoding="utf-8")
        print("patched", INIT)
    else:
        print("__init__.py already imports my_reports")


def patch_smoke_test() -> None:
    if not SMOKE.exists():
        print("skip smoke patch:", SMOKE, "not found")
        return
    backup(SMOKE)
    text = SMOKE.read_text(encoding="utf-8")
    needle = '"/api/check-submitted'
    ep = '"/api/my-reports?month=$(date +%Y-%m)&campus=十二小校区&name=测试"'
    if "/api/my-reports" in text:
        print("smoke already has my-reports")
        return
    if needle not in text:
        print("warn: smoke_test check-submitted anchor not found")
        return
    text = text.replace(needle, ep + "\n  " + needle, 1)
    public_cond = '[[ "$ep" == "/health" || "$ep" == "/health/deep" || "$ep" == "/api/roster" || "$ep" == "/api/check-submitted"* ]]; then'
    public_new = '[[ "$ep" == "/health" || "$ep" == "/health/deep" || "$ep" == "/api/roster" || "$ep" == "/api/check-submitted"* || "$ep" == "/api/my-reports"* ]]; then'
    if public_cond in text:
        text = text.replace(public_cond, public_new, 1)
    SMOKE.write_text(text, encoding="utf-8")
    print("patched", SMOKE)


def restart_service() -> None:
    subprocess.run(["systemctl", "restart", "daily-report"], check=True)
    print("restarted daily-report")


def verify() -> None:
    month = datetime.now().strftime("%Y-%m")
    url = (
        "http://127.0.0.1:8898/api/my-reports?"
        f"month={month}&campus={__import__('urllib.parse').quote('十二小校区')}"
        "&name=测试"
    )
    out = subprocess.check_output(["curl", "-sS", "-w", "\nHTTP:%{http_code}", url], text=True)
    print(out)
    if "HTTP:200" not in out:
        raise SystemExit("verify failed: expected HTTP 200")
    if '"reports"' not in out:
        raise SystemExit("verify failed: missing reports key")
    print("verify OK")


def main() -> None:
    if not BASE.exists():
        raise SystemExit(f"生产目录不存在: {BASE}（请在 81.70.174.77 上执行）")
    install_route_file()
    patch_routes_init()
    patch_smoke_test()
    restart_service()
    verify()
    if SMOKE.exists():
        subprocess.run(["bash", str(SMOKE)], check=False)
    print("OK my_reports_public", STAMP)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("FAILED:", exc, file=sys.stderr)
        raise
