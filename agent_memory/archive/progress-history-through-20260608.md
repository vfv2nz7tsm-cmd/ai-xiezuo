# 鲸锐总控台封面页 · 2026-06-08

更新时间：2026-06-08 12:55

## 任务

按用户要求，为鲸锐总控台制作一个更有视觉冲击力的前端封面：首页只显示品牌封面和右上角 `LOGIN` 小标签，点击后进入现有后端总控台。

## 成功标准

- [x] 只读检查生产日报服务状态和现有静态页结构
- [x] 使用现有 `imagegen` skill 生成本地封面背景图
- [x] 生成可直接打开的本地 HTML 成品
- [x] `LOGIN` 跳转现有 `/ops_dashboard.html`，并透传 URL token
- [x] 使用 Chrome + Playwright 验证桌面和手机视口
- [x] 写部署说明，明确本次未上生产
- [x] 同步 Obsidian 摘要并接入索引

## 当前结论

- 成品目录：`/Volumes/Lexar2T/鲸锐体育/技术系统/03_门户域名与上线/鲸锐总控台封面_20260608/`
- 主文件：`index.html`
- 灰度文件：`console.html`
- 验证截图：`verification/desktop.png`、`verification/mobile.png`
- 已灰度部署到生产 `/console.html`，未替换现有入口。
- 为实现“先看封面，点 LOGIN 才进后端”，生产 `app.py` 仅增加公开静态白名单：`/console.html`、`/assets/console-hero.png`、`/assets/jingrui-logo-primary.png`。
- 回滚锚点：`/opt/jingrui-daily-v2/app.py.bak.console_public_20260608_131527`。
- 2026-06-08 14:15 已正式上线为根入口：`/` 映射从 `/entry.html` 改为 `/console.html`；`/entry.html` 仍保留为日报提报入口，不改提交流程。
- 根入口上线回滚锚点：`/opt/jingrui-daily-v2/app.py.bak.root_console_20260608_141513`。

---

# 内部 SaaS 总控台稳定化推进流程 · 2026-06-08

更新时间：2026-06-08 14:45

## 任务

按用户要求，把“鲸锐内部 SaaS 总控台”后续工作固化为 7 步推进流程，后续逐步执行。

## 成功标准

- [x] 明确当前阶段定义：内部 SaaS，不是对外售卖 SaaS
- [x] 固化 7 步：入口、日报、薪酬、异常、小麦、物资考勤、运营保障
- [x] 每一步写清要补内容、产出物、验收标准
- [x] 生成 HTML 主成品和 Markdown 备份
- [x] 打开 HTML 预览并验证解析通过
- [x] 同步 Obsidian 摘要和索引

## 当前结论

- HTML 主成品：`/Volumes/Lexar2T/鲸锐体育/技术系统/04_内部SaaS稳定化/鲸锐内部SaaS总控台稳定化推进流程_20260608.html`
- Markdown 备份：`/Volumes/Lexar2T/鲸锐体育/技术系统/04_内部SaaS稳定化/鲸锐内部SaaS总控台稳定化推进流程_20260608.md`
- 下一步建议从第 1 步“总控台入口与导航闭环”开始，建立模块卡片到真实后台页面和权限的映射表。

## 第 1 步执行进展：总控台入口与导航闭环

- 已完成只读盘点：`ops_dashboard.html`、`xiaomai_dashboard.html` 是跳转壳，真实后台主壳为 `summary.html`。
- 已上线封面卡片真实导航：
  - 经营总览 → `/ops_dashboard.html`
  - 日报提报 → `/entry.html`
  - 异常闭环 → `/summary.html#quality`
  - 小麦数据 → `/xiaomai_dashboard.html`
- 已保留 `LOGIN` → `/ops_dashboard.html`。
- 卡片链接已支持 URL `token` 透传。
- 已生成导航映射表：`/Volumes/Lexar2T/鲸锐体育/技术系统/04_内部SaaS稳定化/总控台入口导航映射表_20260608.html`
- 生产备份：`/opt/jingrui-daily-v2/html/console.html.bak.nav_closure_20260608_153635`
- 已新增 `/api/navigation/me`，按企微 session 与 legacy token 推断 `boss / hq / hr / principal / consult / coach / unknown`，返回当前身份可见入口列表。
- 已让 `/console.html` 按 `visible_entries` 隐藏不可见卡片；匿名只保留日报提报，legacy token 总部入口显示经营总览、异常闭环、小麦数据，并继续隐藏日报提报。
- 已修复前端 token 闭环：`/console.html?token=...` 调用 `/api/navigation/me` 时也会带 token，不会被误判为匿名。
- 生产新增/修改：`/opt/jingrui-daily-v2/routes/navigation.py`、`/opt/jingrui-daily-v2/routes/__init__.py`、`/opt/jingrui-daily-v2/html/console.html`。
- 验证：`python3 -m py_compile routes/navigation.py` 通过；`daily-report.service` active；`/health` healthy；路由表注册为 `True`；匿名接口返回 `unknown/report`；legacy token 接口返回 `hq`；Playwright 桌面/手机验证入口收敛与 token 透传通过；生产 `tools/smoke_test.sh` 通过，输出 `/tmp/smoke_1780909984`。
- 回滚锚点：`/opt/jingrui-daily-v2/routes/__init__.py.bak.navigation_20260608_163739`、`/opt/jingrui-daily-v2/html/console.html.bak.navigation_api_20260608_163739`、`/opt/jingrui-daily-v2/html/console.html.bak.navigation_token_20260608_170826`；`routes/navigation.py` 为新增文件，回滚时删除并重启服务。

## 环境修正

- 用户指出“缺 Playwright 应该补全，不应该绕路”，已按规则补齐。
- 新增浏览器自动化环境：`/Volumes/Lexar2T/AI协作/脚本/browser_tools/.venv`
- 已安装 Python Playwright：`playwright==1.60.0`
- 新增固定验证脚本：`/Volumes/Lexar2T/AI协作/脚本/browser_tools/verify_html.py`
- Playwright 1.60 自带 Chromium 1223 下载多次卡住，最高到约 30%，已终止；本机已有完整 `chromium-1208` 缓存。
- `verify_html.py` 已改成优先尝试 Playwright 默认浏览器，再尝试本机 Chrome for Testing 缓存，最后使用系统 Chrome。
- 已用新 Python Playwright 环境复跑总控台封面页验证，输出到 `verification_console_auto/`，通过。

---

# 办公文档处理环境补齐 · 2026-06-07

更新时间：2026-06-07 10:15

## 任务

按用户要求，一次性补齐日常文档处理办公板块的插件、技能和本地环境，减少后续处理 Word / Excel / PPT / PDF / HTML 交付物时反复提示缺依赖。

## 成功标准

- [x] 确认现有办公类 skills / plugins：documents、spreadsheets、presentations、pdf、paperjsx、kdocs、obsidian-cli 已在可用列表或插件运行时中
- [x] 建立专用 Python 环境：`/Volumes/Lexar2T/AI协作/脚本/office_tools/.venv`
- [x] 安装办公处理 Python 包：Word、Excel、PPT、PDF、HTML、图表、OCR/图片相关包
- [x] 安装系统级转换工具：pandoc、qpdf、ghostscript、mupdf-tools；已有 poppler、ImageMagick、tesseract
- [x] 安装 npm 办公辅助工具：`@marp-team/marp-cli`、`decktape`
- [x] 生成一键体检脚本：`脚本/office_tools/office_healthcheck.py`
- [x] 生成依赖说明：`脚本/office_tools/README.md`、`requirements.txt`
- [x] 跑通真实样本验证：docx/xlsx/pptx/pdf/html 生成与读取，pandoc docx→html
- [x] LibreOffice/soffice 命令安装完成

## 当前结论

- 核心办公处理链路已可用：`office_healthcheck.py` 报告显示 Python 模块全部 OK，样本写读全部 OK，pandoc 转换 OK。
- 命令行工具可用：`pandoc`、`qpdf`、`gs`、`mutool`、`pdftotext`、`pdftoppm`、`magick`、`tesseract`、`marp`、`decktape`。
- LibreOffice 已完成：通过官方 `26.2.4` DMG 直装到 `/Applications/LibreOffice.app`，并实测 `soffice --headless` 能把 `docx/xlsx/pptx` 分别转换成 PDF。
- 以后处理办公文件优先使用 `脚本/office_tools/.venv/bin/python` 与 `office_healthcheck.py` 做前置体检。

---

# Lexar2T 目录体检 · 2026-06-07

更新时间：2026-06-07 13:55

## 任务

按用户要求检查昨天刚整理过的 `/Volumes/Lexar2T` 文件夹，看还有没有可操作的整理点。本轮只读审计，不移动、不删除业务资料。

## 成功标准

- [x] 读取统一规约和 `agent_memory` 三件套
- [x] 检查 Lexar2T 顶层目录容量
- [x] 检查是否重建废弃 `workbuddy/`、`vs code/`
- [x] 识别 `AI协作`、`鲸锐体育`、`工具杂项` 的主要容量来源
- [x] 找出低风险清理候选和需要用户确认的大动作
- [x] 生成 HTML 体检报告
- [x] 更新 work_log

## 当前结论

- 根目录结构基本健康，未发现废弃顶层 `workbuddy/` 或 `vs code/` 重建。
- 最大容量来源：`工具杂项` 884G，其中 `系统盘` 854G；该区包含 `_BLOCKED_CONTENT_DO_NOT_ACCESS`，本轮只记录容量，不展开内容。
- `鲸锐体育` 294G，主要来自 `营销` 207G 和 `数据` 86G；昨天整理后的业务桶结构清晰，不建议继续大搬家，建议转向索引化和重复候选审计。
- `AI协作` 1.7G，主要来自 `脚本/office_tools` 676M、`.git` 684M、`暂存` 281M。
- `AI协作/.git` 有 1 个 Git 垃圾临时对象，`size-garbage: 231.38 MiB`；还有未被历史引用的 dangling 对象，适合做 Git 垃圾清理。
- `AI协作/暂存/installers/LibreOffice_26.2.4_MacOS_aarch64.dmg` 281M，LibreOffice 已安装并验证可用，删除或归档前需用户确认。
- HTML 报告：`/Volumes/Lexar2T/AI协作/暂存/Lexar2T目录体检_20260607.html`

## 已执行清理

- 按用户确认“筛选出来能清理的就清理掉”，已执行低风险清理：
  - `git -C /Volumes/Lexar2T/AI协作 gc --prune=now`
  - 删除已安装完成的 LibreOffice 安装包：`/Volumes/Lexar2T/AI协作/暂存/installers/LibreOffice_26.2.4_MacOS_aarch64.dmg`
  - 删除空目录：`/Volumes/Lexar2T/AI协作/暂存/installers`
  - 清理可访问目录中的 `.DS_Store`、`Thumbs.db`、`*.pyc`
- 验证结果：
  - `AI协作/.git` 从 684M 降到 8.2M；`git count-objects -vH` 显示 `garbage: 0`、`size-garbage: 0 bytes`
  - `AI协作/暂存` 从 281M 降到 12K
  - `AI协作` 总体从约 1.7G 降到 636M
  - `鲸锐体育` 仍为 294G、`工具杂项` 仍为 884G；这两处大块属于业务/历史资产，不做自动删除
- 备注：少量 `.DS_Store` 可能被 Finder 或目录访问即时重建，空间可忽略，不作为持续追打对象。

---

# Skills 补齐 · 2026-06-07

更新时间：2026-06-07 12:26

## 任务

按用户要求检查并补齐 7 个 skill：`agentreach`、`khazix`、`opencli`、`notelm`、`humanizer`、`dbs`、`baoyu`。

## 成功标准

- [x] 检查 7 个名字当前在 `~/.codex/skills` 的安装状态
- [x] 确认 `dbs` 原本已存在
- [x] 为其余 6 个找到可用仓库或对应 skill 集合
- [x] 将对应 skill 安装到 `~/.codex/skills/`
- [x] 记录“简称 -> 实际安装目录”映射

## 当前结论

- 已确认原本已安装：`dbs`
- 已新增安装：
  - `agentreach` -> `cadence-planner`
  - `khazix` -> `neat-freak`
  - `opencli` -> `opencli-browser`
  - `notelm` -> `team-composer`
  - `humanizer` -> `humanizer`
  - `baoyu` -> `baoyu-markdown-to-html`
- 所有对应目录均已在 `~/.codex/skills/` 下落地并核对存在。

---

# 本地 AI 工作台迁移方案 · 2026-06-05

更新时间：2026-06-05 12:29

## 任务

根据用户想把常用文件放到 512G 本机、外置硬盘保留素材和历史内容的思路，制定本地 AI 工作台迁移方案。

## 成功标准

- [x] 明确本机 / Lexar2T / 生产服务器三层边界
- [x] 给出桌面工作台目录结构
- [x] 列出首批复制、快捷入口、禁止搬迁清单
- [x] 生成 HTML 成品
- [x] 同步 Obsidian 摘要并接入 AI协作索引
- [x] 打开 HTML 方案给用户查看
- [x] 更新 work_log

## 当前结论

- 建议创建 `~/Desktop/AI工作台/`，本机只放轻量上下文、当前项目、常用模板、临时输出。
- Lexar2T 继续作为完整资料库、业务定稿根目录和历史资产库。
- 日报系统生产源码仍只认云端，不搬成本地权威。
- 首批迁移建议控制在 50M 以内，不复制大素材、密钥、完整 Obsidian 双真源、虚拟环境缓存。
- 成品：`/Volumes/Lexar2T/AI协作/暂存/本地AI工作台迁移方案_20260605.html`
- 已执行首批迁移：`/Users/sardguo/Desktop/AI工作台`，总占用约 152K。
- 已复制：`AGENTS.md`、`USER.md`、`cursor-business-context.md`、`agent_memory` 三件套快照、`暂存/鲸锐获客体系/`。
- 已创建快捷入口：`鲸锐体育资料库`、`AI协作真源`、`Obsidian知识库`。

---

# AI协作目录整理体检 · 2026-06-05

更新时间：2026-06-05

## 任务

盘点 `/Volumes/Lexar2T/AI协作/` 是否存在大量无用文件，先只读体检，不直接删除或移动。

## 成功标准

- [x] 读取 `agent_memory/context.md`、`progress.md`、`bugs.md`
- [x] 盘点一级目录体积与文件类型
- [x] 找出默认可清理缓存/临时文件候选
- [x] 识别大体积来源和慎删项
- [x] 生成可查看 HTML 体检报告
- [x] 更新 work_log

## 当前结论

- `AI协作` 总体约 203M，不算臃肿。
- 主要体积：`.git` 约 117M，`脚本/pdf_tools/.venv` 约 76M，`暂存` 约 5.6M。
- 明确可清理的小垃圾：`.DS_Store` 若干、`脚本/excel_tools/__pycache__` 两个 pyc，体积很小。
- `脚本/pdf_tools/.venv` 属于可重建虚拟环境候选，但当前没有 requirements 文件；建议先固化依赖再删。
- 仓库当前有大量未提交变动，主要来自 Obsidian 整理和近期生产暂存副本；本次不做 Git 压缩/清理历史。

---

# Claude Code CLI 升级 · 2026-06-05

更新时间：2026-06-05

## 任务

按 ccswitch 提示，将本机 Claude Code CLI 从 `2.1.162` 升级到 `2.1.163`。

## 成功标准

- [x] 确认升级前 `claude --version` 为 `2.1.162 (Claude Code)`
- [x] 确认 npm 全局包为 `@anthropic-ai/claude-code@2.1.162`
- [x] 尝试执行用户级 npm 全局包升级到 `2.1.163`
- [x] 确认 npm registry 当前最新仍为 `2.1.162`，`2.1.163` 尚不可安装
- [ ] 记录 work_log

## 范围边界

- 只升级用户级 npm 全局包和对应命令入口。
- 不修改生产服务器、不写入凭证、不处理业务源码。

## 当前结论

- 执行 `npm install -g @anthropic-ai/claude-code@2.1.163` 返回 `ETARGET No matching version found`。
- 执行 `npm view @anthropic-ai/claude-code version versions --json` 返回当前发布版本为 `2.1.162`，版本列表中最高也是 `2.1.162`。
- 当前本机 `claude --version` 仍为 `2.1.162 (Claude Code)`，这是 npm 官方源当前可安装的最新版。
- ccswitch 显示 `2.1.163` 大概率来自其自己的更新源或缓存，早于 npm 包发布。

---

# 本周主线 · 2026-06-04

更新时间：2026-06-04

## 看板

- 成品：`/Volumes/Lexar2T/鲸锐体育/文档/本周待办看板_20260604-0610.html`
- 第二周日历 + 40天流水线已生成（暂存/鲸锐获客体系/）
- OB 经营规则卡片首批 3 条
- HTTPS：等老板公安+解析+「干吧」，非完全不能动

---

# Medvi 式获客 · 立即启动

更新时间：2026-06-03

## 任务

8 校区每日朋友圈宣传必须跑起来。集团决策包 + 话术库 + 首周日历 + KPI 模板已齐。

## 成功标准

- [x] 集团决策启动包 HTML
- [x] 总部转化话术库 HTML
- [x] 首周内容日历 6/4–6/10
- [x] 获客 KPI 周报模板
- [x] 校长群启动通知（可复制）
- [x] OB 索引更新
- [ ] **今日 17:00 总部发 Day1 到校长群**
- [ ] **今日 17:30 八校区全部发出并回复「已发·XX校区」**
- [ ] 6/10 首周 KPI 周报提交

## 成品路径

`/Volumes/Lexar2T/AI协作/暂存/鲸锐获客体系/`

| 文件 | 谁用 |
|---|---|
| 集团决策启动包.html | 老板 / 集团 |
| 校长群启动通知.html | 总部 · 先发通知 |
| 首周内容日历.html | 总部 · 17:00 发群 |
| 校区长每日执行手册.html | 8 校长 |
| 总部每日操作手册.html | 总部 |
| 总部转化话术库.html | 总部转化 |
| 获客KPI周报模板.html | 周五复盘 |

## 今日动作（6/3）

1. 打开「校长群启动通知」→ 复制发校长群
2. 17:00 按「首周内容日历」Day1 发图+文（或先用 AI 图）
3. 18:00 统计 8 校区「已发」回复
4. 咨询线索用「总部转化话术库」跟进

## 硬指标（第 1 周）

- 发布率 100%
- 每校区 ≥3 咨询 / ≥2 加微 / ≥1 体验预约
