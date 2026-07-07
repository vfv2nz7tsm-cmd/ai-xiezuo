#!/usr/bin/env python3
"""Exclude HQ platform staff from salary calculation, summary, export."""
from pathlib import Path

P = Path("/opt/jingrui-daily-v2/routes/salary.py")
t = P.read_text(encoding="utf-8")

OLD = """# 总部平台人员不参与满意度考核（导入时静默跳过，不出现在模板）
SATISFACTION_EXCLUDED_NAMES = frozenset({"郭仲奇", "黄泳翔", "管恩惠", "石曼"})"""

NEW = """# 总部平台人员不参与薪酬核算与满意度考核
SALARY_PLATFORM_EXCLUDED_NAMES = frozenset({"郭仲奇", "黄泳翔", "管恩惠", "石曼"})
SATISFACTION_EXCLUDED_NAMES = SALARY_PLATFORM_EXCLUDED_NAMES


def _is_salary_platform_staff(name=None, campus=None, staff=None):
    if staff:
        name = staff.get("name")
        campus = staff.get("campus")
    name = (name or "").strip()
    campus = (campus or "").strip()
    return name in SALARY_PLATFORM_EXCLUDED_NAMES or campus == "总部"
"""

if OLD not in t:
    if "_is_salary_platform_staff" in t:
        print("already patched")
    else:
        raise SystemExit("anchor missing")
else:
    t = t.replace(OLD, NEW, 1)

OLD_LIST = """    return [dict(r) for r in rows if _is_active_staff(r["status"])]"""

NEW_LIST = """    return [
        dict(r) for r in rows
        if _is_active_staff(r["status"]) and not _is_salary_platform_staff(staff=dict(r))
    ]"""

if OLD_LIST not in t:
    raise SystemExit("_list_active_staff anchor missing")
t = t.replace(OLD_LIST, NEW_LIST, 1)

OLD_RECALC = """        staff = _find_staff_any(conn, r["name"], r["campus"])
        if staff:
            staff_list.append(staff)
            seen.add(key)"""

NEW_RECALC = """        if _is_salary_platform_staff(name=r["name"], campus=r["campus"]):
            continue
        staff = _find_staff_any(conn, r["name"], r["campus"])
        if staff and not _is_salary_platform_staff(staff=staff):
            staff_list.append(staff)
            seen.add(key)"""

if OLD_RECALC not in t:
    raise SystemExit("_list_staff_for_recalc anchor missing")
t = t.replace(OLD_RECALC, NEW_RECALC, 1)

OLD_FETCH = """    items = [_row_to_summary(r) for r in rows]
    for item in items:
        _attach_salary_breakdown(conn, month, item)
    return items"""

NEW_FETCH = """    items = [
        _row_to_summary(r) for r in rows
        if not _is_salary_platform_staff(name=r["name"], campus=r["campus"])
    ]
    for item in items:
        _attach_salary_breakdown(conn, month, item)
    return items"""

if OLD_FETCH not in t:
    raise SystemExit("_fetch_summary_rows anchor missing")
t = t.replace(OLD_FETCH, NEW_FETCH, 1)

# satisfaction template uses same names constant — update check to helper for campus safety
t = t.replace(
    'if (r.get("name") or "").strip() in SATISFACTION_EXCLUDED_NAMES:',
    'if _is_salary_platform_staff(name=(r.get("name") or "").strip(), campus=(r.get("campus") or "").strip()):',
    1,
)
t = t.replace(
    "if name in SATISFACTION_EXCLUDED_NAMES:",
    "if _is_salary_platform_staff(name=name, campus=campus):",
    1,
)

P.write_text(t, encoding="utf-8")
print("salary.py patched")
