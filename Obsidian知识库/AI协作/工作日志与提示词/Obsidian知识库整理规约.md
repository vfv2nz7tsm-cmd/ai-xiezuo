---
title: Obsidian 知识库整理规约
type: guide
tags:
  - AI协作
date: 2026-06-04
---

# Obsidian 知识库整理规约

> **跨 Agent 长期记忆真源：** `~/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`  
> Codex 镜像：`~/.codex/memories/obsidian_vault_rules.md` · 规约也写入 `AGENTS.md` §5.3

## 卡片怎么显示

| 字段 | 用途 | 示例 |
|------|------|------|
| `title`（frontmatter） | **图谱 / 卡片标题**，干净可读 | `日报紧急修复与企微推送` |
| `date` | 留档日期，**不放标题里** | `2026-06-04` |
| `type` | 分类 | `changelog` / `policy` / `index` / `guide` |
| `tags` | 分区标签 | `日报系统` |

## 文件名 vs 标题

- **文件名 = 卡片上显示的文字**（图谱/Canvas 默认读文件名，不读 `title`）。因此文件名**不要**带 `-20260604`、`-2026-06上线` 等后缀。
- **日期**只写在 frontmatter 的 `date:` 和索引表格的「日期」列。
- **H1** 与 `title` 保持一致，也不写日期。

## 索引结构

- 稳定文档 → 「常看 / 已入库」表
- 一次性变更 → 「变更留档」表（按日期倒序）
- 规则卡片 → 「规则 | 状态 | 笔记」三列

## 新增笔记时

1. 写 frontmatter（至少 `title` + `type`）
2. H1 = `title`
3. 挂到对应**索引页**表格，不堆在首页
4. 完整 HTML/大文件只记路径
