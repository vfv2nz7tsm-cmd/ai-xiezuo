# 项目上下文

更新时间：2026-06-11

> **记忆同步纪律：** `agent_memory/{context,progress,bugs}.md` 在 Lexar2T 与桌面 AI 工作台必须字节级一致。挂盘后运行 `/Volumes/Lexar2T/AI协作/脚本/sync_ai_memory_mirror.sh`；未挂盘时只改桌面副本，挂盘后脚本会自动把较新版本提升到 Lexar 再镜像回桌面。

## 双工作区

| 路径 | 角色 |
|------|------|
| `/Volumes/Lexar2T/AI协作/` | **真源**。Cursor / Codex / Claude 挂盘时的主工作区 |
| `/Users/sardguo/Desktop/AI工作台/` | **镜像**。出差或未挂盘时的离线工作台 |
| `agent_memory/lexar_offline_queue/` | 未挂盘时 work_log / Obsidian 摘要 / 交付物待同步队列 |

禁止：Lexar2T 根散落、`workbuddy/`、`vs code/` 重建、生产源码长期放本地。

## 角色与规约

郭仲奇指定 **Cursor 为 Lexar2T AI 协作唯一 Agent**（挂盘时）。规约单一真源：`/Volumes/Lexar2T/AI协作/AGENTS.md`。

**业务速查：** `/Volumes/Lexar2T/AI协作/Codex能力建设/cursor-business-context.md`（含 API/口径/校验/企微/待办）

## 协作体验硬规则

- 评估/检查类任务必须先快速给初判：3-5 分钟内交付“能不能用、最大问题、下一步查什么”，不能把简单判断拖成 30-40 分钟后台审计。
- 长任务必须分段交付可见结果：每 5-10 分钟汇报当前结论、证据和剩余动作；不要让用户只看到反复重连或 `stream disconnected before completion`。
- 先结论、后证据、再深挖。已能判断核心问题时，先发阶段性结论，再继续查细节。
- 工具调用和代码阅读要控范围：先按用户问题验证最小闭环，只有在结论需要支撑或准备修改时再扩展到源码、配置和完整链路。
- 若出现断流、长时间无响应或任务明显过慢，下一轮必须主动压缩范围、给时间盒和明确交付物，避免重复同类体验问题。

## 目录地图

| 路径 | 用途 |
|------|------|
| `/Volumes/Lexar2T/鲸锐体育/` | 业务定稿（数据/营销/文档/学习资料/技术系统） |
| `/Volumes/Lexar2T/AI协作/暂存/` | 草稿、设计对接、生产 HTML 拉取副本 |
| `/Volumes/Lexar2T/AI协作/脚本/` | 一次性工具、镜像脚本 |
| `/Volumes/Lexar2T/AI协作/Obsidian知识库/` | 长期记忆索引（摘要+路径，非原件保险柜） |
| `/Volumes/Lexar2T/.git-repos/ai-xiezuo.git` | AI协作 本地 Git bare（origin，不上云） |
| `/Volumes/Lexar2T/AI协作/记忆备份/*-memory-2026-05-23/` | 跨工具 work_log 与 memory 备份 |
| `agent_memory/{context,progress,bugs}.md` | 当前会话/任务状态（Lexar 与桌面镜像一致） |

## 生产系统 · 鲸锐日报 V2

- `81.70.174.77:/opt/jingrui-daily-v2`，`:8898`，`daily-report.service`，对外 `https://jrsport.cn`
- 库：`jingrui.db`（根目录，配置/目标/考勤）；日报数据 **`data/reports.sqlite3`**（根目录 `reports.sqlite3` 为空壳，勿混）
- 鉴权：query `?token=…`（勿写进 OB/回复）；企微 session → `/api/me`、`jingrui_session` cookie
- 新 API → `routes/` + `route_table.py`，**不动 app.py**
- 写生产：用户显式批准 → 备份 → 部署 → `tools/smoke_test.sh`（17）→ 浏览器实测
- 日常巡检只用 `tools/smoke_readonly.sh` 和只读化 `quality_monitor.py`；**勿**把会写库的 `smoke_test.sh` 当 cron
- 提报校验：`validate()` 仅校区+姓名；`data-required` 见业务速查；**remark/leave/absent 永不 required**
- 目标口径：消课 API 字段 `consume`（万元目标×10000 比实际元）；已取消新签人数目标维度
- 根入口：`/` → `/console.html`（2026-06-08 上线）；`/entry.html` 仍为日报提报入口

## 小麦 API

- 只读同步 SQLite；课耗日期≠日级课消真值；库存课时=估算口径
- 凭证仅在服务器 `secure/`，零文件化

## 教练课时费与薪酬口径（2026-06-11）

- **职级单价 D（全区统一）**：初 70 / 中 80 / 高 90；实习 = 35（初级半价）。吴忠与银川同一套，不给吴忠单独表。
- **课时费实发（6 月起，口径甲）**：`(全价节×D + 半价节×D×50%) × (50% + 50%×消课率系数 E)`；无消课目标时 E 系数按 1.0。
- **提佣**：`commission_rules` 全区共用跳档，无 campus 维度。
- **教学主管**：2026-06 起不计教练课时费（片区计提另计）。
- **花名册**：`per_session_rate` 仍可覆盖初级/实习；制度拉齐后吴忠默认走职级，不保留 50/25 旧值。
- **代码**：`tools/lesson_sessions.py`、`routes/salary.py`
- **OB**：[[鲸锐体育/薪酬绩效/教练职级单价全区统一|教练职级单价全区统一]]

## 知识库读序（处理业务任务前）

1. `Obsidian知识库/首页.md` → `鲸锐体育/业务记忆总索引.md`
2. 高频问答 → `鲸锐体育/鲸锐体育常用问答入口.md`
3. 日报问题 → `鲸锐体育/日报系统/日报系统索引.md`
4. 协作规则 → `AI协作/工作日志与提示词/个人使用画像-郭仲奇-跨AI协作版.md`
5. Git 版本管理 → `AI协作/工作日志与提示词/AI协作工作区Git版本管理.md`

## Obsidian 同步纪律

- 每次实质工作结束：**主动**写 OB 摘要（结论、成品路径、口径、验证、回滚），接入相关索引。
- 完整 HTML/大文件只记路径，正文放 `鲸锐体育/` 或 `AI协作/暂存/`。
- 命名规约真源：`记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`；文件名禁止日期后缀。

## 产品方向 · 内部 SaaS（2026-06-08 记入）

- **阶段定义**：内部 SaaS，不是对外售卖 SaaS
- **7 步推进**：入口、日报、薪酬、异常、小麦、物资考勤、运营保障（见 OB [[鲸锐体育/技术系统/内部SaaS总控台稳定化第一轮验收]]）
- **物资权限**：`entry` 物资入口 **仅校长**；HR（石曼）审批出库
- **考勤**：入口全员可见（请假链：校长 → 总经理 → HR）

## Lexar2T 未挂载时

不能假装写入外置硬盘。顺序：

1. 继续维护本机 `agent_memory/` 三件套（与挂盘时同结构）
2. work_log / OB 摘要 / 交付物 → `agent_memory/lexar_offline_queue/`
3. 挂盘后运行 `/Volumes/Lexar2T/AI协作/脚本/sync_ai_memory_mirror.sh`（或桌面快捷脚本）

同步脚本会：处理离线队列 → 智能合并 agent_memory → 镜像到桌面 `02-AI上下文包/` → 刷新 `_离线快照/`。

## Claude Code 项目桶

桌面项目记忆路径：`/Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md`

若为空，从 `02-AI上下文包/claude_project_MEMORY.md` 恢复。Lexar 项目桶：`-Volumes-Lexar2T-AI--`。

## Git

- 工作区 origin = 同盘 bare；**不上云**
- 日常：`git add` → `commit` → `push`（无需网络）
