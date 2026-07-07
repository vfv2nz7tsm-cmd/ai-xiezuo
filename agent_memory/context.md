# 项目上下文

更新时间：2026-07-07

> **当前唯一指定工作区：** `~/Desktop/AI工作台/`。业务定稿 → `~/Desktop/鲸锐工作台/`。Lexar 仅可选备份，非真源。

## 工作区定位

| 路径 | 角色 |
|------|------|
| `~/Desktop/AI工作台/` | AI 协作真源（规约、脚本、记忆、OB、暂存） |
| `~/Desktop/鲸锐工作台/` | 业务五桶（数据/营销/文档/学习资料/技术系统） |
| `~/Desktop/AI工作台/agent_memory/` | 当前任务状态（**先读 `SYNC.md`**） |
| `~/Desktop/AI工作台/Obsidian知识库/` | 业务长期记忆（摘要+索引+路径） |
| `~/Desktop/AI工作台/02-AI上下文包/` | 给 AI 读的上下文快照（含 `_离线快照/`） |

禁止：重建 `workbuddy/`、`vs code/`；生产源码长期放本地；产出散落桌面其他位置。

## 规约与速查

- 跨工具规约：`~/Desktop/AI工作台/AGENTS.md`
- 业务速查：`~/Desktop/AI工作台/02-AI上下文包/cursor-business-context.md`
- 整理留档：`Obsidian知识库/鲸锐体育/文档/桌面工作台整理留档_20260627.md`

## 知识库读序

1. `Obsidian知识库/首页.md` → `鲸锐体育/业务记忆总索引.md`
2. 日报 → `鲸锐体育/日报系统/日报系统索引.md`
3. 小麦并轨 → `技术系统/05_小麦并轨对接/阶段性收尾_20260626.md`（鲸锐工作台）
4. 协作偏好 → `AI协作/工作日志与提示词/个人使用画像-郭仲奇-跨AI协作版.md`

## 生产系统 · 鲸锐日报 V2

- `81.70.174.77:/opt/jingrui-daily-v2`，`:8898`，**`daily-report-container.service`**（Podman），`https://jrsport.cn`
- 重启：`systemctl restart daily-report-container` · **勿** `restart daily-report`（disabled）
- 审计链：`agent_memory/production_deployments.md` · 开任务：`agent_memory/SYNC.md`
- 库：`data/reports.sqlite3`（根目录空壳 `reports.sqlite3` 勿用）
- 鉴权（2026-06-23 后）：Cookie `jr_session` + 企微 session；**URL `?token=` 已拒**
- 新 API → `routes/` + `routes/__init__.py`，不动 app.py
- 写生产：批准 → 备份 → 部署 → `tools/smoke_test.sh` → 浏览器实测
- 本地补丁镜像：`~/Desktop/鲸锐工作台/技术系统/日报系统/`

## 小麦 API / 并轨（2026-06-26 收尾）

- 代码包：`~/Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/`
- 日报=经营真值；小麦=核对；课包=每月半自动 Excel 导入
- 客户端铁律：`lib/xiaomai_client.py` · `json=params` · `current/size`

## 教练课时费口径（2026-06-11）

- D：初70/中80/高90，实习35（全区统一）
- 公式（口径甲）：`(全价节×D + 半价节×D×50%) × (50% + 50%×E)`
- OB：[[鲸锐体育/薪酬绩效/教练职级单价全区统一]]

## Obsidian 纪律

- 实质工作结束写 OB 摘要，挂索引；完整 HTML 只记**桌面路径**
- 命名规约：`记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`

## Git（AI 工作台）

- 工作区：`~/Desktop/AI工作台/.git`
- origin：`file:///Volumes/Lexar2T/.git-repos/ai-xiezuo.git`（push 需 Lexar 在线）
- 鲸锐工作台：**无 Git**，勿初始化除非用户要求

## Claude Code 项目桶

`~/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md` — 空则从 `02-AI上下文包/claude_project_MEMORY.md` 恢复。
