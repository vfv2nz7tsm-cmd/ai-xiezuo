"""Missing daily report status for summary trust UI."""

import os
import sqlite3
from datetime import datetime

from route_table import register_route

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DB = os.path.join(SCRIPT_DIR, "data", "reports.sqlite3")

ROLE_LABELS = {
    "coach": "教练",
    "consult": "顾问",
    "principal": "校长",
}


def _connect_reports():
    conn = sqlite3.connect(REPORTS_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


@register_route("GET", "/api/report-status/missing", requires_token=False)
def report_status_missing(http, params):
    date = (params.get("date", [""])[0] or "").strip()
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        http.send_json({"success": False, "error": "date 格式须为 YYYY-MM-DD"}, status=400)
        return

    with _connect_reports() as conn:
        expected_rows = conn.execute(
            """
            SELECT campus, name, role, position
            FROM staff_members
            WHERE status='active' AND need_report=1
              AND role IN ('coach','consult','principal')
            ORDER BY campus, role, name
            """
        ).fetchall()
        submitted_rows = conn.execute(
            "SELECT campus, name, type FROM reports WHERE date=?",
            (date,),
        ).fetchall()

    submitted_keys = {(r["campus"], r["name"], r["type"]) for r in submitted_rows}
    by_role = {
        "coach": {"expected": 0, "missing": 0},
        "consult": {"expected": 0, "missing": 0},
        "principal": {"expected": 0, "missing": 0},
    }
    missing_list = []

    for row in expected_rows:
        role = row["role"]
        by_role[role]["expected"] += 1
        key = (row["campus"], row["name"], role)
        if key not in submitted_keys:
            by_role[role]["missing"] += 1
            missing_list.append({
                "campus": row["campus"],
                "name": row["name"],
                "role": role,
                "role_label": ROLE_LABELS.get(role, role),
            })

    total = len(expected_rows)
    missing_count = len(missing_list)

    http.send_json({
        "success": True,
        "date": date,
        "total_expected": total,
        "submitted": total - missing_count,
        "missing": missing_count,
        "missing_rate": round(missing_count / total, 2) if total else 0,
        "by_role": by_role,
        "missing_list": missing_list[:20],
    })
