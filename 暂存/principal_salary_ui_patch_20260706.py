#!/usr/bin/env python3
"""Patch salary_content.html for principal row display."""
from pathlib import Path

hpath = Path("/opt/jingrui-daily-v2/html/salary_content.html")
htext = hpath.read_text(encoding="utf-8")

helpers = r"""
  function isPrincipalRow(p) {
    const role = (p.role || "").toLowerCase();
    const pos = (p.position || "");
    return role === "principal" || pos.includes("校长");
  }

  function unitRateCell(p) {
    if (isPrincipalRow(p)) {
      return `<div style="font-weight:600;">—</div><div style="font-size:11px;color:var(--muted);margin:2px 0 6px;">校长不计课时费</div>`;
    }
    return `<div style="font-weight:600;">${p.unit_rate != null ? p.unit_rate : "—"}</div>
            <div style="font-size:11px;color:var(--muted);margin:2px 0 6px;">${esc((p.session_fee_detail && p.session_fee_detail.rate_source_label) || "")}</div>
            <input type="number" class="cell-input" min="0" step="1" style="min-width:72px;"
              value="${p.per_session_rate != null ? p.per_session_rate : ""}"
              data-name="${esc(p.name)}" data-campus="${esc(p.campus)}" data-field="per_session_rate"${READONLY ? " disabled title=\"需要企微总部管理权限\"" : " title=\"花名册课时单价（实习/无职级时生效）\""}>`;
  }

  function sessionFeeCell(p, idx) {
    if (isPrincipalRow(p)) {
      return `<div>—</div><div style="font-size:11px;color:var(--muted);">不计课时费</div><button class="btn btn-ghost btn-sm" data-detail-idx="${idx}" type="button">构成</button>`;
    }
    return `<div>${Math.round(p.session_fee ?? 0)}</div><button class="btn btn-ghost btn-sm" data-detail-idx="${idx}" type="button">明细</button>`;
  }

  function reasonLine(text) {
    return text ? `<div style="font-size:11px;color:var(--muted);margin-top:4px;max-width:150px;line-height:1.35;">${esc(text)}</div>` : "";
  }
"""

if "function isPrincipalRow" not in htext:
    htext = htext.replace("  function levelWarn(p) {", helpers + "\n  function levelWarn(p) {", 1)

old = """          <td class="num" title="${esc((p.session_fee_detail && p.session_fee_detail.rate_source_label) || '')}">
            <div style="font-weight:600;">${p.unit_rate != null ? p.unit_rate : '—'}</div>
            <div style="font-size:11px;color:var(--muted);margin:2px 0 6px;">${esc((p.session_fee_detail && p.session_fee_detail.rate_source_label) || '')}</div>
            <input type="number" class="cell-input" min="0" step="1" style="min-width:72px;"
              value="${p.per_session_rate != null ? p.per_session_rate : ''}"
              data-name="${esc(p.name)}" data-campus="${esc(p.campus)}" data-field="per_session_rate"${READONLY ? ' disabled title="需要企微总部管理权限"' : ' title="花名册课时单价（实习/无职级时生效）"'}>
          </td>
          <td class="num">
            <div>${Math.round(p.session_fee ?? 0)}</div>
            <button class="btn btn-ghost btn-sm" data-detail-idx="${idx}" type="button">明细</button>
          </td>
          <td class="num" title="${esc(formatPerformanceTip(p))}">${Math.round(p.fixed_performance_pay ?? 0)}</td>
          <td class="num" title="${esc(formatCommissionTip(p))}">${Math.round(p.total_commission ?? 0)}</td>"""

new = """          <td class="num">${unitRateCell(p)}</td>
          <td class="num">${sessionFeeCell(p, idx)}</td>
          <td class="num" title="${esc(formatPerformanceTip(p))}">${Math.round(p.fixed_performance_pay ?? 0)}${reasonLine(formatPerformanceShort(p))}</td>
          <td class="num" title="${esc(formatCommissionTip(p))}">${Math.round(p.total_commission ?? 0)}${reasonLine(formatCommissionShort(p))}</td>"""

if old not in htext:
    raise SystemExit("cells block not found")
htext = htext.replace(old, new, 1)

if "formatPerformanceShort" not in htext:
    htext = htext.replace(
        "  function formatPerformanceTip(p) {",
        """  function formatPerformanceShort(p) {
    const d = p.performance_detail;
    if (d && d.mode === "principal_semiannual") {
      return `半年度考核，月发 0（基数 ${d.performance_salary || p.performance_salary || 0}）`;
    }
    if (isPrincipalRow(p)) return "校长月度不含绩效";
    return "";
  }

  function formatCommissionShort(p) {
    const c = p.commission_detail;
    if (!c || c.mode !== "principal_team" || c.threshold_passed) return "";
    const parts = [];
    if ((c.campus_rate || 0) < (c.campus_threshold || 0.6)) parts.push(`校区 ${Math.round((c.campus_rate || 0) * 100)}%<60%`);
    if ((c.personal_rate || 0) < (c.personal_threshold || 0.8)) parts.push(`个人 ${Math.round((c.personal_rate || 0) * 100)}%<80%`);
    return parts.join("；") || "双门槛未达标";
  }

  function formatPerformanceTip(p) {""",
        1,
    )

old_perf = """    const d = p.performance_detail;
    if (!d) {
      const base = p.performance_salary || 0;
      return base ? `绩效基数 ${base}（未套用加权完成率）` : '无按月绩效';
    }"""
new_perf = """    const d = p.performance_detail;
    if (d && d.mode === "principal_semiannual") {
      return `${d.reason || "校长绩效按半年度考核"}（基数 ${d.performance_salary || p.performance_salary || 0} 元，本月应发 0）`;
    }
    if (!d) {
      const base = p.performance_salary || 0;
      if (isPrincipalRow(p)) return `校长月度薪酬不含绩效（花名册基数 ${base} 元）`;
      return base ? `绩效基数 ${base}（未套用加权完成率）` : '无按月绩效';
    }"""
if old_perf in htext:
    htext = htext.replace(old_perf, new_perf, 1)

old_comm = """    if (c.mode === 'principal_team') {
      return c.threshold_passed
        ? `团队提成 ${Math.round(c.commission || 0)} 元（双门槛已达标）`
        : '团队提成 0（双门槛未达标）';
    }"""
new_comm = """    if (c.mode === 'principal_team') {
      if (c.threshold_passed) return `团队提成 ${Math.round(c.commission || 0)} 元（双门槛已达标）`;
      const campusPct = Math.round((c.campus_rate || 0) * 100);
      const personalPct = Math.round((c.personal_rate || 0) * 100);
      return `团队提成 0：校区完成率 ${campusPct}%（需≥60%，实收 ${Math.round(c.campus_revenue || 0)}/目标 ${Math.round(c.campus_target_revenue || 0)}）；个人保底 ${personalPct}%（需≥80%，业绩 ${Math.round(c.personal_amt || 0)}/保底 ${Math.round(c.personal_quota || 0)}）`;
    }"""
if old_comm in htext:
    htext = htext.replace(old_comm, new_comm, 1)

htext = htext.replace(
    "document.getElementById('detailTitle').textContent = `${p.name} · ${p.campus} · ${getMonth()} 课时费明细`;",
    "document.getElementById('detailTitle').textContent = `${p.name} · ${p.campus} · ${getMonth()} ${isPrincipalRow(p) ? '薪酬构成' : '课时费明细'}`;",
    1,
)

old_ph = "    let performanceHtml = '';\n    if (perf.mode === 'coach_weighted') {"
new_ph = """    let performanceHtml = '';
    if (perf.mode === 'principal_semiannual') {
      performanceHtml = `<div style="margin-bottom:10px;padding:10px 12px;background:var(--surface-2);border-radius:var(--radius-sm);font-size:12.5px;">
        <strong>绩效工资（校长）</strong><br>
        ${esc(perf.reason || "校长绩效按半年度考核，月度薪酬不含绩效项")}<br>
        花名册绩效基数 ${Math.round(perf.performance_salary || p.performance_salary || 0)} 元｜发放周期 ${esc(perf.cycle || "semiannual")}｜本月应发 ${Math.round(p.fixed_performance_pay || 0)} 元
      </div>`;
    } else if (perf.mode === 'coach_weighted') {"""
if old_ph in htext:
    htext = htext.replace(old_ph, new_ph, 1)

hpath.write_text(htext, encoding="utf-8")
print("patched ok")
