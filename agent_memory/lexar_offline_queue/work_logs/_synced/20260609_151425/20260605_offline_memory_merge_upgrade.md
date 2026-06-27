## 2026-06-05 - 升级桌面 AI 工作台离线记忆合并机制

- 日期：2026-06-05 19:05:00 CST
- 做了什么：按用户要求，将“不挂 Lexar2T 时工作记忆必须保存，挂盘后合并更新”的机制从单纯离线队列升级为离线记忆合并机制。同步脚本现在不仅同步 work_log、Obsidian 摘要和交付物，还会备份本机 agent_memory、把本机 agent_memory 追加合并到 Lexar2T、同步桌面上下文包快照。
- 改了哪些文件 / 路径：
  - 更新 `/Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh`
  - 更新 `/Users/sardguo/Desktop/AI工作台/99-同步说明/README.md`
  - 更新 `/Users/sardguo/Desktop/AI工作台/agent_memory/progress.md`
  - 新增本离线 work_log：`/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/work_logs/20260605_offline_memory_merge_upgrade.md`
- 同步脚本新增目标：
  - `/Volumes/Lexar2T/AI协作/记忆备份/desktop-ai-workspace-offline-sync/<时间戳>/`
  - `/Volumes/Lexar2T/AI协作/agent_memory/{context,progress,bugs}.md`
  - `/Volumes/Lexar2T/AI协作/Codex能力建设/桌面AI工作台上下文快照/`
- 验证方式：执行 `bash -n /Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh` 返回 `syntax_ok`；人工检查脚本包含记忆快照备份、上下文快照同步、agent_memory 追加合并、work_log/OB/交付物同步和 manifest 记录。
- 可回滚锚点：如需回滚，可把 `/Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh` 恢复为只同步 `work_logs/obsidian_notes/deliverables/manifests` 的旧版本；不建议回滚，因为会重新出现离线工作记忆无法合并回 Lexar2T 的断层。
