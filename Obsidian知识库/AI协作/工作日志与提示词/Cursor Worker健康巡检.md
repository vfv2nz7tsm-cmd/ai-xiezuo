---
title: Cursor Worker健康巡检
date: 2026-07-01
type: guide
tags:
  - AI协作
  - Cursor
  - 日报系统
---

# Cursor Worker 健康巡检

**一句话结论：** Cursor My Machines Worker 一键巡检 + launchd 自启；Mac 端 `MacBook-MacBook-Pro` 跑 agent worker，手机 Safari 远程控本机修日报生产。

## 关联

- 手机 Prompt：[[鲸锐体育/日报系统/日报紧急修复与企微推送|日报紧急修复]] · `暂存/日报紧急修复_手机Prompt模板_20260630.html`
- 双通道配置：`暂存/Cursor远程控制双通道配置指南_20260630.html`

## 成品路径

| 项 | 路径 |
|----|------|
| 巡检脚本 | `~/Desktop/AI工作台/脚本/cursor_worker_health_report.sh` |
| HTML 报告 | `~/Desktop/AI工作台/暂存/cursor_worker_health_YYYYMMDD.html` |
| 终端状态 | `脚本/cursor_worker_status.sh` |
| 手动启动 | `脚本/start_cursor_remote_worker.sh` |
| 安装自启 | `脚本/install_cursor_worker_launchagent.sh` |
| 卸载自启 | `脚本/uninstall_cursor_worker_launchagent.sh` |
| launchd 日志 | `暂存/cursor-worker.log` / `cursor-worker.err.log` |

## 用法

```bash
# 日常自检（推荐）
bash 脚本/cursor_worker_status.sh

# 生成 HTML 报告
bash 脚本/cursor_worker_health_report.sh
```

## 检查项

- `agent` 是否存在、是否已登录
- launchd `com.jingrui.cursor-remote-worker` 是否 running
- Worker 进程（新版 CLI 命令行含 `index.js worker start`）
- CDP 9222（仅 CursorRemote 扩展需要；My Machines 不依赖）

## 故障排查（2026-07-01 实测）

### Bootstrap failed: 5

**现象：** `install_cursor_worker_launchagent.sh` 报 `Bootstrap failed: 5: Input/output error`。

**根因（macOS Sequoia）：** 服务在 launchd **disabled 列表**里，或未 enable 就 bootstrap；有时同名服务已加载但 pid 已死。

**修复：**

```bash
launchctl enable "gui/$(id -u)/com.jingrui.cursor-remote-worker"
launchctl bootout "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.jingrui.cursor-remote-worker.plist"
launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.jingrui.cursor-remote-worker.plist"
```

或一条重装：`bash 脚本/install_cursor_worker_launchagent.sh`（脚本已改为 **先 enable 再 bootstrap**，bootout 用 plist 路径）。

**注意：** 卸载脚本**不要** `launchctl disable`，否则下次 bootstrap 仍报 error 5。

### pgrep 未命中但 Worker 其实在跑

**现象：** launchd `state=running`、日志有 `Worker is now running`，但状态脚本显示 pgrep 未命中。

**根因：** 新版 agent 进程命令行为 `agent … index.js worker start …`，不含连续字符串 `agent worker`。

**判断：** 以 launchd pid + 日志为准；状态脚本已改用 `worker start` 匹配。

### 手机上看不到 MacBook

**现象：** Safari 弹出 **Branch**（Git 分支）选择，没有 MacBook 选项。

**根因：** Branch 是 Cloud Agent 选代码分支，**不是**选本机。Cloud ☁️ 模式不能 SSH 生产。

**正确入口：**

1. Safari 收藏 worker 直连链接（见 HTML 报告 `#workerId=…`），或
2. 输入框上方 **Environment** 从 Cloud 切到 **My Machines / MacBook-MacBook-Pro**，或
3. Prompt 首行写 `worker=MacBook-MacBook-Pro`

**不要用** Cursor iOS App 的 Cloud 模式修 `81.70.174.77` 生产。

## 安全

- 账号仅显示「已登录/未登录」；日志邮箱脱敏；不执行 `agent login`
- workerId、账号不进 OB 正文，见 HTML 报告或终端输出

## 验证方式

```bash
bash 脚本/cursor_worker_status.sh
# 期望：launchd running + 进程行含 worker start + 日志 Worker is now running
```

## 可回滚

```bash
bash 脚本/uninstall_cursor_worker_launchagent.sh
# 手动 Worker 在对应终端 Ctrl+C
```
