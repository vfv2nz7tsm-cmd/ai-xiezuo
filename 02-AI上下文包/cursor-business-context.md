# 鲸锐体育日报系统 · Cursor 业务速查

> 每次开新 Cursor 对话时拖入本文件。真源：`~/Desktop/AI工作台/AGENTS.md` · 更新：**2026-07-07**

---

## 0. 基本信息

- **公司**：宁夏光耀集团·鲸锐体育运动有限公司
- **业务**：青少年体育培训（小篮球为主），**10 个校区**
- **校区**：银川 8（一中、二中、十二小、阅海、中海环宇、实验二小、极速游隼、湖畔）+ 吴忠 2（万达、金塔）
- **用户**：郭仲奇（sardguo），全程中文
- **桌面路径**：业务 `~/Desktop/鲸锐工作台/` · AI `~/Desktop/AI工作台/`

---

## 1. 系统架构

| 项 | 值 |
|---|---|
| 服务器 | `81.70.174.77` |
| 端口 | `8898`（容器 host 网络，监听 `127.0.0.1:8898`） |
| 源码 | `/opt/jingrui-daily-v2/` |
| 日报库 | **`data/reports.sqlite3`**（根目录 `reports.sqlite3` 为空壳） |
| 配置库 | `jingrui.db`（目标/考勤/配置；根目录同名 0 字节为弃置） |
| **现役 Web service** | **`daily-report-container.service`**（Podman `jingrui-daily-prod`） |
| 重启命令 | `systemctl restart daily-report-container` |
| 已停用 | `daily-report.service`（disabled · 与容器抢 8898，勿 restart） |
| 域名 | `https://jrsport.cn` |
| 鉴权 | **`jr_session` Cookie** + 企微 session；**URL `?token=` 已拒（2026-06-23）** |
| 本地补丁 | `~/Desktop/鲸锐工作台/技术系统/日报系统/patches/` |
| 质量巡检 | `jingrui-daily-quality-monitor.timer` · unit 需 `PYTHONPATH=/opt/jingrui-daily-v2`（2026-07-07 已修） |

**新 API**：`routes/<feature>.py` + `@register_route` → `routes/__init__.py` import → 尽量不动 app.py

**部署后必做**：`bash tools/smoke_test.sh` · `curl http://127.0.0.1:8898/health`

---

## 2. 关键页面

| 页面 | 路径 |
|---|---|
| 根入口 | `/` → `/console.html` |
| 员工提报 | `/entry.html` |
| 教练/顾问/校长 | `/coach_feishu.html` 等 |
| 校长异常自助 | `/principal.html` · 说明 `/principal_reconcile_guide.html` |
| 补报进度 | `/backfill_progress.html`（需企微） |
| 总控台 | `/summary.html`（需 session） |
| 月度提佣提报 | `/commission_report.html`（校长）· 汇总 `/commission_summary_content.html` |
| 薪酬 | `/salary_content.html` |
| 小麦看板 | `/xiaomai_dashboard.html` |

---

## 3. 数据口径（踩坑）

- 消课 API：`consume`（万元目标 ×10000 比实际元）
- 新签：顾问 `new_num`；**已取消新签人数目标维度**
- 课时费（6 月起口径甲）：`(全价节×D + 半价节×D×50%) × (50% + 50%×E)`；**D** 银川 初70/中80/高90，吴忠 50/60/70，实习35
- 课节明细：`lesson_sessions` 在 `payload_json`；缺则课时费按 0；**统计薪酬缺口只看 lessons>0**
- 小麦：只读同步；`current/size`；日报=真值，小麦=核对；官方余额表 `xiaomai_hour_accounts`
- 薪酬：总部 4 人（郭仲奇/黄泳翔/管恩惠/石曼）不参与满意度与月度核算
- 无目标教练：rev+consume 双 0 → 绩效按满意度 only（`assessment_scope=satisfaction_only`）

---

## 4. 校验逻辑

- `validate()` 只硬拦校区+姓名
- `remark`/`leave`/`absent` **永不** `data-required`
- 教练 soft：`trainingQuality`、明日三件事；顾问 soft：明日三件事

---

## 5. 企微 / 小麦

- 配置：`/opt/jingrui-daily-v2/secure/wecom.json`
- 小麦白名单：`/api/me` → `xiaomai_allowed`
- 并轨代码包：`~/Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/`
- QR 登录：state 存 `oauth_pending_states`（服务端校验，不依赖 cookie）

---

## 6. 操作纪律

- 改生产前备份 → 部署 → `tools/smoke_test.sh` → 浏览器实测
- 重启 Web：**只用** `systemctl restart daily-report-container`
- 凭证不进 git/HTML/聊天
- 日常 cron 巡检用 `smoke_readonly.sh` + `quality_monitor.py`；**勿**把会写库的 `smoke_test.sh` 当定时任务

---

## 7. 开放待办（2026-07-07 核验）

| 项 | 状态 |
|---|---|
| 6 月发薪确认 | **45 人 draft**，应发约 22.1 万；满意度 31 条；待复核后确认 |
| 6 月课节明细 | **薪酬卡点 38 条**（lessons>0 缺明细）；宽口径 474/794 |
| 7 月提佣提报 | 功能已上线，**0 校提交** |
| 9 教练消课目标 | 待总部/配置页核对 |
| 财务 Excel 口径甲 | 待财务改模板 |
| R6 提成参数配置化 | P2 |

详情：`暂存/全面状态核对_20260707.html` · 历史 `00-每日入口/开放待办核验_20260627.md`

---

## 8. 目录约定

```
业务定稿  → ~/Desktop/鲸锐工作台/{数据,营销,文档,学习资料,技术系统}/
AI 草稿   → ~/Desktop/AI工作台/暂存/
脚本      → ~/Desktop/AI工作台/脚本/jingrui_deploy/
OB 摘要   → ~/Desktop/AI工作台/Obsidian知识库/
```

Lexar `/Volumes/Lexar2T/` 仅可选备份，非真源。

---

*Cursor 精简版；大改动请同步 `AGENTS.md` 与 OB 索引。*
