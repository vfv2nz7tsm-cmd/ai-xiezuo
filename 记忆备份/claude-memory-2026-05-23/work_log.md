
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

---

## 2026-07-01 教练/咨询日报日期跨月补填

**做了什么**
- 教练反馈 7 月进入填日报页后日期选择器只能选当月，无法回到 6 月补报
- 将 `coach.html`、`consult.html` 日期 `min` 从「本月1号」改为「今天往前 90 天」，与校长页一致

**改了哪些文件**
- 生产：`/opt/jingrui-daily-v2/html/coach.html`、`consult.html`（备份 `*.bak.date90_20260701_*`）
- 本地镜像：`00-每日入口/.../patches/coach.html`、`consult.html`

**验证**
- `grep minDay.setDate` 生产文件与 `curl coach.html` 在线内容一致
- 静态 HTML，无需重启 service

**可回滚**
- 恢复对应 `.bak.date90_*` 备份文件即可

---

## 2026-07-01 课时费逐节明细 UI 上生产

**做了什么**
- 总部薪酬页 `salary_content.html` 明细弹层升级：D/E 指标卡、全价/半价汇总、缺课节明细红色风险条、逐节 &lt;8 人半价提示
- 新增教练自助页 `coach_session_fee.html`；教练日报预估卡加「查看逐节课时费明细」入口
- 共用组件 `html/static/session_fee_detail.js`；API 加本人校验（总部 platform_console 可看全员）

**改了哪些文件**
- 生产：`salary_content.html`、`coach.html`、`coach_session_fee.html`、`static/session_fee_detail.js`、`routes/salary.py`、`app.py`
- 备份：`*.bak.lesson_detail_ui_*`

**验证**
- `smoke_test.sh` → `/tmp/smoke_1782888534` 通过
- `curl coach_session_fee.html` / `session_fee_detail.js` → 200
- `systemctl restart daily-report` 正常

**可回滚**
- 恢复各 `.bak.lesson_detail_ui_*`；删除 `coach_session_fee.html` 与 `session_fee_detail.js`

---

## 2026-07-01 私教课全价计费修复

**做了什么**
- 课节明细新增「班课 / 私教」类型；私教（1对1）始终按全价 D 计，不再因 1 人被判半价
- 兼容旧数据：课程名/备注含「私教」「一对一」自动识别为私教全价
- 同步改 `lesson_sessions.py`、`coach.html`、`salary.py`、`session_fee_detail.js`

**验证**
- 生产 Python 断言：private 1人=80元全价，group 1人=40元半价
- smoke `/tmp/smoke_1782888852` 通过

**可回滚**
- `*.bak.private_lesson_*`

---

## 2026-07-01 王相明修订「只能修改本人日报」

**原因**：企微登录名与花名册「王相明」不完全一致 → 账号处于未绑定状态，但修订接口仍用企微显示名做强校验，与手选姓名冲突。

**修复**：`wecom_auth.assert_staff_self` — 未绑定企微允许以手选身份修订；已绑定 userid 映射可覆盖显示名差异。`report_amend.py` 接入。

**验证**：生产 Python 断言 unbound+王相明 通过；`daily-report` 重启 healthy。

**后续**：总部在企微管理后台查王相明 userid，写入 `staff_wecom_map` 可彻底绑定。

---

## 2026-07-01 何家豪私教明细仍显示半价（企微缓存 + JS 标签优先级）

**查实**
- 阅海·何家豪 2026-06-21 第3节「何清晏私教课」库内 `class_type:private`，API 实算 `session_fee:70`、`settlement_label:私教全价`
- 截图现象（绿条+半价+35元）= 新 JS 已识别私教，但企微缓存了旧 API 的 `settlement_label:半价` 与 `session_fee:35`

**修复**
- `session_fee_detail.js`：私教优先显示「私教全价」；若缓存旧 fee&lt;D 则前端兜底显示全价 D
- `coach_session_fee.html` / `salary_content.html` 缓存版本升至 `v=20260703_private_label`，HTML 加 no-cache meta

**验证**
- 生产 `salary._session_fee_detail` 对何家豪 6-21 第3节输出 70/私教全价
- 静态文件已部署，无需重启 service

**可回滚**
- `html/static/session_fee_detail.js.bak.private_label_*`
- `html/coach_session_fee.html.bak.private_label_*`
- `html/salary_content.html.bak.private_label_*`

---

## 2026-07-01 何家豪汇总仍显示 43全价/8半价（应为 45/6）

**查实**
- 生产 API 实算：45 全价 / 6 半价，基础 3360 元，预览课时费 3696 元（E=1.2）
- 页面仍显示 43/8、3290、3619 = 企微缓存旧 JSON 的汇总字段；明细行已修正但顶部卡片仍读 API 聚合值

**修复**
- `session_fee_detail.js` 新增 `summarizeSessions`：按课节列表重算全价/半价节数、基础合计、预览课时费
- `coach_session_fee.html` API 请求加时间戳破缓存；顶部课时费卡同步用重算结果

**验证**
- 何家豪 6 月：45 全价（含 2 节私教）+ 6 半价班课 = 3360 × 1.1 = **3696 元**

**可回滚**
- `*.bak.summary_recalc_*`

---

## 2026-07-01 何家豪总薪酬预估未随课时费联动

**原因**
- 课时费明细页已重算 session_fee，但「预估应发」仍直接读 `preview.total_payable`（企微缓存旧值）
- 教练日报绿色预估卡同理

**修复**
- `session_fee_detail.js` 新增 `reconcilePayablePreview` / `payableFromPreview`：用课节重算课时费后，按 `底薪+课时费+提成-扣款` 重算总薪酬
- `coach_session_fee.html` 顶部两卡联动
- `coach.html` `updateEarnings` 接入同一逻辑 + API 破缓存

**何家豪 6 月正确预估**
- 底薪 2800 + 课时费 3696 + 提成 1483 ≈ **7979 元**（较旧缓存多 77 元）

**可回滚**
- `*.bak.payable_recalc_*`

---

## 2026-07-02 · Codex 提速优化（四项）

**背景**：用户反馈 Codex 对话越来越慢。排查定位：推理档位 xhigh + 230 个 skills / 十几个 plugins 撑大每轮上下文 + disable_response_storage 每轮重发全量历史 + 走中转站无 prompt 缓存。

**做了什么**：
1. `~/.codex/config.toml`：`model_reasoning_effort` xhigh → medium
2. skills 精简：230 → 34（保留鲸锐常用：guizang-ppt-skill / frontend-slides / jingrui-xiaomai-api / jingrui-hyperframes-video / obsidian-cli / karpathy-mindset / pdf / playwright / workbuddy-marketing / workbuddy-data-analyst / kdocs / dbs 全家 17 个 / excel-analysis / excel-automation / data-analysis / finance-reconcile / kpi-dashboard-design / nano-banana），其余 196 个移入 `~/.codex/skills_archived_20260702/`。`~/.cursor/skills` 是符号链接，同步生效。
3. plugins 禁用 6 个：github / hyperframes(curated) / openai-developers / template-creator / remotion / figma。保留 documents / spreadsheets / presentations / pdf / browser 系 / computer-use / hyperframes(api-curated)。
4. `disable_response_storage` true → false（待实测中转站 api.yuanshancrm.asia 是否兼容 Responses API 服务端存储，报错则回滚此一行）
5. `logs_2.sqlite`（458MB）+ wal/shm 移入 `~/.codex/.cleanup_backup_20260702/`，Codex 会自动重建

**验证方式**：config.toml 逐行确认改动；skills 目录清点（34 留 / 196 归档）；Codex 未运行时改的配置，下次启动生效。用户需实测：新开 Codex 对话确认响应速度 + 中转站不报错。

**可回滚锚点**：
- 配置：`~/.codex/config.toml.bak.speed_tuning_20260702_154617`
- skills：`mv ~/.codex/skills_archived_20260702/* ~/.codex/skills/`
- 日志库：`mv ~/.codex/.cleanup_backup_20260702/logs_2.sqlite* ~/.codex/`

---

## 2026-07-02 · Claude Code 自身上下文瘦身（续 Codex 提速）

**背景**：用户确认 Codex 的"规则叠加"问题在 Claude Code 同样存在（用户级 CLAUDE.md 9.4KB + 28 个 skills 常驻清单 + superpowers-zh "1% 也要检查 skill"强制条款导致每句话先过全量匹配）。Cursor 检查后无此问题（工作区规则仅 403 字节，skills 与 Codex 共用符号链接已随之前精简）。

**做了什么**：
1. `~/.claude/CLAUDE.md` 重写精简：9.4KB → 2.9KB。删 21 个 skill 的内嵌描述清单（harness 本就自动列出，纯冗余）；"1% 可能性也要检查 skill / 对话开场必调 using-superpowers"改为"明确匹配才调用"；Tate 工作流六节压缩保留全部硬约束（最小改动、验证义务、不确定性处理、agent_memory 纪律）；§6 从 Lexar2T 真源改为桌面工作台 AGENTS.md 真源（修正过期指向）。
2. `~/.claude/skills/` 精简：28 → 10。保留业务与排查类（data-analysis / excel-analysis / excel-automation / exploratory-data-analysis / finance-reconcile / kpi-dashboard-design / obsidian-cli / karpathy-mindset / systematic-debugging / verification-before-completion），18 个流程仪式类（brainstorming / TDD / plans / code-review 系 / chinese-* 系等）移入 `~/.claude/skills_archived_20260702/`。
3. 保留不动：工作台 AGENTS.md（13.8KB 规约真源，贵得值）；Cursor 全部不动。

**验证方式**：wc -c 确认 2957 字节；skills 目录清点 10 留 18 归档。新开 Claude Code 会话生效（本会话仍载旧版）。

**可回滚锚点**：
- 规则原文：`~/.claude/CLAUDE.md.bak.slim_20260702`
- skills：`mv ~/.claude/skills_archived_20260702/* ~/.claude/skills/`

---

## 2026-07-02 · AGENTS.md 新增三工具分工规则（§7.3）

**做了什么**：应用户决策,在工作台 `AGENTS.md` §7 新增 7.3「三工具分工与写权归口」:Cursor 唯一执行手(代码+生产写);Claude/Codex 出方案+审计,对生产只读;生产部署闭环 = Cursor 写 → Claude/Codex 审核通过 → Cursor 部署(仍走 §2.4 纪律);同一文件不双开;用户明确指定时可例外。原 7.3/7.4/7.5 顺延为 7.4/7.5/7.6;§7.6 skills 数量描述同步更新(80+ → 34+归档)。

**改了哪些文件**：`/Users/sardguo/Desktop/AI工作台/AGENTS.md`

**验证方式**：Edit 逐段确认;规约为文本约定,无需运行时验证。

**可回滚锚点**：git 工作区可 diff 回退(AGENTS.md 在 git 管理下)。

**补充（同日）**：§7.3 例外条款扩为两条——①用户明确指定某工具直接改；②Cursor 不可用时 Claude/Codex 接替执行手（含生产写），执行与审核互换承担（谁执行谁不自审），纪律不变，生产写仍需用户显式批准。

**补充（同日，OB 同步）**：三剑客分工规约已同步 Obsidian——新笔记 `AI协作/工作日志与提示词/AI三剑客分工与写权归口.md`（policy 类型，含分工表/核心规则/两条例外/真源指向）；`AI协作索引.md` 顶部横幅更新（作废 2026-06-06 "Cursor 不再核心" 旧结论）并入核心笔记表首行；`首页.md` 近期重点加 2026-07-02 一行。命名遵守 OB 规约（文件名无日期后缀，date 在 frontmatter）。

---

## 2026-07-03 · 小麦经营中台日常运营模块全量上线

**做了什么**：新增 `/api/xiaomai/ops` 运营 API；看板增加今日跟进/快报/出勤教练/潜客班级/续费五区块；同步补丁写入 `xiaomai_inst_reports`。

**路径**：生产 `routes/xiaomai_ops.py`、`html/xiaomai_dashboard_content.html`、`tools/xiaomai_sync.py`；本地 `鲸锐工作台/技术系统/05_小麦并轨对接/patches/`；说明 `暂存/小麦经营中台运营升级说明_20260703.html`。

**验证**：`daily-report` active；`health` ok；`py_compile` ok；路由表含 `GET /api/xiaomai/ops`。

**回滚**：`*.bak.ops_20260703_113134`（html / routes __init__ / xiaomai_sync）。

**补充（同日，布局重排）**：用户反馈新增块平铺太乱。看板改为四段式：今日重点(跟进清单常显) → 全公司总览(成交5+学员课消4 KPI 合并一卡) → 分校区总览(校区核对常显+逐校区明细对账折叠) → 运营明细(8 个 `<details>` 折叠：经营快报明细/出勤教练/潜客班级/续费/学员档案/库存核算三合一/异常)。原生 `<details>` 折叠零 JS，所有 render ID 保留无重复。回滚 `html/xiaomai_dashboard_content.html.bak.layout_20260703_114449`。

**补充（同日，默认口径改为本月累计）**：用户提出“小麦更多看经营结果”。看板改为双口径：右上日期作为“截止日”，默认今天；顶部“本月经营总览”调用 `/api/xiaomai/ops?mode=mtd&end_date=<截止日>`，成交/新签核对按本月 1 日至截止日累计；“要跟进的”、课消核对、出勤教练仍按最近完整日报日（默认昨天）展示，避免当天数据不完整误判。后端 `routes/xiaomai_ops.py` 增加 `mode=mtd/start_date/end_date` 区间汇总；生产验证 `py_compile` ok、`daily-report` active、`health` ok。回滚 `routes/xiaomai_ops.py.bak.mtd_20260703_115142`、`html/xiaomai_dashboard_content.html.bak.mtd_20260703_115142`。

---

## 2026-07-03 · 日报核对页「未提交历史日期」可点补填（校区补营收/消课）

**现象**：教练/校长反馈 `entry.html` 6 月核对里“只能点消课，不能点营收”。

**根因**：`entry.html` 的 `loadHistory` 只把“已有日报记录”的行设 `clickable`；未提交/缺数据的历史日期渲染成“未提交/当日没有提交记录”且**不可点击**，导致缺营收（校长日报字段）的日期点不进去补。后端 `report_amend.REVISION_ALLOWED` 其实已允许校长补 `revenue/consume`，卡点在前端入口。

**修复**（改 `html/entry.html` 三处）：
- 行状态变量加 `missing`
- else 分支：非周日的未提交历史日期（含今天）→ `clickable=true; missing=true`，摘要“未提交 · 点击补填{营收/消课|课消/课时|招生数据}”
- 历史列表点击：命中行有 `rep` 走详情弹层；无 `rep`（missing）→ `window.location.href = ROLE_CONFIG[role].page?date=iso&campus&name` 跳对应填报页补填

**链路验证**：`principal/coach/consult.html` 均引入 `report_self_service.js` 并调用 `applyUrlDate()`（读 URL date→设 reportDate+“补填”标签→`tryLoadExisting` 自动判新建/修订）；校长页 `inp.min` 为 today-90 天（含整个 6 月），不会挡 6 月日期。`entry.html` HTTP 200，三处改动 grep 确认。

**部署**：`scp` + 服务器跑 `暂存/entry_backfill_click_patch_20260703.py`（纯静态，无需重启）。

**回滚**：`html/entry.html.bak.backfill_click_20260703_122557`。

**补充（同日，一点直达修改页）**：教练反馈「全提交了差一单，点进去还是不行」。根因①已提交行需先弹详情再点「去修改」，企微里第二步常失效；②coach/principal 页 `applyUrlDate` 与 `initReportContext` 竞态，带 date 跳转后偶发未进入修订/补填态。修复：`entry.html` 核对行**一点直达**填报页（`navigateToReportEdit`）；`coach.html`/`principal.html` 在身份加载完成后再 `applyUrlDate`；entry 加 no-cache meta。回滚 `*.bak.direct_edit_*` / `*.bak.url_date_*`。

**补充（同日，一中常浩招生与服务改不了）**：历史修订白名单仅含课消/课时，`招生与服务` 前后端均锁死。已在 `report_amend.REVISION_ALLOWED['coach']` 与 `coach.html` `revisionFields` 增加 `new_sign/renew_revenue/renew_num/trial_count/trial_convert/referral/leads`；重启 `daily-report`。常浩 6/19 实为课节明细 2 节只填 1 条。回滚 `*.bak.coach_enroll_*`。

## 2026-07-03 审计 Cursor 修复的配置中心 + 薪酬结算（只读，接续被中断会话）
- 做了什么：审计 Cursor 7/1-7/2 改动（加权绩效、满意度导入、万元提成门槛、按花名册对齐目标）。本地审计副本在 暂存/audit_20260703/，md5 与生产 routes/salary.py、html/admin_config_content.html、html/salary_content.html 一致。
- 验证方式：只读 ssh。① py_compile 通过；② 生产 python3 实跑 _compute_salary_values 对 3 名一中教练，公式=基数×(35%营收+55%消课+10%满意度) 与明细一致；③ 全量 43 人库存草稿 vs 实时重算，9 人不一致（草稿是旧公式算的，未按新逻辑重算）；④ 未登录 curl /api/salary/calculate 与 /api/admin/config 均 401；⑤ jingrui.db 正确路径为 /opt/jingrui-daily-v2/jingrui.db（data/jingrui.db 是 0 字节弃置文件），6 月个人目标 45 条（13 条营收目标为 0）、校区目标 8 条、满意度 0 条。
- 主要发现：P1=任意企微登录员工可 GET /api/salary/summary、/api/salary/export、/api/admin/config（含全员底薪/绩效基数），只读接口无 required_role；P1=配置中心页面加载时人数不匹配即自动 POST align-roster 先 DELETE 再重建个人目标（离职者目标被静默清掉）；P2=6 月草稿 9 人未按新公式重算需先点"重新计算"；P2=满意度未导入时全员绩效直接损失 10% 权重；P2=13 人营收目标为 0 导致 35% 权重恒 0。
- 改动文件：无（纯只读审计）。
- 可回滚锚点：不适用；生产侧 Cursor 自留 .bak（salary_content.html.bak.payable_recalc_20260701_162600 等）。

## 2026-07-03 · 用 HTML 周总汇总补全短视频起号期播放量统计表
- 做了什么：以 `鲸锐体育_短视频直播本周总汇总_20260628.html` 为源，补全 `~/Downloads/短视频起号期播放量统计表_20260628.xlsx` 三个 sheet：账号信息补 26 个鲸锐账号（二中 8、阅海 13、湖畔 1、实验二小 4）；短视频申报登记补 4 行数据缺口登记（实验二小视频号/小红书、湖畔抖音，均标注勿重复加总）；直播登记模板补 10 行本周直播汇总（一中 23h=1380 分钟、中海 5+3+2、二中 60、阅海 15、实验二小 3+2+2、湖畔 5 场）。
- 改了哪些文件：`/Users/sardguo/Downloads/短视频起号期播放量统计表_20260628.xlsx`
- 验证方式：openpyxl 复读全表——(平台,账号) 无重复；鲸锐体育播放合计 992,697 与 HTML「整体合计播放」一致；新增行样式沿用模板行。
- 可回滚锚点：`/Users/sardguo/Downloads/短视频起号期播放量统计表_20260628.xlsx.bak.fill_20260703_182237`

## 2026-07-04 · 阅海+一中 6/20后短视频数据筛选汇总（集团汇报）
- 做了什么：解析 `~/Downloads/阅海校区短视频账号.docx`（正文一句话+46 张截图，逐张视觉识别发布日期/播放量）和 `鲸锐一中校区线上抖音数据发布i情况统计.xlsx`（仅"4月"sheet 有 6 月账号级数据）。筛出阅海 6/20 后 21 条视频、合计播放 12,658；一中只有 6 月全月口径（王伯阳 3 条 335 + 陆少伟 12 条 14,157 = 15 条 14,492），无法按 6/20 拆分；两份材料均无直播数据。
- 产出：`~/Desktop/鲸锐工作台/营销/短视频直播周报/20260704_阅海一中_620后视频汇总/` 下 HTML（已 open）+ xlsx（3 个 sheet：单条明细/校区汇总/缺口说明）。
- 验证方式：21 条明细逐条相加=12,658 与 sheet 合计一致；截图原图暂存 /tmp/yuehai_imgs 可回查。
- 可回滚锚点：新建目录，删除即回滚；源文件未改动。

## 2026-07-04 · 汇总补入实验二小（观湖）数据
- 做了什么：向 6/20 后短视频汇总（HTML+xlsx）补入实验二小：抖音"小虎需努力"06-22 NYBO 视频 2,109 浏览（确认属 6/20 后，计入合计→22 条 14,767）；视频号"鲸锐体育观湖校区田教练呀"6 月 3 条合计 3,616（截图核对 6/5、6/10、约 6/28 各一条，单条无法拆分，按 6 月口径单列不计入 6/20 后合计）。
- 改了哪些文件：同目录 HTML 与 xlsx（明细+校区汇总+缺口说明三处同步更新）。
- 验证方式：合计 12,658+2,109=14,767 与表内一致；HTML 已重新 open 浏览器复核。
- 可回滚锚点：git 外目录，如需回滚可按 work_log 记录手工还原上一版数字（21 条 12,658）。

## 2026-07-04 · 汇总改为宽口径（实验二小视频号并入总数）
- 做了什么：按用户决定，实验二小视频号 6 月 3 条/3,616 并入总合计，最终口径 25 条/18,383（阅海 21/12,658 + 实验二小 4/5,725）。HTML KPI 卡、实验二小表、缺口说明与 xlsx 三个 sheet 同步更新。
- 验证方式：xlsx 明细逐条相加=18,383 与合计行一致。
- 可回滚锚点：上一口径 22 条/14,767 记录在前一条 work_log。

## 2026-07-04 · 汇总加入平台主账号「胡子哥」4 个账号
- 做了什么：识别 4 张主页长截图（抖音/快手/视频号/小红书），逐条录入单条播放量：抖音 13 条/10,562、快手 8 条/17,815、视频号 14 条/4,525、小红书 11 条/193（仅 7 条可见浏览）。平台主账号合计 46 条/33,095（全部 6/22 后，用户确认）。总计更新为 71 条/51,478。
- 改了哪些文件：同目录 HTML + xlsx（新增"平台主账号明细"sheet，校区汇总加总计行）。
- 验证方式：python 逐条相加复核：抖音 10,562、快手 17,815、视频号 4,525、小红书 193，合计 33,095；总计 51,478 与表一致。
- 可回滚锚点：上一口径 25 条/18,383 记录在前一条 work_log。

## 2026-07-05 月度提佣提报系统 · 端到端实测验收
- 做了什么：对已部署的提佣提报系统做完整实测。只读链路（页面 200、campus-status、roster、check-submitted、mine）全通过；经用户批准后用 2026-01 测试月份向一中校区提交一条测试提报（备注标注测试数据），确认 campus-status 变为已提交 1/7、mine 能回读完整 staff_rows/principal_row；随后在生产 SQLite 删除该测试行并复核清零。
- 涉及路径：生产 `81.70.174.77:/opt/jingrui-daily-v2/routes/commission_report.py`（只读查看）、`/opt/jingrui-daily-v2/data/reports.sqlite3`（删 1 条测试行，id=1, month=2026-01, campus=一中校区）。本地无文件改动。
- 验证方式：curl 公网接口逐项核对；删除后 campus-status submitted=0、check-submitted submitted=false、表 COUNT=0。
- 可回滚锚点：无需回滚（删除的是本次自建测试数据，删除条件带 id+month+campus 三重限定）。
- 备注：`/api/commission-report/aggregate` 匿名访问返回"访问未授权"，属预期（需总部权限），总部实际使用时走 summary.html 带凭证访问。

## 2026-07-05 中海环宇校区 王春梅岗位名称统一
- 做了什么：用户已在后台为王春梅添加中海环宇校区校长记录（兼任，仿黑小燕双校区模式），岗位填的「校长」与其他校区「校区校长」不一致；经用户授权，直接改生产库统一为「校区校长」。
- 涉及路径：`81.70.174.77:/opt/jingrui-daily-v2/data/reports.sqlite3`，`UPDATE staff_members SET position='校区校长' WHERE id=2310`（王春梅/中海环宇校区，三重条件限定）。
- 验证方式：公网 `/api/roster` 返回中海环宇·王春梅·校区校长·principal；`campus-status` 应报 8 校、中海应报校长王春梅。
- 可回滚锚点：`UPDATE staff_members SET position='校长' WHERE id=2310` 即可还原；改动仅一个字段。
- 备注：staff_members 表在 reports.sqlite3 而非 jingrui.sqlite3（先前记录纠正）。一人双校区模式确认：花名册按「校区+姓名」建多条记录，日报/提佣按校区分别提交。

## 2026-07-05 小麦课时账户接入审计 + 自动薪酬6月试跑
- 做了什么：审计 Cursor 的学生课时账户接口（open.listStudentClassHourInfo）接入：xiaomai_sync.py 新增 hour_accounts 同步（2427学生/3254账户）、xiaomai_ops.py 新增官方库存口径，质量合格；但发现 jingrui-xiaomai-sync.service 因 ExecStart 残留 --with-courses 参数自 7/3 晚起连挂 4 天。盘点提报 13 字段小麦覆盖度（8 项可自动+2 项系统已有），用小麦 6 月数据完成一中校区全员薪资试算，产出审计+试跑+落地路线 HTML 报告。
- 涉及路径：只读生产库 reports.sqlite3（xiaomai_trades/roll_calls/hour_accounts/staff_members/campus_targets）；产出 `~/Desktop/鲸锐工作台/文档/01_经营分析与决策报告/小麦自动薪酬审计与6月试跑_20260705.html`。无生产写操作。
- 验证方式：SQL 逐项核对 6 月签单 4001 笔/点名 10891 人次；试算规则与 commission_report.html 线上 JS 常量一致；journalctl 确认同步失败原因与最后成功时间（7/3 16:51）。
- 可回滚锚点：无写操作。待办：Cursor 修 service 参数；口径三决策（全价半价/消课目标/退费归属）待老板拍板后做 prefill API。
- 备注：personal_targets 6 月为空导致消课系数无法启用；6 月约 6.4 万签单 businessOwners 为空需人工认领；试算显示王伯阳个人达成率 32% 未过 80% 门槛、团队提成为 0，需人工复核归属空白单。

## 2026-07-05 出具 Cursor 交接开发规格（小麦自动薪酬 P0+P1）
- 做了什么：基于当日审计与试跑结论，写出 Cursor 可直接执行的开发规格：P0 修 jingrui-xiaomai-sync.service 的 --with-courses 残留参数；P1 新增 /api/commission-report/prefill 接口（routes/commission_prefill.py + register_route）与提报页「从小麦预填」按钮。三口径定默认值（全价不拆/目标缺失系数中性/退费回溯原签单），含逐字段 SQL 口径、返回结构、边界处理（未归属单、跨校老师、TRANSFER_COURSE 排除、campus_targets 万元换算）、一中 6 月全员自测基准数、审核清单与范围边界。
- 涉及路径：`/Users/sardguo/Desktop/AI工作台/02-AI上下文包/Cursor交接_小麦自动薪酬P0P1开发规格_20260705.md`（新建）。无生产改动。
- 验证方式：基准数字全部来自当日生产库实查（试跑记录同上一条）；规格中历史坑（route_table 独立模块、campus_targets 单位万元、页面 target<=0 系数中性）均已核对源码确认。
- 可回滚锚点：纯文档，无需回滚。
- 备注：审核分工按 AGENTS.md §7.3——Cursor 执行、Claude 审核（diff + 基准重跑 + 鉴权负例 + smoke + 定时同步两轮闭环）。

## 2026-07-05 审核 Cursor 的 P0+P1 交付（小麦同步修复 + 提佣预填）
- 做了什么：按 §7.3 分工审核 Cursor 交付。P0：service 已删 --with-courses、有 .bak 备份、run#85 手动同步 success（数据更新到 7/5 16:09）。P1：commission_prefill.py 纯只读（无 INSERT/UPDATE/DELETE/外呼）、从 route_table 导入、复用 _is_principal/_hq_allowed；app.py/salary.py/xiaomai_sync.py 零改动（mtime+diff 核实，commission_report.py 备份后内容无 diff）；前端按钮已上线。基准重跑：一中 8 人 new_sign/renew/full/consume 全部一致、校长行 4 项一致、未归属 18353 一致、鉴权负例 403/400 正确、smoke 0 失败、旧页面回归 200。
- 审核结论：**通过**。一处基准差异经溯源判为规格瑕疵而非实现错误：陆少伟 zone_consume 实现值 110325（roll_calls 口径）vs 基准 111739（hour_costs 口径），差 1414 元（约 1.3%）；实现与消课额同源更自洽，基准数已过时，采纳实现口径。
- 涉及路径：全程只读；本地无改动。
- 验证方式：见上，全部命令实跑。
- 可回滚锚点：Cursor 侧备份 3 件（routes/__init__.py、commission_report.py、commission_report.html 的 .bak.prefill_20260705_160341）+ service .bak.fix_args_20260705_160103。
- 备注：P0 完全闭环还差 7/5 22:20 与 7/6 06:20 两轮定时同步，已设一次性提醒 7/6 06:37 自动核查。

## 2026-07-05 清理临时与被取代旧文件
- 做了什么：清理本轮薪酬/提佣工作产生的临时文件与被取代旧版本。删除：/tmp 会话临时文件 4 个（cr.html/roster.json/prefill.json/june_sessions.json）；暂存/__pycache__、.DS_Store；暂存/2026-06自动薪酬试算/（7/1 旧试算 3 份 HTML+3 份 JSON，已被 7/5 小麦自动薪酬审计与6月试跑报告取代）。
- 保留：commission_deploy_20260705、commission_prefill_20260705（今日部署包，回滚参照）、wecom_oauth_fix_20260705、audit_20260703、校长校区提佣核算表_完整版_20260705.html、薪酬全员核对报告_20260702.html（最终报告类默认保留）、6月教练消课情况_202606.html（明日开会可能用）。
- 验证方式：删后 ls 复核目标不存在、保留项在位。
- 可回滚锚点：无（删除项均为可再生成的草稿/缓存；正式报告与部署包未动）。

## 2026-07-05 暂存目录第二轮清理（用户批准）
- 做了什么：经用户确认清掉 7/1–7/3 Cursor 生产补丁与验收产物：补丁文件 12 个（salary_patch/admin_config_patch/entry_backfill/coach_apply 等 .py 与 .html）、补丁目录 2 个（salary_lesson_detail_ui_patch_20260701、p1_fix_20260703 含生产源码副本 app.py/salary.py，按规约生产源码不留本地）、wecom_self_assert_patch、7/1 冲刺与巡检目录 9 个（Cursor冲刺×4、最终自审、质量门禁、HTML验收清单、AI工作台巡检、Obsidian巡检）、xiaomai_dashboard_content_prod_base.html。
- 保留：commission_deploy/prefill_20260705（今日部署回滚参照）、wecom_oauth_fix_20260705、audit_20260703、最终报告类 HTML、6月教练消课、归档/、业务分析目录（体培净利润/预算表差异）、职责方案等定稿。cursor-worker.log 被进程持续重建（0 字节），未删。
- 验证方式：删后 ls 全目录复核。
- 可回滚锚点：无；已应用补丁的真源在生产（各 .bak 仍在服务器上），本地副本可再生成。

## 2026-07-06 P0 定时同步闭环确认
- 做了什么：按 7/5 审核遗留项自动核查两轮定时同步。run#86（7/5 22:20，success）、run#87（7/6 06:20，success），service 退出码 0/SUCCESS。P0 至此完全闭环，Cursor 的 --with-courses 修复确认有效。
- 验证方式：只读查询 xiaomai_sync_runs + systemctl status。
- 备注：小麦自动薪酬 P0+P1 全部落地完成；后续 P2（汇总页差异比对）另行立项。

## 2026-07-06 企微收款接入日报系统 · 方案出稿
- 做了什么：核实企微「获取对外收款记录」API（get_bill_list：秒级时间戳、跨度≤1月、cursor分页limit≤1000、total_fee单位分、bill_type收/退款、payee_userid/external_userid）；只读摸底生产（reports.sqlite3 已有 staff_wecom_map / xiaomai_reconcile_daily / ops_alerts 等可复用件，secure/wecom.json 自建应用凭证在位）；产出接入方案：P0 后台配置（老板操作）→ P1 wecom_pay_sync.py 只读落库（新表 wecom_pay_bills）→ P2 对账表+routes/wecom_pay.py+summary.html 板块 → P3 提报预填暂缓。全程不动 app.py。
- 改了哪些文件：新增 暂存/企微收款接入日报系统方案_20260706.md（源）+ 同名 .html（成品，已 open）。生产零改动（纯只读检查）。
- 验证方式：API 字段以官方文档核实（developer.work.weixin.qq.com/document/24937）；生产表结构/timer/secure 键名 ssh 只读查证；HTML 已浏览器打开。
- 可回滚锚点：无需回滚（仅新增本地文档）。
- 后续：按 §7.3 交 Cursor 实施，P1 部署前需老板完成 P0 后台配置并批准生产写。

## 2026-07-06 企微收款方案 · 校区归属逻辑升级（补充）
- 做了什么：老板确认每校区独立商户号 → 校区归属主依据从 payee_userid 升级为 mch_id → config/wecom_mch_campus.json 映射（资金实际入账校区），payee_userid 降为兜底交叉校验；两者不一致以 mch_id 为准并记 note（可排查用错收款码）。P0 清单相应更新（商户号结构项已勾销，新增 10 校区商户号对照清单项）。
- 改了哪些文件：暂存/企微收款接入日报系统方案_20260706.md + .html（同步更新并重新 open），Obsidian 摘要口径行同步。
- 验证方式：MD/HTML 双稿逐处 Edit 落盘，HTML 已浏览器重开。
- 可回滚锚点：无需（本地文档增量修改）。

## 2026-07-06 企微收款 API 授权验证通过（P0 关键项闭环）
- 做了什么：老板在企微后台把「鲸锐日报」自建应用加入对外收款「可调用接口的应用」并确认；经老板显式批准后，在生产服务器跑一次性只读脚本验证：gettoken OK，get_bill_list errcode=0，最近3天 26 笔收款 / 0 退款 / 合计 59,497 元 / 7 个商户号（与每校区独立商户号结构吻合）。脚本不落盘、不输出付款人等明细，仅汇总数字。
- 改了哪些文件：无（一次性 stdin 脚本，生产零改动）。可信 IP 无需另配（后台截图显示鲸锐日报无"未配置可信IP"提示）。
- 验证方式：即本条本身（API 实调成功）。
- 可回滚锚点：无需。
- 后续：P0 仅剩确认收款员工都在应用可见范围内 + 商户号对照清单（P1 首灌后 DISTINCT mch_id 反查对名）；可交 Cursor 开工 P1。

## 2026-07-06 企微收款接入 · P1/P2 Cursor 实施上线
- 做了什么：按方案落地 `06_企微收款对接` 代码包并部署生产。P1：`wecom_pay_sync.py` 只读拉取 `get_bill_list`、建表 `wecom_pay_bills`/`wecom_pay_sync_runs`、timer `jingrui-wecom-pay-sync`（06:40/22:40，sync 后链式跑 `reconcile_wecom_daily`）。首灌 30 天 42 笔，与 P0 校验一致（近 3 天 26 笔/59,497 元）。7 个商户号经 payee 交叉校验写入 `config/wecom_mch_campus.json`，未归属降至 3 笔（mch `1747546345`/TianHongBo 待老板确认）。P2：`routes/wecom_pay.py` 三 GET + assign-campus POST、`reconcile_wecom_daily.py` 三方对账表、`smoke_test.sh` 追加 3 接口并修正 token 路径为 `secure/internal_api.json`。**未改 app.py**；**summary.html 板块按方案暂缓**（观察 2~3 天后再挂）。
- 改了哪些文件：本地 `~/Desktop/鲸锐工作台/技术系统/06_企微收款对接/`（schema/tools/routes/systemd/deploy.sh/README）；生产 `/opt/jingrui-daily-v2/{schema,tools,config,routes}/wecom_*`、`/etc/systemd/system/jingrui-wecom-pay-sync.*`、`tools/smoke_test.sh`。
- 验证方式：首灌 exit 0；近 3 天金额与 P0 逐笔汇总一致；`curl` + internal_token 测 `/api/wecom-pay/daily` 返回 7 校区；smoke 新接口 596/2545/776 bytes；`daily-report` active + `/health` OK。
- 可回滚锚点：`systemctl disable jingrui-wecom-pay-sync.timer`；删 `routes/wecom_pay.py` 与 `__init__.py` import 后 restart；DROP 三表即清数据。
- 待办：老板确认 `1747546345` 对应校区并补映射；2~3 天后挂 summary「企微实收与对账」板块；与手机端逐笔核对（P1 验收项）。

## 2026-07-06 企微收款 P1+P2 部署后审核（只读，通过）
- 做了什么：按 §7.3 审核 Cursor 部署。核验项全过：①4 个新文件落位（10:08）+ routes/__init__.py 注册；②timer enabled 06:40/22:40，今晚 22:41 首跑；③daily-report active、8898 正常监听（端口占用已解）；④app.py mtime 7/5，确认未动；⑤wecom_pay_bills 42 笔（6/13~7/5，收款计 100,672.10 元）、sync_runs 两次 ok（upsert 幂等，二跑仍 42 笔）；⑥对账表 7/5 有 9 行（4 ok/4 warn/1 unmapped）；⑦接口无登录态 401 符合鉴权设计，smoke_test exit=0 且已含 /api/wecom-pay/unmapped 快照。
- 审核发现：未归属商户号 1747546345 高概率=实验二小——7/5 该商户号 2 笔共 4,279 元，与实验二小当日提报 4,279 / 小麦 4,279 三方严丝合缝（当日实验二小企微口径为 0）。待老板确认后补映射。
- 改了哪些文件：无（纯只读审核）。
- 验证方式：ssh 只读 + sqlite 查询 + curl + smoke_test.sh。
- 后续：老板确认 1747546345 归属 → Cursor 补映射重跑对账；观察 2~3 天后挂 summary 板块。

## 2026-07-06 审核补充：1747546345 已固化为实验二小，对账表需重跑
- 做了什么：复查发现 config/wecom_mch_campus.json 已含 1747546345=实验二小（8 商户号全映射，与我依三方金额比对的推断一致），wecom_pay_bills 未归属流水清零。但 7/5 对账表仍残留映射前生成的 unmapped 行 + 实验二小 wecom_amt=0 的旧 warn 行，属陈旧数据。
- 后续：需 Cursor 重跑一次 reconcile_wecom_daily.py（7/2、7/5 两天）刷新对账；7/5 真实差异三处待业务跟进（一中 dr=2287 vs xm=1399；中海环宇 xm=25953.66 无企微/提报对应；阅海 wecom=4396/dr=2997/xm=9284）。
- 验证方式：ssh 只读复查 config + 未归属计数 + 对账行。

## 2026-07-06 企微收款对账重跑复核（只读，通过）
- 做了什么：复核 Cursor 重跑与 DELETE 补丁。①DELETE 语句限定 reconcile_date + campus='未归属'，仅在当日无未归属流水的分支执行，无误删风险；②7/5 对账 8 行干净（5 ok/3 warn，幽灵行已清）；③7/2 干净（1 ok/2 warn：中海环宇提报缺 5399、阅海小麦缺 1399）；④全表 unmapped 残留为零；⑤维护流程确认写在本地代码包 README（补映射→sync→reconcile）。
- 改了哪些文件：无（纯只读复核）。
- 后续：观察至 7/8~7/9 数据质量稳定后挂 summary 板块；业务侧跟进一中 888（催小麦补录）、阅海三方不齐（校长核对）；中海环宇属对公口径差异。7/2 新看到两处差异同类处理。

## 2026-07-06 吴忠课时费差额排查（只读）
- 做了什么：应老板要求排查吴忠课时费公式与单价。核实：①单价全区统一（初70/中80/高90/实习35，lesson_sessions.py，6/11 制度，吴忠无独立价）；②每节=单价×班型系数（班课结算人数<8 半价、私教全价，阈值 SETTLEMENT_FULL_THRESHOLD=8）；③2026-06 起月度实发=∑基础×(50%+50%×消课率系数)，系数 ≥100%→1.2/≥80%→1.0/≥50%→0.8/<50%→0.5。
- 复算验证：金超（实习35元）33 节=23全+10半→基础980×0.9(系数0.8)=882，与汇总 882 完全一致，公式执行正确。
- 发现问题：①唐培翔 36 节提报仅 26 节有明细，6/3~6/9 共 10 节缺 lesson_sessions 计 0 费；②唐培翔已标 inactive，汇总冻结在 7/2 值 1480.5，按当前数据重算应为 1505×0.9=1354.5，对不上且重算会跳过他；③王涛（校长/高级）30 条提报 0 节课节明细，课时费 0，若实际带课即缺口；④吴忠 59 节中 19 节按半价结算（小班多），消课率两教练均 0.8 档全月×0.9——校区对账若按"节数×全价单价"必然差额大。
- 验证方式：ssh 只读 + sqlite 逐笔复算。
- 后续：口径差异发校区对齐；唐培翔汇总冻结值与缺明细需 Cursor 处理（属实际 bug/数据问题）。

## 2026-07-06 吴忠课时费单价恢复 · 决策落单
- 做了什么：老板拍板选 B——吴忠恢复独立单价 初50/中60/高70（实习25），推翻 6/11 全区统一制度，追溯自 2026-06 生效。出变更工单交 Cursor：①lesson_sessions.py 在当前代码上重建 CAMPUS_LEVEL_RATES 分叉（明确不可直接恢复 6/11 备份，会丢 7/1 私教班型逻辑）；②salary.py 展示恢复；③花名册 per_session_rate 保持 0 走校区价；④重算 6 月吴忠薪酬，须一并解决唐培翔 inactive 被重算跳过的问题；⑤预期值：唐培翔 967.5、金超 630（审核锚点）。
- 改了哪些文件：新增 暂存/吴忠课时费单价恢复工单_20260706.md；Obsidian《教练职级单价全区统一》顶部标注作废并链接工单。
- 验证方式：工单含 5 项部署后验证清单（吴忠 50/25、银川不波及、汇总数值、smoke、浏览器）。
- 可回滚锚点：工单 §五（本次新 .bak + draft 重算无锁定风险）。
- 后续：Cursor 执行（生产写需老板批准），完成后我按预期数值审核；唐培翔 6/3~6/9 十节缺明细补报另行推进。

## 2026-07-06 薪酬导出 CSV 缺绩效工资排查（只读）
- 做了什么：核实 /api/salary/export 导出列与应发公式。发现：①total_payable 公式含 fixed_performance（底薪+绩效+课时费+提成−扣款），绩效=花名册 performance_salary×加权完成率（校长半年度考核不进月应发）；②monthly_salary_summary 表没有存绩效金额列（只有 performance_base=考核基数，不是钱），CSV 列表也没有绩效列 → 导出后 底薪+课时费+提成−扣款 ≠ 应发合计，差值就是隐形的绩效；③用户截图 CSV 是旧快照：冯利宁截图 5135.56（不含绩效），库内 7/6 06:44 重算后 5926.56（含绩效 791）。
- 结论：不是绩效没算，是 CSV 缺列 + 汇总表缺字段 + 用户手里是重算前的旧导出。修复需 Cursor：汇总表加列存 fixed_performance、CSV 加"绩效工资"列、重导。
- 验证方式：ssh 只读读 salary.py 公式/INSERT 字段/CSV 列头 + sqlite 核对冯利宁构成（2450+2135+550.56=5135.56，total_payable=5926.56，差 791=绩效）。

## 2026-07-06 合并工单：吴忠单价恢复 + 绩效工资列补齐
- 做了什么：应老板"一起做"指示，把绩效列修复并入吴忠单价工单（同改 routes/salary.py，避免双开）。新增 §二B：①monthly_salary_summary ALTER 加 performance_pay 列；②INSERT/UPDATE 两条写路径都写入 values["fixed_performance_pay"]（已核实 UPDATE 分支 1140 行同样缺）；③_row_to_summary 读路径兼容旧行；④CSV 底薪后插"绩效工资"列；⑤salary_content.html 汇总表同步加列；⑥manual 对账模板现场判断；⑦2026-06 全量重算一次回填（与吴忠重算合并）。完成判定：任取 3 人 各列之和=应发合计、校长绩效=0、冯利宁≈791。验证清单扩到 7 项（含重新导出全量 CSV 替换老板手里旧快照）。
- 改了哪些文件：暂存/吴忠课时费单价恢复工单_20260706.md（改标题为合并工单并扩写）。
- 验证方式：工单内预期数值与完成判定即审核锚点。
- 后续：交 Cursor 执行（生产写需老板批准）；完成后我按锚点审核。

## 2026-07-06 两份薪酬表逐人比对（手工核对表 vs Cursor 重算导出）
- 做了什么：比对 ~/Downloads/ 两份 xlsx（45 人）。结果：43 人完全一致；系统表 45 行全部自洽（底薪+绩效+课时费+提成−扣款=应发）。仅吴忠 2 人差异且全部可解释：唐培翔 手工1480.5=老价70/35×(21全+5半)×0.9，系统1057.5=新价50/25×同课节×0.9，应发差+24=绩效447−课时费降423；金超 手工882=老实习价35，系统630=新实习价25，差252。手工表是按恢复前老单价核的，不是错。
- 重要修正：合并工单原审核锚点 967.5（按 stored 17全/9半估）不准——生产代码把 4 节 1 人课按 7/1 私教规则判全价（实际 21全/5半），逐节复算 1175×0.9=1057.5 正确。锚点更新：唐培翔 1057.5 ✓（已与生产一致）。
- 验证方式：openpyxl 逐人 diff + ssh 用生产 lesson_sessions 代码逐节重算唐培翔 26 节。
- 遗留：唐培翔 6/4~6/9 十节缺明细仍未补报（新价口径最多再补 ~450×0.9）。

## 2026-07-06 课时费输入缺口全区量化（只读）
- 做了什么：应老板"课时费问题很大很多"反馈，全区拉 6 月 coach 提报 lessons vs lesson_sessions 明细差。结果：全区提报 830 节，有明细 742 节，缺 88 节（12 人/8 校区）计 0 元；缺口 96% 集中在 6/2~6/9（6/6、6/7 两天占 64 节）——即逐节明细功能 6/1 上线后的第一周适应期，6/10 起基本清零。大头：卜涛/张强龙/李伟各 13 节、马冬虎 11、唐培翔/张洁各 10、洪宾国 8。按全价上限估欠发约 5,000~6,500 元（乘 0.9 系数后）。
- 结论链：计算层已可信（45 人两表比对一致）→ 剩余问题全部是 6 月首周输入缺口 → 补报即归位，且属一次性历史问题非持续性。
- 验证方式：sqlite 全区聚合 + 按日分布交叉验证。
- 后续：出全区补报清单发校长群（12 人 39 个人天）；补完全量重算一次。

## 2026-07-06 明源佣金申请附件：全员薪酬计算明细真源导出
- 做了什么：只读拉生产 2026-06 数据（monthly_salary_summary 45 人 + reports 逐节 742 条 + commission_rules），复用生产 lesson_sessions 代码逐节计算，生成 5-sheet Excel：①薪酬汇总真源（20 列含绩效/消课率/系数）②课时费逐节明细（半价行标黄，含单价/口径/结算人数）③提成规则表④计算口径说明（含吴忠新单价、半价规则、系数档、校长制度）⑤缺报未计入清单（12 人 88 节标黄警示）。
- 成品：~/Desktop/鲸锐工作台/数据/2026-06薪酬计算明细真源_明源佣金申请附件_20260706.xlsx（已 open）
- 验证方式：双重自检全过——45 人应发自洽（底薪+绩效+课时费+提成−扣款=应发）；逐节合计×(50%+50%×系数) 与汇总 session_fee 全员吻合（容差 0.5 元）。
- 备注：⑤缺报补齐后需重算并重新导出替换本附件。

## 2026-07-07 · Codex 变慢排查与修复（Claude Code）

- **做了什么**：排查 Codex 全任务变慢。根因不是规约，日志（`~/.codex/logs_2.sqlite`）证实 7/3 起走中转站 api.yuanshancrm.asia 的流式请求反复 "stream disconnected" 重试（最多 5 次/请求，今天 13 次断流，全部命中 gpt-5.4-mini 轻量 turn），每次断流叠加指数退避等待。修复两项：① `~/.codex/config.toml` 的 `disable_response_storage` false→true（7/2 提速时改成 false 属误判，中转站不支持服务端存储）；② 移除 `skills/frontend-slides/plugins/` 下 20 字节坏 SKILL.md 嵌套目录（每次 session_init 报 ERROR）。
- **改了哪些文件**：`~/.codex/config.toml`（1 行）；`~/.codex/skills/frontend-slides/plugins/` → 移入 `~/.codex/skills_archived_20260702/frontend-slides-nested-plugins_broken_20260707/`
- **验证方式**：curl 测中转站裸延迟正常（TLS 握手 0.1-0.5s、首字节 <0.7s，排除本地网络问题）；顶层 frontend-slides SKILL.md frontmatter 完好；待用户重启 Codex 后跑一个小问答实测。
- **可回滚锚点**：`~/.codex/config.toml.bak.stream_fix_20260707_153913`；坏目录 mv 回原位即可

## 2026-07-07 · 对抗式代码审查 + Cursor 修复审计复核

**做了什么**：对鲸锐日报生产代码做对抗式审查（4 维度：钱正确性/运行时稳定/安全鉴权/数据管道，安全维度被本机安全分类器拦截未完成）；3 子代理并行深读 → 主控回源码逐条复核，剔除 3 条夸大/误报，坐实 7 条。产出分级 HTML 报告。随后对 Cursor 已上生产的 2 条高危修复做审计复核并填 verified_by。

**改了哪些文件/路径**（本地，无生产写）：
- `暂存/鲸锐日报系统_对抗式代码审查_20260707.html`（审查报告成品）
- `暂存/prod_code_review_20260707/`（生产代码只读副本，141M，审查后可删）
- `agent_memory/production_deployments.md`（第22行填 verified_by=Claude + 审核说明）

**审计结论**（复核 Cursor 部署，非我执行）：
- prefill 校长自签双计：`continue` 在 300-303 位、缩进正确、与退费侧 else 对齐 → 高危双计消除
- quality_resolve：6 处 connect 改 with，异常路径 rollback+释放写锁，原缺陷已修
- 提示（非阻断）：`with sqlite3.connect` 只 commit/rollback 不 close，短命 handler 靠 GC 回收可接受，严格优于旧代码

**验证方式**：只读 SSH — health 200；py_compile 双文件通过；2 个 .bak 回滚锚点真实存在；生产 sed 确认 continue 在位、6 处 with 到位。全程未碰生产写。

**可回滚锚点**：Cursor 部署的 `*.bak.prefill_continue_20260707_174644` / `*.bak.conn_ctx_20260707_174644`（生产侧）

**未闭合**：安全鉴权维度未审（分类器拦截）；报告中 4 条中低危（续费退费分摊/limit脏入参/日报脚本日志/import静默）Cursor 未动，待老板决定是否续修。

## 2026-07-07 · 稳定性收尾修复审计复核（Cursor 第二批）

**做了什么**：审计复核 Cursor 上生产的稳定性收尾（limit 兜底 / 日报脚本日志 / systemd After / 部署脚本），只读核验并填 verified_by=Claude（deployments 第 23 行）。

**审计结论**：
- limit 兜底 ✅ 修法优于原建议：内层 int() try/except 回落 200 + 路由 try/except 返 400，范围精准未误吞；单元级实测 abc/None/空→200、-5→1、999999→1000、50→50
- 日报脚本 ✅：collect_daily_data 包 try，except 写 ERROR 落 log 后 exit(1)，原死路径已通
- 部署脚本 ✅：deploy/rollback 三处 restart 均指 daily-report-container
- ⚠️ systemd 遗漏（非阻断）：`jingrui-daily-report.service:3` + `.timer` 的 After= 仍引用旧 `daily-report.service`（catchup/quality 已改对）。旧服务 disabled+inactive 不强制启动，当前不故障，但违反纪律、误启会抢 8898。建议 Cursor 补 2 处 After。

**验证方式**：只读 SSH — health 200；py_compile 通过；grep 核对修改点；单元级验证 limit clamp；systemctl show 核 After= 与 load 状态、扫全局 failed unit。未碰生产写。脏 limit 端到端未测（接口在 token 后全 401，改单元级）。

**可回滚锚点**：`*.bak.stability_20260707_180012`、`*.bak.systemd_after_20260707_180011`（生产侧，Cursor 部署）

**Claude 报告完成度**：7 项独立修复已全上生产；续费退费分摊待业务定口径；满意度 tenant_id 单租户暂不急；systemd After 2 处待 Cursor 补；安全鉴权维度仍未审（分类器拦截）。

---

## 2026-07-09 · 6月薪酬对数 + 自动薪酬体检 + 跨校代课方案（Claude Code）

**做了什么**：
1. 6 月提佣课时费全量对数（HR Excel vs 生产系统 prefill 口径，8 校区 × 校长团队提佣/个人提佣/教练课时费/退费 4 维度）。主因：小麦签单归属人 27% 挂校长、13% 为空，仅 60% 到员工；十二小/吴忠/湖畔个人提佣可自动率 0%。退费两处真金白银差异：二中 Excel 19,643 vs 系统仅 1 笔 3,220（疑多算），实验二小 Excel 2,227 vs 系统 6,498（漏algo）。
2. 核实 HR 对李伟差额解释：成立——"周二比赛班"消课挂马冬虎名下，李伟少归 1,369（节数差成立、金额差需修正）。
3. 教练消课表：小麦无教练维度接口，按点名 classTeachers 聚合出 8 校区 30 教练 6 月消课（合计 448,341），标出跨校带课（马冬虎/张洁/陆少伟/马晓伟）与花名册漏登（唐培翔等）。
4. 自动薪酬可信度体检：课时费 91% / 校区实收 ~100% / 个人提佣 60% / 退费口径乱；7 月并行验证方案（影子跑+源头三修复+分项灰度+95% 验收线）。
5. 跨校代课登记方案 + 实施任务书（交 Cursor）：新表 teacher_substitutions、routes/substitution.py 四接口、prefill 消课归属转移、principal_feishu 折叠块。用户已拍板口径：代课费按实际带课人职级；片区消课系统不调；带队期按实际消课。

**改了哪些文件**：
- 暂存/对数报告_2026-06_提佣课时费.html、教练消课金额_2026-06.html、自动薪酬可信度体检_2026-06.html、跨校代课登记方案_20260709.html（4 份浏览器成品）
- 暂存/substitution_spec_20260709/实施任务书_跨校代课登记.md（给 Cursor）
- 暂存/prefill_2026-06.json、coach_consume_2026-06.json、health_2026-06.json（数据）+ reconcile.py/gen_*.py（生成脚本）
- agent_memory/progress.md（7-09 进行中/完成条目）

**验证方式**：生产全程 SSH 只读（复用 _build_prefill 同口径跑数）；对数交叉验证（校区消课 sum 与教练聚合一致；李伟差额定位到具体班级"周二比赛班6:00-8:00"马冬虎名下 5,267 与点名明细吻合）；未改任何生产文件、未重启服务。

**可回滚锚点**：无生产改动，无需回滚。本地产物均在 暂存/ 可整目录删除。

---

## 2026-07-09 · 缺报未来日期预警修复（Cursor）

**做了什么**：修复异常中心/质量扫描对未来日期（及当日 23:00 前）生成「高危缺报」的问题。新增 `utils/report_deadline.py`（`should_flag_missing_report`：未来日期不报、周日不报、当日 deadline 前不报）；`app.py` `build_quality_issues` 接入；`quality_center` 列表二次过滤；`report_status` API 同步；截止时刻 22:00→23:00（config + summary 页 + submission_status）；DB 自动关闭 913 条脏缺报。

**根因**：7/7 凌晨 `analytics_range` 扫整月时 `persist_quality_issues` 对未来日期也写入 missing_report，异常中心按月展示时连明天后天都标高危。

**改了哪些文件**：生产 `utils/report_deadline.py`（新）、`app.py`、`routes/quality_resolve.py`、`routes/report_status.py`、`routes/report_submission_status.py`、`config.json`、`html/summary.html`、`html/summary_report.html`；本地补丁 `暂存/missing_alert_deadline_20260709/`；`agent_memory/production_deployments.md`

**验证方式**：`smoke_readonly.sh` 9 PASS；health 200；`open missing_report` 在 `issue_date>2026-07-09` 及 `issue_date=2026-07-09`（17:00 部署时）均为 0。

**可回滚锚点**：`*.bak.missing_deadline_20260709_*`；`systemctl restart daily-report-container` 后恢复备份文件。

---

## 2026-07-09 · 三端「今日休息」一键提报（Cursor）

**做了什么**：教练/校长/教务（consult）三端日报页新增「今日休息」按钮，一键提交 `day_status=rest` 日报；后端跳过内容校验与零值质量告警；入口页历史显示「今日休息」徽章；企微推送简化为休息模板。

**改了哪些文件**：生产 `utils/report_rest.py`、`html/static/report_rest.js`、`app.py`、`quality_field_rules.py`、`tools/report_content_validate.py`、`tools/report_wecom_text.py`、`html/coach.html`、`html/principal.html`、`html/consult.html`、`html/entry.html`；本地补丁 `暂存/rest_report_20260709/`

**验证方式**：`smoke_readonly.sh` 9 PASS；health 200；`/static/report_rest.js` HTTP 200；三端 HTML 含 `restBtn`。

**可回滚锚点**：`*.bak.rest_report_20260709_*`

---

## 2026-07-10 · 日报系统真源统一治理（Cursor）

**做了什么**：按 `暂存/日报系统真源对抗式审查_20260710/Cursor统一实施任务书_20260710.md` 全套上线。统一真源：人员/校区/别名→reports.sqlite3；目标→jingrui.db；凭证→secure/push_webhooks.env。新增 `lib/runtime_truth.py`、`lib/push_webhooks.py`、`tools/audit_truth_sources.py`；修复 wecom 绑定、session 复核、物资权限、配置保存误写旧目标表、提佣预填目标源、夜报硬编码校长与 webhook、双库备份链与月度归档。

**改了哪些文件**：生产 `lib/*`、`app.py`、`daily_report_automation.py`、`routes/wecom_auth.py`、`routes/inventory.py`、`routes/commission_prefill.py`、`tools/backup_jingrui_daily.sh`、`tools/backup_verify.sh`、`tools/smoke_readonly.sh`、`tools/quality_monitor.py`、`tools/monthly_archive.sh`、`tools/audit_truth_sources.py`、`secure/push_webhooks.env`；本地补丁 `暂存/truth_sources_20260710/`

**验证方式**：预备份双库 quick_check ok；`py_compile` 通过；`systemctl restart daily-report-container`；health 200；`smoke_readonly` **10 PASS**（含 truth-audit）；`audit_truth_sources` success（warnings: stale_map=7, principal_diff=2, legacy_targets 仍在 reports 旧表）

**可回滚锚点**：`backups/truth_sources_20260710_120045/`、`app.py.bak.truth_sources_20260710_120045`；恢复后 `systemctl restart daily-report-container`

**待验收**：林雪/尹涵宇企微登录实测；轮换旧 webhook 凭证。

---

## 2026-07-10 · Codex 阻断项热修（Cursor）

**做了什么**：按 `Codex独立复审阻断单_20260710.md` 修复 P0/P1：收紧 `is_platform_console_active`（break-glass 须在职、仅总部 role=ops）；物资接口改 session 绑定；`app.py` webhook 统一走 `push_webhooks.env`；移除 bootstrap 对 roster/targets 自动导入与 `/api/roster` JSON fallback；加强 `audit_truth_sources`；备份脱敏 config 并含 `secure/*.env`。

**验证**：smoke 10 PASS；audit failures=[]；platform_console 从 7 人降至 4 人。

**可回滚**：`app.py.bak.codex_blockfix_*`

---

## 2026-07-10 · Codex 二次阻断闭环（Cursor）

**做了什么**：移除 `_assert_session_principal` 内平台权限 bypass（入库/出库/盘点必须本人+本校区校长）；`audit_truth_sources` 改 AST 按 handler 检守卫、负向回归自测、break-glass 负向案例、secure env 缺失改 failure、config webhook 非空非脱敏即 failure。

**验证**：audit failures=[]；smoke 10 PASS。

**可回滚**：`routes/inventory.py.bak.codex_round3_*`

---

## 2026-07-10 · Codex 三次阻断闭环（Cursor）

**做了什么**：按 `Codex三次复审_20260710.md` 修 P1-2：`audit_truth_sources._inventory_guard_failures` 改真实 `ast.Call` 函数名检测（不再靠源码字符串）；新增 `_assert_platform_or_hr_actor` 收敛 `approve_out`/`open_period` 授权；负向自测覆盖注释守卫、删除 actor、principal 平台 bypass 共 5 项。

**改了哪些文件**：生产 `routes/inventory.py`、`tools/audit_truth_sources.py`；本地补丁 `暂存/truth_sources_20260710/`

**验证方式**：`py_compile` 通过；`systemctl restart daily-report-container`；health 200；smoke 10 PASS；`audit_truth_sources` failures=[]（含负向回归）

**可回滚锚点**：`inventory.py.bak.codex_round4_20260710_130200`、`audit_truth_sources.py.bak.codex_round4_20260710_130200`

**签署**：Codex 四次复审通过，`production_deployments.md` 末条 `verified_by=Codex`。报告：`暂存/truth_sources_20260710/Codex四次复审签署_20260710.html`

