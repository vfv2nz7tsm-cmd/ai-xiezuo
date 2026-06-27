# AI 记忆连续性自检

用于确认桌面 AI 工作台没有因为路径迁移、外置硬盘未挂载或 Agent 项目分桶变化而断上下文。

## 先读入口

新开 Claude Code / Codex / Cursor 对话时，优先读：

1. `/Users/sardguo/Desktop/AI工作台/CLAUDE.md`
2. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/claude_project_MEMORY.md`
3. `/Users/sardguo/Desktop/AI工作台/AGENTS.md`
4. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/cursor-business-context.md`
5. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_context.md`
6. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_progress.md`
7. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_bugs.md`

## 必须成立

- 当前真源是桌面 AI 工作台根目录 `/Users/sardguo/Desktop/AI工作台/AGENTS.md` 与 `agent_memory/{context,progress,bugs}.md`。
- `02-AI上下文包/` 只保留必要上下文包，不再保留 `AGENTS.md` 旧快照。
- Lexar2T 只作为历史来源或可选备份，除用户明确要求，不再作为规则真源。

## Claude Code 项目记忆修复

如果 Claude Code 说没有日报系统记忆，让它执行：

```sh
mkdir -p /Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory
cp /Users/sardguo/Desktop/AI工作台/02-AI上下文包/claude_project_MEMORY.md /Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md
cat /Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md
```

## 快速判断

如果 Agent 能回答以下问题，说明记忆连续：

- 鲸锐日报系统生产源在哪里？
- `daily-report.service` 和端口是多少？
- 新 API 为什么不能直接改 `app.py`？
- 当前 work_log 写到哪里？
- 为什么不再读取 `02-AI上下文包/AGENTS.md` 旧快照？
