# 当前任务进度

更新时间：2026-07-07

> 历史进度 → `agent_memory/archive/progress-through-20260622.md` · **开任务先读** → `agent_memory/SYNC.md` · work_log 索引 → `agent_memory/work_log_index.md`

## 打扫纪律（每次实质任务后）

```bash
bash 脚本/cleanup_ai_workbench.sh --node-modules   # 真删
bash 脚本/cleanup_ai_workbench.sh --dry-run --node-modules   # 预览
```

说明见 `暂存/README.md` §干完活随手打扫 · 规约 `AGENTS.md` §5.4

## 最近完成（2026-07-07 · 全面核对 + 文档真值刷新）

- [x] **P0/P1 权限边界修复 Codex 补审**（2026-07-07）：对 Cursor 上线补丁做只读复审；health 200、备份锚点齐、`py_compile` 通过、`smoke_readonly.sh` 9 PASS；匿名 submit/weekly/missing/aggregate/真校长匿名提佣均 401，本机 Bearer weekly/missing/aggregate 200；`production_deployments.md` 末行已填 Codex 审核说明
- [x] **日报系统对抗式审查（只读）**（2026-07-07）：生产 health/deep、DB quick_check、`smoke_readonly.sh` 均 PASS；发现 `/api/submit` 身份未绑定、提佣入口 `_hq_allowed` 权限误判、匿名经营摘要接口、旧 service 名和 query token 残留等稳修项；成品 `暂存/日报系统对抗式审查_20260707.html`
- [x] **鲸锐与国菁合作终止协议草案**（2026-07-07）：核对扫描合同关键条款，生成 MD/HTML/DOCX/PDF；终止日写为 2026-06-30 24:00，费用边界限定为截至 6/30 经确认人员费用，7/1 后费用由乙方承担
- [x] **三工具交接纪律落地**（2026-07-07）：`SYNC.md` + `production_deployments.md` + `sync_agent_context.sh`；AGENTS §7.3/§6 增补
- [x] **全面状态核对**（2026-07-07）：生产 SSH 只读 + DB 实查 + git/work_log 交叉验证；澄清现役 Podman 容器、6 月薪酬/课节明细真值；成品 `暂存/全面状态核对_20260707.html`
- [x] **progress + cursor-business-context 刷新**（2026-07-07）：现役服务、待办口径、7 月初交付同步进记忆
- [x] **quality_monitor 定时任务修复**（2026-07-07）：生产 unit 补 `PYTHONPATH`，`After=daily-report-container`；手动触发 success

## 最近完成（2026-07-03～06 · 生产交付）

- [x] **P1 薪酬/配置 GET 鉴权**（7/3）：5 个薪酬 GET + admin/config GET 加 `platform_console`；localhost Bearer 白名单
- [x] **配置中心加载期自动 align 删除**（7/3）：防静默重写整月个人目标
- [x] **无目标教练绩效规则**（7/3）：rev+consume 双 0 → satisfaction_only
- [x] **小麦官方课时账户 API**（7/3）：`xiaomai_hour_accounts` + 看板库存改官方口径优先
- [x] **一中 6 月课时费补填清单**（7/4）：`暂存/一中课时费补填清单_20260704/`
- [x] **企微扫码 invalid state 修复**（7/5）：`oauth_pending_states` 服务端校验
- [x] **月度提佣提报上线**（7/5）：`commission_report.html` + 总部汇总 + API
- [x] **小麦自动薪酬 P0+P1**（7/5）：同步参数修复 + 提佣预填 API
- [x] **6 月满意度月份修复 + 重算**（7/6）：31 条归 2026-06；误写 7 月已迁回
- [x] **校长薪酬 UI + 输入框热修**（7/6）：formatPerformanceShort、提佣/配置 oninput 整表重绘
- [x] **吴忠课时费单价恢复 + 绩效列**（7/6）：50/60/70 分叉；`performance_pay` 列
- [x] **总部移出薪酬核算**（7/6）：4 人排除；6 月草稿 45 人

## 最近完成（2026-06-27～07-01 · 本地/经营）

- [x] Cursor 临期额度任务包、质量门禁 PASS、体培净利润差异分析、短视频直播周报总汇总等（见 7/1 前 progress）

## 阶段收尾（勿重开）

- [x] **小麦并轨**（2026-06-26）→ `~/Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/`
- [x] **校长异常自助** → `~/Desktop/鲸锐工作台/技术系统/日报系统/`
- [x] **Token 阶段一**（2026-06-23）→ `~/Desktop/AI工作台/暂存/归档/20260623_Token与小程序/`

## 待办（开放 · 业务）

- [x] **日报系统 P0 权限稳修** — `/api/submit` 绑定企微 session 身份；提佣入口 `_hq_allowed` 不再把任意登录 session 当总部；匿名提佣提交/读取改 401/403；Cursor 已上线，Codex 只读复审通过（真实企微填报需业务端实测）
- [ ] **日报系统 P1 稳定性清理** — 匿名 `/api/campus/weekly-review`、`/api/report-status/missing` 已收权，`?token=` query 残留和默认 smoke 已处理；剩余 systemd `After=daily-report.service` 改 `daily-report-container.service`
- [x] **企微 unbound 身份收紧** — 2026-07-07：`assert_staff_self` unbound→403；`entry.html` 隐藏未绑定时的手动选身份入口
- [ ] **6 月发薪最终确认** — 7/7 实查：45 人全 `draft`，应发合计 **221,135.27 元**；满意度 31 条已在 6 月；需在薪酬页「重新计算」后人工复核 → 确认发薪
- [ ] **6 月课节明细补填（薪酬卡点）** — 7/7 实查：教练日报 794 条；**有上课（lessons>0）却缺 `lesson_sessions`：38 条**（宽口径缺 474 条含 0 节课日报）。一中清单 7/4 已出 → 管恩惠催办
- [ ] **7 月提佣提报** — 功能已上线，7/7 实查 7 校均未提交
- [ ] 9 名教练 6 月消课目标补配
- [ ] 财务 Excel 按口径甲改模板
- [ ] R6 校长名单/主管片区/提成参数配置化（P2）

## 7 月短视频 GEO（低强度 · 已交付计划）

- 成品：`~/Desktop/AI工作台/01-当前项目/鲸锐短视频GEO方案/`
- 口径：1 试点校区；每周五 1 条；7 月 4 条成片；GEO 2 篇
- OB：[[鲸锐体育/营销素材/短视频GEO低强度月度计划]]

## 生产锚点

- 服务器：`81.70.174.77:/opt/jingrui-daily-v2`，`:8898`
- **现役 Web**：`daily-report-container.service`（Podman `jingrui-daily-prod`，host 网络）· 重启 `systemctl restart daily-report-container`
- **已停用**：`daily-report.service`（disabled，勿再 restart）
- 质量巡检：`jingrui-daily-quality-monitor.timer` · unit 已修 PYTHONPATH（2026-07-07）
- 本地补丁镜像：`~/Desktop/鲸锐工作台/技术系统/日报系统/patches/`
- 业务真源：`~/Desktop/鲸锐工作台/` · AI 真源：`~/Desktop/AI工作台/`
- 核对报告：`暂存/全面状态核对_20260707.html`
