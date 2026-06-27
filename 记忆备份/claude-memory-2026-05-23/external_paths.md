---
name: external-paths
description: 外部记忆/资源指针——codex 旧记忆位置、Lexar2T 业务源、相关 skill 路径
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3a4020f0-39d6-4896-8439-1d5e4f36a773
---

**跨工具规约（单一信息源）：** `/Volumes/Lexar2T/AI协作/AGENTS.md`（Codex / Claude Code / WorkBuddy 共读）

**Codex 那边的记忆主体（用户在 codex 插件里维护，初次见面时让我学过一遍）：**
- 索引 + 任务组：`/Users/sardguo/.codex/memories/MEMORY.md`
- 用户画像汇总：`/Users/sardguo/.codex/memories/memory_summary.md`
- 原始流水：`/Users/sardguo/.codex/memories/raw_memories.md`
- 用户偏好顶层声明：`/Users/sardguo/.codex/AGENTS.md`
- 各任务 rollout 摘要：`/Users/sardguo/.codex/memories/rollout_summaries/`

**业务数据真源（2026-05-23 整理后）：** `/Volumes/Lexar2T/鲸锐体育/`，其中：
- `数据/` — 业务报表、HR、合同、价格、绩效、赛事、小麦API导出、历史数据
- `营销/` — 私域、营销战役、活动方案、转介绍政策
- `文档/` — 会议、方案对比、分析报告、治理记录（含目录治理）
- `学习资料/` — 成交型内容营销 AI 实战班等培训材料
- `技术系统/` — 鲸锐体育日报系统技术文档（生产源在云端，本地只放说明）

**AI 协作工作区：** `/Volumes/Lexar2T/AI协作/`
- `暂存/` — 草稿和未归档交付物
- `脚本/` — image2_tool、make_id_scans、id_scan_correct 等一次性工具
- `Codex能力建设/` — 跨 AI 能力对比、模板、工具说明
- `记忆备份/` — Claude / Codex memory 备份点
- `Obsidian知识库/` — 业务长期记忆入口（摘要+索引，非原件保险柜）

**Obsidian 知识库（2026-06-04 整理规约，跨 Agent 必读）：**
- Vault：`/Volumes/Lexar2T/AI协作/Obsidian知识库/`
- 长期记忆真源：`/Volumes/Lexar2T/AI协作/记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`（Codex 镜像：`~/.codex/memories/obsidian_vault_rules.md`）
- OB 内规约：`Obsidian知识库/AI协作/工作日志与提示词/Obsidian知识库整理规约.md`
- **关键：** 图谱卡片显示**文件名**；文件名禁止 `-20260604` 等日期后缀；日期写 frontmatter `date:` 和索引表格

**Codex 端已装的相关 skill（参考用，Claude Code 这边不一定能直接调）：**
- `~/.codex/skills/jingrui-xiaomai-api-validation/` — Xiaomai API 验证版用法
- `~/.codex/skills/kdocs/` — 金山文档 skill（已通过 keychain 配 token）
- `~/.codex/skills/workbuddy-*` — 从 WorkBuddy 迁过来的能力包

**Xiaomai 验证过的客户端：** `/Users/sardguo/Documents/Codex/2026-05-12/new-chat/xiaomai-api/verified_xiaomai_client.py`

参见 [[business-systems]] [[deliverable-rules]] [[local-workspace-rules]]
