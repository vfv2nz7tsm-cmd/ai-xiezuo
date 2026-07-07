# work_log 索引（自动生成）

生成时间：2026-07-07 17:52:39

> 由 `bash 脚本/sync_agent_context.sh` 生成。详文仍在各 tool 自己的 work_log。

| 工具 | 路径 | 最后一条 |
|------|------|----------|
| Codex | `记忆备份/codex-memory-2026-05-23/work_log.md` | 2026-07-07 · 提佣预填双计修复 + quality_resolve 连接泄漏（生产） |
| Claude | `记忆备份/claude-memory-2026-05-23/work_log.md` | 2026-07-07 · 对抗式代码审查 + Cursor 修复审计复核 |
| Cursor | `记忆备份/cursor-memory-2026-07-03/work_log.md` | 2026-07-05 · 修复企微扫码登录 invalid state（管恩惠/总控台） |

## 生产审计链

末条部署见 `agent_memory/production_deployments.md`（人工 append，脚本不解析）。

## 新鲜度检查

| 文件 | 距今（天） | 阈值 | 状态 |
|------|------------|------|------|
| `agent_memory/progress.md` | 0 | ≤3 | OK |
| `agent_memory/SYNC.md` | 0 | ≤7 | OK |
| `agent_memory/context.md` | 0 | ≤14 | OK |
| `02-AI上下文包/cursor-business-context.md` | 0 | ≤14 | OK |
| git 未提交项 | 15 | ≤50 | OK |
