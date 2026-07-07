# AI 工作台软件技能与环境补齐

## 一句话结论

已按鲸锐当前工作内容一次性补齐本机 AI 工作台的软件技能映射、文档/PDF/视频/数据处理环境、Python 专用环境和常用启动入口。

## 来源文件 / 输入

- 用户要求：按照当前工作内容，把所需软件技能、skills 和环境一次性补齐。
- 本机工作台：`/Users/sardguo/Desktop/AI工作台`
- 规约与记忆：`agent_memory/context.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`

## 成品路径

- Markdown 清单：`/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/AI工作台环境清单_20260609.md`
- HTML 成品：`/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/AI工作台环境清单_20260609.html`
- Lexar 归档：`~/Desktop/AI工作台/Codex能力建设/索引与Skills/AI工作台环境清单_20260609.html`
- Python 环境：`/Users/sardguo/Desktop/AI工作台/.venv`
- Cursor CLI 包装入口：`/Users/sardguo/Desktop/AI工作台/bin/cursor`
- Cursor 全局命令：`/Users/sardguo/.npm-global/bin/cursor`
- Cursor skills 映射：`/Users/sardguo/.cursor/skills -> /Users/sardguo/.codex/skills`
- 双击启动入口：`/Users/sardguo/Desktop/AI工作台/*.command`

## 关键口径

- 已有 skills 足够覆盖鲸锐日报、小麦 API、Obsidian、表格、文档、PDF、PPT、HTML 演示、视频、营销、商业诊断等工作。
- 本次重点补的是底层可运行环境：`pandoc`、`poppler`、`qpdf`、`graphviz`、Python 办公数据包、Claude Code CLI 升级、`ffmpeg` 修复。
- 2026-06-09 追加安装用户点名的 7 个 skills 来源：`agentreach`、`khazix-skills`、`opencli`、`notelm`、`humanizer`、`dbs`、`baoyu`；其中 `dbs` 已存在，其他来源共新增 52 个标准 skill，请求范围合计 53 个标准 skill 均验证 `SKILL.md` 落位。
- `notelm` 的 `board-engine` 不是标准 skill，无 `SKILL.md`；已补 `SETUP.md` 与 `REFERENCE.md` 支持文档到 `/Users/sardguo/.codex/skills/board-engine/`。
- Cursor 原 `~/.cursor/skills` 是旧独立目录，只能看到 13 个旧 skills；已备份到 `/Users/sardguo/.cursor/skills.backup.20260609_173621`，并改为符号链接到 `/Users/sardguo/.codex/skills`，让 Cursor 与 Codex 共用 134 个标准 skills。
- 生产日报系统仍只认云端 `/opt/jingrui-daily-v2`，本机只做工作台环境，不变更生产。

## 验证方式

- `claude --version` 输出 `2.1.169 (Claude Code)`。
- `npx playwright --version` 输出 `Version 1.60.0`。
- `pandoc`、`pdftoppm`、`qpdf`、`dot`、`ffmpeg`、`magick`、`tesseract` 均可运行。
- Python `.venv` 中 `pandas/openpyxl/python-docx/python-pptx/pdfplumber/pypdf/requests/plotly` 等核心包 import 通过。
- 用户点名的 7 个 skills 来源校验：`agentreach 7/7`、`khazix-skills 5/5`、`opencli 6/6`、`notelm 12/12`、`humanizer 1/1`、`dbs 1/1`、`baoyu 21/21`；本机当前标准 `SKILL.md` 总数为 134。
- Cursor 环境校验：`~/.cursor/skills` 是 symlink，目标为 `/Users/sardguo/.codex/skills`；抽样验证 `aihot`、`qiaomu-opencli-browser`、`batch-fix`、`humanizer`、`dbs`、`baoyu-xhs-images`、`cadence-planner`、`khazix-writer`、`parallel-research`、`baoyu-slide-deck` 均可在 Cursor 路径下读到 `SKILL.md`。

## 后续可复用方式

- 做表格、PDF、报告、PPT、素材处理时优先使用 `/Users/sardguo/Desktop/AI工作台/.venv`。
- 打开工作流时优先双击 `一键启动AI工作台.command`。
- 后续本机补 Homebrew 包时优先使用 `HOMEBREW_NO_AUTO_UPDATE=1 brew install ...`，避免自动更新卡在镜像。
