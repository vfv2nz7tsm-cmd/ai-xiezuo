"""统一运行时真源读取：人员、校区、别名、校长、目标视图。"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from typing import Any

BASE_DIR = os.environ.get("JINGRUI_BASE_DIR", "/opt/jingrui-daily-v2")
REPORTS_DB = os.environ.get(
    "JINGRUI_REPORTS_DB",
    os.path.join(BASE_DIR, "data", "reports.sqlite3"),
)
JINGRUI_DB = os.environ.get("JINGRUI_DB", os.path.join(BASE_DIR, "jingrui.db"))

ACTIVE_STATUSES = frozenset({"active", "正式"})
INACTIVE_STATUSES = frozenset({"inactive", "离职", "停用", "禁用"})
PLATFORM_CONSOLE_BREAK_GLASS = frozenset({
    "郭仲奇", "黄泳翔", "管恩惠", "石曼", "陈婷",
})


def base_dir() -> str:
    return BASE_DIR


def reports_db_path() -> str:
    return REPORTS_DB


def jingrui_db_path() -> str:
    return JINGRUI_DB


def _is_active_status(status: str | None) -> bool:
    s = (status or "active").strip()
    if s in INACTIVE_STATUSES:
        return False
    return s in ACTIVE_STATUSES


def _reports_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(REPORTS_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _jingrui_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def load_active_staff(tenant_id: int = 1) -> list[dict[str, Any]]:
    """在职人员扁平列表（仅 staff_members）。"""
    people: list[dict[str, Any]] = []
    if not os.path.isfile(REPORTS_DB):
        return people
    with _reports_conn() as conn:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(staff_members)").fetchall()}
        select_cols = ["name", "campus", "position", "role", "status", "sort_order"]
        for optional in ("phone", "wecom_userid"):
            if optional in cols:
                select_cols.append(optional)
        rows = conn.execute(
            f"""
            SELECT {", ".join(select_cols)}
            FROM staff_members
            WHERE tenant_id=?
            ORDER BY campus, sort_order, id
            """,
            (tenant_id,),
        ).fetchall()
    for row in rows:
        if not _is_active_status(row["status"]):
            continue
        name = (row["name"] or "").strip()
        if not name:
            continue
        people.append({
            "name": name,
            "campus": (row["campus"] or "").strip(),
            "position": (row["position"] or "").strip(),
            "role": (row["role"] or "").strip(),
            "phone": (row["phone"] if "phone" in row.keys() else "") or "",
            "wecom_userid": (row["wecom_userid"] if "wecom_userid" in row.keys() else "") or "",
        })
    return people


def staff_lookup(
    name: str,
    campus: str | None = None,
    tenant_id: int = 1,
) -> list[dict[str, Any]]:
    name = (name or "").strip()
    if not name:
        return []
    campus = (campus or "").strip()
    hits = [p for p in load_active_staff(tenant_id) if p["name"] == name]
    if campus:
        hits = [p for p in hits if p["campus"] == campus]
    return hits


def validate_wecom_map_record(record: dict[str, Any] | None, tenant_id: int = 1) -> dict[str, Any] | None:
    """映射记录须对应当前在职 name+campus，否则视为失效。"""
    if not record:
        return None
    name = (record.get("name") or "").strip()
    campus = (record.get("campus") or "").strip()
    hits = staff_lookup(name, campus, tenant_id=tenant_id)
    if len(hits) == 1:
        return hits[0]
    return None


def is_platform_console_active(name: str, campus: str = "", tenant_id: int = 1) -> bool:
    """
    平台管理权限：break-glass 姓名须当前在职；或总部在职且 role=ops。
    校区主管/非总部员工不得自动获得平台权限。
    """
    name = (name or "").strip()
    if not name:
        return False
    active_hits = staff_lookup(name, tenant_id=tenant_id)
    if not active_hits:
        return False
    if name in PLATFORM_CONSOLE_BREAK_GLASS:
        return True
    for person in active_hits:
        if (person.get("campus") or "").strip() != "总部":
            continue
        if (person.get("role") or "").lower() == "ops":
            return True
    return False


def load_active_campuses(tenant_id: int = 1) -> list[dict[str, Any]]:
    if not os.path.isfile(REPORTS_DB):
        return []
    with _reports_conn() as conn:
        rows = conn.execute(
            """
            SELECT name, principal, sort_order, status
            FROM campuses
            WHERE tenant_id=? AND COALESCE(status, 'active')='active'
            ORDER BY sort_order, id
            """,
            (tenant_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def load_campus_aliases(tenant_id: int = 1) -> dict[str, str]:
    if not os.path.isfile(REPORTS_DB):
        return {}
    with _reports_conn() as conn:
        rows = conn.execute(
            "SELECT alias, campus_name FROM campus_aliases WHERE tenant_id=? ORDER BY alias",
            (tenant_id,),
        ).fetchall()
    return {(r["alias"] or "").strip(): (r["campus_name"] or "").strip() for r in rows if r["alias"]}


def load_active_principals(tenant_id: int = 1) -> dict[str, str]:
    """校区 -> 当前在职校长姓名（staff_members.role=principal）。"""
    principals: dict[str, str] = {}
    for person in load_active_staff(tenant_id):
        role = (person.get("role") or "").lower()
        pos = person.get("position") or ""
        if role == "principal" or "校长" in pos:
            campus = person["campus"]
            if campus and campus not in principals:
                principals[campus] = person["name"]
    return principals


def _default_target_month() -> str:
    return datetime.now().strftime("%Y-%m")


def load_goals_compat_view(
    target_month: str | None = None,
    aliases: dict[str, str] | None = None,
    tenant_id: int = 1,
) -> dict[str, Any]:
    """从 jingrui.db 生成与 /api/goals 兼容的视图。"""
    aliases = aliases or load_campus_aliases(tenant_id)
    month = (target_month or "").strip()
    if not month and os.path.isfile(JINGRUI_DB):
        with _jingrui_conn() as conn:
            row = conn.execute(
                "SELECT month FROM campus_targets WHERE tenant_id=? ORDER BY month DESC LIMIT 1",
                (tenant_id,),
            ).fetchone()
            month = row["month"] if row else _default_target_month()
    if not month:
        month = _default_target_month()

    campus_targets: dict[str, dict[str, Any]] = {}
    personal_goals: dict[str, dict[str, dict[str, Any]]] = {}

    if not os.path.isfile(JINGRUI_DB):
        return {"target_month": month, "campus_targets": {}, "personal_goals": {}}

    with _jingrui_conn() as conn:
        campus_rows = conn.execute(
            """
            SELECT campus, revenue, renewal, new_students
            FROM campus_targets
            WHERE month=? AND tenant_id=?
            ORDER BY campus
            """,
            (month, tenant_id),
        ).fetchall()
        personal_rows = conn.execute(
            """
            SELECT name, campus, role, revenue, consume
            FROM personal_targets
            WHERE month=? AND tenant_id=?
            ORDER BY campus, name
            """,
            (month, tenant_id),
        ).fetchall()

    for row in campus_rows:
        official = aliases.get(row["campus"], row["campus"])
        campus_targets[official] = {
            "revenue": float(row["revenue"] or 0),
            "consume": float(row["renewal"] or 0),
            "newCards": int(row["new_students"] or 0),
            "newRevenue": float(row["revenue"] or 0),
        }

    for row in personal_rows:
        campus = aliases.get(row["campus"], row["campus"])
        personal_goals.setdefault(campus, {})[row["name"]] = {
            "consume": float(row["consume"] or 0),
            "newRevenue": float(row["revenue"] or 0),
            "visitCount": 0,
            "role": row["role"] or "",
        }

    return {
        "target_month": month,
        "campus_targets": campus_targets,
        "personal_goals": personal_goals,
    }


def count_stale_wecom_maps(tenant_id: int = 1) -> int:
    if not os.path.isfile(REPORTS_DB):
        return 0
    stale = 0
    with _reports_conn() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT name, campus FROM staff_wecom_map").fetchall()
    for row in rows:
        if not validate_wecom_map_record(dict(row), tenant_id=tenant_id):
            stale += 1
    return stale


def principal_source_diffs(tenant_id: int = 1) -> list[dict[str, str]]:
    """campuses.principal 与 active principal 差异（脱敏摘要）。"""
    diffs: list[dict[str, str]] = []
    db_principals = {
        (c["name"] or "").strip(): (c.get("principal") or "").strip()
        for c in load_active_campuses(tenant_id)
    }
    active = load_active_principals(tenant_id)
    for campus, table_principal in db_principals.items():
        if not campus:
            continue
        staff_principal = active.get(campus, "")
        if table_principal and staff_principal and table_principal != staff_principal:
            diffs.append({
                "campus": campus,
                "campuses_table": table_principal,
                "active_staff": staff_principal,
            })
    return diffs
