"""
考勤模块 V3 一期：请假审批 + 手动出勤录入。
流程：员工提交 → 校长 → 总经理 → 石曼(HR)归档。
GPS / 扣款规则留二期。
"""
import json
import sqlite3
from datetime import datetime

from route_table import register_route

DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"

# 公司作息时间（2026-06-01 起，8 校区统一；来源：考勤通知）
WORK_SCHEDULE_POLICY = {
    "effective_from": "2026-06-01",
    "campuses_apply": "全部校区",
    "weekday_rules": {
        "mon": {"label": "周一", "type": "rest", "note": "固定休息"},
        "tue": {
            "label": "周二",
            "segments": [{"start": "14:00", "end": "18:00"}],
        },
        "wed": {
            "label": "周三",
            "segments": [{"start": "10:30", "end": "12:00"}, {"start": "14:00", "end": "20:00"}],
        },
        "thu": {
            "label": "周四",
            "segments": [{"start": "10:30", "end": "12:00"}, {"start": "14:00", "end": "20:00"}],
        },
        "fri": {
            "label": "周五",
            "segments": [{"start": "10:30", "end": "12:00"}, {"start": "14:00", "end": "20:00"}],
        },
        "sat": {
            "label": "周六",
            "segments": [{"start": "09:00", "end": "12:00"}, {"start": "14:00", "end": "20:00"}],
        },
        "sun": {
            "label": "周日",
            "segments": [{"start": "09:00", "end": "12:00"}, {"start": "14:00", "end": "20:00"}],
        },
    },
    "exceptions": (
        "遇国家规定的节假日、公休日、公司重大活动、赛事活动、特殊工作安排等"
        "与休息日冲突时，按需调整作息时间，以公司通知为准。"
    ),
    "notice_text": (
        "自2026年6月1日起：周一固定休息；周二 14:00-18:00；"
        "周三至周五 10:30-12:00、14:00-20:00；周六至周日 9:00-12:00、14:00-20:00。"
    ),
}

# 兼容旧字段：周三用首段上班、末段下班作粗略参考（迟到判定二期再用分段）
DEFAULT_WORK_HOURS = {c: ("10:30", "20:00") for c in (
    "一中校区", "二中校区", "吴忠校区", "阅海校区",
    "实验二小校区", "湖畔校区", "十二小校区", "中海环宇校区",
)}

STATUS_FLOW = {
    "pending_principal": ("principal", "pending_gm"),
    "pending_gm": ("gm", "pending_hr"),
    "pending_hr": ("hr", "approved"),
}


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _init_tables():
    conn = sqlite3.connect(DB, timeout=10)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS leave_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            applicant TEXT NOT NULL,
            campus TEXT NOT NULL,
            leave_type TEXT NOT NULL DEFAULT '事假',
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT,
            status TEXT NOT NULL DEFAULT 'pending_principal',
            principal_by TEXT, principal_at TEXT,
            gm_by TEXT, gm_at TEXT,
            hr_by TEXT, hr_at TEXT,
            reject_reason TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_leave_status ON leave_requests(status);
        CREATE TABLE IF NOT EXISTS attendance_manual (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            work_date TEXT NOT NULL,
            name TEXT NOT NULL,
            campus TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'present',
            minutes_late INTEGER NOT NULL DEFAULT 0,
            note TEXT,
            recorded_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(work_date, name, campus)
        );
    """)
    conn.commit()
    conn.close()


_init_tables()


def _row_to_leave(row):
    return {k: row[k] for k in row.keys()}


@register_route("GET", "/api/attendance/config")
def get_config(http, params):
    http.send_json({
        "success": True,
        "work_schedule_policy": WORK_SCHEDULE_POLICY,
        "default_work_hours": {k: {"start": v[0], "end": v[1]} for k, v in DEFAULT_WORK_HOURS.items()},
        "leave_flow": ["pending_principal", "pending_gm", "pending_hr", "approved", "rejected"],
    })


@register_route("GET", "/api/attendance/leave")
def list_leave(http, params):
    status = (params.get("status") or [""])[0]
    campus = (params.get("campus") or [""])[0]
    q = "SELECT * FROM leave_requests WHERE 1=1"
    args = []
    if status:
        q += " AND status = ?"
        args.append(status)
    if campus:
        q += " AND campus = ?"
        args.append(campus)
    q += " ORDER BY id DESC LIMIT 200"
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(q, args).fetchall()
    http.send_json({"success": True, "items": [_row_to_leave(r) for r in rows]})


@register_route("POST", "/api/attendance/leave")
def submit_leave(http, body):
    body = body or {}
    applicant = (body.get("applicant") or "").strip()
    campus = (body.get("campus") or "").strip()
    if not applicant or not campus:
        http.send_json({"success": False, "error": "缺少 applicant 或 campus"}, status=400)
        return
    ts = _now()
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.execute(
            """INSERT INTO leave_requests
               (applicant, campus, leave_type, start_date, end_date, reason, status, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                applicant,
                campus,
                (body.get("leave_type") or "事假").strip(),
                (body.get("start_date") or "").strip(),
                (body.get("end_date") or body.get("start_date") or "").strip(),
                (body.get("reason") or "").strip(),
                "pending_principal",
                ts,
                ts,
            ),
        )
        rid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.commit()
    http.send_json({"success": True, "id": rid})


@register_route("POST", "/api/attendance/leave/approve")
def approve_leave(http, body):
    body = body or {}
    rid = body.get("id")
    role = (body.get("role") or "").strip()  # principal | gm | hr
    action = (body.get("action") or "approve").strip()
    actor = (body.get("actor") or "").strip()
    if not rid or role not in STATUS_FLOW:
        http.send_json({"success": False, "error": "参数无效"}, status=400)
        return
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM leave_requests WHERE id = ?", (rid,)).fetchone()
        if not row:
            http.send_json({"success": False, "error": "记录不存在"}, status=404)
            return
        expected_status = next_status = None
        for st, (need_role, nxt) in STATUS_FLOW.items():
            if need_role == role:
                expected_status, next_status = st, nxt
                break
        if expected_status is None or row["status"] != expected_status:
            http.send_json({"success": False, "error": f"当前状态 {row['status']} 不可由 {role} 审批"}, status=400)
            return
        ts = _now()
        if action == "reject":
            conn.execute(
                "UPDATE leave_requests SET status=?, reject_reason=?, updated_at=? WHERE id=?",
                ("rejected", (body.get("reject_reason") or "").strip(), ts, rid),
            )
        else:
            col_map = {"principal": ("principal_by", "principal_at"), "gm": ("gm_by", "gm_at"), "hr": ("hr_by", "hr_at")}
            col_by, col_at = col_map[role]
            conn.execute(
                f"UPDATE leave_requests SET status=?, {col_by}=?, {col_at}=?, updated_at=? WHERE id=?",
                (next_status, actor, ts, ts, rid),
            )
        conn.commit()
    http.send_json({"success": True})


@register_route("GET", "/api/attendance/manual")
def list_manual(http, params):
    work_date = (params.get("date") or [""])[0]
    campus = (params.get("campus") or [""])[0]
    q = "SELECT * FROM attendance_manual WHERE 1=1"
    args = []
    if work_date:
        q += " AND work_date = ?"
        args.append(work_date)
    if campus:
        q += " AND campus = ?"
        args.append(campus)
    q += " ORDER BY campus, name"
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(q, args).fetchall()
    http.send_json({
        "success": True,
        "items": [{k: r[k] for k in r.keys()} for r in rows],
    })


@register_route("POST", "/api/attendance/manual")
def save_manual(http, body):
    body = body or {}
    work_date = (body.get("work_date") or body.get("date") or "").strip()
    name = (body.get("name") or "").strip()
    campus = (body.get("campus") or "").strip()
    recorded_by = (body.get("recorded_by") or name).strip()
    if not work_date or not name or not campus:
        http.send_json({"success": False, "error": "缺少 date/name/campus"}, status=400)
        return
    ts = _now()
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.execute(
            """INSERT INTO attendance_manual
               (work_date, name, campus, status, minutes_late, note, recorded_by, created_at)
               VALUES (?,?,?,?,?,?,?,?)
               ON CONFLICT(work_date, name, campus) DO UPDATE SET
                 status=excluded.status, minutes_late=excluded.minutes_late,
                 note=excluded.note, recorded_by=excluded.recorded_by""",
            (
                work_date,
                name,
                campus,
                (body.get("status") or "present").strip(),
                int(body.get("minutes_late") or 0),
                (body.get("note") or "").strip(),
                recorded_by,
                ts,
            ),
        )
        conn.commit()
    http.send_json({"success": True})
