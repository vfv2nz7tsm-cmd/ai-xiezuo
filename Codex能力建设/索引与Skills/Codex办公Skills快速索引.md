---
title: Codex 办公 Skills 快速索引
type: note
tags:
  - Codex能力建设
  - skills
  - 办公自动化
date: 2026-06-05
---

# Codex 办公 Skills 快速索引

## 一句话结论

本机 Codex 已补齐常见办公任务所需 skills：文档、表格、PPT、PDF、会议、邮件、报告、数据分析、Notebook、音频转写/语音、网页交互、在线文档和知识库协作。

## 核心办公能力

| 场景 | 优先 skill | 用途 |
|---|---|---|
| Word / DOCX | `documents` | 创建、编辑、审阅、渲染验证 Word 文档 |
| 表格 / Excel / Sheets | `spreadsheets`、`data-analysis`、`excel-analysis`、`excel-automation`、`spreadsheet-formula-helper` | 表格创建、分析、透视、公式、图表 |
| PPT / Deck | `presentations`、`frontend-slides`、`guizang-ppt-skill`、`paperjsx` | PPTX、网页 PPT、汇报 deck、报告转演示 |
| PDF | `pdf` | 阅读、检查、生成或验证 PDF |
| 报告 / 内容写作 | `content-research-writer`、`internal-comms`、`email-draft-polish`、`support-ticket-triage` | 报告、邮件、内部沟通、客服回复 |
| 会议 | `meeting-notes-and-actions`、`meeting-insights-analyzer`、`transcribe`、`speech` | 会议纪要、行动项、录音转写、语音处理 |
| 数据分析 / Notebook | `jupyter-notebook`、`workbuddy-data-analyst`、`workbuddy-local-data-ai`、`exploratory-data-analysis` | Notebook、私有文件分析、科学/业务数据探索 |
| 在线文档 / 知识库 | `kdocs`、`obsidian-cli`、`notion-*` | 金山文档、Obsidian、Notion 资料整理 |
| 浏览器 / 网页操作 | `playwright`、`playwright-interactive`、`webapp-testing`、`screenshot` | 网页表单、后台检查、本地应用测试、截图 |
| 项目协同 | `linear`、`issue-triage`、`gh-fix-ci`、`gh-address-comments` | Linear/Jira/GitHub 任务与 CI 协同 |
| OpenAI / API 文档 | `openai-docs`、`openai-developers:*` | 查询 OpenAI 官方文档、API/Agents/Apps 开发 |

## 2026-06-05 新增安装

- `openai-docs`
- `jupyter-notebook`
- `transcribe`
- `speech`
- `playwright-interactive`
- `linear`

## 已验证

- 上述新增 skills 的 `SKILL.md` 均已落地到 `~/.codex/skills/`。
- 使用 skill-installer 重新拉 curated 清单，确认新增 6 项均为 `installed: true`。

## 注意事项

- 新安装 skills 需要重启 Codex 后才会完整进入当前会话的技能列表。
- skills 是任务指令与能力路由，不等于所有系统依赖都已安装。遇到 LibreOffice、ffmpeg、浏览器、Python 包等运行依赖缺失时，应优先安装/定位已有环境，而不是绕过。
- 对 Lexar2T/鲸锐体育交付物，仍须遵守 `/Users/sardguo/Desktop/AI工作台/AGENTS.md` 的路径、work_log 和 Obsidian 同步规则。
