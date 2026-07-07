---
title: Lexar 与桌面 AI 工作台记忆镜像同步
date: 2026-06-09
---
> **路径说明（2026-06-27）：** 本文档记录 Lexar/workbuddy 时代路径，作历史留档。 当前业务真源：`~/Desktop/鲸锐工作台/` · AI 真源：`~/Desktop/AI工作台/`。


## 一句话结论

Lexar `agent_memory` 三件套与桌面 `AI工作台` 已建立字节级镜像机制；挂盘后运行 `脚本/sync_ai_memory_mirror.sh` 即可双向对齐。

## 真源与镜像

| 角色 | 路径 |
|------|------|
| 当前真源 | `/Users/sardguo/Desktop/AI工作台/agent_memory/` |
| Lexar 可选镜像 | `/Users/sardguo/Desktop/AI工作台/agent_memory/`（挂盘时） |
| Agent 入口快照 | `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_*.md` |

## 同步命令

```sh
/Users/sardguo/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh
```

兼容旧入口：`~/Desktop/AI工作台/脚本/sync_lexar_offline_queue.sh`

## 行为

- 离线队列 work_log / Obsidian / 交付物归位 Lexar
- `agent_memory` 按 mtime 智能合并后 **镜像为同一内容**（非追加合并）
- 刷新 `02-AI上下文包/`、`_离线快照/`、Claude 桌面项目桶

## 验证

- manifest：`agent_memory/lexar_offline_queue/manifests/synced_20260609_151425.txt`
- 备份：`记忆备份/desktop-ai-workspace-offline-sync/20260609_151249/`
- work_log：`记忆备份/codex-memory-2026-05-23/work_log.md` 2026-06-09 记忆镜像条目

## 纪律

- 挂盘期间优先改 Lexar，改完跑镜像脚本推桌面
- 未挂盘只改桌面，挂盘后跑脚本提升到 Lexar
