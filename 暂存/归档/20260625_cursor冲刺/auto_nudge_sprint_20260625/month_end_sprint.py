#!/usr/bin/env python3
"""月末冲刺看板 - 每天上午10:00推送目标缺口与行动建议"""
import json
import sys
from datetime import datetime

SCRIPT_DIR = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)

from ops_alerts_engine import _connect_reports, eval_target_gap, load_app_config, send_wecom_markdown


def _generate_action_plan(gap_wan, days_remaining, campus):
    """生成月末冲刺行动建议"""
    daily_need = gap_wan / days_remaining if days_remaining > 0 else gap_wan
    plans = [f"**每日需达成 {daily_need:.1f}万 消课**"]

    if daily_need < 1.0:
        plans.append("- ✅ 目标可达成：正常排课 + 催补课即可")
    elif daily_need < 2.0:
        plans.append("- ⚠️ 需加速：联系待补课学员，优先安排本周")
        plans.append("- 💡 激活库存课时较多的学员")
    else:
        plans.append("- 🚨 目标压力大：动员所有教练催课")
        plans.append("- 💡 考虑周末加课、私教课转班课")
        plans.append("- 📞 校长亲自联系高库存学员")

    return "\n".join(plans)


def format_sprint_message(date, alerts):
    """格式化月末冲刺推送消息"""
    if not alerts:
        return ""

    sections = [f"## 月末冲刺看板 · {date}\n"]
    days_remaining = alerts[0]["meta"]["days_remaining"]

    for alert in alerts:
        sections.append(f"### {alert['title']}")
        for line in alert.get("lines", []):
            sections.append(line)

        gap_wan = alert["meta"]["gap_wan"]
        days = alert["meta"]["days_remaining"]
        campus = alert["title"].split()[0]

        sections.append("\n**📋 行动建议**")
        sections.append(_generate_action_plan(gap_wan, days, campus))
        sections.append("")

    sections.append(f"> 数据来源：日报人工填报 · 距月底还有 {days_remaining} 天")
    return "\n".join(sections).strip()


def main():
    cfg = load_app_config()
    date = datetime.now().strftime("%Y-%m-%d")

    conn = _connect_reports()
    try:
        alerts, meta = eval_target_gap(conn, date, cfg, cfg.get("campus_aliases"))
    finally:
        conn.close()

    if not alerts:
        print(json.dumps({
            "success": True,
            "message": "无月末冲刺目标缺口",
            "meta": meta,
        }, ensure_ascii=False))
        return 0

    text = format_sprint_message(date, alerts)
    result = send_wecom_markdown(text, cfg)

    print(json.dumps({
        "success": result.get("success"),
        "date": date,
        "alerts": len(alerts),
        "push": result,
        "message": f"已推送 {len(alerts)} 个校区冲刺提醒",
    }, ensure_ascii=False))

    return 0 if result.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
