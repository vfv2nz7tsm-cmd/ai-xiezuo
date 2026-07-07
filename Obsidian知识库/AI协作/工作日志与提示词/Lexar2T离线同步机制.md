---
title: Lexar2T 离线同步机制
type: note
tags:
  - AI协作
  - 同步机制
date: 2026-06-05
---
> **路径说明（2026-06-27）：** 本文档记录 Lexar/workbuddy 时代路径，作历史留档。 当前业务真源：`~/Desktop/鲸锐工作台/` · AI 真源：`~/Desktop/AI工作台/`。


# Lexar2T 离线同步机制

## 一句话结论

外置硬盘 Lexar2T 未挂载时，AI 工作先写入本机离线队列；重新挂载后运行同步脚本，把工作日志、Obsidian 摘要和交付物归回 Lexar2T。

## 来源文件 / 输入

- 用户要求：“这个机制要有”
- 本机工作区：`/Users/sardguo/Desktop/AI工作台/`
- 统一规约：`/Users/sardguo/Desktop/AI工作台/AGENTS.md`

## 成品路径

- 本机离线队列：`/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/`
- 同步脚本：`/Users/sardguo/Desktop/AI工作台/脚本/sync_lexar_offline_queue.sh`
- 同步说明：`/Users/sardguo/Desktop/AI工作台/脚本/jingrui_daily/README.md`
- 外置硬盘规约：`/Users/sardguo/Desktop/AI工作台/AGENTS.md`

## 关键口径

- `work_logs/`：离线期间应追加到 Codex work_log 的记录。
- `obsidian_notes/`：离线期间应同步到 Obsidian 的脱敏摘要入口。
- `deliverables/`：离线期间产生、待归位到 Lexar2T 的交付物。
- `manifests/`：每次挂盘同步产生的记录。
- 脚本默认不删除本机离线队列，避免误删；确认归位后再清理。
- 密钥、token、webhook、生产凭证、手机号、薪资、学员名单等敏感信息不得写入离线队列。

## 验证方式

- `bash -n /Users/sardguo/Desktop/AI工作台/脚本/sync_lexar_offline_queue.sh`
- `/Users/sardguo/Desktop/AI工作台/脚本/sync_lexar_offline_queue.sh`
- 已在 Lexar2T 挂载状态下生成同步记录：`/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/manifests/synced_20260605_125846.txt`

## 后续可复用方式

出差没挂盘时，要求 AI 按离线队列写入；回到有 Lexar2T 的环境后运行同步脚本，再由 AI 检查 `离线同步待整理` 和 `离线同步待归位`，接入 Obsidian 索引并归档交付物。

## 接入索引

- [[AI协作/工作日志与提示词/AI协作索引]]
