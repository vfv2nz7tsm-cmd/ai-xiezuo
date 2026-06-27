# 鲸锐体育日报系统 · Cursor 业务速查

> 每次开新 Cursor 对话时拖入本文件。真源：`~/Desktop/AI工作台/AGENTS.md` · 更新：2026-06-27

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
| 端口 | `8898` |
| 源码 | `/opt/jingrui-daily-v2/` |
| 日报库 | **`data/reports.sqlite3`**（根目录 `reports.sqlite3` 为空壳） |
| 配置库 | `jingrui.db`（目标/考勤/配置） |
| service | `daily-report.service` |
| 域名 | `https://jrsport.cn` |
| 鉴权 | **`jr_session` Cookie** + 企微 session；**URL `?token=` 已拒（2026-06-23）** |
| 本地补丁 | `~/Desktop/鲸锐工作台/技术系统/日报系统/patches/` |

**新 API**：`routes/<feature>.py` + `@register_route` → `routes/__init__.py` import → **不动 app.py**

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

---

## 3. 数据口径（踩坑）

- 消课 API：`consume`（万元目标 ×10000 比实际元）
- 新签：顾问 `new_num`；**已取消新签人数目标维度**
- 课时费（6 月起口径甲）：`(全价节×D + 半价节×D×50%) × (50% + 50%×E)`；**D 全区** 初70/中80/高90，实习35
- 课节明细：`lesson_sessions` 在 `payload_json`；缺则课时费按 0
- 小麦：只读同步；`current/size`；日报=真值，小麦=核对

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

---

## 6. 操作纪律

- 改生产前备份 → 部署 → `tools/smoke_test.sh` → 浏览器实测
- 凭证不进 git/HTML/聊天
- 日常巡检用 `smoke_readonly.sh`，勿误跑会写库的 scan

---

## 7. 开放待办（2026-06-27 核验）

| 项 | 状态 |
|---|---|
| 6 月课节明细补填 | **仍 open**：6 月教练日报 470 条中 283 条缺 `lesson_sessions` |
| 9 教练消课目标 | 待总部/配置页核对 |
| 财务 Excel 口径甲 | 待财务改模板 |
| salary 课时费明细 UI | 待生产验收 |
| R6 提成参数配置化 | P2 |

详情：`~/Desktop/AI工作台/00-每日入口/开放待办核验_20260627.md`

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
