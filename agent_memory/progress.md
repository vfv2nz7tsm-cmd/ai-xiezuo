# 当前任务进度

更新时间：2026-07-10

> 历史进度 → `agent_memory/archive/progress-through-20260622.md` · **开任务先读** → `agent_memory/SYNC.md` · work_log 索引 → `agent_memory/work_log_index.md`

## 最近完成（2026-07-10 · 日报系统真源治理上线）

- [x] **日报系统真源统一改造**：按任务书全套上线。新增 `lib/runtime_truth.py` 统一读取在职人员/校区/别名/校长/目标视图；`wecom_auth` 仅认 `staff_members` 在职记录并复核 session+校区；`save_admin_config` 停止写 reports 旧目标表；`/api/goals` 改读 `jingrui.db`；提佣预填目标改读 `jingrui.db`；夜报脚本去硬编码校长/凭证，改 `secure/push_webhooks.env`；双库备份+verify+归档+`audit_truth_sources` 门禁。补丁 `暂存/truth_sources_20260710/`；smoke **10 PASS**。
- [x] **Codex 四次复审通过并签署**：P1-2 已改为真实 `ast.Call` 校验；approve/open 统一 actor 守卫；五种独立负向变异全部检出，mutation no-op 明确失败。末条 `verified_by=Codex`。签署报告：`暂存/truth_sources_20260710/Codex四次复审签署_20260710.html`。
- [x] **已补只读核验**：林雪/尹涵宇均为 active，按正式校区名在企微运行时花名册各命中 1 条；四张目标相关表与部署前备份条数/hash 全等；夜报 8 名校长与独立 active staff 查询完全一致。
- [ ] **人工验收待完成**：两人本人企微重新登录提报；配置中心只保存人员前后再比对四张目标相关表 hash；后台轮换旧 webhook。
- [ ] **已知观察**：7 条 stale map 自然失效；中海/湖畔 principal 字段差异 2 条待业务确认；12:01 两次重启因 10 秒内未优雅退出被 SIGKILL，随后启动正常。

## 最近完成（2026-07-10 · 日报系统生产只读巡检）

- [x] **日报系统巡检**：现役 `daily-report-container.service` active，Podman 容器运行正常；公网/本机 health 正常，`tools/smoke_readonly.sh` 9 PASS，SQLite `PRAGMA quick_check` 返回 `ok`；质量巡检、日报推送、补偿检查最近一次均 `status=0/SUCCESS`。近 24 小时日志有 7/9 部署重启前两次失败和一次客户端断连 `BrokenPipeError`，当前服务已连续稳定运行约 18 小时，无需处置。
- [x] **日报系统真源对抗式审查**：只读扫描 Web、现役 systemd 任务、两库、旧 JSON/YAML、企微 map、备份/归档链，确认 11 项问题（4 P0 / 5 P1 / 2 P2）；HTML 成品与 Cursor 统一任务书在 `暂存/日报系统真源对抗式审查_20260710/`，生产未改。

## 进行中（2026-07-09 · 自动薪酬 7 月并行验证）

- [x] **日报系统真源统一改造**：已按任务书部署生产（见上）。
- [ ] **实验二小 7/18–23 NYBO 全国赛代课（一次性，脚本处理不动生产）**：马冬虎带队 6 天，田鸿博填"班级×实际带课人"表（Claude 已按近 5 周规律预生成班级清单，周一无课；周二比赛班大概率随队停课待确认）。8 月初算 7 月工资时 Claude 跑脚本转移消课归属并出转移明细给 HR（方法同 6 月李伟核对）。**代课系统化功能（teacher_substitutions）降级为备选**：任务书留存 `暂存/substitution_spec_20260709/`，仅当 7 月影子验证发现代课高频常态化再启动实施。
- [ ] **7 月自动薪酬影子验证**：系统只出数不发钱，月底与 HR 逐人对差。验收标准：|系统−应发|≤1 元人数占比 ≥95% 且无单人差 >500。基线见 `暂存/自动薪酬可信度体检_2026-06.html`（课时费 91% / 个人提佣 60% / 校区实收 ~100%）。
- [ ] **源头三修复（发通知即生效）**：①补花名册（唐培翔→吴忠等，见体检④）②比赛班/代课点名或登记表填实际老师 ③签单归属人填到实际顾问（十二小/吴忠/湖畔现 100% 挂校长）。

## 最近完成（2026-07-09 · 6 月薪酬对数）

- [x] **国菁终止协议回稿修改审查**：对比我方 PDF 草案与国菁 DOCX 净稿，确认 DOCX 无 Word 修订/批注记录；实质修改集中在费用、付款期限、品牌下线、反向违约责任、逾期违约金和管辖法院。结论：不建议直接签，必须退回“每日百分之五逾期违约金”和“双方所在地法院”；成品 `暂存/国菁终止协议对比_20260709/国菁终止协议修改对比与法务审查_20260709.html`
- [x] **国菁终止协议签署版**：按用户口径只接受国菁“金额 80,700 + 2026-07-31 前付款”两项，其余全部恢复我方原稿；生成 HTML/DOCX/PDF 签署版，PDF 已渲染页图核查，禁止项（10,000、每日百分之五、双方所在地、4.3、即时下线）未出现；成品 `~/Desktop/鲸锐工作台/文档/02_方案制度与手册/国菁合作终止协议_20260709_签署版/`
- [x] **6 月提佣课时费对数**（系统 vs HR Excel，全 8 校区×4 维度）：主因=小麦归属字段（27% 挂校长/13% 空）；退费两处真金白银差异（二中 Excel 多算 16,423、实验二小漏 4,271）；成品 `暂存/对数报告_2026-06_提佣课时费.html`
- [x] **李伟差额核实**：比赛班消课挂马冬虎名下致少归 1,369，HR 解释成立（金额需修正）；教练消课表 `暂存/教练消课金额_2026-06.html`
- [x] **自动薪酬可信度体检**：四大薪酬项分项分校区可自动率 + 7 月并行验证方案；成品 `暂存/自动薪酬可信度体检_2026-06.html`

## 打扫纪律（每次实质任务后）

```bash
bash 脚本/cleanup_ai_workbench.sh --node-modules   # 真删
bash 脚本/cleanup_ai_workbench.sh --dry-run --node-modules   # 预览
```

说明见 `暂存/README.md` §干完活随手打扫 · 规约 `AGENTS.md` §5.4

## 最近完成（2026-07-08 · 本机工具链）

- [x] **CC Switch / npm 升级失败修复**（2026-07-08）：确认失败根因是升级器进程环境找不到 `npm`，且 `npm whoami` 未登录提示不影响公开包安装；已用用户级 npm 升级 Claude Code `2.1.204`、Codex `0.143.0`，并修复 `升级工具.command` 与 `脚本/launch_cc_switch.sh` 的 PATH。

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
