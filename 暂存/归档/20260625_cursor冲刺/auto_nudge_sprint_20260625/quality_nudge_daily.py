#!/usr/bin/env python3
"""每日异常催办推送 - 每天上午10:03推送 open 状态异常给责任人"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)

ISSUE_TYPE_LABELS = {
    "missing_report": "缺报",
    "official_revenue_missing": "官方营收缺失",
    "zero_consume_with_lessons": "有课无课消",
    "negative_value": "负数异常",
    "risk_event": "风险事件",
    "principal_zero_revenue": "校长官方营收为零",
    "coach_zero_lessons": "教练上课节数为零",
    "coach_missing_lesson_sessions": "教练缺少课节明细",
    "coach_lesson_sessions_mismatch": "课节明细与上课节数不一致",
    "coach_no_consume_target": "教练未配消课目标",
    "coach_hours_lessons_mismatch": "上课节数与消耗课时不一致",
    "consult_zero_sales_streak": "顾问连续零销售",
}
SEVERITY_LABELS = {"high": "高危", "medium": "中等", "low": "提醒"}
ROLE_LABELS = {"coach": "教练", "consult": "顾问", "principal": "校长"}
MAX_PUSH = 10


def load_config():
    with open(os.path.join(SCRIPT_DIR, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def get_open_issues(limit=MAX_PUSH):
    """获取 open 且首次发现超过1天的非缺报异常（按严重度排序）"""
    conn = sqlite3.connect(os.path.join(SCRIPT_DIR, "data/reports.sqlite3"), timeout=15)
    conn.row_factory = sqlite3.Row
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    rows = conn.execute(
        """
        SELECT issue_key, issue_date, issue_type, severity, campus, name, role,
               message, status, first_seen_at, last_seen_at
        FROM data_quality_issues
        WHERE status = 'open'
          AND issue_type != 'missing_report'
          AND date(COALESCE(first_seen_at, issue_date)) <= ?
        ORDER BY
          CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
          issue_date,
          campus
        LIMIT ?
        """,
        (yesterday, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def enrich_issue(issue):
    item = dict(issue)
    item["issue_type_label"] = ISSUE_TYPE_LABELS.get(item.get("issue_type"), item.get("issue_type"))
    item["severity_label"] = SEVERITY_LABELS.get(item.get("severity"), item.get("severity"))
    item["role_label"] = ROLE_LABELS.get(item.get("role"), item.get("role") or "")
    return item


def main():
    cfg = load_config()
    issues = get_open_issues()

    if not issues:
        print(json.dumps({"success": True, "message": "无待催办异常", "count": 0}, ensure_ascii=False))
        return 0

    from routes.quality_resolve import _owner_suggestion, _send_wecom_nudge

    pushed = 0
    failed = 0
    errors = []

    for raw in issues:
        issue = enrich_issue(raw)
        owner, _ = _owner_suggestion(issue)
        result = _send_wecom_nudge(issue, owner, cfg)
        if result.get("success"):
            pushed += 1
        else:
            failed += 1
            err = result.get("error") or result.get("response")
            errors.append(f"{issue.get('campus')} {issue.get('name')}: {err}")
            print(f"推送失败: {issue.get('campus')} {issue.get('name')} - {err}", file=sys.stderr)

    print(json.dumps({
        "success": failed == 0,
        "total_candidates": len(issues),
        "pushed": pushed,
        "failed": failed,
        "message": f"已推送 {pushed} 条异常催办" if pushed else "推送均未成功",
        "errors": errors[:5],
    }, ensure_ascii=False))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
