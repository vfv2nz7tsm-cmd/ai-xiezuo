---
name: obsidian-vault-rules
description: 鲸锐 Obsidian 知识库命名、索引、同步规约——跨 Codex / Claude Code / Cursor 必读
metadata:
  node_type: memory
  type: reference
  updated: 2026-06-04
---

# Obsidian 知识库规约（跨 AI 长期记忆）

> **用户要求（2026-06-04）：** OB 整理规则必须写入长期记忆，否则其他 Agent 找不到。  
> **真源副本：** 本文件 + Obsidian 内 [[Obsidian知识库整理规约]]（内容同步，冲突以本文件 + OB 规约为准）。

## 库位置与读序

| 项 | 路径 |
|---|---|
| Vault 根 | `~/Desktop/AI工作台/Obsidian知识库/` |
| 首页 | `Obsidian知识库/首页.md` |
| 业务总索引 | `Obsidian知识库/鲸锐体育/业务记忆总索引.md` |
| 日报索引 | `Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md` |
| AI 协作索引 | `Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md` |
| 整理规约（OB 内） | `Obsidian知识库/AI协作/工作日志与提示词/Obsidian知识库整理规约.md` |

处理鲸锐业务任务前：**首页 → 业务记忆总索引 → 对应分区索引**。

## 卡片显示根因（重要）

Obsidian **图谱 / Canvas 卡片默认显示文件名**，不读 frontmatter 的 `title`。

因此：
- ❌ `考勤系统基础数据模板-2026-06上线.md` → 卡片整段带日期，很乱
- ✅ `考勤系统基础数据模板.md` + frontmatter `date: 2026-06-01`

**2026-06-04 已批量重命名 23 篇**带 `-20260604` / `-2026-06上线` 等后缀的笔记为语义文件名；日期保留在 `date:` 和索引表格。

## 命名与 frontmatter（新增/改笔记必遵守）

```yaml
---
title: 考勤系统基础数据模板   # 与 H1 一致，不含日期
date: 2026-06-01              # 留档日期，仅此处 + 索引表
type: changelog | policy | index | guide | dashboard | note
tags:
  - 日报系统                  # 分区名
---
```

| 规则 | 说明 |
|------|------|
| **文件名** | 纯主题名，**禁止** `-20260604`、`-2026-06上线` 等后缀 |
| **H1** | 与 `title` 相同，不写 `· 日期` |
| **索引链接** | 别名不写日期；日期放表格「日期」列 |
| **稳定 vs 留档** | 常看文档一张表；一次性变更「变更留档」表按日期倒序 |

## 索引结构（2026-06-04 整理后）

- `首页.md` — 分区入口表，不堆长列表
- `业务记忆总索引.md` — 分区 + 近期留档 + 已确认导入
- `日报系统索引.md` — 稳定文档 + 变更留档 + 日常 URL
- `技术系统索引.md` — 技术侧留档（新增）
- `经营规则索引.md` — 规则卡片三列：规则 | 状态 | 笔记

## 同步纪律（与 AGENTS.md §5.3 一致）

- 实质工作结束：**主动**写 OB 摘要（结论、成品路径、口径、验证、回滚），挂到对应索引表
- 完整 HTML/大文件只记路径，正文在 `~/Desktop/鲸锐工作台/` 或 `~/Desktop/AI工作台/暂存/`
- **不写**手机号、工资、密钥、token、webhook、生产凭证

## 其他 Agent 怎么找

| Agent | 读取路径 |
|-------|----------|
| Cursor | `AI协作/agent_memory/context.md` §Obsidian |
| Claude Code | `记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`（本文件） |
| Codex | `~/.codex/memories/obsidian_vault_rules.md`（镜像）+ `记忆备份/codex-memory-2026-05-23/obsidian_vault_rules.md` |
| 任意 | `AGENTS.md` §5.3 指向本规约 |

## 历史文件名 → 现行文件名（2026-06-04 重命名表）

供修复旧 wikilink / work_log 引用：

| 旧文件名 | 新文件名 |
|----------|----------|
| `考勤系统基础数据模板-2026-06上线` | `考勤系统基础数据模板` |
| `日报紧急修复与企微推送-20260604` | `日报紧急修复与企微推送` |
| `日报系统维护记录-20260602` | `日报系统维护记录` |
| `Agent技能总索引-20260602` | `Agent技能总索引` |
| `本周待办看板-20260604` | `本周待办看板` |
| … | 共 23 篇，模式：去掉 `-YYYYMMDD` / `-2026-06上线` 后缀 |

完整列表见 `work_log.md` 2026-06-04「Obsidian 卡片仍显示日期后缀」条目。
