# Cursor work_log

## 2026-07-07 · 三工具交接纪律落地

- **做了什么**：解决「过期 progress / 三份 work_log / 无 commit / 部署与文档脱节」— 建 `SYNC.md`（开任务先读）、`production_deployments.md`（生产审计链，补录 7/3–7/7）、`sync_agent_context.sh`（镜像 AGENTS + 生成 work_log_index + 新鲜度）；更新 AGENTS §6/§7.3、context.md、progress、Cursor rule；HTML `暂存/三工具交接纪律_20260707.html`。
- **改了哪些文件 / 路径**：`agent_memory/{SYNC,production_deployments,work_log_index}.md`、`脚本/sync_agent_context.sh`、`AGENTS.md`、`agent_memory/context.md`、`agent_memory/progress.md`、`.cursor/rules/jingrui-workspace.mdc`、`02-AI上下文包/AGENTS.md`（脚本镜像）
- **验证方式**：`bash 脚本/sync_agent_context.sh` 成功；git 未提交 173 项（已标为需整理）；`open` HTML 成品
- **可回滚锚点**：删除新增 agent_memory 三文件 + 脚本；AGENTS/context 用 git checkout

## 2026-07-07 · AGENTS.md §2 现役服务真值

- **做了什么**：规约真源 `AGENTS.md` §2.1/2.2/2.5 更新：`daily-report-container` 为现役 Web，旧 `daily-report.service` 标注停用；只读检查命令与 quality_monitor 说明同步。
- **改了哪些文件 / 路径**：`AGENTS.md`
- **验证方式**：与 `progress.md`、`cursor-business-context.md` 及 7/7 生产 SSH 核对一致。
- **可回滚锚点**：`git checkout -- AGENTS.md`

## 2026-07-07 · 文档真值刷新 + quality_monitor 修复

- **做了什么**：① 刷新 `agent_memory/progress.md`、`02-AI上下文包/cursor-business-context.md`、`00-每日入口/今日任务看板.md` 到 2026-07-07 生产真值（现役 container、6 月薪酬/课节/提佣待办）；② 生产修复 `jingrui-daily-quality-monitor.service` 连续失败。
- **改了哪些文件 / 路径**：
  - 本地：`agent_memory/progress.md`、`02-AI上下文包/cursor-business-context.md`、`00-每日入口/今日任务看板.md`
  - 生产：`/etc/systemd/system/jingrui-daily-quality-monitor.service`（增 `Environment=PYTHONPATH=/opt/jingrui-daily-v2`，`After=daily-report-container.service`）
- **验证方式**：
  - `systemctl daemon-reload && systemctl start jingrui-daily-quality-monitor` → exit 0/SUCCESS
  - journal 输出 `success: true, health_ok: true, submission_ok: true`
  - `logs/quality_monitor.log` 末行 2026-07-07 14:22:17 success
- **可回滚锚点**：`/etc/systemd/system/jingrui-daily-quality-monitor.service.bak.pythonpath_20260707_142500`；`systemctl daemon-reload`

## 2026-07-07 · 全面状态核对（生产 + 本地记忆交叉验证）

- **做了什么**：应用户要求做一轮彻底核对，覆盖生产 SSH 只读、DB 实查、work_log/progress/git 交叉验证；澄清现役运行时、6 月业务数据真值、文档滞后项。
- **改了哪些文件 / 路径**：新增 `/Users/sardguo/Desktop/AI工作台/暂存/全面状态核对_20260707.html`；本 work_log 条目。生产无写操作。
- **验证方式**：
  - 生产：`daily-report-container` active · Podman Up · `curl /health` 200 · `smoke_test.sh` PASS · 公网 jrsport.cn/health 200
  - DB：6 月薪酬 45 draft 合计 221135.27 · 满意度 31 条 · 有课节无明细 38/358 · 7 月提佣 0 提交
  - 本地：git 165 项未提交 · progress/看板/context 滞后确认
  - 已 `open` 浏览器打开 HTML 成品
- **可回滚锚点**：删除 HTML 即可；无生产改动。
- **关键发现**：① 现役是 `daily-report-container`（Podman），非文档写的 `daily-report.service`；② `jingrui-daily-quality-monitor` 因 PYTHONPATH 连续失败；③ 课节明细薪酬卡点应为 38 条（lessons>0），非 progress 写的 283。

## 2026-07-03 · 修复两个 P1（薪酬只读接口鉴权 + 配置中心加载静默重写目标库）

- **做了什么**：按 Claude/Codex 审计交接，作为执行手在生产 `81.70.174.77:/opt/jingrui-daily-v2`（端口 8898）修复两个 P1。
  - **P1-1 薪酬/config 只读 GET 裸奔**：给 `/api/salary/summary`、`/api/salary/export`、`/api/salary/precheck`、`/api/salary/manual-deductions`、`/api/salary/manual-payroll-diffs` 五个 GET 加 `required_role="platform_console"`；`/api/admin/config` 的 GET 分支加同款鉴权（POST 早已有）。`/api/salary/preview`、`/api/salary/session-fee-detail` 保持不加角色，靠已有 `_assert_self_or_console` 让员工只查本人。为不误伤 smoke_test/cron，`role_ok()` 增加：本机内部令牌（`_internal_token_ok()`，localhost+Bearer）视为已授权。
  - **P1-2 配置中心加载静默重写目标库**：删除 `admin_config_content.html` 中 `loadPersonalTargetsFromApi()` 里"在职人数 ≠ 目标条数就自动调 align-roster"的加载期自动触发块（align-roster 后端是 DELETE 整月个人目标再重建，会清掉不在花名册的人）。保留手动「按花名册重建」按钮 `syncPersonalRosterBtn`（带 confirm）。加载改为纯读取展示。
- **改了哪些文件 / 路径**：生产 `app.py`（`role_ok` + `/api/admin/config` GET 鉴权）、`routes/salary.py`（5 个 GET 加角色）、`html/admin_config_content.html`（删自动 align 块）。本地编辑副本 `暂存/p1_fix_20260703/`。
- **验证方式**（均在生产 8898 实测）：
  - 内部 Bearer 令牌：`/api/admin/config`→200(18KB)、`/api/salary/summary`→200(535KB)。
  - 匿名：`/api/admin/config`、`/api/salary/export`→401。
  - 伪造非 console 企微 session（name=卜涛，platform_console=false，HMAC 真签名）：`summary`/`export`/`admin/config`→403；`preview` 查本人卜涛→200；查他人常浩→403。
  - 部署 HTML 复查：`cur !== active` 自动块 0 处；手动按钮/align 函数仍在。
  - `bash tools/smoke_test.sh` 通过（注：smoke 读取的 token 路径 `/opt/.../internal_api.json` 已失效，真 token 在 `secure/internal_api.json`，故 smoke 的 Bearer 调用本就全 401，与本次改动无关）。
  - `curl /health` ×2 稳定，serving pid 不变。
- **可回滚锚点**：`/opt/jingrui-daily-v2/app.py.bak.p1auth_20260703_152243`、`routes/salary.py.bak.p1auth_20260703_152243`、`html/admin_config_content.html.bak.p1align_20260703_152243`；回滚后重启现役运行时（见下）。
- **运行时残留风险（本次副作用暴露，非本次引入）**：生产同时存在两套运行时——systemd `daily-report`（disabled，但会 restart-loop）与 podman 容器 `jingrui-daily-prod`（host 网络，绑同一 8898）。二者共用同一份宿主机代码目录。本次 `podman restart` 后容器让出端口、flapping 的 systemd 抢占成功，现由 **systemd daily-report** 提供服务并已加载新代码（pid 稳定）。建议后续择一收敛为单一运行时（否则重启/开机后谁服务不确定）。**未擅自改 boot/runtime 配置**。
- **未做（留给用户拍板的数据坑）**：① 6 月 9 人草稿旧公式金额（发薪前需在薪酬页点"重新计算"复核）；② 6 月满意度 0 条导入，全员绩效被砍 10% 权重（发薪前导入 或 决定改"缺满意度按满分/剔除权重"——涉及真钱，未擅改）；③ 13 人营收目标为 0（需在配置中心补目标）。目标库真源是 `/opt/jingrui-daily-v2/jingrui.db`，`data/` 下同名 0 字节文件为弃置。

## 2026-07-03（续）· 处理三个数据坑（用户拍板后）

- **核实**：生产实测——满意度 `salary_satisfaction_scores` 2026-06 = 0 条；6 月薪酬草稿 49 条全 `draft`（无 confirmed，重算安全）；`jingrui.db` 6 月个人目标 45 条、其中 13 条 revenue=0。13 条里真正吃月度加权绩效的**只有 3 个 monthly 教练**：赵梦超(一中)、刘正楠(中海环宇)、潘晓峰(湖畔)（均 perf_sal=1050，且 revenue+consume 目标都为 0）。其余 10 人为实习生/总部管理/校长半年度，不进月度加权绩效，target=0 不影响其发薪。
- **用户决定**：#2 满意度→等审计监察部按模板打真分再导入重算（wait_import）；#3 这 3 人→本月不参与营收/消课考核，绩效=满意度得分/100×基数（sat_only）。
- **坑#3 已修（代码）**：`routes/salary.py` 的 `_compute_weighted_performance` 增加——教练 `rev_target<=0 且 consume_target<=0` → `weighted_rate=sat_rate`（满意度归一到100%），并加 `assessment_scope` 字段；教务对称处理 `rev_target<=0`→sat_only。只在"该维度无目标"时触发，不影响仅缺单一维度者（如马翱斌 rev0.5/cons0 仍 full）。
- **改了哪些文件**：生产 `routes/salary.py`（本地副本 `暂存/p1_fix_20260703/salary.py`，已含前述 P1 鉴权改动）。
- **验证方式**：本地+服务器 `py_compile` 通过；DB 查询确认新规则命中集**恰为这 3 人**；服务器直接 import `_compute_weighted_performance` 单测：both0+sat90→0.9/satisfaction_only、both0+satNone→0.0、normal(2.8/3.0)+sat90→0.99/full、rev0.5+cons0→0.44/full（不误伤）；线上 preview 赵梦超 `scope=satisfaction_only,weighted=0,fixed_perf=0`（因满意度未导入）；`systemctl restart daily-report` + `curl /health` OK；smoke 通过。
- **可回滚锚点**：`routes/salary.py.bak.perfnotarget_20260703_153758`；回滚后 `systemctl restart daily-report`。
- **money-safety**：本次代码部署**不动任何已发金额**（草稿全 draft，且最终值只在满意度导入后重算时才变）。
- **仍待办（阻塞在审计监察部打分）**：#2 导入 6 月满意度分（导入为 month=2026-06）；#1 满意度导入后在薪酬页点"重新计算"跑全量 → 复核 49 条草稿 → 出核对表。**#1 必须在 #2 之后**。
- **运行时提醒（续）**：本次改动经 `systemctl restart daily-report` 生效，当前由 systemd `daily-report` 服务（podman 容器 `jingrui-daily-prod` 已被顶下线）。双运行时收敛仍是待办。

## 2026-07-03（续）· 小麦「学生课时账户」官方余额接入

- **做了什么**：接入小麦新接口 `open.listStudentClassHourInfo`，将学生课时账户官方余额纳入小麦经营中台。新增官方课时账户同步表，续费低余额提醒与课时库存核算优先使用小麦官方剩余课时/剩余金额；旧 Excel/估算库存只作为兜底。
- **改了哪些文件 / 路径**：生产 `tools/xiaomai_sync.py`（新增 `xiaomai_hour_accounts` 表、`sync_hour_accounts`、`--max-hour-account-students` 测试参数）、`routes/xiaomai_ops.py`（新增官方库存汇总与低余额预警）、`html/xiaomai_dashboard_content.html`（库存/续费 UI 改为官方口径优先）。本地补丁在 `暂存/audit_20260703/*hour_accounts_20260703*`。
- **验证方式**：生产先用小麦真实学生实调接口成功；部署后 `python3 -m py_compile tools/xiaomai_sync.py routes/xiaomai_ops.py` 通过；`systemctl restart daily-report` 后 `/health` 正常；`tools/smoke_test.sh` 跑完（既有 internal_api.json 路径告警仍存在，不是本次引入）；小范围同步 `--max-pages 1 --max-hour-account-students 3` 成功，`xiaomai_hour_accounts` 写入 3 个账户、3 名学生、官方剩余 105 课时、剩余金额 8827.43；直接调用 `_hour_account_inventory()` 返回 `available=true`。
- **可回滚锚点**：`tools/xiaomai_sync.py.bak.hour_accounts_*`、`tools/xiaomai_sync.py.bak.sql_comment_*`、`routes/xiaomai_ops.py.bak.hour_accounts_*`、`html/xiaomai_dashboard_content.html.bak.hour_accounts_*`；回滚后执行 `systemctl restart daily-report`。
- **后续状态**：已启动生产后台全量同步 `logs/xiaomai_hour_accounts_full_20260703_164238.log`（PID 3426208），预计跑完后看板库存从抽样数据扩展为全公司官方余额。

## 2026-07-04 · 一中校区 6月课时费补填清单

- **做了什么**：根据一中校区反馈，核对生产 2026-06 薪酬实时 API 与日报 `lesson_sessions`，整理卜涛、张强龙、常浩、冯利宁、陆少伟的课时费差额根因与补填清单；生成可浏览 HTML 给校区/人事照单处理。
- **改了哪些文件 / 路径**：新增 `/Users/sardguo/Desktop/AI工作台/暂存/一中课时费补填清单_20260704/index.html`。未修改生产数据。
- **验证方式**：生产查询确认卜涛/张强龙存在 `lessons>0` 但 `lesson_sessions` 为空的漏填日期；实时 API 对照课节与课时费；本地校验 HTML 文件存在、大小 12842 字节，关键姓名/日期/差额均存在；已执行 `open` 打开浏览器成品。
- **可回滚锚点**：删除上述 HTML 目录即可；生产无改动无需回滚。

## 2026-07-05 · 修复企微扫码登录 invalid state（管恩惠/总控台）

- **做了什么**：排查管恩惠扫码登录报 `{"success":false,"error":"invalid state"}`。根因：QR 扫码 OAuth 仅依赖浏览器 cookie 校验 state，Safari 扫码回调时常丢失/被覆盖 cookie（连点登录、双开 login-url、刷新二维码后重扫旧码）。修复：① `routes/wecom_auth.py` 新增 SQLite 表 `oauth_pending_states`，QR 登录时服务端存 state→redirect_state，callback 优先服务端校验，cookie 仅作兼容；invalid state 改为 302 回 entry/summary 并带中文 wecom_error，不再裸 JSON。② `summary.html` 登录 fetch 加 `credentials:'include'` 且防连点。
- **改了哪些文件**：生产 `routes/wecom_auth.py`、`html/summary.html`；本地副本 `暂存/wecom_oauth_fix_20260705/`。
- **验证方式**：生产日志 13:53 两次 login-url 后 callback 400；部署后 `login-url?mode=qr` 写入 oauth_pending_states；模拟 callback 无 cookie 但 state 有效 → 302 到 summary（code 无效报 wecom_error，不再 invalid state JSON）；`curl /health` OK；`systemctl restart daily-report`。
- **可回滚锚点**：`routes/wecom_auth.py.bak.oauth_state_20260705_141242`、`html/summary.html.bak.oauth_state_20260705_141242`。
- **用户操作**：回到 jrsport.cn/summary.html 或 entry.html，**只点一次**「企微登录」，扫码确认；若仍失败刷新页面重来，不要连点。
