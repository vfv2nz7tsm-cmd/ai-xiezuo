## 2026-06-05 - 修复 Claude Code 桌面工作台项目记忆入口

- 日期：2026-06-05 18:52:00 CST
- 做了什么：排查 Claude Code 在 `/Users/sardguo/Desktop/AI工作台` 项目中读不到日报系统记忆的问题。确认原因不是桌面工作台让 AI 记忆消失，而是 Claude Code 按项目路径分桶，当前项目桶 `/Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/` 之前没有 `memory/MEMORY.md`；同时 `02-AI上下文包/` 根层入口原来是指向 Lexar2T 的符号链接，未挂盘时会断。已把上下文入口改为本机实体快照，并生成待写入 Claude Code memory 的 `claude_project_MEMORY.md`。
- 改了哪些文件 / 路径：
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/AGENTS.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/USER.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/cursor-business-context.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_context.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_progress.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_bugs.md`
  - 新建 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/claude_project_MEMORY.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/agent_memory/progress.md`
- 验证方式：读取本机 `02-AI上下文包/_离线快照/AGENTS.md`、`cursor-business-context.md`、`agent_memory_context.md`、`agent_memory_progress.md`、`agent_memory_bugs.md`；确认 Claude Code 当前项目目录存在但此前无 `memory/` 输出；确认 `02-AI上下文包/` 根层入口已从 Lexar2T 符号链接替换成本机快照文件。
- 可回滚锚点：如需回滚，可重新把 `02-AI上下文包/*.md` 改回指向 Lexar2T 的符号链接；不建议回滚，因为未挂盘时会再次断链。
- 待完成：需要用户授权后，把 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/claude_project_MEMORY.md` 写入 `/Users/sardguo/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md`。
