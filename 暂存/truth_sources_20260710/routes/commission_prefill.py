"""月度提佣提报 · 小麦数据预填（只读本地同步表）。"""

from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from route_table import register_route

from .commission_report import (
    _assert_principal_self,
    _connect,
    _hq_allowed,
    _parse_month,
)
from lib.runtime_truth import jingrui_db_path
from tools.db_tenant import env_tid

STALE_HOURS = 48
EXCLUDED_STATES = frozenset({"ARREARS", "DISCARD", "CANCEL"})


def _month_window(month: str) -> tuple[str, str]:
    y, m = map(int, month.split("-"))
    if m == 12:
        nxt = f"{y + 1}-01-01"
    else:
        nxt = f"{y}-{m + 1:02d}-01"
    return f"{month}-01", nxt


def _infer_role(position: str | None, role: str | None) -> str:
    pos = (position or "").strip()
    r = (role or "").strip().lower()
    if r == "principal" or "校长" in pos:
        return "principal"
    if "主管" in pos:
        return "supervisor"
    if r == "consult" or "顾问" in pos or "教务" in pos:
        return "consult"
    return "coach"


def _is_principal_staff(position: str | None, role: str | None) -> bool:
    return _infer_role(position, role) == "principal"


def _owner_from_trade(raw_json: str) -> str | None:
    try:
        data = json.loads(raw_json or "{}")
    except Exception:
        return None
    owners = data.get("businessOwners") or []
    for o in owners:
        if (o.get("roleType") or "") == "MAIN" and o.get("ownerName"):
            return str(o["ownerName"]).strip()
    for o in owners:
        if o.get("ownerName"):
            return str(o["ownerName"]).strip()
    return None


def _schedule_id(raw_json: str, fallback: str) -> str:
    try:
        data = json.loads(raw_json or "{}")
    except Exception:
        return fallback
    sid = data.get("scheduleId")
    if sid:
        return str(sid)
    return fallback


def _teachers_from_roll(row: sqlite3.Row) -> list[str]:
    names = [t.strip() for t in (row["teacher_names"] or "").split(",") if t.strip()]
    if names:
        return names
    try:
        data = json.loads(row["raw_json"] or "{}")
        return [t.get("name", "").strip() for t in data.get("classTeachers") or [] if t.get("name")]
    except Exception:
        return []


def _latest_sync_meta(conn: sqlite3.Connection) -> tuple[str | None, bool]:
    row = conn.execute(
        "SELECT finished_at FROM xiaomai_sync_runs WHERE status='success' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if not row or not row["finished_at"]:
        return None, True
    finished = row["finished_at"]
    try:
        ts = datetime.fromisoformat(finished.replace("Z", "+00:00").split("+")[0])
    except Exception:
        return finished, True
    stale = datetime.now() - ts > timedelta(hours=STALE_HOURS)
    return finished, stale


def _prior_paid_students(conn: sqlite3.Connection, month_start: str) -> set[str]:
    rows = conn.execute(
        """
        SELECT DISTINCT student_id FROM xiaomai_trades
        WHERE business_type='SIGN_UP' AND business_state='PAID'
          AND create_date < ? AND student_id IS NOT NULL AND student_id != ''
        """,
        (month_start,),
    ).fetchall()
    return {r["student_id"] for r in rows}


def _refund_owner_map(conn: sqlite3.Connection, campus: str, month_start: str, month_end: str) -> dict[str, str]:
    """student_id -> owner for refunds in month (回溯最近 PAID 签单归属人)."""
    refunds = conn.execute(
        """
        SELECT student_id, create_date FROM xiaomai_trades
        WHERE campus=? AND business_type='REFUND_COURSE' AND business_state='PAID'
          AND create_date >= ? AND create_date < ?
          AND student_id IS NOT NULL AND student_id != ''
        """,
        (campus, month_start, month_end),
    ).fetchall()
    out: dict[str, str] = {}
    for rf in refunds:
        sid = rf["student_id"]
        if sid in out:
            continue
        prior = conn.execute(
            """
            SELECT raw_json FROM xiaomai_trades
            WHERE student_id=? AND business_type='SIGN_UP' AND business_state='PAID'
              AND create_date < ?
            ORDER BY create_date DESC LIMIT 1
            """,
            (sid, rf["create_date"] or month_end),
        ).fetchone()
        if prior:
            owner = _owner_from_trade(prior["raw_json"])
            if owner:
                out[sid] = owner
    return out


def _build_prefill(conn: sqlite3.Connection, month: str, campus: str, principal_name: str) -> dict[str, Any]:
    month_start, month_end = _month_window(month)
    warnings: list[str] = []
    prior_students = _prior_paid_students(conn, month_start)
    refund_owners = _refund_owner_map(conn, campus, month_start, month_end)

    staff_rows_db = conn.execute(
        """
        SELECT name, campus, position, role, coach_level, base_salary
        FROM staff_members
        WHERE campus=? AND status='active'
        ORDER BY sort_order, name
        """,
        (campus,),
    ).fetchall()

    roster_names: set[str] = set()
    staff_skeleton: dict[str, dict[str, Any]] = {}
    principal_row_base: dict[str, Any] | None = None

    for row in staff_rows_db:
        name = (row["name"] or "").strip()
        if not name:
            continue
        roster_names.add(name)
        if _is_principal_staff(row["position"], row["role"]):
            if name == principal_name or principal_row_base is None:
                principal_row_base = {
                    "campus": campus,
                    "name": name,
                    "target": 0,
                    "campus_rev": 0,
                    "campus_refund": 0,
                    "personal_rev": 0,
                    "personal_refund": 0,
                }
            continue
        role = _infer_role(row["position"], row["role"])
        level = (row["coach_level"] or "").strip()
        if role == "coach" and not level:
            warnings.append(f"教练 {name} 职级为空，课时费可能无法计算")
        staff_skeleton[name] = {
            "campus": campus,
            "name": name,
            "role": role,
            "level": level,
            "base": int(row["base_salary"] or 0),
            "new_sign": 0,
            "renew": 0,
            "refund": 0,
            "full": 0,
            "half": 0,
            "consume": 0,
            "target": 0,
            "zone_consume": 0,
        }

    if principal_row_base is None:
        principal_row_base = {
            "campus": campus,
            "name": principal_name,
            "target": 0,
            "campus_rev": 0,
            "campus_refund": 0,
            "personal_rev": 0,
            "personal_refund": 0,
        }

    # personal_targets（jingrui.db 真源）
    targets = {}
    try:
        jconn = sqlite3.connect(jingrui_db_path(), timeout=10)
        jconn.row_factory = sqlite3.Row
        targets = {
            r["name"]: float(r["consume"] or 0)
            for r in jconn.execute(
                """
                SELECT name, consume FROM personal_targets
                WHERE campus=? AND month=? AND tenant_id=?
                """,
                (campus, month, env_tid()),
            ).fetchall()
        }
        ct = jconn.execute(
            """
            SELECT revenue FROM campus_targets
            WHERE campus=? AND month=? AND tenant_id=?
            """,
            (campus, month, env_tid()),
        ).fetchone()
        jconn.close()
    except Exception:
        ct = None
    for name, row in staff_skeleton.items():
        row["target"] = int(targets.get(name, 0))

    if ct:
        principal_row_base["target"] = int(round(float(ct["revenue"] or 0) * 10000))
    else:
        warnings.append(f"{campus} {month} 无校区营收目标，校长 target=0")

    unassigned_trades: list[dict[str, Any]] = []
    unassigned_refunds: list[dict[str, Any]] = []
    excluded = {"transfer_course": {"count": 0, "amount": 0.0}, "arrears": {"count": 0}}

    def ensure_staff_row(owner: str, trade_campus: str) -> dict[str, Any]:
        if owner in staff_skeleton:
            return staff_skeleton[owner]
        warnings.append(f"归属人 {owner} 不在本校花名册，已自动建行")
        staff_skeleton[owner] = {
            "campus": trade_campus,
            "name": owner,
            "role": "consult",
            "level": "",
            "base": 0,
            "new_sign": 0,
            "renew": 0,
            "refund": 0,
            "full": 0,
            "half": 0,
            "consume": 0,
            "target": 0,
            "zone_consume": 0,
        }
        return staff_skeleton[owner]

    # trades in month
    month_trades = conn.execute(
        """
        SELECT * FROM xiaomai_trades
        WHERE campus=? AND create_date >= ? AND create_date < ?
        """,
        (campus, month_start, month_end),
    ).fetchall()

    campus_rev = 0.0
    campus_refund = 0.0
    personal_rev = 0.0
    personal_refund = 0.0

    for t in month_trades:
        btype = (t["business_type"] or "").strip()
        bstate = (t["business_state"] or "").strip()
        amt = float(t["paid_amount"] or 0)

        if bstate in EXCLUDED_STATES:
            if bstate == "ARREARS":
                excluded["arrears"]["count"] += 1
            continue
        if btype == "TRANSFER_COURSE":
            excluded["transfer_course"]["count"] += 1
            excluded["transfer_course"]["amount"] += amt
            continue
        if bstate != "PAID":
            continue

        if btype == "SIGN_UP":
            campus_rev += amt
            owner = _owner_from_trade(t["raw_json"])
            if not owner:
                unassigned_trades.append({
                    "student_name": t["student_name"] or "",
                    "amount": round(amt, 2),
                    "date": (t["create_date"] or "")[:10],
                    "kind": "renew" if t["student_id"] in prior_students else "new",
                })
                continue
            if owner == principal_name:
                personal_rev += amt
                continue
            row = ensure_staff_row(owner, campus)
            if t["student_id"] in prior_students:
                row["renew"] += amt
            else:
                row["new_sign"] += amt
            owners_raw = []
            try:
                owners_raw = json.loads(t["raw_json"] or "{}").get("businessOwners") or []
            except Exception:
                pass
            if len(owners_raw) > 1:
                warnings.append(f"签单 {t['student_name']} 多归属人，已全额记 MAIN：{owner}")

        elif btype == "REFUND_COURSE":
            campus_refund += amt
            sid = t["student_id"] or ""
            owner = refund_owners.get(sid) if sid else None
            if not owner:
                unassigned_refunds.append({
                    "student_name": t["student_name"] or "",
                    "amount": round(amt, 2),
                    "date": (t["create_date"] or "")[:10],
                })
                continue
            if owner == principal_name:
                personal_refund += amt
            else:
                row = ensure_staff_row(owner, campus)
                row["refund"] += amt

    principal_row_base["campus_rev"] = int(round(campus_rev))
    principal_row_base["campus_refund"] = int(round(campus_refund))
    principal_row_base["personal_rev"] = int(round(personal_rev))
    principal_row_base["personal_refund"] = int(round(personal_refund))

    # roll calls
    roll_rows = conn.execute(
        """
        SELECT teacher_names, checked_cost, raw_json FROM xiaomai_roll_calls
        WHERE campus=? AND record_date >= ? AND record_date < ? AND class_state='ATTEND'
        """,
        (campus, month_start, month_end),
    ).fetchall()

    zone_total = sum(float(r["checked_cost"] or 0) for r in roll_rows)
    session_sets: dict[str, set[str]] = defaultdict(set)
    consume_map: dict[str, float] = defaultdict(float)
    cross_campus: dict[str, dict[str, Any]] = defaultdict(lambda: {"sessions": set(), "consume": 0.0})
    missing_schedule = 0
    multi_teacher_warned: set[str] = set()

    for idx, r in enumerate(roll_rows):
        teachers = _teachers_from_roll(r)
        if not teachers:
            warnings.append("存在无授课老师的点名记录，已跳过")
            continue
        fallback = f"row:{idx}:{r['teacher_names']}:{r['checked_cost']}"
        sid = _schedule_id(r["raw_json"], fallback)
        if sid.startswith("row:"):
            missing_schedule += 1
        n_teachers = len(teachers)
        share = float(r["checked_cost"] or 0) / n_teachers
        if n_teachers > 1 and sid not in multi_teacher_warned:
            multi_teacher_warned.add(sid)
            warnings.append(f"多老师同节 schedule={sid}，消课额均分")
        for teacher in teachers:
            if teacher in roster_names:
                session_sets[teacher].add(sid)
                consume_map[teacher] += share
            else:
                cross_campus[teacher]["sessions"].add(sid)
                cross_campus[teacher]["consume"] += share

    if missing_schedule:
        warnings.append(f"{missing_schedule} 条点名 scheduleId 为空，按行计数")

    position_by_name = {(r["name"] or "").strip(): (r["position"] or "") for r in staff_rows_db}
    for name, row in staff_skeleton.items():
        row["full"] = len(session_sets.get(name, set()))
        row["half"] = 0
        row["consume"] = int(round(consume_map.get(name, 0)))
        if row["role"] == "supervisor" or "主管" in position_by_name.get(name, ""):
            row["zone_consume"] = int(round(zone_total))

    # round money fields
    for row in staff_skeleton.values():
        row["new_sign"] = int(round(row["new_sign"]))
        row["renew"] = int(round(row["renew"]))
        row["refund"] = int(round(row["refund"]))

    synced_at, stale = _latest_sync_meta(conn)
    notes = ["跨月补缴单不在本期预填范围"]
    if stale:
        warnings.append("小麦数据超过 48 小时未同步，请先确认同步状态")

    staff_list = sorted(staff_skeleton.values(), key=lambda x: x["name"])

    return {
        "success": True,
        "month": month,
        "campus": campus,
        "staff_rows": staff_list,
        "principal_row": principal_row_base,
        "unassigned": {
            "trades": unassigned_trades,
            "refunds": unassigned_refunds,
        },
        "meta": {
            "source": "xiaomai",
            "synced_at": synced_at,
            "stale": stale,
            "warnings": warnings,
            "notes": notes,
            "cross_campus_teachers": [
                {"name": k, "sessions": len(v["sessions"]), "consume": int(round(v["consume"]))}
                for k, v in sorted(cross_campus.items())
            ],
            "excluded": {
                "transfer_course": excluded["transfer_course"],
                "arrears": excluded["arrears"],
            },
        },
    }


@register_route("GET", "/api/commission-report/prefill", requires_token=False)
def commission_prefill(http, params):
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

    if _hq_allowed(http):
        pass
    elif not _assert_principal_self(http, campus, name):
        return

    try:
        with _connect() as conn:
            data = _build_prefill(conn, month, campus, name)
    except Exception as exc:
        http.send_json({"success": False, "error": f"预填失败: {exc}"}, status=500)
        return

    http.send_json(data)
