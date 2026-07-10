# 问题与风险

更新时间：2026-07-10

## 活跃问题

| 编号 | 描述 | 严重程度 | 状态 |
|------|------|----------|------|
| BUG-005 | 日报主提交 `/api/submit` 先于 token/session 检查处理，当前只做字段和已审核锁校验，未复用 `assert_staff_self` 绑定企微 session；存在冒名提交/覆盖未审核日报的数据污染风险。 | 高 | 已修主要入口；观察 |
| BUG-006 | 月度提佣入口 `_is_principal` 只用请求参数查花名册，`_hq_allowed` 又把任意企微 session 视为 `token_ok`；存在普通登录员工越权读总部汇总、匿名冒名校长提交提佣的风险。 | 高 | 已修主要入口；观察 |
| BUG-007 | 企微绑定 `_load_roster_flat()` 只要旧 `roster.json` 有内容就完全不读 `staff_members`；人员管理页新增员工只写数据库，导致后台已在册但企微日报提示“未绑定花名册”。2026-07-09 新增的林雪、尹涵宇已复现。 | 高 | 运行时读取已修；两人 active 且已命中，待本人登录实测 |
| BUG-008 | `staff_wecom_map` 与 7 天企微 session 未回查当前在职姓名+校区；生产 44 条 map 中 7 条已失效，`assert_staff_self` 又可仅凭同名通过，存在调校区错报、离职残留权限和旧总部权限风险。 | 高 | session/map 复核已修；7 条 stale map 待自然重绑，平台权限回归见 BUG-013 |
| BUG-009 | 目标同时存在 reports DB 旧表和 `jingrui.db` 正式表；7 月 8 个校区目标全部出现差异。配置中心普通保存会重写旧表，旧表单 `/api/goals`、提佣预填仍读取旧表。 | 高 | 现役读取/配置写已统一到 jingrui.db；旧表保留观察，fallback 风险见 BUG-016 |
| BUG-010 | 系统备份、周验证、质量巡检和月度归档未覆盖正式目标库 `jingrui.db`；当前健康显示正常但恢复会丢目标、目标锁和变更审计。 | 高 | 双库备份与校验已修；secure 凭证恢复缺口见 BUG-015 |
| BUG-011 | 日报夜报、campuses.principal、active principal 三套校长来源已在中海环宇/湖畔产生冲突；校区/别名保存进 DB 后，多个运行时仍读启动时 config 快照。 | 中 | 夜报运行时已统一 active staff；字段差异 2 条保留观察 |
| BUG-012 | 日报推送配置存在源码硬编码、config.json、旧配置文件多层 fallback；硬编码凭证需迁入 secure 并轮换。 | 高 | 夜报已迁 secure；app/备份/轮换未闭环，见 BUG-015 |
| BUG-013 | `is_platform_console_active` 对不在职 break-glass 仍返回真，并把任意岗位含“主管”的在职员工提升为平台管理员；生产实查新增 3 名非总部管理员，另有 1 名不在职人员仍放行。 | 高 | **已修并通过二次复审**：平台 4 人；两类误放行均为 0 |
| BUG-014 | inventory 写接口只要求任意有效 session/内部令牌，岗位身份来自 body 的姓名而非当前 session；关闭盘点周期无岗位校验，盘点提交无本人/校区校验。 | 高 | **已修并通过三次复审**：平台豁免删除，校长三路径绑定本人+本校区 |
| BUG-015 | 夜报虽迁入 `secure/push_webhooks.env`，但 app 实时/手动推送仍读 644 的 config.json；系统备份复制含旧配置的 config，且未备份 secure env。 | 高 | **已修并通过二次复审**；后台旧地址轮换仍属人工待办 |
| BUG-016 | app 启动时 canonical 表为空仍从 roster.json/targets.yaml 自动导入，`/api/roster` 数据库空时仍回退旧 roster；灾难恢复或误清空时旧事实会重新进入运行时。 | 高 | **已修并通过二次复审**；旧导入函数保留为未调用迁移基础 |
| BUG-017 | truth audit 只查 5 文件/3 正则，且文件含 migration/archive 时整文件跳过命中，未覆盖权限扩大、body 冒名、config webhook、secure 恢复和启动 fallback，可产生假 PASS。 | 中 | **已修并通过四次复审**：真实 ast.Call + 5 项负向变异 + mutation no-op failure |
| BUG-002 | Open Design 新日报提交入口是静态/mockup：提交只写 `localStorage`，不调用生产 `/api/submit`，若直接替换生产入口会导致真实日报不到账。 | 高 | 分析中 |
| BUG-004 | Stitch 新三页是静态高保真稿：依赖 CDN，无真实 `/api/submit`，多数字段缺少生产所需 `name/id`，若原样上线会导致提交不到账或字段丢失。 | 高 | 分析中 |

## 风险记录

| 风险 | 影响范围 | 建议处理时机 |
|------|----------|--------------|
| 月度归档复制旧 `roster.json`、`targets.yaml` 并调用旧 `/api/goals` | 归档可通过完整性检查但保存的是旧业务事实；下次定时运行 2026-08-01 | 与双库备份同批修复 |
| 根目录 `reports.sqlite3` 与 `data/jingrui.sqlite3` 均为 0 字节诱饵文件 | 人工排查、脚本参数或恢复时可能误选 | 真源治理观察 7 天后，单独批准清理 |
| 匿名 `/api/campus/weekly-review` 返回各校区近 7 日营收/课消/月目标进度，匿名 `/api/report-status/missing` 返回缺报摘要 | 经营数据和人员提报状态可被公网探测 | P0 身份绑定后，作为 P1 收权或脱敏 |
| 多个 systemd oneshot unit 的 `After=` 仍指向已停用 `daily-report.service`；本地旧部署脚本仍有 `systemctl restart daily-report` | 开机/部署顺序和人工操作容易误碰旧服务 | 下一次生产稳修批处理 |
| `tools/monthly_archive.sh` 仍在 `/api/goals` URL 拼 `?token=`，虽然同时有 Bearer header | token 可能进访问日志；旧 token 兼容已拒 | 下一次脚本清理 |
| `assert_staff_self` 对 `session.unbound` 仍放行 | **已修 2026-07-07**：unbound→403，entry 文案同步 | 生产 `wecom_auth.py.bak.unbound_20260707_174333` |
| 日报系统高风险写接口已要求企微总部 session，但管理 GET 和静态管理页仍保留 token 兼容 | 读数据和页面入口尚未完全从共享 token 迁到企微角色权限 | 总部企微登录稳定后，逐步收薪酬/配置/质量中心读接口 |
| 薪酬考勤扣款已改为 HR 导入钉钉结果，导入质量依赖 HR 导出金额与说明 | 系统不解析钉钉原始规则，漏填或口径不一致会影响最终应发 | 2026-06 并行核算期间由 HR 用人工模板对账 |
| 异常中心 P2 已有责任人建议和催办话术，但未接真实名册和企微自动发送 | 只能辅助人工催办，不能保证精准触达 | 接校区/教练负责人名册后再做企微一键发送 |
| 旧 `tools/smoke_test.sh`、`/api/data-quality`、`/api/analytics`、`/api/quality/scan` 会写入 `data_quality_issues` | 误跑可能批量新增/重开异常 | 日常巡检只用 `smoke_readonly.sh` 和只读化 `quality_monitor.py` |
| 2026-05 薪酬并行核算只有系统佣金 preview 表，缺 HR 人工提成表和 5 月目标 | 校长团队提成与教练课时费系数可信度不足 | 管恩惠补 5 月目标、HR 给人工提成表后再对账 |
| 教练课时费真实规则为按每节课人数判定半价/全价（初中高 70/80/90，低于 8 人半价），但当前日报只有总节数、总课消、文字人数说明和无人数的班级饱和度 | 薪酬模块无法稳定自动计算逐节课时费；现有 `session_fee` 公式按总节数和消课达成系数计算，可能偏离真实工资口径 | 改造薪酬前先补结构化“每节课人数/班级/课型”字段，或用小麦点名数据做只读核对并处理人工例外 |
| 小麦库存口径仍是估算，`xiaomai_trades` 只有 7 天窗口且课包快照停在 2026-05-20 | 不能当官方余额、扣费依据或薪酬真值 | 重导课包快照、扩 orders/trades 窗口，保持「估算/核对」文案 |
| 第 6 步物资和考勤 SOP 已完成，业务还未实际试点或导入 | 技术准备完成≠业务闭环完成 | 等王伯阳/石曼物资试点、HR 6 月考勤扣款表后复盘 |
| Python Playwright 1.60 自带 Chromium 1223 下载曾卡住；本机有 `chromium-1208` 缓存 | 若强依赖新 revision，默认下载仍可能慢 | 普通验证用 `脚本/browser_tools/verify_html.py` |
| 本机旧 WorkBuddy 记忆/脚本中仍有历史 `workbuddy` 路径引用 | AI/自动化误用旧路径 | 专项路径治理（LaunchAgent 已停用） |
| 新设计稿大量过程字段（线索明细、反馈、续费风险等）汇总页未稳定消费 | 新增信息不能进入聚合分析 | 决定新版入口上线范围前扩展后端或 payload |
| 花名册、工资、SecretKey、学员名单等源文件含敏感信息 | 个人信息、薪资、凭证安全 | OB 只保留脱敏摘要和源路径 |
| Stitch 稿底部导航用英文分组、示例日期 2023 年 | 员工误解为演示页 | 入口页面迁移到生产前 |
| 历史文档中仍有 `/Users/sardguo/Desktop/AI工作台/` 旧真源表述 | 未来 Agent 可能误以为外置盘仍是真源 | **2026-06-27 已批量改 OB 86 篇**；余 ~10 篇为历史专记 |
| 旧离线同步脚本 `脚本/sync_ai_memory_mirror.sh` 仍存在 | 误运行可能把桌面新记忆重新同步到 Lexar 旧目录 | 默认不主动运行；只有用户明确要求外置盘备份/同步时再使用或改造 |
| Obsidian 离线摘要同步后只进待整理目录，不自动改索引 | 旧机制遗留；桌面真源后仍需索引维护 | 新摘要直接写桌面 `Obsidian知识库/` 并接入索引 |
| 离线交付物先进 `AI协作/暂存/离线同步待归位` | 旧机制遗留，可能造成二次归位 | 新交付物直接写桌面 AI 工作台对应目录 |
| DATA1 为旧 NTFS 只读盘，读取曾出现 `Device not configured` | 旧盘连接稳定性 | 再次大量读取前确认 Lexar2T 归档完整 |
| VS Code 非 git 仓库时 Copilot workspace service 报 `No repository found` | 可能影响仓库型 agent | 打开真实 git 项目或初始化仓库 |
| Cursor 模型受地区/网络限制 | Cursor / VS Code Agent 不可用 | 先检查 VPN/网络出口与账号状态 |
| Cursor Reconnecting（2026-07-01 复现） | Cursor 主 App 与 Worker/API 连接不稳定；日志显示 `api2.cursor.sh:443` TLS 握手被重置，curl 到 Cursor/OpenAI 失败但百度/Apple 正常 | 优先切换 Shadowrocket 节点/全局代理后复测；不要先重装 Cursor |
| Homebrew 默认自动更新曾卡在清华镜像更新阶段 | 本机补工具可能长时间无输出 | 后续补包优先用 `HOMEBREW_NO_AUTO_UPDATE=1 brew install ...` |
| Homebrew 提示 `b-nnett/codex-plusplus` tap 未信任 | 未来 Homebrew 版本可能默认忽略该 tap 的 formula/cask/command | 等确实需要该 tap 时再按最小范围 `brew trust`，不要盲目信任整个 tap |
| 短视频/直播截图口径混用：部分截图为“前30天”或单场复盘，并非本周全量 | 周报统计若直接相加会重复或错算 | 周报以用户文字总数为校区全量，截图只做证据和样例；后续收集模板强制区分“本周全量、单场、前30天” |
| `体培累计净利润6.30.xlsx` 的 `汇总` 页仍只引用 2023-2025，未纳入 2026；`2026` sheet 中极速游隼有消课收入但经营成本/平台成本为 0 | 若直接把汇总页当“截至 2026-06-30 累计利润”会低估/漏算；极速游隼利润可能因漏录成本被高估 | 对外使用前先修汇总公式并复核极速游隼 2026 成本来源 |

## 已解决

| 编号 | 描述 | 解决记录 |
|------|------|----------|
| BUG-001 | 旧本地日报自动化写死 `/Volumes/Lexar2T/workbuddy/`，会重建废弃目录 | 2026-05-24 停用 7 个 LaunchAgent，删除残留目录 |
| BUG-003 | VS Code 更新 Claude Code 后扩展元数据指向 `.bak`，面板报 `Unsupported platform` | 2026-05-30 重装扩展并恢复标准目录 |
| DailyReport-WorkLog-20260607 | 外置盘 `work_log.md` 直接追加被 503 拦住 | 改用 cp 到工作区副本 + patch + cp 回真源 |
| DailyReport-SubmitP0-WorkLog-20260607 | 提报 P0 后 work_log 追加同样 503 | 同上 |
| DailyReport-Playwright-20260607 | Playwright CLI 缺 Chrome、Chromium 下载卡住 | 安装 Google Chrome 后补跑，全页面 0 console error |
| DailyReport-AdminConfigReadonly-20260607 | 配置中心 `applyReadonlyState is not defined` | 修复 IIFE 作用域；备份 `admin_config_readonly_scope_fix_20260607_224010` |
| DailyReport-AuditSecurity-20260608 | 批量处理/薪酬写接口/目标锁定等安全缺口 | 生产补丁 `audit_security_20260608_081514`；写接口无总部 session 均 403 |
| DailyReport-SubmitBackendValidation-20260608 | `/api/submit` 仅前端硬校验 | 后端加固日期/数值/已审核 409；smoke `/tmp/smoke_1780879084` |
| Cursor-VPN-Model-20260609 | Cursor 模型不可用 | VPN 后恢复正常；遇问题先查网络 |
| AIWorkbench-FFmpeg-X265-20260609 | `ffmpeg` 因引用 `libx265.215.dylib` 失败，视频工具链不可用 | 已 `brew reinstall x265` 修复版本链，`ffmpeg -version` 正常输出 |
| AIWorkbench-CCSwitch-NpmPath-20260708 | CC Switch 设置页升级 Claude Code / Codex 失败，提示 `npm: command not found` / `npm whoami` | 已确认终端 npm 正常、CC Switch 旧进程 PATH 过窄；用用户级 npm 升级到 Claude Code 2.1.204、Codex 0.143.0；修复 `升级工具.command` 和 `脚本/launch_cc_switch.sh`，并重开 CC Switch |
