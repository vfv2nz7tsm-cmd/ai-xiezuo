# 每周文档维护巡检记录（2026-07-13）

## 本次范围

- 触发：Cursor Automation 每周文档维护（cron：2026-07-13）。
- 只看最近 7 天 git 变更：`git -c core.quotePath=false log --all --since='7 days ago' --name-status`。
- 优先范围：`脚本/`、`02-AI上下文包/`、`agent_memory/progress.md`、技术/日报相关 Obsidian 笔记。
- 业务口径校准源：`02-AI上下文包/cursor-business-context.md`。

## 业务口径校准

- 校区：10 校区，银川 8 个（一中、二中、十二小、阅海、中海环宇、实验二小、极速游隼、湖畔）+ 吴忠 2 个（万达、金塔）。
- 鉴权：`jr_session` Cookie / 企微 session；URL `?token=` 已废弃。
- 数据真源：日报系统是经营真值；小麦 API 只读同步与核对，不能替代日级经营口径。
- 生产真源：`81.70.174.77:/opt/jingrui-daily-v2`，端口 `8898`，服务 `daily-report.service`。
- 桌面真源：`~/Desktop/AI工作台/` 与 `~/Desktop/鲸锐工作台/`；Lexar 路径仅作历史来源或可选备份。

## 最近 7 天确认过的变更主题

| 日期 | commit / 分支 | 主题 | 本次处理 |
|---|---|---|---|
| 2026-07-10 | `681f44f` / `origin/cursor/jun28-30-obsidian-memory-remote-worker` | 日报系统真源治理上线 + Codex 四次复审签署 | 记录为近期技术文档来源；当前目标分支未合入，路径待核实 |
| 2026-07-07 | `2f5d15a` | 扩展脚本库与质量门禁工具 | 读取脚本 README 原文；将待合入脚本目录列入建议更新 |
| 2026-07-07 | `9a41e55` | Obsidian 索引与 AI 上下文包 7 月同步 | 发现 `日报系统索引.md` 员工入口仍写 token 兼容，已修正 |
| 2026-07-07 | `47b4e59` / `80c6162` / `d770a89` | 日报系统对抗式代码审查与审计闭环 | 纳入日报系统真源治理背景，避免继续引用旧文件 fallback |

> 注意：当前开发分支 `cursor/ai-a2b2` 的 HEAD 仍是 2026-06-27 基线；多项 7 月 7 日/10 日文件来自其他远端分支。本记录只作为文档维护清单，不把未合入当前分支的目录写成当前可执行事实。

## 已直接更新

### `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`

- 用途：日报系统常用入口索引。
- 本次改动：员工填报入口从“兼容期可用带 token 二维码”改为“需 `jr_session` Cookie / 企微 session；URL `?token=` 已废弃”。
- 操作步骤：查看入口表 → 对照 `cursor-business-context.md` 鉴权口径 → 替换过时说明。
- 常见踩坑：不要再生成或传播 `?token=` 链接；旧 `principal_feishu` 自动跳转不等于 token 继续可用。

## 建议更新的文件列表

### 1. `脚本/README.md`（待合入后更新）

- 用途：脚本库总入口。
- 近期变更来源：`2f5d15a:脚本/README.md`。
- 建议补齐：
  - `jingrui_daily/`：本地日报工具，生成缺 `lesson_sessions` 催办包。
  - `jingrui_deploy/`：日报生产部署、鉴权/Token/Session 热修复说明。
  - `quality_gates/`：Cursor 冲刺本地质量门禁。
  - `marketing/`、`fixtures/`、`日报归档/` 等新目录入口。
- 常见踩坑：
  - 当前目标分支尚无这些目录时不要直接写“已可运行”；标注“待合入/待核实”。
  - `fix_report_goal_widget.js`、部署类脚本可能写生产，不能当本地只读工具执行。
  - Lexar/DATA1 写死路径只作历史说明，不作为真源。

### 2. `脚本/jingrui_daily/README.md`（当前分支待合入）

- 用途：说明本地日报工具，尤其是缺 `lesson_sessions` 催办包。
- 路径：`~/Desktop/AI工作台/脚本/jingrui_daily/`（当前目标分支待核实）。
- 操作步骤：
  1. 生产只读导出缺明细 CSV（需显式授权才可 SSH）。
  2. 回传到 `~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv`。
  3. 本地运行 `python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py`。
  4. 浏览器查看 `暂存/日报课节明细催办包_YYYYMMDD/report.html`，人工核对后再发企微话术。
- 常见踩坑：
  - sample 只有 7 条，不能当真实 6 月催办名单。
  - CSV 含教练姓名，不进 git、不写入 OB 正文。
  - 脚本不代填、不关闭异常、不自动发送企微。

### 3. `脚本/jingrui_deploy/README.md`（当前分支待合入）

- 用途：日报生产部署/热修脚本说明。
- 路径：`~/Desktop/AI工作台/脚本/jingrui_deploy/`（当前目标分支待核实）。
- 操作步骤：
  1. 生产写操作前先确认授权。
  2. 改前备份目标文件。
  3. 部署后执行 `bash tools/smoke_test.sh`。
  4. 浏览器实测主路径，不只看 HTTP 200。
- 常见踩坑：
  - `Token` 阶段说明必须写清：移除 URL `?token=` 兼容，保留 exchange 到 `jr_session` 的迁移链。
  - `smoke_test_bearer.sh` 可能写 `data_quality_issues`；日常巡检优先 `smoke_readonly.sh`。
  - 不要把本地镜像或暂存代码当生产真源。

### 4. `脚本/quality_gates/README.md`（当前分支待合入）

- 用途：本地只读质量门禁。
- 路径：`~/Desktop/AI工作台/脚本/quality_gates/`（当前目标分支待核实）。
- 操作步骤：
  1. 在 AI 工作台根目录执行 `bash 脚本/quality_gates/run_all_local_checks.sh`。
  2. 查看 `暂存/Cursor质量门禁_YYYYMMDD/report.html` 与 `quality_summary.md`。
  3. 将敏感扫描/HTML 检查问题转成人工修复清单。
- 常见踩坑：
  - 门禁只读，不自动改业务文档、不删除旧 sample。
  - 敏感扫描发现完整手机号、薪酬 JSON、webhook URL 时只记录问题，不把明细贴进聊天或 OB。

### 5. `Obsidian知识库/鲸锐体育/日报系统/日报系统真源对抗式审查.md`（当前分支待合入）

- 用途：记录日报系统真源治理与多轮复审结果。
- 近期关键口径：
  - 人员、校区、通用别名：`data/reports.sqlite3`。
  - 目标、目标锁、目标审计：`jingrui.db`。
  - 凭证：`secure/` 600 权限或 systemd `EnvironmentFile`。
  - `roster.json`、`targets.yaml` 只作迁移/归档，不作运行时 fallback。
- 常见踩坑：
  - 新增人员、校区、目标或集成映射时，先确认是否引入第二真源。
  - 审查结论来自 2026-07-10 远端分支；当前目标分支未合入前标“待核实”。

### 6. `agent_memory/progress.md`

- 用途：当前任务状态入口。
- 建议：在 2026-06-27 基线后补一节“2026-07 文档维护巡检”，链接本文件，说明当前目标分支与 7 月远端分支存在差异。
- 常见踩坑：不要把其他分支未合入的脚本状态写成当前已交付。

## 本次未处理

- 未修改 `Obsidian知识库/.obsidian/workspace.json`。
- 未读取或写入大素材目录。
- 未执行生产 SSH、部署、重启或任何凭证相关操作。
- 未合并其他远端分支；相关路径均标注待合入/待核实。
