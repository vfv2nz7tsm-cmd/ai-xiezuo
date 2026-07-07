#!/usr/bin/env python3
"""生产部署：staff_members 绩效工资字段 + 配置中心展示 + 花名册批量更新。

仅在 81.70.174.77 执行。运行前自动备份相关文件。
"""

from __future__ import annotations

import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path("/opt/jingrui-daily-v2")
DB = ROOT / "data" / "reports.sqlite3"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

FILES = [
    ROOT / "app.py",
    ROOT / "html" / "admin_config_content.html",
    ROOT / "routes" / "staff_export.py",
    ROOT / "routes" / "salary.py",
]

# (position_set, level_set_or_None) -> base, perf, cycle
PACKAGES: list[tuple[frozenset[str], frozenset[str] | None, int, int, str]] = [
    (frozenset({"教练"}), frozenset({"初级"}), 2450, 1050, "monthly"),
    (frozenset({"教练"}), frozenset({"中级"}), 2800, 1200, "monthly"),
    (frozenset({"教务"}), frozenset({"初级"}), 2450, 1050, "monthly"),
    (frozenset({"教务"}), frozenset({"中级"}), 2800, 1200, "monthly"),
    (frozenset({"校区校长", "校长"}), frozenset({"初级"}), 3850, 1650, "semiannual"),
    (frozenset({"校区校长", "校长"}), frozenset({"中级", "高级"}), 4200, 1800, "semiannual"),
    (frozenset({"教练主管"}), None, 3850, 1650, "semiannual"),
]


def backup_files() -> Path:
    bak = ROOT / f"backups/staff_performance_salary_{STAMP}"
    bak.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if f.exists():
            shutil.copy2(f, bak / f.name)
    shutil.copy2(DB, bak / "reports.sqlite3.bak")
    print(f"备份 → {bak}")
    return bak


def ensure_columns(conn: sqlite3.Connection) -> None:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(staff_members)").fetchall()}
    if "performance_salary" not in cols:
        conn.execute("ALTER TABLE staff_members ADD COLUMN performance_salary INTEGER")
        print("  + performance_salary")
    if "performance_pay_cycle" not in cols:
        conn.execute("ALTER TABLE staff_members ADD COLUMN performance_pay_cycle TEXT")
        print("  + performance_pay_cycle")


def resolve_package(position: str, coach_level: str | None) -> tuple[int, int, str] | None:
    pos = (position or "").strip()
    lvl = (coach_level or "").strip()
    if pos in ("校区校长", "校长") and not lvl:
        lvl = "初级"
    for positions, levels, base, perf, cycle in PACKAGES:
        if pos not in positions:
            continue
        if levels is None or lvl in levels:
            return base, perf, cycle
    return None


def bulk_update_roster(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(
        """
        SELECT id, campus, name, position, coach_level, base_salary, performance_salary
        FROM staff_members
        WHERE status IS NULL OR status != '离职'
        """
    ).fetchall()
    logs: list[str] = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for row in rows:
        pkg = resolve_package(row["position"], row["coach_level"])
        if not pkg:
            continue
        base, perf, cycle = pkg
        conn.execute(
            """
            UPDATE staff_members
            SET base_salary=?, performance_salary=?, performance_pay_cycle=?, updated_at=?
            WHERE id=?
            """,
            (base, perf, cycle, now, row["id"]),
        )
        logs.append(f"{row['campus']} {row['name']} {row['position']}/{row['coach_level'] or '-'} → 底薪{base} 绩效{perf}({cycle})")
    return logs


def patch_app_py(text: str) -> str:
    old = (
        "sql = \"SELECT name, campus, position, role, status, supervisor, need_report, sort_order, "
        "base_salary, per_session_rate, commission_rate, coach_level FROM staff_members WHERE tenant_id=?\""
    )
    new = (
        "sql = \"SELECT name, campus, position, role, status, supervisor, need_report, sort_order, "
        "base_salary, per_session_rate, commission_rate, coach_level, performance_salary, performance_pay_cycle "
        "FROM staff_members WHERE tenant_id=?\""
    )
    if old not in text:
        raise SystemExit("app.py get_roster SELECT 未匹配")
    text = text.replace(old, new, 1)

    old = '''                "coach_level": row["coach_level"],
            })
        return roster'''
    new = '''                "coach_level": row["coach_level"],
                "performance_salary": row["performance_salary"],
                "performance_pay_cycle": row["performance_pay_cycle"],
            })
        return roster'''
    text = text.replace(old, new, 1)

    old = '''                    "coach_level": person.get("coach_level") or None,
                }
        return people'''
    new = '''                    "coach_level": person.get("coach_level") or None,
                    "performance_salary": person.get("performance_salary"),
                    "performance_pay_cycle": person.get("performance_pay_cycle"),
                }
        return people'''
    text = text.replace(old, new, 1)

    old = '        if field in {"base_salary", "per_session_rate", "commission_rate", "coach_level"}:\n            return "salary_change"'
    new = '        if field in {"base_salary", "per_session_rate", "commission_rate", "coach_level", "performance_salary", "performance_pay_cycle"}:\n            return "salary_change"'
    text = text.replace(old, new, 1)

    old = '''            "base_salary", "per_session_rate", "commission_rate", "coach_level",
        )'''
    new = '''            "base_salary", "per_session_rate", "commission_rate", "coach_level",
            "performance_salary", "performance_pay_cycle",
        )'''
    text = text.replace(old, new, 1)

    old = '''                        (name, campus, position, role, status, supervisor, need_report, sort_order, base_salary, per_session_rate, commission_rate, coach_level, created_at, updated_at, tenant_id)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            name, campus, position, role, status, person.get("supervisor", ""),
                            1 if person.get("need_report", True) else 0, idx,
                            person.get("base_salary"), person.get("per_session_rate"),
                            person.get("commission_rate"), person.get("coach_level") or None,
                            now, now, self.tid,
                        ),'''
    new = '''                        (name, campus, position, role, status, supervisor, need_report, sort_order, base_salary, per_session_rate, commission_rate, coach_level, performance_salary, performance_pay_cycle, created_at, updated_at, tenant_id)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            name, campus, position, role, status, person.get("supervisor", ""),
                            1 if person.get("need_report", True) else 0, idx,
                            person.get("base_salary"), person.get("per_session_rate"),
                            person.get("commission_rate"), person.get("coach_level") or None,
                            person.get("performance_salary"), person.get("performance_pay_cycle"),
                            now, now, self.tid,
                        ),'''
    text = text.replace(old, new, 1)

    marker = "    def audit(self, action, payload, before=None, after=None, success=True, error=\"\", request_meta=None):"
    mig = '''
    def ensure_staff_performance_columns(self, conn):
        cols = {r[1] for r in conn.execute("PRAGMA table_info(staff_members)").fetchall()}
        if "performance_salary" not in cols:
            conn.execute("ALTER TABLE staff_members ADD COLUMN performance_salary INTEGER")
        if "performance_pay_cycle" not in cols:
            conn.execute("ALTER TABLE staff_members ADD COLUMN performance_pay_cycle TEXT")

'''
    if "ensure_staff_performance_columns" not in text:
        text = text.replace(marker, mig + marker, 1)

    old = "            \"\"\")\n        self.bootstrap_config_tables()\n\n    def audit(self"
    new = "            \"\"\")\n        self.bootstrap_config_tables()\n        with self.connect() as conn:\n            self.ensure_staff_performance_columns(conn)\n            conn.commit()\n\n    def audit(self"
    if old in text and "ensure_staff_performance_columns(conn)" not in text.split("bootstrap_config_tables")[1][:200]:
        text = text.replace(old, new, 1)
    return text


def patch_admin_html(text: str) -> str:
    text = text.replace(
        '<th class="salary-group" colspan="4">薪酬</th>',
        '<th class="salary-group" colspan="6">薪酬</th>',
        1,
    )
    old_head = """            <th class="col-salary salary-group">底薪</th>
            <th class="col-level salary-group">职级</th>
            <th class="col-salary salary-group">课时费</th>
            <th class="col-salary salary-group">提成%</th>"""
    new_head = """            <th class="col-salary salary-group">底薪(70%)</th>
            <th class="col-salary salary-group">绩效工资(30%)</th>
            <th class="col-level salary-group">绩效发放</th>
            <th class="col-level salary-group">职级</th>
            <th class="col-salary salary-group">课时费</th>
            <th class="col-salary salary-group">提成%</th>"""
    text = text.replace(old_head, new_head, 1)

    if "function performancePayCycleSelect" not in text:
        text = text.replace(
            "  function coachLevelSelect(value, oninput) {",
            """  function performancePayCycleSelect(value, oninput) {
    const v = (value || '').trim();
    const opts = [
      ['', '—'],
      ['monthly', '按月'],
      ['semiannual', '半年度'],
    ];
    return `<select ${oninput}>${opts.map(([val, label]) =>
      `<option value="${esc(val)}"${val === v ? ' selected' : ''}>${esc(label)}</option>`
    ).join('')}</select>`;
  }
  function coachLevelSelect(value, oninput) {""",
            1,
        )

    old_row = """          <td class="col-salary salary-group"><input type="number" min="0" step="1" value="${r.person.base_salary ?? ''}" onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'base_salary',this.value)"></td>
          <td class="col-level salary-group">${coachLevelSelect(r.person.coach_level, `onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'coach_level',this.value)"`)}</td>"""
    new_row = """          <td class="col-salary salary-group"><input type="number" min="0" step="1" value="${r.person.base_salary ?? ''}" onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'base_salary',this.value)"></td>
          <td class="col-salary salary-group"><input type="number" min="0" step="1" value="${r.person.performance_salary ?? ''}" onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'performance_salary',this.value)"></td>
          <td class="col-level salary-group">${performancePayCycleSelect(r.person.performance_pay_cycle, `onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'performance_pay_cycle',this.value)"`)}</td>
          <td class="col-level salary-group">${coachLevelSelect(r.person.coach_level, `onchange="window.jingruiAdmin.updateStaff('${esc(r.campus)}',${r.idx},'coach_level',this.value)"`)}</td>"""
    text = text.replace(old_row, new_row, 1)

    text = text.replace(
        "if (['base_salary', 'per_session_rate', 'commission_rate'].includes(k)) {",
        "if (['base_salary', 'per_session_rate', 'commission_rate', 'performance_salary'].includes(k)) {",
        1,
    )
    return text


def patch_staff_export(text: str) -> str:
    text = text.replace(
        '    "底薪（元）",\n    "提成比例（%）",',
        '    "底薪（元）",\n    "绩效工资",\n    "绩效发放周期",\n    "提成比例（%）",',
        1,
    )
    text = text.replace(
        "SELECT name, campus, position, status, base_salary, commission_rate, sort_order, id",
        "SELECT name, campus, position, status, base_salary, performance_salary, performance_pay_cycle, commission_rate, sort_order, id",
        1,
    )
    old = """            row["base_salary"] if row["base_salary"] is not None else "",
            row["commission_rate"] if row["commission_rate"] is not None else "",
"""
    new = """            row["base_salary"] if row["base_salary"] is not None else "",
            row["performance_salary"] if row["performance_salary"] is not None else "",
            row["performance_pay_cycle"] if row["performance_pay_cycle"] is not None else "",
            row["commission_rate"] if row["commission_rate"] is not None else "",
"""
    text = text.replace(old, new, 1)
    text = text.replace(
        "widths = [12, 12, 14, 16, 14, 14, 14, 12, 14, 12, 24]",
        "widths = [12, 12, 14, 16, 14, 12, 12, 14, 14, 12, 14, 12, 24]",
        1,
    )
    return text


def patch_salary_py(text: str) -> str:
    helper = '''

def _staff_col(staff, key, default=None):
    try:
        if key in staff.keys():
            return staff[key]
    except Exception:
        pass
    return default


def _fixed_performance_pay(staff) -> int:
    """花名册固定绩效工资：仅按月发放项计入当月应发预览。"""
    cycle = (str(_staff_col(staff, "performance_pay_cycle") or "")).strip().lower()
    if cycle != "monthly":
        return 0
    try:
        return int(_staff_col(staff, "performance_salary") or 0)
    except (TypeError, ValueError):
        return 0

'''
    if "_fixed_performance_pay" not in text:
        text = text.replace("def _compute_salary_values(conn, month, staff", helper + "def _compute_salary_values(conn, month, staff", 1)

    old = """    total_payable = round(
        base_salary + session_fee + total_commission
        - float(attendance_deduction or 0)
        - float(manual_deduction or 0),
        2,
    )"""
    new = """    fixed_performance = _fixed_performance_pay(staff)
    total_payable = round(
        base_salary + fixed_performance + session_fee + total_commission
        - float(attendance_deduction or 0)
        - float(manual_deduction or 0),
        2,
    )"""
    text = text.replace(old, new, 1)

    old = '        "base_salary": base_salary,\n        "performance_base": performance_base,'
    new = '''        "base_salary": base_salary,
        "performance_salary": int(_staff_col(staff, "performance_salary") or 0),
        "performance_pay_cycle": _staff_col(staff, "performance_pay_cycle") or "",
        "fixed_performance_pay": fixed_performance,
        "performance_base": performance_base,'''
    text = text.replace(old, new, 1)
    return text


def main() -> None:
    backup_files()
    for f in FILES:
        raw = f.read_text(encoding="utf-8")
        if f.name == "app.py":
            raw = patch_app_py(raw)
        elif f.name == "admin_config_content.html":
            raw = patch_admin_html(raw)
        elif f.name == "staff_export.py":
            raw = patch_staff_export(raw)
        elif f.name == "salary.py":
            raw = patch_salary_py(raw)
        f.write_text(raw, encoding="utf-8")
        print(f"已补丁 {f}")

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    ensure_columns(conn)
    logs = bulk_update_roster(conn)
    conn.commit()
    conn.close()
    print(f"\n花名册更新 {len(logs)} 人：")
    for line in logs:
        print(f"  {line}")


if __name__ == "__main__":
    main()
