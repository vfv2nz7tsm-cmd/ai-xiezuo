# User Profile

> Cursor 唯一 Agent 服务对象。规约真源：`/Users/sardguo/Desktop/AI工作台/AGENTS.md`；业务记忆入口：桌面 AI 工作台内的 Obsidian `首页.md`。

## Name

郭仲奇 / `sardguo`（可称「老板」）

## Preferences

- 默认中文；简洁直接、结论先行、可执行
- 「干吧 / 继续 / 执行吧 / 1 / 过 / ok」= 直接端到端执行，不再确认
- 能从上下文安全推断的就直接做
- 仅生产写、破坏性操作、凭证、真实业务风险时停下确认
- 战略/报告类交付必须有 HTML/PDF/PNG 等浏览器成品，Markdown 不能是唯一交付
- 设计风格：简洁克制高级感，排斥花哨配色
- 几乎不写代码，靠 AI 实现；改 UI 要真实点过，改 API 要真实调过
- **HTML/PDF 交付物：只看成品效果，不要打开源码。** Agent 写完 HTML 后必须在 macOS 执行 `open <路径>` 用默认浏览器打开；回复里只给一句话结论 + 文件路径备查，不要把用户引到编辑器里看代码

## Timezone

Asia/Shanghai（宁夏主业）

## Context

### 主业 · 鲸锐体育

- 宁夏光耀集团·鲸锐体育运动有限公司：法定代表人 / 总经理 / 高级运营
- 青少年小篮球培训，8 校区：一中、二中、吴忠、阅海、实验二小、湖畔、十二小、中海环宇
- 范围：多校区运营、课销、私域、NYBO、内容增长、薪酬考勤、内部数字化

### 副业

- 居然之家北京北四环店：新媒体、商户招商、短视频（2026-05 起）

### 进行中的建设

- 鲸锐日报 V2（生产云端）、小麦 API 只读集成、Obsidian 业务知识库
- 考勤系统 2026-06 上线准备、全自动工资表、企微私域迁移
- AI 营销素材生产线（40 天海报等）、Medvi 式获客体系

### AI 协作约定（2026-06-16 更新）

- **桌面 AI 工作台为唯一指定目录**：`/Users/sardguo/Desktop/AI工作台/`。用户已换新电脑，本机 1T 硬盘够用；`/Users/sardguo/Desktop/AI工作台/` 已合并进桌面，只作历史来源或可选备份。
- **Cursor 为唯一 Agent**：不再分 Codex / Claude Code / WorkBuddy 多轨；统一读 `AGENTS.md`，任务状态写 `agent_memory/`，实质工作写 `记忆备份/claude-memory-2026-05-23/work_log.md`（跨工具共用流水账）
- **Obsidian 规约长期记忆：** `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`（Codex 镜像 `~/.codex/memories/obsidian_vault_rules.md`）— 文件名禁日期后缀、索引表格化、卡片显示规则

### 鲸锐常用 Agent Skills（本机 `~/.codex/skills/`，Cursor 已符号链接）

| 技能 | 什么时候用 |
|------|------------|
| `guizang-ppt-skill` | 杂志风 / 瑞士风横向网页 PPT、分享型演示页 |
| `frontend-slides` | 动画丰富单文件 HTML 演示、PPT 转网页 |
| `jingrui-xiaomai-api` | 小麦 API 查询、课消/订单、接入排错 |
| `jingrui-hyperframes-video` | 鲸锐宣传/日报/活动短视频（HyperFrames） |
| `obsidian-cli` | 读写 Obsidian 知识库、搜索笔记 |
| `karpathy-mindset` | LLM/AI 不确定任务（prompt、eval、自动生成） |
| `pdf` / `playwright` | PDF 版式检查、浏览器实测页面 |
| `workbuddy-marketing-skills` | 体育教培营销文案、战役、短视频策划 |
| `workbuddy-data-analyst` | 表格/经营数据分析 |
| `kdocs` | 金山文档云文档 |
| `dbs` | 商业诊断工具箱总入口 |

全表浏览器查看：`/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/Agent技能总索引_20260602.html`
