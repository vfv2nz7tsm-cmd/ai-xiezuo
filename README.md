# AI 协作工作区

桌面 `/Users/sardguo/Desktop/AI工作台/` 是当前唯一指定 AI 共用工作区。Codex / Claude Code / Cursor 等 AI 客户端协作时统一读这里。

> 2026-06-16 起，用户换新电脑，本机 1T 硬盘容量足够；外置硬盘 `/Users/sardguo/Desktop/AI工作台/` 已合并进本目录，只作为历史来源或可选备份，不再是真源。

## 入口

- **跨工具规约（必读）：** [AGENTS.md](./AGENTS.md) — 单一信息源
- **Claude Code 入口：** [CLAUDE.md](./CLAUDE.md) — 薄壳 `@AGENTS.md`
- **Codex 入口：** Codex 有自己的 `~/.codex/AGENTS.md`，那边引用本文件路径即可

## 目录

| 子目录 | 用途 |
|---|---|
| `暂存/` | 草稿、未归档交付物、临时产物。定稿后归位到 `鲸锐体育/<桶>/` |
| `脚本/` | 一次性小工具（image2_tool、id_scan、make_id_scans 等） |
| `Codex能力建设/` | 跨 AI 能力对比、模板、工具说明；技能全表见 `索引与Skills/Agent技能总索引_20260602.html` |
| `Obsidian知识库/` | 业务长期记忆入口（摘要+索引）；命名规约见 `记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md` |
| `记忆备份/` | Claude / Codex memory 定期备份点；含 `obsidian_vault_rules.md` 跨 Agent 可读 |

## 业务交付去哪

业务相关产物按内容分桶到桌面 **鲸锐工作台**：

- 数据 / 报表 / HR / 合同 → `~/Desktop/鲸锐工作台/数据/`
- 营销 / 私域 / 战役方案 → `~/Desktop/鲸锐工作台/营销/`
- 会议 / 复盘 / 分析报告 → `~/Desktop/鲸锐工作台/文档/`
- 课程笔记 / 培训资料 → `~/Desktop/鲸锐工作台/学习资料/`
- 系统/技术文档 → `~/Desktop/鲸锐工作台/技术系统/`

详见 [AGENTS.md](./AGENTS.md) §1。

## 编号快捷目录

| 目录 | 用途 |
|------|------|
| `00-每日入口/` | 路径索引、使用说明、整理记录 |
| `01-当前项目/` | 进行中专项 |
| `02-AI上下文包/` | AI 上下文快照 |
| `03-常用模板/` | 模板与提示词 |
| `04-临时输出/` | 临时产物（已完成项在 `归档/`） |
| `config/` | Claude Desktop 等本地配置 |
| `脚本/jingrui_deploy/` | 日报生产部署脚本 |

## 历史

- 2026-05-23 — 大整理：废弃 `vs code/` 和 `workbuddy/` 两个 AI 私有顶层目录，业务搬到 `鲸锐体育/`，AI 资产合并到本目录
- 2026-06-16 — 换新电脑后，将 `/Users/sardguo/Desktop/AI工作台/` 合并到 `/Users/sardguo/Desktop/AI工作台/`；桌面 AI 工作台成为唯一指定目录
