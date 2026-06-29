# Codex work_log

## 2026-06-23 · 日报 Token 阶段一（删 URL token，保留 exchange）

- **做了什么**：生产 `/opt/jingrui-daily-v2` 执行 Token 兼容阶段一——后端 `token_ok()` 不再接受 URL `?token=`；`navigation_me` 只认企微 session；前端删 `compatToken`/`jingrui_report_token`/硬编码兜底；保留 `routes/legacy_session.py` 与 `/api/auth/exchange`。本地 `jingrui-v3/index.html` 同步改 Cookie 鉴权。`tools/smoke_test.sh` 改为 Bearer 鉴权。
- **改了哪些文件**：生产 `app.py`、`routes/navigation.py`、`routes/salary.py`、`routes/target_governance.py`、`html/static/common.js`、`html/common.js`、提报页与 15+ `_content.html`、`console.html`、`summary.html`、wrapper 重定向页；`tools/smoke_test.sh`；本地 `鲸锐工作台/技术系统/jingrui-v3/index.html`；脚本 `脚本/jingrui_token_phase1_deploy.py`、`jingrui_token_phase1_cleanup.py`、`smoke_test_bearer.sh`
- **验证方式**：`curl ?token=` → 401；`https://jrsport.cn` exchange + `jr_session` Cookie → `/api/reports` 200；`bash tools/smoke_test.sh` 通过（`summary_report.html` 无 session 为 401，符合预期）；`daily-report.service` active
- **可回滚锚点**：`*.bak.token_phase1_20260623_*`；`tools/smoke_test.sh.bak.token_phase1_fix`；回滚后 `systemctl restart daily-report`
- **未动**：`legacy_session.py`（计划 7 月中旬删）
- **2026-06-23 晚**：`backfill_progress.html` 去 token，改 Cookie/企微 session（管恩惠验收通过）；`app.py` 将 `/backfill_progress.html` 加入 `PUBLIC_STATIC_PATHS`

## 2026-06-27 · 修复 ccswitch 升级找不到 npm

- **做了什么**：定位 ccswitch 升级报错 `bash: line 3: npm: command not found` 为 GUI/非登录 shell PATH 问题，同时清理 `~/.zshrc` 中 npm 11 废弃 `npm bin` 导致写入 PATH 的错误文本。重新设置 launchctl GUI 环境 PATH，让新启动的 ccswitch 可找到 `/usr/local/bin/npm`。
- **改了哪些文件 / 路径**：`/Users/sardguo/.zshrc`（删除两行 `Unknown command: bin...` PATH 污染）；设置当前用户 launchctl `PATH`。
- **验证方式**：干净环境执行 `/bin/zsh -ic` 后 `PATH` 不再包含 `Unknown command`，`which npm` 返回 `/usr/local/bin/npm`，`npm -v` 返回 `11.11.0`。
- **可回滚锚点**：`/Users/sardguo/.zshrc.bak.ccswitch_path_20260627_103636`；如需回滚可用备份覆盖 `~/.zshrc`，并重新打开终端。

## 2026-06-27 · 直接完成 Codex npm 升级并修复 npm registry

- **做了什么**：确认 CC Switch 内置 Codex 升级命令为 `npm i -g @openai/codex@latest`；由于 CC Switch 仍报 `npm: command not found` 且 npm 用户 registry 指向的 `registry.npmmirror.com` DNS 解析失败，改用官方 registry 直接完成全局升级。随后将 npm 用户 registry 改回官方源，并重启 CC Switch。
- **改了哪些文件 / 路径**：全局 npm 包 `/Users/sardguo/.npm-global/lib/node_modules/@openai/codex` 升级到 `0.142.3`；`/Users/sardguo/.npmrc` registry 改为 `https://registry.npmjs.org/`。
- **验证方式**：`codex --version` 返回 `codex-cli 0.142.3`；`npm list -g --depth=0 @openai/codex` 返回 `@openai/codex@0.142.3`；`npm config get registry` 返回官方源；重启后 CC Switch 进程 PATH 包含 `/usr/local/bin` 和 `/Users/sardguo/.npm-global/bin`。
- **可回滚锚点**：`/Users/sardguo/.npmrc.bak.ccswitch_registry_20260627_113952`；如需回退 Codex 版本可执行 `/usr/local/bin/npm --registry=https://registry.npmjs.org/ i -g @openai/codex@0.142.2`。

## 2026-06-29 · 文档维护定时任务（最近 7 天变更）

- **做了什么**：按最近 7 天 git 变更核对 `脚本/`、`02-AI上下文包/`、`agent_memory/progress.md` 与技术/日报 OB 笔记，补齐脚本用途、路径、操作步骤和常见踩坑；明确桌面 `~/Desktop/AI工作台/` 为真源，Lexar2T 只作备份；把 `monthly_archive.sh` 的 `?token=` 与本地拉取默认 Lexar 路径标为待核实。
- **改了哪些文件 / 路径**：`脚本/README.md`、`脚本/browser_tools/README.md`、`脚本/日报归档/README.md`、`Obsidian知识库/鲸锐体育/日报系统/日报月度留档.md`、`Obsidian知识库/鲸锐体育/技术系统/技术系统索引.md`、`agent_memory/progress.md`、`记忆备份/codex-memory-2026-05-23/work_log.md`。
- **验证方式**：`git diff --check`；人工核对业务口径来自 `02-AI上下文包/cursor-business-context.md`（10 校区、`jr_session` Cookie/企微 session、日报为真值）。
- **可回滚锚点**：本次 git 提交；如需撤回，使用 `git revert <commit>`。
