---
title: AI 协作工作区 Git 版本管理
type: note
tags:
  - 工作日志与提示词
---

# AI 协作工作区 Git 版本管理

> 一句话：`~/Desktop/AI工作台/` 已纳入本地 Git（2026-06-16 从 Lexar 迁桌面后仍用同盘 bare 作 origin，需挂 Lexar 才 `git push`）。

## 来源

- 触发：2026-06-04 Cursor 对话 · 初始化工作区版本管理
- 规约：`~/Desktop/AI工作台/AGENTS.md`
- 工作日志：`~/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`

## 路径与 remote

| 项 | 值 |
|---|---|
| 工作区 | `~/Desktop/AI工作台/` |
| 分支 | `main` |
| origin（唯一 remote） | `file:///Volumes/Lexar2T/.git-repos/ai-xiezuo.git`（外置盘 bare，可选） |
| bare 仓库 | `/Volumes/Lexar2T/.git-repos/ai-xiezuo.git` |

> 未挂 Lexar 时本地 `git commit` 仍可用；`git push` 需外置盘在线。

## 首版 commit

- **Hash：** `90280f2`
- **说明：** `chore: 初始化 AI 协作工作区与 Obsidian 知识库`
- **范围：** 247 文件（AGENTS.md、Obsidian 库、Codex 能力文档、记忆备份、暂存交付物等）

## 为何不上云

- GitHub 在国内访问不稳定（API/SSH 实测失败）；用户决策 **不上云**。
- 外置盘 + bare 仓库已满足备份与版本追溯；生产日报源码仍在云端服务器，不在此 repo。

## 日常操作

```bash
cd ~/Desktop/AI工作台
git add <文件>
git commit -m "说明"
git push   # 需 Lexar 在线时推送到 bare
```

## 验证方式

```bash
git remote -v          # 仅 file:// origin
git log -1 --oneline   # 查看最新 commit
git branch -vv         # main 跟踪 origin/main
```

## 可复用方式

- 大改前先 `git status`；实质交付完成后 commit，与 work_log 条目对应。
- 可选云端脚本（未启用）：`~/Desktop/AI工作台/脚本/setup_git_remote.sh`（需 GITHUB_TOKEN 或 GITEE_TOKEN，当前不用）。

## 关联

- [[AI协作/工作日志与提示词/AI协作索引|AI 协作索引]]
- [[AI协作/工作日志与提示词/AI协作与业务上下文总览|AI 协作与业务上下文总览]]
