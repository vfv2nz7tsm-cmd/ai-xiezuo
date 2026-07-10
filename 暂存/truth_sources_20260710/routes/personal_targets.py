"""
个人月度目标（jingrui.db）+ 日报聚合达成。
接口路径使用下划线：/api/personal_targets
"""
import calendar
import sqlite3
from datetime import datetime

from route_table import register_route
from routes.target_governance import enforce_target_write_allowed, record_target_bulk_changes, record_target_change
from tools.db_tenant import tid as tenant_tid
from tools.tenant_context import ensure_jingrui_tenant_schema

JINGRUI_DB = "/opt/jingrui-daily-v2/jingrui.db"
LEGACY_REPORTS_DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
WAN_YUAN = 10000.0


def _valid_month(month):
    month = (month or "").strip()
    if len(month) != 7 or month[4] != "-":
        return None
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        return None
    return month


def _clean_correction_note_body(body):
    data = dict(body or {})
    correction_note = data.get("correction_note")
    if not correction_note or not str(correction_note).strip():
        data["correction_note"] = ""
    else:
        data["correction_note"] = str(correction_note).strip()
    return data


def _month_range(month):
    y, m = map(int, month.split("-"))
    last = calendar.monthrange(y, m)[1]
    return f"{month}-01", f"{month}-{last:02d}"


def _now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _connect():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _init_table():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS personal_targets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              month TEXT NOT NULL,
              campus TEXT NOT NULL,
              name TEXT NOT NULL,
              revenue REAL DEFAULT 0,
              consume REAL DEFAULT 0,
              updated_at TEXT DEFAULT (datetime('now','localtime')),
              UNIQUE(month, campus, name)
            )
        """)
        conn.commit()


def _migrate_from_legacy():
    """首次启用时从 reports.sqlite3 旧表迁移（仅当 jingrui 表为空）。"""
    with _connect() as conn:
        n = conn.execute("SELECT COUNT(*) AS c FROM personal_targets").fetchone()["c"]
        if n > 0:
            return
    try:
        leg = sqlite3.connect(LEGACY_REPORTS_DB, timeout=10)
        leg.row_factory = sqlite3.Row
        rows = leg.execute(
            """
            SELECT target_month, campus, name, revenue_target, consume_target
            FROM personal_targets
            """
        ).fetchall()
        leg.close()
    except Exception:
        return
    if not rows:
        return
    now = _now_text()
    with _connect() as conn:
        for r in rows:
            conn.execute(
                """
                INSERT OR IGNORE INTO personal_targets
                (month, campus, name, revenue, consume, updated_at, tenant_id)
                VALUES (?,?,?,?,?,?,1)
                """,
                (
                    r["target_month"],
                    r["campus"],
                    r["name"],
                    float(r["revenue_target"] or 0),
                    float(r["consume_target"] or 0),
                    now,
                ),
            )
        conn.commit()


_init_table()
ensure_jingrui_tenant_schema(JINGRUI_DB)
_migrate_from_legacy()


def _tid(http=None):
    return tenant_tid(http=http)


def _official_campus(campus, alias_map):
    campus = (campus or "").strip()
    return alias_map.get(campus, campus)


def _campus_matches(report_campus, target_campus, aliases):
    official = _official_campus(target_campus, aliases)
    rc = _official_campus((report_campus or "").strip(), aliases)
    if rc == official:
        return True
    return (report_campus or "").strip() == (target_campus or "").strip()


def _aggregate_person_actual(http, month, campus, name):
    """个人实际：按本人当月日报聚合（元）。"""
    aliases = http.store.cfg.get("campus_aliases", {}) or {}
    name = (name or "").strip()
    revenue = consume = 0.0
    start, end = _month_range(month)
    for date in http.store.date_range(start, end):
        for r in http.store.list_reports(date):
            if not _campus_matches(r.get("campus"), campus, aliases):
                continue
            if (r.get("name") or "").strip() != name:
                continue
            rtype = r.get("type")
            if rtype == "principal":
                revenue += float(r.get("revenue") or 0)
                consume += float(r.get("consume") or 0)
            elif rtype == "coach":
                revenue += float(r.get("new_sign") or 0) + float(r.get("renew_revenue") or 0)
                consume += float(r.get("consume_amt") or 0)
            elif rtype == "consult":
                revenue += float(r.get("new_amt") or 0) + float(r.get("renew_amt") or 0)
                consume += float(r.get("consume") or 0)
    return {"revenue": round(revenue, 2), "consume": round(consume, 2)}


def _pct(actual_yuan, target_wan):
    tgt = float(target_wan or 0) * WAN_YUAN
    act = float(actual_yuan or 0)
    if tgt <= 0:
        return 100 if act > 0 else 0
    return int(round(act / tgt * 100))


def _role_text(value):
    return str(value or "").strip()


def _row_to_item(row):
    if not row:
        return None
    return {
        "month": row["month"],
        "campus": row["campus"],
        "name": row["name"],
        "role": _role_text(row["role"]) if "role" in row.keys() else "",
        "revenue": float(row["revenue"] or 0),
        "consume": float(row["consume"] or 0),
    }


def _person_snapshot(row):
    if not row:
        return {}
    return {
        "campus": row["campus"],
        "name": row["name"],
        "role": _role_text(row["role"]) if "role" in row.keys() else "",
        "revenue": float(row["revenue"] or 0),
        "consume": float(row["consume"] or 0),
    }


@register_route("GET", "/api/personal_targets")
def get_personal_target(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    campus = ((params.get("campus") or [""])[0] or "").strip()
    name = ((params.get("name") or [""])[0] or "").strip()
    if not campus or not name:
        http.send_json({"success": False, "error": "campus 与 name 必填"}, status=400)
        return
    tid = _tid(http)
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT month, campus, name, role, revenue, consume
            FROM personal_targets
            WHERE month=? AND campus=? AND name=? AND tenant_id=?
            """,
            (month, campus, name, tid),
        ).fetchone()
        if not row:
            aliases = http.store.cfg.get("campus_aliases", {}) or {}
            official = _official_campus(campus, aliases)
            if official != campus:
                row = conn.execute(
                    """
                    SELECT month, campus, name, role, revenue, consume
                    FROM personal_targets
                    WHERE month=? AND campus=? AND name=? AND tenant_id=?
                    """,
                    (month, official, name, tid),
                ).fetchone()
    item = _row_to_item(row) or {
        "month": month, "campus": campus, "name": name, "role": "", "revenue": 0, "consume": 0,
    }
    actual = _aggregate_person_actual(http, month, campus, name)
    http.send_json({
        "success": True,
        "item": item,
        "actual": actual,
        "rate": {
            "revenue": _pct(actual["revenue"], item["revenue"]),
            "consume": _pct(actual["consume"], item["consume"]),
        },
    })


@register_route("GET", "/api/personal_targets/list")
def list_personal_targets(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    tid = _tid(http)
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT month, campus, name, role, revenue, consume
            FROM personal_targets WHERE month=? AND tenant_id=?
            ORDER BY campus, name
            """,
            (month, tid),
        ).fetchall()
    items = [_row_to_item(r) for r in rows]
    http.send_json({"success": True, "month": month, "items": items})


@register_route("POST", "/api/personal_targets", required_role="platform_console")
def upsert_personal_target(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    campus = ((body or {}).get("campus") or "").strip()
    name = ((body or {}).get("name") or "").strip()
    if not month or not campus or not name:
        http.send_json({"success": False, "error": "month、campus、name 必填"}, status=400)
        return
    revenue = float((body or {}).get("revenue") or 0)
    consume = float((body or {}).get("consume") or 0)
    role = _role_text((body or {}).get("role"))
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    tid = _tid(http)
    with _connect() as conn:
        before_row = conn.execute(
            "SELECT campus, name, role, revenue, consume FROM personal_targets WHERE month=? AND campus=? AND name=? AND tenant_id=?",
            (month, campus, name, tid),
        ).fetchone()
        before = _person_snapshot(before_row) if before_row else {}
        after = {"campus": campus, "name": name, "role": role, "revenue": revenue, "consume": consume}
        conn.execute(
            """
            INSERT INTO personal_targets (month, campus, name, role, revenue, consume, updated_at, tenant_id)
            VALUES (?,?,?,?,?,?, datetime('now','localtime'), ?)
            ON CONFLICT(month, campus, name) DO UPDATE SET
              role=excluded.role,
              revenue=excluded.revenue,
              consume=excluded.consume,
              updated_at=excluded.updated_at,
              tenant_id=excluded.tenant_id
            """,
            (month, campus, name, role, revenue, consume, tid),
        )
        record_target_change(
            conn, month, "personal", "update" if before else "create",
            campus=campus, name=name, before=before, after=after,
            correction_note=correction_note, http=http,
        )
        conn.commit()
    http.send_json({"success": True, "month": month, "campus": campus, "name": name})


@register_route("POST", "/api/personal_targets/bulk", required_role="platform_console")
def bulk_personal_targets(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填"}, status=400)
        return
    items = (body or {}).get("items") or []
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    tid = _tid(http)
    with _connect() as conn:
        before_rows = {}
        for r in conn.execute(
            "SELECT campus, name, role, revenue, consume FROM personal_targets WHERE month=? AND tenant_id=?",
            (month, tid),
        ).fetchall():
            before_rows[(r["campus"], r["name"])] = _person_snapshot(r)
        after_rows = {}
        conn.execute("DELETE FROM personal_targets WHERE month=? AND tenant_id=?", (month, tid))
        for it in items:
            campus = (it.get("campus") or "").strip()
            name = (it.get("name") or "").strip()
            if not campus or not name:
                continue
            revenue = float(it.get("revenue") or 0)
            consume = float(it.get("consume") or 0)
            role = _role_text(it.get("role"))
            conn.execute(
                """
                INSERT INTO personal_targets (month, campus, name, role, revenue, consume, updated_at, tenant_id)
                VALUES (?,?,?,?,?,?, datetime('now','localtime'), ?)
                """,
                (month, campus, name, role, revenue, consume, tid),
            )
            after_rows[(campus, name)] = {
                "campus": campus, "name": name, "role": role,
                "revenue": revenue, "consume": consume,
            }
        changed = record_target_bulk_changes(conn, month, "personal", before_rows, after_rows, correction_note=correction_note, http=http)
        conn.commit()
    http.send_json({"success": True, "month": month, "count": len(items), "saved": len(after_rows), "changed": changed})


@register_route("POST", "/api/personal_targets/delete", required_role="platform_console")
def delete_personal_target(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    campus = ((body or {}).get("campus") or "").strip()
    name = ((body or {}).get("name") or "").strip()
    if not month or not campus or not name:
        http.send_json({"success": False, "error": "month、campus、name 必填"}, status=400)
        return
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    tid = _tid(http)
    with _connect() as conn:
        before_row = conn.execute(
            "SELECT campus, name, role, revenue, consume FROM personal_targets WHERE month=? AND campus=? AND name=? AND tenant_id=?",
            (month, campus, name, tid),
        ).fetchone()
        before = _person_snapshot(before_row) if before_row else {}
        conn.execute(
            "DELETE FROM personal_targets WHERE month=? AND campus=? AND name=? AND tenant_id=?",
            (month, campus, name, tid),
        )
        record_target_change(
            conn, month, "personal", "delete",
            campus=campus, name=name, before=before, after={},
            correction_note=correction_note, http=http,
        )
        conn.commit()
    http.send_json({"success": True})


@register_route("POST", "/api/personal_targets/align-roster", required_role="platform_console")
def align_personal_from_roster(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    if not month:
        http.send_json({"success": False, "error": "month 必填"}, status=400)
        return
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    alias_map = http.store.cfg.get("campus_aliases", {}) or {}
    roster = http.store.get_roster_config(include_inactive=False)

    tid = _tid(http)
    preserved = {}
    with _connect() as conn:
        rows = conn.execute(
            "SELECT campus, name, role, revenue, consume FROM personal_targets WHERE month=? AND tenant_id=?",
            (month, tid),
        ).fetchall()
        for r in rows:
            off = _official_campus(r["campus"], alias_map)
            preserved[(off, (r["name"] or "").strip())] = {
                "revenue": float(r["revenue"] or 0),
                "consume": float(r["consume"] or 0),
                "role": _role_text(r["role"]),
            }

    items = []
    seen = set()
    added = 0
    for campus, people in sorted((roster or {}).items()):
        campus = (campus or "").strip()
        for p in people or []:
            name = (p.get("name") or "").strip()
            if not name:
                continue
            key = (campus, name)
            if key in seen:
                continue
            seen.add(key)
            prev = preserved.get(key)
            if not prev:
                added += 1
            role = _role_text(p.get("role")) or (prev or {}).get("role", "")
            items.append({
                "campus": campus,
                "name": name,
                "role": role,
                "revenue": prev["revenue"] if prev else 0,
                "consume": prev["consume"] if prev else 0,
            })

    with _connect() as conn:
        before_rows = {}
        for r in conn.execute(
            "SELECT campus, name, role, revenue, consume FROM personal_targets WHERE month=? AND tenant_id=?",
            (month, tid),
        ).fetchall():
            before_rows[(r["campus"], r["name"])] = _person_snapshot(r)
        after_rows = {}
        conn.execute("DELETE FROM personal_targets WHERE month=? AND tenant_id=?", (month, tid))
        for it in items:
            conn.execute(
                """
                INSERT INTO personal_targets (month, campus, name, role, revenue, consume, updated_at, tenant_id)
                VALUES (?,?,?,?,?,?, datetime('now','localtime'), ?)
                """,
                (month, it["campus"], it["name"], it["role"], it["revenue"], it["consume"], tid),
            )
            after_rows[(it["campus"], it["name"])] = {
                "campus": it["campus"],
                "name": it["name"],
                "role": it["role"],
                "revenue": float(it["revenue"] or 0),
                "consume": float(it["consume"] or 0),
            }
        changed = record_target_bulk_changes(conn, month, "personal", before_rows, after_rows, correction_note=correction_note, http=http)
        conn.commit()

    http.send_json({
        "success": True,
        "month": month,
        "count": len(items),
        "added": added,
        "changed": changed,
        "roster_active": sum(len(v or []) for v in roster.values()),
    })
