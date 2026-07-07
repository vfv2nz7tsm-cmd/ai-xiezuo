# 脚本

一次性小工具与生产部署脚本。**生产真源：** `81.70.174.77:/opt/jingrui-daily-v2`。

新 **jingrui_** 部署脚本 → `jingrui_deploy/`；日报本地工具 → `jingrui_daily/`；营销周报 → `marketing/`。

**回归夹具：** [`fixtures/`](./fixtures/README.md) — 五工具 sample 真源；产出仍写 `暂存/`。

---

## Cursor 冲刺工具（本地 · 详表）

| # | 工具 | 说明文档 | 一行命令 |
|---|------|----------|----------|
| 1 | 课节明细催办包 | [jingrui_daily/README.md](./jingrui_daily/README.md) | `python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py` |
| 2 | AI 工作台断链巡检 | [audit_ai_workbench_links.md](./audit_ai_workbench_links.md) | `python3 脚本/audit_ai_workbench_links.py` |
| 3 | 短视频周报录入 | [marketing/README.md](./marketing/README.md) | `python3 脚本/marketing/short_video_weekly_intake.py` |
| 4 | 小麦课包预检 | [xiaomai_course_package_preflight.md](./xiaomai_course_package_preflight.md) | `python3 脚本/xiaomai_course_package_preflight.py --generate-sample` |
| 5 | Obsidian 专项巡检 | [audit_obsidian_vault.md](./audit_obsidian_vault.md) | `python3 脚本/audit_obsidian_vault.py` |

**一键 Smoke（1–4 + 静态 UI 补丁）：** `bash 暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`  
**质量门禁：** `bash 脚本/quality_gates/run_all_local_checks.sh`  
**验收总控台：** `暂存/Cursor冲刺成果验收_20260701/report.html`

**工具 1 输入：** 默认 `脚本/fixtures/lesson_sessions/missing_lesson_sessions_input.csv`；真实生产只读导出用 `--input 暂存/missing_lesson_sessions_input.csv`。

每个工具的完整说明均包含：**用途 · 输入格式 · 输出目录 · 运行命令 · 样例 · 风险边界 · 不能做什么**。

---

## 子目录 README

| 目录 | README |
|------|--------|
| `jingrui_deploy/` | [README](./jingrui_deploy/README.md) — 生产部署 / 鉴权热修复 |
| `jingrui_daily/` | [README](./jingrui_daily/README.md) — 课节明细催办（本地） |
| `marketing/` | [README](./marketing/README.md) — 短视频周报录入 |
| `patches/` | [README](./patches/README.md) — 本地 HTML/JS patch 生成 |
| `excel_tools/` | [README](./excel_tools/README.md) — Excel / OB 采集表 |
| `pdf_tools/` | [README](./pdf_tools/README.md) — PDF 抽取 / OCR 样例 |
| `browser_tools/` | [README](./browser_tools/README.md) — Playwright HTML 校验 |
| `office_tools/` | [README](./office_tools/README.md) — Office 环境自检 |
| `日报归档/` | [README](./日报归档/README.md) — 生产月度归档 |
| `40天宣传生图提示词_20260526/` | [README](./40天宣传生图提示词_20260526/README.md) — 历史活动批次 |

---

## 根目录 · AI 工作台治理

### audit_ai_workbench_links.py

→ **完整说明：** [audit_ai_workbench_links.md](./audit_ai_workbench_links.md)

| 项 | 摘要 |
|----|------|
| 用途 | 只读扫描工作台 + OB 断链、Lexar 旧真源、Wiki 坏链 |
| 输入 | 无（自动扫 md） |
| 输出 | `暂存/AI工作台巡检_YYYYMMDD/` |
| 不能做什么 | 不自动修文件；不扫生产 |

### audit_obsidian_vault.py

→ **完整说明：** [audit_obsidian_vault.md](./audit_obsidian_vault.md)

| 项 | 摘要 |
|----|------|
| 用途 | OB 孤立笔记、frontmatter/文件名规约、成品路径断链 |
| 输入 | 无（仅 `Obsidian知识库/`） |
| 输出 | `暂存/Obsidian巡检_YYYYMMDD/` |
| 不能做什么 | 不挂索引、不重命名笔记 |

### apply_workbench_link_fixes.py

| 项 | 说明 |
|----|------|
| 用途 | 按巡检结果批量修复已知断链（活跃文档） |
| 输入 | 内置修复规则（不读生产） |
| 输出 | 直接改工作区内 md/html |
| 运行 | `python3 脚本/apply_workbench_link_fixes.py` |
| 风险 | **会写文件**；不碰 `archive/`、`记忆备份/`、`暂存/归档/`；改前建议 git diff |
| 不能做什么 | 不修复鲸锐工作台未归位文件；不碰生产 |

### cleanup_ai_workbench.sh

| 项 | 说明 |
|----|------|
| 用途 | 删除 `__pycache__`、`.DS_Store`、重复巡检目录、可选 `node_modules` |
| 输入 | 无 |
| 输出 | 终端摘要 |
| 运行 | `bash 脚本/cleanup_ai_workbench.sh --node-modules` |
| 风险 | **会删缓存**；`--dry-run` 预览；不删 HTML 成品与 `归档/` |
| 不能做什么 | 不删 `暂存/` 下 HTML 报告与归档成品 |

---

## 根目录 · Cursor Worker / 远程

| 脚本 | 用途 | 运行 | 风险 |
|------|------|------|------|
| `start_cursor_remote_worker.sh` | 启动 Cursor CLI Worker | `bash 脚本/start_cursor_remote_worker.sh` | 需已 `agent login`；未登录会打开浏览器 |
| `install_cursor_worker_launchagent.sh` | 开机自启 Worker | `bash 脚本/install_cursor_worker_launchagent.sh` | 写 `~/Library/LaunchAgents/` |
| `uninstall_cursor_worker_launchagent.sh` | 卸载自启 | `bash 脚本/uninstall_cursor_worker_launchagent.sh` | 删 plist |
| `cursor_worker_status.sh` | 终端查看 agent/launchd/进程/日志 | `bash 脚本/cursor_worker_status.sh` | 只读 |
| `cursor_worker_health_report.sh` | 生成健康 HTML + 修复卡片 | `bash 脚本/cursor_worker_health_report.sh` | 只读；不输出 token/账号 |
| `launch_cursor_with_cdp.sh` | 以 CDP 9222 启动 Cursor（CursorRemote） | 先 Cmd+Q 退出 Cursor 再运行 | 本机 GUI |
| `launch_cc_switch.sh` | 带完整 PATH 启动 CC Switch | `bash 脚本/launch_cc_switch.sh` | 本机 |

---

## 根目录 · 小麦 / 财务对账

### xiaomai_course_package_preflight.py

→ **完整说明：** [xiaomai_course_package_preflight.md](./xiaomai_course_package_preflight.md)

| 项 | 摘要 |
|----|------|
| 用途 | 课包 xlsx/csv 导入前预检 |
| 输出 | `暂存/小麦课包预检_YYYYMMDD/` |
| 退出码 | 默认 exit 0（有报告即可）；`--strict` 时 error→exit 2 |
| 不能做什么 | 不上传生产、不调小麦 API |

### compare_budget_workbooks_20260630.py

| 项 | 说明 |
|----|------|
| 用途 | 对比两版「体育26年预算表」差异 |
| 输入 | 脚本内 `OLD_PATH` / `NEW_PATH`（改路径或复制脚本） |
| 输出 | `暂存/体育26年预算表差异分析_20260630/` |
| 运行 | `python3 脚本/compare_budget_workbooks_20260630.py` |
| 风险 | 只读 xlsx；含经营数据，勿外传 |

### compare_profit_workbooks_20260630.py

| 项 | 说明 |
|----|------|
| 用途 | 对比「体培累计净利润」两版 workbook |
| 输入 | 脚本内路径常量 |
| 输出 | `暂存/体培累计净利润差异分析_20260630/` |
| 运行 | `python3 脚本/compare_profit_workbooks_20260630.py` |
| 风险 | 只读；含财务数据 |

---

## 根目录 · 薪酬试算（敏感）

### export_salary_with_performance_20260701.py

| 项 | 说明 |
|----|------|
| 用途 | 从生产 DB 导出含绩效分项的薪酬 JSON |
| 输入 | 生产 `/opt/jingrui-daily-v2`（须在服务器或挂载同路径） |
| 输出 | stdout JSON 或重定向文件 |
| 运行 | 生产：`python3 export_salary_with_performance_20260701.py` |
| 风险 | **读生产库**；含个人薪酬；禁止进 git/OB 正文 |

### generate_salary_report_20260701.py

| 项 | 说明 |
|----|------|
| 用途 | 从薪酬 JSON 生成 HTML 报告 |
| 输入 | `salary_2026-06*.json` |
| 输出 | 同目录 HTML |
| 运行 | `python3 脚本/generate_salary_report_20260701.py 暂存/.../salary.json` |
| 风险 | 脱敏后再分享；勿提交含姓名应发的 JSON |

---

## 根目录 · 营销 / 短视频

### merge_short_video_weekly_20260628.py

| 项 | 说明 |
|----|------|
| 用途 | 合并多校区短视频直播周报 CSV → 总汇总 HTML/Excel |
| 输入 | `~/Desktop/鲸锐工作台/营销/` 下 `校区汇总_*.csv`、`账号明细_*.csv` |
| 输出 | 鲸锐工作台营销目录或 `暂存/`（见脚本常量） |
| 运行 | `python3 脚本/merge_short_video_weekly_20260628.py` |
| 上游 | [marketing/short_video_weekly_intake.py](./marketing/README.md) |
| 不能做什么 | 不读 intake 的 `input_accounts.csv` 格式，需字段映射 |

---

## 根目录 · 数据整理 / 问卷（历史批次）

| 脚本 | 用途 | 风险 |
|------|------|------|
| `build_attendance_template.py` | 生成考勤基础数据 Excel/HTML | 只写本地 |
| `fill_live_questionnaire.py` | 直播课前问卷填充 | 改指定 xlsx |
| `format_live_questionnaire.py` | 问卷格式化 | 改指定文件 |
| `finalize_data1_actual_reclass.py` | DATA1 素材实际分类二轮 | 路径写死 Lexar/DATA1 |
| `finalize_data1_material_second_pass.py` | DATA1 素材二轮整理 | 同上 |
| `40天宣传生图提示词_20260526/generate_prompts.py` | 校庆宣传生图提示词批次 | 一次性活动；路径写死 |

---

## 根目录 · 基础设施 / 同步

| 脚本 | 用途 | 风险 |
|------|------|------|
| `dnspod_jrsport_a_records.sh` | 腾讯云 DNSPod 创建 jrsport.cn A 记录 | **需 API 密钥**；改 DNS |
| `set_icp_footer.sh` | 更新 footer.js ICP 号 | `ALLOW_PROD=1` 可写生产 |
| `setup_git_remote.sh` | 创建 GitHub/Gitee 远程并推送 | **需 token**；改 git remote |
| `sync_ai_memory_mirror.sh` | 桌面 agent_memory → Lexar 镜像 | 默认不主动跑；外置盘备份用 |
| `sync_lexar_offline_queue.sh` | 兼容入口 → 同上 | 同上 |
| `fix_report_goal_widget.js` | 生产 report_goal_widget token 热修 | **写生产** `/opt/jingrui-daily-v2` |

---

## 打扫纪律

任务收尾：`bash 脚本/cleanup_ai_workbench.sh --node-modules` · 详见 `暂存/README.md`
