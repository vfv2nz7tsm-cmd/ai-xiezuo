#!/usr/bin/env python3
"""月度提佣提报：路由 + HTML + entry/summary 入口 + 建表 + 重启。

在生产机执行（推荐 curl 拉取后运行）：
  python3 /opt/jingrui-daily-v2/tools/deploy_commission_report.py

或 scp 本仓库 脚本/jingrui_deploy/ 下文件后 ssh 执行。
"""
from __future__ import annotations

import py_compile
import re
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

_HERE = Path(__file__).resolve().parent
_DEPLOY = _HERE if (_HERE / "routes" / "commission_report.py").exists() else _HERE / "jingrui_deploy"
if not (_DEPLOY / "routes" / "commission_report.py").exists():
    _DEPLOY = _HERE.parent / "jingrui_deploy"

SRC_ROUTE = _DEPLOY / "routes" / "commission_report.py"
SRC_HTML_REPORT = _DEPLOY / "html" / "commission_report.html"
SRC_HTML_SUMMARY = _DEPLOY / "html" / "commission_summary_content.html"

DEST_ROUTE = BASE / "routes" / "commission_report.py"
DEST_HTML_REPORT = BASE / "html" / "commission_report.html"
DEST_HTML_SUMMARY = BASE / "html" / "commission_summary_content.html"
INIT = BASE / "routes" / "__init__.py"
ENTRY = BASE / "html" / "entry.html"
SUMMARY = BASE / "html" / "summary.html"
APP = BASE / "app.py"
SMOKE = BASE / "tools" / "smoke_test.sh"
DB = BASE / "data" / "reports.sqlite3"

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS commission_monthly_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT NOT NULL,
    campus TEXT NOT NULL,
    principal_name TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(month, campus)
);
"""


def backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + f".bak.commission_report_{STAMP}"))


def install_files() -> None:
    for src, dest in [
        (SRC_ROUTE, DEST_ROUTE),
        (SRC_HTML_REPORT, DEST_HTML_REPORT),
        (SRC_HTML_SUMMARY, DEST_HTML_SUMMARY),
    ]:
        if not src.exists():
            raise SystemExit(f"源文件不存在: {src}")
        backup(dest)
        shutil.copy2(src, dest)
        print("installed", dest)
    py_compile.compile(str(DEST_ROUTE), doraise=True)


def ensure_table() -> None:
    with sqlite3.connect(DB, timeout=15) as conn:
        conn.execute(CREATE_SQL)
        conn.commit()
    print("table commission_monthly_reports OK")


def patch_routes_init() -> None:
    if not INIT.exists():
        raise SystemExit(f"缺少 {INIT}")
    backup(INIT)
    text = INIT.read_text(encoding="utf-8")
    import_line = "from . import commission_report  # noqa: F401  # 月度提佣提报"
    if import_line not in text:
        if not text.endswith("\n"):
            text += "\n"
        text += import_line + "\n"
        INIT.write_text(text, encoding="utf-8")
        print("patched", INIT)
    else:
        print("__init__.py already imports commission_report")


def patch_app_public_paths() -> None:
    if not APP.exists():
        print("skip app.py:", APP, "not found")
        return
    backup(APP)
    text = APP.read_text(encoding="utf-8")
    paths = ["/commission_report.html"]
    changed = False
    for p in paths:
        if p in text:
            continue
        needle = '    "/attendance.html",\n'
        if needle not in text:
            needle = '    "/inventory_stock.html",\n'
        if needle not in text:
            print("warn: PUBLIC_STATIC_PATHS anchor not found for", p)
            continue
        text = text.replace(needle, needle + f'    "{p}",\n', 1)
        changed = True
        print("added to PUBLIC_STATIC_PATHS:", p)
    if changed:
        py_compile.compile(str(APP), doraise=True)
        APP.write_text(text, encoding="utf-8")


def patch_entry_html() -> None:
    if not ENTRY.exists():
        print("skip entry.html not found")
        return
    backup(ENTRY)
    text = ENTRY.read_text(encoding="utf-8")
    if "/commission_report.html" in text:
        print("entry.html already has commission link")
        return
    old = '''href="/inventory_stock.html" style="text-decoration:none">
      <div class="role-icon" style="background:var(--success-soft)">📦</div>
      <div class="role-info">
        <div class="role-name">物资管理</div>
        <div class="role-desc">入库录入 · 出库申请 · 盘点填报</div>
      </div>
      <div class="role-arrow">›</div>
    </a>`);'''
    insert_block = '''href="/inventory_stock.html" style="text-decoration:none">
      <div class="role-icon" style="background:var(--success-soft)">📦</div>
      <div class="role-info">
        <div class="role-name">物资管理</div>
        <div class="role-desc">入库录入 · 出库申请 · 盘点填报</div>
      </div>
      <div class="role-arrow">›</div>
    </a>`);
    cards.push(`<a class="role-card" href="/commission_report.html" style="text-decoration:none">
      <div class="role-icon" style="background:var(--accent-soft)">💰</div>
      <div class="role-info">
        <div class="role-name">月度提佣提报</div>
        <div class="role-desc">员工提佣 + 校长团队提成 · 月底提交总部</div>
      </div>
      <div class="role-arrow">›</div>
    </a>`);'''
    if old not in text:
        raise SystemExit("entry.html patch anchor not found")
    text = text.replace(old, insert_block, 1)
    ENTRY.write_text(text, encoding="utf-8")
    print("patched entry.html")


def patch_summary_html() -> None:
    if not SUMMARY.exists():
        print("skip summary.html not found")
        return
    backup(SUMMARY)
    text = SUMMARY.read_text(encoding="utf-8")
    nav_line = "    { group: 'config', key: 'commission', label: '提佣提报汇总', src: '/commission_summary_content.html', desc: '8 校月度提报 · 状态 · 汇总导出' },"
    if "key: 'commission'" in text:
        print("summary.html already has commission nav")
        return
    needle = "    { group: 'config', key: 'salary',     label: '薪酬结算',"
    if needle not in text:
        raise SystemExit("summary.html NAV_REGISTRY anchor not found")
    text = text.replace(needle, nav_line + "\n" + needle, 1)
    SUMMARY.write_text(text, encoding="utf-8")
    print("patched summary.html")


def patch_smoke_test() -> None:
    if not SMOKE.exists():
        print("skip smoke:", SMOKE)
        return
    backup(SMOKE)
    text = SMOKE.read_text(encoding="utf-8")
    ep = '"/api/commission-report/campus-status?month=$(date +%Y-%m)"'
    if "/api/commission-report/campus-status" in text:
        print("smoke already has commission-report")
        return
    needle = '"/api/check-submitted'
    if needle not in text:
        print("warn: smoke anchor not found")
        return
    text = text.replace(needle, ep + "\n  " + needle, 1)
    public_cond = '[[ "$ep" == "/health" || "$ep" == "/health/deep" || "$ep" == "/api/roster" || "$ep" == "/api/check-submitted"* ]]; then'
    public_new = public_cond.replace(' ]]; then', ' || "$ep" == "/api/commission-report/campus-status"* || "$ep" == "/api/commission-report/check-submitted"* ]]; then')
    if public_cond in text:
        text = text.replace(public_cond, public_new, 1)
    SMOKE.write_text(text, encoding="utf-8")
    print("patched smoke_test.sh")


def restart_service() -> None:
    subprocess.run(["systemctl", "restart", "daily-report"], check=True)
    print("restarted daily-report")


def verify() -> None:
    import urllib.parse

    month = datetime.now().strftime("%Y-%m")
    tests = [
        f"http://127.0.0.1:8898/api/commission-report/campus-status?month={month}",
        "http://127.0.0.1:8898/commission_report.html",
    ]
    for url in tests:
        out = subprocess.check_output(["curl", "-sS", "-w", "\nHTTP:%{http_code}", url], text=True)
        print(out[-120:])
        if "HTTP:200" not in out:
            raise SystemExit(f"verify failed: {url}")
    print("verify OK")


def main() -> None:
    if not BASE.exists():
        raise SystemExit(f"生产目录不存在: {BASE}（请在 81.70.174.77 上执行）")
    install_files()
    ensure_table()
    patch_routes_init()
    patch_app_public_paths()
    patch_entry_html()
    patch_summary_html()
    patch_smoke_test()
    restart_service()
    verify()
    if SMOKE.exists():
        subprocess.run(["bash", str(SMOKE)], check=False)
    print("OK commission_report", STAMP)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("FAILED:", exc, file=sys.stderr)
        raise
