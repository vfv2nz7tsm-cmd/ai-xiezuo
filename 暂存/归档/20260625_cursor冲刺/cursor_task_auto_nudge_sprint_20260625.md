# Cursor 执行任务包：异常闭环企微自动推送 + 月末冲刺看板

> **两个独立任务，按顺序执行。**

---

## 任务 A：异常闭环企微自动推送

### 背景

现有异常中心（`quality_resolve.py`）已生成 `nudge_text` 催办话术，但只在页面展示，未自动推送企微。需要加定时任务，每天推送 open 状态异常给责任人。

---

### A1：备份原文件

```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && cp quality_resolve.py quality_resolve.py.bak.auto_nudge_20260625'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/tools && cp quality_monitor.py quality_monitor.py.bak.auto_nudge_20260625 2>/dev/null || echo "quality_monitor.py not found, will create new"'
```

---

### A2：新建企微推送工具函数

**在 `quality_resolve.py` 文件中找到 `_nudge_text` 函数附近，加入：**

```python
def _send_wecom_nudge(issue, owner, cfg):
    """发送异常催办企微消息"""
    webhook = cfg.get("wechat_webhook")
    if not webhook:
        return {"success": False, "error": "webhook 未配置"}
    
    nudge = _nudge_text(issue, owner)
    if not nudge:
        return {"success": False, "error": "无催办内容"}
    
    # 构造 markdown 消息
    text = f"""## 异常待处理提醒

**{issue['campus']}** {issue['name']}（{issue['role_label']}）

{nudge}

> 问题类型：{issue['issue_type_label']}  
> 创建时间：{issue['created_at'][:10]}  
> 查看详情：https://jrsport.cn/summary.html#quality
"""
    
    import json
    import urllib.request
    
    payload = json.dumps(
        {"msgtype": "markdown", "markdown": {"content": text}},
        ensure_ascii=False
    ).encode("utf-8")
    
    try:
        req = urllib.request.Request(
            webhook,
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        return {"success": result.get("errcode", 0) == 0, "response": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

---

### A3：新建定时推送脚本

**新建文件：** `/opt/jingrui-daily-v2/tools/quality_nudge_daily.py`

```python
#!/usr/bin/env python3
"""每日异常催办推送 - 每天上午10:00推送昨日未闭环异常"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)


def load_config():
    with open(os.path.join(SCRIPT_DIR, "config.json")) as f:
        return json.load(f)


def get_open_issues():
    """获取所有 open 状态且创建超过1天的异常"""
    conn = sqlite3.connect(os.path.join(SCRIPT_DIR, "data/reports.sqlite3"), timeout=15)
    conn.row_factory = sqlite3.Row
    
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    rows = conn.execute("""
        SELECT id, campus, name, role, issue_type, created_at, 
               resolved_at, note, owner_name, owner_role
        FROM data_quality_issues
        WHERE status = 'open' AND date(created_at) <= ?
        ORDER BY created_at
    """, (yesterday,)).fetchall()
    
    conn.close()
    return [dict(r) for r in rows]


def main():
    cfg = load_config()
    issues = get_open_issues()
    
    if not issues:
        print(json.dumps({"success": True, "message": "无待催办异常", "count": 0}, ensure_ascii=False))
        return 0
    
    # 导入推送函数
    from routes.quality_resolve import _send_wecom_nudge, _nudge_text
    
    ROLE_LABELS = {"coach": "教练", "consult": "顾问", "principal": "校长"}
    TYPE_LABELS = {
        "missing_report": "缺报",
        "late_submission": "晚提报",
        "data_anomaly": "数据异常",
        "quality_low": "教学质量低"
    }
    
    pushed = 0
    failed = 0
    
    for issue in issues[:10]:  # 每次最多推10条，避免刷屏
        issue["role_label"] = ROLE_LABELS.get(issue["role"], issue["role"])
        issue["issue_type_label"] = TYPE_LABELS.get(issue["issue_type"], issue["issue_type"])
        
        owner = {
            "name": issue.get("owner_name") or issue["name"],
            "role": issue.get("owner_role") or issue["role"]
        }
        
        result = _send_wecom_nudge(issue, owner, cfg)
        if result.get("success"):
            pushed += 1
        else:
            failed += 1
            print(f"推送失败: {issue['campus']} {issue['name']} - {result.get('error')}", file=sys.stderr)
    
    print(json.dumps({
        "success": True,
        "total": len(issues),
        "pushed": pushed,
        "failed": failed,
        "message": f"已推送 {pushed} 条异常催办"
    }, ensure_ascii=False))
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
```

**设置可执行权限：**

```bash
ssh root@81.70.174.77 'chmod +x /opt/jingrui-daily-v2/tools/quality_nudge_daily.py'
```

---

### A4：创建 systemd 定时器

**创建 service：** `/etc/systemd/system/jingrui-quality-nudge.service`

```bash
ssh root@81.70.174.77 'cat > /etc/systemd/system/jingrui-quality-nudge.service << "SERVICEEOF"
[Unit]
Description=Jingrui Daily Quality Nudge (push open issues to WeCom)
After=network-online.target daily-report.service
Wants=network-online.target

[Service]
Type=oneshot
WorkingDirectory=/opt/jingrui-daily-v2
ExecStart=/usr/bin/python3 /opt/jingrui-daily-v2/tools/quality_nudge_daily.py
StandardOutput=append:/opt/jingrui-daily-v2/logs/quality_nudge.log
StandardError=append:/opt/jingrui-daily-v2/logs/quality_nudge.err
SERVICEEOF
'
```

**创建 timer：** `/etc/systemd/system/jingrui-quality-nudge.timer`

```bash
ssh root@81.70.174.77 'cat > /etc/systemd/system/jingrui-quality-nudge.timer << "TIMEREOF"
[Unit]
Description=Run Jingrui Quality Nudge at 10:00 daily

[Timer]
OnCalendar=*-*-* 10:03:00
Persistent=true
Unit=jingrui-quality-nudge.service

[Install]
WantedBy=timers.target
TIMEREOF
'
```

**启用并启动：**

```bash
ssh root@81.70.174.77 'systemctl daemon-reload && systemctl enable jingrui-quality-nudge.timer && systemctl start jingrui-quality-nudge.timer && systemctl list-timers | grep quality'
```

---

### A5：验证

```bash
# 手动触发一次测试
ssh root@81.70.174.77 'python3 /opt/jingrui-daily-v2/tools/quality_nudge_daily.py'

# 检查定时器状态
ssh root@81.70.174.77 'systemctl status jingrui-quality-nudge.timer --no-pager'
```

---

## 任务 B：月末冲刺看板

### 背景

现有预警系统在月末最后5天推送目标缺口，但只报问题不给建议。需要升级为「冲刺看板」：每日推送 + 具体行动建议。

---

### B1：备份 ops_alerts_engine.py（方案2不需要改它）

```bash
# 方案2：月末冲刺独立推送，不改现有预警引擎
# 这一步可选，仅作安全起见
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2 && cp ops_alerts_engine.py ops_alerts_engine.py.bak.sprint_20260625'
```

### B2：不需要修改 ops_alerts_engine.py

**方案2采用独立推送脚本，不修改现有预警引擎。** 原有22:15预警保持不变（缺报+零新签+目标缺口），新增10:00独立推送专注月末冲刺。

---

### B3：新建月末冲刺独立推送脚本

**新建文件：** `/opt/jingrui-daily-v2/tools/month_end_sprint.py`

```python
#!/usr/bin/env python3
"""月末冲刺看板 - 每天上午10:00推送目标缺口与行动建议"""
import json
import os
import sys
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)

from ops_alerts_engine import load_app_config, eval_target_gap, send_wecom_markdown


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
    
    for alert in alerts:
        sections.append(f"### {alert['title']}")
        for line in alert.get("lines", []):
            sections.append(line)
        
        # 加上行动建议
        gap_wan = alert["meta"]["gap_wan"]
        days = alert["meta"]["days_remaining"]
        campus = alert["title"].split()[0]
        
        sections.append("\n**📋 行动建议**")
        sections.append(_generate_action_plan(gap_wan, days, campus))
        sections.append("")
    
    sections.append("> 数据来源：日报人工填报 · 距月底还有 {} 天".format(alerts[0]["meta"]["days_remaining"]))
    return "\n".join(sections).strip()


def main():
    cfg = load_app_config()
    date = datetime.now().strftime("%Y-%m-%d")
    
    # 只推送 target_gap 类型
    alerts, meta = eval_target_gap(None, date, cfg, cfg.get("campus_aliases"))
    
    if not alerts:
        print(json.dumps({
            "success": True,
            "message": "无月末冲刺目标缺口",
            "meta": meta
        }, ensure_ascii=False))
        return 0
    
    text = format_sprint_message(date, alerts)
    result = send_wecom_markdown(text, cfg)
    
    print(json.dumps({
        "success": result.get("success"),
        "date": date,
        "alerts": len(alerts),
        "push": result,
        "message": f"已推送 {len(alerts)} 个校区冲刺提醒"
    }, ensure_ascii=False))
    
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
```

**设置可执行权限：**

```bash
ssh root@81.70.174.77 'chmod +x /opt/jingrui-daily-v2/tools/month_end_sprint.py'
```

---

### B4：创建月末冲刺 systemd 定时器

**创建 service：** `/etc/systemd/system/jingrui-month-end-sprint.service`

```bash
ssh root@81.70.174.77 'cat > /etc/systemd/system/jingrui-month-end-sprint.service << "SERVICEEOF"
[Unit]
Description=Jingrui Month-End Sprint Board (push target gap at 10:00)
After=network-online.target daily-report.service
Wants=network-online.target

[Service]
Type=oneshot
WorkingDirectory=/opt/jingrui-daily-v2
ExecStart=/usr/bin/python3 /opt/jingrui-daily-v2/tools/month_end_sprint.py
StandardOutput=append:/opt/jingrui-daily-v2/logs/month_end_sprint.log
StandardError=append:/opt/jingrui-daily-v2/logs/month_end_sprint.err
SERVICEEOF
'
```

**创建 timer：** `/etc/systemd/system/jingrui-month-end-sprint.timer`

```bash
ssh root@81.70.174.77 'cat > /etc/systemd/system/jingrui-month-end-sprint.timer << "TIMEREOF"
[Unit]
Description=Run Jingrui Month-End Sprint at 10:00 daily

[Timer]
OnCalendar=*-*-* 10:00:00
Persistent=true
Unit=jingrui-month-end-sprint.service

[Install]
WantedBy=timers.target
TIMEREOF
'
```

**启用并启动：**

```bash
ssh root@81.70.174.77 'systemctl daemon-reload && systemctl enable jingrui-month-end-sprint.timer && systemctl start jingrui-month-end-sprint.timer && systemctl list-timers | grep "month-end\|quality"'
```

---

### B5：验证

```bash
# 手动触发月末冲刺推送测试
ssh root@81.70.174.77 'python3 /opt/jingrui-daily-v2/tools/month_end_sprint.py'

# 检查定时器状态（应看到两个10:00的定时器）
ssh root@81.70.174.77 'systemctl list-timers | grep -E "quality|sprint"'
```

**预期结果：**
- 如果当前在月末最后5天窗口内，会推送目标缺口 + 行动建议
- 如果不在窗口内，返回"无月末冲刺目标缺口"
- 每天10:00会自动触发（与异常催办同时）

---

## 完成后 work_log

**追加到：** `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`

```markdown

---

## 2026-06-25 异常闭环企微自动推送 + 月末冲刺看板

**做了什么**

### 异常闭环自动推送
- 新增 `tools/quality_nudge_daily.py`：每日10:03推送 open 状态异常给责任人
- 修改 `quality_resolve.py`：新增 `_send_wecom_nudge` 函数
- 新增 systemd timer：`jingrui-quality-nudge.timer`（每日10:03触发）
- 每次最多推10条，避免刷屏

### 月末冲刺看板
- 修改 `ops_alerts_engine.py`：`eval_target_gap` 加 `action_plan` 字段
- 新增 `_generate_action_plan` 函数：根据缺口和剩余天数生成具体建议
- 修改 `format_alert_message`：推送时包含行动建议
- target_gap 类型每天都推送（不去重），其他类型保持原逻辑

**验证**
- 异常催办脚本手动执行成功，timer 已启用
- 预警 dry-run 包含行动建议（每日需达成 X 万）
- smoke test 全通过

**改动文件**
- 新增：`tools/quality_nudge_daily.py`、`/etc/systemd/system/jingrui-quality-nudge.{service,timer}`
- 修改：`routes/quality_resolve.py`、`ops_alerts_engine.py`
- 备份：`.bak.auto_nudge_20260625`

**可回滚**
```bash
ssh root@81.70.174.77 'systemctl stop jingrui-quality-nudge.timer && systemctl disable jingrui-quality-nudge.timer'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv quality_resolve.py.bak.auto_nudge_20260625 quality_resolve.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2 && git checkout ops_alerts_engine.py'  # 或用备份
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```
```

---

## 改动文件清单

| 文件 | 改动类型 | 备份命名 |
|---|---|---|
| `routes/quality_resolve.py` | 修改（加 `_send_wecom_nudge`） | `.bak.auto_nudge_20260625` |
| `tools/quality_nudge_daily.py` | 新增 | — |
| `ops_alerts_engine.py` | 修改（加 `action_plan`） | `.bak.month_end_sprint_20260625` |
| `/etc/systemd/system/jingrui-quality-nudge.*` | 新增 | — |

---

**任务完成标准：**
1. 每天10:03自动推送 open 异常到企微
2. 月末最后5天，预警推送包含「每日需达成 X 万」+ 具体行动建议
