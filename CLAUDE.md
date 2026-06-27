# CLAUDE.md（薄壳）

> Claude Code 专用入口。规约主体在 [AGENTS.md](./AGENTS.md)。

@AGENTS.md

---

## Claude Code 专属补充

以下事项是 Claude Code 客户端独有，AGENTS.md 没覆盖：

### 工具优先级

- 读文件 → `Read`，不用 `cat`/`head`/`tail`
- 编辑文件 → `Edit` / `Write`，不用 `sed`/`awk`/`echo >`
- 搜文件 → `Glob` / `Grep`，不用 `find`/`grep` 走 Bash
- 仅 shell 必需才用 `Bash`

### 子代理使用

- 跨 3 个以上文件的开放性查询 → `Agent` + `Explore`
- 主上下文里只跑 1-2 次目标明确的搜索就直接 Read

### TodoWrite 使用

- ≥3 步的任务必须开 TodoWrite
- 完成一项就立即 mark completed，不批量

### Git 行为

- 不主动 commit / push，用户明确要求才动手
- 不主动建分支、不强推

### .pen 必须走 pencil MCP

- 不允许 `Read` / `Grep` `.pen` 文件，会失败
- 全套 pencil 工具：`get_editor_state` / `batch_get` / `batch_design` / `export_nodes` 等

### 记忆系统

- 自动 memory 在 `~/.claude/projects/-Users-sardguo-Desktop-AI---/memory/`
- MEMORY.md 是索引（≤200 行），具体内容拆到独立 .md
- work_log.md 每次实质工作完结主动追加，不等用户问
- 当前唯一工作目录是 `/Users/sardguo/Desktop/AI工作台/`；不要再把 `/Volumes/Lexar2T/AI协作/` 当真源
