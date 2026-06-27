"""Operations alert engine: evaluate rules and push WeCom markdown."""
from __future__ import annotations

import calendar
import json
import os
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DB = os.path.join(SCRIPT_DIR, "data", "reports.sqlite3")
JINGRUI_DB = os.path.join(SCRIPT_DIR, "jingrui.db")
CONFIG_PATH = os.path.join(SCRIPT_DIR, "config.json")

ROLE_LABELS = {"principal": "校长", "consult": "顾问", "coach": "教练"}

DEFAULT_CONFIG = {
    "enabled": True,
    "deadline": "22:00",
    "missing_threshold_count": 5,
    "missing_threshold_pct": 20,
    "target_gap_days_remaining": 5,
    "target_gap_rate_pct": 70,
    "zero_new_streak_days": 3,
}

WAN_YUAN = 10000.0


def load_app_config(path=None):
    path = path or CONFIG_PATH
    cfg = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    alerts_cfg = dict(DEFAULT_CONFIG)
    alerts_cfg.update(cfg.get("ops_alerts") or {})
    cfg["ops_alerts"] = alerts_cfg
    return cfg


def _connect_reports():
    conn = sqlite3.connect(REPORTS_DB, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_jingrui():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_alert_log_table(conn=None):
    own = conn is None
    conn = conn or _connect_reports()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ops_alert_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          alert_key TEXT NOT NULL,
          alert_type TEXT NOT NULL,
          alert_date TEXT NOT NULL,
          message TEXT,
          pushed_at TEXT DEFAULT (datetime('now','localtime')),
          UNIQUE(alert_key, alert_date)
        )
        """
    )
    conn.commit()
    if own:
        conn.close()


def _already_pushed(conn, alert_key, alert_date):
    row = conn.execute(
        "SELECT 1 FROM ops_alert_log WHERE alert_key=? AND alert_date=?",
        (alert_key, alert_date),
    ).fetchone()
    return bool(row)


def _record_push(conn, alert_key, alert_type, alert_date, message):
    conn.execute(
        """
        INSERT OR IGNORE INTO ops_alert_log (alert_key, alert_type, alert_date, message)
        VALUES (?,?,?,?)
        """,
        (alert_key, alert_type, alert_date, message),
    )


def send_wecom_markdown(text, cfg):
    url = (cfg.get("ops_alerts") or {}).get("webhook_override") or cfg.get("wechat_webhook")
    if not url:
        return {"success": False, "error": "wechat_webhook 未配置"}
    payload = json.dumps(
        {"msgtype": "markdown", "markdown": {"content": text}},
        ensure_ascii=False,
    ).encode("utf-8")
    try:
        req = urllib.request.Request(
            url, data=payload, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        ok = result.get("errcode", 0) == 0
        return {"success": ok, "response": result}
    except urllib.error.URLError as exc:
        return {"success": False, "error": str(exc)}


def _normalize_campus(campus, aliases=None):
    campus = (campus or "").strip()
    return (aliases or {}).get(campus, campus)


def _expected_reporters(conn):
    rows = conn.execute(
        """
        SELECT campus, name, role, position
        FROM staff_members
        WHERE status='active' AND need_report=1
          AND role IN ('coach','consult','principal')
        ORDER BY campus, role, name
        """
    ).fetchall()
    return [dict(r) for r in rows]


def _principal_map(conn):
    rows = conn.execute(
        """
        SELECT campus, name FROM staff_members
        WHERE status='active' AND role='principal'
        """
    ).fetchall()
    return {r["campus"]: r["name"] for r in rows}


def _submitted_keys(conn, date):
    rows = conn.execute(
        "SELECT campus, name, type FROM reports WHERE date=?",
        (date,),
    ).fetchall()
    return {(r["campus"], r["name"], r["type"]) for r in rows}


def _load_consume_targets(month):
    with _connect_jingrui() as conn:
        rows = conn.execute(
            "SELECT campus, renewal FROM campus_targets WHERE month=?",
            (month,),
        ).fetchall()
    return {r["campus"]: float(r["renewal"] or 0) for r in rows}


def _month_consume_actual(conn, month, up_to_date, aliases):
    start = f"{month}-01"
    rows = conn.execute(
        """
        SELECT date, campus, payload_json FROM reports
        WHERE date >= ? AND date <= ? AND type='coach'
        ORDER BY date
        """,
        (start, up_to_date),
    ).fetchall()
    metrics = {}
    for row in rows:
        campus = _normalize_campus(row["campus"], aliases)
        payload = json.loads(row["payload_json"] or "{}")
        metrics[campus] = metrics.get(campus, 0.0) + float(payload.get("consume_amt") or 0)
    return metrics


def _consult_report(conn, date, campus, name):
    row = conn.execute(
        """
        SELECT payload_json FROM reports
        WHERE date=? AND type='consult' AND campus=? AND name=?
        """,
        (date, campus, name),
    ).fetchone()
    if not row:
        return None
    return json.loads(row["payload_json"] or "{}")


def _past_deadline(date, deadline_time):
    now = datetime.now()
    try:
        deadline_dt = datetime.strptime(f"{date} {deadline_time}", "%Y-%m-%d %H:%M")
    except ValueError:
        deadline_dt = datetime.strptime(f"{date} 22:00", "%Y-%m-%d %H:%M")
    return now >= deadline_dt


def eval_missing_reports(conn, date, cfg, aliases=None):
    alerts_cfg = cfg.get("ops_alerts") or {}
    if not _past_deadline(date, alerts_cfg.get("deadline", "22:00")):
        return [], {"skipped": "before_deadline"}

    expected = _expected_reporters(conn)
    submitted = _submitted_keys(conn, date)
    missing = [
        p for p in expected
        if (p["campus"], p["name"], p["role"]) not in submitted
    ]
    total = len(expected)
    missing_count = len(missing)
    if total == 0:
        return [], {"total": 0}

    pct = int(round(missing_count / total * 100))
    threshold_count = int(alerts_cfg.get("missing_threshold_count", 5))
    threshold_pct = int(alerts_cfg.get("missing_threshold_pct", 20))

    if missing_count < threshold_count and pct < threshold_pct:
        return [], {"total": total, "missing": missing_count, "pct": pct}

    by_campus = {}
    for p in missing:
        by_campus.setdefault(p["campus"], []).append(p)

    lines = []
    for campus in sorted(by_campus.keys()):
        for p in by_campus[campus][:8]:
            role_label = ROLE_LABELS.get(p["role"], p["role"])
            lines.append(f"- {campus} {p['name']}（{role_label}）")
    extra = missing_count - len(lines)

    return [{
        "type": "missing_report",
        "key": f"missing_report:{date}",
        "severity": "high",
        "title": f"今日缺报 {missing_count}/{total} 人（{pct}%）",
        "lines": lines,
        "extra_count": extra,
        "meta": {"total": total, "missing": missing_count, "pct": pct},
    }], {"total": total, "missing": missing_count, "pct": pct}


def eval_target_gap(conn, date, cfg, aliases=None):
    alerts_cfg = cfg.get("ops_alerts") or {}
    month = date[:7]
    y, m = map(int, month.split("-"))
    last_day = calendar.monthrange(y, m)[1]
    day_num = int(date.split("-")[2])
    days_remaining = last_day - day_num + 1
    max_days = int(alerts_cfg.get("target_gap_days_remaining", 5))
    if days_remaining > max_days:
        return [], {"days_remaining": days_remaining, "skipped": "outside_window"}

    rate_threshold = float(alerts_cfg.get("target_gap_rate_pct", 70))
    targets = _load_consume_targets(month)
    actuals = _month_consume_actual(conn, month, date, aliases or {})
    principals = _principal_map(conn)

    alerts = []
    for campus, target_wan in sorted(targets.items()):
        if target_wan <= 0:
            continue
        actual = float(actuals.get(campus) or 0)
        target_yuan = target_wan * WAN_YUAN
        rate = (actual / target_yuan * 100) if target_yuan > 0 else (100 if actual > 0 else 0)
        if rate >= rate_threshold:
            continue
        gap_wan = max(0.0, (target_yuan - actual) / WAN_YUAN)
        principal = principals.get(campus, "—")
        alerts.append({
            "type": "target_gap",
            "key": f"target_gap:{campus}:{date}",
            "severity": "high",
            "title": f"{campus} 消课 {rate:.0f}%（剩{days_remaining}天）",
            "lines": [
                f"- 目标 **{target_wan:.1f}万** / 实际 **{actual/WAN_YUAN:.2f}万** / 缺口 **{gap_wan:.2f}万**",
                f"- 校长 **{principal}** 请关注月末冲刺",
            ],
            "meta": {"rate": round(rate, 1), "gap_wan": round(gap_wan, 2), "days_remaining": days_remaining},
        })
    return alerts, {"days_remaining": days_remaining, "count": len(alerts)}


def eval_zero_new_streak(conn, date, cfg):
    alerts_cfg = cfg.get("ops_alerts") or {}
    streak_need = int(alerts_cfg.get("zero_new_streak_days", 3))
    consultants = [
        dict(r) for r in conn.execute(
            """
            SELECT campus, name FROM staff_members
            WHERE status='active' AND role='consult' AND need_report=1
            ORDER BY campus, name
            """
        ).fetchall()
    ]
    if not consultants:
        return [], {"consultants": 0}

    base = datetime.strptime(date, "%Y-%m-%d")
    alerts = []
    for person in consultants:
        campus = person["campus"]
        name = person["name"]
        streak = 0
        streak_dates = []
        for offset in range(streak_need):
            check_date = (base - timedelta(days=offset)).strftime("%Y-%m-%d")
            report = _consult_report(conn, check_date, campus, name)
            if not report:
                streak = 0
                break
            new_amt = float(report.get("new_amt") or 0)
            new_num = int(report.get("new_num") or 0)
            if new_amt == 0 and new_num == 0:
                streak += 1
                streak_dates.append(check_date)
            else:
                break
        if streak >= streak_need:
            alerts.append({
                "type": "zero_new_streak",
                "key": f"zero_new:{campus}:{name}:{date}",
                "severity": "medium",
                "title": f"{campus} {name} 连续{streak_need}天零新签",
                "lines": [f"- {campus} **{name}**（{streak_dates[-1]} ~ {streak_dates[0]}）"],
                "meta": {"streak_days": streak_need, "dates": streak_dates},
            })
    return alerts, {"consultants": len(consultants), "alerts": len(alerts)}


def evaluate_all_alerts(date=None, cfg=None):
    cfg = cfg or load_app_config()
    date = date or datetime.now().strftime("%Y-%m-%d")
    aliases = cfg.get("campus_aliases") or {}

    with _connect_reports() as conn:
        init_alert_log_table(conn)
        missing, missing_meta = eval_missing_reports(conn, date, cfg, aliases)
        target_gap, target_meta = eval_target_gap(conn, date, cfg, aliases)
        zero_new, zero_meta = eval_zero_new_streak(conn, date, cfg)

    alerts = missing + target_gap + zero_new
    return {
        "date": date,
        "alerts": alerts,
        "meta": {
            "missing": missing_meta,
            "target_gap": target_meta,
            "zero_new_streak": zero_meta,
        },
    }


def format_alert_message(date, alerts):
    if not alerts:
        return ""
    sections = [f"## 鲸锐经营预警 · {date}\n"]
    type_order = ["missing_report", "target_gap", "zero_new_streak"]
    type_titles = {
        "missing_report": "1️⃣ 缺报预警",
        "target_gap": "2️⃣ 月末消课缺口",
        "zero_new_streak": "3️⃣ 顾问连续零新签",
    }
    idx = 1
    grouped = {t: [] for t in type_order}
    for alert in alerts:
        grouped.setdefault(alert["type"], []).append(alert)

    for alert_type in type_order:
        items = grouped.get(alert_type) or []
        if not items:
            continue
        title = type_titles.get(alert_type, alert_type)
        sections.append(f"### {title}\n")
        for item in items:
            sections.append(f"**{item['title']}**")
            for line in item.get("lines") or []:
                sections.append(line)
            extra = int(item.get("extra_count") or 0)
            if extra > 0:
                sections.append(f"- …另有 {extra} 人未列出")
            sections.append("")
        idx += 1

    sections.append("> 数据来源：日报人工填报 · 预警仅供参考，不阻断薪酬")
    return "\n".join(sections).strip()


def run_ops_alerts(date=None, dry_run=False, force=False, cfg=None):
    cfg = cfg or load_app_config()
    alerts_cfg = cfg.get("ops_alerts") or {}
    if not alerts_cfg.get("enabled", True):
        return {"success": True, "skipped": "disabled", "alerts": []}

    evaluation = evaluate_all_alerts(date=date, cfg=cfg)
    date = evaluation["date"]
    alerts = evaluation["alerts"]

    if not alerts:
        return {
            "success": True,
            "date": date,
            "alerts": [],
            "pushed": False,
            "message": "无触发项",
            "meta": evaluation["meta"],
        }

    with _connect_reports() as conn:
        init_alert_log_table(conn)
        pending = []
        for alert in alerts:
            if force or not _already_pushed(conn, alert["key"], date):
                pending.append(alert)

    if not pending:
        return {
            "success": True,
            "date": date,
            "alerts": alerts,
            "pushed": False,
            "message": "均已推送过，跳过",
            "meta": evaluation["meta"],
        }

    text = format_alert_message(date, pending)
    result = {
        "success": True,
        "date": date,
        "alerts": alerts,
        "pending": pending,
        "dry_run": dry_run,
        "meta": evaluation["meta"],
    }

    if dry_run:
        result["message"] = text
        result["pushed"] = False
        return result

    push = send_wecom_markdown(text, cfg)
    result["push"] = push
    result["pushed"] = bool(push.get("success"))

    if push.get("success"):
        with _connect_reports() as conn:
            for alert in pending:
                _record_push(conn, alert["key"], alert["type"], date, alert["title"])
            conn.commit()
        result["message"] = f"已推送 {len(pending)} 条预警"
    else:
        result["success"] = False
        result["message"] = push.get("error") or "企微推送失败"

    return result
