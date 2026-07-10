"""
物资领用进销存模块
- 物资档案 CRUD
- 入库录入（校区校长）
- 出库申请（校区校长）+ 审批（HR 经理）
- 固定资产盘点（HR手动开启周期，校长填报）
- 库存快照
"""
import sqlite3
from datetime import datetime

from route_table import register_route

from tools.db_tenant import env_tid
from lib.runtime_truth import load_active_staff


DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"


def _session(http):
    if getattr(http, "_internal_token_ok", lambda: False)():
        return {"name": "__internal__", "campus": "", "platform_console": True}
    return http.wecom_session() if hasattr(http, "wecom_session") else None


def _require_session(http):
    session = _session(http)
    if not session:
        http.send_json({"success": False, "error": "请先登录企微"}, status=401)
        return None
    return session


def _person_matches(name, campus=None, *, principal=False, hr=False):
    name = (name or "").strip()
    if not name:
        return False
    for person in load_active_staff(env_tid()):
        if (person.get("name") or "").strip() != name:
            continue
        camp = (person.get("campus") or "").strip()
        if campus and camp != campus:
            continue
        pos = person.get("position") or ""
        role = (person.get("role") or "").lower()
        if principal and (role == "principal" or "校长" in pos):
            return True
        if hr and ("人事" in pos or "行政经理" in pos or role == "hr"):
            return True
    return False


def _body_name_matches_session(http, body_name, error_message="只能以本人身份操作"):
    session = _require_session(http)
    if not session:
        return None
    if session.get("name") == "__internal__":
        return session
    body_name = (body_name or "").strip()
    session_name = (session.get("name") or "").strip()
    if not body_name or body_name != session_name:
        http.send_json({"success": False, "error": error_message}, status=403)
        return None
    return session


def _assert_platform_or_hr(http):
    session = _require_session(http)
    if not session:
        return None
    if session.get("platform_console") or http.role_ok("platform_console"):
        return session
    name = (session.get("name") or "").strip()
    if _person_matches(name, hr=True):
        return session
    http.send_json({"success": False, "error": "仅 HR 经理或平台管理员可执行此操作"}, status=403)
    return None


def _assert_platform_or_hr_actor(
    http,
    body_name,
    error_message="只能以本人身份操作",
    hr_error="仅 HR 经理或平台管理员可执行此操作",
):
    """本人 session + HR/平台角色（审批、开周期等）。"""
    session = _body_name_matches_session(http, body_name, error_message)
    if not session:
        return None
    if session.get("name") == "__internal__":
        return session
    name = (body_name or "").strip()
    if session.get("platform_console") or http.role_ok("platform_console"):
        return session
    if _person_matches(name, hr=True):
        return session
    http.send_json({"success": False, "error": hr_error}, status=403)
    return None


def _assert_session_principal(http, campus=None, body_name="", error_message="仅校区校长可执行此操作"):
    session = _require_session(http)
    if not session:
        return None
    if session.get("name") == "__internal__":
        return session
    body_name = (body_name or session.get("name") or "").strip()
    session_name = (session.get("name") or "").strip()
    if body_name != session_name:
        http.send_json({"success": False, "error": "只能以本人身份操作"}, status=403)
        return None
    bind_campus = (campus or session.get("campus") or "").strip()
    if not bind_campus:
        http.send_json({"success": False, "error": "缺少校区绑定"}, status=403)
        return None
    if not _person_matches(session_name, bind_campus, principal=True):
        http.send_json({"success": False, "error": error_message}, status=403)
        return None
    if (session.get("campus") or "").strip() and (session.get("campus") or "").strip() != bind_campus:
        http.send_json({"success": False, "error": "只能操作本人绑定校区"}, status=403)
        return None
    return session


# ── 初始化表 ──────────────────────────────────────────────────────────────────

def _init_tables():
    conn = sqlite3.connect(DB, timeout=10)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS inv_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            unit        TEXT NOT NULL DEFAULT '个',
            category    TEXT NOT NULL DEFAULT '耗材',
            min_stock   INTEGER NOT NULL DEFAULT 0,
            remark      TEXT,
            created_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS inv_in (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id     INTEGER NOT NULL,
            quantity    INTEGER NOT NULL,
            unit_price  REAL,
            supplier    TEXT,
            batch_no    TEXT,
            operator    TEXT NOT NULL,
            remark      TEXT,
            created_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS inv_out (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id      INTEGER NOT NULL,
            campus       TEXT NOT NULL,
            quantity     INTEGER NOT NULL,
            purpose      TEXT,
            applicant    TEXT NOT NULL,
            status       TEXT NOT NULL DEFAULT 'pending',
            approved_by  TEXT,
            reject_reason TEXT,
            created_at   TEXT NOT NULL,
            approved_at  TEXT
        );
        CREATE TABLE IF NOT EXISTS inv_check_period (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            period_name TEXT NOT NULL,
            opened_by   TEXT NOT NULL,
            opened_at   TEXT NOT NULL,
            closed_at   TEXT
        );
        CREATE TABLE IF NOT EXISTS inv_check (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id    INTEGER NOT NULL,
            item_id      INTEGER NOT NULL,
            campus       TEXT NOT NULL,
            expected_qty INTEGER NOT NULL DEFAULT 0,
            actual_qty   INTEGER NOT NULL DEFAULT 0,
            note         TEXT,
            checker      TEXT NOT NULL,
            checked_at   TEXT NOT NULL,
            UNIQUE(period_id, item_id, campus)
        );
    """)
    conn.commit()
    conn.close()


_init_tables()


def _conn():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    return c


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _stock_map(conn, item_ids=None):
    where = ""
    if item_ids:
        ph = ",".join("?" * len(item_ids))
        where = f"WHERE item_id IN ({ph})"
    in_rows = conn.execute(
        f"SELECT item_id, SUM(quantity) s FROM inv_in {where} GROUP BY item_id",
        item_ids or [],
    ).fetchall()
    out_rows = conn.execute(
        f"SELECT item_id, SUM(quantity) s FROM inv_out WHERE status='approved' {('AND item_id IN (' + ','.join('?'*len(item_ids)) + ')') if item_ids else ''} GROUP BY item_id",
        item_ids or [],
    ).fetchall()
    stock = {r["item_id"]: r["s"] for r in in_rows}
    for r in out_rows:
        stock[r["item_id"]] = stock.get(r["item_id"], 0) - r["s"]
    return stock


@register_route("GET", "/api/inventory/items")
def list_items(http, params):
    conn = _conn()
    rows = conn.execute("SELECT * FROM inv_items ORDER BY category, name").fetchall()
    stock = _stock_map(conn)
    conn.close()
    items = []
    for r in rows:
        d = dict(r)
        d["stock"] = stock.get(r["id"], 0)
        items.append(d)
    http.send_json({"success": True, "items": items})


@register_route("POST", "/api/inventory/items")
def save_item(http, body):
    body = body or {}
    session = _assert_platform_or_hr(http)
    if not session:
        return
    name = (body.get("name") or "").strip()
    if not name:
        http.send_json({"success": False, "error": "名称不能为空"})
        return
    conn = _conn()
    item_id = body.get("id")
    if item_id:
        conn.execute(
            "UPDATE inv_items SET name=?,unit=?,category=?,min_stock=?,remark=? WHERE id=?",
            (name, body.get("unit", "个"), body.get("category", "耗材"), int(body.get("min_stock", 0)), body.get("remark", ""), item_id),
        )
    else:
        conn.execute(
            "INSERT INTO inv_items(name,unit,category,min_stock,remark,created_at) VALUES(?,?,?,?,?,?)",
            (name, body.get("unit", "个"), body.get("category", "耗材"), int(body.get("min_stock", 0)), body.get("remark", ""), _now()),
        )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("POST", "/api/inventory/items/delete")
def delete_item(http, body):
    body = body or {}
    if not _assert_platform_or_hr(http):
        return
    conn = _conn()
    conn.execute("DELETE FROM inv_items WHERE id=?", (body.get("id"),))
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("GET", "/api/inventory/in")
def list_in(http, params):
    p = params or {}
    limit = int((p.get("limit") or [50])[0])
    conn = _conn()
    rows = conn.execute(
        "SELECT i.*, t.name item_name, t.unit FROM inv_in i JOIN inv_items t ON t.id=i.item_id ORDER BY i.created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    http.send_json({"success": True, "records": [dict(r) for r in rows]})


@register_route("POST", "/api/inventory/in")
def add_in(http, body):
    item_id = body.get("item_id")
    quantity = int(body.get("quantity") or 0)
    operator = (body.get("operator") or "").strip()
    session = _assert_session_principal(http, body_name=operator)
    if not session:
        return
    if not item_id or quantity <= 0:
        http.send_json({"success": False, "error": "item_id/quantity 必填"})
        return
    conn = _conn()
    conn.execute(
        "INSERT INTO inv_in(item_id,quantity,unit_price,supplier,batch_no,operator,remark,created_at) VALUES(?,?,?,?,?,?,?,?)",
        (item_id, quantity, body.get("unit_price"), body.get("supplier", ""), body.get("batch_no", ""), operator, body.get("remark", ""), _now()),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("GET", "/api/inventory/out")
def list_out(http, params):
    p = params or {}
    campus = (p.get("campus") or [None])[0]
    status = (p.get("status") or [None])[0]
    sql = "SELECT o.*, t.name item_name, t.unit FROM inv_out o JOIN inv_items t ON t.id=o.item_id WHERE 1=1"
    args = []
    if campus:
        sql += " AND o.campus=?"
        args.append(campus)
    if status:
        sql += " AND o.status=?"
        args.append(status)
    sql += " ORDER BY o.created_at DESC LIMIT 100"
    conn = _conn()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    http.send_json({"success": True, "records": [dict(r) for r in rows]})


@register_route("POST", "/api/inventory/out")
def apply_out(http, body):
    item_id = body.get("item_id")
    campus = (body.get("campus") or "").strip()
    quantity = int(body.get("quantity") or 0)
    applicant = (body.get("applicant") or "").strip()
    if not _assert_session_principal(http, campus=campus, body_name=applicant):
        return
    if not item_id or not campus or quantity <= 0:
        http.send_json({"success": False, "error": "item_id/campus/quantity 必填"})
        return
    conn = _conn()
    stock = _stock_map(conn, [item_id]).get(item_id, 0)
    if stock < quantity:
        conn.close()
        http.send_json({"success": False, "error": f"库存不足，当前库存 {stock}"})
        return
    conn.execute(
        "INSERT INTO inv_out(item_id,campus,quantity,purpose,applicant,status,created_at) VALUES(?,?,?,?,?,'pending',?)",
        (item_id, campus, quantity, body.get("purpose", ""), applicant, _now()),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("POST", "/api/inventory/out/approve")
def approve_out(http, body):
    oid = body.get("id")
    approved_by = (body.get("approved_by") or "").strip()
    action = body.get("action")
    if not _assert_platform_or_hr_actor(
        http, approved_by, "只能以本人身份审批", "仅 HR 经理可审批"
    ):
        return
    if not oid or not approved_by or action not in ("approve", "reject"):
        http.send_json({"success": False, "error": "参数错误"})
        return
    conn = _conn()
    row = conn.execute("SELECT * FROM inv_out WHERE id=?", (oid,)).fetchone()
    if not row or row["status"] != "pending":
        conn.close()
        http.send_json({"success": False, "error": "申请不存在或已处理"})
        return
    if action == "approve":
        stock = _stock_map(conn, [row["item_id"]]).get(row["item_id"], 0)
        if stock < row["quantity"]:
            conn.close()
            http.send_json({"success": False, "error": f"库存不足，当前库存 {stock}"})
            return
        conn.execute(
            "UPDATE inv_out SET status='approved',approved_by=?,approved_at=? WHERE id=?",
            (approved_by, _now(), oid),
        )
    else:
        conn.execute(
            "UPDATE inv_out SET status='rejected',approved_by=?,reject_reason=?,approved_at=? WHERE id=?",
            (approved_by, body.get("reject_reason", ""), _now(), oid),
        )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("GET", "/api/inventory/stock")
def stock_snapshot(http, params):
    conn = _conn()
    items = conn.execute("SELECT * FROM inv_items ORDER BY category, name").fetchall()
    stock = _stock_map(conn)
    conn.close()
    result = []
    for r in items:
        d = dict(r)
        d["stock"] = stock.get(r["id"], 0)
        d["low"] = d["stock"] <= r["min_stock"]
        result.append(d)
    http.send_json({"success": True, "items": result})


@register_route("GET", "/api/inventory/check/periods")
def list_periods(http, params):
    conn = _conn()
    rows = conn.execute("SELECT * FROM inv_check_period ORDER BY opened_at DESC").fetchall()
    conn.close()
    http.send_json({"success": True, "periods": [dict(r) for r in rows]})


@register_route("POST", "/api/inventory/check/periods")
def open_period(http, body):
    name = (body.get("period_name") or "").strip()
    opened_by = (body.get("opened_by") or "").strip()
    if not _assert_platform_or_hr_actor(
        http, opened_by, "只能以本人身份开启盘点周期", "仅 HR 经理可开启盘点周期"
    ):
        return
    if not name:
        http.send_json({"success": False, "error": "period_name 必填"})
        return
    conn = _conn()
    conn.execute(
        "INSERT INTO inv_check_period(period_name,opened_by,opened_at) VALUES(?,?,?)",
        (name, opened_by, _now()),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("POST", "/api/inventory/check/periods/close")
def close_period(http, body):
    if not _assert_platform_or_hr(http):
        return
    pid = body.get("id")
    conn = _conn()
    conn.execute(
        "UPDATE inv_check_period SET closed_at=? WHERE id=? AND closed_at IS NULL",
        (_now(), pid),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("GET", "/api/inventory/check")
def list_check(http, params):
    p = params or {}
    period_id = (p.get("period_id") or [None])[0]
    campus = (p.get("campus") or [None])[0]
    sql = "SELECT c.*, t.name item_name, t.unit FROM inv_check c JOIN inv_items t ON t.id=c.item_id WHERE 1=1"
    args = []
    if period_id:
        sql += " AND c.period_id=?"
        args.append(period_id)
    if campus:
        sql += " AND c.campus=?"
        args.append(campus)
    conn = _conn()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    http.send_json({"success": True, "records": [dict(r) for r in rows]})


@register_route("POST", "/api/inventory/check")
def submit_check(http, body):
    period_id = body.get("period_id")
    item_id = body.get("item_id")
    campus = (body.get("campus") or "").strip()
    actual_qty = int(body.get("actual_qty") or 0)
    checker = (body.get("checker") or "").strip()
    if not _assert_session_principal(http, campus=campus, body_name=checker):
        return
    if not all([period_id, item_id, campus, checker]):
        http.send_json({"success": False, "error": "period_id/item_id/campus/checker 必填"})
        return
    conn = _conn()
    expected = _stock_map(conn, [item_id]).get(item_id, 0)
    conn.execute(
        """
        INSERT INTO inv_check(period_id,item_id,campus,expected_qty,actual_qty,note,checker,checked_at)
        VALUES(?,?,?,?,?,?,?,?)
        ON CONFLICT(period_id,item_id,campus) DO UPDATE SET
            actual_qty=excluded.actual_qty, note=excluded.note,
            checker=excluded.checker, checked_at=excluded.checked_at
        """,
        (period_id, item_id, campus, expected, actual_qty, body.get("note", ""), checker, _now()),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True})


@register_route("GET", "/api/inventory/campuses")
def list_campuses(http, params):
    conn = _conn()
    rows = conn.execute(
        "SELECT id, name, principal FROM campuses WHERE tenant_id=? AND status='active' ORDER BY sort_order",
        (env_tid(),),
    ).fetchall()
    conn.close()
    http.send_json({"success": True, "campuses": [dict(r) for r in rows]})
