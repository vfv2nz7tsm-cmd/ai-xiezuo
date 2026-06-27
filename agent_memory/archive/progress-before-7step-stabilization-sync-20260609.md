# 当前任务进度

## 任务描述

为 Cursor 重新可用后接手代码编写整理交接稿，汇总当前 AI 工作台规约、近期日报系统代码改动、生产边界、已知风险和后续建议任务。

## 成功标准

- 生成一份可直接发给 Cursor 的接手代码编写交接稿。
- 交接稿包含必读文件、路径真源、生产边界、近期核心代码改动、已知风险和下一步建议。
- 追加 work_log，记录本次整理。
- 不修改生产代码。

## 范围边界

范围内：本机记忆整理、Lexar2T 交接稿、work_log。

范围外：生产代码修改、Cursor 实际执行代码、退款/订阅处理、目录重构。

## 当前状态

- [x] 读取 `agent_memory/context.md`
- [x] 读取 `agent_memory/progress.md`
- [x] 读取 `agent_memory/bugs.md`
- [x] 读取 AI 协作索引
- [x] 读取近期 Codex work_log
- [x] 生成 Cursor 接手代码编写交接稿
- [ ] 追加 work_log

## 已完成

- 已生成 `/Volumes/Lexar2T/AI协作/Codex能力建设/Cursor接手代码编写交接稿_20260609.md`。
- 交接稿覆盖工作台路径、生产系统边界、近期日报代码改动、回滚锚点、风险和 Cursor 接手方式。

## 回滚锚点

本次无生产代码改动。若需撤销，删除 `/Volumes/Lexar2T/AI协作/Codex能力建设/Cursor接手代码编写交接稿_20260609.md`，并恢复本文件到上一任务状态即可。

## 下一步边界

用户可把交接稿发给 Cursor。Cursor 接手代码前应先复述已读规则、确认生产真源和写操作边界。

## 追加进度：异常中心本月薪酬阻断模式

- [x] 生产备份完成，时间戳 `quality_salary_blocking_20260607_191256`
- [x] `/api/quality/center` 支持 `month=YYYY-MM` 与 `salary_blocking=1`
- [x] 异常中心页面新增“本月薪酬阻断”按钮
- [x] 切换后按整月展示会阻断薪酬的高/中风险问题
- [x] 生产 `/api/quality/center?month=2026-06&salary_blocking=1&status=open&limit=5` 返回 `success=True`，本月阻断项 161 条
- [x] 生产 `quality_center_content.html?console_mode=ro` HTTP 200，页面包含“本月薪酬阻断”和新参数
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780830928`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1259；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_quality_salary_blocking`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/quality_resolve.py.bak.quality_salary_blocking_20260607_191256`
- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.quality_salary_blocking_20260607_191256`

## 追加进度：异常中心批量标记已处理

- [x] 生产备份完成，时间戳 `quality_batch_resolve_20260607_191846`
- [x] 新增 POST `/api/quality/resolve-batch`
- [x] 批量接口限制单次最多 200 条，要求处理备注
- [x] 异常中心页面新增勾选框和“批量标记已处理”按钮
- [x] 只读模式下批量按钮和勾选框禁用
- [x] 生产 noop 验证通过：不存在的测试 key 返回 `success=True`、`requested=1`、`resolved=0`，未改真实数据
- [x] 生产 `quality_center_content.html?console_mode=ro` HTTP 200，页面包含“批量标记已处理”、`resolve-batch`、`issue-check`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780831406`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1267；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_quality_batch_resolve`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/quality_resolve.py.bak.quality_batch_resolve_20260607_191846`
- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.quality_batch_resolve_20260607_191846`

## 追加进度：异常中心处理进度看板

- [x] 生产备份完成，时间戳 `quality_progress_20260607_192810`
- [x] 新增 GET `/api/quality/progress`
- [x] 支持按 `month=YYYY-MM` 与 `salary_blocking=1` 统计薪酬阻断处理进度
- [x] 返回按校区、按建议责任人的 total/open/resolved/high_open
- [x] 异常中心页面新增“处理进度”面板，在本月薪酬阻断模式下显示
- [x] 生产 `/api/quality/progress?month=2026-06&salary_blocking=1` 返回 `success=True`，total 296、open 158、resolved 138
- [x] 当前校区 Top：一中校区 open 37、中海环宇校区 open 28
- [x] 当前责任 Top：校区教练负责人 open 111、校区负责人 open 33
- [x] 生产 `quality_center_content.html?console_mode=ro` HTTP 200，页面包含“处理进度”和 `/api/quality/progress`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780831906`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1275；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_quality_progress`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/quality_resolve.py.bak.quality_progress_20260607_192810`
- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.quality_progress_20260607_192810`

## 追加进度：异常中心进度看板一键筛选

- [x] 生产备份完成，时间戳 `quality_progress_filter_20260607_193621`
- [x] `/api/quality/center` 支持 `owner` 筛选
- [x] 处理进度面板中“按校区”行可点击筛选异常列表
- [x] 处理进度面板中“按建议责任人”行可点击筛选异常列表
- [x] 生产 owner 筛选验证通过：`owner=校区教练负责人` 返回 111 条，列表项建议责任人为校区教练负责人
- [x] 生产 campus 筛选验证通过：`campus=一中校区` 返回 36 条
- [x] 生产 `quality_center_content.html?console_mode=ro` HTTP 200，页面包含 `data-owner-filter`、`data-campus-filter`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780832488`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1283；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_quality_progress_filter`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/quality_resolve.py.bak.quality_progress_filter_20260607_193621`
- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.quality_progress_filter_20260607_193621`

## 追加进度：异常中心分组催办文案复制

- [x] 生产备份完成，时间戳 `quality_batch_nudge_20260607_194634`
- [x] 异常中心页面新增“复制分组催办”按钮
- [x] 基于当前筛选结果按“建议责任人｜校区”分组生成催办文案
- [x] 每组最多列出 30 条，超出时显示剩余数量
- [x] 生产 `quality_center_content.html?console_mode=ro` HTTP 200，页面包含“复制分组催办”、`copyGroupNudgeBtn`、`lastIssues`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780833257`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1291；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_quality_batch_nudge`

回滚锚点：

- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.quality_batch_nudge_20260607_194634`

## 追加进度：薪酬复核与最终锁薪

- [x] 生产备份完成，时间戳 `salary_lock_20260607_195947`
- [x] 新增 POST `/api/salary/lock`
- [x] 锁薪前复用 `/api/salary/precheck`，检查不通过返回 409
- [x] 锁薪只会把 `confirmed` 状态改为 `locked`
- [x] 薪酬页新增“复核本月草稿”按钮
- [x] 薪酬页新增“最终锁定本月”按钮
- [x] 只读模式下复核和锁定按钮禁用
- [x] 生产锁薪阻断验证通过：当前 2026-06 因目标未锁定和 158 条高/中风险问题未处理返回 HTTP 409，未锁薪
- [x] 生产 `salary_content.html?console_mode=ro` HTTP 200，页面包含“复核本月草稿”“最终锁定本月”和 `/api/salary/lock`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780833918`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1299；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_salary_lock`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/salary.py.bak.salary_lock_20260607_195947`
- `/opt/jingrui-daily-v2/html/salary_content.html.bak.salary_lock_20260607_195947`

## 追加进度：薪酬页目标配置入口联动

- [x] 生产备份完成，时间戳 `salary_target_link_20260607_201037`
- [x] 薪酬页顶部新增“目标配置”入口
- [x] 薪酬预检查发现目标月份未锁定时，检查面板显示“去目标配置锁定本月目标”
- [x] 本地 HTML 内嵌 JS 语法检查通过
- [x] 生产 `salary_content.html?console_mode=ro` HTTP 200，页面包含“目标配置”、`targetConfigHref`、“去目标配置锁定本月目标”
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780834335`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1307；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_salary_target_link`

回滚锚点：

- `/opt/jingrui-daily-v2/html/salary_content.html.bak.salary_target_link_20260607_201037`

## 追加进度：配置中心目标 tab 深链

- [x] 生产备份完成，时间戳 `admin_goals_deeplink_20260607_201524`
- [x] 配置中心支持 `#goals` 自动打开目标 tab
- [x] 配置中心支持 `?panel=goals` 自动打开目标 tab
- [x] 本地 HTML 内嵌 JS 语法检查通过
- [x] 生产 `admin_config_content.html?console_mode=ro#goals` HTTP 200
- [x] 生产页面包含 `openInitialPanel` 与 `location.hash`
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780834753`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1315；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_admin_goals_deeplink`

回滚锚点：

- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.admin_goals_deeplink_20260607_201524`

## 追加进度：后续 1-5 合并补齐

- [x] 生产备份完成，时间戳 `batch_12345_20260607_202822`
- [x] 薪酬页新增异常中心入口，复核前检查出现质量 blockers 时显示“去异常中心处理本月薪酬阻断”
- [x] 异常中心支持 URL 参数 `salary_blocking=1&month=YYYY-MM` 自动进入本月薪酬阻断模式
- [x] 异常中心新增“复制处理清单”，按校区、责任人和明细生成内部处理清单
- [x] 目标锁定前新增前端检查：校区目标缺失、个人目标人数与启用花名册不一致、当月人员变更记录存在
- [x] 目标页新增“锁定后修正单”视图，展示锁定后带修正说明的目标变更
- [x] 薪酬复核/锁薪审计补齐：`salary_confirm`、`salary_confirm_blocked`、`salary_lock`、`salary_lock_blocked`
- [x] 本地 `python3 -m py_compile` 通过
- [x] 本地 3 个 HTML 内嵌 JS 语法检查通过
- [x] 生产 `python3 -m py_compile routes/salary.py` 通过并重启 `daily-report.service`
- [x] 生产页面验证通过：薪酬页、异常中心、配置中心均 HTTP 200 且包含新增入口/视图
- [x] 生产薪酬复核阻断审计验证通过：`salary_confirm_blocked` 计数从 0 到 1
- [x] 生产异常中心薪酬阻断 URL 验证通过：`salary_blocking=True`，当前 2026-06 open 阻断 154 条
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780836153`
- [x] 追加 Lexar2T Codex 工作日志，真源行号 1323；真源备份为 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md.bak.20260607_batch_12345`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/salary.py.bak.batch_12345_20260607_202822`
- `/opt/jingrui-daily-v2/html/salary_content.html.bak.batch_12345_20260607_202822`
- `/opt/jingrui-daily-v2/html/quality_center_content.html.bak.batch_12345_20260607_202822`
- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.batch_12345_20260607_202822`

## 追加进度：总控台月末闭环与全链路回归

- [x] 生产备份完成，时间戳 `final_regression_20260607_211127`
- [x] 总控台 `summary.html` 新增本月闭环总览条，读取目标锁定、薪酬预检、薪酬阻断异常处理进度
- [x] 总控台新增“月末闭环”导航入口，指向 `month_end_sop_content.html`
- [x] 新增月末 SOP 页面，展示目标、异常、薪酬预检、草稿状态，并提供异常中心、目标配置、薪酬复核入口
- [x] 本地 HTML 内嵌 JS 语法检查通过：总控台、月末 SOP、薪酬页、异常中心、配置中心
- [x] 生产 HTTP 验证通过：总控台、月末 SOP、薪酬页、异常中心、配置中心、入口页、校长/顾问/教练三端、三端 feishu 跳转页均 200
- [x] 生产 `/health`、`/health/deep` 均 healthy
- [x] 生产接口回归通过：`/api/salary/precheck`、`/api/quality/progress`、`/api/target/month-lock`
- [x] 三端提报 API 实测通过：`principal`、`consult`、`coach` 使用 2099-12-31 测试日期和 `skip_wecom_push=true` 均返回提交成功，`/api/check-submitted` 三端均返回 true
- [x] 三端测试数据已清理：`reports` 测试行 3->0，`audit_logs` 测试行 3->0，测试备份 JSON 已删除，`audit/data/backups` 正式目录无测试姓名残留
- [x] 生产 `tools/smoke_test.sh` 最终通过，输出目录 `/tmp/smoke_1780839812`

当前业务状态：

- 2026-06 薪酬预检接口正常返回 `success=True`，但业务预检 `passed=False`
- 当前阻断是业务状态：目标月份未锁定，且仍有高/中风险薪酬阻断异常未处理
- 这不是系统 bug；总控台、异常中心、薪酬页和月末 SOP 会按阻断状态展示并引导处理

回滚锚点：

- `/opt/jingrui-daily-v2/html/summary.html.bak.final_regression_20260607_211127`
- `/opt/jingrui-daily-v2/html/month_end_sop_content.html.bak.final_regression_20260607_211127`（若当时存在旧文件）

如需回滚，复制对应备份覆盖 HTML 文件即可；本次只改静态 HTML，不需要重启 `daily-report.service`。

## 追加进度：Playwright 可视化回归与配置中心只读修复

- [x] 用户安装 Google Chrome 后，Playwright CLI 可正常启动浏览器
- [x] Playwright 首轮发现配置中心只读模式真实前端错误：`applyReadonlyState is not defined`
- [x] 修复 `admin_config_content.html` 后半段数据问题面板越过 IIFE 作用域访问 `api/currentTargetMonth/READONLY/applyReadonlyState` 的问题
- [x] 生产备份完成，时间戳 `admin_config_readonly_scope_fix_20260607_224010`
- [x] 修复后配置中心 `admin_config_content.html?console_mode=ro&panel=goals#goals` Playwright 复测 0 console error
- [x] Playwright 全页面回归通过：总控台、月末 SOP、异常中心薪酬阻断、薪酬页、配置中心目标页、入口页、校长提报、顾问提报、教练提报均可渲染，控制台 0 error
- [x] 三端提报页 Playwright 验证均存在 `#submitBtn`
- [x] 生产 `tools/smoke_test.sh` 再次通过，输出目录 `/tmp/smoke_1780843328`

回滚锚点：

- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.admin_config_readonly_scope_fix_20260607_224010`

如需回滚，复制该备份覆盖 HTML 文件即可；本次只改静态 HTML，不需要重启 `daily-report.service`。

## 追加进度：企微电脑端扫码登录

- [x] 生产备份完成，时间戳 `wecom_qr_login_20260607_230822`
- [x] `/api/wecom/login-url` 新增 `mode=qr`，返回企业微信 Web 扫码登录 URL
- [x] `/api/wecom/login-url` 保留 `mode=client`，继续支持企业微信客户端内 OAuth
- [x] 总控台“企微登录”在电脑浏览器中走扫码登录，在企业微信客户端内走直接授权
- [x] 员工入口页“企微登录”同样支持电脑扫码/客户端授权双模式
- [x] 本地 `python3 -m py_compile routes/wecom_auth.py` 通过
- [x] 本地总控台和入口页 HTML 内嵌 JS 语法检查通过
- [x] 生产 `python3 -m py_compile routes/wecom_auth.py` 通过并重启 `daily-report.service`
- [x] 生产 `/api/wecom/login-url?mode=qr` 返回 `open.work.weixin.qq.com/wwopen/sso/qrConnect`
- [x] 生产 `/api/wecom/login-url?mode=client` 返回 `open.weixin.qq.com/connect/oauth2/authorize`
- [x] 生产总控台和入口页 HTTP 200，页面包含“扫码登录”文案
- [x] Playwright 验证无 token 总控台登录门显示“企微登录 / 扫码登录”，控制台 0 error；入口页控制台 0 error
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780845030`

当前口径：

- 电脑端配置/设置推荐走企微扫码登录
- 手机或企业微信客户端内打开仍走原企业微信授权
- 当前系统未提供手机号短信登录或账号密码登录；如要做，需要单独建设账号体系、密码存储/重置、短信服务和审计策略

回滚锚点：

- `/opt/jingrui-daily-v2/routes/wecom_auth.py.bak.wecom_qr_login_20260607_230822`
- `/opt/jingrui-daily-v2/html/summary.html.bak.wecom_qr_login_20260607_230822`
- `/opt/jingrui-daily-v2/html/entry.html.bak.wecom_qr_login_20260607_230822`

如需回滚，复制对应备份覆盖后执行 `systemctl restart daily-report`。

## 追加进度：Claude 审核安全补丁（resolve-batch / 写接口 / 目标锁定 / QR state）

- [x] 生产备份完成，时间戳 `audit_security_20260608_081514`
- [x] `/api/quality/resolve-batch` 函数体首行补企微总部 `platform_console` 校验
- [x] `/api/quality/resolve-batch` 按顺序补空备注、单次最多 200 条、记录范围校验；返回分别为 `处理备注不能为空`、`单次最多200条`、`包含无权限记录`
- [x] `/api/salary/manual-deduction`、`/api/salary/manual-deduction/void`、`/api/salary/lock` 函数体首行补企微总部 `platform_console` 校验
- [x] 新增 `routes/salary_blocking.py`，统一“当月 open 高/中风险异常”的查询口径
- [x] `/api/salary/precheck` 与 `/api/quality/center?salary_blocking=1` 均调用共享查询；生产验证 2026-06 阻断总数 `133/133` 一致
- [x] 目标锁定后修正说明空字符串绕过已修正：`targets.py`、`personal_targets.py` 入参规整，`target_governance.py` 实际锁定 helper 显式 `strip()` 校验
- [x] `admin_config_content.html` 显式全局函数收敛到 `window.jingruiAdmin` 命名空间；生产 HTML 验证存在 `window.jingruiAdmin` 且无旧 `adminConfig*`
- [x] `/api/wecom/login-url?mode=qr` 生成随机 OAuth state、设置临时签名 state cookie、拼入 QR authorize URL；callback state 不匹配返回 400
- [x] `/api/wecom/login-url?mode=client` 保持原路径，不下发 state cookie
- [x] 本地 `python3 -m py_compile` 通过：`salary.py`、`quality_resolve.py`、`targets.py`、`personal_targets.py`、`wecom_auth.py`、`target_governance.py`、`salary_blocking.py`
- [x] 本地 `admin_config_content.html` 内嵌 JS `new Function` 语法检查通过
- [x] 生产 `python3 -m py_compile` 通过并重启 `daily-report.service`
- [x] 生产接口验证通过：4 个写接口无企微总部 session 均返回 403
- [x] 生产接口验证通过：批量处理空备注 400、超量 400、无权限/不存在 id 403
- [x] 生产企微验证通过：QR URL 返回 state 长度 22 且带临时 cookie；错误 state callback 返回 400 `invalid state`
- [x] 生产 `/health`、`/health/deep` 正常，`tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780878027`

当前验证限制：

- 本节当时未完成 Playwright 控制台复测；已在下一节用 Playwright CLI wrapper 补跑配置中心和薪酬页，结果均为 0 console error。

回滚锚点：

- `/opt/jingrui-daily-v2/routes/salary.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/routes/quality_resolve.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/routes/targets.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/routes/personal_targets.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/routes/wecom_auth.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/routes/target_governance.py.bak.audit_security_20260608_081514`
- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.audit_security_20260608_081514`

如需回滚，复制对应备份覆盖后执行 `systemctl restart daily-report`；新增 `routes/salary_blocking.py` 可删除或保留，回滚旧 `salary.py`/`quality_resolve.py` 后不会再引用。

## 追加进度：Playwright 复测与 `/api/submit` 后端校验加固

- [x] 按 `playwright` skill 使用 CLI wrapper 复测生产配置中心：`admin_config_content.html?console_mode=ro&panel=goals#goals`，页面标题“配置中心 · 鲸锐”，console `0 errors, 0 warnings`
- [x] 复测生产薪酬页：`salary_content.html?console_mode=ro`，页面标题“薪酬结算”，console `0 errors, 0 warnings`
- [x] 生产备份完成，主回滚锚点 `submit_guard_20260608_083458`；文案微调前二级备份 `submit_guard_text_20260608_083637`
- [x] `/api/submit` 后端日期校验加固：只允许 `2020-01-01` 到服务器当天 + 1 天；生产验证 `2099-12-31` 返回 400
- [x] `/api/submit` 后端数值校验加固：保留非负校验，新增业务上限；金额类最大 `1000000`，人数/节数/次数类最大 `10000`
- [x] `/api/submit` 已审核重复提报加固：已有同一 `(日期, 类型, 校区, 姓名)` 且 payload 状态为 `已审核` / `approved` / `audited` 或布尔已审核时，即使带 `force` 也返回 409，不覆盖
- [x] 生产异常回归通过：负数返回 400 `revenue不能为负数`；超上限返回 400 `new_sign超出允许范围（最大 1000000）`；未来日期返回 400；已审核重复返回 409
- [x] 生产三端正常提报回归通过：`principal`、`consult`、`coach` 各提交成功，`/api/check-submitted` 均返回 true
- [x] 测试数据已清理：`reports` 与 `audit_logs` 测试姓名残留均为 0；当日/次日备份 JSON 已按清理后的 DB 重新生成
- [x] 生产 `/health/deep` healthy，`tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780879084`
- [x] 最终复核：`daily-report.service` active，生产 `/health/deep` healthy；Playwright 复跑配置中心与薪酬页均为 0 error / 0 warning；生产 `tools/smoke_test.sh` 再次通过，输出目录 `/tmp/smoke_1780879500`

回滚锚点：

- `/opt/jingrui-daily-v2/app.py.bak.submit_guard_20260608_083458`：回滚到 P1 前
- `/opt/jingrui-daily-v2/app.py.bak.submit_guard_text_20260608_083637`：回滚到 P1 逻辑已上线但超限错误文案仍为科学计数法前

如需回滚，复制对应备份覆盖 `/opt/jingrui-daily-v2/app.py` 后执行 `systemctl restart daily-report`。

## 追加进度：目标填报模板导出与批量导入

- [x] 生产确认 `openpyxl 3.1.5` 已安装，无需新增依赖安装
- [x] 生产备份完成，时间戳 `target_import_20260608_085814`
- [x] 新增 `routes/target_import.py`
- [x] 新增 GET `/api/targets/export-template`，需要 `platform_console` session
- [x] 导出 xlsx 包含两个 Sheet：`校区目标`、`个人目标`
- [x] 两个 Sheet 表头均带 Excel 批注：月份格式、系统校区列表、数值不带单位、销售目标按元填写
- [x] 导出模板会预填当前系统校区和启用花名册人员，便于直接填写
- [x] 新增 POST `/api/targets/import`，需要 `platform_console` session，支持 multipart xlsx 上传
- [x] 路由表和 `app.py` 增加 `raw_body` 支持，仅用于 multipart 导入，避免通用 JSON 读取提前消费上传流
- [x] 导入校验：月份格式、校区存在、数值非负；锁定月份跳过并返回 `skipped_items`
- [x] 导入写入前记录 `target_change_log`，action 为 `bulk_import`
- [x] 销售目标按用户模板的“元”导入，并换算为系统内部现有“万元”口径存储，避免 UI 和达成率放大一万倍
- [x] 配置中心目标 tab 新增“下载填报模板”“上传填报表”按钮和导入结果展示
- [x] 本地 `python3 -m py_compile` 通过，本地 HTML 内嵌 JS 语法检查通过
- [x] 生产 `python3 -m py_compile` 通过并重启 `daily-report.service`
- [x] 生产路由注册验证通过：GET `/api/targets/export-template` 与 POST `/api/targets/import` 均已加载
- [x] 权限验证通过：无总部 session 时导出/导入均返回 403
- [x] 模板验证通过：总部 session 下载返回 200，openpyxl 可打开，Sheet 名与表头批注均正确
- [x] 导入验证通过：测试 xlsx 返回 `imported=2`、`skipped=2`、`errors=2`；写入后 DB 校验销售目标已换算为万元口径，`bulk_import` 日志 2 条
- [x] 测试数据已清理：2028-12/2028-11 临时目标、临时锁、测试 `bulk_import` 日志残留均为 0
- [x] 生产配置中心页面包含新增按钮和接口调用
- [x] 生产 `/health/deep` healthy，`tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780880662`
- [x] Playwright 复测配置中心目标 tab：页面标题“配置中心 · 鲸锐”，新增按钮可读，console `0 errors, 0 warnings`

回滚锚点：

- `/opt/jingrui-daily-v2/app.py.bak.target_import_20260608_085814`
- `/opt/jingrui-daily-v2/route_table.py.bak.target_import_20260608_085814`
- `/opt/jingrui-daily-v2/routes/__init__.py.bak.target_import_20260608_085814`
- `/opt/jingrui-daily-v2/routes/target_governance.py.bak.target_import_20260608_085814`
- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.target_import_20260608_085814`

如需回滚，复制上述备份覆盖原文件，删除新增 `/opt/jingrui-daily-v2/routes/target_import.py`，然后执行 `systemctl restart daily-report.service`。

## 追加进度：HR 人员核对表导出

- [x] 生产备份完成，时间戳 `staff_export_20260608_091226`
- [x] 新增 `routes/staff_export.py`
- [x] 新增 GET `/api/staff/export-for-review`，需要 `platform_console` session
- [x] 导出文件名为 `人员核对表_YYYYMMDD.xlsx`，使用服务器当天日期
- [x] xlsx 仅包含一个 Sheet：`人员核对表`
- [x] 字段按白名单导出：姓名、工号、校区、岗位、底薪（元）、提成比例（%）、考勤制度、班次、入职日期、在职状态、HR备注
- [x] 当前系统没有工号、考勤制度、班次、真实入职日期字段；这些列保留为空，供 HR 核对补充
- [x] 不导出银行卡号、身份证号、手机号等支付/身份敏感字段
- [x] Sheet 第一行冻结，`freeze_panes=A2`
- [x] 配置中心人员 tab 新增“导出人员核对表”按钮
- [x] 本地 `python3 -m py_compile` 通过，本地 HTML 内嵌 JS 语法检查通过
- [x] 生产 `python3 -m py_compile routes/__init__.py routes/staff_export.py` 通过并重启 `daily-report.service`
- [x] 生产路由注册验证通过：GET `/api/staff/export-for-review` 已加载且 required_role 为 `platform_console`
- [x] 权限验证通过：无总部 session 返回 403
- [x] 总部 session 下载返回 200；Content-Disposition 文件名为 `人员核对表_20260608.xlsx`
- [x] openpyxl 验证通过：Sheet 名、表头、冻结窗格正确；导出 47 人；敏感字段不存在
- [x] 生产配置中心页面包含“导出人员核对表”和 `/api/staff/export-for-review`
- [x] 生产 `/health/deep` healthy，`tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780881260`
- [x] Playwright 复测配置中心人员 tab：页面标题“配置中心 · 鲸锐”，按钮可读，console `0 errors, 0 warnings`

回滚锚点：

- `/opt/jingrui-daily-v2/routes/__init__.py.bak.staff_export_20260608_091226`
- `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.staff_export_20260608_091226`

如需回滚，复制上述备份覆盖原文件，删除新增 `/opt/jingrui-daily-v2/routes/staff_export.py`，然后执行 `systemctl restart daily-report.service`。

## 追加进度：薪酬并行核算导入与人工对账

- [x] 明确产品口径：钉钉继续作为考勤真源，日报系统不替代打卡；系统内考勤只负责请假流程留档留痕
- [x] 薪酬侧新增 HR 整理后的钉钉考勤扣款导入能力，不解析原始钉钉规则
- [x] 生产备份完成，时间戳 `salary_imports_20260608_100212`
- [x] `monthly_salary_summary` 增加 `attendance_note` 字段迁移，用于保存考勤扣款说明
- [x] 新增持久化表 `salary_manual_payroll_compare`，保存人工核算结果、系统应发、差异和导入元信息
- [x] 新增 GET `/api/salary/import-template?month=YYYY-MM&kind=attendance`，下载 `考勤扣款导入模板_YYYY-MM.xlsx`
- [x] 新增 POST `/api/salary/import-attendance`，支持 xlsx/csv multipart 上传，写入 `attendance_deduction` 与 `attendance_note`
- [x] 考勤导入遇到已确认/已锁定薪酬行会拒绝写入，避免覆盖复核后的结果
- [x] 新增 GET `/api/salary/import-template?month=YYYY-MM&kind=manual`，下载人工核算对账模板并预填系统薪酬行
- [x] 新增 POST `/api/salary/import-manual-payroll`，导入 HR/财务人工核算结果并计算与系统应发差异
- [x] 新增 GET `/api/salary/manual-payroll-diffs?month=YYYY-MM`，查看已导入人工核算差异汇总
- [x] 薪酬 CSV 导出增加 `考勤说明`
- [x] 薪酬页新增“并行核算导入”面板，包含下载考勤模板、上传考勤扣款、下载人工核算模板、上传人工核算和差异结果展示
- [x] 只读模式下上传按钮禁用；薪酬表考勤扣款单元格 tooltip 显示 `attendance_note`
- [x] 本地 `python3 -m py_compile` 通过，本地 `salary_content.html` 内嵌 JS 语法检查通过
- [x] 生产 `python3 -m py_compile routes/salary.py` 通过并重启 `daily-report.service`
- [x] 生产路由注册验证通过：4 个新增薪酬导入/对账接口均已加载，其中上传接口为 `raw_body=True`
- [x] 权限验证通过：无 `platform_console` session 时模板下载和考勤导入均返回 403
- [x] 写入路径验证通过：使用临时测试月份 `2028-10` 导入 1 条考勤扣款、1 条人工核算对账，差异查询正常返回，测试数据已清理
- [x] 生产 `tools/smoke_test.sh` 通过，输出目录 `/tmp/smoke_1780885391`
- [x] Playwright 复测生产薪酬页只读模式：页面标题“薪酬结算”，“并行核算导入”面板可见，上传按钮禁用，console `0 errors, 0 warnings`

当前操作入口：

- 薪酬结算页 `/salary_content.html`
- 2026-06 并行核算：HR 先下载考勤模板并填入钉钉导出的扣款金额，再上传考勤扣款；随后下载人工核算模板，填入手算工资后上传人工核算，系统展示差异
- 2026-07 全线上线前，仍需 HR 确认人员底薪/课时费/提成比例，销售经理处理薪酬阻断异常并锁定目标

回滚锚点：

- `/opt/jingrui-daily-v2/routes/salary.py.bak.salary_imports_20260608_100212`
- `/opt/jingrui-daily-v2/html/salary_content.html.bak.salary_imports_20260608_100212`

如需回滚，复制上述备份覆盖原文件后执行 `systemctl restart daily-report.service`。

## 追加进度：自动薪酬总控台数据完善填写说明

- [x] 按用户要求给管恩惠、石曼生成下午可直接执行的填写说明
- [x] 说明覆盖企业微信扫码登录、总控台入口、配置中心、目标页、异常中心、薪酬页、月末 SOP 路径
- [x] 管恩惠分工写清：目标模板下载/填写/上传、页面手改目标口径、目标锁定、销售侧薪酬阻断异常处理、完成回报模板
- [x] 石曼分工写清：人员核对表导出、人员薪酬基础字段核对、钉钉考勤扣款导入、人工核算导入、请假流程留档口径、完成回报模板
- [x] 特别标注金额口径：目标模板按“元”，目标页面按“万”，薪酬金额按“元”
- [x] 特别标注考勤口径：钉钉仍为考勤真源，系统只导入 HR 整理后的考勤扣款，不上传钉钉原始大表
- [x] 成品路径：`/Volumes/Lexar2T/鲸锐体育/文档/02_方案制度与手册/自动薪酬总控台数据完善填写说明_20260608.html`
- [x] 本地 HTMLParser 解析通过，文件已用浏览器打开预览
- [x] 已同步 Obsidian 摘要入口：`/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/薪酬绩效/自动薪酬总控台数据完善填写说明.md`
- [x] 已接入 Obsidian 索引：薪酬绩效索引、业务记忆总索引、日报系统索引

回滚/撤销：

- 本次只新增说明文档，不改生产代码；如需撤销，删除上述 HTML 文件即可。

## 追加进度：AI 工作台根目录整理

- [x] 将 2026-06-07 日报系统施工副本集中移动到 `04-临时输出/日报系统施工归档_20260607/`
- [x] 将根目录 `tmp_*.txt` 移动到 `04-临时输出/临时路径记录_20260606/`
- [x] 将根目录 `tmp/` 移动到 `04-临时输出/临时工作目录_20260606/`
- [x] 将 `日报系统域名后全链路审视_20260607.html` 和 `日报系统域名后全链路审视_OB.md` 移动到 `04-临时输出/报告归档_20260607/`
- [x] 清理 `__pycache__`、`.DS_Store`、`.playwright-cli` 等可再生缓存
- [x] 新增归档说明 `04-临时输出/日报系统施工归档_20260607/README.md`

当前根目录保留固定工作台入口、当前项目、上下文包、模板、临时输出、同步说明、脚本、成品输出和本机记忆。
