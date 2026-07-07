"""小麦经营中台 · 日常运营辅助 API（只读，不写小麦/日报）。"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from route_table import register_route

PAID = "PAID"
INCOME = "INCOME"
EXPENSE = "EXPENSE"

SIGNUP_TYPES = {"SIGN_UP"}
REFUND_TYPES = {"REFUND_COURSE"}
TRANSFER_TYPES = {
    "TRANSFER_COURSE",
    "CROSS_STUDENT_TRANSFER_IN",
    "CROSS_STUDENT_TRANSFER_OUT",
}


def _param(params: dict, key: str, default: str = "") -> str:
    vals = params.get(key) or []
    return (vals[0] if vals else default).strip()


def _rows(cursor) -> List[dict]:
    cols = [c[0] for c in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def _num(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _parse_json(raw: Any) -> dict:
    try:
        return json.loads(raw or "{}")
    except Exception:
        return {}


def _sale_name(raw_json: Any) -> str:
    raw = _parse_json(raw_json)
    return str(raw.get("saleName") or raw.get("operator") or "").strip()


def _course_name(raw_json: Any) -> str:
    raw = _parse_json(raw_json)
    return str(raw.get("courseName") or "").strip()


def _default_date(params: dict) -> str:
    date_text = _param(params, "date")
    if date_text:
        return date_text
    return (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")


def _date_range_from_params(params: dict) -> tuple[str, str, str]:
    """返回 (daily_date, start_date, end_date)。mode=mtd 时用于经营结果累计。"""
    daily_date = _default_date(params)
    end_date = _param(params, "end_date") or daily_date
    start_date = _param(params, "start_date")
    mode = (_param(params, "mode") or "daily").lower()
    if mode == "mtd" and not start_date:
        start_date = f"{end_date[:7]}-01"
    if not start_date:
        start_date = end_date
    return daily_date, start_date, end_date


def _date_iter(start_date: str, end_date: str):
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    cur = start
    while cur <= end:
        yield cur.strftime("%Y-%m-%d")
        cur += timedelta(days=1)


def _trade_bucket(business_type: str) -> str:
    bt = (business_type or "").upper()
    if bt in SIGNUP_TYPES:
        return "signup"
    if bt in REFUND_TYPES:
        return "refund"
    if bt in TRANSFER_TYPES:
        return "transfer"
    return "other"


def _fetch_trades_for_range(conn, start_date: str, end_date: str, campus: str = "") -> List[dict]:
    sql = """
        SELECT campus, business_type, business_state, payment_type,
               paid_amount, student_id, student_name, raw_json, voucher_id
        FROM xiaomai_trades
        WHERE create_date >= ? AND create_date <= ? AND business_state = ?
    """
    args: list = [start_date, end_date, PAID]
    if campus:
        sql += " AND campus = ?"
        args.append(campus)
    return _rows(conn.execute(sql, args))


def _summarize_trades(trades: List[dict]) -> dict:
    buckets = {
        "signup": {"count": 0, "amount": 0.0},
        "refund": {"count": 0, "amount": 0.0},
        "transfer": {"count": 0, "amount": 0.0},
        "other": {"count": 0, "amount": 0.0},
    }
    by_campus: Dict[str, dict] = {}
    consultant: Dict[str, dict] = {}

    for row in trades:
        campus = row.get("campus") or "未分配"
        bucket = _trade_bucket(row.get("business_type") or "")
        amt = _num(row.get("paid_amount"))
        if row.get("payment_type") == EXPENSE and bucket in {"refund", "transfer"}:
            pass
        elif row.get("payment_type") == INCOME and bucket == "signup":
            pass
        elif bucket == "other":
            if row.get("payment_type") == INCOME:
                bucket = "signup"  # 部分续费也走 SIGN_UP
            elif row.get("payment_type") == EXPENSE:
                bucket = "refund"

        item = buckets[bucket]
        item["count"] += 1
        item["amount"] += amt

        c_item = by_campus.setdefault(
            campus,
            {
                "campus": campus,
                "signup_count": 0,
                "signup_amount": 0.0,
                "refund_count": 0,
                "refund_amount": 0.0,
                "transfer_count": 0,
                "transfer_amount": 0.0,
            },
        )
        if bucket == "signup":
            c_item["signup_count"] += 1
            c_item["signup_amount"] += amt
        elif bucket == "refund":
            c_item["refund_count"] += 1
            c_item["refund_amount"] += amt
        elif bucket == "transfer":
            c_item["transfer_count"] += 1
            c_item["transfer_amount"] += amt

        sale = _sale_name(row.get("raw_json"))
        if sale and bucket == "signup":
            cons = consultant.setdefault(
                sale,
                {"name": sale, "signup_count": 0, "signup_amount": 0.0, "refund_count": 0, "refund_amount": 0.0},
            )
            cons["signup_count"] += 1
            cons["signup_amount"] += amt
        if sale and bucket == "refund":
            cons = consultant.setdefault(
                sale,
                {"name": sale, "signup_count": 0, "signup_amount": 0.0, "refund_count": 0, "refund_amount": 0.0},
            )
            cons["refund_count"] += 1
            cons["refund_amount"] += amt

    consultant_rank = sorted(
        consultant.values(),
        key=lambda x: (x["signup_amount"], x["signup_count"]),
        reverse=True,
    )
    return {
        "signup": buckets["signup"],
        "refund": buckets["refund"],
        "transfer": buckets["transfer"],
        "net_amount": round(
            buckets["signup"]["amount"] - buckets["refund"]["amount"], 2
        ),
        "by_campus": sorted(by_campus.values(), key=lambda x: x["campus"]),
        "consultant_rank": consultant_rank[:30],
        "trade_details": [
            {
                "campus": r.get("campus"),
                "student_name": r.get("student_name"),
                "business_type": r.get("business_type"),
                "payment_type": r.get("payment_type"),
                "amount": round(_num(r.get("paid_amount")), 2),
                "sale_name": _sale_name(r.get("raw_json")),
                "course_name": _course_name(r.get("raw_json")),
            }
            for r in trades
            if _trade_bucket(r.get("business_type") or "") in {"signup", "refund", "transfer"}
        ][:80],
    }


def _consult_report_totals(http, start_date: str, end_date: str) -> dict:
    totals = {
        "new_num": 0,
        "new_amt": 0.0,
        "renew_num": 0,
        "renew_amt": 0.0,
        "by_campus": {},
        "by_consultant": {},
    }
    for date_text in _date_iter(start_date, end_date):
        reports = http.store.list_reports(date_text)
        for r in reports:
            if r.get("type") != "consult":
                continue
            campus = r.get("campus") or "未分配"
            name = r.get("name") or "未命名"
            new_num = int(r.get("new_num") or 0)
            new_amt = _num(r.get("new_amt"))
            renew_num = int(r.get("renew_num") or 0)
            renew_amt = _num(r.get("renew_amt"))
            totals["new_num"] += new_num
            totals["new_amt"] += new_amt
            totals["renew_num"] += renew_num
            totals["renew_amt"] += renew_amt
            c = totals["by_campus"].setdefault(
                campus, {"campus": campus, "new_num": 0, "new_amt": 0.0, "renew_num": 0, "renew_amt": 0.0}
            )
            c["new_num"] += new_num
            c["new_amt"] += new_amt
            c["renew_num"] += renew_num
            c["renew_amt"] += renew_amt
            cons = totals["by_consultant"].setdefault(
                name, {"name": name, "campus": campus, "new_num": 0, "new_amt": 0.0}
            )
            cons["new_num"] += new_num
            cons["new_amt"] += new_amt
    totals["by_campus"] = sorted(totals["by_campus"].values(), key=lambda x: x["campus"])
    totals["by_consultant"] = sorted(
        totals["by_consultant"].values(), key=lambda x: x["new_amt"], reverse=True
    )
    return totals


def _signup_reconcile(trade_brief: dict, consult_totals: dict) -> dict:
    xm_count = int(trade_brief["signup"]["count"])
    dr_count = int(consult_totals["new_num"])
    by_campus = []
    campus_map = {c["campus"]: c for c in trade_brief.get("by_campus") or []}
    for c in consult_totals.get("by_campus") or []:
        campus = c["campus"]
        xm = campus_map.get(campus, {})
        xm_c = int(xm.get("signup_count") or 0)
        dr_c = int(c.get("new_num") or 0)
        by_campus.append(
            {
                "campus": campus,
                "daily_new_num": dr_c,
                "xiaomai_signup_count": xm_c,
                "diff": dr_c - xm_c,
                "daily_new_amt": round(_num(c.get("new_amt")), 2),
                "xiaomai_signup_amount": round(_num(xm.get("signup_amount")), 2),
            }
        )
    for campus, xm in campus_map.items():
        if any(x["campus"] == campus for x in by_campus):
            continue
        by_campus.append(
            {
                "campus": campus,
                "daily_new_num": 0,
                "xiaomai_signup_count": int(xm.get("signup_count") or 0),
                "diff": 0 - int(xm.get("signup_count") or 0),
                "daily_new_amt": 0.0,
                "xiaomai_signup_amount": round(_num(xm.get("signup_amount")), 2),
            }
        )
    return {
        "daily_new_num": dr_count,
        "xiaomai_signup_count": xm_count,
        "diff": dr_count - xm_count,
        "daily_new_amt": round(consult_totals["new_amt"], 2),
        "xiaomai_signup_amount": round(trade_brief["signup"]["amount"], 2),
        "status": "ok" if dr_count == xm_count else ("warn" if abs(dr_count - xm_count) <= 2 else "fail"),
        "by_campus": sorted(by_campus, key=lambda x: abs(x["diff"]), reverse=True),
    }


def _attendance_stats(conn, date_text: str, campus: str = "") -> dict:
    sql = """
        SELECT campus, class_state, COUNT(*) AS cnt,
               COUNT(DISTINCT student_id) AS students
        FROM xiaomai_roll_calls
        WHERE record_date = ?
    """
    args: list = [date_text]
    if campus:
        sql += " AND campus = ?"
        args.append(campus)
    sql += " GROUP BY campus, class_state"
    rows = _rows(conn.execute(sql, args))

    totals = {"attend": 0, "absence": 0, "leave": 0, "late": 0, "other": 0, "records": 0}
    by_campus: Dict[str, dict] = {}
    for row in rows:
        state = (row.get("class_state") or "").upper()
        cnt = int(row.get("cnt") or 0)
        totals["records"] += cnt
        key = "other"
        if state == "ATTEND":
            key = "attend"
        elif state == "ABSENCE":
            key = "absence"
        elif state == "LEAVE":
            key = "leave"
        elif state == "LATE":
            key = "late"
        totals[key] += cnt
        c = by_campus.setdefault(
            row.get("campus") or "未分配",
            {"campus": row.get("campus"), "attend": 0, "absence": 0, "leave": 0, "late": 0, "records": 0},
        )
        c[key] += cnt
        c["records"] += cnt

    absent_students_sql = """
        SELECT campus, student_id, student_name, class_name, class_state
        FROM xiaomai_roll_calls
        WHERE record_date = ? AND class_state IN ('ABSENCE', 'LEAVE')
    """
    absent_args: list = [date_text]
    if campus:
        absent_students_sql += " AND campus = ?"
        absent_args.append(campus)
    absent_students_sql += " ORDER BY campus, student_name LIMIT 120"
    absent_rows = _rows(conn.execute(absent_students_sql, absent_args))

    # 连续缺勤：近5天 ABSENCE 天数 >= 2
    streak_sql = """
        SELECT campus, student_id, student_name,
               COUNT(DISTINCT record_date) AS absence_days,
               MAX(record_date) AS last_absence
        FROM xiaomai_roll_calls
        WHERE record_date >= ? AND record_date <= ? AND class_state = 'ABSENCE'
    """
    start = (datetime.strptime(date_text, "%Y-%m-%d") - timedelta(days=4)).strftime("%Y-%m-%d")
    streak_args: list = [start, date_text]
    if campus:
        streak_sql += " AND campus = ?"
        streak_args.append(campus)
    streak_sql += " GROUP BY campus, student_id, student_name HAVING absence_days >= 2 ORDER BY absence_days DESC LIMIT 60"
    streak_rows = _rows(conn.execute(streak_sql, streak_args))

    attend_rate = 0.0
    denom = totals["attend"] + totals["absence"] + totals["leave"]
    if denom:
        attend_rate = round(totals["attend"] / denom * 100, 1)

    return {
        "totals": totals,
        "attend_rate": attend_rate,
        "by_campus": sorted(by_campus.values(), key=lambda x: x.get("campus") or ""),
        "absent_today": absent_rows,
        "absence_streak": streak_rows,
    }


def _coach_stats(conn, date_text: str, days: int = 7, campus: str = "") -> dict:
    start = (datetime.strptime(date_text, "%Y-%m-%d") - timedelta(days=max(days - 1, 0))).strftime("%Y-%m-%d")
    sql = """
        SELECT campus, teacher_names, record_date,
               COUNT(*) AS sessions,
               SUM(CASE WHEN class_state='ATTEND' THEN checked_class_hour ELSE 0 END) AS hours,
               SUM(CASE WHEN class_state='ATTEND' THEN checked_cost ELSE 0 END) AS cost
        FROM xiaomai_roll_calls
        WHERE record_date >= ? AND record_date <= ?
          AND class_state = 'ATTEND' AND teacher_names != ''
    """
    args: list = [start, date_text]
    if campus:
        sql += " AND campus = ?"
        args.append(campus)
    sql += " GROUP BY campus, teacher_names, record_date"
    rows = _rows(conn.execute(sql, args))

    by_teacher: Dict[str, dict] = {}
    for row in rows:
        teachers = [t.strip() for t in (row.get("teacher_names") or "").split(",") if t.strip()]
        for teacher in teachers:
            key = f"{row.get('campus')}|{teacher}"
            item = by_teacher.setdefault(
                key,
                {
                    "teacher": teacher,
                    "campus": row.get("campus"),
                    "sessions": 0,
                    "hours": 0.0,
                    "cost": 0.0,
                    "active_days": set(),
                },
            )
            item["sessions"] += int(row.get("sessions") or 0)
            item["hours"] += _num(row.get("hours"))
            item["cost"] += _num(row.get("cost"))
            item["active_days"].add(row.get("record_date"))

    teachers = []
    for item in by_teacher.values():
        teachers.append(
            {
                "teacher": item["teacher"],
                "campus": item["campus"],
                "sessions": item["sessions"],
                "hours": round(item["hours"], 1),
                "cost": round(item["cost"], 2),
                "active_days": len(item["active_days"]),
            }
        )
    teachers.sort(key=lambda x: (x["sessions"], x["hours"]), reverse=True)

    day_sql = """
        SELECT record_date,
               COUNT(DISTINCT teacher_names) AS teachers,
               COUNT(*) AS sessions,
               SUM(checked_class_hour) AS hours
        FROM xiaomai_roll_calls
        WHERE record_date >= ? AND record_date <= ? AND class_state='ATTEND'
    """
    day_args: list = [start, date_text]
    if campus:
        day_sql += " AND campus = ?"
        day_args.append(campus)
    day_sql += " GROUP BY record_date ORDER BY record_date"
    by_day = _rows(conn.execute(day_sql, day_args))

    return {
        "window": {"start": start, "end": date_text, "days": days},
        "by_teacher": teachers[:50],
        "by_day": by_day,
    }


def _leads_pool(conn, days: int = 7, campus: str = "") -> dict:
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    where = ["student_type = 'POTENTIAL'"]
    args: list = []
    if campus:
        where.append("campus = ?")
        args.append(campus)
    potential_rows = _rows(
        conn.execute(
            f"""
            SELECT campus, COUNT(*) AS c
            FROM xiaomai_students
            WHERE {' AND '.join(where)}
            GROUP BY campus
            """,
            args,
        )
    )
    recent = []
    all_students = _rows(
        conn.execute(
            f"""
            SELECT student_id, campus, student_name, student_type, phone, class_names, raw_json
            FROM xiaomai_students
            {('WHERE campus = ?' if campus else '')}
            ORDER BY campus, student_name
            LIMIT 5000
            """,
            ([campus] if campus else []),
        )
    )

    def ms_to_date(value: Any) -> str:
        try:
            return datetime.fromtimestamp(int(value) / 1000).strftime("%Y-%m-%d")
        except Exception:
            return ""

    new_entries = []
    for row in all_students:
        raw = _parse_json(row.get("raw_json"))
        created = ms_to_date(raw.get("createTime"))
        if created and created >= cutoff:
            new_entries.append(
                {
                    "student_id": row.get("student_id"),
                    "campus": row.get("campus"),
                    "student_name": row.get("student_name"),
                    "student_type": row.get("student_type"),
                    "phone": row.get("phone"),
                    "class_names": row.get("class_names"),
                    "created_date": created,
                }
            )
        if row.get("student_type") == "POTENTIAL" and len(recent) < 80:
            recent.append(
                {
                    "student_id": row.get("student_id"),
                    "campus": row.get("campus"),
                    "student_name": row.get("student_name"),
                    "phone": row.get("phone"),
                    "class_names": row.get("class_names"),
                    "created_date": created,
                }
            )

    return {
        "potential_total": sum(int(r.get("c") or 0) for r in potential_rows),
        "by_campus_potential": potential_rows,
        "new_entries_7d": sorted(new_entries, key=lambda x: x.get("created_date") or "", reverse=True)[:60],
        "potential_recent": recent[:60],
    }


def _class_health(conn, campus: str = "") -> dict:
    sql = """
        SELECT class_id, campus, class_name, state, student_num, course_names
        FROM xiaomai_classes
    """
    args: list = []
    if campus:
        sql += " WHERE campus = ?"
        args.append(campus)
    sql += " ORDER BY campus, student_num DESC"
    rows = _rows(conn.execute(sql, args))

    classes = []
    alerts = []
    for row in rows:
        num = int(float(row.get("student_num") or 0))
        state = (row.get("state") or "").upper()
        alert = ""
        if state not in {"", "ON", "NORMAL", "OPEN"} and state:
            alert = "停课/异常班"
        elif num == 0:
            alert = "空班"
        elif num <= 3:
            alert = "低满班"
        item = {
            "class_id": row.get("class_id"),
            "campus": row.get("campus"),
            "class_name": row.get("class_name"),
            "course_names": row.get("course_names"),
            "student_num": num,
            "state": row.get("state"),
            "alert": alert,
        }
        classes.append(item)
        if alert:
            alerts.append(item)

    return {
        "total_classes": len(classes),
        "alert_count": len(alerts),
        "classes": classes[:120],
        "alerts": sorted(alerts, key=lambda x: (x.get("alert") != "空班", x.get("student_num") or 0))[:40],
    }


def _hour_account_inventory(conn, campus: str = "") -> dict:
    """小麦学生课时账户官方余额。缺表时返回 unavailable，不影响旧估算口径。"""
    where = "WHERE state='NORMAL' AND course_fee_type='CLASS_HOUR'"
    args: list = []
    if campus:
        where += " AND campus=?"
        args.append(campus)

    try:
        totals = conn.execute(
            f"""
            SELECT COUNT(*) AS account_count,
                   COUNT(DISTINCT student_id) AS student_count,
                   SUM(purchase_lessons + gift_lessons) AS total_lessons,
                   SUM(finish_purchase_lessons + finish_gift_lessons) AS consumed_lessons,
                   SUM(left_purchase_valid_lessons + left_gift_valid_lessons) AS remaining_lessons,
                   SUM(total_cost) AS total_amount,
                   SUM(finish_cost) AS consumed_amount,
                   SUM(left_cost) AS remaining_amount,
                   MAX(updated_at) AS updated_at
            FROM xiaomai_hour_accounts
            {where}
            """,
            args,
        ).fetchone()
    except Exception:
        return {"available": False, "basis": "学生课时账户未同步"}

    by_campus = _rows(
        conn.execute(
            f"""
            SELECT campus,
                   COUNT(*) AS account_count,
                   COUNT(DISTINCT student_id) AS student_count,
                   SUM(purchase_lessons + gift_lessons) AS total_lessons,
                   SUM(finish_purchase_lessons + finish_gift_lessons) AS consumed_lessons,
                   SUM(left_purchase_valid_lessons + left_gift_valid_lessons) AS remaining_lessons,
                   SUM(total_cost) AS total_amount,
                   SUM(finish_cost) AS consumed_amount,
                   SUM(left_cost) AS remaining_amount,
                   MAX(updated_at) AS updated_at
            FROM xiaomai_hour_accounts
            {where}
            GROUP BY campus
            ORDER BY remaining_lessons DESC
            """,
            args,
        )
    )

    low_balance = _rows(
        conn.execute(
            f"""
            SELECT campus, student_id, student_name, course_name, course_fee_type, state,
                   (left_purchase_valid_lessons + left_gift_valid_lessons) AS remaining_lessons,
                   left_cost AS remaining_amount,
                   updated_at
            FROM xiaomai_hour_accounts
            {where}
              AND (left_purchase_valid_lessons + left_gift_valid_lessons) > 0
              AND (left_purchase_valid_lessons + left_gift_valid_lessons) <= 3
            ORDER BY remaining_lessons ASC, remaining_amount ASC
            LIMIT 80
            """,
            args,
        )
    )

    total_dict = dict(totals) if totals else {}
    for key in [
        "total_lessons",
        "consumed_lessons",
        "remaining_lessons",
        "total_amount",
        "consumed_amount",
        "remaining_amount",
    ]:
        total_dict[key] = round(_num(total_dict.get(key)), 2)
        for row in by_campus:
            row[key] = round(_num(row.get(key)), 2)
    for key in ["account_count", "student_count"]:
        total_dict[key] = int(total_dict.get(key) or 0)
        for row in by_campus:
            row[key] = int(row.get(key) or 0)
    for row in low_balance:
        row["remaining_lessons"] = round(_num(row.get("remaining_lessons")), 1)
        row["remaining_amount"] = round(_num(row.get("remaining_amount")), 2)

    return {
        "available": True,
        "basis": "小麦学生课时账户官方口径（open.listStudentClassHourInfo）",
        "totals": total_dict,
        "by_campus": by_campus,
        "low_balance": low_balance,
        "updated_at": total_dict.get("updated_at"),
    }


def _renewal_alerts(http, conn, campus: str = "") -> dict:
    official_inventory = _hour_account_inventory(conn, campus)
    low_balance = official_inventory.get("low_balance") or []
    source = "official" if official_inventory.get("available") else "estimate"
    if not low_balance and not official_inventory.get("available"):
        inv = {}
        try:
            inv = http.store.xiaomai_inventory_snapshot()
        except Exception:
            inv = {}
        for row in inv.get("rows") or []:
            remain = _num(row.get("remaining_lessons"))
            if remain <= 0:
                continue
            if remain > 3:
                continue
            if campus and row.get("campus") != campus:
                continue
            low_balance.append(
                {
                    "campus": row.get("campus"),
                    "student_name": row.get("student_name"),
                    "business_no": row.get("business_no"),
                    "remaining_lessons": round(remain, 1),
                    "remaining_amount": round(_num(row.get("remaining_amount")), 2),
                    "status": row.get("status"),
                    "course_name": "",
                }
            )
        low_balance.sort(key=lambda x: x.get("remaining_lessons") or 0)

    # 近4周未上课但在读
    end_row = conn.execute(
        "SELECT MAX(record_date) AS d FROM xiaomai_roll_calls WHERE class_state='ATTEND'"
    ).fetchone()
    end_date = (end_row["d"] if end_row else None) or datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=27)).strftime("%Y-%m-%d")
    inactive_sql = """
        SELECT s.campus, s.student_id, s.student_name, s.phone, s.class_names,
               COALESCE(r.attend_days, 0) AS attend_days
        FROM xiaomai_students s
        LEFT JOIN (
            SELECT student_id, COUNT(DISTINCT record_date) AS attend_days
            FROM xiaomai_roll_calls
            WHERE class_state='ATTEND' AND record_date >= ? AND record_date <= ?
            GROUP BY student_id
        ) r ON r.student_id = s.student_id
        WHERE s.student_type = 'NORMAL' AND COALESCE(r.attend_days, 0) = 0
    """
    inactive_args: list = [start_date, end_date]
    if campus:
        inactive_sql += " AND s.campus = ?"
        inactive_args.append(campus)
    inactive_sql += " ORDER BY s.campus, s.student_name LIMIT 80"
    inactive_rows = _rows(conn.execute(inactive_sql, inactive_args))

    return {
        "low_balance": low_balance[:50],
        "inactive_with_enrollment": inactive_rows,
        "official_inventory": official_inventory,
        "source": source,
        "window": {"start": start_date, "end": end_date},
        "note": "低余额优先使用小麦学生课时账户官方口径；未上课指近4周无 ATTEND 记录",
    }


def _build_followups(
    date_text: str,
    trade_brief: dict,
    signup_reconcile: dict,
    attendance: dict,
    renewal: dict,
) -> List[dict]:
    items: List[dict] = []
    if signup_reconcile.get("status") != "ok":
        items.append(
            {
                "priority": "high",
                "type": "新签核对",
                "campus": "全公司",
                "message": (
                    f"顾问日报新签 {signup_reconcile.get('daily_new_num')} 人，"
                    f"小麦 SIGN_UP {signup_reconcile.get('xiaomai_signup_count')} 笔，"
                    f"差 {signup_reconcile.get('diff')}"
                ),
            }
        )
    for c in signup_reconcile.get("by_campus") or []:
        if abs(int(c.get("diff") or 0)) >= 2:
            items.append(
                {
                    "priority": "medium",
                    "type": "校区新签差异",
                    "campus": c.get("campus"),
                    "message": f"{c.get('campus')} 日报新签 {c.get('daily_new_num')} vs 小麦 {c.get('xiaomai_signup_count')}",
                }
            )
    if int(trade_brief.get("refund", {}).get("count") or 0) > 0:
        items.append(
            {
                "priority": "high",
                "type": "退费",
                "campus": "全公司",
                "message": (
                    f"当日退费 {trade_brief['refund']['count']} 笔 "
                    f"¥{trade_brief['refund']['amount']:.0f}，需跟进原因"
                ),
            }
        )
    for row in trade_brief.get("trade_details") or []:
        if _trade_bucket(row.get("business_type") or "") == "refund":
            items.append(
                {
                    "priority": "high",
                    "type": "退费明细",
                    "campus": row.get("campus"),
                    "message": f"{row.get('student_name')} 退费 ¥{row.get('amount')}（{row.get('sale_name') or '未知顾问'}）",
                }
            )
    for row in attendance.get("absence_streak") or []:
        items.append(
            {
                "priority": "medium",
                "type": "连续缺勤",
                "campus": row.get("campus"),
                "message": (
                    f"{row.get('student_name')} 近5天缺勤 {row.get('absence_days')} 次"
                    f"（最近 {row.get('last_absence')}）"
                ),
            }
        )
    for row in renewal.get("low_balance") or []:
        prefix = "官方剩余" if renewal.get("source") == "official" else "估算剩余"
        items.append(
            {
                "priority": "medium",
                "type": "续费提醒",
                "campus": row.get("campus"),
                "message": (
                    f"{row.get('student_name')} {prefix} {row.get('remaining_lessons')} 节"
                    f"（约 ¥{row.get('remaining_amount')}）"
                ),
            }
        )
    for row in (renewal.get("inactive_with_enrollment") or [])[:15]:
        items.append(
            {
                "priority": "low",
                "type": "沉睡学员",
                "campus": row.get("campus"),
                "message": f"{row.get('student_name')} 在读但近4周未上课",
            }
        )
    order = {"high": 0, "medium": 1, "low": 2}
    items.sort(key=lambda x: order.get(x.get("priority"), 9))
    return items[:60]


def _ops_payload(
    http,
    date_text: str,
    campus: str = "",
    coach_days: int = 7,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict:
    start_date = start_date or date_text
    end_date = end_date or date_text
    with http.store.connect() as conn:
        trades = _fetch_trades_for_range(conn, start_date, end_date, campus)
        trade_brief = _summarize_trades(trades)
        consult_totals = _consult_report_totals(http, start_date, end_date)
        signup_reconcile = _signup_reconcile(trade_brief, consult_totals)
        attendance = _attendance_stats(conn, date_text, campus)
        coaches = _coach_stats(conn, date_text, coach_days, campus)
        leads = _leads_pool(conn, 7, campus)
        class_health = _class_health(conn, campus)
        renewal = _renewal_alerts(http, conn, campus)
        followups = _build_followups(
            date_text, trade_brief, signup_reconcile, attendance, renewal
        )

        inst_reports = []
        month_text = date_text[:7]
        try:
            inst_reports = _rows(
                conn.execute(
                    """
                    SELECT campus, report_month, student_count, total_cost, total_revenue, attendance_rate
                    FROM xiaomai_inst_reports
                    WHERE report_month = ?
                    ORDER BY campus
                    """,
                    (month_text,),
                )
            )
        except Exception:
            inst_reports = []

    return {
        "success": True,
        "date": date_text,
        "start_date": start_date,
        "end_date": end_date,
        "period_label": "本月累计" if start_date != end_date and start_date.endswith("-01") else ("区间累计" if start_date != end_date else "单日"),
        "campus_filter": campus,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "brief": trade_brief,
        "consult_totals": consult_totals,
        "signup_reconcile": signup_reconcile,
        "attendance": attendance,
        "coaches": coaches,
        "leads": leads,
        "class_health": class_health,
        "renewal": renewal,
        "followups": followups,
        "inst_reports": inst_reports,
        "note": "运营辅助口径：小麦只读同步 + 日报核对，不改变薪酬与填报真值。",
    }


@register_route("GET", "/api/xiaomai/ops")
def xiaomai_ops(http, params):
    """统一运营视图：昨日快报、新签核对、出勤、教练、潜客、班级、续费、跟进清单。"""
    date_text, start_date, end_date = _date_range_from_params(params)
    campus = _param(params, "campus")
    coach_days = int(_param(params, "coach_days", "7") or "7")
    http.send_json(_ops_payload(http, date_text, campus, coach_days, start_date, end_date))


@register_route("GET", "/api/xiaomai/ops/brief")
def xiaomai_ops_brief(http, params):
    date_text, start_date, end_date = _date_range_from_params(params)
    payload = _ops_payload(http, date_text, _param(params, "campus"), start_date=start_date, end_date=end_date)
    http.send_json(
        {
            "success": True,
            "date": payload["date"],
            "start_date": payload["start_date"],
            "end_date": payload["end_date"],
            "period_label": payload["period_label"],
            "brief": payload["brief"],
            "consult_totals": payload["consult_totals"],
            "signup_reconcile": payload["signup_reconcile"],
        }
    )


@register_route("GET", "/api/xiaomai/ops/followups")
def xiaomai_ops_followups(http, params):
    date_text, start_date, end_date = _date_range_from_params(params)
    payload = _ops_payload(http, date_text, _param(params, "campus"), start_date=start_date, end_date=end_date)
    http.send_json(
        {
            "success": True,
            "date": payload["date"],
            "followups": payload["followups"],
        }
    )
