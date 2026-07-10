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

## 2026-07-01 · 生产部署教练「本月核对」公开 my-reports

- **做了什么**：在 `81.70.174.77` 部署 PR #2 方案：`routes/my_reports.py`（`requires_token=False`，花名册校验后只读返回本人月报）；清理占用 8898 的 6/29 旧手动进程后重启 `daily-report.service`。
- **改了哪些文件 / 路径**：生产 `/opt/jingrui-daily-v2/routes/my_reports.py`；备份 `my_reports.py.bak.my_reports_public_20260701_080101`；工具脚本 `/opt/jingrui-daily-v2/tools/deploy_my_reports_public.py`、`tools/routes/my_reports.py`。
- **验证方式**：`https://jrsport.cn/api/my-reports?month=2026-06&campus=一中校区&name=卜涛` → HTTP 200、`success:true`、含 `reports`；`bash /opt/jingrui-daily-v2/tools/smoke_test.sh` 通过；`systemctl is-active daily-report` → active。
- **可回滚锚点**：`cp /opt/jingrui-daily-v2/routes/my_reports.py.bak.my_reports_public_20260701_080101 /opt/jingrui-daily-v2/routes/my_reports.py && systemctl restart daily-report`。

## 2026-07-01 · entry 上月核对窗口（次月前 5 天）

- **做了什么**：`entry.html` 增加月份切换：次月 1–5 日默认展示上月全月日报核对，tab 显示剩余天数与截止日（如 6 月核对截止 7 月 5 日）；6 日起仅当月。
- **改了哪些文件 / 路径**：生产 `/opt/jingrui-daily-v2/html/entry.html`；备份 `entry.html.bak.reconcile_month_*`；本地镜像 `00-每日入口/鲸锐体育资料库/技术系统/01_日报系统/patches/entry.html`；Obsidian `员工自助核对_20260628.md`。
- **验证方式**：`curl https://jrsport.cn/entry.html` 含 `RECONCILE_DAYS = 5`；页面标题「日报核对」。
- **可回滚锚点**：`cp /opt/jingrui-daily-v2/html/entry.html.bak.reconcile_month_* /opt/jingrui-daily-v2/html/entry.html`。

## 2026-07-01 · smoke_employee 上月样例回退（消除每月 1 号误报）

- **做了什么**：`smoke_employee_self_service.sh` 当月 DB 无样例时自动用上月数据测 `/api/my-reports`，避免 7/1 08:05 等「no sample report in DB for month YYYY-MM」假告警。
- **改了哪些文件 / 路径**：生产 `/opt/jingrui-daily-v2/tools/smoke_employee_self_service.sh`；备份 `*.bak.fallback_month_*`；本地镜像 `patches/smoke_employee_self_service.sh`。
- **验证方式**：`bash /opt/jingrui-daily-v2/tools/smoke_employee_self_service.sh` → `sample month 2026-06 (fallback)` + `RESULT: PASS`。
- **可回滚锚点**：恢复 `smoke_employee_self_service.sh.bak.fallback_month_*`。

## 2026-07-01 · 异常中心月份选择改下拉

- **做了什么**：异常中心 `type="month"` 在 Safari/企微内显示为手填文本框；改为与薪酬页一致的「年 + 月」`<select>` 下拉，支持 URL `?month=YYYY-MM` 初始化。
- **改了哪些文件 / 路径**：生产 `/opt/jingrui-daily-v2/html/quality_center_content.html`；备份 `*.bak.month_select_*`；本地 `暂存/quality_center_content.html`。
- **验证方式**：生产文件含 `monthYear`/`initMonthPicker`，无 `monthInput`；浏览器刷新异常中心见下拉。
- **可回滚锚点**：`cp quality_center_content.html.bak.month_select_* quality_center_content.html`。

## 2026-07-01 · 何家豪企微账号绑定

- **做了什么**：阅海教练何家豪无法企微登录日报，根因是企微显示名「鲸锐体育何教练」≠花名册「何家豪」，自动匹配失败；根据邮箱 `jingruitiyuhejiaolian@jrsports.cn` 核实 userid 为 `JingRuiTiYuHeJiaoLian` 并写入 `staff_wecom_map`。
- **改了哪些文件 / 路径**：生产 DB `staff_wecom_map` 新增一行；无代码变更。
- **验证方式**：企微 API `user/get` errcode=0；DB 可查 `JingRuiTiYuHeJiaoLian|何家豪|阅海校区`。
- **可回滚锚点**：`DELETE FROM staff_wecom_map WHERE wecom_userid='JingRuiTiYuHeJiaoLian';`

## 2026-07-01 · AI 工作台无用文件清理

- **做了什么**：按 AGENTS.md 清理规约，删除缓存、运行时日志、已安装扩展包、已完成任务中间产物和 work_log 编辑备份；保留暂存成品 HTML/CSV、归档目录、可复用脚本与 Obsidian 摘要。
- **改了哪些文件 / 路径**：删除 `脚本/**/__pycache__`、`暂存/归档/**/__pycache__`；`暂存/cursor-remote-0.1.46.vsix`（扩展已装 `~/.cursor/extensions/cursor-remote.cursor-remote-0.1.46`）；`暂存/cursor-worker*.log`；`暂存/体培累计净利润差异分析_20260630/salary_2026-06.json`（错位副本，真本在 `暂存/2026-06自动薪酬试算/`）；`agent_memory/task_outputs/`（含 2.9MB `rsync_merge.log`、nybo 比对中间 JSON）；`记忆备份/codex-memory-2026-05-23/work_log.md.bak.*`（26 个）；`Codex能力建设/归档/视频生成工作台.html.bak.lowui_20260610_001`。
- **验证方式**：`find __pycache__` 无残留；`task_outputs`、`work_log.md.bak.*`、`cursor-remote-0.1.46.vsix` 不存在；工作区除 `.git` 外约 10MB。
- **可回滚锚点**：vsix 可重新下载；task_outputs 为已完成一次性任务产物，无需回滚。
- **未动**：`暂存/归档/`、`04-临时输出/归档/`、近期 HTML 成品、`.git`（283MB，需 `git gc` 另议）。

## 2026-07-01 · Cursor 临期额度任务包

- **做了什么**：根据当前日报系统、小麦并轨、短视频 GEO、AI 工作台治理和 Cursor Worker 状态，整理 Cursor 到期前可消耗额度的 7 个本地任务包，包含通用启动 Prompt、具体任务 Prompt、风险边界和优先级节奏。
- **改了哪些文件 / 路径**：新增 `Codex能力建设/交接与配置/Cursor临期额度任务包_20260701.html`、`Codex能力建设/交接与配置/Cursor临期额度任务包_20260701.md`；新增 `Obsidian知识库/AI协作/工作日志与提示词/Cursor临期额度任务包.md`；更新 `Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`、`agent_memory/progress.md`。
- **验证方式**：检查 HTML/Markdown/Obsidian 文件均存在且非空；HTML 包含 7 个任务 Prompt 和复制按钮；Obsidian 索引含 Cursor 临期额度任务包入口；已用浏览器打开 HTML 成品。
- **可回滚锚点**：删除上述两个成品文件和 Obsidian 笔记；从 `AI协作索引.md`、`agent_memory/progress.md`、本 work_log 移除对应条目。

## 2026-07-01 · Cursor Reconnecting 网络诊断

- **做了什么**：排查 Cursor 一直显示 `Reconnecting...`；读取既有 Cursor 记录、检查 Worker/agent/进程/日志/网络出口，定位为当前 Shadowrocket/TUN 出口对 Cursor/OpenAI 等 AI 服务域名 TLS 握手重置，而非 Cursor 未安装或全局 HTTPS 故障。
- **改了哪些文件 / 路径**：更新 `agent_memory/bugs.md` 风险记录；无生产改动、无密钥写入。
- **验证方式**：Cursor 日志含 `api2.cursor.sh:443` `ECONNRESET`；`curl https://api2.cursor.sh`、`https://api3.cursor.sh`、`https://cursor.com`、`https://api.openai.com` 均在 TLS 阶段失败；`https://www.baidu.com`、`https://www.apple.com` 正常；路由显示 AI 域名经 `utun6`；代理进程为 Shadowrocket PacketTunnel。
- **可回滚锚点**：移除 `agent_memory/bugs.md` 新增行和本 work_log 条目即可；网络侧通过切换 Shadowrocket 节点/模式恢复。

## 2026-07-01 · Cursor 质量门禁隐私修复转 PASS

- **做了什么**：处理 Cursor 第四波质量门禁 FAIL：旧 sample 中 8 处完整手机号改为脱敏格式；修复 `scan_sensitive_outputs.py` 把 `Cursor质量门禁_20260701` 自身输出目录纳入扫描导致的“报告扫描报告”自污染。
- **改了哪些文件 / 路径**：更新 `暂存/小麦课包预检_20260701/sample_course_packages.csv`、`暂存/Cursor冲刺成果验收_20260701/smoke_runs/tool4_xiaomai_preflight/sample_course_packages.csv`、`脚本/quality_gates/scan_sensitive_outputs.py`、`agent_memory/progress.md`；刷新 `暂存/Cursor质量门禁_20260701/` 下报告。
- **验证方式**：完整手机号命中数从 8 处降为 0；`python3 -m py_compile 脚本/quality_gates/scan_sensitive_outputs.py` 通过；`bash 脚本/quality_gates/run_all_local_checks.sh` 四步全部 PASS（py_compile、smoke_v2、sensitive_scan、html_check）；已打开 `暂存/Cursor质量门禁_20260701/report.html`。
- **可回滚锚点**：恢复上述两个 sample CSV 和 `scan_sensitive_outputs.py` 到本次前状态；重新运行 `bash 脚本/quality_gates/run_all_local_checks.sh`。

## 2026-07-01 · 小麦课包 Excel 导入前预检器

- **做了什么**：新增本地只读预检脚本，检查必需列、校区白名单、姓名/手机缺失率（手机脱敏尾号）、节数/有效期异常、重复学员+课包+校区组合；输出 HTML 报告 + warnings.csv + normalized_preview.csv。
- **改了哪些文件 / 路径**：`脚本/xiaomai_course_package_preflight.py`；验证产物 `暂存/小麦课包预检_20260701/`（含 sample_course_packages.csv、preflight_report.html）。
- **验证方式**：`python3 脚本/xiaomai_course_package_preflight.py --generate-sample` → 5 行样例、error=1 warn=3 info=2；normalized_preview 仅 `***尾号`；浏览器已打开 HTML。
- **可回滚锚点**：删除 `脚本/xiaomai_course_package_preflight.py` 与 `暂存/小麦课包预检_20260701/`。

## 2026-07-01 · 薪酬课时费逐节明细 UI 本地补丁包

- **做了什么**：基于归档 `salary_content.html` 与本地 `patches/salary.py` API 字段，产出逐节明细 UI 补丁提案（D/E、全价半价、&lt;8 人提示、缺 lesson_sessions 按 0 计风险）；静态 mock，未部署生产。
- **改了哪些文件 / 路径**：`暂存/salary_lesson_detail_ui_patch_20260701/DESIGN.md`、`salary_lesson_detail_mock.html`、`patch_notes.md`。
- **验证方式**：浏览器打开 mock HTML；页眉含「估算预览·待总部复核」；未 SSH。
- **可回滚锚点**：删除 `暂存/salary_lesson_detail_ui_patch_20260701/` 目录即可。

## 2026-07-01 · Cursor Worker 状态巡检 HTML 报告

- **做了什么**：新增 `cursor_worker_health_report.sh`，只读检查 agent/plist/worker/CDP9222，生成手机友好修复卡片 HTML；不自动登录、不输出 token/账号。
- **改了哪些文件 / 路径**：`脚本/cursor_worker_health_report.sh`；产物 `暂存/cursor_worker_health_20260701.html`。
- **验证方式**：`bash 脚本/cursor_worker_health_report.sh` 退出 0；HTML 已 open；现有 start/install/status 脚本未改。
- **可回滚锚点**：删除新脚本与 `暂存/cursor_worker_health_*.html`。

## 2026-07-01 · 视频生成工作台 V0.1 mock 骨架

- **做了什么**：在 `暂存/video-workbench-mock/` 搭建 Vite+React+Express mock pipeline：POST/GET jobs、阶段 queued→done、产出 input/script/storyboard/report；实操前端含输入/进度/产物链接。
- **改了哪些文件 / 路径**：`暂存/video-workbench-mock/` 全目录（package.json、src/server、src/web、README）。
- **验证方式**：`npm install` + `npm run dev`；API health 200；job `20260701_001` status=done；产物 5 文件存在；浏览器打开 http://127.0.0.1:5174。
- **可回滚锚点**：删除 `暂存/video-workbench-mock/` 目录。

## 2026-07-01 · AI 工作台打扫（第二轮）

- **做了什么**：新增 `脚本/cleanup_ai_workbench.sh` + 根 `.gitignore`；更新 `暂存/README.md`、`agent_memory/progress.md` 打扫纪律；删除 pycache、重复巡检 `_fix` 目录、video-workbench-mock `node_modules`（~100MB），清空 worker 日志。
- **改了哪些文件 / 路径**：`脚本/cleanup_ai_workbench.sh`、`.gitignore`、`暂存/README.md`、`agent_memory/progress.md`；删除项见脚本输出。
- **验证方式**：`bash 脚本/cleanup_ai_workbench.sh --node-modules` 成功；工作区 395M→294M；`find __pycache__` 无残留。
- **可回滚锚点**：video-workbench 需时 `cd 暂存/video-workbench-mock && npm install`；巡检 _fix 为重复副本无需恢复。

## 2026-07-01 · Cursor Worker launchd 故障排查 + OB 留档

- **做了什么**：排查 `Bootstrap failed: 5`（Sequoia 需先 enable 再 bootstrap；bootout 用 plist 路径）；修复 `pgrep` 误报（新版 agent 命令行含 `index.js worker start`）；明确手机 Branch≠选 Mac；更新 install/uninstall/status/health 脚本；OB 笔记补「故障排查」节。
- **改了哪些文件 / 路径**：`脚本/install_cursor_worker_launchagent.sh`、`uninstall_cursor_worker_launchagent.sh`、`cursor_worker_status.sh`、`cursor_worker_health_report.sh`；`Obsidian知识库/AI协作/工作日志与提示词/Cursor Worker健康巡检.md`、`AI协作索引.md`。
- **验证方式**：卸载→重装自启成功；`cursor_worker_status.sh` 显示 pid + `Worker is now running`；launchctl enable + bootstrap 手动链路通过。
- **可回滚锚点**：`bash 脚本/uninstall_cursor_worker_launchagent.sh`；脚本改动可用 git diff 还原。

## 2026-07-01 · Cursor 冲刺成果验收与总控台（任务包 1–5）

- **做了什么**：验收临期任务包 1–5 产物；生成总控台 HTML、smoke 脚本/记录、老板简版索引、issues CSV、Codex 交接说明；一键 smoke 5/5 PASS。
- **改了哪些文件 / 路径**：`暂存/Cursor冲刺成果验收_20260701/`（report.html、run_cursor_tools_smoke.sh、smoke_results.md、cursor_tools_index.md、issues_to_fix.csv、handoff_to_codex.md、smoke_runs/）。
- **验证方式**：`bash 暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh` 退出 0；`open` report.html；路径均在 AI 工作台/暂存；未 ssh/未部署。
- **可回滚锚点**：`rm -rf 暂存/Cursor冲刺成果验收_20260701`；不影响第一波 `暂存/*_20260701/` 样例与 `脚本/` 源码。

## 2026-07-01 · 脚本 README 与用法补全

- **做了什么**：补全 Cursor 冲刺 5 工具用法文档：扩展 `jingrui_daily/README.md`、`marketing/README.md`；新增 `audit_ai_workbench_links.md`、`audit_obsidian_vault.md`、`xiaomai_course_package_preflight.md`；更新 `脚本/README.md` 总索引与详表链接。
- **改了哪些文件 / 路径**：`脚本/README.md`、`脚本/jingrui_daily/README.md`、`脚本/marketing/README.md`、`脚本/audit_ai_workbench_links.md`、`脚本/audit_obsidian_vault.md`、`脚本/xiaomai_course_package_preflight.md`。
- **验证方式**：各 README 含用途/输入/输出/命令/样例/风险/不能做什么；总索引表链到子文档；未改任何 `.py` 核心逻辑。
- **可回滚锚点**：`git checkout -- 脚本/` 还原文档（若已 commit 前）。

## 2026-07-01 · Cursor 冲刺第三波：低风险修复与 Smoke v2

- **做了什么**：小麦预检默认 exit0 + `--strict`；断链巡检白名单与 `ignored_refs.csv`；短视频 intake 输出 `merge_ready_*.csv`；Smoke 升级 v2（6/6 PASS）；第三波报告。
- **改了哪些文件 / 路径**：`脚本/xiaomai_course_package_preflight.py`、`audit_ai_workbench_links.py`、`marketing/short_video_weekly_intake.py`；相关 README；`暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`、`smoke_results_v2.md`；`暂存/Cursor冲刺低风险修复_20260701/`。
- **验证方式**：`bash 暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh` 退出 0；默认/strict 退出码实测；`open 暂存/Cursor冲刺低风险修复_20260701/report.html`。
- **可回滚锚点**：`git checkout --` 上述三脚本；删 `暂存/Cursor冲刺低风险修复_20260701/` 与 `smoke_runs_v2/`。

## 2026-07-01 · Cursor 冲刺第四波：fixtures 标准化

- **做了什么**：新建 `脚本/fixtures/` 五工具子目录；从暂存整理 sample；三脚本默认读 fixtures、产出仍写暂存；小麦手机号脱敏；Smoke 改用 fixtures（7/7 PASS）；第四波 report。
- **改了哪些文件 / 路径**：`脚本/fixtures/**`；`build_missing_lesson_sessions_packet.py`、`short_video_weekly_intake.py`、`xiaomai_course_package_preflight.py`；`run_cursor_tools_smoke.sh`；`脚本/README.md`；`暂存/Cursor冲刺fixtures整理_20260701/report.html`。
- **验证方式**：`bash 暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh` PASS=7；`open 暂存/Cursor冲刺fixtures整理_20260701/report.html`。
- **可回滚锚点**：`git checkout --` 三脚本与 smoke；删 `脚本/fixtures/`（暂存旧 sample 仍保留）。

## 2026-07-01 · HTML 成品人工验收清单

- **做了什么**：为 7 个 HTML 成品编写人工验收清单（打开路径、预期标题、检查项、异常、敏感信息）；交互版 checklist.html（localStorage 勾选进度）+ checklist.md。
- **改了哪些文件 / 路径**：`暂存/HTML成品人工验收清单_20260701/checklist.html`、`checklist.md`。
- **验证方式**：`open 暂存/HTML成品人工验收清单_20260701/checklist.html`；7 页「打开页面」链接指向指定 report。
- **可回滚锚点**：删 `暂存/HTML成品人工验收清单_20260701/`。

## 2026-07-01 · Cursor 冲刺第四波：质量门禁与隐私扫描

- **做了什么**：新建 `脚本/quality_gates/`（py_compile + smoke v2 + 敏感扫描 + HTML 检查）；一键 `run_all_local_checks.sh`；产出总报告与 issues 合并。
- **改了哪些文件 / 路径**：`脚本/quality_gates/{README.md,run_all_local_checks.sh,scan_sensitive_outputs.py,check_html_deliverables.py}`；`暂存/Cursor质量门禁_20260701/{report.html,quality_summary.md,issues.csv,sensitive_scan.csv,sensitive_scan_report.html,html_check.csv,run_all.log}`。
- **验证方式**：`bash 脚本/quality_gates/run_all_local_checks.sh` → py_compile PASS、smoke_v2 PASS、html_check PASS；sensitive_scan FAIL（8 处旧 sample 完整手机号，fixtures 已脱敏）；`open 暂存/Cursor质量门禁_20260701/report.html`。
- **可回滚锚点**：删 `脚本/quality_gates/` 与 `暂存/Cursor质量门禁_20260701/`；未改生产、未删源文件。

## 2026-07-01 · Cursor 冲刺第五波：成果归档包与老板入口

- **做了什么**：新建 `暂存/Cursor冲刺最终交付包_20260701/`（index.html + manifest.csv + next_actions.md + archive_readme.md）；索引五波全部产出，不复制大文件、不移动原文件。
- **改了哪些文件 / 路径**：`暂存/Cursor冲刺最终交付包_20260701/*`；辅助 `脚本/quality_gates/build_final_archive_manifest.py`。
- **验证方式**：manifest 46 行 exists 校验；`open 暂存/Cursor冲刺最终交付包_20260701/index.html`。
- **可回滚锚点**：删 `暂存/Cursor冲刺最终交付包_20260701/` 与 `build_final_archive_manifest.py`；原工具与报告路径不变。

## 2026-07-01 · Cursor 冲刺最终自审

- **做了什么**：静态审查五工具 + quality_gates；产出 findings / high_risk CSV / suggested_patches；未改源码。
- **改了哪些文件 / 路径**：`暂存/Cursor最终自审_20260701/{code_review_findings.md,high_risk_items.csv,suggested_patches.md}`。
- **验证方式**：通读脚本与 smoke/门禁行为交叉核对；高优先级 14 项写入 CSV。
- **可回滚锚点**：删 `暂存/Cursor最终自审_20260701/`。

## 2026-07-01 · Cursor 自审补丁落地（P0–P2）

- **做了什么**：按 `suggested_patches.md` 实施代码修复——隐私扫描同行漏检、小麦 WORKSPACE 路径、短视频校区白名单、课节跳过行提示、断链 frontmatter CSV、小麦 campus_aliases 加载、HTML 动态发现、门禁 STAMP、平台直播汇总口径；增 `fixtures/sensitive_scan` 回归夹具。
- **改了哪些文件 / 路径**：`scan_sensitive_outputs.py`、`xiaomai_course_package_preflight.py`、`short_video_weekly_intake.py`、`build_missing_lesson_sessions_packet.py`、`audit_ai_workbench_links.py`、`check_html_deliverables.py`、`run_all_local_checks.sh`、`xiaomai_course_package_preflight.md`、`脚本/README.md`、`fixtures/sensitive_scan/*`、`fixtures/README.md`。
- **验证方式**：`cd /tmp` 小麦 `--input 脚本/fixtures/...` OK；`scan_sensitive_outputs --fixtures sensitive_scan` high=1；smoke 7/7；`CURSOR_GATE_STAMP=20260701 run_all_local_checks.sh` PASS。
- **可回滚锚点**：`git checkout --` 上述脚本与文档。

## 2026-07-01 · 配置中心绩效工资字段 + 花名册 70/30 批量更新（生产）

- **做了什么**：生产 `staff_members` 增 `performance_salary`、`performance_pay_cycle`；配置中心人员表增「绩效工资(30%)」「绩效发放」列；人员核对表导出增列；薪酬预览按月绩效计入应发；按岗位职级批量更新 31 人底薪/绩效。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{app.py,html/admin_config_content.html,routes/staff_export.py,routes/salary.py}`；本地部署脚本 `脚本/jingrui_deploy/staff_performance_salary_20260701.py`。
- **验证方式**：`systemctl restart daily-report`；`tools/smoke_test.sh` PASS；DB 抽样王伯阳 4200/1800 semiannual、卜涛 2800/1200 monthly。
- **可回滚锚点**：`/opt/jingrui-daily-v2/backups/staff_performance_salary_20260701_164736/`（含 db + 四文件）。

## 2026-07-01 · 配置中心绩效工资列空白修复（生产 Podman 重启）

- **做了什么**：排查「底薪有值、绩效全空」— DB 与磁盘 `app.py`/HTML 均正确，但 **8898 实际由 Podman 容器 `jingrui-daily-prod` 提供**（`systemd daily-report` 已失败未接管）。容器 14:48 启动后未重启，内存中仍是旧 `get_roster_config`（API 不返回 `performance_salary`）；静态 HTML 每次读盘故表头已更新、数值为空。执行 `podman restart jingrui-daily-prod`。
- **改了哪些文件 / 路径**：无代码改动；生产容器进程重启。
- **验证方式**：`GET /api/admin/config` 抽样卜涛 `2800/1200/monthly`；`tools/smoke_test.sh` PASS。
- **可回滚锚点**：无需回滚；若需复现旧行为可 `podman restart` 前不部署新代码（当前已修复）。

## 2026-07-01 · 配置中心人员表「管理」折叠列（生产 HTML）

- **做了什么**：人员 tab 将「状态」「需填报」「操作」三列合并为右侧 sticky「管理」按钮；点击展开 popover（状态下拉、需填报下拉、转校区/离职/删除），收起后仅显示摘要「启用·需填报」；表格横向宽度减少约 200px。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/html/admin_config_content.html`；本地镜像 `鲸锐工作台/技术系统/01_日报系统/patches/admin_config_content.html`、`暂存/admin_config_content_patch_20260701.html`。
- **验证方式**：生产文件含 `staff-more-wrap` / `col-manage`；备份 `backups/admin_config_content_staff_more_20260701.html`。
- **可回滚锚点**：`cp backups/admin_config_content_staff_more_20260701.html html/admin_config_content.html`。

## 2026-07-01 · 教练/顾问薪酬公式：1万提成门槛 + 加权绩效完成率（生产）

- **做了什么**：`routes/salary.py` 教练/顾问：个人提佣须「新签+续费-退费」≥1万才发放；按月绩效工资 = 花名册基数 × 加权完成率（教练 营收35%+消课55%+满意度10%；顾问 营收90%+满意度10%）；新增 `salary_satisfaction_scores` 表及满意度 Excel 导入 API；薪酬页增绩效列与明细展示。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{routes/salary.py,html/salary_content.html}`；本地 `暂存/salary_patch_20260701.py`、`暂存/salary_content_patch_20260701.html`。
- **验证方式**：`podman restart jingrui-daily-prod`；卜涛 2026-06 预览绩效 906（1200×75.5%）、提成门槛通过；`smoke_test.sh` PASS。
- **可回滚锚点**：`backups/salary_weighted_perf_20260701.py`、`backups/salary_content_weighted_perf_20260701.html`。

## 2026-07-01 · 薪酬页「去异常中心」链接 File not found 修复（生产）

- **做了什么**：`qualityCenterHref()` / `targetConfigHref()` 拼 URL 时缺少 `?`，生成 `/quality_center_content.html&console_mode=rw&month=...`，服务端把整段当文件名 → 404 `File not found`。改为 `?console_mode=rw&month=...`。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/html/salary_content.html`；本地 `暂存/salary_content_patch_20260701.html`。
- **验证方式**：`curl` 正确 URL 200；错误 URL 401/404；备份 `backups/salary_content_quality_href_fix_*`。
- **可回滚锚点**：`cp backups/salary_content_quality_href_fix_*.html html/salary_content.html`（静态文件无需重启容器）。

## 2026-07-01 · 异常中心批量标记已处理 0 条修复（生产）

- **做了什么**：`/api/quality/resolve-batch` 增 `tenant_id` 过滤时 SQL 参数顺序写错（`tenant_id` 绑到 `resolved_at`），UPDATE 匹配 0 行 → 前端显示「已处理 0 条」。改为 `(now, now, note, actor, tenant_id, *issue_keys)`。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/quality_resolve.py`。
- **验证方式**：`podman restart jingrui-daily-prod`；Python 事务内试 UPDATE 1 条 rowcount=1 后 rollback。
- **可回滚锚点**：`backups/quality_resolve_batch_params_fix_*.py`。

## 2026-07-02 · 卜涛/常浩薪酬结构不一致修复（生产数据）

- **做了什么**：卜涛 6 月 5 日误「已复核」锁定旧快照（底薪 3200、课时 60）；花名册实为 2800/1200 与常浩一致。退回卜涛为草稿；重算 2026-06 全员 44 人；补全赵梦超/刘正楠初级教练 2450/1050 绩效字段。
- **改了哪些文件 / 路径**：生产 DB `monthly_salary_summary` + `staff_members`（无代码改动）。
- **验证方式**：卜涛/常浩均为底薪 2800、课时费 2440、绩效 906/981（完成率不同）、应发 7563/8140；smoke_test PASS。
- **可回滚锚点**：`monthly_salary_summary` 卜涛可手动设回 confirmed（不建议）；staff 字段可对照 `脚本/jingrui_deploy/staff_performance_salary_20260701.py` PACKAGES。

## 2026-07-02 · 小麦学员档案周练频次分布（生产）

- **做了什么**：`app.py` `xiaomai_students_profile` 增在读学员周练频次统计（按报名班级数：1班≈1练/周，4班+记4练+）；`xiaomai_dashboard_content.html` 增全校汇总条、校区卡片 1/2/3/4练+ 分布、明细表「周练」列与 CSV 导出列。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{app.py,html/xiaomai_dashboard_content.html}`；本地 `暂存/xiaomai_dashboard_content_patch_weekly.html`。
- **验证方式**：Store 直调 `weekly_freq_totals` 合计 2471 在读；smoke_test PASS；`podman restart jingrui-daily-prod`。
- **可回滚锚点**：`app.py.bak.weekly_practice_*`、`backups/xiaomai_dashboard_weekly_practice_*`。

## 2026-07-02 · 学员周练频次改近4周点名 + 修复显示为0（生产）

- **做了什么**：周练统计从「报名班级数」改为近4周 `xiaomai_roll_calls` 实际上课日（DISTINCT record_date ÷4 估算周练）；JSON 键统一字符串避免前端读不到；重启 `daily-report.service`（此前仅改文件但 systemd 旧进程未加载）。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{app.py,html/xiaomai_dashboard_content.html}`。
- **验证方式**：API 返回 1练1269/2练264/3练39/4练+13/未上课886（窗口 2026-05-28～06-24）；`systemctl restart daily-report`；smoke_test PASS。
- **可回滚锚点**：`app.py.bak.rollcall_weekly_*`。

## 2026-07-05 · 月度提佣提报生产部署（PR #3）

- **做了什么**：从 GitHub 分支 `cursor/commission-report-e3f8` 经本机 SCP 部署（生产机无法 curl GitHub）；安装 `routes/commission_report.py`、校长页 `commission_report.html`、总部汇总 `commission_summary_content.html`；建表 `commission_monthly_reports`；patch `entry.html`（更多功能→月度提佣提报）、`summary.html`（提佣提报汇总）、`app.py` 公开路径、`smoke_test.sh`；补加 `/commission_summary_content.html` 至 `PUBLIC_STATIC_PATHS`；停用冲突的 `daily-report.service`（与 Podman 抢 8898），经 `daily-report-container` 重启容器。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{routes/commission_report.py,html/commission_report.html,html/commission_summary_content.html,routes/__init__.py,html/entry.html,html/summary.html,app.py,tools/smoke_test.sh,data/reports.sqlite3}`；本地暂存 `暂存/commission_deploy_20260705/`。
- **验证方式**：公网 `commission_report.html` / `commission_summary_content.html` → 200；`/api/commission-report/campus-status?month=2026-07` → success、7 校 0 已提交；`bash tools/smoke_test.sh` PASS；`podman ps` → jingrui-daily-prod Up。
- **可回滚锚点**：各文件 `*.bak.commission_report_*` / `*.bak.commission_summary_*`；`DROP TABLE commission_monthly_reports`；恢复 `entry.html`/`summary.html`/`app.py` 备份后 `systemctl restart daily-report-container`。

## 2026-07-05 · 小麦自动薪酬 P0+P1（同步修复 + 提佣预填）

- **做了什么**：P0 修复 `jingrui-xiaomai-sync.service` 删除失效 `--with-courses`，手动触发同步 run#85 success；P1 新增 `routes/commission_prefill.py`（GET `/api/commission-report/prefill`）+ `commission_report.html`「从小麦预填」按钮与提示面板；口径按交接稿默认（全价节不区分、personal_targets 消课目标、退费回溯原签单归属人）。
- **改了哪些文件 / 路径**：`81.70.174.77:/etc/systemd/system/jingrui-xiaomai-sync.service`；`/opt/jingrui-daily-v2/{routes/commission_prefill.py,routes/__init__.py,html/commission_report.html}`；本地 `暂存/commission_prefill_20260705/`。
- **验证方式**：同步 `xiaomai_sync_runs#85` success、`MAX(updated_at)` 当天；一中 2026-06 基准 8 人+校长行+未归属 18353 全对上；卜涛 403；smoke_test PASS；公网 prefill 200。
- **可回滚锚点**：`jingrui-xiaomai-sync.service.bak.fix_args_*`；`commission_report.html.bak.prefill_20260705_160341`；`routes/__init__.py.bak.prefill_*`；删 `commission_prefill.py` 后 `systemctl restart daily-report-container`。

## 2026-07-06 · 满意度导入跳过平台人员（生产）

- **做了什么**：`routes/salary.py` 增 `SATISFACTION_EXCLUDED_NAMES`（郭仲奇、黄泳翔、管恩惠、石曼）；满意度导入遇四人静默计入 skipped「平台人员不参与满意度」，不再报未找到在职人员；下载满意度模板时亦排除四人。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/salary.py`。
- **验证方式**：`py_compile` 通过；`systemctl restart daily-report-container` active。
- **可回滚锚点**：`salary.py.bak.satisfaction_exclude_*`。

## 2026-07-06 · 满意度导入月份优先级修复（生产）

- **做了什么**：并行导入（考勤/满意度/人工核算）改为**页面所选月份优先**于 Excel「月份」列（原逻辑 Excel 列优先，模板若带 7 月会把 6 月导入写到 7 月）；`_clean_month` 增强 Excel 日期序列解析；已将误写入的 31 条满意度从 `2026-07` 迁回 `2026-06` 并逐人重算薪酬。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/salary.py`；DB `salary_satisfaction_scores` + `monthly_salary_summary`（2026-06）。
- **验证方式**：`salary_satisfaction_scores` 仅 `2026-06` 31 条；`py_compile` + container restart OK。
- **可回滚锚点**：`salary.py.bak.month_priority_*`；满意度月份可 `UPDATE` 回 `2026-07`（不建议）。

## 2026-07-06 · 校长薪酬行展示修正（生产）

- **做了什么**：`salary.py` 校长分支：`unit_rate=None`、`performance_detail` 标注半年度不含月发；`salary_content.html` 校长行隐藏教练单价 70、课时费列显示「不计课时费」、绩效/提成列下方展示简短计算理由、弹窗标题改「薪酬构成」并补校长绩效说明。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{routes/salary.py,html/salary_content.html}`。
- **验证方式**：`grep isPrincipalRow` 生产 HTML 5 处；黑小燕 `_compute_salary_values` unit_rate=None、commission threshold_passed=false。
- **可回滚锚点**：`salary.py.bak.principal_ui_*`、`salary_content.html.bak.principal_ui_*`。

## 2026-07-06 · 薪酬页 formatPerformanceShort 热修（生产）

- **做了什么**：校长 UI 补丁漏写 `formatPerformanceShort` / `formatCommissionShort`，页面报 `Can't find variable: formatPerformanceShort` 整表空白；补全两函数（含校长半年度绩效、双门槛提成说明文案）。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/html/salary_content.html`；本地 `暂存/fix_format_short_20260706.py`。
- **验证方式**：容器内 `grep formatPerformanceShort` 2 处；函数体模板字符串完整；`health` 200；静态 HTML 无需重启。
- **可回滚锚点**：`salary_content.html.bak.format_short_*`。

## 2026-07-06 · 全站输入框只能敲一字热修（生产）

- **做了什么**：根因是 `oninput` 每次按键触发 `innerHTML` 整表重绘，输入框被销毁只能留一字。修复：`commission_report.html` 改为就地更新计算列+合计，不再 keystroke 时 `render()`；`admin_config_content.html` 个人目标数字字段改 `onchange` 且数值更新不再 `renderPersonalTargets()`。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/html/{commission_report.html,admin_config_content.html}`；本地 `暂存/fix_input_rerender_20260706.py`。
- **验证方式**：生产 grep 无 `oninput.*render`；`onStaffFieldEdit` 已注入；静态 HTML 无需重启。
- **可回滚锚点**：`*.bak.input_fix_*`。

## 2026-07-06 · 吴忠课时费单价恢复 + 绩效列补齐（生产）

- **做了什么**：`lesson_sessions.py` 恢复吴忠 50/60/70、银川 70/80/90 分叉；`salary.py` 增 `performance_pay` 列（ALTER+INSERT/UPDATE 双路径）、CSV「绩效工资」列、inactive 草稿行纳入 2026-06 重算；`salary_content.html` 表头改「绩效工资」。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/{tools/lesson_sessions.py,routes/salary.py,html/salary_content.html,data/reports.sqlite3}`；本地 `暂存/wuzhong_perf_deploy_20260706.py`、`暂存/salary_2026-06_重算后_20260706.csv`。
- **验证方式**：唐培翔 unit=50、金超=25、一中 junior=70；金超 session_fee=630；冯利宁 performance_pay=791；黑小燕=0；50 行 CSV 列之和全对齐；smoke PASS；`systemctl restart daily-report-container` active。
- **可回滚锚点**：`*.bak.wuzhong_rates_restore_20260706_153855`。

## 2026-07-06 · 总部人员移出薪酬核算（生产）

- **做了什么**：`salary.py` 增 `_is_salary_platform_staff`（总部校区 + 郭仲奇/黄泳翔/管恩惠/石曼）；重算名单、汇总 API、CSV 导出均排除；删除 `monthly_salary_summary` 既有总部行。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/salary.py`；DB 清理总部薪酬行。
- **验证方式**：`_list_active_staff` 无总部；2026-06 汇总 45 人（原 50 去 4 总部 + 1 重复口径）；`py_compile` + container restart。
- **可回滚锚点**：`salary.py.bak.exclude_platform_*`。

## 2026-07-07 · 鲸锐与国菁合作终止协议草案（本地）

- **做了什么**：核对扫描版《鲸锐&国菁篮球培训业务合作协议》关键条款，起草《终止协议》草案；明确原协议自 2026-06-30 24:00 终止，甲方仅承担经确认的截至 2026-06-30 的乙方人员费用，2026-07-01 后费用及用工/争议责任由乙方自行承担。
- **改了哪些文件 / 路径**：`/Users/sardguo/Desktop/鲸锐工作台/文档/02_方案制度与手册/国菁合作终止协议_20260707/` 下生成 `.md`、`.html`、`.docx`、`.pdf` 四份草案。
- **验证方式**：原扫描 PDF 渲染逐页核对主体、期限、费用、违约、管辖条款；`rg`/`textutil` 校验终止日期、费用边界、结算确认单等关键条款；DOCX 渲染为 5 页 PNG/PDF 并抽看首页、附件页；已 `open` HTML。
- **可回滚锚点**：本地草案文件可直接删除或按 `.md` 源稿重新生成；无生产改动。

## 2026-07-07 · 日报系统对抗式审查（只读）

- **做了什么**：按只读方式审查生产日报系统：核对现役 `daily-report-container.service`、Podman、health/deep、SQLite quick_check、systemd timers、关键 API 匿名访问、生产代码快照中的鉴权/写库/旧服务名模式；输出 P0/P1/P2 稳修清单。
- **改了哪些文件 / 路径**：新增本地报告 `暂存/日报系统对抗式审查_20260707.html`；更新 `agent_memory/progress.md`、`agent_memory/bugs.md`、本 work_log。未改生产代码。
- **验证方式**：生产 `/health` healthy；`/health/deep` success；`PRAGMA quick_check=ok`；`tools/smoke_readonly.sh` 9 项 PASS；匿名抽查确认 `/api/campus/weekly-review` 与 `/api/report-status/missing` 可访问；未执行提交类写入 exploit。
- **可回滚锚点**：本地报告和 agent_memory/work_log 本次记录可按 git diff 回退；生产无写操作、无需回滚。

## 2026-07-07 · P0/P1 权限边界修复补审（只读）

- **做了什么**：对 Cursor 已上线的 `/api/submit`、提佣入口、匿名经营 API、`monthly_archive.sh`、`smoke_test.sh` 修复做 Codex 只读复审，并在 `agent_memory/production_deployments.md` 末行填写 `verified_by=Codex`。
- **改了哪些文件 / 路径**：本地更新 `agent_memory/production_deployments.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`、本 work_log。未改生产代码。
- **验证方式**：生产 `daily-report-container` active；`/health` 200；8 个 `.bak.auth_fix_20260707_173525` 备份锚点存在；`py_compile` 通过；`tools/smoke_readonly.sh` 9 PASS；匿名 `/api/submit`、`/api/campus/weekly-review`、`/api/report-status/missing`、`/api/commission-report/aggregate`、真校长名匿名提佣提交均 401；本机 Bearer 调 weekly/missing/aggregate 均 200；`smoke_test.sh` 默认 exit 2 拒绝执行；`monthly_archive.sh` 已无 query token。
- **可回滚锚点**：生产回滚锚点为 `*.bak.auth_fix_20260707_173525`；本地审计记录可按 git diff 回退。未代做真实企微登录填报，残余 `session.unbound` 手选身份逻辑需后续确认。

## 2026-07-07 · 日报系统 P0/P1 权限边界修复（生产）

- **做了什么**：按对抗式审查清单修复生产权限：`/api/submit` 须企微 session 或本机 Bearer；提佣 `_hq_allowed` 不再把任意 session 当总部；校长提佣/预填绑定 session；`weekly-review`/`report-status/missing` 改 `requires_token=True`；`monthly_archive.sh` 去掉 query token；`smoke_test.sh` 默认拒绝执行。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/` 下 `app.py`、`routes/wecom_auth.py`、`routes/commission_report.py`、`routes/commission_prefill.py`、`routes/campus_weekly.py`、`routes/report_status.py`、`tools/monthly_archive.sh`、`tools/smoke_test.sh`；本地快照 `暂存/prod_code_review_20260707/` 同步改；`agent_memory/production_deployments.md` 追加审计行。
- **验证方式**：`systemctl restart daily-report-container` 后 `/health` 200；`tools/smoke_readonly.sh` 9 项 PASS；匿名 POST `/api/submit` → 401；匿名 `weekly-review`/`missing`/`aggregate` → 401；真校长名匿名提佣 → 401；本机 Bearer `weekly-review` → 200。
- **可回滚锚点**：生产 `*.bak.auth_fix_20260707_173525` + `systemctl restart daily-report-container`。

## 2026-07-07 · unbound 企微 session 禁止提交（生产）

- **做了什么**：按口径选项 1 收紧：`assert_staff_self()` 对 `session.unbound` 及空姓名 session 返回 403；`entry.html` 未绑定文案更新并隐藏手动选身份按钮。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/wecom_auth.py`、`html/entry.html`；本地快照同步；`agent_memory/bugs.md`、`progress.md`、`production_deployments.md`。
- **验证方式**：`py_compile` 通过；`smoke_readonly.sh` 9 PASS；`/health` 200。
- **可回滚锚点**：`*.bak.unbound_20260707_174333` + `systemctl restart daily-report-container`。

## 2026-07-07 · 提佣预填双计修复 + quality_resolve 连接泄漏（生产）

- **做了什么**：Claude 对抗式审查高危项：`commission_prefill` 校长自签单 `personal_rev` 后补 `continue`，与退费侧对齐；`quality_resolve` 全部 SQLite 连接改 `with sqlite3.connect` 上下文。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/commission_prefill.py`、`routes/quality_resolve.py`；本地快照同步；`production_deployments.md`。
- **验证方式**：`py_compile` 通过；`smoke_readonly` 9 PASS；生产 `rg` 确认 `continue` 在位。
- **可回滚锚点**：`*.bak.prefill_continue_20260707_174644`、`*.bak.conn_ctx_20260707_174644`。

## 2026-07-07 · Claude 审查中低危稳定性收尾（生产）

- **做了什么**：`list_quality_issues` limit 脏入参回落 200；`/api/quality/issues` 加 try/except；`daily_report_automation` 收集失败写结构化 ERROR 日志、配置加载失败打 warning；5 个 systemd unit `After=` 改 `daily-report-container`；部署/回滚脚本 restart 目标改正。
- **改了哪些文件 / 路径**：生产 `app.py`、`daily_report_automation.py`、`tools/deploy_jingrui_daily.sh`、`tools/rollback_jingrui_daily.sh`；`/etc/systemd/system/jingrui-{ops-alerts,daily-report-catchup,infra-watchdog,month-end-sprint,quality-nudge}.service`。
- **验证方式**：`smoke_readonly` 9 PASS；Bearer `limit=abc` 返回 200 且 issues 数组正常。
- **可回滚锚点**：`*.bak.stability_20260707_180012`；systemd `*.bak.systemd_after_20260707_180011` + `daemon-reload`。

## 2026-07-07 · systemd After 遗漏补全

- **做了什么**：`jingrui-daily-report.service` 的 `After=` 从 `daily-report.service` 改为 `daily-report-container.service`；`daemon-reload`。
- **说明**：`jingrui-daily-report.timer` 的 `Unit=jingrui-daily-report.service` 指向日报 oneshot 单元，非旧 Web 服务，无需修改。
- **验证方式**：生产 grep 无错误 `After=`；本机 Bearer E2E `limit=abc` HTTP 200、issues 200 条。
- **可回滚锚点**：`/etc/systemd/system/jingrui-daily-report.service.bak.systemd_after_20260707_181131`。

## 2026-07-07 · 企微显示名/邮箱别名匹配花名册（李教练↔李伟）

- **做了什么**：教练企微显示「李教练」、花名册「李伟」导致 unbound 无法提交。扩展 `wecom_auth.py`：登录 `_match_staff` 增加 alias、biz_mail 拼音前缀、X教练↔真名；提交 `assert_staff_self` / `_try_unbound_submit_bind` 同步放宽；session 写入 `wecom_display_name`/`alias`/`biz_mail`。
- **改了哪些文件 / 路径**：`81.70.174.77:/opt/jingrui-daily-v2/routes/wecom_auth.py`；本地草稿 `暂存/wecom_auth_fix.py`；`agent_memory/production_deployments.md`。
- **验证方式**：容器内 `_wecom_display_matches_roster_name('李教练','李伟')` True；pypinyin 装后 `liwei` 匹配；`smoke_readonly` 9 PASS；`/health` 200。
- **可回滚锚点**：`*.bak.alias_match_20260707_182256` + `systemctl restart daily-report-container`。

## 2026-07-08 · CC Switch / npm 升级失败修复（本机）

- **做了什么**：排查 CC Switch 设置页升级 Claude Code / Codex 报 `npm: command not found`；确认终端与 launchctl PATH 均有 npm，但 CC Switch 为旧进程且升级器提示 `npm whoami` 未登录不影响公开包安装。使用用户级 npm 直接完成升级，并修复本地升级/启动脚本的 PATH。
- **改了哪些文件 / 路径**：更新 `/Users/sardguo/Desktop/AI工作台/升级工具.command`、`/Users/sardguo/Desktop/AI工作台/脚本/launch_cc_switch.sh`、`agent_memory/progress.md`、`agent_memory/bugs.md`、本 work_log；全局 npm 包更新 `@anthropic-ai/claude-code` 与 `@openai/codex`。
- **验证方式**：`claude --version` 返回 `2.1.204 (Claude Code)`；`codex --version` 返回 `codex-cli 0.143.0`；`npm list -g --depth=0` 显示 `@anthropic-ai/claude-code@2.1.204`、`@openai/codex@0.143.0`；`bash -n 升级工具.command` 与 `zsh -n 脚本/launch_cc_switch.sh` 通过；已重开 CC Switch。
- **可回滚锚点**：文件改动可按 git diff 回退；如需降级可执行 `/Users/sardguo/.npm-global/bin/npm install -g @anthropic-ai/claude-code@2.1.202 @openai/codex@0.142.5`。

## 2026-07-09 · 国菁终止协议回稿修改审查（本地）

- **做了什么**：对比我方 PDF 草案与国菁回传 DOCX 净稿，检查 DOCX 是否保留修订/批注，输出合同差异和法务风险审查；结论是不建议直接签，必须退回“每日百分之五逾期违约金”和“双方所在地法院”，费用、付款期限、品牌下线和反向违约金需限缩并加付款前置条件。
- **改了哪些文件 / 路径**：新增 `/Users/sardguo/Desktop/AI工作台/暂存/国菁终止协议对比_20260709/国菁终止协议修改对比与法务审查_20260709.html`；生成抽取/对比中间文件于同目录 `tmp/` 和 PDF 页图于 `pdf_pages/`；新增 OB 摘要 `Obsidian知识库/鲸锐体育/文档/国菁终止协议回稿修改审查.md`；更新 `Obsidian知识库/首页.md`、`Obsidian知识库/鲸锐体育/业务记忆总索引.md`、`agent_memory/progress.md`、本 work_log。
- **验证方式**：DOCX XML 检查 `w:ins/w:del/w:commentReference/w:moveFrom/w:moveTo` 均为 0；`pdftotext -layout` 抽取 PDF，Python 解析 DOCX `word/document.xml` 抽取可见文本并生成统一 diff；HTML 通过基础解析检查并已 `open` 浏览器查看；`rg` 复核关键差异关键词。
- **可回滚锚点**：本地新增报告目录、OB 摘要和 agent_memory/work_log 记录可按 git diff 删除或回退；原 PDF/DOCX 未修改；无生产改动。

## 2026-07-09 · 国菁终止协议签署版（本地）

- **做了什么**：按用户最终口径生成签署版：只采纳国菁回稿中“结算金额调整为 80,700 元”和“增加 2026-07-31 前付款”两项，其余回稿改动全部恢复我方原稿；删除内部审阅说明，输出可发对方签字盖章的 HTML/DOCX/PDF。
- **改了哪些文件 / 路径**：新增 `/Users/sardguo/Desktop/鲸锐工作台/文档/02_方案制度与手册/国菁合作终止协议_20260709_签署版/鲸锐国菁篮球培训业务合作终止协议_签署版_20260709.{html,docx,pdf}`；临时校验文件和 PDF 页图在 `/Users/sardguo/Desktop/AI工作台/暂存/国菁终止协议签署版_20260709/`；更新 `agent_memory/progress.md`、`Obsidian知识库/鲸锐体育/文档/国菁终止协议回稿修改审查.md`、本 work_log。
- **验证方式**：DOCX、PDF、HTML 均抽取文本反查；确认保留 `5,000`、`每日万分之五`、`甲方所在地`，确认未出现 `10,000/10000`、`每日百分之五`、`双方所在地`、`4.3`、`即时下线`、`乙方方`、`第一季度第二季度`；PDF 5 页 A4，已渲染 PNG 检查第 4 页金额/付款时间和第 5 页签字页；已 `open` PDF。
- **可回滚锚点**：删除签署版目录即可回滚本次成品；原国菁 DOCX 和我方原 PDF 均未修改；无生产改动。

## 2026-07-10 · 日报系统生产只读巡检

- **做了什么**：按交接规约对鲸锐日报生产系统做一轮只读巡检，核对现役 Web service、Podman 容器、内外网健康、只读 smoke、SQLite 完整性、三个定时任务最近执行结果和近 24 小时 warning 日志；未触发重启、任务执行或数据写入。
- **改了哪些文件 / 路径**：仅更新本地 `agent_memory/SYNC.md`、`agent_memory/progress.md` 和本 work_log；生产环境无文件改动。
- **验证方式**：`daily-report-container.service` active；`jingrui-daily-prod` Up；公网 `/health` 200，`summary.html`、`entry.html` 200；`tools/smoke_readonly.sh` 9 PASS；`sqlite3 data/reports.sqlite3 'PRAGMA quick_check;'` 返回 `ok`；质量巡检、日报推送、补偿检查最近一次均 `status=0/SUCCESS`。
- **可回滚锚点**：无生产改动、无需生产回滚；本地三处记录可按 git diff 回退。

## 2026-07-10 · 新员工日报花名册异常定位（只读）

- **做了什么**：只读核对实验二小林雪、湖畔尹涵宇的生产人员记录、企微映射、提交日志和绑定代码；确认两人均已写入 `staff_members` 且状态/角色/需日报字段正常，但旧 `roster.json` 不含两人，`staff_wecom_map` 也无映射。根因是 `_load_roster_flat()` 在旧 JSON 非空时完全跳过数据库，造成后台人员管理与企微提交花名册双真源。
- **改了哪些文件 / 路径**：仅更新本地 `agent_memory/bugs.md`、`agent_memory/progress.md` 和本 work_log；生产环境无改动。
- **验证方式**：生产 SQLite 定向查询两人记录；解析 `/opt/jingrui-daily-v2/roster.json` 确认目标命中为 0；查询 `staff_wecom_map` 目标命中为 0；阅读 `routes/wecom_auth.py::_load_roster_flat()` 与 `_match_staff()`；日志确认尹涵宇相关请求出现 403。
- **可回滚锚点**：无生产改动；本地三处记录可按 git diff 回退。

## 2026-07-10 · 日报系统真源对抗式审查（只读）

- **做了什么**：围绕“新数据已写入但运行时仍读取旧文件/旧库/旧缓存”对生产日报系统做全量对抗式审查；按真实 systemd `ExecStart` 覆盖 Web、日报推送、经营预警、小麦/企微同步、系统备份、周验证和月度归档。确认人员、企微映射/session、目标双库、校区/校长/别名、备份、归档和推送配置共 11 项问题，并形成统一真源架构和分阶段实施门禁。
- **改了哪些文件 / 路径**：新增 `暂存/日报系统真源对抗式审查_20260710/日报系统真源对抗式审查_20260710.html`、`Cursor统一实施任务书_20260710.md`；新增 OB 摘要 `Obsidian知识库/鲸锐体育/日报系统/日报系统真源对抗式审查.md` 并更新首页、业务总索引、日报系统索引；更新 `agent_memory/bugs.md`、`progress.md` 和本 work_log。生产环境无改动。
- **验证方式**：生产 SQLite 只读差异、现役 systemd 单元核对、源码临时快照静态扫描、最新备份目录实查；HTML 敏感词扫描无凭证字面值，macOS `open` 已打开；浏览器自动截图因当前浏览器控制运行时未暴露而未执行。
- **可回滚锚点**：无生产改动；删除本地审查目录和 OB 摘要、按 git diff 回退索引/agent_memory/work_log 即可。生产临时源码快照仅在 `/tmp/jingrui-daily-audit-20260710.LAsMSf`，审查结束后删除。

## 2026-07-10 · 日报系统真源治理 Codex 独立复审（未通过）

- **做了什么**：对 Cursor 已部署的真源统一补丁做非执行方只读复审；复核生产代码、路由默认鉴权、人员/企微运行时、四张目标相关表部署前后 hash、夜报校长来源、双库备份、webhook 消费链、启动 fallback、truth audit 和 12:01 重启日志。结论为基础门禁通过但存在 3 个 P0 + 2 个 P1 阻断，未填写 `verified_by`。
- **改了哪些文件 / 路径**：新增 `暂存/truth_sources_20260710/Codex独立复审阻断单_20260710.{html,md}`；更新 `agent_memory/SYNC.md`、`agent_memory/progress.md`、`agent_memory/bugs.md`、`agent_memory/production_deployments.md` 和本 work_log。生产环境无文件、数据或服务改动。
- **验证方式**：生产 service active、health 200、`tools/smoke_readonly.sh` 10 PASS；林雪/尹涵宇在 `staff_members` 为 active 且企微运行时花名册各命中 1 条；`campus_targets`、`personal_targets`、`target_change_log`、`target_month_locks` 与部署前备份条数/hash 全等；夜报 8 名校长与独立 active staff 查询完全一致；实查平台权限新增 3 名非总部人员且 1 名不在职 break-glass 仍放行；确认 inventory body 冒名、app 仍读 config webhook、secure env 未备份、旧文件 fallback 与 audit 误豁免。
- **可回滚锚点**：生产未改、无需生产回滚；本地审计报告和 agent_memory/work_log 记录可按 git diff 回退。部署原回滚锚点仍为 `backups/truth_sources_20260710_120045/` 与 `app.py.bak.truth_sources_20260710_120045`。

## 2026-07-10 · 日报系统真源治理 Codex 二次复审（3 过 2 待修）

- **做了什么**：对 Cursor 12:43 热修做非执行方只读复审，逐项核对平台权限、inventory session/岗位/校区链、app webhook 消费、config/secure/系统备份、bootstrap 与 roster fallback、truth audit 及负向变异。结论：P0-1、P0-3、P1-1 通过；P0-2、P1-2 未闭环，`verified_by` 继续留空。
- **改了哪些文件 / 路径**：新增 `暂存/truth_sources_20260710/Codex二次复审_20260710.{html,md}`；更新 `agent_memory/SYNC.md`、`progress.md`、`bugs.md`、`production_deployments.md`、Obsidian 日报系统审计摘要和本 work_log。生产环境无改动。
- **验证方式**：生产 6 个关键文件与本地补丁 SHA-256 完全一致；平台权限 4 人，非总部非 break-glass=0、不在职 break-glass=0；config 无 webhook key 且为 600，secure env 及最新备份副本均为 600；双库 quick_check=ok；四张目标相关表与部署前备份 hash 全等；health 200、smoke 10 PASS。负向变异确认：移除 inventory `close_period` 或 `submit_check` 真实守卫后，现有 audit 均无法检测。
- **可回滚锚点**：生产未改、无需生产回滚；本地复审文档和记录可按 git diff 回退。热修生产回滚锚点以 deployments 末条 `app.py.bak.codex_blockfix_*` 为准。

## 2026-07-10 · 日报系统真源治理 Codex 三次复审（仅 P1-2 未闭环）

- **做了什么**：对 Cursor 第三轮 inventory/audit 热修做只读复审。确认 P0-2 平台代办豁免已删除，校长三条写路径绑定本人+本校区；对 audit 运行自带回归和四个独立负向变异，确认其 AST 仅用于定位函数，实际仍以源码字符串判断 helper，四项权限回归均可漏报，因此暂不填写 `verified_by`。
- **改了哪些文件 / 路径**：新增 `暂存/truth_sources_20260710/Codex三次复审_20260710.{html,md}`；更新 `agent_memory/SYNC.md`、`progress.md`、`bugs.md`、`production_deployments.md`、Obsidian 审计摘要和本 work_log。生产环境无改动。
- **验证方式**：生产 inventory/audit 与本地补丁 SHA-256 一致；audit 当前 failures=[] 且自带 regression_self_tests=[]；独立变异“注释 close 守卫、注释 submit 守卫、删除 approve 角色校验、删除 open_period 角色校验”均未被 `_inventory_guard_failures` 检出；health 200、smoke 10 PASS、最新备份双库 quick_check=ok、config/secure env 权限 600、四张目标表无漂移、两名新人运行时花名册命中。
- **可回滚锚点**：生产未改、无需生产回滚；第三轮生产锚点 `routes/inventory.py.bak.codex_round3_*` 已确认存在；本地审计记录可按 git diff 回退。

## 2026-07-10 · 日报系统真源治理 Codex 四次复审签署（通过）

- **做了什么**：对 Cursor 第四轮 audit/inventory 热修做最终只读复审，确认 inventory 八个写 handler 按真实 `ast.Call` 校验授权 helper，approve/open 使用统一 actor 守卫；独立执行五类权限负向变异和 mutation no-op 测试，全部按预期失败。已在 `production_deployments.md` 末条填写 `verified_by=Codex`。
- **改了哪些文件 / 路径**：新增 `暂存/truth_sources_20260710/Codex四次复审签署_20260710.{html,md}`；更新 `agent_memory/SYNC.md`、`progress.md`、`bugs.md`、`production_deployments.md`、Obsidian 审计摘要和本 work_log。生产环境无改动。
- **验证方式**：生产与本地 inventory/audit SHA-256 一致；生产 audit failures=[]、自带 regression_self_tests=[]；Codex 独立 close/submit/approve/open/principal bypass 五类变异 5/5 检出，mutation no-op 返回明确错误；service active、health 200、smoke 10 PASS、双库 quick_check=ok、第四轮两个回滚锚点存在、四张目标相关表 hash 无漂移、两类平台误放行均为 0、两名新人运行时花名册命中。
- **可回滚锚点**：生产未改、无需生产回滚；第四轮生产锚点 `inventory.py.bak.codex_round4_20260710_130200`、`audit_truth_sources.py.bak.codex_round4_20260710_130200` 已确认存在；本地签署报告与记录可按 git diff 回退。
