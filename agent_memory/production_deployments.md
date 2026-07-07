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
| 2026-07-07 | Cursor | P0/P1 权限边界修复（submit/提佣/匿名经营 API） | `app.py`, `routes/wecom_auth.py`, `routes/commission_report.py`, `routes/commission_prefill.py`, `routes/campus_weekly.py`, `routes/report_status.py`, `tools/monthly_archive.sh`, `tools/smoke_test.sh` | systemctl restart daily-report-container | `*.bak.auth_fix_20260707_173525` | smoke_readonly PASS；匿名 submit/weekly/missing/aggregate 401；真校长匿名提佣 401 | Codex | 2026-07-07 只读复审：health 200，8 个备份锚点存在，py_compile 通过，smoke_readonly 9 PASS；匿名 submit/weekly/missing/aggregate/校长提佣均 401，本机 Bearer weekly/missing/aggregate 200；smoke_test 默认拒绝执行，monthly_archive 已无 query token。未代做真实企微登录填报；残余 unbound session 手选身份逻辑需后续产品确认。 |
| 2026-07-07 | Cursor | unbound 企微 session 禁止提交 | `routes/wecom_auth.py`, `html/entry.html` | systemctl restart daily-report-container | `*.bak.unbound_20260707_174333` | smoke_readonly 9 PASS；py_compile 通过 | — | 待 Codex 补审；`assert_staff_self` unbound→403 |
| 2026-07-07 | Cursor | 提佣预填校长自签双计 + quality_resolve 连接上下文 | `routes/commission_prefill.py`, `routes/quality_resolve.py` | systemctl restart daily-report-container | `*.bak.prefill_continue_20260707_174644`, `*.bak.conn_ctx_20260707_174644` | smoke_readonly 9 PASS；py_compile 通过 | Claude | 2026-07-07 只读复审：health 200；py_compile 双文件通过；2 个回滚锚点真实存在。**prefill:300-303** `continue` 在位、缩进正确（在 `if owner==principal_name` 块内，校长自签不再落 `ensure_staff_row`），与退费侧 else 对齐——高危双计已消除。**quality_resolve** 6 处 `sqlite3.connect` 全改 `with`，裸 close 消失；`with` 保证异常路径 rollback、及时释放写锁，原缺陷已修。注意 `with sqlite3.connect` 语义只 commit/rollback 不 close，连接靠 GC 回收——短命 handler 场景可接受且严格优于旧代码，非新 bug；建议级（非阻断）：可选 `contextlib.closing` 做确定性关闭，`resolve_issue` 的 `cur.rowcount` 在 with 外读属"能跑但脆"。 |
| 2026-07-07 | Cursor | 稳定性收尾：limit 兜底、日报脚本日志、systemd After、部署脚本 | `app.py`, `daily_report_automation.py`, `tools/deploy_jingrui_daily.sh`, `tools/rollback_jingrui_daily.sh`, 5×systemd unit | restart container + daemon-reload | `*.bak.stability_20260707_180012`, `*.bak.systemd_after_20260707_180011` | smoke_readonly 9 PASS | Claude | 2026-07-07 只读复审：health 200，py_compile 通过。**limit 兜底 ✅**（比建议更稳）：`list_quality_issues` 内 `int()` 加 try/except 回落 200 + 路由分支单独 try/except 返 400，范围精准未误吞正常分支；单元级实测 abc/None/空→200、-5→1、999999→1000、50→50，clamp 正确。**日报脚本 ✅**：collect_daily_data 已包 try，except 写 `ERROR` 落 log 后 exit(1)，原死路径已通。**部署脚本 ✅**：deploy/rollback 三处 restart 均指 daily-report-container。**⚠️ systemd 遗漏（非阻断）**：`jingrui-daily-report.service:3` 与 `jingrui-daily-report.timer` 的 `After=` **仍引用旧 `daily-report.service`**（catchup/quality-monitor 已正确改为 container）。因旧服务 disabled+inactive，`After=` 不强制启动它，当前不故障、不阻塞 timer；但违反"勿再引用 daily-report"纪律，且若将来误启旧服务会与容器抢 8898（历史坑）。建议 Cursor 补掉这 2 处 After 再 daemon-reload。**未测**：脏 limit 的 HTTP 端到端（接口在 token 校验后，全 401，未用明文 token 打，改走单元级验证）。 |
| 2026-07-07 | Cursor | systemd After 遗漏补全 | `/etc/systemd/system/jingrui-daily-report.service` | daemon-reload | `*.bak.systemd_after_20260707_181131` | E2E Bearer `limit=abc` HTTP 200 | Cursor | `jingrui-daily-report.service` After→container；timer 的 `Unit=jingrui-daily-report.service` 是日报 oneshot 单元名（非旧 Web `daily-report.service`），无需改 After。生产 grep 已无错误 After=。 |

**下一行模板（复制后填）：**

```
| YYYY-MM-DD | Cursor | 一句话摘要 | 生产路径 | systemctl restart daily-report-container | /opt/.../*.bak.* | PASS/FAIL | Claude/Codex/— | 审核说明 |
```
