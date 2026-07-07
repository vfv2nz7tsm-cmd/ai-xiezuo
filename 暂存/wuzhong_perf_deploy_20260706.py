#!/usr/bin/env python3
"""吴忠课时费单价恢复 + performance_pay 列补齐 — 生产补丁脚本"""
from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path("/opt/jingrui-daily-v2")
TS = datetime.now().strftime("%Y%m%d_%H%M%S")
SUFFIX = f"wuzhong_rates_restore_{TS}"

LESSON = ROOT / "tools/lesson_sessions.py"
SALARY = ROOT / "routes/salary.py"
HTML = ROOT / "html/salary_content.html"

LESSON_RATES_OLD = '''# 全区统一职级单价（2026-06-11 制度：吴忠/银川同一套，初70/中80/高90，实习=初级半价35）
LEVEL_RATES = {
    "初级": 70,
    "中级": 80,
    "高级": 90,
    "primary": 70,
    "middle": 80,
    "senior": 90,
    "junior": 70,
    "intermediate": 80,
}

STANDARD_COACH_LEVELS = frozenset(LEVEL_RATES.keys())

# 兼容旧 import
COACH_LEVEL_RATES = LEVEL_RATES
CAMPUS_LEVEL_RATES = {"default": LEVEL_RATES}


def _campus_bucket(campus: str | None) -> str:
    """保留兼容；单价已不再按 bucket 分叉。"""
    c = (campus or "").strip()
    return "wuzhong" if "吴忠" in c else "yinchuan"'''


LESSON_RATES_NEW = '''# 银川 8 校 vs 吴忠校区职级单价（2026-07-06 恢复吴忠 50/60/70；银川 70/80/90）
CAMPUS_LEVEL_RATES = {
    "yinchuan": {
        "初级": 70, "中级": 80, "高级": 90,
        "primary": 70, "middle": 80, "senior": 90,
        "junior": 70, "intermediate": 80,
    },
    "wuzhong": {
        "初级": 50, "中级": 60, "高级": 70,
        "primary": 50, "middle": 60, "senior": 70,
        "junior": 50, "intermediate": 60,
    },
}

STANDARD_COACH_LEVELS = frozenset(
    {"初级", "中级", "高级", "primary", "middle", "senior", "junior", "intermediate"}
)

# 兼容旧 import（银川单价表）
COACH_LEVEL_RATES = CAMPUS_LEVEL_RATES["yinchuan"]
LEVEL_RATES = COACH_LEVEL_RATES


def _campus_bucket(campus: str | None) -> str:
    c = (campus or "").strip()
    return "wuzhong" if "吴忠" in c else "yinchuan"'''


LESSON_CAMPUS_RATE_OLD = '''def campus_level_rate(campus: str | None, coach_level: str | None) -> int | None:
    """全区统一职级全价基准单价（不含实习半价、不含课节人数半价）。"""
    level = (coach_level or "").strip()
    if level not in STANDARD_COACH_LEVELS:
        return None
    return LEVEL_RATES.get(level)'''


LESSON_CAMPUS_RATE_NEW = '''def campus_level_rate(campus: str | None, coach_level: str | None) -> int | None:
    """按校区与职级返回全价基准单价（不含实习半价、不含课节人数半价）。"""
    level = (coach_level or "").strip()
    if level not in STANDARD_COACH_LEVELS:
        return None
    bucket = _campus_bucket(campus)
    return CAMPUS_LEVEL_RATES[bucket].get(level)'''


LESSON_INTERN_OLD = '        primary = campus_level_rate(campus, "初级") or LEVEL_RATES["初级"]'
LESSON_INTERN_NEW = '        primary = campus_level_rate(campus, "初级") or CAMPUS_LEVEL_RATES[_campus_bucket(campus)]["初级"]'


COACH_META_OLD = '''def _coach_rate_meta(staff):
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
        source_label = f"实习职级 · 初级 {primary} 半价 → {unit_rate} 元/节"'''


COACH_META_NEW = '''def _coach_rate_meta(staff):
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
    bucket_label = "吴忠" if "吴忠" in campus else "银川"
    if coach_level in COACH_LEVEL_RATES or coach_level in ("初级", "中级", "高级"):
        base = campus_level_rate(campus, coach_level) or int(COACH_LEVEL_RATES.get(coach_level, 0))
        if intern:
            source = "intern_half"
            source_label = (
                f"实习半价 · {bucket_label} {coach_level or '实习'} "
                f"{base}→{unit_rate} 元/节"
            )
        elif per_session_rate > 0 and unit_rate != base:
            source = "per_session_rate"
            source_label = f"花名册单价 {per_session_rate} 元/节（{coach_level} 标准 {base}）"
        else:
            source = "coach_level"
            campus_note = f"（{bucket_label}）" if "吴忠" in campus else ""
            source_label = f"职级 {coach_level}{campus_note} → {unit_rate} 元/节"
    elif coach_level == "实习":
        source = "intern_half"
        primary = campus_level_rate(campus, "初级") or CAMPUS_LEVEL_RATES[_campus_bucket(campus)]["初级"]
        source_label = f"实习职级 · {bucket_label} 初级 {primary} 半价 → {unit_rate} 元/节"'''


STAFF_HELPERS = '''

def _find_staff_any(conn, name, campus):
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
  return dict(row) if row else None


def _list_staff_for_recalc(conn, month):
    staff_list = _list_active_staff(conn)
    seen = {(s["name"], s["campus"]) for s in staff_list}
    rows = conn.execute(
        """
        SELECT DISTINCT name, campus FROM monthly_salary_summary
        WHERE month=? AND COALESCE(status, 'draft')='draft'
        """,
        (month,),
    ).fetchall()
    for r in rows:
        key = (r["name"], r["campus"])
        if key in seen:
            continue
        staff = _find_staff_any(conn, r["name"], r["campus"])
        if staff:
            staff_list.append(staff)
            seen.add(key)
    return staff_list
'''


def patch_lesson(text: str) -> str:
    for old, new in [
        (LESSON_RATES_OLD, LESSON_RATES_NEW),
        (LESSON_CAMPUS_RATE_OLD, LESSON_CAMPUS_RATE_NEW),
        (LESSON_INTERN_OLD, LESSON_INTERN_NEW),
    ]:
        if old not in text:
            raise SystemExit(f"lesson_sessions: block missing: {old[:40]}...")
        text = text.replace(old, new, 1)
    return text


def patch_salary(text: str) -> str:
    if COACH_META_OLD in text:
        text = text.replace(COACH_META_OLD, COACH_META_NEW, 1)
    elif "bucket_label" in text:
        print("salary: _coach_rate_meta already has bucket_label")
    else:
        raise SystemExit("salary: _coach_rate_meta block missing")

    if "_list_staff_for_recalc" not in text:
        anchor = "def _list_active_staff(conn):"
        if anchor not in text:
            raise SystemExit("salary: _list_active_staff anchor missing")
        text = text.replace(anchor, STAFF_HELPERS.strip() + "\n\n" + anchor, 1)

    old_find_month = '''def _find_staff_for_month(conn, month, name, campus):
    from tools.staff_monthly import find_staff_for_month
    return find_staff_for_month(conn, month, name, campus, _find_staff)'''
    new_find_month = '''def _find_staff_for_month(conn, month, name, campus):
    from tools.staff_monthly import find_staff_for_month
    staff = find_staff_for_month(conn, month, name, campus, _find_staff)
    if staff:
        return staff
    return _find_staff_any(conn, name, campus)'''
    if old_find_month in text:
        text = text.replace(old_find_month, new_find_month, 1)

    old_calc = "        staff_list = _list_active_staff(conn)"
    new_calc = "        staff_list = _list_staff_for_recalc(conn, month)"
    if old_calc in text:
        text = text.replace(old_calc, new_calc, 1)

    # DDL + migration
    if "performance_pay REAL" not in text:
        text = text.replace(
            "                performance_base INTEGER,",
            "                performance_base INTEGER,\n                performance_pay REAL,",
            1,
        )
        text = text.replace(
            '        if "attendance_note" not in cols:\n'
            '            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN attendance_note TEXT")',
            '        if "attendance_note" not in cols:\n'
            '            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN attendance_note TEXT")\n'
            '        if "performance_pay" not in cols:\n'
            '            conn.execute("ALTER TABLE monthly_salary_summary ADD COLUMN performance_pay REAL DEFAULT 0")',
            1,
        )

    # _row_to_summary
    if '"performance_pay"' not in text.split("_row_to_summary")[1][:800]:
        text = text.replace(
            '        "performance_base": row["performance_base"],',
            '        "performance_base": row["performance_base"],\n'
            '        "performance_pay": row["performance_pay"] if "performance_pay" in row.keys() else 0,',
            1,
        )

    # UPDATE branch
    old_update = '''            UPDATE monthly_salary_summary SET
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
            ),'''

    new_update = '''            UPDATE monthly_salary_summary SET
              role=?, base_salary=?, performance_base=?, performance_pay=?,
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
                values["fixed_performance_pay"],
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
            ),'''
    if old_update in text:
        text = text.replace(old_update, new_update, 1)
    elif "performance_pay=?" in text:
        print("salary: UPDATE already has performance_pay")
    else:
        raise SystemExit("salary: UPDATE block missing")

    old_insert_hdr = '''            INSERT INTO monthly_salary_summary (
              month, name, campus, role, base_salary, performance_base,
              new_sign_amt, renew_amt, refund_amt,
              new_sign_commission, renew_commission, total_commission,
              lessons_total, session_fee, consume_amt, consume_rate,
              session_rate_coef, attendance_deduction, manual_deduction, deduction_note, total_payable,
              status, created_at, updated_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'''

    new_insert_hdr = '''            INSERT INTO monthly_salary_summary (
              month, name, campus, role, base_salary, performance_base, performance_pay,
              new_sign_amt, renew_amt, refund_amt,
              new_sign_commission, renew_commission, total_commission,
              lessons_total, session_fee, consume_amt, consume_rate,
              session_rate_coef, attendance_deduction, manual_deduction, deduction_note, total_payable,
              status, created_at, updated_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'''

    if old_insert_hdr in text:
        text = text.replace(old_insert_hdr, new_insert_hdr, 1)
        text = text.replace(
            """                role,
                values["base_salary"],
                performance_base,
                values["new_sign_amt"],""",
            """                role,
                values["base_salary"],
                performance_base,
                values["fixed_performance_pay"],
                values["new_sign_amt"],""",
            1,
        )
    elif "performance_pay," in text and "INSERT INTO monthly_salary_summary" in text:
        print("salary: INSERT already has performance_pay")

  # CSV
    old_headers = '''    headers = [
        "月份", "员工编号", "姓名", "校区", "岗位", "底薪", "课时费",
        "新签提成", "续费提成", "提成合计", "考勤扣款", "考勤说明", "手动扣款", "扣款说明", "应发合计",
    ]'''
    new_headers = '''    headers = [
        "月份", "员工编号", "姓名", "校区", "岗位", "底薪", "绩效工资",
        "课时费", "新签提成", "续费提成", "提成合计", "考勤扣款", "考勤说明", "手动扣款", "扣款说明", "应发合计",
    ]'''
    if old_headers in text:
        text = text.replace(old_headers, new_headers, 1)

    old_row = '''            r["base_salary"] or 0,
            round(float(r["session_fee"] or 0), 2),'''
    new_row = '''            r["base_salary"] or 0,
            round(float(r["performance_pay"] if "performance_pay" in r.keys() else 0), 2),
            round(float(r["session_fee"] or 0), 2),'''
    if old_row in text:
        text = text.replace(old_row, new_row, 1)

    old_import = '''from lesson_sessions import (
    COACH_LEVEL_RATES,
    campus_level_rate,'''
    new_import = '''from lesson_sessions import (
    COACH_LEVEL_RATES,
    CAMPUS_LEVEL_RATES,
    _campus_bucket,
    campus_level_rate,'''
    if old_import in text:
        text = text.replace(old_import, new_import, 1)

    return text


def patch_html(text: str) -> str:
    if ">绩效<" in text and ">绩效工资<" not in text:
        text = text.replace('<th class="num">绩效</th>', '<th class="num">绩效工资</th>', 1)
    return text


def main():
    for p in (LESSON, SALARY, HTML):
        shutil.copy2(p, p.with_name(p.name + f".bak.{SUFFIX}"))

    lesson_text = patch_lesson(LESSON.read_text(encoding="utf-8"))
    LESSON.write_text(lesson_text, encoding="utf-8")

    salary_text = patch_salary(SALARY.read_text(encoding="utf-8"))
    SALARY.write_text(salary_text, encoding="utf-8")

    html_text = patch_html(HTML.read_text(encoding="utf-8"))
    HTML.write_text(html_text, encoding="utf-8")

    print(f"patched ok, backups suffix={SUFFIX}")


if __name__ == "__main__":
    main()
