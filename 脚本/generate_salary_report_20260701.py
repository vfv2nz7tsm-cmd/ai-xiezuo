#!/usr/bin/env python3
"""从含绩效分项的 salary JSON 生成 HTML 报告。"""
import json
import sys
from pathlib import Path

ROLE_LABEL = {
    "coach": "教练",
    "consult": "教务",
    "principal": "校长",
    "ops": "运营",
    "admin": "行政",
}


def fmt_money(v):
    if v is None:
        return "—"
    return f"{float(v):,.2f}"


def fmt_zero(v):
    if v is None or float(v) == 0:
        return "—"
    return f"{float(v):,.2f}"


def fmt_pct(v):
    if v is None:
        return "—"
    return f"{float(v) * 100:.1f}%"


def render_row(it):
    half_est = float(it.get("halfyear_estimate") or 0)
    monthly_perf = float(it.get("monthly_performance") or 0)
    is_half = str(it.get("perf_type", "")).startswith("halfyear")
    pay_date = it.get("halfyear_pay_date") or ""
    return f"""<tr>
<td>{it['name']}</td>
<td>{ROLE_LABEL.get(it['role'], it['role'])}</td>
<td class="num">{fmt_money(it['base_salary'])}</td>
<td class="num">{fmt_zero(it['session_fee'])}</td>
<td class="num">{fmt_zero(it.get('zone_commission', 0))}</td>
<td class="num">{fmt_zero(it.get('new_sign_commission', 0))}</td>
<td class="num">{fmt_zero(it.get('renew_commission', 0))}</td>
<td class="num">{fmt_zero(it.get('team_commission', 0))}</td>
<td class="num">{fmt_money(it['total_commission'])}</td>
<td class="num perf">{fmt_zero(monthly_perf)}</td>
<td class="num est">{fmt_zero(half_est) if is_half else '—'}</td>
<td class="num strong">{fmt_money(it['total_payable'])}</td>
<td class="note">{it.get('perf_note') or '—'}{f'<br><span class="tag">预估发放日 {pay_date}</span>' if is_half and pay_date else ''}</td>
</tr>"""


def render_campus_section(campus_block):
    rows = "".join(render_row(it) for it in campus_block["items"])
    return f"""
<h2>{campus_block['campus']}（{campus_block['count']}人）</h2>
<div class="table-wrap"><table>
<thead><tr>
<th>姓名</th><th>角色</th>
<th>底薪</th><th>课时费</th>
<th class="col-zone">片区2%</th><th>新签佣</th><th>续费佣</th><th>团提</th><th>提成计</th>
<th class="col-perf">当月绩效</th><th class="col-est">半年预估</th>
<th>应发合计</th><th>绩效说明</th>
</tr></thead>
<tbody>{rows}</tbody>
<tfoot><tr>
<td colspan="2">小计</td>
<td class="num">{fmt_money(campus_block['base'])}</td>
<td class="num">{fmt_money(campus_block['session_fee'])}</td>
<td class="num">{fmt_zero(campus_block.get('zone_commission', 0))}</td>
<td class="num">{fmt_zero(campus_block.get('new_sign_commission', 0))}</td>
<td class="num">{fmt_zero(campus_block.get('renew_commission', 0))}</td>
<td class="num">{fmt_zero(campus_block.get('team_commission', 0))}</td>
<td class="num">{fmt_money(campus_block.get('total_commission', 0))}</td>
<td class="num">{fmt_zero(campus_block.get('monthly_performance', 0))}</td>
<td class="num">{fmt_zero(campus_block.get('halfyear_estimate', 0))}</td>
<td class="num strong">{fmt_money(campus_block['payable'])}</td>
<td></td>
</tr></tfoot>
</table></div>"""


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
        "/Users/sardguo/Desktop/AI工作台/暂存/2026-06自动薪酬试算/salary_2026-06_perf.json"
    )
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(
        "2026年6月校区人员薪酬自动试算_含绩效_20260701.html"
    )
    data = json.loads(src.read_text(encoding="utf-8"))
    t = data["totals"]
    pol = data.get("policy_notes", {})
    month = data["month"]
    y, m = month.split("-")
    pay_date = data.get("salary_pay_date") or ""
    payroll_rule = data.get("payroll_rule") or "次月15日发薪"
    sections = "".join(render_campus_section(c) for c in data["campuses"])

    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{y}年{int(m)}月 薪酬试算（含绩效）</title>
<style>
:root{{--ink:#1a2332;--muted:#64748b;--brand:#0f6b4f;--perf:#7c3aed;--bg:#f6f8f7;--line:#e2e8f0}}
*{{box-sizing:border-box}}body{{margin:0;font:13px/1.5 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--bg);padding:24px 14px}}
.wrap{{max-width:1440px;margin:0 auto}}
h1{{font-size:21px;margin:0 0 4px}}.sub{{color:var(--muted);font-size:12px;margin-bottom:14px}}
.cards{{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;min-width:130px}}
.card .v{{font-size:20px;font-weight:700;color:var(--brand)}}.card .v.perf{{color:var(--perf)}}
.card .k{{font-size:11px;color:var(--muted);margin-top:2px}}
.policy{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-bottom:14px;font-size:12.5px}}
.policy li{{margin:3px 0}}
h2{{font-size:15px;margin:22px 0 8px}}
.table-wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:#fff}}
table{{width:100%;border-collapse:collapse;min-width:1280px;font-size:12px}}
th{{background:#eef4f1;padding:6px 8px;text-align:left;white-space:nowrap}}
th.col-zone{{background:#f3efff}}th.col-perf{{background:#f5f0ff;color:var(--perf)}}th.col-est{{background:#fffbeb;color:#b45309}}
td.est{{color:#b45309}}
.tag{{display:inline-block;margin-top:3px;padding:1px 5px;border-radius:4px;background:#fff7ed;color:#b45309;font-size:10px}}
td{{padding:5px 8px;border-top:1px solid var(--line)}}
td.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.perf{{color:var(--perf)}}
td.strong{{font-weight:700;color:var(--brand)}}
td.strong-settle{{font-weight:700;color:var(--perf)}}
td.note{{color:var(--muted);font-size:11px;min-width:180px;white-space:normal}}
tfoot td{{font-weight:700;background:#f8faf9}}
.foot{{color:var(--muted);font-size:11px;margin-top:18px}}
</style></head><body><div class="wrap">
<h1>{y}年{int(m)}月 薪酬自动试算（含绩效分项）</h1>
<div class="sub">生成 {data['generated_at']} · {payroll_rule}：{y}年{int(m)}月工资于 <strong>{pay_date}</strong> 发放 · 半年预估不计入应发（H1→7/15，H2→次年1/15）</div>

<div class="cards">
<div class="card"><div class="v">¥{fmt_money(t['payable'])}</div><div class="k">应发合计（含绩效）</div></div>
<div class="card"><div class="v">¥{fmt_money(t['payable_core'])}</div><div class="k">原口径（底薪+课时+提成）</div></div>
<div class="card"><div class="v perf">¥{fmt_money(t['performance_pay'])}</div><div class="k">绩效合计</div></div>
<div class="card"><div class="v perf">¥{fmt_money(t['monthly_performance'])}</div><div class="k">教练/教务月度绩效</div></div>
<div class="card"><div class="v perf">¥{fmt_money(t['halfyear_estimate'])}</div><div class="k">半年预估（7/15发）</div></div>
<div class="card"><div class="v">¥{fmt_money(t['commission'])}</div><div class="k">提成合计</div></div>
</div>

<ul class="policy">
<li><strong>发薪节奏：</strong>{pol.get('payroll','')}</li>
<li><strong>教练/教务月度绩效：</strong>{pol.get('coach_monthly','')}</li>
<li><strong>半年预估（不计入应发）：</strong>{pol.get('principal_halfyear','')}</li>
<li><strong>6月上线说明：</strong>{pol.get('june_launch','')}</li>
<li><strong>绩效基数：</strong>{pol.get('perf_base_rule','')}</li>
</ul>

{sections}

<div class="foot">JSON：{src}</div>
</div></body></html>"""

    out.write_text(html, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
