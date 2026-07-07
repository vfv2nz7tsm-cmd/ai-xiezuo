#!/usr/bin/env python3
"""生产库导出 2026-06 薪酬试算（含绩效分项）。可在服务器执行。"""
import json
import sys
from collections import defaultdict
from datetime import datetime

sys.path.insert(0, "/opt/jingrui-daily-v2")
from routes import salary as s  # noqa: E402

MONTH = "2026-06"
H1_MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
H2_MONTHS = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
REVENUE_GATE = 10000.0
WAN = 10000.0
SYSTEM_PERF_START = "2026-06"  # 绩效系统上线月，此前月份不计入当月绩效发放


def perf_base_for_staff(staff):
    role = (staff.get("role") or "").lower()
    position = (staff.get("position") or "")
    base = int(staff.get("base_salary") or 0)
    if base < 2000:
        return 0
    if role == "principal" or _is_teaching_supervisor(staff["name"], MONTH):
        return round(base * 3 / 7)
    if role in ("coach", "consult"):
        return round(base * 0.25)
    return 0


def _is_teaching_supervisor(name, month):
    return bool(s._teaching_supervisor_zone(name)) and month >= "2026-06"


def perf_coef_from_rate(rate):
    if rate is None:
        return 1.0
    if rate >= 0.9:
        return 1.0
    if rate >= 0.8:
        return 0.8
    if rate >= 0.7:
        return 0.5
    return 0.0


def h1_campus_revenue(conn, campus, principal_name):
    total = 0.0
    for m in H1_MONTHS:
        p = s._aggregate_principal_reports(conn, m, campus, principal_name)
        total += p["campus_revenue"]
    return round(total, 2)


def h1_campus_revenue_target(campus):
    total = 0.0
    for m in H1_MONTHS:
        total += s._load_campus_revenue_target(m, campus) * WAN
    return round(total, 2)


def h1_zone_consume(conn, campuses):
    total = 0.0
    for m in H1_MONTHS:
        total += s._aggregate_zone_consume(conn, m, campuses)
    return round(total, 2)


def h1_zone_consume_target(conn, campuses):
    total = 0.0
    for m in H1_MONTHS:
        for campus in campuses:
            rows = conn.execute(
                """
                SELECT name FROM staff_members
                WHERE campus=? AND role='coach' AND status='active' AND need_report=1
                """,
                (campus,),
            ).fetchall()
            for row in rows:
                total += s._load_personal_consume_target(m, campus, row["name"]) * WAN
    return round(total, 2)


def month_zone_consume_target(conn, campuses, month):
    total = 0.0
    for campus in campuses:
        rows = conn.execute(
            """
            SELECT name FROM staff_members
            WHERE campus=? AND role='coach' AND status='active' AND need_report=1
            """,
            (campus,),
        ).fetchall()
        for row in rows:
            total += s._load_personal_consume_target(month, campus, row["name"]) * WAN
    return round(total, 2)


def payroll_date(month):
    """次月15日发薪：N月工资在N+1月15日发放"""
    y, m = int(month[:4]), int(month[5:7])
    if m == 12:
        return f"{y + 1}-01-15"
    return f"{y}-{m + 1:02d}-15"


def halfyear_pay_date(month):
    """H1(1-6月)→当年7月15日；H2(7-12月)→次年1月15日"""
    y, m = int(month[:4]), int(month[5:7])
    if m <= 6:
        return f"{y}-07-15"
    return f"{y + 1}-01-15"


def halfyear_label(month):
    return "H1(1-6月)" if int(month[5:7]) <= 6 else "H2(7-12月)"


def calc_monthly_performance(vals, staff, perf_base):
    role = (vals.get("role") or "").lower()
    if role not in ("coach", "consult"):
        return {
            "perf_type": "none",
            "perf_base": perf_base,
            "revenue_amt": 0,
            "revenue_gate_passed": False,
            "perf_coef": 0,
            "monthly_performance": 0,
            "perf_note": "非教练/教务，不适用月度营收绩效门槛",
        }
    revenue = round(float(vals.get("new_sign_amt") or 0) + float(vals.get("renew_amt") or 0), 2)
    gate = revenue >= REVENUE_GATE
    if not gate:
        return {
            "perf_type": "monthly_revenue_gate",
            "perf_base": perf_base,
            "revenue_amt": revenue,
            "revenue_gate_passed": False,
            "perf_coef": 0,
            "monthly_performance": 0,
            "perf_note": f"营收{revenue:,.0f}＜1万门槛，月度绩效=0",
        }
    if vals.get("consume_rate") is None:
        coef = 1.0
        pay = round(perf_base * coef, 2)
        rate_txt = "无消课目标→系数1.0"
    else:
        coef = perf_coef_from_rate(vals.get("consume_rate"))
        pay = round(perf_base * coef, 2)
        rate_txt = f"{vals.get('consume_rate')*100:.1f}%"
    return {
        "perf_type": "monthly_revenue_gate",
        "perf_base": perf_base,
        "revenue_amt": revenue,
        "revenue_gate_passed": True,
        "perf_coef": coef,
        "monthly_performance": pay,
        "perf_note": f"营收≥1万；消课率{rate_txt}→系数{coef}",
    }


def calc_halfyear_performance(conn, vals, staff, perf_base, month):
    name = staff["name"]
    campus = staff["campus"]
    role = (vals.get("role") or "").lower()
    pay_date = halfyear_pay_date(month)
    hy_label = halfyear_label(month)

    if role == "principal":
        h1_actual = h1_campus_revenue(conn, campus, name)
        h1_target = h1_campus_revenue_target(campus)
        h1_rate = round(h1_actual / h1_target, 4) if h1_target > 0 else None
        h1_capped = min(h1_rate or 0, 1.0)

        month_actual = float(vals.get("new_sign_amt") or 0)  # not right for principal
        pagg = s._aggregate_principal_reports(conn, month, campus, name)
        month_actual = pagg["campus_revenue"]
        month_target = s._load_campus_revenue_target(month, campus) * WAN
        month_rate = round(month_actual / month_target, 4) if month_target > 0 else None
        month_capped = min(month_rate or 0, 1.0)

        # 6月上线：当月只发 1 个月绩效；半年全额预估 7/15 另发
        monthly_pay = round(perf_base * month_capped, 2) if month >= SYSTEM_PERF_START else 0
        halfyear_estimate = round(perf_base * 6 * h1_capped, 2)

        return {
            "perf_type": "halfyear_principal_revenue",
            "perf_base": perf_base,
            "month_rate": month_rate,
            "month_actual": month_actual,
            "month_target": month_target,
            "halfyear_actual": h1_actual,
            "halfyear_target": h1_target,
            "halfyear_rate": h1_rate,
            "halfyear_estimate": halfyear_estimate,
            "halfyear_pay_date": pay_date,
            "monthly_performance": monthly_pay,
            "perf_note": (
                f"6月营收完成率{month_rate*100:.1f}%→当月绩效{monthly_pay:,.0f}；"
                f"{hy_label}预估{halfyear_estimate:,.0f}（{pay_date}发，不计入本月应发）"
                if month_rate is not None else "缺当月校区目标"
            ),
        }
    if _is_teaching_supervisor(name, month):
        zones = s._teaching_supervisor_zone(name)
        zone_txt = "、".join(zones)
        h1_actual = h1_zone_consume(conn, zones)
        h1_target = h1_zone_consume_target(conn, zones)
        h1_rate = round(h1_actual / h1_target, 4) if h1_target > 0 else None
        h1_capped = min(h1_rate or 0, 1.0)

        month_actual = float(vals.get("consume_amt") or 0)  # zone consume in vals for supervisor
        month_target = month_zone_consume_target(conn, zones, month)
        month_rate = round(month_actual / month_target, 4) if month_target > 0 else None
        month_capped = min(month_rate or 0, 1.0)

        monthly_pay = round(perf_base * month_capped, 2) if month >= SYSTEM_PERF_START else 0
        halfyear_estimate = round(perf_base * 6 * h1_capped, 2)

        return {
            "perf_type": "halfyear_supervisor_consume",
            "perf_base": perf_base,
            "month_rate": month_rate,
            "month_actual": month_actual,
            "month_target": month_target,
            "halfyear_actual": h1_actual,
            "halfyear_target": h1_target,
            "halfyear_rate": h1_rate,
            "halfyear_estimate": halfyear_estimate,
            "halfyear_pay_date": pay_date,
            "monthly_performance": monthly_pay,
            "perf_note": (
                f"6月片区消课完成率{month_rate*100:.1f}%→当月绩效{monthly_pay:,.0f}；"
                f"{hy_label}预估{halfyear_estimate:,.0f}（{pay_date}发，不计入本月应发）"
                if month_rate is not None else f"缺片区消课目标（{zone_txt}）"
            ),
        }
    return {
        "perf_type": "none",
        "halfyear_estimate": 0,
        "halfyear_pay_date": "",
    }


def main():
    month = sys.argv[1] if len(sys.argv) > 1 else MONTH
    out_path = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/salary_{month}_perf.json"

    results = []
    with s._connect_reports() as conn:
        for staff in s._list_active_staff(conn):
            vals = s._compute_salary_values(conn, month, staff, attendance_deduction=0.0)
            cd = vals.get("commission_detail") or {}
            mode = cd.get("mode")
            perf_base = perf_base_for_staff(staff)

            row = {
                "name": vals["name"],
                "campus": vals["campus"],
                "role": vals["role"],
                "position": staff.get("position") or "",
                "coach_level": vals.get("coach_level") or "",
                "base_salary": vals["base_salary"],
                "session_fee": vals["session_fee"],
                "new_sign_commission": vals["new_sign_commission"],
                "renew_commission": vals["renew_commission"],
                "total_commission": vals["total_commission"],
                "new_sign_amt": vals["new_sign_amt"],
                "renew_amt": vals["renew_amt"],
                "refund_amt": vals["refund_amt"],
                "consume_amt": vals["consume_amt"],
                "consume_rate": vals["consume_rate"],
                "total_payable_core": vals["total_payable"],
                "commission_mode": mode,
                "perf_base": perf_base,
            }

            if mode == "principal_team":
                row["zone_commission"] = 0
                row["team_commission"] = vals["total_commission"]
                row.update({k: cd.get(k) for k in (
                    "campus_revenue", "personal_amt", "campus_refund", "campus_rate",
                    "personal_rate", "threshold_passed", "commission_base",
                )})
            elif mode == "teaching_supervisor_zone":
                row["zone_commission"] = cd.get("zone_consume_commission") or 0
                row["team_commission"] = 0
                row["zone_campuses"] = cd.get("zone_campuses")
                row["zone_consume_amt"] = cd.get("zone_consume_amt")
            else:
                row["zone_commission"] = 0
                row["team_commission"] = 0

            hp = calc_halfyear_performance(conn, vals, staff, perf_base, month)
            mp = calc_monthly_performance(vals, staff, perf_base)
            row.update(hp)
            if hp.get("perf_type") == "none":
                row["monthly_performance"] = mp["monthly_performance"]
                row["revenue_amt"] = mp.get("revenue_amt", 0)
                row["revenue_gate_passed"] = mp.get("revenue_gate_passed", False)
                row["perf_coef"] = mp.get("perf_coef", 0)
                row["perf_note"] = mp.get("perf_note", "—")

            # 应发只含当月绩效；半年预估另列，7/15 或 1/15 发放
            perf_pay = float(row.get("monthly_performance") or 0)
            row["performance_pay"] = round(perf_pay, 2)
            row["total_payable"] = round(vals["total_payable"] + perf_pay, 2)
            results.append(row)

    by_campus = defaultdict(list)
    for r in results:
        by_campus[r["campus"]].append(r)
    campuses = []
    for campus in sorted(by_campus.keys()):
        items = sorted(by_campus[campus], key=lambda x: -x["total_payable"])
        campuses.append({
            "campus": campus,
            "count": len(items),
            "base": sum(i["base_salary"] for i in items),
            "session_fee": round(sum(i["session_fee"] for i in items), 2),
            "zone_commission": round(sum(i.get("zone_commission", 0) for i in items), 2),
            "new_sign_commission": round(sum(i["new_sign_commission"] for i in items), 2),
            "renew_commission": round(sum(i["renew_commission"] for i in items), 2),
            "team_commission": round(sum(i.get("team_commission", 0) for i in items), 2),
            "total_commission": round(sum(i["total_commission"] for i in items), 2),
            "monthly_performance": round(sum(i.get("monthly_performance", 0) for i in items), 2),
            "halfyear_estimate": round(sum(i.get("halfyear_estimate", 0) for i in items), 2),
            "performance_pay": round(sum(i.get("performance_pay", 0) for i in items), 2),
            "payable": round(sum(i["total_payable"] for i in items), 2),
            "items": items,
        })

    totals = {
        "staff": len(results),
        "base": sum(r["base_salary"] for r in results),
        "session_fee": round(sum(r["session_fee"] for r in results), 2),
        "zone_commission": round(sum(r.get("zone_commission", 0) for r in results), 2),
        "new_sign_commission": round(sum(r["new_sign_commission"] for r in results), 2),
        "renew_commission": round(sum(r["renew_commission"] for r in results), 2),
        "team_commission": round(sum(r.get("team_commission", 0) for r in results), 2),
        "commission": round(sum(r["total_commission"] for r in results), 2),
        "monthly_performance": round(sum(r.get("monthly_performance", 0) for r in results), 2),
        "halfyear_estimate": round(sum(r.get("halfyear_estimate", 0) for r in results), 2),
        "performance_pay": round(sum(r.get("performance_pay", 0) for r in results), 2),
        "payable_core": round(sum(r["total_payable_core"] for r in results), 2),
        "payable": round(sum(r["total_payable"] for r in results), 2),
    }

    out = {
        "month": month,
        "salary_pay_date": payroll_date(month),
        "payroll_rule": "次月15日发薪",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "policy_notes": {
            "payroll": f"{month}月工资（底薪+提成+当月绩效）于{payroll_date(month)}发放",
            "coach_monthly": "教练/教务：当月营收≥1万才有月度绩效；绩效=绩效基数×考核系数",
            "principal_halfyear": "校长：6月当月绩效=基数×6月营收完成率，随6月工资次月15日发；H1/H2半年全额=基数×6×半年完成率，为预估值，H1在7/15、H2在次年1/15另发，不计入当月应发",
            "supervisor_halfyear": "教学主管：当月绩效与半年预估规则同校长",
            "june_launch": "系统6月上线，6月校长/主管只核算6月单月绩效并入6月工资，不将半年预估并入6月应发",
            "perf_base_rule": "教练/教务基数=底薪×25%；校长/主管基数=底薪×3/7",
        },
        "totals": totals,
        "campuses": campuses,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(out_path, len(results))


if __name__ == "__main__":
    main()
