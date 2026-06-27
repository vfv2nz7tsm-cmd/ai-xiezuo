---
name: obsidian-note-packager
description: Create safe Obsidian-ready Markdown summaries, index suggestions, and knowledge-base entries without directly accessing the user's vault. Use when the user asks to 同步 Obsidian,生成 OB 摘要,知识库入口,索引建议,or convert a deliverable into a long-term note.
---

# Obsidian Note Packager

Use this skill to generate Obsidian-ready Markdown that the user can later import with Cursor/Codex. Do not try to access the user's local Obsidian vault from Claude desktop/Cowork.

## Vault Boundary

Known vault path for the user's local environment:

`/Users/sardguo/Desktop/AI工作台/Obsidian知识库/`

Claude desktop should not assume it can read or write this path unless the file is explicitly uploaded or exposed through an authorized tool.

## Required Note Fields

Every note must include:

- 一句话结论
- 来源文件/输入
- 成品路径
- 关键口径
- 验证方式
- 后续可复用方式

## Sensitive Data Rules

Do not include:

- Phone numbers
- Student lists
- Salary details
- API keys
- Tokens
- Webhooks
- Production credentials

Use masked or aggregated descriptions instead.

## Default Markdown Template

```md
---
title: 标题
date: YYYY-MM-DD
type: 业务记忆
source: 输入来源
status: 可复用
---

# 标题

## 一句话结论

...

## 来源

...

## 成品路径

...

## 关键口径

...

## 验证方式

...

## 后续可复用方式

...

## 建议索引

- [[鲸锐体育/业务记忆总索引]]
- 具体分类索引：...
```

## Index Suggestions

- Business operations: `鲸锐体育/业务记忆总索引.md`
- Daily report system: `鲸锐体育/日报系统/日报系统索引.md`
- Salary/performance: `鲸锐体育/薪酬绩效/`
- Marketing/campaigns: `鲸锐体育/营销素材/` or relevant campaign index
- AI collaboration: `AI协作/工作日志与提示词/AI协作索引.md`

If uncertain, suggest candidate index paths instead of claiming the note has been synced.

