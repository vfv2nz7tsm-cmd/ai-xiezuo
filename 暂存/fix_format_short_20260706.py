#!/usr/bin/env python3
"""Fix corrupted formatPerformanceShort / formatCommissionShort on production."""
from pathlib import Path

p = Path("/opt/jingrui-daily-v2/html/salary_content.html")
t = p.read_text(encoding="utf-8")

broken_perf = """  function formatPerformanceShort(p) {
    const d = p.performance_detail;
    if (d && d.mode === "principal_semiannual") {
      return ;
    }
    if (isPrincipalRow(p)) return "校长月度不含绩效";
    return "";
  }

  function formatCommissionShort(p) {
    const c = p.commission_detail;
    if (!c || c.mode !== "principal_team" || c.threshold_passed) return "";
    const parts = [];
    if ((c.campus_rate || 0) < (c.campus_threshold || 0.6)) parts.push();
    if ((c.personal_rate || 0) < (c.personal_threshold || 0.8)) parts.push();
    return parts.join("；") || "双门槛未达标";
  }"""

fixed_perf = r"""  function formatPerformanceShort(p) {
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
  }"""

if broken_perf in t:
    t = t.replace(broken_perf, fixed_perf, 1)
    p.write_text(t, encoding="utf-8")
    print("fixed broken block")
elif "return `半年度考核" in t:
    print("already correct")
else:
  # try insert before formatPerformanceTip if missing entirely
    if "function formatPerformanceShort" not in t:
        insert = fixed_perf + "\n\n"
        anchor = "  function formatPerformanceTip(p) {"
        if anchor not in t:
            raise SystemExit("anchor missing")
        t = t.replace(anchor, insert + anchor, 1)
        p.write_text(t, encoding="utf-8")
        print("inserted before formatPerformanceTip")
    else:
        raise SystemExit("unknown state - manual check needed")
