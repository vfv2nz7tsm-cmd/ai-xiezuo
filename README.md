# AI 协作工作区

外置硬盘 `Lexar2T` 上的 AI 共用工作区。Codex / Claude Code / WorkBuddy / Chatbox 等 AI 客户端协作时统一读这里。

## 入口

- **跨工具规约（必读）：** [AGENTS.md](./AGENTS.md) — 单一信息源
- **Claude Code 入口：** [CLAUDE.md](./CLAUDE.md) — 薄壳 `@AGENTS.md`
- **Codex 入口：** Codex 有自己的 `~/.codex/AGENTS.md`，那边引用本文件路径即可

## 目录

| 子目录 | 用途 |
|---|---|
| `暂存/` | 草稿、未归档交付物、临时产物。定稿后归位到 `鲸锐体育/<桶>/` |
| `脚本/` | 一次性小工具（image2_tool、id_scan、make_id_scans 等） |
| `Codex能力建设/` | 跨 AI 能力对比、模板、工具说明；技能全表见 `Agent技能总索引_20260602.html` |
| `记忆备份/` | Claude / Codex memory 定期备份点 |

## 业务交付去哪

**不要**留在 AI 协作工作区。业务相关产物按内容分桶到 `/Volumes/Lexar2T/鲸锐体育/`：

- 数据 / 报表 / HR / 合同 → `鲸锐体育/数据/`
- 营销 / 私域 / 战役方案 → `鲸锐体育/营销/`
- 会议 / 复盘 / 分析报告 → `鲸锐体育/文档/`
- 课程笔记 / 培训资料 → `鲸锐体育/学习资料/`
- 系统/技术文档 → `鲸锐体育/技术系统/`

详见 [AGENTS.md](./AGENTS.md) §1。

## 历史

- 2026-05-23 — 大整理：废弃 `vs code/` 和 `workbuddy/` 两个 AI 私有顶层目录，业务搬到 `鲸锐体育/`，AI 资产合并到本目录
