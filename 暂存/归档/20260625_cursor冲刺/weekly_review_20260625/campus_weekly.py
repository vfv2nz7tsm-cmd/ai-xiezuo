"""校区周复盘数据 API - 7日趋势与排名"""
import json
import os
import sqlite3
from datetime import datetime, timedelta

from route_table import register_route

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DB = os.path.join(SCRIPT_DIR, "data", "reports.sqlite3")
JINGRUI_DB = os.path.join(SCRIPT_DIR, "jingrui.db")
WAN_YUAN = 10000.0


def _connect_reports():
    conn = sqlite3.connect(REPORTS_DB, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_jingrui():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _normalize_campus(campus, aliases):
    campus = (campus or "").strip()
    return (aliases or {}).get(campus, campus)


def _empty_day():
    return {"consume": 0.0, "revenue": 0.0, "new_sign": 0.0, "coach_names": set()}


def _get_7day_dates(end_date):
    end = datetime.strptime(end_date, "%Y-%m-%d")
    return [(end - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]


def _get_campus_daily_data(dates, aliases):
    if not dates:
        return {}
    placeholders = ",".join("?" * len(dates))
    with _connect_reports() as conn:
        rows = conn.execute(
            f"""
            SELECT date, campus, type, name, payload_json
            FROM reports
            WHERE date IN ({placeholders})
            ORDER BY date, campus
            """,
            dates,
        ).fetchall()

    campus_data = {}
    for row in rows:
        date = row["date"]
        campus = _normalize_campus(row["campus"], aliases)
        if not campus or campus == "未分配":
            continue
        role = row["type"]
        payload = json.loads(row["payload_json"] or "{}")

        if campus not in campus_data:
            campus_data[campus] = {d: _empty_day() for d in dates}
        if date not in campus_data[campus]:
            campus_data[campus][date] = _empty_day()

        day_data = campus_data[campus][date]
        if role == "coach":
            day_data["consume"] += float(payload.get("consume_amt") or 0)
            name = (row["name"] or payload.get("name") or "").strip()
            if name:
                day_data["coach_names"].add(name)
        elif role == "consult":
            day_data["new_sign"] += float(payload.get("new_amt") or 0)
        elif role == "principal":
            day_data["revenue"] += float(payload.get("revenue") or 0)

    return campus_data


def _get_campus_targets(month):
    with _connect_jingrui() as conn:
        rows = conn.execute(
            """
            SELECT campus, revenue, renewal
            FROM campus_targets
            WHERE month = ?
            """,
            (month,),
        ).fetchall()
    return {
        row["campus"]: {
            "revenue_target": float(row["revenue"] or 0) * WAN_YUAN,
            "consume_target": float(row["renewal"] or 0) * WAN_YUAN,
        }
        for row in rows
    }


def _month_dates_until(end_date):
    month = end_date[:7]
    month_start = f"{month}-01"
    dates = []
    d = datetime.strptime(month_start, "%Y-%m-%d")
    end_d = datetime.strptime(end_date, "%Y-%m-%d")
    while d <= end_d:
        dates.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)
    return dates


@register_route("GET", "/api/campus/weekly-review", requires_token=False)
def campus_weekly_review(http, params):
    end_date = (params.get("end_date", [""])[0] or "").strip()
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    try:
        datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        http.send_json({"success": False, "error": "end_date 格式须为 YYYY-MM-DD"}, status=400)
        return

    aliases = (getattr(http, "cfg", None) or {}).get("campus_aliases") or {}
    dates = _get_7day_dates(end_date)
    campus_data = _get_campus_daily_data(dates, aliases)
    month_dates = _month_dates_until(end_date)
    month_data = _get_campus_daily_data(month_dates, aliases)
    targets = _get_campus_targets(end_date[:7])

    result = []
    campuses = sorted(set(campus_data.keys()) | set(month_data.keys()) | set(targets.keys()))
    for campus in campuses:
        if campus == "未分配":
            continue
        daily = campus_data.get(campus) or {d: _empty_day() for d in dates}
        trend = {
            "dates": dates,
            "consume": [round((daily.get(d) or _empty_day())["consume"], 2) for d in dates],
            "revenue": [round((daily.get(d) or _empty_day())["revenue"], 2) for d in dates],
            "new_sign": [round((daily.get(d) or _empty_day())["new_sign"], 2) for d in dates],
        }

        week_consume = sum(trend["consume"])
        week_revenue = sum(trend["revenue"])
        week_new_sign = sum(trend["new_sign"])
        coach_names = set()
        for d in dates:
            coach_names |= (daily.get(d) or _empty_day())["coach_names"]
        coach_count = max(len(coach_names), 1)

        month_consume = sum(
            (month_data.get(campus, {}).get(d) or _empty_day())["consume"] for d in month_dates
        )
        month_revenue = sum(
            (month_data.get(campus, {}).get(d) or _empty_day())["revenue"] for d in month_dates
        )

        target = targets.get(campus, {})
        consume_target = float(target.get("consume_target") or 0)
        revenue_target = float(target.get("revenue_target") or 0)
        consume_rate = (month_consume / consume_target * 100) if consume_target > 0 else 0
        revenue_rate = (month_revenue / revenue_target * 100) if revenue_target > 0 else 0

        result.append({
            "campus": campus,
            "trend": trend,
            "week_summary": {
                "consume": round(week_consume, 2),
                "revenue": round(week_revenue, 2),
                "new_sign": round(week_new_sign, 2),
                "efficiency": round(week_consume / coach_count, 2),
                "coach_count": len(coach_names),
            },
            "month_progress": {
                "consume": round(month_consume, 2),
                "consume_target": consume_target,
                "consume_rate": round(consume_rate, 1),
                "revenue": round(month_revenue, 2),
                "revenue_target": revenue_target,
                "revenue_rate": round(revenue_rate, 1),
            },
        })

    result.sort(key=lambda x: x["week_summary"]["efficiency"], reverse=True)
    http.send_json({
        "success": True,
        "end_date": end_date,
        "period": f"{dates[0]} ~ {dates[-1]}",
        "campuses": result,
    })
