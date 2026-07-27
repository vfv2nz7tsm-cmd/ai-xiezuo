# 每周文档维护巡检记录（2026-07-27）

## 本次范围

- 触发：Cursor Automation 每周文档维护（cron：2026-07-27）。
- 工作分支：`cursor/ai-c7ed`。
- 最近 7 天窗口：本次运行向前 7 天。
- 查询方式：`git log --all --since='7 days ago' --name-status -- 脚本 02-AI上下文包 agent_memory/progress.md 'Obsidian知识库'`。
- 命中的近期提交：`50ed9b0`（`origin/cursor/ai-f417`，主题：`docs: 每周文档维护巡检`）。
- 本次业务口径校准源：`02-AI上下文包/cursor-business-context.md`。

> 注意：`cursor/ai-c7ed` 本分支最近 7 天无提交；`50ed9b0` 来自其他远端分支。除业务口径真源可直接核准的事项外，其他路径按“待合入/待核实”记录。

## 业务口径校准

- 校区：10 校区，银川 8 个（一中、二中、十二小、阅海、中海环宇、实验二小、极速游隼、湖畔）+ 吴忠 2 个（万达、金塔）。
- 鉴权：`jr_session` Cookie / 企微 session；URL `?token=` 已废弃，不再作为入口或总控台访问方式。
- 数据真源：日报系统是经营真值；小麦 API 只读同步与核对，不能替代日级经营口径。
- 生产真源：`81.70.174.77:/opt/jingrui-daily-v2`，端口 `8898`，服务 `daily-report.service`。
- 桌面真源：`~/Desktop/AI工作台/` 与 `~/Desktop/鲸锐工作台/`；Lexar 路径仅作历史来源或可选备份。

## 最近 7 天变更摘要

| commit / 分支 | 变更文件 | 与本次文档维护的关系 |
|---|---|---|
| `50ed9b0` / `origin/cursor/ai-f417` | `agent_memory/weekly_doc_maintenance_20260720.md` | 上次巡检记录只在远端分支；本次在当前分支新增 2026-07-27 巡检记录，保留“远端分支待合入/待核实”的判断 |
| `50ed9b0` / `origin/cursor/ai-f417` | `agent_memory/progress.md` | 远端分支新增 2026-07-20 巡检段落；本次在当前分支新增 2026-07-27 段落 |
| `50ed9b0` / `origin/cursor/ai-f417` | `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md` | 远端分支已修正员工填报入口鉴权说明；本次同步到当前分支，并补本次巡检留档 |
| `50ed9b0` / `origin/cursor/ai-f417` | `记忆备份/codex-memory-2026-05-23/work_log.md` | 远端 work_log 记录未在当前分支；本次追加 2026-07-27 记录 |

## 已直接更新

### `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`

- 用途：日报系统常用入口索引，给后续 AI 和人工快速确认入口地址、鉴权方式和生产边界。
- 路径：`~/Desktop/AI工作台/Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`。
- 操作步骤：
  1. 读取 `02-AI上下文包/cursor-business-context.md`，确认 `jr_session` Cookie / 企微 session 是现行口径。
  2. 对照最近 7 天提交 `50ed9b0` 对同一文件的修正。
  3. 将员工填报入口说明改为“需 `jr_session` Cookie / 企微 session；URL `?token=` 已废弃”。
  4. 在变更留档中加入本次文档维护巡检，方便后续追溯。
- 常见踩坑：
  - 不再生成、传播或默认使用 `?token=` 入口。
  - 旧文档中历史 token 示例不代表当前可用，只能作为历史改造记录。
  - 不把本地 HTML、旧镜像或 Lexar 路径当生产真源，生产仍以 `81.70.174.77:/opt/jingrui-daily-v2` 为准。

### `agent_memory/progress.md`

- 用途：当前任务状态入口，记录开放待办、生产锚点和最近文档维护结论。
- 路径：`~/Desktop/AI工作台/agent_memory/progress.md`。
- 操作步骤：
  1. 保留 2026-06-27 桌面双工作台整理结论。
  2. 新增 2026-07-27 文档维护巡检段落。
  3. 标明 7/20 记录来自 `origin/cursor/ai-f417`，当前分支不写成已合入。
- 常见踩坑：
  - `git log --all` 会看到其他远端分支，不能直接写成当前分支已交付。
  - 不把 `origin/cursor/ai-f417` 的 `agent_memory/weekly_doc_maintenance_20260720.md` 写成当前分支已有文件。

### `agent_memory/weekly_doc_maintenance_20260727.md`

- 用途：记录本次周度文档维护的范围、判断依据、变更摘要与建议更新清单。
- 路径：`~/Desktop/AI工作台/agent_memory/weekly_doc_maintenance_20260727.md`。
- 操作步骤：
  1. 用 git 精确锁定最近 7 天窗口内的优先范围变更文件。
  2. 只读取命中的近期变更与业务口径真源。
  3. 将当前分支可确认的事项直接更新；未合入内容标“待合入/待核实”。
- 常见踩坑：
  - 不碰 `Obsidian/.obsidian/workspace.json` 与大素材目录。
  - 不补写凭证、API 密钥、真实 token 或生产敏感明细。
  - 不编造 API、凭证、生产路径；不确定处写“待核实”。

## 建议更新的文件列表

### 1. `agent_memory/weekly_doc_maintenance_20260720.md`（待合入/待核实）

- 用途：2026-07-20 周度文档维护记录。
- 来源：`50ed9b0:agent_memory/weekly_doc_maintenance_20260720.md`。
- 建议：如后续合入 `origin/cursor/ai-f417`，保留该记录；若不合入，可用本次 2026-07-27 记录替代当前分支缺口。
- 常见踩坑：该文件来自其他远端分支，不能在当前分支引用为已存在路径。

### 2. `脚本/README.md`（本次无实质改动）

- 用途：脚本库总入口。
- 当前核对：最近 7 天优先范围未命中新脚本变更；当前说明仍保持“生产真源在 `81.70.174.77:/opt/jingrui-daily-v2`”。
- 建议：后续如 `脚本/jingrui_deploy/` 或其他部署脚本有新提交，再补“用途、路径、操作步骤、常见踩坑”。
- 常见踩坑：
  - 部署类脚本可能涉及生产写操作，不能当只读巡检脚本随意执行。
  - Lexar/DATA1 写死路径只能作为历史来源提示，不能写成真源。

### 3. `脚本/jingrui_deploy/README.md`（建议后续新增，待脚本变更触发）

- 用途：日报生产部署、鉴权/Token/Session 热修脚本说明。
- 当前核对：本次最近 7 天未命中该目录新变更。
- 建议：下一次如果部署脚本有新提交，优先补 README，写清备份、授权、smoke、浏览器实测四步。
- 常见踩坑：
  - URL `?token=` 已废弃；历史 Token 阶段文档应写清 exchange 到 `jr_session` 的迁移链。
  - `smoke_test_bearer.sh` 与生产数据写入风险需逐项核实，不能默认当日常只读巡检。

## 本次未处理

- 未修改 `Obsidian/.obsidian/workspace.json`。
- 未读取或写入大素材目录。
- 未执行生产 SSH、部署、重启或任何凭证相关操作。
- 未合并其他远端分支；相关路径均标注“待合入/待核实”。
