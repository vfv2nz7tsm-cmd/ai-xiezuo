"""
月度薪酬结算：教练/教务阶梯提成 + 校长团队管理提成 + 教学主管片区消课计提 + 课时费。
数据：reports.sqlite3（reports / staff_members / monthly_salary_summary / commission_rules）
      jingrui.db（personal_targets 消课目标；campus_targets 校区营收任务，万元）
"""
import calendar
import cgi
import csv
import io
import json
import os
import sqlite3
import sys
from datetime import datetime
from io import BytesIO
from urllib.parse import quote

from openpyxl import Workbook, load_workbook

from route_table import register_route
from routes.salary_blocking import get_salary_blocking_issues
from tools.db_tenant import env_tid as _salary_tid

_TOOLS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)
from lesson_sessions import (
    COACH_LEVEL_RATES,
    campus_level_rate,
    coach_level_unit_rate,
    is_intern_coach,
    compute_session_fee_from_payload,
    normalize_lesson_sessions,
    session_unit_fee,
    settlement_label_for,
)

REPORTS_DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
JINGRUI_DB = "/opt/jingrui-daily-v2/jingrui.db"
WAN_YUAN = 10000.0
# 教练/顾问个人营收提佣：新签+续费-退费合计须达此门槛才发放（校长/教学主管不适用）
COMMISSION_NET_MIN = 10000.0
COACH_PERF_WEIGHTS = {"revenue": 0.35, "consume": 0.55, "satisfaction": 0.10}
CONSULT_PERF_WEIGHTS = {"revenue": 0.90, "satisfaction": 0.10}

COMMISSION_ROLES = frozenset({"coach", "consult"})
SESSION_FEE_ROLES = frozenset({"coach"})
SKIP_TIER_COMMISSION_ROLES = frozenset({"principal"})
# 教练主管/教学主管保留个人营收提佣；校长走 principal 分支
SKIP_TIER_POSITION_KEYWORDS = ("校长",)

# 教学主管片区消课计提（姓名匹配，优先于普通教练逻辑）
# 制度：2026-06 起主管不计课时费，仅片区消课×2% + 个人新签/续费阶梯提佣；2026-05 及以前仍可有课时费。
TEACHING_SUPERVISOR_ZONES = {
    "张洁": ["阅海校区", "吴忠校区"],
    "陆少伟": ["一中校区", "十二小校区"],
    "马晓伟": ["二中校区", "实验二小校区", "中海环宇校区", "湖畔校区"],
}
TEACHING_SUPERVISOR_RATE = 0.02
XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ATTENDANCE_IMPORT_HEADERS = ["月份", "校区", "姓名", "考勤扣款", "考勤说明"]
SATISFACTION_IMPORT_HEADERS = ["月份", "校区", "姓名", "满意度得分", "备注"]
MANUAL_PAYROLL_HEADERS = [
    "月份", "校区", "姓名", "系统应发", "人工应发", "人工底薪",
    "人工提成", "人工课时费", "人工扣款", "备注",
]

DEFAULT_COMMISSION_RULES = [
    # 全额跳档制（制度确认 2026-06-11）：月业绩总额落入哪一档，整月按该档费率计算（非超额累进）。
    # 吴忠/银川提佣门槛与费率完全一致，禁止按校区单独跳档（commission_rules 无 campus 维度）。
    # 例：新签 19999→4%=799.96 元；20001→6%=1200.06 元。新签与续费分档独立计算。
    ("new_sign", 0, 0.04),
    ("new_sign", 20000, 0.06),
    ("new_sign", 40000, 0.08),
    ("new_sign", 90000, 0.10),
    ("renew", 0, 0.04),
    ("renew", 10000, 0.05),
    ("renew", 20000, 0.06),
]


def _now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _valid_month(month):
    month = (month or "").strip()
    if len(month) != 7 or month[4] != "-":
        return None
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        return None
    return month


def _month_prefix(month):
    return f"{month}-"


def _connect_reports():
    conn = sqlite3.connect(REPORTS_DB, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_jingrui():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _init_tables():
    with _connect_reports() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS commission_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_type TEXT NOT NULL,
                threshold REAL NOT NULL,
                rate REAL NOT NULL,
                created_at TEXT,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS monthly_salary_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                name TEXT NOT NULL,
                campus TEXT NOT NULL,
                role TEXT,
                base_salary INTEGER,
                performance_base INTEGER,
                new_sign_amt REAL,
                renew_amt REAL,
                refund_amt REAL,
                new_sign_commission REAL,
                renew_commission REAL,
                total_commission REAL,
                lessons_total INTEGER,
                session_fee REAL,
                consume_amt REAL,
                consume_rate REAL,
                session_rate_coef REAL,
                attendance_deduction REAL,
                total_payable REAL,
                status TEXT DEFAULT 'draft',
                note TEXT,
                created_at TEXT,
                updated_at TEXT,
                UNIQUE(month, name, campus)
            );
            CREATE TABLE IF NOT EXISTS salary_manual_adjustments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                name TEXT NOT NULL,
                campus TEXT NOT NULL,
                amount REAL NOT NULL,
                reason TEXT NOT NULL,
                note TEXT,
                actor_name TEXT,
                actor_source TEXT,
                voided_at TEXT,
                voided_by TEXT,
                void_note TEXT,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_salary_adjust_month
              ON salary_manual_adjustments(month, campus, name);
            CREATE TABLE IF NOT EXISTS salary_manual_payroll_compare (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                name TEXT NOT NULL,
                campus TEXT NOT NULL,
                manual_payable REAL NOT NULL,
                manual_base REAL,
                manual_commission REAL,
                manual_session_fee REAL,
                manual_deduction REAL,
                manual_note TEXT,
                system_payable REAL,
                diff REAL,
                imported_by TEXT,
                actor_source TEXT,
                imported_at TEXT NOT NULL,
                UNIQUE(month, name, campus)
            );
            CREATE INDEX IF NOT EXISTS idx_salary_compare_month
              ON salary_manual_payroll_compare(month, campus, name);
            CREATE TABLE IF NOT EXISTS salary_satisfaction_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                campus TEXT NOT NULL,
                name TEXT NOT NULL,
                score REAL NOT NULL,
                note TEXT,
                actor_name TEXT,
                actor_source TEXT,
                imported_at TEXT NOT NULL,
                UNIQUE(month, campus, name)
            );
            CREATE INDEX IF NOT EXISTS idx_salary_satisfaction_month
              ON salary_satisfaction_scores(month, campus, name);
        """)
        cols = {r[1] for r in conn.execute("PRAGMA table_info(monthly_salary_summary)").fetchall()}
        if "manual_deduction" not in cols:
            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN manual_deduction REAL DEFAULT 0")
        if "deduction_note" not in cols:
            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN deduction_note TEXT")
        if "attendance_note" not in cols:
            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN attendance_note TEXT")
        n = conn.execute("SELECT COUNT(*) AS c FROM commission_rules").fetchone()["c"]
        if n == 0:
            now = _now_text()
            for rule_type, threshold, rate in DEFAULT_COMMISSION_RULES:
                conn.execute(
                    """
                    INSERT INTO commission_rules (rule_type, threshold, rate, created_at, updated_at)
                    VALUES (?,?,?,?,?)
                    """,
                    (rule_type, threshold, rate, now, now),
                )
        conn.commit()


_init_tables()


def _is_active_staff(status):
    s = (status or "").strip().lower()
    return s not in ("inactive", "停用", "已停用")


def _num(payload, *keys):
    for k in keys:
        if k in payload and payload[k] is not None:
            try:
                return float(payload[k])
            except (TypeError, ValueError):
                return 0.0
    return 0.0


def _int_num(payload, *keys):
    return int(round(_num(payload, *keys)))


def _lookup_commission(conn, rule_type, amount):
    """阶梯提佣：全区统一规则，不按校区分叉。"""
    amount = float(amount or 0)
    if amount <= 0:
        return 0.0
    row = conn.execute(
        """
        SELECT rate FROM commission_rules
        WHERE rule_type=? AND threshold <= ?
        ORDER BY threshold DESC LIMIT 1
        """,
        (rule_type, amount),
    ).fetchone()
    if not row:
        return 0.0
    return round(amount * float(row["rate"]), 2)


def _session_rate_coef(consume_rate, *, has_consume_target=True):
    """消课率系数：无个人消课目标时不奖不罚，默认 1.0。"""
    if not has_consume_target:
        return 1.0
    if consume_rate is None:
        return 0.5
    if consume_rate >= 1.0:
        return 1.2
    if consume_rate >= 0.8:
        return 1.0
    if consume_rate >= 0.5:
        return 0.8
    return 0.5


def _apply_session_fee_coef(base_fee_total, coef, month):
    """2026-06 起：实发 = 基础合计 × (50% + 50% × 消课率系数)。"""
    base = float(base_fee_total or 0)
    if month < "2026-06":
        return round(base, 2)
    return round(base * (0.5 + 0.5 * float(coef or 1.0)), 2)


def _load_personal_consume_target(month, campus, name):
    with _connect_jingrui() as conn:
        row = conn.execute(
            """
            SELECT consume FROM personal_targets
            WHERE month=? AND campus=? AND name=? AND tenant_id=?
            """,
            (month, campus, name, _salary_tid()),
        ).fetchone()
    if not row:
        return 0.0
    return float(row["consume"] or 0)


def _load_campus_revenue_target(month, campus):
    """校区月度营收任务（万元）。"""
    with _connect_jingrui() as conn:
        row = conn.execute(
            """
            SELECT revenue FROM campus_targets
            WHERE month=? AND campus=? AND tenant_id=?
            """,
            (month, campus, _salary_tid()),
        ).fetchone()
    if not row:
        return 0.0
    return float(row["revenue"] or 0)


def _load_personal_revenue_target(month, campus, name):
    """个人月度营收目标（万元）。"""
    with _connect_jingrui() as conn:
        row = conn.execute(
            """
            SELECT revenue FROM personal_targets
            WHERE month=? AND campus=? AND name=? AND tenant_id=?
            """,
            (month, campus, name, _salary_tid()),
        ).fetchone()
    if not row:
        return 0.0
    return float(row["revenue"] or 0)


def _load_satisfaction_score(conn, month, campus, name):
    row = conn.execute(
        """
        SELECT score, note FROM salary_satisfaction_scores
        WHERE month=? AND campus=? AND name=?
        """,
        (month, campus, name),
    ).fetchone()
    if not row:
        return None, ""
    return float(row["score"]), (row["note"] or "")


def _cap_completion_rate(rate):
    try:
        v = float(rate or 0)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(v, 1.0))


def _net_personal_revenue(agg):
    return max(
        float(agg.get("new_sign_amt") or 0)
        + float(agg.get("renew_amt") or 0)
        - float(agg.get("refund_amt") or 0),
        0.0,
    )


def _is_consult_staff(staff):
    """教务即顾问：走 consult 日报与营收型绩效公式。"""
    role = (staff.get("role") or "").strip().lower()
    position = (staff.get("position") or "")
    return role == "consult" or "教务" in position or "顾问" in position


def _is_coach_staff(staff):
    role = (staff.get("role") or "").strip().lower()
    position = (staff.get("position") or "")
    if _is_consult_staff(staff):
        return False
    return role == "coach" or "教练" in position


def _weighted_performance_mode(staff):
    """教练 vs 教务（=顾问）的按月绩效完成率；校长/主管半年度不进月应发。"""
    cycle = (str(_staff_col(staff, "performance_pay_cycle") or "")).strip().lower()
    if cycle != "monthly":
        return None
    if _is_consult_staff(staff):
        return "consult"
    if _is_coach_staff(staff):
        return "coach"
    return None


def _compute_weighted_performance(mode, agg, revenue_target_wan, consume_target_wan, satisfaction_score):
    net_rev = _net_personal_revenue(agg)
    rev_target = revenue_target_wan * WAN_YUAN
    revenue_rate = _cap_completion_rate(net_rev / rev_target if rev_target > 0 else 0.0)
    sat_missing = satisfaction_score is None
    sat_rate = _cap_completion_rate(float(satisfaction_score) / 100.0) if satisfaction_score is not None else 0.0

    if mode == "consult":
        weights = CONSULT_PERF_WEIGHTS
        weighted = weights["revenue"] * revenue_rate + weights["satisfaction"] * sat_rate
        return {
            "mode": "consult_weighted",
            "revenue_actual": round(net_rev, 2),
            "revenue_target": round(rev_target, 2),
            "revenue_rate": round(revenue_rate, 4),
            "satisfaction_score": satisfaction_score,
            "satisfaction_rate": round(sat_rate, 4),
            "satisfaction_missing": sat_missing,
            "weights": weights,
            "weighted_rate": round(weighted, 4),
        }

    consume_target = consume_target_wan * WAN_YUAN
    consume_amt = float(agg.get("consume_amt") or 0)
    consume_rate = _cap_completion_rate(consume_amt / consume_target if consume_target > 0 else 0.0)
    weights = COACH_PERF_WEIGHTS
    weighted = (
        weights["revenue"] * revenue_rate
        + weights["consume"] * consume_rate
        + weights["satisfaction"] * sat_rate
    )
    return {
        "mode": "coach_weighted",
        "revenue_actual": round(net_rev, 2),
        "revenue_target": round(rev_target, 2),
        "revenue_rate": round(revenue_rate, 4),
        "consume_amt": round(consume_amt, 2),
        "consume_target": round(consume_target, 2),
        "consume_rate": round(consume_rate, 4),
        "satisfaction_score": satisfaction_score,
        "satisfaction_rate": round(sat_rate, 4),
        "satisfaction_missing": sat_missing,
        "weights": weights,
        "weighted_rate": round(weighted, 4),
    }


def _commission_gate_detail(agg):
    net_sales = _net_personal_revenue(agg)
    return {
        "net_sales": round(net_sales, 2),
        "min_required": COMMISSION_NET_MIN,
        "passed": net_sales >= COMMISSION_NET_MIN,
    }


def _aggregate_principal_reports(conn, month, campus, name):
    """校长日报：校区实收 / 个人业绩 / 退费。"""
    prefix = _month_prefix(month)
    rows = conn.execute(
        """
        SELECT payload_json FROM reports
        WHERE tenant_id=? AND name=? AND campus=? AND date LIKE ? AND type='principal'
        """,
        (_salary_tid(), name, campus, prefix + "%"),
    ).fetchall()
    campus_revenue = personal_amt = campus_refund = 0.0
    for row in rows:
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            continue
        campus_revenue += _num(payload, "revenue")
        personal_amt += _num(payload, "personal_new_amt") + _num(payload, "personal_renew_amt")
        campus_refund += _num(payload, "refund_amount")
    return {
        "campus_revenue": round(campus_revenue, 2),
        "personal_amt": round(personal_amt, 2),
        "campus_refund": round(campus_refund, 2),
    }


def _teaching_supervisor_zone(name):
    return TEACHING_SUPERVISOR_ZONES.get((name or "").strip())


def _aggregate_zone_consume(conn, month, campuses):
    """片区内所有教练日报 consume_amt 月度合计。"""
    campuses = [c for c in (campuses or []) if (c or "").strip()]
    if not campuses:
        return 0.0
    prefix = _month_prefix(month)
    placeholders = ",".join("?" * len(campuses))
    row = conn.execute(
        f"""
        SELECT COALESCE(SUM(CAST(json_extract(payload_json, '$.consume_amt') AS REAL)), 0) AS total
        FROM reports
        WHERE tenant_id=? AND campus IN ({placeholders})
          AND date LIKE ?
          AND type='coach'
        """,
        (_salary_tid(), *campuses, prefix + "%"),
    ).fetchone()
    return round(float(row["total"] or 0), 2)


def _compute_principal_team_commission(campus_revenue, personal_amt, campus_refund, campus_target_wan):
    """
    校长团队管理提成：双门槛（校区完成率≥60%、个人保底≥80%）后，
    (校区实收 - 个人业绩 - 退费) × 4% × 个人保底完成率。
    """
    campus_target_revenue = float(campus_target_wan or 0) * WAN_YUAN
    campus_rate = (campus_revenue / campus_target_revenue) if campus_target_revenue > 0 else 0.0
    quota = campus_target_revenue * 0.20
    personal_rate = min(personal_amt / quota, 1.0) if quota > 0 else 0.0

    if campus_rate < 0.60 or personal_rate < 0.80:
        total_commission = 0.0
    else:
        base = campus_revenue - personal_amt - campus_refund
        total_commission = round(max(base, 0.0) * 0.04 * personal_rate, 2)

    return total_commission, campus_rate, personal_rate, campus_target_revenue


def _coach_rate_meta(staff):
    coach_level = (staff.get("coach_level") or "").strip()
    per_session_rate = int(staff.get("per_session_rate") or 0)
    campus = (staff.get("campus") or "").strip()
    position = (staff.get("position") or "").strip()
    unit_rate = coach_level_unit_rate(
        coach_level,
        per_session_rate,
        campus=campus,
        position=position,
    )
    intern = is_intern_coach(coach_level, position)
    if coach_level in COACH_LEVEL_RATES or coach_level in ("初级", "中级", "高级"):
        base = campus_level_rate(campus, coach_level) or int(COACH_LEVEL_RATES.get(coach_level, 0))
        if intern:
            source = "intern_half"
            source_label = (
                f"实习半价 · {coach_level or '实习'} "
                f"{base}→{unit_rate} 元/节"
            )
        elif per_session_rate > 0 and unit_rate != base:
            source = "per_session_rate"
            source_label = f"花名册单价 {per_session_rate} 元/节（职级标准 {base}）"
        else:
            source = "coach_level"
            source_label = f"职级 {coach_level} → {unit_rate} 元/节"
    elif coach_level == "实习":
        source = "intern_half"
        primary = campus_level_rate(campus, "初级") or COACH_LEVEL_RATES.get("初级", 70)
        source_label = f"实习职级 · 初级 {primary} 半价 → {unit_rate} 元/节"
    elif per_session_rate > 0:
        source = "per_session_rate"
        source_label = f"课时单价 {per_session_rate} 元/节（职级未映射：{coach_level or '空'}）"
    else:
        source = "missing"
        source_label = f"缺少有效职级/课时单价（coach_level={coach_level or '空'}）"
    return {
        "coach_level": coach_level or None,
        "per_session_rate": per_session_rate or None,
        "unit_rate": unit_rate,
        "rate_source": source,
        "rate_source_label": source_label,
    }


def _session_fee_detail(conn, month, campus, name, staff):
    """课时费来源明细：逐节课 + 全价/半价统计 + 缺明细日期。"""
    meta = _coach_rate_meta(staff)
    unit_rate = meta["unit_rate"]
    prefix = _month_prefix(month)
    rows = conn.execute(
        """
        SELECT date, payload_json FROM reports
        WHERE tenant_id=? AND name=? AND campus=? AND date LIKE ? AND type='coach'
        ORDER BY date, id
        """,
        (_salary_tid(), name, campus, prefix + "%"),
    ).fetchall()

    sessions_out = []
    missing_dates = []
    mismatch_dates = []
    full_count = half_count = 0
    total_fee = 0.0

    for row in rows:
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            continue
        report_date = row["date"]
        lessons = _int_num(payload, "lessons")
        if month >= "2026-06" and lessons > 0:
            raw_sessions = payload.get("lesson_sessions")
            if not raw_sessions:
                missing_dates.append(report_date)
            elif len(raw_sessions) != lessons:
                mismatch_dates.append(report_date)

        for session in normalize_lesson_sessions(payload.get("lesson_sessions")):
            fee = session_unit_fee(
                unit_rate,
                session.get("settlement_count", 0),
                session.get("class_type", "group"),
            )
            total_fee += fee
            if session.get("settlement_type") == "full":
                full_count += 1
            else:
                half_count += 1
            makeup_names = [
                (m.get("name") or "").strip()
                for m in (session.get("makeup_students") or [])
                if (m.get("name") or "").strip()
            ]
            sessions_out.append(
                {
                    "date": report_date,
                    "session_no": session.get("session_no"),
                    "class_type": session.get("class_type"),
                    "class_name": session.get("class_name"),
                    "scheduled_attendance_count": session.get("scheduled_attendance_count"),
                    "makeup_count": session.get("makeup_count"),
                    "makeup_names": makeup_names,
                    "settlement_count": session.get("settlement_count"),
                    "settlement_type": session.get("settlement_type"),
                    "settlement_label": settlement_label_for(
                        session.get("class_type", "group"),
                        session.get("settlement_type"),
                    ),
                    "unit_rate": unit_rate,
                    "session_fee": fee,
                    "note": session.get("note") or "",
                }
            )

    consume_target_wan = _load_personal_consume_target(month, campus, name)
    agg = _aggregate_reports(conn, month, campus, name, "coach")
    has_consume_target = consume_target_wan > 0
    if has_consume_target:
        consume_rate = round(agg["consume_amt"] / (consume_target_wan * WAN_YUAN), 4)
    else:
        consume_rate = None
    coef = _session_rate_coef(consume_rate, has_consume_target=has_consume_target)
    base_fee_total = round(total_fee, 2)
    final_fee_total = _apply_session_fee_coef(base_fee_total, coef, month)
    formula_label = ""
    if month >= "2026-06" and base_fee_total > 0:
        rate_pct = int(round((consume_rate or 0) * 100)) if consume_rate is not None else "—"
        formula_label = (
            f"基础 ∑{base_fee_total} 元 × (50% + 50%×{coef}) = {final_fee_total} 元"
            f"（消课率 {rate_pct}%）"
        )

    return {
        **meta,
        "month": month,
        "legacy_mode": month < "2026-06",
        "session_count": len(sessions_out),
        "full_session_count": full_count,
        "half_session_count": half_count,
        "base_fee_total": base_fee_total,
        "consume_rate": consume_rate,
        "consume_rate_coef": coef,
        "has_consume_target": has_consume_target,
        "session_fee_total": final_fee_total,
        "final_fee_total": final_fee_total,
        "fee_formula_label": formula_label,
        "missing_lesson_sessions_dates": missing_dates,
        "lesson_sessions_mismatch_dates": mismatch_dates,
        "sessions": sessions_out,
    }


def _aggregate_session_fee_from_reports(conn, month, campus, name, unit_rate):
    """2026-06 起：按 lesson_sessions 逐节累计课时费。"""
    if month < "2026-06":
        return 0.0
    prefix = _month_prefix(month)
    rows = conn.execute(
        """
        SELECT payload_json FROM reports
        WHERE tenant_id=? AND name=? AND campus=? AND date LIKE ? AND type='coach'
        """,
        (_salary_tid(), name, campus, prefix + "%"),
    ).fetchall()
    total = 0.0
    for row in rows:
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            continue
        total += compute_session_fee_from_payload(payload, unit_rate)
    return round(total, 2)


def _aggregate_reports(conn, month, campus, name, report_type):
    prefix = _month_prefix(month)
    rows = conn.execute(
        """
        SELECT payload_json, type FROM reports
        WHERE tenant_id=? AND name=? AND campus=? AND date LIKE ? AND type=?
        """,
        (_salary_tid(), name, campus, prefix + "%", report_type),
    ).fetchall()
    totals = {
        "new_sign_amt": 0.0,
        "renew_amt": 0.0,
        "refund_amt": 0.0,
        "lessons_total": 0,
        "consume_amt": 0.0,
    }
    for row in rows:
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            continue
        if report_type == "coach":
            totals["new_sign_amt"] += _num(payload, "new_sign")
            totals["renew_amt"] += _num(payload, "renew_revenue")
            totals["refund_amt"] += _num(payload, "refund_amount")
            totals["lessons_total"] += _int_num(payload, "lessons")
            totals["consume_amt"] += _num(payload, "consume_amt")
        elif report_type == "consult":
            totals["new_sign_amt"] += _num(payload, "new_amt")
            totals["renew_amt"] += _num(payload, "renew_amt")
            totals["refund_amt"] += _num(payload, "refund_amount")
    for k in ("new_sign_amt", "renew_amt", "refund_amt", "consume_amt"):
        totals[k] = round(totals[k], 2)
    return totals


def _uses_tier_commission(staff):
    role = (staff.get("role") or "").strip().lower()
    position = (staff.get("position") or "")
    if role in SKIP_TIER_COMMISSION_ROLES:
        return False
    if any(kw in position for kw in SKIP_TIER_POSITION_KEYWORDS):
        return False
    return role in COMMISSION_ROLES


def _report_type_for_staff(staff):
    if _is_consult_staff(staff):
        return "consult"
    if _is_coach_staff(staff):
        return "coach"
    role = (staff.get("role") or "").strip().lower()
    if role == "coach":
        return "coach"
    if role == "consult":
        return "consult"
    return None


def _row_to_summary(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "month": row["month"],
        "name": row["name"],
        "campus": row["campus"],
        "role": row["role"],
        "position": row["position"] if "position" in row.keys() else None,
        "staff_id": row["staff_id"] if "staff_id" in row.keys() else row["id"],
        "base_salary": row["base_salary"],
        "performance_base": row["performance_base"],
        "new_sign_amt": row["new_sign_amt"],
        "renew_amt": row["renew_amt"],
        "refund_amt": row["refund_amt"],
        "new_sign_commission": row["new_sign_commission"],
        "renew_commission": row["renew_commission"],
        "total_commission": row["total_commission"],
        "lessons_total": row["lessons_total"],
        "session_fee": row["session_fee"],
        "per_session_rate": row["per_session_rate"] if "per_session_rate" in row.keys() else None,
        "consume_amt": row["consume_amt"],
        "consume_rate": row["consume_rate"],
        "session_rate_coef": row["session_rate_coef"],
        "attendance_deduction": row["attendance_deduction"],
        "attendance_note": row["attendance_note"] if "attendance_note" in row.keys() else "",
        "manual_deduction": row["manual_deduction"] if "manual_deduction" in row.keys() else 0,
        "deduction_note": row["deduction_note"] if "deduction_note" in row.keys() else "",
        "total_payable": row["total_payable"],
        "status": row["status"],
        "note": row["note"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "coach_level": row["coach_level"] if "coach_level" in row.keys() else None,
    }




def _staff_col(staff, key, default=None):
    try:
        if key in staff.keys():
            return staff[key]
    except Exception:
        pass
    return default


def _fixed_performance_pay(staff, performance_detail=None) -> int:
    """花名册绩效工资：教练/顾问按月发放项 = 基数 × 加权完成率；其他按月项暂全额。"""
    cycle = (str(_staff_col(staff, "performance_pay_cycle") or "")).strip().lower()
    if cycle != "monthly":
        return 0
    try:
        base = int(_staff_col(staff, "performance_salary") or 0)
    except (TypeError, ValueError):
        return 0
    if not base:
        return 0
    if performance_detail and performance_detail.get("weighted_rate") is not None:
        return max(0, int(round(base * float(performance_detail["weighted_rate"]))))
    return base

def _compute_salary_values(conn, month, staff, attendance_deduction=0.0, manual_deduction=0.0):
    """与 calculate 相同口径的纯计算，不写库。"""
    name = (staff["name"] or "").strip()
    campus = (staff["campus"] or "").strip()
    role = (staff["role"] or "").strip().lower()
    base_salary = int(staff["base_salary"] or 0)
    per_session_rate = int(staff["per_session_rate"] or 0)
    unit_rate = coach_level_unit_rate(
        staff.get("coach_level"),
        per_session_rate,
        campus=campus,
        position=staff.get("position"),
    )

    session_fee = 0.0
    consume_rate = None
    coef = None
    commission_detail = None
    performance_detail = None

    if role == "principal":
        pagg = _aggregate_principal_reports(conn, month, campus, name)
        campus_target_wan = _load_campus_revenue_target(month, campus)
        total_commission, campus_rate, personal_rate, campus_target_revenue = (
            _compute_principal_team_commission(
                pagg["campus_revenue"],
                pagg["personal_amt"],
                pagg["campus_refund"],
                campus_target_wan,
            )
        )
        agg = {
            "new_sign_amt": pagg["campus_revenue"],
            "renew_amt": pagg["personal_amt"],
            "refund_amt": pagg["campus_refund"],
            "lessons_total": 0,
            "consume_amt": 0.0,
        }
        new_sign_commission = 0.0
        renew_commission = 0.0
        performance_base = int(round(campus_target_revenue)) if campus_target_revenue else None
        consume_rate = round(campus_rate, 4) if campus_target_revenue else None
        coef = round(personal_rate, 4)
        quota = campus_target_revenue * 0.20 if campus_target_revenue else 0
        threshold_passed = campus_rate >= 0.60 and personal_rate >= 0.80
        commission_base = max(
            pagg["campus_revenue"] - pagg["personal_amt"] - pagg["campus_refund"], 0
        )
        commission_detail = {
            "mode": "principal_team",
            "campus_revenue": pagg["campus_revenue"],
            "personal_amt": pagg["personal_amt"],
            "campus_refund": pagg["campus_refund"],
            "campus_target_revenue": campus_target_revenue,
            "campus_rate": round(campus_rate, 4),
            "personal_quota": quota,
            "personal_rate": round(personal_rate, 4),
            "threshold_passed": threshold_passed,
            "campus_threshold": 0.60,
            "personal_threshold": 0.80,
            "commission_rate": 0.04,
            "commission_base": commission_base,
            "commission": total_commission,
        }
    elif _teaching_supervisor_zone(name) and month >= "2026-06":
        zone_campuses = _teaching_supervisor_zone(name)
        zone_consume_amt = _aggregate_zone_consume(conn, month, zone_campuses)
        zone_commission = round(zone_consume_amt * TEACHING_SUPERVISOR_RATE, 2)
        personal_agg = _aggregate_reports(conn, month, campus, name, "coach")
        net_new_sign = max(personal_agg["new_sign_amt"] - personal_agg["refund_amt"], 0.0)
        new_sign_commission = _lookup_commission(conn, "new_sign", net_new_sign)
        renew_commission = _lookup_commission(conn, "renew", personal_agg["renew_amt"])
        personal_revenue_commission = round(new_sign_commission + renew_commission, 2)
        total_commission = round(zone_commission + personal_revenue_commission, 2)
        agg = {
            "new_sign_amt": personal_agg["new_sign_amt"],
            "renew_amt": personal_agg["renew_amt"],
            "refund_amt": personal_agg["refund_amt"],
            "lessons_total": personal_agg["lessons_total"],
            "consume_amt": zone_consume_amt,
        }
        session_fee = 0.0
        performance_base = int(round(zone_consume_amt))
        consume_rate = None
        coef = None
        commission_detail = {
            "mode": "teaching_supervisor_zone",
            "zone_campuses": zone_campuses,
            "zone_consume_amt": zone_consume_amt,
            "zone_consume_commission": zone_commission,
            "zone_rate": TEACHING_SUPERVISOR_RATE,
            "personal_new_sign_amt": personal_agg["new_sign_amt"],
            "personal_renew_amt": personal_agg["renew_amt"],
            "personal_refund_amt": personal_agg["refund_amt"],
            "new_sign_commission": new_sign_commission,
            "renew_commission": renew_commission,
            "personal_revenue_commission": personal_revenue_commission,
        }
    else:
        report_type = _report_type_for_staff(staff)
        agg = {
            "new_sign_amt": 0.0,
            "renew_amt": 0.0,
            "refund_amt": 0.0,
            "lessons_total": 0,
            "consume_amt": 0.0,
        }
        if report_type:
            agg = _aggregate_reports(conn, month, campus, name, report_type)

        revenue_target_wan = _load_personal_revenue_target(month, campus, name)
        consume_target_wan = _load_personal_consume_target(month, campus, name)
        satisfaction_score, satisfaction_note = _load_satisfaction_score(conn, month, campus, name)
        perf_mode = _weighted_performance_mode(staff)
        if perf_mode:
            performance_detail = _compute_weighted_performance(
                perf_mode, agg, revenue_target_wan, consume_target_wan, satisfaction_score,
            )
            if satisfaction_note:
                performance_detail["satisfaction_note"] = satisfaction_note

        has_consume_target = consume_target_wan > 0
        if has_consume_target:
            consume_rate = round(agg["consume_amt"] / (consume_target_wan * WAN_YUAN), 4)
        else:
            consume_rate = None
        coef = _session_rate_coef(consume_rate, has_consume_target=has_consume_target)

        if role in SESSION_FEE_ROLES and unit_rate > 0 and agg["lessons_total"] > 0:
            if month >= "2026-06":
                base_fee = _aggregate_session_fee_from_reports(conn, month, campus, name, unit_rate)
                session_fee = _apply_session_fee_coef(base_fee, coef, month)
            else:
                lessons = agg["lessons_total"]
                rate = float(unit_rate)
                session_fee = round(lessons * rate * 0.5 + lessons * rate * 0.5 * coef, 2)

        commission_gate = _commission_gate_detail(agg)
        if _uses_tier_commission(staff):
            if commission_gate["passed"]:
                net_new_sign = max(agg["new_sign_amt"] - agg["refund_amt"], 0.0)
                new_sign_commission = _lookup_commission(conn, "new_sign", net_new_sign)
                renew_commission = _lookup_commission(conn, "renew", agg["renew_amt"])
            else:
                new_sign_commission = 0.0
                renew_commission = 0.0
        else:
            new_sign_commission = 0.0
            renew_commission = 0.0

        total_commission = round(new_sign_commission + renew_commission, 2)
        performance_base = int(round(consume_target_wan * WAN_YUAN)) if consume_target_wan else None
        if role in COMMISSION_ROLES or _uses_tier_commission(staff):
            commission_detail = {
                "mode": "personal_tier",
                "new_sign_amt": agg["new_sign_amt"],
                "renew_amt": agg["renew_amt"],
                "refund_amt": agg["refund_amt"],
                "new_sign_commission": new_sign_commission,
                "renew_commission": renew_commission,
                "personal_revenue_commission": total_commission,
                "commission_gate": commission_gate,
            }

    session_fee_detail = None
    is_supervisor = bool(_teaching_supervisor_zone(name))
    if role in SESSION_FEE_ROLES and not is_supervisor:
        session_fee_detail = _session_fee_detail(conn, month, campus, name, staff)
        if month >= "2026-06":
            session_fee = session_fee_detail.get(
                "final_fee_total",
                session_fee_detail.get("session_fee_total", session_fee),
            )
    elif is_supervisor and month >= "2026-06":
        session_fee_detail = {
            "session_fee_total": 0,
            "rate_source_label": "教学主管不计课时费（片区消课提成为主）",
            "sessions": [],
        }

    fixed_performance = _fixed_performance_pay(staff, performance_detail)
    total_payable = round(
        base_salary + fixed_performance + session_fee + total_commission
        - float(attendance_deduction or 0)
        - float(manual_deduction or 0),
        2,
    )
    return {
        "name": name,
        "campus": campus,
        "month": month,
        "role": role or staff.get("role"),
        "base_salary": base_salary,
        "performance_salary": int(_staff_col(staff, "performance_salary") or 0),
        "performance_pay_cycle": _staff_col(staff, "performance_pay_cycle") or "",
        "fixed_performance_pay": fixed_performance,
        "performance_detail": performance_detail,
        "performance_base": performance_base,
        "new_sign_amt": agg["new_sign_amt"],
        "renew_amt": agg["renew_amt"],
        "refund_amt": agg["refund_amt"],
        "new_sign_commission": new_sign_commission,
        "renew_commission": renew_commission,
        "total_commission": total_commission,
        "lessons_total": agg["lessons_total"],
        "session_fee": session_fee,
        "consume_amt": agg["consume_amt"],
        "consume_rate": consume_rate,
        "session_rate_coef": coef,
        "attendance_deduction": float(attendance_deduction or 0),
        "manual_deduction": float(manual_deduction or 0),
        "total_payable": total_payable,
        "coach_level": staff.get("coach_level"),
        "unit_rate": unit_rate,
        "session_fee_detail": session_fee_detail,
        "commission_detail": commission_detail,
    }


def _manual_deduction_total(conn, month, name, campus):
    row = conn.execute(
        """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM salary_manual_adjustments
        WHERE month=? AND name=? AND campus=? AND voided_at IS NULL
        """,
        (month, name, campus),
    ).fetchone()
    return round(float(row["total"] or 0), 2)


def _manual_deduction_note(conn, month, name, campus):
    rows = conn.execute(
        """
        SELECT reason, note
        FROM salary_manual_adjustments
        WHERE month=? AND name=? AND campus=? AND voided_at IS NULL
        ORDER BY id DESC LIMIT 3
        """,
        (month, name, campus),
    ).fetchall()
    parts = []
    for r in rows:
        text = (r["reason"] or "").strip()
        note = (r["note"] or "").strip()
        if note:
            text = f"{text}：{note}" if text else note
        if text:
            parts.append(text)
    return "；".join(parts)


def _find_staff(conn, name, campus):
    row = conn.execute(
        """
        SELECT id, name, campus, position, role, status,
               base_salary, per_session_rate, commission_rate, coach_level,
               performance_salary, performance_pay_cycle
        FROM staff_members
        WHERE tenant_id=? AND name=? AND campus=?
        LIMIT 1
        """,
        (_salary_tid(), name, campus),
    ).fetchone()
    if not row or not _is_active_staff(row["status"]):
        return None
    return dict(row)


def _find_staff_for_month(conn, month, name, campus):
    from tools.staff_monthly import find_staff_for_month
    return find_staff_for_month(conn, month, name, campus, _find_staff)



def _compute_staff_row(conn, month, staff):
    name = (staff["name"] or "").strip()
    campus = (staff["campus"] or "").strip()

    existing = conn.execute(
        """
        SELECT status, attendance_deduction, manual_deduction FROM monthly_salary_summary
        WHERE month=? AND name=? AND campus=?
        """,
        (month, name, campus),
    ).fetchone()
    if existing and (existing["status"] or "draft") in ("confirmed", "locked"):
        return None

    attendance_deduction = float(existing["attendance_deduction"] or 0) if existing else 0.0
    manual_deduction = _manual_deduction_total(conn, month, name, campus)
    deduction_note = _manual_deduction_note(conn, month, name, campus)
    values = _compute_salary_values(conn, month, staff, attendance_deduction, manual_deduction)
    now = _now_text()
    role = values["role"]
    performance_base = values["performance_base"]
    consume_rate = values["consume_rate"]
    coef = values["session_rate_coef"]

    if existing:
        conn.execute(
            """
            UPDATE monthly_salary_summary SET
              role=?, base_salary=?, performance_base=?,
              new_sign_amt=?, renew_amt=?, refund_amt=?,
              new_sign_commission=?, renew_commission=?, total_commission=?,
              lessons_total=?, session_fee=?, consume_amt=?, consume_rate=?,
              session_rate_coef=?, manual_deduction=?, deduction_note=?, total_payable=?, updated_at=?
            WHERE month=? AND name=? AND campus=? AND status='draft'
            """,
            (
                role,
                values["base_salary"],
                performance_base,
                values["new_sign_amt"],
                values["renew_amt"],
                values["refund_amt"],
                values["new_sign_commission"],
                values["renew_commission"],
                values["total_commission"],
                values["lessons_total"],
                values["session_fee"],
                values["consume_amt"],
                consume_rate,
                coef,
                values["manual_deduction"],
                deduction_note,
                values["total_payable"],
                now,
                month,
                name,
                campus,
            ),
        )
    else:
        conn.execute(
            """
            INSERT INTO monthly_salary_summary (
              month, name, campus, role, base_salary, performance_base,
              new_sign_amt, renew_amt, refund_amt,
              new_sign_commission, renew_commission, total_commission,
              lessons_total, session_fee, consume_amt, consume_rate,
              session_rate_coef, attendance_deduction, manual_deduction, deduction_note, total_payable,
              status, created_at, updated_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                month,
                name,
                campus,
                role,
                values["base_salary"],
                performance_base,
                values["new_sign_amt"],
                values["renew_amt"],
                values["refund_amt"],
                values["new_sign_commission"],
                values["renew_commission"],
                values["total_commission"],
                values["lessons_total"],
                values["session_fee"],
                values["consume_amt"],
                consume_rate,
                coef,
                values["attendance_deduction"],
                values["manual_deduction"],
                deduction_note,
                values["total_payable"],
                "draft",
                now,
                now,
            ),
        )

    row = conn.execute(
        """
        SELECT s.*, sm.id AS staff_id, sm.position, sm.coach_level, sm.per_session_rate
        FROM monthly_salary_summary s
        LEFT JOIN staff_members sm
          ON sm.name=s.name AND sm.campus=s.campus
        WHERE s.month=? AND s.name=? AND s.campus=?
        LIMIT 1
        """,
        (month, name, campus),
    ).fetchone()
    item = _row_to_summary(row)
    if item:
        item["coach_level"] = staff.get("coach_level")
        item["unit_rate"] = values.get("unit_rate")
        item["session_fee_detail"] = values.get("session_fee_detail")
        item["commission_detail"] = values.get("commission_detail")
        item["performance_detail"] = values.get("performance_detail")
        item["fixed_performance_pay"] = values.get("fixed_performance_pay")
        item["performance_salary"] = values.get("performance_salary")
    return item


def _list_active_staff(conn):
    rows = conn.execute(
        """
        SELECT id, name, campus, position, role, status,
               base_salary, per_session_rate, commission_rate, coach_level,
               performance_salary, performance_pay_cycle
        FROM staff_members
        ORDER BY campus, name, position
        """
    ).fetchall()
    return [dict(r) for r in rows if _is_active_staff(r["status"])]


def _fetch_summary_rows(conn, month):
    rows = conn.execute(
        """
        SELECT s.*, sm.id AS staff_id, sm.position, sm.per_session_rate, sm.coach_level
        FROM monthly_salary_summary s
        LEFT JOIN staff_members sm
          ON sm.name=s.name AND sm.campus=s.campus
        WHERE s.month=?
        ORDER BY s.campus, s.name
        """,
        (month,),
    ).fetchall()
    items = [_row_to_summary(r) for r in rows]
    for item in items:
        _attach_salary_breakdown(conn, month, item)
    return items


def _attach_salary_breakdown(conn, month, item):
    if not item:
        return item
    staff = _find_staff_for_month(conn, month, item.get("name"), item.get("campus"))
    if not staff:
        return item
    values = _compute_salary_values(
        conn,
        month,
        staff,
        attendance_deduction=item.get("attendance_deduction") or 0.0,
        manual_deduction=item.get("manual_deduction") or 0.0,
    )
    item["coach_level"] = staff.get("coach_level")
    item["unit_rate"] = values.get("unit_rate")
    item["session_fee_detail"] = values.get("session_fee_detail")
    item["commission_detail"] = values.get("commission_detail")
    item["performance_detail"] = values.get("performance_detail")
    item["fixed_performance_pay"] = values.get("fixed_performance_pay")
    item["performance_salary"] = values.get("performance_salary")
    return item


def _ensure_staff_change_log(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS staff_change_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          effective_month TEXT NOT NULL,
          change_type TEXT NOT NULL,
          name TEXT NOT NULL,
          old_campus TEXT,
          new_campus TEXT,
          old_value_json TEXT,
          new_value_json TEXT,
          actor_name TEXT,
          actor_source TEXT,
          note TEXT,
          created_at TEXT NOT NULL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_staff_change_month ON staff_change_log(effective_month)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_staff_change_name ON staff_change_log(name)")


def _record_salary_field_changes(http, conn, name, campus, before, updates):
    _ensure_staff_change_log(conn)
    session = http.wecom_session() if hasattr(http, "wecom_session") else None
    actor_name = (session or {}).get("name") or ""
    actor_source = "wecom_session" if session else "public_or_unknown"
    effective_month = datetime.now().strftime("%Y-%m")
    now = _now_text()
    for field, new_value in updates.items():
        old_value = before[field] if before and field in before.keys() else None
        if old_value == new_value:
            continue
        conn.execute(
            """
            INSERT INTO staff_change_log
            (effective_month, change_type, name, old_campus, new_campus,
             old_value_json, new_value_json, actor_name, actor_source, note, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                effective_month, "salary_change", name, campus, campus,
                json.dumps({field: old_value}, ensure_ascii=False, sort_keys=True),
                json.dumps({field: new_value}, ensure_ascii=False, sort_keys=True),
                actor_name, actor_source, "salary_staff_edit", now,
            ),
        )


def _actor_from_http(http):
    session = http.wecom_session() if hasattr(http, "wecom_session") else None
    if session:
        return (session.get("name") or "", "wecom_session")
    return ("", "public_or_unknown")


def _adjustment_to_item(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "month": row["month"],
        "name": row["name"],
        "campus": row["campus"],
        "amount": float(row["amount"] or 0),
        "reason": row["reason"] or "",
        "note": row["note"] or "",
        "actor_name": row["actor_name"] or "",
        "actor_source": row["actor_source"] or "",
        "voided_at": row["voided_at"] or "",
        "voided_by": row["voided_by"] or "",
        "void_note": row["void_note"] or "",
        "created_at": row["created_at"] or "",
    }


def _summary_status(conn, month, name, campus):
    row = conn.execute(
        """
        SELECT status FROM monthly_salary_summary
        WHERE month=? AND name=? AND campus=?
        """,
        (month, name, campus),
    ).fetchone()
    return (row["status"] or "draft") if row else "draft"


def _recompute_one_salary(conn, month, name, campus):
    staff = _find_staff_for_month(conn, month, name, campus)
    if not staff:
        return None
    return _compute_staff_row(conn, month, staff)


def _audit_salary_action(http, action, month, success=True, error="", extra=None):
    try:
        payload = {
            "resource_type": "salary",
            "resource_id": month,
            "month": month,
        }
        meta = http.request_meta() if hasattr(http, "request_meta") else {}
        meta.setdefault("meta", {})
        meta["meta"].update(extra or {})
        http.store.audit(action, payload, success=success, error=error, request_meta=meta)
    except Exception:
        pass


def _text(value):
    if value is None:
        return ""
    return str(value).strip()


def _clean_month(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m")
    text = _text(value)
    if len(text) >= 7:
        text = text[:7]
    return _valid_month(text)


def _number(value, field_name, allow_blank=True):
    if value in (None, ""):
        return (0.0, None) if allow_blank else (None, f"{field_name}不能为空")
    if isinstance(value, bool):
        return None, f"{field_name}必须是数字"
    if isinstance(value, (int, float)):
        num = float(value)
    else:
        raw = _text(value).replace(",", "").replace("￥", "").replace("元", "")
        try:
            num = float(raw)
        except ValueError:
            return None, f"{field_name}必须是数字"
    return num, None


def _parse_salary_upload(http):
    length = int(http.headers.get("Content-Length", 0) or 0)
    if length <= 0:
        return None, "上传文件不能为空"
    if length > MAX_UPLOAD_BYTES:
        return None, "上传文件不能超过10MB"
    content_type = http.headers.get("Content-Type", "")
    if not content_type.startswith("multipart/form-data"):
        return None, "请使用 multipart/form-data 上传文件"
    form = cgi.FieldStorage(
        fp=http.rfile,
        headers=http.headers,
        environ={
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": content_type,
            "CONTENT_LENGTH": str(length),
        },
    )
    field = None
    for key in ("file", "xlsx", "csv", "upload"):
        if key in form:
            field = form[key]
            break
    if isinstance(field, list):
        field = field[0] if field else None
    if field is None or not getattr(field, "file", None):
        return None, "请上传字段名为 file 的 xlsx/csv 文件"
    filename = (getattr(field, "filename", "") or "").strip()
    lower = filename.lower()
    if lower and not (lower.endswith(".xlsx") or lower.endswith(".csv")):
        return None, "只支持 .xlsx 或 .csv 文件"
    data = field.file.read()
    if not data:
        return None, "上传文件不能为空"
    fields = {}
    for key in form.keys():
        if key in ("file", "xlsx", "csv", "upload"):
            continue
        item = form[key]
        if isinstance(item, list):
            item = item[0] if item else None
        if item is not None and not getattr(item, "filename", ""):
            fields[key] = _text(getattr(item, "value", ""))
    return {"filename": filename, "data": data, "fields": fields}, ""


def _csv_text(data):
    for enc in ("utf-8-sig", "gb18030", "gbk"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="ignore")


def _rows_from_upload(upload):
    filename = (upload.get("filename") or "").lower()
    data = upload.get("data") or b""
    if filename.endswith(".csv"):
        reader = csv.reader(io.StringIO(_csv_text(data)))
        return [row for row in reader]
    wb = load_workbook(BytesIO(data), data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = []
    for row in ws.iter_rows(values_only=True):
        rows.append(list(row))
    return rows


def _is_blank_row(values):
    return all(_text(v) == "" for v in values)


def _header_index(headers):
    return {_text(h).replace(" ", ""): idx for idx, h in enumerate(headers)}


def _cell(row, header_map, *names):
    for name in names:
        idx = header_map.get(name.replace(" ", ""))
        if idx is not None and idx < len(row):
            return row[idx]
    return ""


def _campus_lookup(http):
    campuses = [c.get("name") for c in http.store.get_campuses_config().get("campuses", []) if c.get("status") == "active"]
    aliases = http.store.cfg.get("campus_aliases", {}) or {}
    lookup = {c: c for c in campuses if c}
    for alias, official in aliases.items():
        if official in lookup:
            lookup[alias] = official
    return lookup


def _normalize_campus_value(value, lookup):
    text = _text(value)
    return lookup.get(text, text)


def _resolve_staff(conn, name, campus):
    name = _text(name)
    campus = _text(campus)
    if not name:
        return None, "姓名不能为空"
    if campus:
        staff = _find_staff(conn, name, campus)
        if staff:
            return staff, ""
        return None, f"未找到在职人员：{campus} {name}"
    rows = conn.execute(
        """
        SELECT id, name, campus, position, role, status,
               base_salary, per_session_rate, commission_rate, coach_level,
               performance_salary, performance_pay_cycle
        FROM staff_members
        WHERE name=?
        """,
        (name,),
    ).fetchall()
    rows = [dict(r) for r in rows if _is_active_staff(r["status"])]
    if not rows:
        return None, f"未找到在职人员：{name}"
    if len(rows) > 1:
        campuses = "、".join(r["campus"] for r in rows)
        return None, f"姓名重复，请填写校区：{name}（{campuses}）"
    return rows[0], ""


def _ensure_draft_salary_row(conn, month, staff):
    status = _summary_status(conn, month, staff["name"], staff["campus"])
    if status in ("confirmed", "locked"):
        return False, f"已复核或锁定，不能导入：{staff['campus']} {staff['name']}"
    existing = conn.execute(
        "SELECT id FROM monthly_salary_summary WHERE month=? AND name=? AND campus=?",
        (month, staff["name"], staff["campus"]),
    ).fetchone()
    if not existing:
        _compute_staff_row(conn, month, staff)
    return True, ""


def _send_salary_template(http, wb, filename):
    bio = BytesIO()
    wb.save(bio)
    data = bio.getvalue()
    http.send_response(200)
    http.send_header("Content-Type", XLSX_CONTENT_TYPE)
    http.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(filename)}")
    http.send_header("Content-Length", str(len(data)))
    http.end_headers()
    http.wfile.write(data)


def _append_headers(ws, headers):
    ws.append(headers)
    ws.freeze_panes = "A2"
    for idx, header in enumerate(headers, 1):
        ws.cell(row=1, column=idx).font = ws.cell(row=1, column=idx).font.copy(bold=True)
        ws.column_dimensions[chr(64 + idx)].width = max(12, min(22, len(header) * 2))


def _diff_item(row):
    system_payable = float(row["current_system_payable"] if "current_system_payable" in row.keys() and row["current_system_payable"] is not None else row["system_payable"] or 0)
    manual_payable = float(row["manual_payable"] or 0)
    diff = round(system_payable - manual_payable, 2)
    return {
        "month": row["month"],
        "name": row["name"],
        "campus": row["campus"],
        "manual_payable": manual_payable,
        "system_payable": round(system_payable, 2),
        "diff": diff,
        "abs_diff": abs(diff),
        "manual_base": float(row["manual_base"] or 0),
        "manual_commission": float(row["manual_commission"] or 0),
        "manual_session_fee": float(row["manual_session_fee"] or 0),
        "manual_deduction": float(row["manual_deduction"] or 0),
        "manual_note": row["manual_note"] or "",
        "imported_by": row["imported_by"] or "",
        "imported_at": row["imported_at"] or "",
    }


def _target_month_locked(month):
    try:
        with _connect_jingrui() as conn:
            row = conn.execute(
                "SELECT locked FROM target_month_locks WHERE month=?",
                (month,),
            ).fetchone()
        return bool(row and row["locked"])
    except Exception:
        return False


def _salary_precheck(conn, month):
    checks = []
    blockers = []

    locked = _target_month_locked(month)
    checks.append({
        "key": "target_month_locked",
        "label": "目标月份已锁定",
        "passed": locked,
        "detail": "目标锁定后再复核薪酬，避免复核期间目标被无痕改动。",
    })
    if not locked:
        blockers.append("目标月份未锁定")

    blocking_issues = get_salary_blocking_issues(month, "")
    issue_counts = {}
    for issue in blocking_issues:
        severity = issue.get("severity") or ""
        issue_counts[severity] = issue_counts.get(severity, 0) + 1
    issue_total = sum(issue_counts.values())
    checks.append({
        "key": "quality_issues",
        "label": "高/中风险数据问题已处理",
        "passed": issue_total == 0,
        "detail": f"open 高风险 {issue_counts.get('high', 0)} 条，中风险 {issue_counts.get('medium', 0)} 条。",
    })
    if issue_total:
        blockers.append(f"仍有 {issue_total} 条高/中风险数据问题未处理")

    grouped_blockers = {}
    for issue in blocking_issues:
        key = (
            issue.get("severity") or "",
            issue.get("issue_type") or "",
            issue.get("campus") or "未分校区",
        )
        grouped_blockers[key] = grouped_blockers.get(key, 0) + 1
    quality_blockers = [
        {
            "severity": severity,
            "issue_type": issue_type,
            "campus": campus,
            "count": count,
        }
        for (severity, issue_type, campus), count in sorted(
            grouped_blockers.items(),
            key=lambda item: (
                0 if item[0][0] == "high" else 1 if item[0][0] == "medium" else 2,
                -item[1],
            ),
        )[:12]
    ]

    missing_reason = conn.execute(
        """
        SELECT COUNT(*) AS c
        FROM salary_manual_adjustments
        WHERE month=?
          AND voided_at IS NULL
          AND TRIM(COALESCE(reason,''))=''
        """,
        (month,),
    ).fetchone()["c"]
    checks.append({
        "key": "deduction_reasons",
        "label": "手动扣款原因完整",
        "passed": int(missing_reason or 0) == 0,
        "detail": f"缺少原因的生效扣款 {int(missing_reason or 0)} 条。",
    })
    if missing_reason:
        blockers.append(f"有 {int(missing_reason)} 条手动扣款缺少原因")

    draft_count = conn.execute(
        """
        SELECT COUNT(*) AS c FROM monthly_salary_summary
        WHERE month=? AND status='draft'
        """,
        (month,),
    ).fetchone()["c"]
    checks.append({
        "key": "salary_rows",
        "label": "薪酬草稿已生成",
        "passed": int(draft_count or 0) > 0,
        "detail": f"当前可复核草稿 {int(draft_count or 0)} 条。",
    })
    if not draft_count:
        blockers.append("当前月份没有可复核薪酬草稿")

    return {
        "success": True,
        "month": month,
        "passed": not blockers,
        "blockers": blockers,
        "quality_blockers": quality_blockers,
        "checks": checks,
    }


@register_route("GET", "/api/salary/precheck")
def salary_precheck(http, params):
    month = _valid_month((params.get("month") or [""])[0])
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return
    with _connect_reports() as conn:
        result = _salary_precheck(conn, month)
    http.send_json(result)


@register_route("GET", "/api/salary/manual-deductions")
def list_manual_deductions(http, params):
    month = _valid_month((params.get("month") or [""])[0])
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return
    name = ((params.get("name") or [""])[0] or "").strip()
    campus = ((params.get("campus") or [""])[0] or "").strip()
    sql = """
        SELECT * FROM salary_manual_adjustments
        WHERE month=?
    """
    args = [month]
    if name:
        sql += " AND name=?"
        args.append(name)
    if campus:
        sql += " AND campus=?"
        args.append(campus)
    sql += " ORDER BY id DESC LIMIT 200"
    with _connect_reports() as conn:
        rows = conn.execute(sql, args).fetchall()
    http.send_json({
        "success": True,
        "month": month,
        "items": [_adjustment_to_item(r) for r in rows],
    })


@register_route("POST", "/api/salary/manual-deduction", required_role="platform_console")
def add_manual_deduction(http, body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    body = body or {}
    month = _valid_month(body.get("month"))
    name = (body.get("name") or "").strip()
    campus = (body.get("campus") or "").strip()
    reason = (body.get("reason") or "").strip()
    note = (body.get("note") or "").strip()
    try:
        amount = round(float(body.get("amount") or 0), 2)
    except (TypeError, ValueError):
        amount = 0.0
    if not month or not name or not campus:
        http.send_json({"success": False, "error": "month、name、campus 必填"}, status=400)
        return
    if amount <= 0:
        http.send_json({"success": False, "error": "扣款金额必须大于 0"}, status=400)
        return
    if not reason:
        http.send_json({"success": False, "error": "扣款原因必填"}, status=400)
        return

    actor_name, actor_source = _actor_from_http(http)
    now = _now_text()
    with _connect_reports() as conn:
        if _summary_status(conn, month, name, campus) in ("confirmed", "locked"):
            http.send_json({"success": False, "error": "已复核或锁定的薪酬不能新增扣款"}, status=409)
            return
        if not _find_staff_for_month(conn, month, name, campus):
            http.send_json({"success": False, "error": "未找到在职人员"}, status=404)
            return
        cur = conn.execute(
            """
            INSERT INTO salary_manual_adjustments
            (month, name, campus, amount, reason, note, actor_name, actor_source, created_at)
            VALUES (?,?,?,?,?,?,?,?,?)
            """,
            (month, name, campus, amount, reason, note, actor_name, actor_source, now),
        )
        summary = _recompute_one_salary(conn, month, name, campus)
        conn.commit()
        row = conn.execute("SELECT * FROM salary_manual_adjustments WHERE id=?", (cur.lastrowid,)).fetchone()
    http.send_json({"success": True, "item": _adjustment_to_item(row), "summary": summary})


@register_route("POST", "/api/salary/manual-deduction/void", required_role="platform_console")
def void_manual_deduction(http, body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    body = body or {}
    try:
        adjust_id = int(body.get("id") or 0)
    except (TypeError, ValueError):
        adjust_id = 0
    if adjust_id <= 0:
        http.send_json({"success": False, "error": "id 必填"}, status=400)
        return
    note = (body.get("note") or "").strip()
    actor_name, _actor_source = _actor_from_http(http)
    now = _now_text()
    with _connect_reports() as conn:
        row = conn.execute("SELECT * FROM salary_manual_adjustments WHERE id=?", (adjust_id,)).fetchone()
        if not row:
            http.send_json({"success": False, "error": "未找到扣款记录"}, status=404)
            return
        if row["voided_at"]:
            http.send_json({"success": False, "error": "该扣款已撤销"}, status=409)
            return
        month, name, campus = row["month"], row["name"], row["campus"]
        if _summary_status(conn, month, name, campus) in ("confirmed", "locked"):
            http.send_json({"success": False, "error": "已复核或锁定的薪酬不能撤销扣款"}, status=409)
            return
        conn.execute(
            """
            UPDATE salary_manual_adjustments
            SET voided_at=?, voided_by=?, void_note=?
            WHERE id=?
            """,
            (now, actor_name, note, adjust_id),
        )
        summary = _recompute_one_salary(conn, month, name, campus)
        conn.commit()
        updated = conn.execute("SELECT * FROM salary_manual_adjustments WHERE id=?", (adjust_id,)).fetchone()
    http.send_json({"success": True, "item": _adjustment_to_item(updated), "summary": summary})


def _assert_self_or_console(http, name):
    if hasattr(http, "role_ok") and http.role_ok("platform_console"):
        return True
    session = http.wecom_session() if hasattr(http, "wecom_session") else None
    if not session:
        return True
    session_name = (session.get("name") or "").strip()
    if session_name and session_name != (name or "").strip():
        http.send_json({"success": False, "error": "只能查看本人薪酬明细"}, status=403)
        return False
    return True


@register_route("GET", "/api/salary/session-fee-detail")
def salary_session_fee_detail(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    name = ((params.get("name") or [""])[0] or "").strip()
    campus = ((params.get("campus") or [""])[0] or "").strip()
    if not name or not campus:
        http.send_json({"success": False, "error": "name 与 campus 必填"}, status=400)
        return
    if not _assert_self_or_console(http, name):
        return
    with _connect_reports() as conn:
        staff = _find_staff_for_month(conn, month, name, campus)
        if not staff:
            http.send_json({"success": False, "error": "未找到在职人员"}, status=404)
            return
        detail = _session_fee_detail(conn, month, campus, name, staff)
    detail["success"] = True
    detail["name"] = name
    detail["campus"] = campus
    http.send_json(detail)


@register_route("GET", "/api/salary/preview")
def salary_preview(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    name = ((params.get("name") or [""])[0] or "").strip()
    campus = ((params.get("campus") or [""])[0] or "").strip()
    if not name or not campus:
        http.send_json({"success": False, "error": "name 与 campus 必填"}, status=400)
        return
    if not _assert_self_or_console(http, name):
        return

    with _connect_reports() as conn:
        staff = _find_staff_for_month(conn, month, name, campus)
        if not staff:
            http.send_json({"success": False, "error": "未找到在职人员"}, status=404)
            return
        preview = _compute_salary_values(conn, month, staff, attendance_deduction=0.0)

    today = datetime.now().strftime("%Y-%m-%d")
    preview["success"] = True
    preview["note"] = f"截止 {today} 累计预估，月底结算为准"
    http.send_json(preview)


@register_route("POST", "/api/salary/staff-salary", required_role="platform_console")
def patch_staff_salary(http, body):
    """更新 staff_members 底薪/课时单价（不写 roster.json）。"""
    data = body or {}
    name = (data.get("name") or "").strip()
    campus = (data.get("campus") or "").strip()
    updates = {}
    if "base_salary" in data:
        try:
            updates["base_salary"] = int(data["base_salary"] or 0)
        except (TypeError, ValueError):
            http.send_json({"success": False, "error": "base_salary 须为整数"}, status=400)
            return
    if "per_session_rate" in data:
        try:
            updates["per_session_rate"] = int(data["per_session_rate"] or 0)
        except (TypeError, ValueError):
            http.send_json({"success": False, "error": "per_session_rate 须为整数"}, status=400)
            return
    if not name or not campus or not updates:
        http.send_json({"success": False, "error": "缺少必要字段"}, status=400)
        return

    fields = ", ".join(f"{k}=?" for k in updates)
    values = list(updates.values()) + [_now_text(), name, campus]
    with _connect_reports() as conn:
        before = conn.execute(
            "SELECT * FROM staff_members WHERE name=? AND campus=?",
            (name, campus),
        ).fetchone()
        res = conn.execute(
            f"UPDATE staff_members SET {fields}, updated_at=? WHERE name=? AND campus=?",
            values,
        )
        if res.rowcount == 0:
            http.send_json({"success": False, "error": "未找到人员"}, status=404)
            return
        _record_salary_field_changes(http, conn, name, campus, before, updates)
        conn.commit()
    http.send_json({"success": True})


@register_route("POST", "/api/salary/calculate", required_role="platform_console")
def calculate_salary(http, body):
    month = _valid_month((body or {}).get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return

    summary = []
    skipped = 0
    with _connect_reports() as conn:
        staff_list = _list_active_staff(conn)
        for staff in staff_list:
            item = _compute_staff_row(conn, month, staff)
            if item:
                summary.append(item)
            else:
                skipped += 1
        conn.commit()

    http.send_json({
        "success": True,
        "month": month,
        "count": len(summary),
        "skipped_locked": skipped,
        "summary": summary,
    })


@register_route("GET", "/api/salary/summary")
def get_salary_summary(http, params):
    month = _valid_month((params.get("month") or [""])[0])
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return

    with _connect_reports() as conn:
        items = _fetch_summary_rows(conn, month)

    groups_map = {}
    for it in items:
        campus = it.get("campus") or "未分校区"
        groups_map.setdefault(campus, []).append(it)

    groups = [
        {"campus": campus, "items": groups_map[campus]}
        for campus in sorted(groups_map.keys())
    ]

    http.send_json({
        "success": True,
        "month": month,
        "count": len(items),
        "groups": groups,
        "items": items,
    })


@register_route("POST", "/api/salary/confirm", required_role="platform_console")
def confirm_salary(http, body):
    body = body or {}
    month = _valid_month(body.get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填"}, status=400)
        return

    items = body.get("items")
    if not items:
        name = (body.get("name") or "").strip()
        campus = (body.get("campus") or "").strip()
        if not name or not campus:
            http.send_json({"success": False, "error": "需提供 items 或 name+campus"}, status=400)
            return
        items = [{"name": name, "campus": campus}]

    now = _now_text()
    updated = 0
    with _connect_reports() as conn:
        precheck = _salary_precheck(conn, month)
        if not precheck["passed"]:
            _audit_salary_action(http, "salary_confirm_blocked", month, success=False, error=";".join(precheck.get("blockers") or []), extra={"blockers": precheck.get("blockers") or []})
            http.send_json(precheck, status=409)
            return
        for it in items:
            name = (it.get("name") or "").strip()
            campus = (it.get("campus") or "").strip()
            if not name or not campus:
                continue
            res = conn.execute(
                """
                UPDATE monthly_salary_summary
                SET status='confirmed', updated_at=?
                WHERE month=? AND name=? AND campus=? AND status='draft'
                """,
                (now, month, name, campus),
            )
            updated += res.rowcount
        conn.commit()
    _audit_salary_action(http, "salary_confirm", month, success=True, extra={"updated": updated})

    http.send_json({"success": True, "month": month, "updated": updated})


@register_route("POST", "/api/salary/lock", required_role="platform_console")
def lock_salary(http, body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    body = body or {}
    month = _valid_month(body.get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填"}, status=400)
        return

    now = _now_text()
    with _connect_reports() as conn:
        precheck = _salary_precheck(conn, month)
        if not precheck["passed"]:
            _audit_salary_action(http, "salary_lock_blocked", month, success=False, error=";".join(precheck.get("blockers") or []), extra={"blockers": precheck.get("blockers") or []})
            http.send_json(precheck, status=409)
            return
        res = conn.execute(
            """
            UPDATE monthly_salary_summary
            SET status='locked', updated_at=?
            WHERE month=? AND status='confirmed'
            """,
            (now, month),
        )
        conn.commit()
    _audit_salary_action(http, "salary_lock", month, success=True, extra={"updated": res.rowcount})
    http.send_json({"success": True, "month": month, "updated": res.rowcount})


@register_route("GET", "/api/salary/import-template", required_role="platform_console")
def export_salary_import_template(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    kind = ((params.get("kind") or ["attendance"])[0] or "attendance").strip()
    with _connect_reports() as conn:
        rows = _fetch_summary_rows(conn, month)

    wb = Workbook()
    ws = wb.active
    if kind == "manual":
        ws.title = "人工核算对账"
        _append_headers(ws, MANUAL_PAYROLL_HEADERS)
        for r in rows:
            ws.append([
                month, r.get("campus"), r.get("name"), round(float(r.get("total_payable") or 0), 2),
                "", "", "", "", "", "",
            ])
        _send_salary_template(http, wb, f"人工核算对账模板_{month}.xlsx")
        return
    if kind == "satisfaction":
        ws.title = "满意度得分"
        _append_headers(ws, SATISFACTION_IMPORT_HEADERS)
        for r in rows:
            ws.append([month, r.get("campus"), r.get("name"), "", ""])
        _send_salary_template(http, wb, f"满意度得分导入模板_{month}.xlsx")
        return

    ws.title = "考勤扣款"
    _append_headers(ws, ATTENDANCE_IMPORT_HEADERS)
    for r in rows:
        ws.append([
            month, r.get("campus"), r.get("name"),
            round(float(r.get("attendance_deduction") or 0), 2),
            r.get("attendance_note") or "",
        ])
    _send_salary_template(http, wb, f"考勤扣款导入模板_{month}.xlsx")


@register_route("POST", "/api/salary/import-attendance", required_role="platform_console", raw_body=True)
def import_attendance_deductions(http, _body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    upload, err = _parse_salary_upload(http)
    if err:
        http.send_json({"success": False, "error": err, "imported": 0, "skipped": 0, "errors": []}, status=400)
        return
    fallback_month = _valid_month((upload.get("fields") or {}).get("month"))
    lookup = _campus_lookup(http)
    errors = []
    skipped = []
    imported = 0
    try:
        rows = _rows_from_upload(upload)
    except Exception as exc:
        http.send_json({"success": False, "error": f"文件解析失败：{exc}", "imported": 0, "skipped": 0, "errors": []}, status=400)
        return
    if not rows:
        http.send_json({"success": False, "error": "文件没有可导入的数据", "imported": 0, "skipped": 0, "errors": []}, status=400)
        return

    headers = rows[0]
    header_map = _header_index(headers)
    actor_name, actor_source = _actor_from_http(http)
    now = _now_text()
    result_month = fallback_month or ""
    with _connect_reports() as conn:
        for row_idx, row in enumerate(rows[1:], 2):
            if _is_blank_row(row):
                continue
            month = _clean_month(_cell(row, header_map, "月份", "月份（YYYY-MM）")) or fallback_month
            if not month:
                errors.append({"row": row_idx, "reason": "月份格式错误，应为 2026-06"})
                continue
            if not result_month:
                result_month = month
            name = _text(_cell(row, header_map, "姓名", "员工姓名"))
            campus = _normalize_campus_value(_cell(row, header_map, "校区", "部门", "所在部门"), lookup)
            amount, reason = _number(
                _cell(row, header_map, "考勤扣款", "扣款金额", "钉钉扣款", "金额"),
                "考勤扣款",
                allow_blank=False,
            )
            if reason:
                errors.append({"row": row_idx, "reason": reason})
                continue
            if amount < 0:
                errors.append({"row": row_idx, "reason": "考勤扣款不能为负数"})
                continue
            note = _text(_cell(row, header_map, "考勤说明", "备注", "说明", "异常说明"))
            staff, staff_err = _resolve_staff(conn, name, campus)
            if staff_err:
                errors.append({"row": row_idx, "reason": staff_err})
                continue
            ok, skip_reason = _ensure_draft_salary_row(conn, month, staff)
            if not ok:
                skipped.append({"row": row_idx, "reason": skip_reason})
                continue
            conn.execute(
                """
                UPDATE monthly_salary_summary
                SET attendance_deduction=?, attendance_note=?, updated_at=?
                WHERE month=? AND name=? AND campus=? AND status='draft'
                """,
                (round(float(amount or 0), 2), note, now, month, staff["name"], staff["campus"]),
            )
            _recompute_one_salary(conn, month, staff["name"], staff["campus"])
            imported += 1
        conn.commit()
    _audit_salary_action(http, "salary_attendance_import", fallback_month or "", success=True, extra={
        "imported": imported, "skipped": len(skipped), "errors": len(errors),
        "actor_name": actor_name, "actor_source": actor_source,
    })
    http.send_json({"success": True, "imported": imported, "skipped": len(skipped), "skipped_items": skipped, "errors": errors})


@register_route("POST", "/api/salary/import-satisfaction", required_role="platform_console", raw_body=True)
def import_satisfaction_scores(http, _body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    upload, err = _parse_salary_upload(http)
    if err:
        http.send_json({"success": False, "error": err, "imported": 0, "skipped": 0, "errors": []}, status=400)
        return
    fallback_month = _valid_month((upload.get("fields") or {}).get("month"))
    lookup = _campus_lookup(http)
    errors = []
    skipped = []
    imported = 0
    try:
        rows = _rows_from_upload(upload)
    except Exception as exc:
        http.send_json({"success": False, "error": f"文件解析失败：{exc}", "imported": 0, "skipped": 0, "errors": []}, status=400)
        return
    if not rows:
        http.send_json({"success": False, "error": "文件没有可导入的数据", "imported": 0, "skipped": 0, "errors": []}, status=400)
        return

    headers = rows[0]
    header_map = _header_index(headers)
    actor_name, actor_source = _actor_from_http(http)
    now = _now_text()
    result_month = fallback_month or ""
    with _connect_reports() as conn:
        for row_idx, row in enumerate(rows[1:], 2):
            if _is_blank_row(row):
                continue
            month = _clean_month(_cell(row, header_map, "月份", "月份（YYYY-MM）")) or fallback_month
            if not month:
                errors.append({"row": row_idx, "reason": "月份格式错误，应为 2026-06"})
                continue
            if not result_month:
                result_month = month
            name = _text(_cell(row, header_map, "姓名", "员工姓名"))
            campus = _normalize_campus_value(_cell(row, header_map, "校区", "部门", "所在部门"), lookup)
            score_raw = _cell(row, header_map, "满意度得分", "满意度", "得分", "分数")
            score, reason = _number(score_raw, "满意度得分", allow_blank=False)
            if reason:
                errors.append({"row": row_idx, "reason": reason})
                continue
            if score < 0 or score > 100:
                errors.append({"row": row_idx, "reason": "满意度得分须在 0–100 之间"})
                continue
            note = _text(_cell(row, header_map, "备注", "说明", "审计说明"))
            staff, staff_err = _resolve_staff(conn, name, campus)
            if staff_err:
                errors.append({"row": row_idx, "reason": staff_err})
                continue
            ok, skip_reason = _ensure_draft_salary_row(conn, month, staff)
            if not ok:
                skipped.append({"row": row_idx, "reason": skip_reason})
                continue
            conn.execute(
                """
                INSERT INTO salary_satisfaction_scores
                (month, campus, name, score, note, actor_name, actor_source, imported_at)
                VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(month, campus, name) DO UPDATE SET
                  score=excluded.score,
                  note=excluded.note,
                  actor_name=excluded.actor_name,
                  actor_source=excluded.actor_source,
                  imported_at=excluded.imported_at
                """,
                (month, staff["campus"], staff["name"], round(float(score), 2), note, actor_name, actor_source, now),
            )
            _recompute_one_salary(conn, month, staff["name"], staff["campus"])
            imported += 1
        conn.commit()
    _audit_salary_action(http, "salary_satisfaction_import", fallback_month or "", success=True, extra={
        "imported": imported, "skipped": len(skipped), "errors": len(errors),
        "actor_name": actor_name, "actor_source": actor_source,
    })
    http.send_json({"success": True, "imported": imported, "skipped": len(skipped), "skipped_items": skipped, "errors": errors})


@register_route("POST", "/api/salary/import-manual-payroll", required_role="platform_console", raw_body=True)
def import_manual_payroll_compare(http, _body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    upload, err = _parse_salary_upload(http)
    if err:
        http.send_json({"success": False, "error": err, "imported": 0, "errors": []}, status=400)
        return
    fallback_month = _valid_month((upload.get("fields") or {}).get("month"))
    lookup = _campus_lookup(http)
    errors = []
    imported = 0
    try:
        rows = _rows_from_upload(upload)
    except Exception as exc:
        http.send_json({"success": False, "error": f"文件解析失败：{exc}", "imported": 0, "errors": []}, status=400)
        return
    if not rows:
        http.send_json({"success": False, "error": "文件没有可导入的数据", "imported": 0, "errors": []}, status=400)
        return

    headers = rows[0]
    header_map = _header_index(headers)
    actor_name, actor_source = _actor_from_http(http)
    now = _now_text()
    result_month = fallback_month or ""
    with _connect_reports() as conn:
        for row_idx, row in enumerate(rows[1:], 2):
            if _is_blank_row(row):
                continue
            month = _clean_month(_cell(row, header_map, "月份", "月份（YYYY-MM）")) or fallback_month
            if not month:
                errors.append({"row": row_idx, "reason": "月份格式错误，应为 2026-06"})
                continue
            if not result_month:
                result_month = month
            name = _text(_cell(row, header_map, "姓名", "员工姓名"))
            campus = _normalize_campus_value(_cell(row, header_map, "校区", "部门", "所在部门"), lookup)
            manual_payable, reason = _number(_cell(row, header_map, "人工应发", "人工应发合计", "应发合计", "手工应发"), "人工应发", allow_blank=False)
            if reason:
                errors.append({"row": row_idx, "reason": reason})
                continue
            staff, staff_err = _resolve_staff(conn, name, campus)
            if staff_err:
                errors.append({"row": row_idx, "reason": staff_err})
                continue
            summary = conn.execute(
                """
                SELECT total_payable FROM monthly_salary_summary
                WHERE month=? AND name=? AND campus=?
                """,
                (month, staff["name"], staff["campus"]),
            ).fetchone()
            if not summary:
                errors.append({"row": row_idx, "reason": f"请先生成薪酬草稿：{staff['campus']} {staff['name']}"})
                continue
            manual_base, _ = _number(_cell(row, header_map, "人工底薪", "底薪"), "人工底薪")
            manual_commission, _ = _number(_cell(row, header_map, "人工提成", "提成"), "人工提成")
            manual_session_fee, _ = _number(_cell(row, header_map, "人工课时费", "课时费"), "人工课时费")
            manual_deduction, _ = _number(_cell(row, header_map, "人工扣款", "扣款"), "人工扣款")
            system_payable = round(float(summary["total_payable"] or 0), 2)
            diff = round(system_payable - float(manual_payable or 0), 2)
            note = _text(_cell(row, header_map, "备注", "说明", "差异说明"))
            conn.execute(
                """
                INSERT INTO salary_manual_payroll_compare
                (month, name, campus, manual_payable, manual_base, manual_commission,
                 manual_session_fee, manual_deduction, manual_note, system_payable,
                 diff, imported_by, actor_source, imported_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(month, name, campus) DO UPDATE SET
                  manual_payable=excluded.manual_payable,
                  manual_base=excluded.manual_base,
                  manual_commission=excluded.manual_commission,
                  manual_session_fee=excluded.manual_session_fee,
                  manual_deduction=excluded.manual_deduction,
                  manual_note=excluded.manual_note,
                  system_payable=excluded.system_payable,
                  diff=excluded.diff,
                  imported_by=excluded.imported_by,
                  actor_source=excluded.actor_source,
                  imported_at=excluded.imported_at
                """,
                (
                    month, staff["name"], staff["campus"], round(float(manual_payable or 0), 2),
                    manual_base, manual_commission, manual_session_fee, manual_deduction,
                    note, system_payable, diff, actor_name, actor_source, now,
                ),
            )
            imported += 1
        conn.commit()
        diffs = _manual_payroll_diff_rows(conn, result_month)
    _audit_salary_action(http, "salary_manual_payroll_import", result_month or fallback_month or "", success=True, extra={
        "imported": imported, "errors": len(errors), "actor_name": actor_name, "actor_source": actor_source,
    })
    http.send_json({"success": True, "imported": imported, "errors": errors, **diffs})


def _manual_payroll_diff_rows(conn, month):
    if not month:
        return {"month": "", "count": 0, "matched": 0, "diff_count": 0, "total_abs_diff": 0, "items": []}
    rows = conn.execute(
        """
        SELECT c.*, s.total_payable AS current_system_payable
        FROM salary_manual_payroll_compare c
        LEFT JOIN monthly_salary_summary s
          ON s.month=c.month AND s.name=c.name AND s.campus=c.campus
        WHERE c.month=?
        ORDER BY ABS(COALESCE(s.total_payable, c.system_payable, 0) - c.manual_payable) DESC,
                 c.campus, c.name
        """,
        (month,),
    ).fetchall()
    items = [_diff_item(r) for r in rows]
    diff_items = [x for x in items if x["abs_diff"] > 1]
    return {
        "month": month,
        "count": len(items),
        "matched": len(items) - len(diff_items),
        "diff_count": len(diff_items),
        "total_abs_diff": round(sum(x["abs_diff"] for x in items), 2),
        "items": items,
    }


@register_route("GET", "/api/salary/manual-payroll-diffs")
def get_manual_payroll_diffs(http, params):
    month = _valid_month((params.get("month") or [""])[0])
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return
    with _connect_reports() as conn:
        result = _manual_payroll_diff_rows(conn, month)
    result["success"] = True
    http.send_json(result)


@register_route("GET", "/api/salary/export")
def export_salary_csv(http, params):
    month = _valid_month((params.get("month") or [""])[0])
    if not month:
        http.send_json({"success": False, "error": "month 必填，格式 YYYY-MM"}, status=400)
        return

    with _connect_reports() as conn:
        rows = conn.execute(
            """
            SELECT s.*, sm.id AS staff_id, sm.position
            FROM monthly_salary_summary s
            LEFT JOIN staff_members sm
              ON sm.name=s.name AND sm.campus=s.campus
            WHERE s.month=?
            ORDER BY s.campus, s.name
            """,
            (month,),
        ).fetchall()

    headers = [
        "月份", "员工编号", "姓名", "校区", "岗位", "底薪", "课时费",
        "新签提成", "续费提成", "提成合计", "考勤扣款", "考勤说明", "手动扣款", "扣款说明", "应发合计",
    ]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for r in rows:
        writer.writerow([
            r["month"],
            r["staff_id"] or "",
            r["name"],
            r["campus"],
            r["position"] or "",
            r["base_salary"] or 0,
            round(float(r["session_fee"] or 0), 2),
            round(float(r["new_sign_commission"] or 0), 2),
            round(float(r["renew_commission"] or 0), 2),
            round(float(r["total_commission"] or 0), 2),
            round(float(r["attendance_deduction"] or 0), 2),
            r["attendance_note"] if "attendance_note" in r.keys() else "",
            round(float(r["manual_deduction"] if "manual_deduction" in r.keys() else 0), 2),
            r["deduction_note"] if "deduction_note" in r.keys() else "",
            round(float(r["total_payable"] or 0), 2),
        ])

    content = ("\ufeff" + buf.getvalue()).encode("utf-8")
    filename = f"salary_{month}.csv"
    http.send_response(200)
    http.send_header("Content-Type", "text/csv; charset=utf-8")
    http.send_header("Content-Disposition", f'attachment; filename="{filename}"')
    http.send_header("Content-Length", str(len(content)))
    http.end_headers()
    http.wfile.write(content)
