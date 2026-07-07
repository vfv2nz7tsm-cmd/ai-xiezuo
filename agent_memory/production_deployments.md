# 生产部署审计链（append-only）

> 每次生产写操作**必须**在本表追加一行。审核方只读核对后填写 `verified_by` / `verify_note`。**禁止删改历史行。**

| 日期 | 执行 | 摘要 | 改动路径（生产） | 重启方式 | 备份 / 回滚锚点 | smoke | verified_by | verify_note |
|------|------|------|------------------|----------|-----------------|-------|-------------|-------------|
| 2026-07-03 | Cursor | P1 薪酬/配置 GET 鉴权；配置中心删加载期 auto-align | `app.py`, `routes/salary.py`, `html/admin_config_content.html` | 当时 systemd daily-report（历史） | `*.bak.p1auth_20260703_*` | PASS | — | 补录自 work_log；当时双运行时，已收敛 |
| 2026-07-03 | Cursor | 无目标教练绩效 satisfaction_only | `routes/salary.py` | systemctl restart daily-report | `salary.py.bak.perfnotarget_20260703_*` | PASS | — | 补录 |
| 2026-07-03 | Cursor | 小麦官方课时账户 API | `tools/xiaomai_sync.py`, `routes/xiaomai_ops.py`, `html/xiaomai_dashboard_content.html` | restart daily-report | `*.bak.hour_accounts_*` | PASS | — | 补录 |
| 2026-07-05 | Cursor | 企微 OAuth invalid state | `routes/wecom_auth.py`, `html/summary.html` | restart daily-report | `*.bak.oauth_state_20260705_*` | PASS | — | 补录 |
| 2026-07-05 | Cursor | 月度提佣提报上线 | `routes/commission_report.py`, `html/commission_*.html`, `app.py`, … | **停用 daily-report → daily-report-container** | `*.bak.commission_*` | PASS | — | 补录；**运行时切换锚点** |
| 2026-07-05 | Cursor | 提佣预填 API | `routes/commission_prefill.py`, `html/commission_report.html` | restart daily-report-container | `*.bak.prefill_*` | PASS | — | 补录 |
| 2026-07-06 | Cursor | 满意度月份修复 + 31 条归 6 月重算 | `routes/salary.py` + DB | restart container | `salary.py.bak.month_priority_*` | PASS | — | 补录；**真钱** |
| 2026-07-06 | Cursor | 校长薪酬 UI + formatPerformanceShort 热修 | `routes/salary.py`, `html/salary_content.html` | 静态/HTML + container | `*.bak.principal_ui_*`, `*.bak.format_short_*` | PASS | — | 补录 |
| 2026-07-06 | Cursor | 输入框 oninput 整表重绘热修 | `html/commission_report.html`, `html/admin_config_content.html` | 静态 | `*.bak.input_fix_*` | PASS | — | 补录 |
| 2026-07-06 | Cursor | 吴忠课时费单价 + performance_pay 列 | `tools/lesson_sessions.py`, `routes/salary.py`, DB | restart container | `*.bak.wuzhong_rates_restore_*` | PASS | — | 补录；**真钱** |
| 2026-07-06 | Cursor | 总部移出薪酬核算 | `routes/salary.py` + DB | restart container | `salary.py.bak.exclude_platform_*` | PASS | — | 补录；**真钱** |
| 2026-07-07 | Cursor | quality_monitor unit PYTHONPATH | `/etc/systemd/system/jingrui-daily-quality-monitor.service` | daemon-reload + start oneshot | `*.bak.pythonpath_20260707_*` | oneshot success | — | 待 Codex/Claude 补审 |
| 2026-07-07 | Cursor | 全面状态核对（只读） | — | — | — | PASS | — | 无生产写 |

**下一行模板（复制后填）：**

```
| YYYY-MM-DD | Cursor | 一句话摘要 | 生产路径 | systemctl restart daily-report-container | /opt/.../*.bak.* | PASS/FAIL | Claude/Codex/— | 审核说明 |
```
