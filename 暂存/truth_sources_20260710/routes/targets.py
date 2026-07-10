"""
校区月度目标（jingrui.db）与日报实际达成对比。
仅对外暴露：营收、消课。DB 列 renewal 存消课目标（万元）；new_students 列保留不读写。
"""
import calendar
import sqlite3
from datetime import datetime

from route_table import register_route
from routes.target_governance import enforce_target_write_allowed, record_target_change
from tools.db_tenant import tid as tenant_tid
from tools.tenant_context import ensure_jingrui_tenant_schema

JINGRUI_DB = "/opt/jingrui-daily-v2/jingrui.db"
WAN_YUAN = 10000.0


def normalize_campus_name(campus, aliases=None):
    campus = (campus or "").strip()
    return (aliases or {}).get(campus, campus)


def _connect_targets():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _init_targets_table():
    with _connect_targets() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campus_targets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              month TEXT NOT NULL,
              campus TEXT NOT NULL,
              new_students INTEGER DEFAULT 0,
              revenue REAL DEFAULT 0,
              renewal REAL DEFAULT 0,
              updated_at TEXT DEFAULT (datetime('now','localtime')),
              UNIQUE(month, campus)
            )
        """)
        conn.commit()


_init_targets_table()
try:
    ensure_jingrui_tenant_schema(JINGRUI_DB)
except Exception:
    pass


def _tid(http=None):
    return tenant_tid(http=http)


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


def _campus_list(http):
    cfg = http.store.get_campuses_config()
    return [
        c["name"]
        for c in (cfg.get("campuses") or [])
        if (c.get("status") or "active") == "active"
    ]


def _load_targets(month, http=None):
    tid = _tid(http)
    with _connect_targets() as conn:
        rows = conn.execute(
            """
            SELECT campus, revenue, renewal
            FROM campus_targets WHERE month=? AND tenant_id=? ORDER BY campus
            """,
            (month, tid),
        ).fetchall()
    return {r["campus"]: dict(r) for r in rows}


def _consume_target_wan(row):
    """消课目标存 renewal 列（万元）。"""
    return float((row or {}).get("renewal") or 0)


def _pct(actual, target_wan):
    tgt = float(target_wan or 0) * WAN_YUAN
    act = float(actual or 0)
    if tgt <= 0:
        return 100 if act > 0 else 0
    return int(round(act / tgt * 100))


def _aggregate_actual(http, month):
    """营收=校长 revenue；消课=教练 consume_amt（与日报汇总一致）。"""
    start, end = _month_range(month)
    aliases = http.store.cfg.get("campus_aliases", {})
    metrics = {}

    def bucket(campus):
        if campus not in metrics:
            metrics[campus] = {"revenue": 0.0, "consume": 0.0}
        return metrics[campus]

    for date in http.store.date_range(start, end):
        for r in http.store.list_reports(date):
            campus = normalize_campus_name(r.get("campus"), aliases) or "未分配"
            m = bucket(campus)
            rtype = r.get("type")
            if rtype == "principal":
                m["revenue"] += float(r.get("revenue") or 0)
            elif rtype == "coach":
                m["consume"] += float(r.get("consume_amt") or 0)

    return metrics


@register_route("GET", "/api/targets")
def get_targets(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    stored = _load_targets(month, http=http)
    items = []
    for campus in _campus_list(http):
        row = stored.get(campus) or {}
        items.append({
            "campus": campus,
            "revenue": float(row.get("revenue") or 0),
            "consume": _consume_target_wan(row),
        })
    http.send_json({"success": True, "month": month, "items": items})


@register_route("POST", "/api/targets", required_role="platform_console")
def post_targets(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    campus = ((body or {}).get("campus") or "").strip()
    if not month or not campus:
        http.send_json({"success": False, "error": "month 与 campus 必填"}, status=400)
        return
    revenue = float((body or {}).get("revenue") or 0)
    consume = float((body or {}).get("consume") or 0)
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    with _connect_targets() as conn:
        before_row = conn.execute(
            "SELECT campus, revenue, renewal FROM campus_targets WHERE month=? AND campus=? AND tenant_id=?",
            (month, campus, _tid(http)),
        ).fetchone()
        before = {
            "campus": before_row["campus"],
            "revenue": float(before_row["revenue"] or 0),
            "consume": float(before_row["renewal"] or 0),
        } if before_row else {}
        after = {"campus": campus, "revenue": revenue, "consume": consume}
        conn.execute(
            """
            INSERT INTO campus_targets (month, campus, new_students, revenue, renewal, updated_at, tenant_id)
            VALUES (?,?,0,?,?, datetime('now','localtime'),?)
            ON CONFLICT(month, campus) DO UPDATE SET
              revenue=excluded.revenue,
              renewal=excluded.renewal,
              updated_at=excluded.updated_at
            """,
            (month, campus, revenue, consume, _tid(http)),
        )
        record_target_change(
            conn, month, "campus", "update" if before else "create",
            campus=campus, before=before, after=after,
            correction_note=correction_note, http=http,
        )
        conn.commit()
    http.send_json({"success": True, "month": month, "campus": campus})


@register_route("GET", "/api/targets/achievement")
def get_achievement(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    stored = _load_targets(month, http=http)
    actuals = _aggregate_actual(http, month)
    result = []
    campuses = sorted(set(_campus_list(http)) | set(stored.keys()) | set(actuals.keys()))
    for campus in campuses:
        if campus == "未分配":
            continue
        row = stored.get(campus) or {}
        act = actuals.get(campus) or {"revenue": 0.0, "consume": 0.0}
        target = {
            "revenue": float(row.get("revenue") or 0),
            "consume": _consume_target_wan(row),
        }
        actual = {
            "revenue": round(float(act["revenue"]), 2),
            "consume": round(float(act["consume"]), 2),
        }
        result.append({
            "campus": campus,
            "target": target,
            "actual": actual,
            "rate": {
                "revenue": _pct(actual["revenue"], target["revenue"]),
                "consume": _pct(actual["consume"], target["consume"]),
            },
        })
    http.send_json({"success": True, "month": month, "items": result})
