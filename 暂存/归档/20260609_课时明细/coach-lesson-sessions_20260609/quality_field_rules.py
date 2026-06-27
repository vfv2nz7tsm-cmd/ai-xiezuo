"""Configurable field-level data quality rules for daily reports."""

from datetime import datetime, timedelta

NON_BUSINESS_DAY_CONFIG = {
    "weekdays": [6],  # Python: Monday=0, Sunday=6
    "dates": [],
}

FIELD_QUALITY_RULES = {
    "principal_zero_revenue": {
        "issue_type": "principal_zero_revenue",
        "role": "principal",
        "severity": "low",
        "field": "revenue",
        "skip_non_business_days": True,
        "message_tpl": "{campus} {name} 校长官方营收为 0",
    },
    "coach_zero_lessons": {
        "issue_type": "coach_zero_lessons",
        "role": "coach",
        "severity": "low",
        "field": "lessons",
        "skip_non_business_days": True,
        "message_tpl": "{campus} {name} 教练上课节数为 0",
    },
    "consult_zero_sales_streak": {
        "issue_type": "consult_zero_sales_streak",
        "role": "consult",
        "severity": "low",
        "sum_fields": ["new_amt", "renew_amt"],
        "streak_days": 3,
        "skip_non_business_days": True,
        "message_tpl": "{campus} {name} 顾问个人新签+续费连续 {streak_days} 个营业日为 0",
    },
}


def is_non_business_day(date_str: str) -> bool:
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    if dt.weekday() in NON_BUSINESS_DAY_CONFIG["weekdays"]:
        return True
    return date_str in NON_BUSINESS_DAY_CONFIG.get("dates", [])


def _sum_fields(report: dict, fields: list) -> float:
    return sum(float(report.get(field) or 0) for field in fields)


def _make_issue(store, date, rule_key, rule, campus, name, role, message, detail=None):
    issue_type = rule["issue_type"]
    return {
        "issue_key": store.issue_key(date, issue_type, campus, name, role),
        "issue_date": date,
        "issue_type": issue_type,
        "severity": rule["severity"],
        "campus": campus,
        "name": name,
        "role": role,
        "message": message,
        "detail": detail or {},
    }


def _collect_business_day_streak(end_date: str, n: int) -> list:
    days = []
    dt = datetime.strptime(end_date, "%Y-%m-%d")
    guard = 0
    while len(days) < n and guard < 45:
        day = dt.strftime("%Y-%m-%d")
        if not is_non_business_day(day):
            days.append(day)
        dt -= timedelta(days=1)
        guard += 1
    days.reverse()
    return days


def _eval_single_day_rules(store, date, reports):
    issues = []
    if is_non_business_day(date):
        return issues

    principal_rule = FIELD_QUALITY_RULES["principal_zero_revenue"]
    coach_rule = FIELD_QUALITY_RULES["coach_zero_lessons"]

    for report in reports:
        role = report.get("type", "")
        campus = report.get("campus", "")
        name = report.get("name", "")

        if role == principal_rule["role"] and float(report.get(principal_rule["field"]) or 0) == 0:
            issues.append(
                _make_issue(
                    store,
                    date,
                    "principal_zero_revenue",
                    principal_rule,
                    campus,
                    name,
                    role,
                    principal_rule["message_tpl"].format(campus=campus, name=name),
                    {
                        "rule_key": "principal_zero_revenue",
                        "revenue": 0,
                    },
                )
            )

        if role == coach_rule["role"] and float(report.get(coach_rule["field"]) or 0) == 0:
            issues.append(
                _make_issue(
                    store,
                    date,
                    "coach_zero_lessons",
                    coach_rule,
                    campus,
                    name,
                    role,
                    coach_rule["message_tpl"].format(campus=campus, name=name),
                    {
                        "rule_key": "coach_zero_lessons",
                        "lessons": 0,
                    },
                )
            )

    return issues


def _eval_consult_streak_rules(store, date, reports):
    issues = []
    if is_non_business_day(date):
        return issues

    rule = FIELD_QUALITY_RULES["consult_zero_sales_streak"]
    streak_days = rule["streak_days"]
    streak_dates = _collect_business_day_streak(date, streak_days)
    if len(streak_dates) < streak_days:
        return issues

    consult_keys = {
        (report.get("campus"), report.get("name"))
        for report in reports
        if report.get("type") == rule["role"]
    }

    for campus, name in consult_keys:
        checked = []
        all_zero = True
        for day in streak_dates:
            day_reports = store.list_reports(day)
            report = next(
                (
                    item
                    for item in day_reports
                    if item.get("type") == rule["role"]
                    and item.get("campus") == campus
                    and item.get("name") == name
                ),
                None,
            )
            if not report:
                all_zero = False
                break
            new_amt = float(report.get("new_amt") or 0)
            renew_amt = float(report.get("renew_amt") or 0)
            total = _sum_fields(report, rule["sum_fields"])
            checked.append(
                {
                    "date": day,
                    "new_amt": new_amt,
                    "renew_amt": renew_amt,
                    "sum": total,
                }
            )
            if total != 0:
                all_zero = False
                break

        if all_zero:
            issues.append(
                _make_issue(
                    store,
                    date,
                    "consult_zero_sales_streak",
                    rule,
                    campus,
                    name,
                    rule["role"],
                    rule["message_tpl"].format(
                        campus=campus,
                        name=name,
                        streak_days=streak_days,
                    ),
                    {
                        "rule_key": "consult_zero_sales_streak",
                        "checked_dates": streak_dates,
                        "checked": checked,
                        "sum": 0,
                    },
                )
            )

    return issues


LESSON_SESSIONS_REQUIRED_FROM = "2026-06-01"


def _eval_lesson_session_rules(store, date: str, reports: list) -> list:
    issues = []
    if date < LESSON_SESSIONS_REQUIRED_FROM or is_non_business_day(date):
        return issues

    for report in reports:
        if report.get("type") != "coach":
            continue
        lessons = int(float(report.get("lessons") or 0))
        if lessons <= 0:
            continue

        campus = report.get("campus", "")
        name = report.get("name", "")
        sessions = report.get("lesson_sessions") or []
        if not isinstance(sessions, list):
            sessions = []

        if not sessions:
            issues.append(
                _make_issue(
                    store,
                    date,
                    "coach_missing_lesson_sessions",
                    {
                        "issue_type": "coach_missing_lesson_sessions",
                        "severity": "medium",
                    },
                    campus,
                    name,
                    "coach",
                    f"{campus} {name} 教练有上课({lessons}节)但缺少课节明细 lesson_sessions",
                    {
                        "rule_key": "coach_missing_lesson_sessions",
                        "lessons": lessons,
                    },
                )
            )
            continue

        if len(sessions) != lessons:
            issues.append(
                _make_issue(
                    store,
                    date,
                    "coach_lesson_sessions_mismatch",
                    {
                        "issue_type": "coach_lesson_sessions_mismatch",
                        "severity": "low",
                    },
                    campus,
                    name,
                    "coach",
                    f"{campus} {name} 课节明细数({len(sessions)})与上课节数({lessons})不一致",
                    {
                        "rule_key": "coach_lesson_sessions_mismatch",
                        "lessons": lessons,
                        "lesson_sessions_count": len(sessions),
                    },
                )
            )

    return issues


def evaluate_field_quality_rules(store, date: str, reports: list) -> list:
    issues = []
    issues.extend(_eval_single_day_rules(store, date, reports))
    issues.extend(_eval_consult_streak_rules(store, date, reports))
    issues.extend(_eval_lesson_session_rules(store, date, reports))
    return issues
