---
title: AI工作台打扫脚本
date: 2026-07-01
type: guide
tags:
  - AI协作
---

# AI 工作台打扫脚本

**一句话结论：** 实质任务收尾后运行，删除可再生缓存与重复中间产物；规约见 `AGENTS.md` §5.4。

## 脚本

`~/Desktop/AI工作台/脚本/cleanup_ai_workbench.sh`

```bash
bash 脚本/cleanup_ai_workbench.sh --node-modules   # 真删
bash 脚本/cleanup_ai_workbench.sh --dry-run --node-modules   # 预览
```

## 默认可删

- `__pycache__` / `*.pyc`、`.DS_Store`
- `暂存/cursor-worker*.log`（清空）
- `暂存/**/node_modules`（`npm install` 可恢复）
- 重复巡检目录（如 `AI工作台巡检_*_fix`）

## 必须保留

HTML/CSV 成品、`归档/`、可复用 `脚本/`、`package-lock.json`、Obsidian 摘要

## 说明文档

`~/Desktop/AI工作台/暂存/README.md` §干完活随手打扫

## 纪律

已写入 `agent_memory/progress.md` 顶部——**干完活随手打扫**。
