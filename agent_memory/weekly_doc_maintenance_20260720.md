# 每周文档维护巡检记录（2026-07-20）

## 本次范围

- 触发：Cursor Automation 每周文档维护（cron：2026-07-20）。
- 最近 7 天窗口：`2026-07-13T16:02:43Z` 至本次运行时间。
- 只看最近 7 天 git 变更：`git -c core.quotePath=false log --all --since='2026-07-13T16:02:43Z' --name-only --pretty=format:'--- %h %aI %s'`。
- 命中的近期提交：`8a4b14b`（`origin/cursor/ai-a2b2`，2026-07-13 16:04 UTC，主题：每周文档维护巡检）。
- 本次业务口径校准源：`02-AI上下文包/cursor-business-context.md`。

## 业务口径校准

- 校区：10 校区，银川 8 个（一中、二中、十二小、阅海、中海环宇、实验二小、极速游隼、湖畔）+ 吴忠 2 个（万达、金塔）。
- 鉴权：`jr_session` Cookie / 企微 session；URL `?token=` 已废弃，不再作为入口或总控台访问方式。
- 数据真源：日报系统是经营真值；小麦 API 只读同步与核对，不能替代日级经营口径。
- 生产真源：`81.70.174.77:/opt/jingrui-daily-v2`，端口 `8898`，服务 `daily-report.service`。
- 桌面真源：`~/Desktop/AI工作台/` 与 `~/Desktop/鲸锐工作台/`；Lexar 路径仅作历史来源或可选备份。

## 最近 7 天变更摘要

| commit / 分支 | 变更文件 | 与本次文档维护的关系 |
|---|---|---|
| `8a4b14b` / `origin/cursor/ai-a2b2` | `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md` | 上周远端维护提交已将员工填报入口从 token 兼容改为 `jr_session`/企微 session；本次同步到当前 `cursor/ai-f417` 分支 |
| `8a4b14b` / `origin/cursor/ai-a2b2` | `agent_memory/progress.md` | 上周远端维护提交新增“2026-07-13 文档维护巡检”段落；当前分支未合入该文件，故本次另起 2026-07-20 巡检锚点 |
| `8a4b14b` / `origin/cursor/ai-a2b2` | `agent_memory/weekly_doc_maintenance_20260713.md` | 上周巡检记录只存在于远端分支；本次不把其中未合入脚本目录写成当前已存在 |
| `8a4b14b` / `origin/cursor/ai-a2b2` | `记忆备份/codex-memory-2026-05-23/work_log.md` | 上周远端 work_log 记录未在当前分支；本次在当前分支追加 2026-07-20 记录 |

> 注意：`8a4b14b` 位于 `origin/cursor/ai-a2b2`，当前工作分支为 `cursor/ai-f417`。除已核实的员工入口鉴权口径外，其余未合入目录或文件只列为“待合入/待核实”。

## 已直接更新

### `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`

- 用途：日报系统常用入口索引，给后续 AI 和人工快速确认入口地址。
- 路径：`~/Desktop/AI工作台/Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`。
- 操作步骤：
  1. 读取 `02-AI上下文包/cursor-business-context.md`，确认 `jr_session` Cookie / 企微 session 是现行口径。
  2. 对照最近 7 天提交 `8a4b14b` 对同一文件的修正。
  3. 将员工填报入口说明改为“需 `jr_session` Cookie / 企微 session；URL `?token=` 已废弃”。
- 常见踩坑：
  - 不再生成、传播或默认使用 `?token=` 入口。
  - 旧文档中历史 token 示例不代表当前可用，只能作为历史改造记录。
  - 不把本地 HTML 或旧镜像当生产真源，生产仍以 `81.70.174.77:/opt/jingrui-daily-v2` 为准。

### `agent_memory/weekly_doc_maintenance_20260720.md`

- 用途：记录本次周度文档维护的范围、判断依据、变更摘要与建议更新清单。
- 路径：`~/Desktop/AI工作台/agent_memory/weekly_doc_maintenance_20260720.md`。
- 操作步骤：
  1. 用 git 精确锁定最近 7 天窗口内的变更文件。
  2. 只读取命中的近期变更与业务口径真源。
  3. 将当前分支可确认的事项直接更新；未合入内容标“待合入/待核实”。
- 常见踩坑：
  - `git log --all` 会看到其他远端分支，不能直接写成当前分支已交付。
  - 不碰 `Obsidian/.obsidian/workspace.json` 与大素材目录。
  - 不补写凭证、API 密钥、真实 token 或生产敏感明细。

## 建议更新的文件列表

### 1. `agent_memory/weekly_doc_maintenance_20260713.md`（待合入/待核实）

- 用途：上周文档维护记录，包含脚本库与日报真源治理的待更新清单。
- 来源：`8a4b14b:agent_memory/weekly_doc_maintenance_20260713.md`。
- 建议：如后续合入 `origin/cursor/ai-a2b2`，保留该记录；若不合入，可用本次 2026-07-20 记录替代其当前分支缺口。
- 常见踩坑：其中提到的部分脚本目录来自其他 7 月远端分支，当前分支未必存在。

### 2. `脚本/README.md`（待后续脚本变更合入后再补）

- 用途：脚本库总入口。
- 当前核对：当前分支存在 `脚本/README.md` 与 `脚本/jingrui_deploy/`，但未见 `脚本/jingrui_daily/`、`脚本/quality_gates/`。
- 建议：等相关脚本目录合入当前分支后，再补“用途、路径、操作步骤、常见踩坑”。
- 常见踩坑：
  - 部署类脚本可能涉及生产写操作，不能当只读巡检脚本随意执行。
  - Lexar/DATA1 写死路径只能作为历史来源提示，不能写成真源。

### 3. `脚本/jingrui_deploy/README.md`（建议新增，待核实脚本用途后处理）

- 用途：日报生产部署、鉴权/Token/Session 热修脚本说明。
- 当前核对：当前分支已有 `脚本/jingrui_deploy/` 多个脚本，但最近 7 天未见该目录在当前分支发生变更。
- 建议：下一次如果部署脚本有新提交，优先补 README，写清备份、授权、smoke、浏览器实测四步。
- 常见踩坑：
  - URL `?token=` 已废弃；Token 阶段文档应写清 exchange 到 `jr_session` 的迁移链。
  - `smoke_test_bearer.sh` 与生产数据写入风险需逐项核实，不能默认当日常只读巡检。

### 4. `Obsidian知识库/鲸锐体育/日报系统/日报系统真源对抗式审查.md`（待合入/待核实）

- 用途：记录日报系统真源治理与多轮复审结果。
- 当前核对：该文件未出现在当前分支 `git ls-files` 的日报系统 OB 清单中。
- 建议：如后续合入，需对照 `cursor-business-context.md` 再接入日报系统索引。
- 常见踩坑：
  - 不编造 API、凭证或生产路径；未知项写“待核实”。
  - `roster.json`、`targets.yaml` 是否仍参与运行需以生产实查为准，不能从旧文档推断。

### 5. `agent_memory/progress.md`

- 用途：当前任务状态入口。
- 本次建议：补 2026-07-20 文档维护巡检段落，链接本文件并说明远端分支差异。
- 常见踩坑：不要把 `origin/cursor/ai-a2b2` 的 7/13 文件状态写成当前 `cursor/ai-f417` 已全部拥有。

## 本次未处理

- 未修改 `Obsidian知识库/.obsidian/workspace.json`。
- 未读取或写入大素材目录。
- 未执行生产 SSH、部署、重启或任何凭证相关操作。
- 未合并其他远端分支；相关路径均标注“待合入/待核实”。
