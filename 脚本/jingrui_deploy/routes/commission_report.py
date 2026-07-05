"""校区月度提佣提报：校长填写 → 总部汇总。"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime

from route_table import register_route

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DB = os.path.join(SCRIPT_DIR, "data", "reports.sqlite3")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")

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


def _connect():
    conn = sqlite3.connect(REPORTS_DB, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_table():
    with _connect() as conn:
        conn.execute(CREATE_SQL)
        conn.commit()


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


def _is_principal(http, campus: str, name: str) -> bool:
    campus = (campus or "").strip()
    name = (name or "").strip()
    if not campus or not name:
        return False
    for person in _load_roster(http).get(campus) or []:
        if (person.get("name") or "").strip() != name:
            continue
        role = (person.get("role") or "").strip().lower()
        position = (person.get("position") or "").strip()
        if role == "principal" or "校长" in position:
            return True
    try:
        with _connect() as conn:
            row = conn.execute(
                """
                SELECT 1 FROM staff_members
                WHERE campus=? AND name=? AND status='active'
                  AND (role='principal' OR position LIKE '%校长%')
                LIMIT 1
                """,
                (campus, name),
            ).fetchone()
            return bool(row)
    except Exception:
        return False


def _hq_allowed(http) -> bool:
    try:
        if http.token_ok():
            return True
    except Exception:
        pass
    sess = {}
    try:
        sess = http.wecom_session() or {}
    except Exception:
        sess = {}
    if sess.get("platform_console"):
        return True
    role_kind = (sess.get("role_kind") or "").strip()
    if role_kind in ("hq", "platform_console"):
        return True
    name = (sess.get("name") or "").strip()
    if name in ("郭仲奇", "管恩惠", "王伯阳"):
        return True
    return False


def _parse_month(raw: str) -> str:
    month = (raw or "").strip()
    if not MONTH_RE.match(month):
        raise ValueError("month 格式须为 YYYY-MM")
    return month


def _row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if not row:
        return None
    payload = {}
    try:
        payload = json.loads(row["payload_json"] or "{}")
    except Exception:
        payload = {}
    return {
        "month": row["month"],
        "campus": row["campus"],
        "principal_name": row["principal_name"],
        "submitted_at": row["submitted_at"],
        "updated_at": row["updated_at"],
        "payload": payload,
    }


@register_route("GET", "/api/commission-report/check-submitted", requires_token=False)
def commission_check_submitted(http, params):
    ensure_table()
    try:
        month = _parse_month((params.get("month", [""])[0] or "").strip())
    except ValueError as e:
        http.send_json({"success": False, "error": str(e)}, status=400)
        return
    campus = (params.get("campus", [""])[0] or "").strip()
    if not campus:
        http.send_json({"success": False, "error": "缺少 campus"}, status=400)
        return
    with _connect() as conn:
        row = conn.execute(
            "SELECT submitted_at, principal_name, updated_at FROM commission_monthly_reports WHERE month=? AND campus=?",
            (month, campus),
        ).fetchone()
    http.send_json({
        "success": True,
        "submitted": bool(row),
        "submitted_at": row["submitted_at"] if row else None,
        "principal_name": row["principal_name"] if row else None,
        "updated_at": row["updated_at"] if row else None,
    })


@register_route("GET", "/api/commission-report/mine", requires_token=False)
def commission_mine(http, params):
    ensure_table()
    try:
        month = _parse_month((params.get("month", [""])[0] or "").strip())
    except ValueError as e:
        http.send_json({"success": False, "error": str(e)}, status=400)
        return
    campus = (params.get("campus", [""])[0] or "").strip()
    name = (params.get("name", [""])[0] or "").strip()
    if not campus or not name:
        http.send_json({"success": False, "error": "缺少 campus 或 name"}, status=400)
        return
    if not _is_principal(http, campus, name):
        http.send_json({"success": False, "error": "仅校区校长可读取本校区提报"}, status=403)
        return
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM commission_monthly_reports WHERE month=? AND campus=?",
            (month, campus),
        ).fetchone()
    if not row:
        http.send_json({"success": True, "submitted": False, "report": None})
        return
    data = _row_to_dict(row)
    data["success"] = True
    data["submitted"] = True
    data["report"] = data.pop("payload")
    http.send_json(data)


@register_route("POST", "/api/commission-report/submit", requires_token=False)
def commission_submit(http, body):
    ensure_table()
    body = body or {}
    try:
        month = _parse_month(body.get("month") or "")
    except ValueError as e:
        http.send_json({"success": False, "error": str(e)}, status=400)
        return
    campus = (body.get("campus") or "").strip()
    name = (body.get("principal_name") or body.get("name") or "").strip()
    if not campus or not name:
        http.send_json({"success": False, "error": "缺少 campus 或 principal_name"}, status=400)
        return
    if not _is_principal(http, campus, name):
        http.send_json({"success": False, "error": "花名册校验失败：提交人须为本校区校长"}, status=403)
        return

    staff_rows = body.get("staff_rows")
    principal_row = body.get("principal_row")
    if not isinstance(staff_rows, list):
        http.send_json({"success": False, "error": "staff_rows 必须是数组"}, status=400)
        return
    if not isinstance(principal_row, dict):
        http.send_json({"success": False, "error": "principal_row 必须是对象"}, status=400)
        return

    force = bool(body.get("force"))
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "staff_rows": staff_rows,
        "principal_row": principal_row,
        "totals": body.get("totals") or {},
        "note": (body.get("note") or "").strip(),
        "schema_version": 1,
    }
    payload_text = json.dumps(payload, ensure_ascii=False)

    with _connect() as conn:
        existing = conn.execute(
            "SELECT id, submitted_at FROM commission_monthly_reports WHERE month=? AND campus=?",
            (month, campus),
        ).fetchone()
        if existing and not force:
            http.send_json({
                "success": False,
                "already_submitted": True,
                "message": f"{campus} {month} 提佣表已提交（{existing['submitted_at']}），是否覆盖？",
                "submitted_at": existing["submitted_at"],
            })
            return
        if existing:
            conn.execute(
                """
                UPDATE commission_monthly_reports
                SET principal_name=?, payload_json=?, updated_at=?
                WHERE month=? AND campus=?
                """,
                (name, payload_text, now, month, campus),
            )
            submitted_at = existing["submitted_at"]
        else:
            conn.execute(
                """
                INSERT INTO commission_monthly_reports
                (month, campus, principal_name, payload_json, submitted_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (month, campus, name, payload_text, now, now),
            )
            submitted_at = now
        conn.commit()

    http.send_json({
        "success": True,
        "month": month,
        "campus": campus,
        "principal_name": name,
        "submitted_at": submitted_at,
        "updated_at": now,
        "message": "月度提佣提报已保存",
    })


@register_route("GET", "/api/commission-report/aggregate", requires_token=False)
def commission_aggregate(http, params):
    """总部汇总：需企微总部权限或 access token。"""
    ensure_table()
    if not _hq_allowed(http):
        http.send_json({"success": False, "error": "访问未授权"}, status=401)
        return
    try:
        month = _parse_month((params.get("month", [""])[0] or "").strip())
    except ValueError as e:
        http.send_json({"success": False, "error": str(e)}, status=400)
        return

    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT month, campus, principal_name, payload_json, submitted_at, updated_at
            FROM commission_monthly_reports
            WHERE month=?
            ORDER BY campus
            """,
            (month,),
        ).fetchall()

    reports = []
    for row in rows:
        payload = {}
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except Exception:
            payload = {}
        reports.append({
            "campus": row["campus"],
            "principal_name": row["principal_name"],
            "submitted_at": row["submitted_at"],
            "updated_at": row["updated_at"],
            "staff_rows": payload.get("staff_rows") or [],
            "principal_row": payload.get("principal_row") or {},
            "totals": payload.get("totals") or {},
            "note": payload.get("note") or "",
        })

    http.send_json({
        "success": True,
        "month": month,
        "count": len(reports),
        "reports": reports,
    })


@register_route("GET", "/api/commission-report/campus-status", requires_token=False)
def commission_campus_status(http, params):
    """某月各校区提交状态（总部或公开只读统计）。"""
    ensure_table()
    try:
        month = _parse_month((params.get("month", [""])[0] or "").strip())
    except ValueError as e:
        http.send_json({"success": False, "error": str(e)}, status=400)
        return

    roster = _load_roster(http)
    principal_campuses = []
    for campus, people in roster.items():
        if campus in ("总部",):
            continue
        for p in people or []:
            role = (p.get("role") or "").strip().lower()
            pos = (p.get("position") or "").strip()
            if role == "principal" or "校长" in pos:
                principal_campuses.append({"campus": campus, "principal": p.get("name") or ""})
                break

    with _connect() as conn:
        submitted = {
            r["campus"]: r
            for r in conn.execute(
                "SELECT campus, principal_name, submitted_at, updated_at FROM commission_monthly_reports WHERE month=?",
                (month,),
            ).fetchall()
        }

    items = []
    for item in principal_campuses:
        campus = item["campus"]
        row = submitted.get(campus)
        items.append({
            "campus": campus,
            "expected_principal": item["principal"],
            "submitted": bool(row),
            "principal_name": row["principal_name"] if row else None,
            "submitted_at": row["submitted_at"] if row else None,
        })

    http.send_json({
        "success": True,
        "month": month,
        "total": len(items),
        "submitted": sum(1 for x in items if x["submitted"]),
        "missing": sum(1 for x in items if not x["submitted"]),
        "items": items,
    })
