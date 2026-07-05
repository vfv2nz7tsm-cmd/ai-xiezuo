"""本人月度日报只读查询（entry.html「本月日报核对」）。

公开接口，与 /api/check-submitted 同级：凭 campus + name 查本人记录，
花名册校验通过才返回数据，否则空列表（不泄露是否在册）。
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import date, datetime, timedelta

from route_table import register_route

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DB = os.path.join(SCRIPT_DIR, "data", "reports.sqlite3")

MONTH_RE = re.compile(r"^\d{4}-\d{2}$")

_META_COLS = (
    "submitted_at",
    "status",
    "review_status",
    "audit_status",
    "approval_status",
    "approved",
    "is_approved",
    "updated_at",
)


def _connect_reports():
    conn = sqlite3.connect(REPORTS_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _table_columns(conn, table: str) -> set[str]:
    try:
        return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
    except Exception:
        return set()


def _load_roster(http):
    try:
        roster = http.store.get_roster_config()
        if roster:
            return roster
    except Exception:
        pass
    loader = getattr(http, "load_roster_data", None)
    if callable(loader):
        try:
            return loader() or {}
        except Exception:
            pass
    return {}


def _roster_allows(http, campus: str, name: str) -> bool:
    campus = (campus or "").strip()
    name = (name or "").strip()
    if not campus or not name:
        return False

    for person in _load_roster(http).get(campus) or []:
        if (person.get("name") or "").strip() != name:
            continue
        if person.get("need_report") is False:
            continue
        return True

    try:
        with _connect_reports() as conn:
            if "staff_members" not in {
                row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }:
                return False
            row = conn.execute(
                """
                SELECT 1 FROM staff_members
                WHERE campus=? AND name=? AND status='active' AND need_report=1
                LIMIT 1
                """,
                (campus, name),
            ).fetchone()
            return bool(row)
    except Exception:
        return False


def _month_bounds(month: str) -> tuple[str, str] | None:
    try:
        y, m = map(int, month.split("-"))
        start = date(y, m, 1)
        if m == 12:
            end = date(y, 12, 31)
        else:
            end = date(y, m + 1, 1) - timedelta(days=1)
        today = date.today()
        if end > today:
            end = today
        return start.isoformat(), end.isoformat()
    except Exception:
        return None


def _row_to_report(row: sqlite3.Row) -> dict:
    payload = {}
    if "payload_json" in row.keys() and row["payload_json"]:
        try:
            payload = json.loads(row["payload_json"])
            if not isinstance(payload, dict):
                payload = {}
        except Exception:
            payload = {}

    report = dict(payload)
    for key in _META_COLS:
        if key in row.keys() and row[key] is not None:
            report.setdefault(key, row[key])
    report.setdefault("campus", row["campus"])
    report.setdefault("name", row["name"])
    report.setdefault("date", row["date"])
    report.setdefault("type", row["type"])
    return report


def _empty_payload(http, month: str, campus: str, name: str):
    http.send_json({
        "success": True,
        "month": month,
        "campus": campus,
        "name": name,
        "reports": [],
    })


@register_route("GET", "/api/my-reports", requires_token=False)
def my_reports(http, params):
    month = (params.get("month", [""])[0] or "").strip()
    campus = (params.get("campus", [""])[0] or "").strip()
    name = (params.get("name", [""])[0] or "").strip()

    if not MONTH_RE.match(month):
        http.send_json({"success": False, "error": "month 格式须为 YYYY-MM"}, status=400)
        return
    if not campus or not name:
        http.send_json({"success": False, "error": "缺少 campus 或 name"}, status=400)
        return

    bounds = _month_bounds(month)
    if not bounds:
        http.send_json({"success": False, "error": "month 无效"}, status=400)
        return
    start, end = bounds

    if not _roster_allows(http, campus, name):
        _empty_payload(http, month, campus, name)
        return

    with _connect_reports() as conn:
        cols = _table_columns(conn, "reports")
        select_cols = ["date", "campus", "type", "name", "payload_json"]
        for col in _META_COLS:
            if col in cols and col not in select_cols:
                select_cols.append(col)
        sql = (
            f"SELECT {', '.join(select_cols)} FROM reports "
            "WHERE campus=? AND name=? AND date>=? AND date<=? "
            "ORDER BY date DESC, type"
        )
        rows = conn.execute(sql, (campus, name, start, end)).fetchall()

    reports = [
        {"date": row["date"], "type": row["type"], "report": _row_to_report(row)}
        for row in rows
    ]
    http.send_json({
        "success": True,
        "month": month,
        "campus": campus,
        "name": name,
        "reports": reports,
    })
