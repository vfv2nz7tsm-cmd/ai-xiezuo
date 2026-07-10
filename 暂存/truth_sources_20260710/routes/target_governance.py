"""Target month lock and change audit for campus/personal targets."""
import json
import sqlite3
from datetime import datetime

from route_table import register_route

JINGRUI_DB = "/opt/jingrui-daily-v2/jingrui.db"


def _now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _valid_month(month):
    month = (month or "").strip()
    if len(month) != 7 or month[4] != "-":
        return None
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        return None
    return month


def _json_dumps(value):
    return json.dumps(value or {}, ensure_ascii=False, sort_keys=True)


def _json_loads(value):
    if not value:
        return {}
    try:
        return json.loads(value)
    except Exception:
        return {}


def _actor_from_http(http):
    actor_name = ""
    actor_source = "public_or_unknown"
    try:
        session = http.wecom_session() or {}
        if session:
            actor_name = session.get("name") or ""
            actor_source = "wecom_session"
    except Exception:
        pass
    return actor_name, actor_source


def init_target_governance():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS target_month_locks (
              month TEXT PRIMARY KEY,
              locked INTEGER NOT NULL DEFAULT 0,
              locked_at TEXT,
              locked_by TEXT,
              unlocked_at TEXT,
              unlocked_by TEXT,
              note TEXT,
              updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS target_change_log (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              month TEXT NOT NULL,
              scope TEXT NOT NULL,
              action TEXT NOT NULL,
              campus TEXT,
              name TEXT,
              before_json TEXT,
              after_json TEXT,
              correction_note TEXT,
              locked_at_change INTEGER NOT NULL DEFAULT 0,
              actor_name TEXT,
              actor_source TEXT,
              created_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_target_change_month ON target_change_log(month, created_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_target_change_scope ON target_change_log(scope, campus, name)")
        conn.commit()


init_target_governance()


def get_month_lock(month):
    month = _valid_month(month)
    if not month:
        return {"month": "", "locked": False}
    with _connect() as conn:
        row = conn.execute("SELECT * FROM target_month_locks WHERE month=?", (month,)).fetchone()
    if not row:
        return {"month": month, "locked": False, "note": ""}
    return {
        "month": row["month"],
        "locked": bool(row["locked"]),
        "locked_at": row["locked_at"] or "",
        "locked_by": row["locked_by"] or "",
        "unlocked_at": row["unlocked_at"] or "",
        "unlocked_by": row["unlocked_by"] or "",
        "note": row["note"] or "",
        "updated_at": row["updated_at"] or "",
    }


def enforce_target_write_allowed(http, month, body):
    lock = get_month_lock(month)
    raw_correction_note = (body or {}).get("correction_note")
    correction_note = str(raw_correction_note or "").strip()
    if lock.get("locked") and (not raw_correction_note or not str(raw_correction_note).strip()):
        http.send_json({
            "success": False,
            "error": "该目标月份已锁定；如需修改，请填写修正说明",
            "month": month,
            "locked": True,
            "requires_correction_note": True,
        }, status=423)
        return False, lock, correction_note
    return True, lock, correction_note


def record_target_change(conn, month, scope, action, campus="", name="", before=None, after=None, correction_note="", http=None):
    before = before or {}
    after = after or {}
    if before == after and action not in {"lock", "unlock", "bulk_import"}:
        return 0
    actor_name, actor_source = _actor_from_http(http) if http is not None else ("", "")
    locked = bool(get_month_lock(month).get("locked"))
    conn.execute(
        """
        INSERT INTO target_change_log
        (month, scope, action, campus, name, before_json, after_json, correction_note,
         locked_at_change, actor_name, actor_source, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            month, scope, action, campus or "", name or "",
            _json_dumps(before), _json_dumps(after), correction_note or "",
            1 if locked else 0, actor_name, actor_source, _now_text(),
        ),
    )
    return 1


def record_target_bulk_changes(conn, month, scope, before_rows, after_rows, correction_note="", http=None):
    before_rows = before_rows or {}
    after_rows = after_rows or {}
    count = 0
    for key, after in after_rows.items():
        before = before_rows.get(key)
        if before is None:
            action = "create"
        elif before == after:
            continue
        else:
            action = "update"
        count += record_target_change(
            conn, month, scope, action,
            campus=after.get("campus", ""), name=after.get("name", ""),
            before=before or {}, after=after, correction_note=correction_note, http=http,
        )
    for key, before in before_rows.items():
        if key in after_rows:
            continue
        count += record_target_change(
            conn, month, scope, "delete",
            campus=before.get("campus", ""), name=before.get("name", ""),
            before=before, after={}, correction_note=correction_note, http=http,
        )
    return count


@register_route("GET", "/api/target/month-lock")
def api_get_month_lock(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    http.send_json({"success": True, "lock": get_month_lock(month)})


@register_route("POST", "/api/target/month-lock", required_role="platform_console")
def api_set_month_lock(http, body):
    month = _valid_month((body or {}).get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填"}, status=400)
        return
    locked = bool((body or {}).get("locked"))
    note = ((body or {}).get("note") or "").strip()
    actor_name, _actor_source = _actor_from_http(http)
    now = _now_text()
    before = get_month_lock(month)
    with _connect() as conn:
        if locked:
            conn.execute(
                """
                INSERT INTO target_month_locks
                (month, locked, locked_at, locked_by, unlocked_at, unlocked_by, note, updated_at)
                VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(month) DO UPDATE SET
                  locked=1, locked_at=excluded.locked_at, locked_by=excluded.locked_by,
                  note=excluded.note, updated_at=excluded.updated_at
                """,
                (month, 1, now, actor_name, before.get("unlocked_at", ""), before.get("unlocked_by", ""), note, now),
            )
            action = "lock"
        else:
            conn.execute(
                """
                INSERT INTO target_month_locks
                (month, locked, locked_at, locked_by, unlocked_at, unlocked_by, note, updated_at)
                VALUES (?,?,?,?,?,?,?,?)
                ON CONFLICT(month) DO UPDATE SET
                  locked=0, unlocked_at=excluded.unlocked_at, unlocked_by=excluded.unlocked_by,
                  note=excluded.note, updated_at=excluded.updated_at
                """,
                (month, 0, before.get("locked_at", ""), before.get("locked_by", ""), now, actor_name, note, now),
            )
            action = "unlock"
        after = get_month_lock(month)
        record_target_change(conn, month, "month", action, before=before, after=after, correction_note=note, http=http)
        conn.commit()
    http.send_json({"success": True, "lock": get_month_lock(month)})


@register_route("GET", "/api/target/change-log")
def api_target_change_log(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    scope = ((params.get("scope") or [""])[0] or "").strip()
    try:
        limit = min(max(int((params.get("limit") or [80])[0]), 1), 300)
    except Exception:
        limit = 80
    sql = "SELECT * FROM target_change_log WHERE month=?"
    args = [month]
    if scope:
        sql += " AND scope=?"
        args.append(scope)
    sql += " ORDER BY id DESC LIMIT ?"
    args.append(limit)
    with _connect() as conn:
        rows = conn.execute(sql, args).fetchall()
    items = []
    for r in rows:
        items.append({
            "id": r["id"],
            "month": r["month"],
            "scope": r["scope"],
            "action": r["action"],
            "campus": r["campus"] or "",
            "name": r["name"] or "",
            "before": _json_loads(r["before_json"]),
            "after": _json_loads(r["after_json"]),
            "correction_note": r["correction_note"] or "",
            "locked_at_change": bool(r["locked_at_change"]),
            "actor_name": r["actor_name"] or "",
            "actor_source": r["actor_source"] or "",
            "created_at": r["created_at"] or "",
        })
    http.send_json({"success": True, "month": month, "items": items})
