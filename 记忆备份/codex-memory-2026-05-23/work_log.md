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

## 2026-06-28 · 二中校区短视频与直播本周落地统计

- **做了什么**：根据用户提供的二中校区文字口径和 12 张截图，整理本周短视频/直播落地统计；生成 HTML 可浏览周报、校区汇总 CSV、账号截图明细 CSV，并同步 Obsidian 摘要入口。
- **改了哪些文件 / 路径**：`/Users/sardguo/Desktop/鲸锐工作台/营销/短视频直播周报/20260628_本周落地统计二中校区/`；`/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/营销素材/短视频直播本周落地统计_二中校区_20260628.md`；更新营销素材索引、业务记忆总索引、`agent_memory/progress.md`、`agent_memory/bugs.md`。
- **验证方式**：人工核对截图可读数字；生成 HTML/CSV；本机执行 `open` 打开 HTML 成品；检查目标文件存在。
- **可回滚锚点**：删除上述周报目录，移除 Obsidian 新笔记及两处索引新增行，撤回 `agent_memory` 中本次新增条目。

## 2026-06-28 · 鲸锐体育短视频直播本周总汇总

- **做了什么**：合并当前已整理的 8 个校区 + 1 个平台主账号短视频/直播落地数据，生成总 HTML、Excel 工作簿、对象汇总 CSV、账号明细 CSV、平台账号数拆分 CSV；平台主账号单列，不并入校区。
- **改了哪些文件 / 路径**：`/Users/sardguo/Desktop/鲸锐工作台/营销/短视频直播周报/20260628_鲸锐体育短视频直播总汇总/`；合并脚本 `/Users/sardguo/Desktop/AI工作台/脚本/merge_short_video_weekly_20260628.py`；Obsidian 笔记 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/营销素材/短视频直播本周总汇总_20260628.md`；更新 `营销素材索引.md`、`业务记忆总索引.md`、`首页.md`、`agent_memory/progress.md`。
- **验证方式**：复跑脚本输出 `summary_rows=9`、`detail_rows=60`、`platform_rows=4`；HTML 解析通过；Excel 三个工作表可读取；汇总校验为校区播放 980545、整体播放 992697、已知直播 97、截图/表格证据 75，且无重复“鲸锐体育合计”行。
- **可回滚锚点**：删除总汇总目录和合并脚本；移除 Obsidian 总汇总笔记及三处索引新增行；撤回 `agent_memory/progress.md` 与本 work_log 新增条目。

## 2026-06-28 · 短视频直播周报过程文件清理

- **做了什么**：按用户要求“除了汇总内容以外删掉其他文件内容”，删除本次周报的 9 个单对象过程目录（一中、二中、阅海、实验二小、十二小、吴忠、中海、湖畔、平台主账号）和二中单校区 Obsidian 留档；保留鲸锐体育总汇总目录、合并脚本、总汇总 Obsidian 入口与 work_log。
- **改了哪些文件 / 路径**：删除 `/Users/sardguo/Desktop/鲸锐工作台/营销/短视频直播周报/20260628_本周落地统计*/`；删除 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/营销素材/短视频直播本周落地统计_二中校区_20260628.md`；更新 `营销素材索引.md`、`业务记忆总索引.md`、`agent_memory/progress.md`。
- **验证方式**：检查周报目录仅剩 `20260628_鲸锐体育短视频直播总汇总`；确认二中单校区 Obsidian 笔记不存在；搜索索引无二中单校区留档残留引用。
- **可回滚锚点**：单对象过程目录已按用户要求删除；原始下载截图/Excel 未删除，可用合并前输入和总汇总 CSV 重新生成单对象材料。

## 2026-06-28 · 校长与教学主管薪酬方案可实施性评审

- **做了什么**：读取用户提供的两份 2026 年 6 月薪酬绩效方案 Excel，并结合本地既有校长/教学主管薪酬制度、自动薪酬总控台、目标达成率链路资料，评审方案可实施性；输出 HTML 报告，结论为“方向成立、可试行，但不建议直接作为最终发薪规则上线”，并列出上线前必须确认的口径与核算模板字段。
- **改了哪些文件 / 路径**：新增 `/Users/sardguo/Desktop/鲸锐工作台/数据/03_薪酬绩效/方案文档/2026年6月校长与教学主管薪酬方案可实施性评审_20260628.html`；新增 Obsidian 摘要 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/薪酬绩效/校长与教学主管薪酬方案可实施性评审.md`；更新 `薪酬绩效索引.md`、`业务记忆总索引.md`、`首页.md`、`agent_memory/context.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`。
- **验证方式**：用 openpyxl 读取两份 Excel 的 sheet、单元格文本和公式；解析生成的 HTML，确认 title/h1 正确且文件大小约 21KB；本机执行 `open` 打开 HTML 成品。
- **可回滚锚点**：删除上述 HTML 和 Obsidian 新笔记；移除三个 Obsidian 索引新增行；撤回本次 `agent_memory` 与 work_log 新增内容。

## 2026-06-28 · 确认教学主管新薪酬口径

- **做了什么**：根据用户确认，将教学主管固定收入口径定为 `3850 基本工资 + 1650 半年度绩效 + 片区消课提成`，并同步废止旧 `4400 固定底薪` 版本；更新可实施性评审报告、Obsidian 摘要、薪酬绩效索引和项目记忆。
- **改了哪些文件 / 路径**：更新 `/Users/sardguo/Desktop/鲸锐工作台/数据/03_薪酬绩效/方案文档/2026年6月校长与教学主管薪酬方案可实施性评审_20260628.html`；更新 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/薪酬绩效/校长与教学主管薪酬方案可实施性评审.md`、`薪酬绩效索引.md`；更新 `agent_memory/context.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`。
- **验证方式**：搜索确认评审相关文件中教学主管固定收入不再标为待确认；HTML 仍可解析并保留原成品路径。
- **可回滚锚点**：回退上述文件中本条口径更新；原旧岗位方案文件未被改动，仍可作为历史文件追溯。

## 2026-06-29 · Claude skills 批量链入 Cursor/Codex 共享池

- **做了什么**：将 `~/.claude/skills/` 中 Codex 侧缺失的 25 个工作流类 skill 软链到 `~/.codex/skills/`；Cursor 经既有 `~/.cursor/skills -> ~/.codex/skills` 自动共享，三端读同一份 `SKILL.md`。
- **改了哪些文件 / 路径**：新增 25 条 symlink（如 `brainstorming`、`systematic-debugging`、`writing-plans`、`finance-reconcile` 等）；跳过已存在 3 个：`karpathy-mindset`、`mcp-builder`、`obsidian-cli`。
- **验证方式**：抽样 `~/.cursor/skills/{brainstorming,systematic-debugging,data-analysis}/SKILL.md` 均可读；`find -L ~/.codex/skills -name SKILL.md` 合计 238 个。
- **可回滚锚点**：`for s in brainstorming chinese-code-review ...; do rm ~/.codex/skills/$s; done`（仅删 symlink，不动 `~/.claude/skills/` 真源）。

## 2026-06-30 · Cursor 远程控制双通道预配置

- **做了什么**：为用户配置「官方 Worker + CursorRemote」双通道远程控制；安装 Cursor CLI（`agent`）、CursorRemote 扩展 v0.1.46，并编写启动脚本与 HTML 配置指南。
- **改了哪些文件 / 路径**：安装 `~/.local/bin/agent`；扩展 `~/.cursor/extensions/cursor-remote.cursor-remote-0.1.46`；新增 `脚本/start_cursor_remote_worker.sh`、`脚本/launch_cursor_with_cdp.sh`；`暂存/cursor-remote-0.1.46.vsix`、`暂存/Cursor远程控制双通道配置指南_20260630.html`。
- **验证方式**：`agent --version` 输出 `2026.06.26-7079533`；`cursor --install-extension` 成功；扩展目录存在；HTML 已 `open` 浏览器查看。
- **可回滚锚点**：`rm ~/.local/bin/agent`；`cursor --uninstall-extension cursor-remote.cursor-remote`；删除上述脚本与暂存文件。用户侧仍需手动 `agent login`、Cmd+Q 重启 Cursor（CDP 9222）、填入 CursorRemote License。

## 2026-06-30 · Cursor Worker 登录并上线

- **做了什么**：用户完成 `agent login`（guozhongqivsk@163.com）；本机 Worker `MacBook-MacBook-Pro` 已启动，工作区 `AI工作台`；补充手机紧急修复 Prompt 模板与 launchd 自启安装脚本。
- **改了哪些文件 / 路径**：`暂存/日报系统_手机紧急修复Prompt模板.txt`；`脚本/install_cursor_worker_launchagent.sh`。
- **验证方式**：终端输出 `Worker is now running`；agents 链接 `cursor.com/agents#workerId=da9cb8b9-692a-47c6-8797-ce747f44a3a3`。
- **可回滚锚点**：终端 Ctrl+C 停 Worker；`launchctl bootout gui/$(id -u)/com.jingrui.cursor-remote-worker` 卸自启。

## 2026-06-30 · Worker 自启脚本 + 手机紧急修复 Prompt 模板

- **做了什么**：完善 launchd 自启/卸载/状态脚本；交付 4 套手机 Prompt 模板（HTML 一键复制 + txt 备份）。
- **改了哪些文件 / 路径**：`脚本/install_cursor_worker_launchagent.sh`、`uninstall_cursor_worker_launchagent.sh`、`cursor_worker_status.sh`；`暂存/日报紧急修复_手机Prompt模板_20260630.html`、`暂存/日报系统_手机紧急修复Prompt模板.txt`。
- **验证方式**：脚本可执行；HTML 已 open 浏览器。
- **可回滚锚点**：`bash 脚本/uninstall_cursor_worker_launchagent.sh`。

## 2026-06-30 · 修复 CC Switch 升级 Claude/Codex 失败

- **做了什么**：定位 CC Switch 从 Dock 启动时 GUI PATH 仅 `/usr/bin:/bin:/usr/sbin:/sbin`，`npm` 为 `#!/usr/bin/env node` shebang，触发 `env: node: No such file or directory`（与 6/27 同类根因，重启后 launchctl PATH 丢失）。已手动升级 Claude Code `2.1.195→2.1.196`、Codex `0.142.3→0.142.4`；重设 `launchctl setenv PATH` 并安装登录自启 LaunchAgent `com.sardguo.gui-path`；重启 CC Switch。
- **改了哪些文件 / 路径**：`~/Library/LaunchAgents/com.sardguo.gui-path.plist`（新建）；全局 npm 包 `@anthropic-ai/claude-code@2.1.196`、`@openai/codex@0.142.4`。
- **验证方式**：`claude --version`→`2.1.196`；`codex --version`→`0.142.4`；`env -i PATH=/usr/bin:/bin /usr/local/bin/npm` 复现失败、`launchctl getenv PATH` 含 `/usr/local/bin` 后 npm 正常；CC Switch 已重启。
- **可回滚锚点**：`launchctl bootout gui/$(id -u)/com.sardguo.gui-path` 并删 plist；npm 回退 `npm i -g @anthropic-ai/claude-code@2.1.195 @openai/codex@0.142.3`。

## 2026-06-30 · 体培累计净利润表差异分析

- **做了什么**：对比 `/Users/sardguo/Downloads/体培累计净利润.xlsx` 与 `/Users/sardguo/Downloads/体培累计净利润6.30.xlsx`，确认差异只发生在 `2026` sheet；生成 HTML/Excel/CSV 差异报告，并按经营报表归位与 Obsidian 留档。
- **改了哪些文件 / 路径**：新增脚本 `脚本/compare_profit_workbooks_20260630.py`；新增成品目录 `/Users/sardguo/Desktop/鲸锐工作台/数据/01_经营报表与台账/体培累计净利润差异分析_20260630/`；新增/更新 Obsidian `鲸锐体育/经营报表/`、首页、业务记忆总索引；更新 `agent_memory/progress.md`、`agent_memory/bugs.md`。
- **验证方式**：`python3 -m py_compile 脚本/compare_profit_workbooks_20260630.py`；复跑脚本输出 `diffs=72`、`net_profit_delta=148.532774`；用 openpyxl 复读差异明细 Excel 5 个 sheet；HTML 检索到关键结论。
- **可回滚锚点**：删除上述成品目录和脚本；移除 Obsidian 新笔记、经营报表索引及三处索引新增行；撤回 `agent_memory` 本次新增条目。原始 Downloads 两个 Excel 未修改。
