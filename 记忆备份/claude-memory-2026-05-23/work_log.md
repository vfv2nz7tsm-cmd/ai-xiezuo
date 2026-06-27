
---

## 2026-06-25 教练薪酬自查页上线

**做了什么**
- 新建 `/opt/jingrui-daily-v2/html/coach_salary_self.html`：教练薪酬自查页
- 更新 `routes/navigation.py`：新增 `salary_self` 条目，添加到 coach 角色导航
- 重启 `daily-report.service`

**功能**
- 教练通过企微登录后自动识别身份（`/api/me`）
- 显示底薪、课时费、提佣、合计应发
- 课时费拆解：职级单价 → 课节数（全价/半价）→ 基础费 → 消课率系数 → 最终课时费
- 提佣明细：新签业绩 + 续费业绩 → 提佣金额
- 逐节明细表：日期、班级、结算人数、类型、单价、费用
- 月份选择器（最近6个月）
- 缺排班日期提示

**技术实现**
- 前端调用现有 API：`/api/salary/preview` + `/api/salary/session-fee-detail`
- 后端无改动，完全复用现有薪酬计算逻辑
- 样式复用 `/static/design-tokens.css`，与其他页面一致
- 只读展示，无编辑功能

**验证**
- smoke test 17个接口全通过
- service health: healthy
- 页面 URL: `https://jrsport.cn/coach_salary_self.html`（需企微登录）

**改动文件**
- 新增：`html/coach_salary_self.html`
- 修改：`routes/navigation.py`（备份：`navigation.py.bak.salary_self_20260625`）

**可回滚**
```bash
# 从导航移除
sed -i 's/"coach": \["report", "salary_self"\]/"coach": ["report"]/' /opt/jingrui-daily-v2/routes/navigation.py
sed -i '/salary_self/d' /opt/jingrui-daily-v2/routes/navigation.py
systemctl restart daily-report.service
```

**下一步**
- 真实教练测试（通过企微打开页面）
- 根据反馈调整显示逻辑（如提佣档位下一档差距）
- P2: 汇总页口径声明 + 缺报置顶（数据可信度）

---

## 2026-06-25 汇总页口径声明 + 缺报置顶

**做了什么**
- 修改 `summary.html` / `summary_report.html`：核心指标加口径标签（人工填报 / 小麦同步 / 估算口径）
- 修改 `summary.html`：首屏新增缺报卡片，显示今日缺报人数和名单
- 新增 `routes/report_status.py`：`/api/report-status/missing` 端点
- 修改 `xiaomai_dashboard_content.html`：课耗/库存数据加置信度说明
- 更新 `routes/__init__.py`：注册 report_status 路由

**验证**
- 新 API 正常返回缺报数据（`curl /api/report-status/missing?date=2026-06-25` success）
- smoke test 全通过
- 浏览器已打开 summary.html 待人工确认

**改动文件**
- 修改：`html/summary.html`、`html/summary_report.html`、`html/xiaomai_dashboard_content.html`、`routes/__init__.py`
- 新增：`routes/report_status.py`
- 备份：`.bak.data_trust_20260625` / `.bak.report_status_20260625`

**可回滚**
```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary.html.bak.data_trust_20260625 summary.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary_report.html.bak.data_trust_20260625 summary_report.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv xiaomai_dashboard_content.html.bak.data_trust_20260625 xiaomai_dashboard_content.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.report_status_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm report_status.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```

---

## 2026-06-25 修复缺报卡片显示时机

- `summary.html` / `summary_report.html`：`loadMissingShell` / `loadMissingAlert` 加 22:00 前直接返回
- 白天不显示缺报卡片，22:00 后才出现
- 纯前端改动，无需重启服务
- 备份：`.bak.missing_alert_timing_20260625`

---

## 2026-06-25 缺报标签堆叠改为校区汇总

- `summary_report.html`：「今日提报状态」不再逐人铺 42 条标签；22:00 前显示「提报进行中」，22:00 后按校区汇总（如「一中校区 6 人」）+ 引导用「复制未填报」
- `summary.html` / 缺报卡片同步改为校区汇总
- 纯前端，备份：`.bak.missing_tags_compact_20260625`

---

## 2026-06-25 异常中心批量处理上限调整

- `routes/quality_resolve.py`：`resolve-batch` 单次上限 200 → **500**（与异常列表加载上限一致）
- `quality_center_content.html`：批量处理自动分批提交；全选后一次可处理当前页全部勾选
- 备份：`.bak.batch500_20260625`

---

## 2026-06-25 校区周复盘视图上线

**做了什么**
- 新增 `routes/campus_weekly.py`：`GET /api/campus/weekly-review?end_date=` 返回各校区近 7 日消课/营收/新签趋势、人效排名（消课÷周内在岗教练数）、本月目标完成率
- 修改 `html/summary_report.html`：「各校区目标完成率」表下方新增「校区周复盘」卡片网格，含 SVG 迷你折线图
- 注册路由：`routes/__init__.py` 增加 `campus_weekly` import
- API 设 `requires_token=False`，iframe 内可无鉴权拉数；人效用周内去重教练名计数

**验证**
- `curl /api/campus/weekly-review?end_date=2026-06-25` → success，8 个有数据校区
- `tools/smoke_test.sh` 全通过
- 浏览器打开 `https://jrsport.cn/summary.html` 可看到周复盘区块

**改动文件**
- 新增：`routes/campus_weekly.py`
- 修改：`routes/__init__.py`、`html/summary_report.html`
- 备份：`.bak.weekly_review_20260625`（`__init__.py`、`summary_report.html`、`summary.html`）
- 本地暂存：`暂存/weekly_review_20260625/`

**可回滚**
```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.weekly_review_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary_report.html.bak.weekly_review_20260625 summary_report.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm campus_weekly.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```

---

## 2026-06-25 异常闭环企微自动推送 + 月末冲刺看板

**做了什么**

### 异常闭环自动推送（任务 A）
- 修改 `routes/quality_resolve.py`：新增 `_send_wecom_nudge`，复用 `_nudge_text` 构造企微 markdown
- 新增 `tools/quality_nudge_daily.py`：每日推送 open 非缺报异常（首次发现 ≥1 天），按严重度排序，每次最多 10 条
- 适配真实表结构：用 `first_seen_at` / `_owner_suggestion`，排除 `missing_report`（缺报走 22:15 预警）
- 新增 systemd：`jingrui-quality-nudge.timer`（每日 **10:03**）

### 月末冲刺看板（任务 B，独立脚本）
- 新增 `tools/month_end_sprint.py`：调用 `eval_target_gap` + `_generate_action_plan`，10:00 推送缺口与行动建议
- **未改** `ops_alerts_engine.py`（22:15 原预警保持不变）
- 新增 systemd：`jingrui-month-end-sprint.timer`（每日 **10:00**）

**验证**
- `quality_nudge_daily.py` 手动执行：推送 10 条，failed=0
- `month_end_sprint.py` 手动执行：6 月 25 日距月底 6 天，正确返回 outside_window
- 两个 timer 已 enable，下次触发 2026-06-26 10:00 / 10:03
- smoke test 全通过

**改动文件**
- 新增：`tools/quality_nudge_daily.py`、`tools/month_end_sprint.py`
- 修改：`routes/quality_resolve.py`
- systemd：`jingrui-quality-nudge.{service,timer}`、`jingrui-month-end-sprint.{service,timer}`
- 备份：`.bak.auto_nudge_20260625`、`.bak.sprint_20260625`
- 本地暂存：`暂存/auto_nudge_sprint_20260625/`

**可回滚**
```bash
ssh root@81.70.174.77 'systemctl stop jingrui-quality-nudge.timer jingrui-month-end-sprint.timer && systemctl disable jingrui-quality-nudge.timer jingrui-month-end-sprint.timer'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv quality_resolve.py.bak.auto_nudge_20260625 quality_resolve.py'
ssh root@81.70.174.77 'rm -f /opt/jingrui-daily-v2/tools/quality_nudge_daily.py /opt/jingrui-daily-v2/tools/month_end_sprint.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```

---
## 2026-06-27 校长提报端异常自助处理

**做了什么**
实现校长在自己的提报页自行查看、补填、关闭数据质量异常，不再汇总到总部处理。

**改了哪些文件**
- 新建 `/opt/jingrui-daily-v2/routes/principal_backfill.py`
  - `GET /api/principal/my-anomalies`：session 校区范围，返回待处理营收类异常列表
  - `auto_resolve_after_report()`：校长补填 revenue>0 后自动关闭 `official_revenue_missing` / `principal_zero_revenue`
- `/opt/jingrui-daily-v2/routes/__init__.py`：追加 `from . import principal_backfill`
- `/opt/jingrui-daily-v2/app.py` 第2672-2675行：`upsert_report` 成功后调用 `auto_resolve_after_report`
- `/opt/jingrui-daily-v2/html/principal.html`：
  - 日期选择器 `min` 由本月第一天改为 90 天前（可补历史异常）
  - 顶部加 `#anomalyBar` 异常提示条，页面加载 + 提交成功后自动刷新
  - 每条异常可点击跳转到对应日期

**验证**
- `systemctl restart daily-report` 正常启动，90 个路由加载，`/api/principal/my-anomalies` 已注册
- `curl /health` 返回 healthy
- HTML 三处改动逐行确认落位（grep 复核）

**可回滚锚点**
- `app.py.bak.principal_backfill_20260627_*`
- `html/principal.html.bak.principal_backfill_20260627_*`
- 删除 `routes/principal_backfill.py` + 从 `__init__.py` 移除对应 import 即可完全回滚
