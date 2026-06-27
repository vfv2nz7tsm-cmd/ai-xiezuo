"""Shared salary-blocking data quality issue query."""
import sqlite3

REPORTS_DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
SALARY_BLOCKING_SEVERITIES = ("high", "medium")


def get_salary_blocking_issues(month: str, org_id: str = "") -> list:
    """Return open high/medium data-quality issues for a month.

    org_id is the current schema's equivalent organization scope: campus.
    """
    month = (month or "").strip()
    if not month:
        return []
    where = [
        "status='open'",
        "issue_date LIKE ?",
        "severity IN ('high','medium')",
    ]
    args = [month + "-%"]
    org_id = (org_id or "").strip()
    if org_id:
        where.append("campus=?")
        args.append(org_id)
    where_sql = " AND ".join(where)
    conn = sqlite3.connect(REPORTS_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        f"""
        SELECT id, issue_key, issue_date, issue_type, severity, campus, name, role,
               message, status, first_seen_at, last_seen_at, resolved_at,
               resolution_note, resolved_by
        FROM data_quality_issues
        WHERE {where_sql}
        ORDER BY
          CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
          issue_date DESC, campus, role, name
        """,
        args,
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
