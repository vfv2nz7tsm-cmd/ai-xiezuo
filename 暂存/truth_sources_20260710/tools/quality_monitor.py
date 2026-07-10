#!/usr/bin/env python3
"""Read-only ops monitor: health/deep + SQLite RO stats + submission summary."""
import json
import os
import shutil
import sqlite3

from tools.db_tenant import env_tid
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

BASE_URL = os.environ.get("JINGRUI_BASE_URL", "http://127.0.0.1:8898")
CONFIG_FILE = Path(os.environ.get("JINGRUI_CONFIG", "/opt/jingrui-daily-v2/secure/internal_api.json"))
TOKEN = os.environ.get("JINGRUI_TOKEN", "")
LOG_FILE = Path(os.environ.get("JINGRUI_QUALITY_LOG", "/opt/jingrui-daily-v2/logs/quality_monitor.log"))
DB_URI = os.environ.get(
    "JINGRUI_DB_URI",
    "file:/opt/jingrui-daily-v2/data/reports.sqlite3?mode=ro",
)
SYSTEM_BACKUP_LINK = Path(
    os.environ.get(
        "JINGRUI_SYSTEM_BACKUP_LINK",
        "/opt/jingrui-daily-v2/system_backups/latest",
    )
)
DATA_DIR = Path(os.environ.get("JINGRUI_DATA_DIR", "/opt/jingrui-daily-v2/data"))


def today():
    return datetime.now().strftime("%Y-%m-%d")


def fetch_json(path, timeout=12):
    global TOKEN
    if not TOKEN and CONFIG_FILE.exists():
        with CONFIG_FILE.open("r", encoding="utf-8") as f:
            TOKEN = json.load(f).get("internal_token", "")
    headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}
    req = urllib.request.Request(f"{BASE_URL}{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def readonly_db_stats(date):
    tid = env_tid()
    with sqlite3.connect(DB_URI, uri=True) as conn:
        conn.row_factory = sqlite3.Row
        reports = conn.execute("SELECT COUNT(*) AS c FROM reports WHERE tenant_id=?", (tid,)).fetchone()["c"]
        audit_logs = conn.execute("SELECT COUNT(*) AS c FROM audit_logs WHERE tenant_id=?", (tid,)).fetchone()["c"]
        open_issues = conn.execute(
            "SELECT COUNT(*) AS c FROM data_quality_issues WHERE status=? AND tenant_id=?",
            ("open", tid),
        ).fetchone()["c"]
        issues_today = conn.execute(
            """
            SELECT COUNT(*) AS c FROM data_quality_issues
            WHERE issue_date=? AND status != ? AND tenant_id=?
            """,
            (date, "resolved", tid),
        ).fetchone()["c"]
    return {
        "reports": reports,
        "audit_logs": audit_logs,
        "open_issues": open_issues,
        "issues_today": issues_today,
    }


def backup_status():
    link = SYSTEM_BACKUP_LINK
    if not link.exists():
        return {"latest": "", "latest_age_seconds": None, "ok": False, "jingrui_ok": False}
    target = link.resolve() if link.is_symlink() else link
    age = int(time.time() - target.stat().st_mtime)
    reports_ok = (target / "reports.sqlite3").is_file()
    jingrui_ok = (target / "jingrui.db").is_file()
    ok = age < 172800 and reports_ok and jingrui_ok
    return {
        "latest": str(target),
        "latest_age_seconds": age,
        "reports_ok": reports_ok,
        "jingrui_ok": jingrui_ok,
        "ok": ok,
    }


def disk_status():
    usage = shutil.disk_usage(str(DATA_DIR))
    free_pct = round(usage.free / usage.total * 100, 2) if usage.total else 0
    return {
        "free_percent": free_pct,
        "free_bytes": usage.free,
        "ok": free_pct > 15,
    }


def write_log(row):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _failed_health_checks(health):
    checks = health.get("checks") or {}
    return [k for k, ok in checks.items() if not ok]


def maybe_alert(row):
    if row.get("success"):
        return None
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from ops_alerts_engine import (
            _already_pushed,
            _connect_reports,
            _record_push,
            init_alert_log_table,
            load_app_config,
            send_wecom_markdown,
        )

        alert_date = today()
        cfg = load_app_config()
        conn = _connect_reports()
        init_alert_log_table(conn)
        key = f"quality_monitor_{alert_date}"
        if _already_pushed(conn, key, alert_date):
            conn.close()
            return {"skipped": True}
        parts = ["### ⚠️ 质量巡检异常"]
        if row.get("failed_checks"):
            parts.append(f"- health: {row['failed_checks']}")
        if not row.get("submission_ok"):
            parts.append("- submission-status 异常")
        if row.get("error"):
            parts.append(f"- 错误: {row['error']}")
        if row.get("backup") and not row["backup"].get("ok"):
            parts.append(f"- 备份: {row['backup']}")
        if row.get("disk") and not row["disk"].get("ok"):
            parts.append(f"- 磁盘: {row['disk']}")
        msg = "\n".join(parts) + f"\n\n> {row.get('time')}"
        result = send_wecom_markdown(msg, cfg)
        if result.get("success"):
            _record_push(conn, key, "quality", alert_date, msg[:500])
            conn.commit()
        conn.close()
        return result
    except Exception as exc:
        return {"error": str(exc)}


def main():
    started = time.time()
    date = os.environ.get("JINGRUI_CHECK_DATE", today())
    row = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "date": date,
        "mode": "readonly",
        "success": False,
    }
    try:
        health = fetch_json("/health/deep")
        submission = fetch_json(f"/api/reports/submission-status?date={date}")
        db_stats = readonly_db_stats(date)
        backup = backup_status()
        disk = disk_status()

        health_ok = bool(health.get("success")) and not _failed_health_checks(health)
        submission_ok = bool(submission.get("success"))
        sub_summary = submission.get("summary") or {}

        row.update({
            "success": health_ok and submission_ok and backup.get("ok", True) and disk.get("ok", True),
            "health_ok": health_ok,
            "submission_ok": submission_ok,
            "health_status": health.get("status", "unknown"),
            "failed_checks": _failed_health_checks(health),
            "db": db_stats,
            "backup": backup,
            "disk": disk,
            "submission": {
                "total": sub_summary.get("total"),
                "submitted": sub_summary.get("submitted"),
                "missing": sub_summary.get("missing"),
                "late": sub_summary.get("late"),
                "duplicate": sub_summary.get("duplicate"),
                "resubmitted": sub_summary.get("resubmitted"),
                "updated": sub_summary.get("updated"),
            },
            "elapsed_ms": int((time.time() - started) * 1000),
        })
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, sqlite3.Error) as e:
        row.update({"error": str(e), "elapsed_ms": int((time.time() - started) * 1000)})
    write_log(row)
    if not row.get("success"):
        row["alert"] = maybe_alert(row)
    safe = {k: v for k, v in row.items() if k != "token"}
    print(json.dumps(safe, ensure_ascii=False))
    return 0 if row.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
