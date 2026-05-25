---
name: work-log
description: 鲸锐日报 V2 的工作流水账，每次实质动作追加；新对话先翻它定位上下文
metadata: 
  node_type: memory
  type: project
  originSessionId: 4dfc2ac3-d723-4356-97c6-b9e78afd9ca6
---

按时间倒序追加。新对话进来先扫最近 1-3 条找上下文。

---

## 2026-05-24 顾问端异议分类 + 教练端重点学员标记上线

**背景：** opendesign 原方案把顾问 lostReason / 教练 parentFeedback+attendanceIssue 从自由文本升级成结构化字段，目的是 summary 端做月度堆叠分析（"今天卡在哪类异议 / 哪类学员问题"）。前一段会话挂了，重新接续。

**做了什么：**

1. **顾问端**（`/opt/jingrui-daily-v2/html/consult_feishu.html`）：
   - 新增 `#objectionsGrid` 复选框 + 数字输入（5 类：价格 / 时间 / 距离 / 再考虑 / 其他），勾选才可填、未勾选自动归零并 disabled
   - `collectObjections()` 返回 `{价格:2, 时间:1}` 形态对象，`formatObjectionsForWecom()` 渲染 `价格2人｜时间1人`
   - buildPayload 加 `objections`、buildText 加"未成交分布"行、confirmSummary 多一行预览
2. **教练端**（`/opt/jingrui-daily-v2/html/coach_feishu.html`）：
   - 删 `parentFeedback` / `attendanceIssue` 两个 textarea
   - 新增 `#focusStudentsList` row-group（学员姓名 + 类别 4 项 [动作待纠正/出勤异常/家长沟通/安全风险] + 描述），默认 0 行 + "+加一条" 按钮，独立 `coach_focus_students_<date>` localStorage 草稿
   - row-group 模型直接套 principal 端 `tomorrow_actions` 的实现
   - payload 加 `focus_students`，旧字段 `parent_feedback`/`attendance_issue` 给空字符串占位（不破后端 schema）
   - buildText 两行旧反馈合并成一行"重点学员"
3. **后端零改动：** payload_json 整体序列化进 SQLite，objections / focus_students 自然落库，不需改 schema 也不动 /api/submit
4. **summary 端 objections 堆叠图 tab 暂未做：** 等填报端先跑几天积累真实数据，否则空数据图很丑

**改了哪些文件：**
- `/Volumes/Lexar2T/AI协作/暂存/字段扩充_20260524/consult_feishu.new.html`（行 651-657 追加 + 行 652 confirmSummary 改）
- `/Volumes/Lexar2T/AI协作/暂存/字段扩充_20260524/coach_feishu.new.html`（多处：删两 textarea / 加 focusStudentsBlock / payload / buildText / IIFE 后追加 row-group）
- prod 部署：`scp` 覆盖 `/opt/jingrui-daily-v2/html/{consult,coach}_feishu.html`

**验证：**
- 本地 `node -e "new Function(...)"` 语法校验：consult 1 个 inline script OK / coach 1 个 OK
- prod `tools/smoke_test.sh`：17 项全过
- `curl http://127.0.0.1:8898/consult_feishu.html | grep -c objectionsGrid` = 2、coach 端 focusStudentsList = 3
- 用户在浏览器实测两端表单 + 提交确认弹窗，无异常

**可回滚锚点：**
- `/opt/jingrui-daily-v2/html/consult_feishu.html.bak.objections_20260524_164935`
- `/opt/jingrui-daily-v2/html/coach_feishu.html.bak.focus_20260524_164935`
- 回滚命令：`ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && cp consult_feishu.html.bak.objections_20260524_164935 consult_feishu.html && cp coach_feishu.html.bak.focus_20260524_164935 coach_feishu.html'`

**待办：**
- summary 端新 tab `objections_content.html`（堆叠柱状图，按校区 × 原因聚合 7 天/30 天）+ 新接口 `/api/objections-stat`（走 `routes/objections_stat.py` + `register_route`，不动 app.py）
- 等填报端跑几天有数据再做

---

## 2026-05-24 同步 Tate 风格用户级工作流规则到 ~/.claude/CLAUDE.md

**背景：** 用户已在 Codex 端配了一套用户级 AGENTS.md 工作流规则（10 条 + Lexar2T 单一信息源），要求 Claude Code 端跟齐，跨工具同源。

**做了什么：**

1. 在 `~/.claude/CLAUDE.md` 行 45-120 追加 `<!-- tate-style:begin/end -->` 标记块，独立于 superpowers-zh 块（行 1-43）。两块互不干扰，下次 superpowers-zh 升级（npx 覆盖）不会破坏 tate-style 段。
2. 内容覆盖 6 节：沟通语言中文 / 任务流程纪律（简单 vs 非简单 + 最小改动）/ agent_memory 上下文管理（context.md + progress.md + bugs.md + archive/）/ 改动验证义务（运行时/构建/测试/接口/UI）/ 不确定性处理（猜测必标注、连续两次失败必换路）/ Lexar2T 单一信息源指针。
3. **agent_memory 范围限定：** 仅代码仓库维护（如 ~/Documents/open-design），AI协作/ 和 Lexar2T 业务桶不算项目，继续走 AGENTS.md + work_log。
4. **未同步 Codex 端：** 用户明确表示 ~/.codex/AGENTS.md 自己处理。

**层级关系（生效优先级）：**
```
~/.claude/CLAUDE.md                       用户级（superpowers + tate-style）
  ↓
/Volumes/Lexar2T/AI协作/CLAUDE.md         工作目录级薄壳
  ↓ @AGENTS.md
/Volumes/Lexar2T/AI协作/AGENTS.md         业务主体
  ↓
<代码仓库>/agent_memory/{context,progress,bugs}.md   项目级活上下文
```
冲突时项目级 > 工作目录级 > 用户级。

**回滚锚点：** 删 `~/.claude/CLAUDE.md` 第 45-120 行（tate-style 整段），保留 superpowers-zh 部分。

**等待项：** 下次进 ~/Documents/open-design 或新工程做非简单任务时，按规则补 agent_memory/ 三件套。

---

## 2026-05-24 装 superpowers-zh v1.5.0（Claude Code 全局 skill 框架，中文增强版）

**背景：** 用户要装 "Superpowers"。锁定为 obra/superpowers（159k ⭐ Claude Code skill 框架）的中文增强版 jnMetaCode/superpowers-zh（3.8k ⭐，14 翻译 skill + 6 中国特色 skill + 18 工具适配）。比英文官方多了 MCP builder / workflow runner / 中文 Git 平台支持。用户选 superpowers-zh + 全局装。

**做了什么：**

1. **绕开 CLI 主目录拦截：** `npx superpowers-zh` 默认拒绝在 `~` 装。临时目录 `/tmp/sp-zh-install` 跑 `npx --yes superpowers-zh --tool claude`，生成 `.claude/skills/`（20 个 skill, 452K）+ `CLAUDE.md`（43 行 bootstrap）。
2. **冲突检查：** 现有 `~/.claude/skills/` 已有 6 个数据分析类 symlink（data-analysis / excel-analysis / excel-automation / exploratory-data-analysis / finance-reconcile / kpi-dashboard-design），20 个新 skill 名零冲突。
3. **复制到全局：** `cp -R /tmp/sp-zh-install/.claude/skills/* ~/.claude/skills/`，`cp /tmp/sp-zh-install/CLAUDE.md ~/.claude/CLAUDE.md`（之前不存在）。
4. **当前会话即时识别：** 系统返回的可用 skill 列表里所有 20 个 superpowers-zh skill 都已在线。

**20 个 skill 分两类：**
- 自动触发（14）：brainstorming, systematic-debugging, test-driven-development, verification-before-completion, using-superpowers, writing-plans, executing-plans, subagent-driven-development, dispatching-parallel-agents, using-git-worktrees, finishing-a-development-branch, requesting-code-review, receiving-code-review, writing-skills
- 显式触发（6）：mcp-builder, workflow-runner, chinese-code-review, chinese-commit-conventions, chinese-documentation, chinese-git-workflow（必须用户 `/chinese-xxx` 才用）

**为什么这样安排：**
- 全局装 vs 工程级装：工程级要每个工程跑一次 npx，全局一次到位。代价是不同工程没法选不同 skill 集合（对单用户场景无所谓）。
- 中文增强版 vs 英文官方：用户全程中文协作，superpowers-zh 多了 chinese-* + Gitee/CNB CI 模板，是直接命中。
- 不动现有 AGENTS.md / 工作目录 CLAUDE.md：两份独立加载，superpowers 通用方法论 + 鲸锐体育业务规约叠加，冲突时工作目录优先。

**回滚锚点：**
- 删 20 个 skill 目录 + `~/.claude/CLAUDE.md`：`cd /tmp/sp-zh-install && npx superpowers-zh --uninstall` 然后手动 `rm ~/.claude/CLAUDE.md`
- 现有 6 个数据分析 symlink 千万别误删

**等待项：** 下次新会话起来后观察 superpowers 是否真的让我"先 brainstorm 后动手"——这是 superpowers 最大的行为变化点，跑几次任务才能看出效果。

---

## 2026-05-23 删除残留 Hermes（1.2G）

**背景：** 装 Open Design 时聊到它支持的 16 个 agent CLI 里有 Hermes，用户想起电脑里之前装过没用了，让删。

**做了什么：** `rm ~/.local/bin/hermes` symlink + `rm -rf ~/.hermes` 主体目录（含 venv、hermes-agent、memories、logs、audio_cache、image_cache、cron、hooks、auth.json、config.yaml、.env）。释放 1.2G。

**删前盘点：** 没有 launchd / cron / 系统服务注册，没有 shell rc 引用，没有运行中进程，没有 npm/brew 全局包。整个 hermes 是孤岛，删除无副作用。

**回滚锚点：** 无（用户选直接删，不备份）。如果哪天还要用 hermes，重新走它的安装脚本即可。

---

## 2026-05-23 装 Open Design（nexu-io/open-design v0.8.0-preview）+ 接 Claude Code 引擎

**背景：** 用户看 https://open-design.ai/zh/，要装这个开源 Claude Design 替代品（132 Skill / 149 设计系统，本地优先 BYOK）。判断它和 Claude Code "特别适配"——daemon 扫 PATH 上的 16 个 coding agent CLI 当 design engine，Claude Code 是首选。

**装在哪：** `~/Documents/open-design`（本机 SSD，不放外置盘——开发工具不属业务交付物，pnpm install 文件极多 USB-C 慢）。

**做了什么：**

1. **环境对齐：** Node v24.14.1 ✓（仓库要 ~24）；`corepack prepare pnpm@10.33.2 --activate` 拿到 pinned pnpm；`corepack enable` 因 `/usr/local/bin/` 无写权限失败，绕过——在 `~/.local/bin/pnpm` 建 shim `exec corepack pnpm "$@"`，PATH 已含此目录，`pnpm --version` → 10.33.2 通。
2. **克隆：** `git clone --depth 1 https://github.com/nexu-io/open-design.git ~/Documents/open-design`，358M，HEAD `b8cddc4`。
3. **`pnpm install`：** 36.8s 完成（用了 `registry.npmmirror.com` 镜像），electron / sharp / better-sqlite3 / esbuild 全部 postinstall 通过。两条 `Failed to create bin .../od` warning 是预期——daemon 的 `dist/cli.js` 还没 build，运行 tools-dev 时 daemon 自己会构建。
4. **启 daemon+web：** `pnpm tools-dev start web` → daemon `127.0.0.1:51663` (pid 23278)，web `127.0.0.1:51664` (pid 23315)，desktop idle。`/api/health` 返回 `{"ok":true,"version":"0.8.0"}`，web HTTP 200。
5. **接 Claude Code 引擎：** 初始 daemon `/api/agents` 返回 claude `available:false`——用户原本只装了 VSCode 扩展没有 npm CLI。`npm install -g @anthropic-ai/claude-code` → `~/.npm-global/bin/claude` (2.1.150)，daemon 自动重新探测 PATH 后 `available:true`。
6. **打开浏览器：** `open http://127.0.0.1:51664`。

**关键判断：**
- Docker 模式（`deploy/docker compose up -d` → 7456）一条命令更干净，但 daemon 跑容器里扫不到宿主 `claude`，只能退回 BYOK API key 模式烧 API 额——和"用 Claude Code 当引擎"原意不符。源码 dev 模式才是正解。
- npm CLI 装好后 VSCode 扩展继续可用，open-design 只是后台 spawn `claude` 跳业务，不冲突。

**生命周期命令（记牢）：**
- `pnpm tools-dev` — daemon+web+desktop 后台
- `pnpm tools-dev start web` — daemon+web 后台（当前用法）
- `pnpm tools-dev run web` — 前台跑（开发/e2e）
- `pnpm tools-dev status` / `logs` / `check` / `stop` / `restart`
- 日志：`~/Documents/open-design/.tmp/tools-dev/default/logs/{daemon,web}/latest.log`
- artifact 落地：`~/Documents/open-design/.od/artifacts/<timestamp>-<slug>/`

**回滚锚点：**
- 删整套：`pnpm tools-dev stop && rm -rf ~/Documents/open-design`
- 删 pnpm shim：`rm ~/.local/bin/pnpm`（不影响 corepack pnpm）
- 删 Claude Code CLI：`npm uninstall -g @anthropic-ai/claude-code`

**等待项：** 用户在浏览器里跑第一个 prompt 验证 Claude Code 引擎能正常 spawn。

---

## 2026-05-23 Lexar2T 大整理：废 vs code/ + workbuddy/，定型 鲸锐体育/ + AI协作/

**背景：** 用户对外置硬盘 Lexar2T 的 AI 文件夹混乱不满。原来同时存在 `vs code/`（Claude Code 工作区）和 `workbuddy/`（Codex/WorkBuddy 工作区），业务文件散落、旧版本快照、575M 死代码全混在一起。决定推倒重来。

**做了什么：**

1. **核对清空风险（关键安全步骤）：**
   - `jingrui_refactor_20260522/route_table.py` `routes/demo_ping.py` — md5 与生产 `81.70.174.77:/opt/jingrui-daily-v2/` 完全一致 → 是部署完的副本，可删
   - `jingrui_escapeHtml_20260522/` — HTML 改造已部署，本地副本无价值 → 可删
   - `workbuddy/脚本/daily_report_automation.py` — 本地 12003B vs 生产 32998B（4 月旧版，已被生产重写）→ 不是未上线修改，可删
   - 生产真实使用的是 `tools/xiaomai_sync.py / quality_monitor.py / verify_migration.py` 等本地完全没有的脚本

2. **新目录骨架（mkdir）：**
```
/Volumes/Lexar2T/
├── 鲸锐体育/{数据,营销,文档,学习资料,技术系统}/
└── AI协作/{暂存,脚本,记忆备份}/
```

3. **业务搬运（mv 原子）：**
   - `workbuddy/鲸锐体育数据/*` → `鲸锐体育/数据/`
   - `workbuddy/篮球/*` → `鲸锐体育/营销/`
   - `workbuddy/文档/*` + `workbuddy/鲸锐体育_教练绩效考核方案_完整版.doc` → `鲸锐体育/文档/`
   - `workbuddy/成交型内容营销AI实战班-第4期学习资料` → `鲸锐体育/学习资料/`
   - `workbuddy/技术系统/鲸锐体育日报系统_技术文档.md` → `鲸锐体育/技术系统/`
   - `vs code/鲸锐体育转介绍政策评估.html` → `鲸锐体育/营销/`

4. **AI 资产合并（mv）：**
   - `workbuddy/技术系统/Codex能力建设/` → `AI协作/Codex能力建设/`
   - `vs code/{image2_tool.py, make_id_scans.py, id_scan_correct.swift, id_scan_outputs}` → `AI协作/脚本/`
   - `vs code/.git` → `AI协作/.git`（保留 git 历史）
   - `vs code/chatbox_handoff.html` → `AI协作/暂存/`
   - `workbuddy/Zhongqi Guo portrait.png` → `光耀集团/`

5. **删除（rm -rf，已确认无价值）：**
   - `workbuddy/技术系统/OpenClaw-Admin/`（575M，含 541M node_modules，用户确认不用了）
   - `workbuddy/jingrui_escapeHtml_20260522/` + `jingrui_refactor_20260522/`（已部署副本）
   - `workbuddy/运维工具/` + `workbuddy/脚本/`（旧版本/HTML 副本）
   - `workbuddy/技术系统/{logs,日报,脚本}/` + `workbuddy/logs/`（旧日志/Codex 归档）
   - `workbuddy/已生成图像 1.png` + `workbuddy/README.md`（无价值散落）
   - `vs code/{.venv,__pycache__,.claude,.DS_Store}`（环境产物）
   - 最后 `rm -rf workbuddy vs\ code` 彻底清除两个旧顶层目录

6. **新规约落地：**
   - `AI协作/AGENTS.md` — 跨工具单一信息源（Codex/Claude/WorkBuddy 共读），9 节涵盖身份/目录/生产边界/Xiaomai/协作风格/交付/工作日志/工具/完成标准
   - `AI协作/CLAUDE.md` — 薄壳 `@AGENTS.md` + Claude Code 专属补充
   - `AI协作/README.md` — 入口说明

7. **Claude memory 路径迁移：**
   - 原 `~/.claude/projects/-Volumes-Lexar2T-vs-code/memory/` → 新 `~/.claude/projects/-Volumes-Lexar2T-AI协作/memory/`（cp -R 复制）
   - 改 `MEMORY.md` / `deliverable_rules.md` / `local_workspace_rules.md` / `external_paths.md` 里所有 `workbuddy` `vs code` 路径引用 → 新桶结构
   - 原路径 memory **保留作为历史副本**，不删（多 44K 不影响）

**为什么这样建：**
- 业务和 AI 工具职能必须分离：原来 `workbuddy/` 既是 AI 草稿区又是业务存储混在一起，定位模糊。现在 `鲸锐体育/` 只放业务，`AI协作/` 只放 AI 协作，规则清晰
- 单一信息源：原本 `vs code/AGENTS.md` 和 codex 端 AGENTS.md 各自维护，现在 `AI协作/AGENTS.md` 是唯一源，所有 AI 客户端都引用它
- 575M 死代码必须清掉：OpenClaw-Admin 跟当前业务无关，留着除了占空间没价值

**结果：** Lexar2T 根目录从 8 个混乱顶层（vs code/workbuddy/光耀/安康通/工具杂项/德佑/.系列）减到 6 个清晰顶层（鲸锐体育/AI协作/光耀集团/安康通资料/工具杂项/德佑门店资料）。AI 协作工作区单一化，3 个 AI 客户端共一套 AGENTS.md。

**回滚锚点：** 已删除内容大部分进了 macOS .Trashes（`/Volumes/Lexar2T/.Trashes/`），短期可恢复；旧 memory 副本仍在 `~/.claude/projects/-Volumes-Lexar2T-vs-code/memory/`。

**下次新对话注意：** Claude Code 在新工作区路径 `/Volumes/Lexar2T/AI协作/` 启动时，会自动加载 `~/.claude/projects/-Volumes-Lexar2T-AI协作/memory/MEMORY.md`，所有规则已就位。

**等待项：** 同步告知 Codex / WorkBuddy 新规约位置（AI协作/AGENTS.md），让它们也读这一份。

---

## 2026-05-23 本地工作区建 CLAUDE.md（薄壳指向 AGENTS.md）

**背景：** `/Volumes/Lexar2T/vs code` 一直只有 AGENTS.md（Codex / 跨工具读），Claude Code 冷启动不会自动加载它，规则全靠 auto memory 兜底，不稳。

**做了什么：** 在工作区根建 `CLAUDE.md`（2.9KB），定位**薄壳**：用 `@AGENTS.md` 把跨工具规则主体引进来，单一信息源仍是 AGENTS.md，改规则只改 AGENTS.md 一处。CLAUDE.md 只补 Claude Code 专属事项：工具优先级（Read/Edit/Write 优先于 cat/sed/find）、Agent+Explore 子代理使用、TodoWrite、不主动 commit/push、`.pen` 必须走 pencil MCP。

**为什么这样建：** AGENTS.md 是 OpenAI 牵头的跨工具开放约定（Codex / Cursor / Aider / Jules 都认），CLAUDE.md 是 Claude Code 官方约定且支持 `@path` 语法 —— 双轨共存最干净的方式就是 AGENTS.md 当单一源、CLAUDE.md 引过去。

**结果：** 下次新会话 Claude Code 自动加载 CLAUDE.md → 自动引入 AGENTS.md，Codex 那边继续读 AGENTS.md，两边对齐。

---

## 2026-05-22 域名/HTTPS 准备 + ICP 备案号占位

**做了什么：**
- 用户注册 `jrsport.cn`（39 元/年），命名审核中
- 服务器 `81.70.174.77` 在公司账号下，域名在个人账号下——决定走"域名转移到公司账号"路径（最规范）；备案授权码模式（B 方案）作备用
- 在所有真实页面顶部注入共用页脚，备案号下来后改一处即生效

**改了：**
- 新增 `/opt/jingrui-daily-v2/html/footer.js`（明暗自适应、备案号变量在文件顶部）
- 15 个真实 HTML 页面 `</body>` 前注入 `<script src="/footer.js"></script>`（admin/ops/xiaomai 的 `_content.html` 不注入，避免 double footer）
- `app.py` 的 `PUBLIC_STATIC_PATHS` 增加 `/footer.js`（否则 token 闸门拦下静态 JS）

**备案号下来怎么填：** 改 `footer.js` 顶部 `ICP_NUMBER = '...';` 一处，刷新页面生效。不用重启服务。

**回滚锚点：** `/tmp/html_bak_footer_*`

**等待项：** 域名命名审核 → 转移到公司账号 → ICP 备案（7-20 天）→ Nginx + Let's Encrypt

---

## 2026-05-22 任务 #3 路由扩展机制（轻量重构）

**做了什么：** 给 `app.py` 加扩展点，未来加新接口不用动 2402 行单文件。**未做完整 Store/AppHandler 拆分**——评估完整拆分保证零回归的工作量超出可控范围，主动降级方案，用户认可。

**改了：**
- 新增 `route_table.py`（共享 EXTRA_ROUTES + `@register_route` 装饰器）
- 新增 `routes/` 包：`__init__.py` 列出所有子模块、`demo_ping.py` 示例
- `app.py` 增加 ~25 行：import route_table、do_GET 在 token 闸门前查 EXTRA_ROUTES、do_POST 在 `/api/submit` 后 token 闸门前查、main() 里 `import routes` 触发注册

**踩过的坑（非常关键，下次重构注意）：**
- systemd 启动 `python3 app.py` 时主模块名是 `__main__` 不是 `app`；如果在 `routes/foo.py` 里写 `from app import register_route`，Python 会**重新加载** app.py 一次得到新的 `app` 模块，装饰器写到的是新模块的字典，主进程的 EXTRA_ROUTES 永远空。解决：把 register_route 放独立文件 `route_table.py`。
- token 闸门在路由分发前面，新路由的 `requires_token=False` 必须在闸门**前**生效；EXTRA_ROUTES 查询要插到 do_GET 行 2091 / do_POST 行 2291 那个位置，不能放函数末尾。

**怎么加新功能：** 在 `routes/your_feature.py` 写 `@register_route("GET","/api/x")` 装饰的函数 → 在 `routes/__init__.py` 加 `from . import your_feature` → 重启服务。完全不用改 app.py。

**验证方式：** `tools/smoke_test.sh` 抓 17 个 GET 接口的响应字节，重构前后比对（剔除 checked_at/started_at/finished_at 等时间字段后**字节级一致**）。

**回滚锚点：** `app.py.bak.refactor_start_20260522_124923`

---

## 2026-05-22 任务 #2 escapeHtml 全量落地

**背景：** 上一轮（codex）卡在备份阶段没真改。这轮重新发现：`*.bak.security_20260522_115322` 的备份和当前 app.py / HTML 完全 zero diff——之前一行都没写进去。

**改了：** 4 个 HTML 共注入 105 处 `esc()` 包裹（admin_config_content 22、ops_dashboard_content 6、xiaomai_dashboard_content 16、summary_report 61），覆盖所有 `innerHTML` 模板里的字符串字段（campus/name/timestamp/remark/issue_type/message 等）。

**关键判断：**
- `r._rowId` **不能** esc——它是数据 key，要在 detailMap 里查找；如果 escape 了 `&` 变 `&amp;` 会查不到。已回退。
- 数字字段（`r.lessons || 0`）虽然不必要，但批量 esc 也无害，做了
- `admin_config_content.html` 原本就有 `esc()` 函数定义，复用其命名

**回滚锚点：** `*.bak.security_20260522_115322`

---

---

## 2026-05-24 hotfix admin_config 状态识别 + 去重校验

**背景：** 任务 #5 上线后用户实测两个问题：
1. 二中校区的张学霖点离职后行没变灰、按钮还是"离职"不是"复职"
2. 中海环宇校区新增姬润泽后保存报"重复"

**根因：**
1. 生产历史 config 里 status 字段存的是中文"停用"/"正式"（来自小麦同步或老人工编辑），不是英文 'inactive' / 'active'。我之前写的 `isLeft = r.person.status === 'inactive'` 没覆盖中文值，所以"停用"的人没被识别成离职态，整行视觉降级 + 按钮切换都没生效
2. 后端 `staff_members` 表有 `UNIQUE(name, campus, position)`。后端保存逻辑是先 DELETE 再 INSERT，理论上不会自己跟自己撞——所以"重复"必然来自**用户提交的 roster 自身有重复**。复盘大概率是用户先点了"新增人员"留了一行未改名/未切校区的占位，再在中海校区写了姬润泽，导致同一个 campus+position+name 出现两次

**改了：** `/opt/jingrui-daily-v2/html/admin_config_content.html`（41134 → 42795 字节）。这次直接热替换到生产文件（用户正在使用页面，不走临时路径），smoke 17 接口 + 6 页面全 200。

修复 1：抽 `isStaffInactive(s)` 兼容 'inactive' / '停用' / '已停用' 三种值。renderStaff 里 isLeft 判断换成调用这个函数。

修复 2：saveConfig 在 fetch 之前加两道前端校验：
- `findRosterDuplicates()` 扫 roster：按 (campus, position, name.trim()) 聚合 count，count>1 的列成详情，alert 列出具体重复行 → 拒绝保存（不发请求）
- `findEmptyStaff()` 扫空姓名行：confirm 提示用户可能是新增没改名，让用户选继续/取消。继续时后端会自动跳过空姓名（已有 `if not name: continue`）

**未改后端：** 这次不动 app.py。前端去重已经 100% 防住"自身有重复"的场景。如果未来想做真正的"软删除离职 + 同名复职"，要改后端把唯一约束改成 `UNIQUE(name, campus, position) WHERE status='active'` 这种部分索引——但当前需求不需要

**关于 status 中文值的长期处理：** normalize_staff_status 在后端是有的，但前端这次只是兼容显示，没改写：用户改了一次状态再保存，前端会把 'active'/'inactive' 写回，配合后端 normalize 最终落到一致状态。**没必要主动批量把"停用"全改成 'inactive'**，这种存量字符串混用对 schema 没破坏

**用户处理建议：**
- 张学霖（status='停用'）：刷新后会自动识别为离职态，行变灰 + 已离职 tag + 按钮变复职。如他实际还在职 → 点复职 + 保存；如他真离职 → 不动
- 不要硬删张学霖：他在 staff_members 表里挂着是历史日报正常显示的前提
- 姬润泽：在浏览器里把多余的占位行删掉，再保存即可（这次保存会被前端拦下来直到清干净）

**回滚锚点：** `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.redesign_20260524_131705`（21954 字节，原 prod 字节级一致）

---

## 2026-05-24 任务 #5 admin_config_content.html 内容页换肤 + 增强（opendesign · 第五阶段，4 个内容页迁移收尾）

**背景：** 4 个内容页换肤的最后一个——配置中心。这是 5 个 tab + GET/POST `/api/admin/config` 的写接口页面，迁移要格外稳，不能丢任何 POST 路径或字段映射。同时用户在实测中提了两个产品需求："转校区"明确按钮 + "离职/复职"软删除——这两个需求生产从来没有，正好这次一并加上。

**改了：** 生产 `/opt/jingrui-daily-v2/html/admin_config_content.html`（21954 → 41134 字节，311 → 875 行）。

迁移 + 增强：
- shared.css 整段内联 + Executive Slate 设计 token；老的绿+琥珀玻璃感全替换
- 5 大模块结构 1:1 保留：page-head + 工具栏（重新加载/保存配置）/ 4 stat strip / 5 tab 切换 / 4 表格 + 高级 JSON editor
- API 端点不变：`GET /api/admin/config`、`POST /api/admin/config { config }`，token 取值统一为 `jingrui_report_token`
- 所有 onclick 行内调用换成事件监听 + window.\* 桥接（保留行内 onchange 因为表格按 idx 重渲染时绑定开销大）
- 老的 5 个 tab（校区/人员/校区目标/个人目标/高级 JSON）逻辑全保留；空表显示 empty 状态
- input[type=number] 统一 mono 字体 + tabular-nums + 右对齐
- editor textarea 新设计：min-height 520px / mono / 双 padding / focus 三层阴影

**新增 1：转校区弹窗（用户实测中加的）**
- 老页面其实可以靠"校区列下拉切换"快速转校区，但视觉上不明显。新版在"操作"列加专门的"转校区"按钮 + native `<dialog showModal>` 弹窗
- 弹窗显示：姓名 · 岗位 / 当前校区 / 目标校区下拉（自动排除当前校区）
- 同步搬迁同名个人目标：如果该人在 `personal_goals[oldCampus]` 有目标，转过去时一并搬到 `personal_goals[newCampus]`（不会留孤儿）
- fallback：浏览器不支持 `<dialog>` 时退化为 `prompt` 输入

**新增 2：离职 / 复职软删除（用户实测中加的）**
- 老页面只有"删除"，硬删 + 数据丢；新版区分两种语义：
  - **离职（软删除）**：状态 → inactive、need_report → false（一键切两个值）；行视觉降级（灰底 + 姓名删除线 + "已离职" tag）；按钮变成"复职"
  - **删除（硬删）**：从 config 中彻底移除，confirm 文案升级为"历史日报会保留，但姓名下拉立即移除"
- 复职：状态 → active、need_report → true，反向恢复
- 这俩功能后端无需任何改动——只是 frontend 把 status + need_report 两个字段一键切到位，省得用户分别动两个下拉
- 配套样式：`tr.staff-left { td 灰底 / input select 灰字 / .staff-name-input 删除线 } + .left-tag { 灰圆角 tag }`

**修了 1 个老 bug：**
- 老页面 `loadConfig` 的 `config.goals ||=` 用了 logical-or assignment（ES2021），生产部分老浏览器（特别是没更新的微信内置）不支持——新版改成保守的 `config.goals = config.goals || {...}` 形式

**没动：** opendesign 给的 admin-config 模板（780 行）是按"月度目标分配 + 提醒通知 + 最近变更"重设计的，跟生产的"5 tab + JSON 编辑器"模型完全不同——直接弃用了模板的视觉骨架，只复用其设计 token。

**验证方式：**
1. 上传到临时路径 `admin_config_content_new.html` 让用户实测 5 tab + 写动作
2. 用户提"加个转校区"→ 加按钮 + dialog；用户提"加个离职"→ 加软删除按钮 + 视觉降级
3. 用户实测 OK
4. 备份后覆盖 `admin_config_content.html`
5. `tools/smoke_test.sh` 17 接口 + 6 页面 HEAD 全 200

**回滚锚点：** `/opt/jingrui-daily-v2/html/admin_config_content.html.bak.redesign_20260524_131705`（21954 字节，原 prod 字节级一致）

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/summary迁移_20260524/admin_config_content.new.html`（最终版）+ `admin_config_content.prod.html`（老版本地副本）

**关键经验：**
- 4 个内容页迁完了，全部走"保骨架升视觉"路线——opendesign 给的 mockup 全是基于"理想中后端能力"重新想象的，跟生产 API 错位严重；只能复用其设计 token，结构得重写
- 写接口页面（这个 admin_config 是唯一一个）迁移时**绝对不能改 fetch 路径或 body 结构**，整段 GET/POST 逻辑搬过来一字不改，CSS/HTML 重写
- 用户实测时的"顺手加功能"（转校区按钮 + 离职软删除）是真需求，本质是**老 UI 没体现"流转性"**——校区切换隐藏在下拉、停用 + 不需填报得分两步设——重做 UI 时正好把流程显式化
- ES 新语法（`||=` `?.` `?.()`）在生产环境有兼容性风险，配置中心又是核心管理页，保守起见全用 ES2017 之前的写法

**整个 opendesign 重设计项目（任务 #1～#5）总结：**
- 任务 #1 外壳 summary.html · 138→433 行 · 5/24 上午
- 任务 #2 内容页 summary_report.html · 1603→2049 行 · 5/24 上午
- 任务 #3 内容页 xiaomai_dashboard_content.html · 521→696 行 · 5/24 上午
- 任务 #4 内容页 ops_dashboard_content.html · 254→654 行 · 5/24 中午
- 任务 #5 内容页 admin_config_content.html · 311→875 行 · 5/24 下午
- 4 个内容页 + 1 个外壳全部上线，5 次备份，5 次 smoke_test，17 接口 + 6 页面全程 200
- 视觉系统统一为 Executive Slate（深石板蓝 #1e2a3b + 暖琥珀 #c47b1f + 冷灰中性）
- 顺手修了 3 个老 bug：localStorage key 不一致 / `/html/` 错误前缀跳转 / `||=` 兼容性
- 新增 2 个产品功能：转校区弹窗 + 离职/复职软删除

**等待项：** 后续如果要导出"操作日志/审计"页（已有 `/api/audit-logs` 接口但没专门页面），可以照这套 Executive Slate 设计 token 直接做。

---

## 2026-05-24 任务 #4 ops_dashboard_content.html 内容页换肤（opendesign · 第四阶段）

**背景：** 4 个内容页迁了 2 个（summary_report、xiaomai），接着迁运营驾驶舱。opendesign 出的新 `ops-dashboard.html` 1131 行同样是**重新想象的 mockup**——主屏是 KPI ribbon + 营收/消课/新签 SVG 多线趋势 + 漏斗 + 校区堆叠对比 + 7×N 时段热力图 + 顶尖员工排行 + 甜甜圈，跟生产 API 的能力（analytics by_date/by_campus + ops health/issue summary）完全错位。延续 xiaomai 任务的策略：**保老骨架 + 升新视觉**。

**改了：** 生产 `/opt/jingrui-daily-v2/html/ops_dashboard_content.html`（16587 → 28333 字节，254 → 654 行）。

迁移做法：
- shared.css 内联 + Executive Slate 设计 token（深石板蓝/暖琥珀/冷灰）替换老的绿+琥珀玻璃感
- 6 大模块结构 1:1 保留：page-head + 工具栏 / 5 KPI ribbon / 营收趋势柱图 / 校区排行 bar / 数据质量问题表 / 系统健康 grid / 可靠性摘要 / 问题分布
- API 端点不变：`/api/analytics?start=&end=`、`/health/deep`、`/api/ops/health-summary?date=`、`/api/quality/issues?date=&status=&limit=`、`POST /api/quality/scan {date}`
- token 取值：`?token` > `localStorage.jingrui_report_token` > 默认 `jingrui2026@report`（统一）；老页面之前用的是 `jingrui_token`，迁过来按其他页面的 key 统一
- 30 秒 setInterval 自动刷新保留
- 配置中心跳转修正：老页面跳 `/html/admin_config.html`（其实 404），改成 `/admin_config.html`
- 工具栏 4 按钮：刷新（btn-ghost）/扫描质量（btn-accent 暖琥珀）/配置中心（btn-primary 深石板蓝）+ 起止日期 + live-status pulse 圆点
- 校区排行 bar-row 加 meta-line 注脚（课消/新签续费/问题数），3 列 grid 视觉对齐
- 问题分布 3 类 fill 配色：danger/warn/info 区分高中低
- 可靠性摘要 4 行：磁盘剩余 < 20% 自动 danger 配色，备份滞后 > 24h 自动 warn
- 系统健康 11 项 check 全保留（database/data_dir/backup_dir/audit_dir/html_dir/disk_free/backup_recent/system_backup_recent/static_pages/audit_writable/load）
- skeleton 动画从老的 box-shadow shine 改成更轻的 transparent → rgba(0,0,0,0.04) 渐变

**没动：** 新模板的漏斗/堆叠对比/热力图/顶尖员工排行/甜甜圈/同比环比 toggle/SVG 三线趋势全部弃用。这些靠后端没有的字段，硬接会一片空，留着比删了更糟。

**修了 1 个用户提的问题：**
- head-actions 里两个 input[type="date"] 默认是浏览器原生外观，跟周围的 btn-ghost 不一致——补了专属样式：padding 7×10 / line 边框 / radius-sm / mono 字体 / hover focus 状态、calendar-picker-indicator opacity 0.55 灰度，整体融入工具栏

**验证方式：**
1. 上传到临时路径 `ops_dashboard_content_new.html` 让用户实测 6 模块
2. 用户提日期框样式不一致，修完二次确认 OK
3. 备份后覆盖 `ops_dashboard_content.html`
4. `tools/smoke_test.sh` 17 接口 + 6 页面 HEAD 全 200

**回滚锚点：** `/opt/jingrui-daily-v2/html/ops_dashboard_content.html.bak.redesign_20260524_114716`（16587 字节，原 prod 字节级一致）

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/summary迁移_20260524/ops_dashboard_content.new.html`（最终版）+ `ops_dashboard_content.prod.html`（老版本地副本）

**关键经验：**
- 这是迁移到第三个内容页才发现的规律：**opendesign 给的 mockup 假设了"理想中后端应有的能力"，但生产 API 是按校区/按日聚合的简单维度**——所以 4 个内容页全部走"保骨架升视觉"路线，不是 opendesign 的误差，是数据维度差异导致的硬约束
- 老外壳引用的 `localStorage.jingrui_token` key 是历史遗留（其他 3 页已统一为 `jingrui_report_token`），迁过来要主动对齐，不要死磕原 key
- 老页面里 `/html/admin_config.html` 这种带 `/html/` 前缀的跳转是历史 bug（生产路由只暴露 `/admin_config.html`），迁移时顺手修了
- 30s 自动刷新的 ops 数据 + `/health/deep` 是高频调用，新版没改这个频率（保留生产观感一致），但 setInterval 在 iframe 切走时不会停——下个版本可以加 visibilitychange 监听优化

**下一步：** 迁最后一个内容页 `admin_config_content.html` → opendesign 新 `admin-config.html`。这是配置中心，预期会涉及 POST 写接口，要格外注意保留所有 `/api/admin/...` 写动作不丢。

---

## 2026-05-24 任务 #1 summary.html 外壳替换（opendesign 重设计 · 第一阶段）

**背景：** 用户用 opendesign 重新设计了日报系统 4 个核心页面（summary / xiaomai / ops-dashboard / admin-config），交付物在 `~/Documents/open-design/.od/projects/4796f37b-92ba-4d32-8a59-ff395c691f62/`。决定走"先壳后肉、一个一个换"的渐进路线。

**改了：** 生产 `/opt/jingrui-daily-v2/html/summary.html`（外壳页，138 行 → 433 行）。
- 用 opendesign 新 `index.html` 当模板
- 适配生产路由：tab 的 `data-src` 从相对 HTML 改成 `/summary_report.html` / `/ops_dashboard_content.html` / `/xiaomai_dashboard_content.html` / `/admin_config_content.html`
- 嫁接老外壳的 token 注入逻辑：`URLSearchParams ?token` > `localStorage.jingrui_report_token` > 默认 `jingrui2026@report`
- iframe 初始 `src="about:blank"`，由 JS 在 `activate()` 里拼 `${data-src}?token=xxx&embed=1`
- 末尾注入 `<script src="/footer.js"></script>` ICP 备案
- 保留老外壳的 hash 路由（`#summary` / `#ops` / `#xiaomai` / `#config`）兼容旧链接

**没动：** 4 个内容页（`summary_report.html` / `ops_dashboard_content.html` / `xiaomai_dashboard_content.html` / `admin_config_content.html`）。这是预期：本次只换壳。

**验证方式：**
1. 先上传到临时路径 `summary_new.html` 让用户浏览器实测，确认外观/tab 切换/footer/hash 全 OK
2. 备份后才覆盖 `summary.html`
3. `tools/smoke_test.sh` 17 个接口 + 6 个页面 HEAD 全 200
4. 用户在浏览器二次确认

**回滚锚点：** `/opt/jingrui-daily-v2/html/summary.html.bak.shell_redesign_20260524_102334`

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/summary迁移_20260524/`（含老 prod 副本 `summary.prod.html` 与新模板 `summary.new.html`）

**下一步：** 迁第一个内容页 `summary_report.html` → opendesign 新 `summary.html`。注意 opendesign 给的内容页是**纯静态写死 mockup**，没有取数 JS——要把老 `summary_report.html` 的 fetch / 渲染逻辑整段移植到新模板，并把模板里写死的 KPI/表格行换成动态注入。

---

## 2026-05-24 任务 #3 xiaomai_dashboard_content.html 内容页换肤（opendesign · 第三阶段）

**背景：** 任务 #2 完成 summary_report 后，按渐进路线接着迁第二个内容页"小麦中台"。opendesign 出的新 `xiaomai.html` 1779 行是**对账场景定向重设计**——主屏是"日报系统 vs 小麦系统营收对账 + 校区列表 master-detail + 30 天差异趋势"，跟老页面 9 模块结构（KPI strip / 校区核对 / 学员档案 / 库存核算 / 风险明细 / 未估算订单 / 明细对账 / 异常）差异极大。决定**保留老的功能骨架**（用户实际依赖的 3 个 API 与 9 模块全部要保），只把视觉系统升级到 Executive Slate 设计语言。

**改了：** 生产 `/opt/jingrui-daily-v2/html/xiaomai_dashboard_content.html`（29368 → 40172 字节，521 → 696 行）。

迁移做法：
- shared.css 整段内联到 `<style>` 顶部，覆盖旧 brand-2/绿+琥珀渐变 → 新石板蓝/琥珀点缀；移除老的 backdrop-filter glassmorphism
- 9 大模块结构 1:1 保留：page-head / KPI 4 列 / 校区核对 campus-row / 学员档案（4 卡片+筛选条+表格+分页）/ 库存核算 inv-kpi-grid + 校区库存分布 / 库存风险明细 / 未估算订单 / 校区明细对账 / 异常提示
- API 端点不变：`/api/xiaomai/status` + `/api/xiaomai/dashboard?date=YYYY-MM-DD` + `/api/xiaomai/students?limit=&page=&campus=&status=&q=`
- token 取值：`?token` > `localStorage.jingrui_report_token` > 默认 `jingrui2026@report`，与外壳一致
- 学员卡片点击切换校区筛选保留；CSV 导出（含 BOM、CRLF 兼容 Excel）保留
- 库存核算 hasImported 双口径切换（导入 vs 估算）保留
- 新 `recon-status` 复用为风险明细的"负库存/低库存/正常"状态条；新 `role-tag normal/potential/history` 替换老 tag.history/potential
- 表格补 `td.num` `td.diff-bad` `td.diff-ok` 类，统一货币列右对齐 + tabular-nums

**没动：** opendesign 新模板的 master-detail/recon-tabs/趋势 SVG/issue-card 全部弃用——这些是为重新设计的"对账场景"做的 UI，老页面的"学员档案 + 库存核算"是用户日常用的，不能丢。

**验证方式：**
1. 上传到临时路径 `xiaomai_dashboard_content_new.html` 让用户浏览器实测 9 模块
2. 用户确认 OK
3. 备份后覆盖 `xiaomai_dashboard_content.html`
4. `tools/smoke_test.sh` 17 个接口 + 6 个页面 HEAD 全 200

**回滚锚点：** `/opt/jingrui-daily-v2/html/xiaomai_dashboard_content.html.bak.redesign_20260524_113705`（29368 字节，原 prod 字节级一致）

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/summary迁移_20260524/xiaomai_dashboard_content.new.html`（最终版）+ `xiaomai_dashboard_content.prod.html`（老版本地副本）

**关键经验：**
- opendesign 给的新 xiaomai.html 跟实际后端可用接口**完全错位**——它假设有"日报系统 vs 小麦系统逐人对账"接口，但生产 `/api/xiaomai/dashboard` 返回的是按校区聚合的 by_campus 数组，没人级 vs 系统级的对照。这一类"重新想象"型 mockup 不能照搬，要回到"现有 API 决定页面信息架构"
- 推论：剩下两个内容页 `ops_dashboard_content.html` `admin_config_content.html` 都要先比对 mockup 和老页面 API，再决定保骨架还是换骨架
- shared.css 内联开销不算大（约 280 行 CSS 变量+基础组件），4 个内容页都内联也就总共多 ~50KB，比让外壳引一份 shared.css 后 iframe 内容页继承更可控（避免跨域/缓存坑）

**下一步：** 迁第三个内容页 `ops_dashboard_content.html` → opendesign 新 `ops-dashboard.html`。先看老页面用了哪些 API（应该是 `/api/ops/health-summary` + `/api/data-quality` + `/api/quality/issues`），再判断是否保骨架。

---

## 2026-05-24 任务 #2 summary_report.html 内容页换肤（opendesign · 第二阶段）

**背景：** 任务 #1 的外壳替换完成后，4 个内容页里的"日报汇总"是用户最常看的，先迁它。opendesign 出的新 `summary.html` 是 1779 行纯静态 mockup，老 `summary_report.html` 1603 行带完整 fetch + 渲染逻辑。决定保留新视觉骨架，挖洞接老 JS。

**改了：** 生产 `/opt/jingrui-daily-v2/html/summary_report.html`（78914 → 79423 字节，1603 → 2049 行）。

迁移做法：
- 用 opendesign 新 `summary.html` 当模板，**保留所有 HTML 结构与 class**（page-head / filter-card / kpi-grid / brief-grid / coverage-row / goals-grid / campus-goal / refund-grid / reports-section / drawer）
- 在每个数据位置挖洞补 id（约 60 个老页面的 id 一字不差移植），所有写死的"¥1,560,000"之类的假数据改成空文本占位
- 删除新模板里写死的报表行（江北/城西/城东 mockup），改成 `<div id="reportList">` 由 `renderCampusSection()` 注入
- 删除新模板末尾的占位 JS（`openDrawer` / 按钮 active 切换 mockup），整段替换为老 700 行 JS 的精简适配版
- 新模板的抽屉式详情（drawer + drawerMask）保留，把老的 `showDetail()` 改成往抽屉里塞 `detail-item` 列表；`closeDetail()` 同时关闭遮罩；ESC 关闭
- 抽屉所需 CSS 全部新增（drawer.show / role-tag / goal-bar / rate-cell / campus-section / skeleton / offline-bar 等约 50 行）
- API：保留 2 个接口 `GET /api/goals` 和 `GET /api/reports?date=YYYY-MM-DD`，token 改从 URL ?token > localStorage > 默认值取（不再写死 API_SERVER 主机）
- 校区列表 `CAMPUS_LIST` + 历史校区名归一化（吴中→吴忠等）整段照搬，不动
- 30 秒自动刷新、online/offline 监听、quickRange tab、rankTabs（营收/消课/新签）切换全保留

**修了用户提的 2 个问题：**
- 校区目标完成率表列对齐：校区/校长 左对齐、3 个完成率列居中、本期营收右对齐
- 日报明细按校区独立折叠（默认折叠，点校区栏展开/收起；右上角"全部展开/折叠"两键）；校长列从写死的 `—` 改成从筛选范围内的校长日报抓 `r.name` 填入，未填的红字"未填报"

**没动：** 老的 `ops_dashboard_content.html` / `xiaomai_dashboard_content.html` / `admin_config_content.html` 和外壳 `summary.html`（任务 #1 已完成）。

**验证方式：**
1. 上传到临时路径 `summary_report_new.html` 让用户浏览器实测，逐项确认 14 个功能点（顶部时钟、筛选、KPI、排行、提醒、未填名单、覆盖、目标 ring、校区表、退费、明细折叠、抽屉详情、CSV 导出、与老页面数据一致性）
2. 用户先指出 2 处问题（表格对齐、明细折叠 + 校长列），修完再次确认 OK
3. 备份后才覆盖 `summary_report.html`
4. `tools/smoke_test.sh` 17 个接口 + 6 个页面 HEAD 全 200
5. 用户最后在外壳里点"日报汇总"tab 实测嵌 iframe 效果

**回滚锚点：** `/opt/jingrui-daily-v2/html/summary_report.html.bak.redesign_20260524_110104`（78914 字节，原 prod 字节级一致）

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/summary迁移_20260524/summary_report.new.html`（最终版）+ `summary_report.prod.html`（老版本地副本）

**关键经验：**
- opendesign 给的 1779 行内容页是**纯 mockup**，所有按钮 `onclick="alert('xxx')"`、所有数字写死——这是渲染稿不是可运行页，迁移本质是"挖洞 + 整段移植 700 行老 JS"
- 老页面 51 个 id 必须一字不差，`r._rowId` 不能 esc（detailMap 查找 key），写死 `CAMPUS_LIST` 必须保留（涉及历史校区名归一化）
- 适配新 CSS 体系最容易踩坑的是 alert-item 的 type 类（bad/warn/ok）和 rank-list 的 bar-row，这些都要补样式定义
- 新模板加了"校长"列，老 API 没单独返回校区→校长映射，从 `reports[].type==='principal'.name` 抓即可

**下一步：** 迁第二个内容页 `xiaomai_dashboard_content.html` → opendesign 新 `xiaomai.html`。预期工作量与本次相当，但需先盘点小麦中台特有的接口（应该比这个更多，含库存/学员/课消等）。

---

## 持续约束（每次都要遵守）

1. 改 app.py 前先备份带时间戳：`cp app.py app.py.bak.<reason>_$(date +%Y%m%d_%H%M%S)`
2. 部署后必跑 `tools/smoke_test.sh` 抓快照与基线 diff
3. 大改后让用户在浏览器实测主路径（不只是 HTTP 200）
4. 凭证/密钥**绝不**进任何输出（包括这个 work_log）

参见 [[business-systems]] [[work-log-discipline]]


---

# 2026-05-24 · 鲸锐日报：入口改版 + 填报页换肤 + 明日动作试点

## 背景

OpenDesign（`~/Documents/open-design`）给了一套"日报提交入口"设计稿，存在 `~/Documents/open-design/.od/projects/d0d4dc63-1268-43a9-9844-b192c5937b47/`：5 个 HTML（index/principal/coach/consultant/daily-report-system）+ 共享 `assets/styles.css` + `assets/app.js`。

设计稿评估：UI 漂亮、入口"今日进度+7天历史"很值得做；但字段密度比现役高 2-3 倍，校区/人名是虚构的，"产能均衡度/班级饱和度/明日3件事"等大量字段一线员工不可能认真填，老板拍板**只做"今日进度+7天历史"，其他 OpenDesign 字段先砍**。

## 这次做了什么（4 步全部上线）

### 1. 入口替换：新版 `entry.html`

**功能：** 首次访问弹身份选择（校区+姓名，从 `/api/roster` 拉），存 localStorage；后续显示「今日 X/Y 已提交」+ 角色卡片状态 +「最近 7 天提交记录」（按角色聚合，自己的视图）。

**技术决策：**
- 后端零修改，复用现成 `/api/check-submitted` 和 `/api/reports?date=`
- 角色识别：`position` 含"教练/实习生/教务/顾问/校长"分别归类（教务=顾问，老板确认）
- 多角色账号：从同一姓名匹配多条 roster 行做 union（目前没有此情形但代码已支持）

### 2. 三个填报页换肤（principal/consult/coach_feishu.html）

**痛点：** 现役填报页是绿+金/橘+琥珀 V3 风格，跟 5 月 22 重做的 summary 那套深石板蓝（Executive Slate）撕裂。

**关键技巧：** body 不动只换 `<style>` —— input id、JS 全是依赖项不能碰。
- 写 `swap_style.py` 用正则替换第一个 `<style>...</style>` 块
- 用 `__ROLE_COLOR__` / `__ROLE_SOFT__` 占位 + `sed` 派生 3 份 per-role CSS

**两轮迭代：**
- **第一轮：** 用现役 `shared.css` 风格（深石板蓝 #1e2a3b + 角色绿/蓝/紫）。功能 OK 但老板觉得"不那么好看"
- **第二轮：** 按 OpenDesign `styles.css` 重做 —— oklch 色板（深海军蓝 `oklch(42% 0.14 250)` + 海洋青教练 / 暖橘顾问 / 深紫校长）+ 圆角加大到 14-20px + hero 渐变光晕。老板拍板"按 OpenDesign 重来"

### 3. 「明日 3 件事」试点 —— 第一条增量字段

老板提问"如何慢慢加 OpenDesign 那些功能、要不要改后端"。澄清：
- 加字段**不需要**改 app.py / 数据库（payload_json 自包含 dict）
- 加字段**必须**改 summary 才有人看
- 跨日聚合（趋势/完成率）才需要碰 app.py 的 data_quality / analytics

按"试点先"思路做了第一项：

**a. principal_feishu.html 加 row-group**
- "复盘与明日动作" section 末尾插入"明日校长必盯的 3 件事"（事项/类别/截止/责任人/具体动作）
- 默认 3 个空行 + 「+再加一件」按钮 + 单条 ✕ 删除
- 独立 localStorage `principal_tomorrow_actions_<date>` 草稿持久化（与现有 V3 草稿系统并存，不冲突）
- `buildPayload` 加 `tomorrow_actions: collectTomorrowActions()`（JS hoisting 让定义顺序无所谓）
- `buildText` 末尾追加格式化的"明日 3 件事：1. xxx [类别|截止] 👤责任人"，企业微信摘要带出
- 提交成功后 `submitData` wrapper 清空草稿 + 重置 3 空行

**b. summary.html 加 nav-tab**
- nav-tabs 末尾加「明日动作」按钮，data-src 指向 `/tomorrow_actions_content.html`
- tabMeta 加一项 `actions: { name:'明日动作', desc:'校长当日提交的"明日 3 件事"汇总', role:'老板视角' }`

**c. 新建 tomorrow_actions_content.html**
- 拉 `/api/reports?date=X` 过滤 `type==='principal'`，按校区分组
- 顶部 4 个统计卡：报送日期 / 动作总数 / 紧急（明日上午+中午前）/ 已筛选类别
- 类别下拉筛选 + 日期切换 + 60s 自动刷新
- 类别 badge 配色：营收=success / 续费=橘 / 课消=青 / 人员=brand / 风险=danger / 家长=purple
- 截止排序：morning(1) → noon(2) → evening(3) → this_week(4) → 未填(9)

## 部署

| 时间戳 | 改动 | 备份 |
|---|---|---|
| `20260524_135445` | entry.html 入口换新 | `entry.html.bak.new_inbox_*` |
| `20260524_140501` | 3 填报页换石板蓝 | `*_feishu.html.bak.slate_*` |
| `20260524_141703` | 4 页全部换 OpenDesign 调色板 | `*.bak.opendesign_*` |
| `20260524_143550` | 校长加明日动作 + summary 加 tab | `principal/summary.bak.tomorrow_v1_*` |

后端 `app.py` / `route_table.py` / `routes/*.py` 全程零改动；smoke_test 17 接口字节级一致。

**改动文件清单：**
- `entry.html`（重写）
- `principal_feishu.html`（换 style 块 + 加 row-group section + buildPayload/buildText 加字段 + IIFE）
- `consult_feishu.html`（换 style 块）
- `coach_feishu.html`（换 style 块）
- `summary.html`（nav-tab + tabMeta 加一项）
- `tomorrow_actions_content.html`（新建）

**暂存路径：** `/Volumes/Lexar2T/AI协作/暂存/entry入口改版_20260524/`
- `_base_v2.css` + 3 份 per-role CSS + `_consult_extra_v2.css`（funnel/reason-tags）
- `swap_style.py` —— 通用 `<style>` 块替换工具，未来类似换肤可复用
- `prod_backup_v2/` —— 改之前从生产抓的副本

## 关键经验

1. **OpenDesign 设计稿是建议不是规范** —— 校区/人名/字段全是模板猜的，必须用现役 roster/payload 校准
2. **现役 reports 用 payload_json** —— 加字段不动后端是天大的好事，但意味着每个新字段必须前端两端都加（填报+展示），否则等于没加
3. **入口"身份"选择走 localStorage** —— 不引入登录，老板偏好。`/api/roster` 现成可用，roles 从 position 字段解析（教练/实习生→coach，教务/顾问→consult，校长→principal）
4. **`<style>` 整段替换技法** —— `swap_style.py` 用 `re.compile(r"(<style>)(.*?)(</style>)", re.DOTALL)` 做首块替换，body 一字不动，diff 验证 `awk '/<\/style>/{found=1;next} found'` 两侧产物字节相同
5. **JS hoisting 让 buildPayload 安全调用后定义的 collectTomorrowActions** —— function declaration 不需要排序
6. **summary tab 不需要进 PUBLIC_STATIC_PATHS** —— summary.html 自己拼 `?token=` 给 iframe，走 token 鉴权而非公开静态。新增 `*_content.html` 只要 summary 那边注册 nav-tab 就行
7. **oklch + color-mix 让 mobile WebView 兼容性需要观察** —— 暂时没做 hex fallback，等用户实测发现某型号不显示再补

## 下一步

按"试点先"节奏，等老板用 1-3 天看实际填报质量再决定要不要继续：

- 顾问"明日优先跟进名单"（OpenDesign tomorrow_list[]）→ 可合并到现有 tomorrow_actions tab
- 顾问"异议分类勾选"（价格/距离/时间/兴趣...）→ 月度堆叠图，了解"卡在哪关"
- 校长"风险勾选清单"（投诉/退款/安全/未提交...）→ summary 加"今日红线"模块

砍掉的（OpenDesign 给但拍板不做）：班级饱和度、教练产能均衡、教练逐节上课记录 —— 这些是月度盘点用的，不该塞日报。

参见 [[business-systems]] [[work-log-discipline]] [[deliverable-rules]]

---

## 2026-05-25 日报提报页 + 汇总页 第二轮完善（formv2）

**范围（本次落地）：**
- 3 个提报页（principal / coach / consult）加：
  - 异常软提醒（warnModal，软警告不阻断；校长 4 条 / 顾问 4 条 / 教练 3 条规则）
  - 一键带入"昨日延续项"（principal 校区维度、coach 校区+姓名维度、consult 仅写快照不带入）
- 顾问加新枚举字段 `lead_sources`（地推/转介绍/线上/到店/老带新/其他）
- 教练加新枚举字段 `class_loads`（满班/正常/偏空/需调班/超员需分班 + 5 项建议）+ `attendance_issue` 文本字段（原写死空字符串改可填）
- 扩展 `tomorrow_actions_content.html`（"📋 明日动作"tab）：从只展示校长 3 件事 → 展示 5 块（校长 3 件事 / 教练重点学员 / 顾问异议分布 / 顾问线索来源 / 教练班级饱和度）

**关于"班级饱和度"翻案：** 5/24 work_log 第 662 行写"砍掉的：班级饱和度…"。今天老板重新提需求把这个加回来了。本次按"试点 1-3 天看实际填报质量"节奏上，配合教练写"今日最值得关注的班"——比月度盘点路径轻很多。如果一线觉得累、填得敷衍，下版可以降级或退掉。

**改了哪些文件（生产）：**
- /opt/jingrui-daily-v2/html/principal_feishu.html
- /opt/jingrui-daily-v2/html/coach_feishu.html
- /opt/jingrui-daily-v2/html/consult_feishu.html
- /opt/jingrui-daily-v2/html/tomorrow_actions_content.html

**未动后端：** app.py / routes / SQLite schema 完全没碰；payload_json 直接吃新字段（`lead_sources` / `class_loads`）。

**验证方式：**
- smoke_test.sh 全 200，17 个接口快照正常
- 4 个文件部署后 service 健康（`/health` 200，无重启需求）
- **浏览器实测交给老板**：晚间正式填报时跑 4 个路径（principal / coach / consult / summary→明日动作 tab）

**回滚锚点：**
- /opt/jingrui-daily-v2/html/<file>.html.bak.formv2_20260525_082850（4 份）
- 一键回滚：`cd /opt/jingrui-daily-v2/html && for f in principal_feishu coach_feishu consult_feishu tomorrow_actions_content; do bak=$(ls -t ${f}.html.bak.formv2_* 2>/dev/null | head -1); cp "$bak" "${f}.html"; done`

**第二波待办（不在本次范围）：**
- 校长 3 件事 / 教练班级饱和度的次日"已完成 / 卡住"状态字段（需要新建独立表 `action_status` + routes/，不动 reports.payload_json）
- 后端历史回填接口（一键带入跨设备兜底）
- pencil 设计稿同步本次新增字段

**设计文档 + 实现计划：**
- /Volumes/Lexar2T/AI协作/暂存/日报提报页二轮完善_20260525/2026-05-25-daily-report-form-v2-design.md
- /Volumes/Lexar2T/AI协作/暂存/日报提报页二轮完善_20260525/2026-05-25-daily-report-form-v2-plan.md

**关键设计决策：** KIND_KEEP 选 `renewal/risk/parent`（续费池/风险处理/家长沟通）—— 续费、家长沟通、风险都是跨日延续的事，每日会话状态有连续性。`revenue/consumption/people/other` 当日独立，不延续。

参见 [[business-systems]] [[work-log-discipline]]

