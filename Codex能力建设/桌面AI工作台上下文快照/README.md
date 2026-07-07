# 同步说明

本目录是本机 AI 工作台。外置硬盘 Lexar2T 是真源。

## 同步规则

- 规约和上下文从 Lexar2T 复制到本机，作为快照。
- 本机产生的定稿必须归回 Lexar2T。
- 大素材、历史资料、生产源码、敏感明细不进入本机工作台。

## 记忆连续性硬规则

桌面工作台的目的不是替代 Lexar2T，而是保证出差、没挂盘、新开 Agent 项目时不断上下文。

- **`agent_memory/{context,progress,bugs}.md` 必须与 Lexar 真源字节级一致。** 挂盘后运行镜像脚本；未挂盘时只改桌面副本，挂盘后脚本会把较新版本提升到 Lexar 再镜像回桌面。
- `02-AI上下文包/` 根层必须保存本机实体快照文件，不能只放指向 Lexar2T 的符号链接。
- `_离线快照/` 是快照备份；根层文件是 Agent 默认入口。
- `CLAUDE.md` 必须指向根层实体文件，不能只指向 `/Volumes/Lexar2T/...`。
- Claude Code 按项目路径分桶保存 memory；换到 `/Users/sardguo/Desktop/AI工作台` 后，要写入当前项目桶：
  `/Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md`
- 若 Claude Code 当前项目 memory 为空，先用：
  `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/claude_project_MEMORY.md`
  作为恢复源。

## Lexar2T 未挂载时的离线队列

如果出差或临时没有挂载外置硬盘，AI 仍然可以继续工作，但所有应写入 Lexar2T 的内容先进入本机离线队列或本机记忆文件：

```text
/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/
├── work_logs/       离线期间应追加到 Codex work_log 的记录
├── obsidian_notes/  离线期间应同步到 Obsidian 的摘要入口
├── deliverables/    离线期间产生、待归位到 Lexar2T 的交付物
├── memory_snapshots/ 额外记忆快照，可选
└── manifests/       每次同步产生的记录
```

### 写入规则

- 当前任务状态：持续写 `agent_memory/context.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`，这三份是本机离线工作记忆。
- 上下文入口：持续维护 `02-AI上下文包/` 根层实体快照，尤其是 `claude_project_MEMORY.md`。
- 工作日志：写到 `agent_memory/lexar_offline_queue/work_logs/`，每个文件仍包含日期、做了什么、改了哪些文件/路径、验证方式、可回滚锚点。
- Obsidian 摘要：写到 `agent_memory/lexar_offline_queue/obsidian_notes/`，只写脱敏摘要和路径，不写敏感明细。
- 交付物：写到 `agent_memory/lexar_offline_queue/deliverables/`，挂盘后先同步到 Lexar2T 暂存区，再按业务类别归位。
- 敏感信息：密钥、token、webhook、生产凭证、手机号、薪资、学员名单等不得写入离线队列。

### 挂盘后同步

重新挂载 Lexar2T 后，在本机工作区运行：

```sh
/Users/sardguo/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh
```

或兼容旧入口：

```sh
/Users/sardguo/Desktop/AI工作台/脚本/sync_lexar_offline_queue.sh
```

脚本会：

- 检查 `/Volumes/Lexar2T/AI协作` 是否存在，不存在则停止。
- 把 `work_logs/` 中的记录追加到 `/Users/sardguo/Desktop/AI工作台/记忆备份/codex-memory-2026-05-23/work_log.md`。
- **智能合并** `agent_memory` 三件套：若桌面较新则提升到 Lexar，否则 Lexar 覆盖桌面；最终 **字节级一致**。
- 镜像到桌面 `agent_memory/`、`02-AI上下文包/` 根层和 `_离线快照/`。
- 把当前记忆备份到 `/Users/sardguo/Desktop/AI工作台/记忆备份/desktop-ai-workspace-offline-sync/<时间戳>/`。
- 把规约与上下文快照同步到 `/Users/sardguo/Desktop/AI工作台/Codex能力建设/桌面AI工作台上下文快照/`。
- 把 `obsidian_notes/` 同步到 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/AI协作/工作日志与提示词/离线同步待整理/`。
- 把 `deliverables/` 同步到 `/Users/sardguo/Desktop/AI工作台/暂存/离线同步待归位/<时间戳>/`。
- 刷新 Claude Code 桌面项目桶 `MEMORY.md`。
- 在 `manifests/` 生成本次同步记录。

脚本默认不删除本机离线队列，避免误删。确认归位完成后，可由用户明确要求再清理。

**纪律：** 挂盘期间优先直接改 Lexar 真源，改完可立即跑镜像脚本推送到桌面，避免两边再次分叉。

### 验收标准

挂盘同步后，至少检查：

- `manifests/synced_<时间戳>.txt` 是否生成。
- Codex work_log 是否追加了离线日志。
- `/Users/sardguo/Desktop/AI工作台/记忆备份/desktop-ai-workspace-offline-sync/<时间戳>/` 是否有本机记忆备份。
- `/Users/sardguo/Desktop/AI工作台/Codex能力建设/桌面AI工作台上下文快照/` 是否有最新上下文快照。
- Lexar `agent_memory/` 与桌面 `agent_memory/` 三件套 md5 一致。

## 首批迁移时间

2026-06-05。
