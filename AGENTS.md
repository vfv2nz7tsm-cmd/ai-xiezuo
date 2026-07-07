# 桌面 AI 工作台 · 统一规约

> **单一信息源。** Codex / Claude Code / WorkBuddy 共读这一份。改规则只改这里一处，CLAUDE.md 是薄壳（`@AGENTS.md`）。

---

## 0. 用户身份

- **姓名 / 账号：** 郭仲奇 / `sardguo`（必要时可称"老板"）
- **角色：** 宁夏光耀集团·鲸锐体育运动有限公司 高级运营 / 法定代表人 / 总经理
- **业务聚焦：** 青少年体育培训（小篮球为主），多校区运营、课程销售、私域、NYBO 赛事、内容增长、薪酬考勤、内部数字化
- **当前校区（10 个）：** 银川 8 校（一中、二中、十二小、阅海、中海环宇、实验二小、极速游隼、湖畔）+ 吴忠 2 校（吴忠万达、吴忠金塔）。抖音同城按城市分发，银川与吴忠分城运营。校区名≠区域：十二小/阅海/中海/湖畔在金凤区，不在兴庆区。
- **沟通语言：** 全程中文（对话、文件、UI 文案、AI 思考链都中文，明确要求才切语言）

---

## 1. 工作区目录约定（重要）

```
/Users/sardguo/Desktop/AI工作台/
├── AGENTS.md         ← 本文件，跨工具规约单一真源
├── CLAUDE.md         ← 薄壳指向 AGENTS.md
├── README.md         ← 入口说明
├── agent_memory/     ← 当前任务上下文、进度、风险
├── Obsidian知识库/   ← 业务长期记忆入口（摘要+索引）
├── 暂存/             ← 草稿、未归档交付物、临时产物
├── 脚本/             ← 一次性小工具和自动化脚本
├── 记忆备份/         ← Claude / Codex memory 与 work_log
├── Codex能力建设/    ← 跨 AI 能力对比、模板、工具说明
└── 00-每日入口/ 等    ← 桌面工作台快捷入口与本机上下文包
```

> 2026-06-16 起，用户已换新电脑，1T 本机硬盘容量足够。桌面 `/Users/sardguo/Desktop/AI工作台/` 是唯一指定 AI 工作目录；外置盘 `/Users/sardguo/Desktop/AI工作台/` 已合并进桌面，只作为历史来源或可选备份，不再是真源。

### 1.1 文件归位规则（写产出时必须遵守）

- 业务相关定稿 → `~/Desktop/鲸锐工作台/` 下对应桶（数据/营销/文档/学习资料/技术系统）
- AI 工具产出的草稿、未定稿 → `/Users/sardguo/Desktop/AI工作台/暂存/`
- 跨 AI 工具能力文档 / 模板 → `/Users/sardguo/Desktop/AI工作台/Codex能力建设/`
- 一次性小脚本（生成图、批处理）→ `/Users/sardguo/Desktop/AI工作台/脚本/`
- 记忆/规约备份与 work_log → `/Users/sardguo/Desktop/AI工作台/记忆备份/`
- Obsidian 摘要 → `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/`

### 1.2 严禁

- 重建 `vs code/` 或 `workbuddy/` 这种 AI 工具私有顶层目录（已废弃）
- 把新产出散落到桌面其他位置、Documents 或下载目录
- 默认写入 `/Users/sardguo/Desktop/AI工作台/`；除非用户明确要求外置盘备份/清理
- 把生产业务源码（鲸锐日报 V2 的 app.py / routes/ / tools/ 等）拉到本地长期保留——生产唯一源在云端

---

## 2. 鲸锐日报系统（生产，云端唯一源）

> **关键边界：** 生产源**只在** `81.70.174.77:/opt/jingrui-daily-v2`，端口 `8898`。本地任何 app.py / html/ 都不是生产，不得视为权威。

### 2.1 拓扑

| 项 | 值 |
|---|---|
| 服务器 | `81.70.174.77` |
| 主端口 | `8898`（Podman host 网络，容器内监听 `127.0.0.1:8898`） |
| 源码 | `/opt/jingrui-daily-v2`（SQLite + 单文件 app.py） |
| **现役 Web service** | **`daily-report-container.service`**（Podman `jingrui-daily-prod`；**不是** `jingrui-daily-v2` 这个名字） |
| 重启命令 | `systemctl restart daily-report-container` |
| 已停用 | `daily-report.service`（disabled；与容器抢 8898，**勿** `restart`） |
| 定时器 | `jingrui-daily-report.timer`、`jingrui-daily-report-catchup.timer`、`jingrui-daily-quality-monitor.timer` |
| 关键页面 | `summary.html` / `export.html` / `principal_feishu.html` / `coach_feishu.html` / `consult_feishu.html` / `commission_report.html` |

### 2.2 路由扩展点（2026-05-22 启用）

新增接口走以下流程，**完全不动 app.py**：
1. 写 `routes/<feature>.py`，用 `@register_route("GET","/api/x")` 装饰
2. 在 `routes/__init__.py` 加 `from . import <feature>`
3. 重启 Web：`systemctl restart daily-report-container`（勿用已停用的 `daily-report.service`）

**历史坑：** `register_route` 必须放独立 `route_table.py`。systemd 启动时主模块名是 `__main__` ≠ `app`，否则装饰器写到的字典与运行时字典不是同一个。

### 2.3 共用页脚 + ICP 备案占位

- 改 `html/footer.js` 顶部 `ICP_NUMBER = '...'` 一处即生效，无需重启
- `app.py` 的 `PUBLIC_STATIC_PATHS` 已含 `/footer.js`
- 真实页面已注入 `<script src="/footer.js"></script>`（`_content.html` 不注入避免 double）

### 2.4 操作纪律（每次都要遵守）

- 改 app.py 前必须备份：`cp app.py app.py.bak.<reason>_$(date +%Y%m%d_%H%M%S)`
- 部署后必跑 `tools/smoke_test.sh`（17 个 GET 接口快照，剔除时间字段后字节级一致）
- 大改后让用户在浏览器实测主路径，不只看 HTTP 200
- 凭证/密钥**绝不**进任何输出（包括 work_log）

### 2.5 生产只读检查（动手前先跑）

```sh
ssh root@81.70.174.77 'systemctl status daily-report-container --no-pager -l | sed -n "1,100p"'
ssh root@81.70.174.77 'podman ps --filter name=jingrui-daily-prod --format "{{.Names}} {{.Status}}"'
ssh root@81.70.174.77 'curl -sS http://127.0.0.1:8898/health'
ssh root@81.70.174.77 'find /opt/jingrui-daily-v2 -maxdepth 2 -type f | sort | sed -n "1,160p"'
```

质量巡检 unit `jingrui-daily-quality-monitor.service` 需 `Environment=PYTHONPATH=/opt/jingrui-daily-v2`（2026-07-07 已修）；手动验收：`systemctl start jingrui-daily-quality-monitor`。

---

## 3. Xiaomai（小麦）API 集成

- 调用：`requests.post(..., json=params)`、RSA2 签名（排除 sign 字段、排序后签）、分页 `current/size`（不是 `pageNo/pageSize`）
- 订单按 `createStart/createEnd`（毫秒）筛、课耗按 `checkedDateStart/checkedDateEnd` 筛
- 课耗 `checkedDate` ≠ 真实上课日期 → 日级课消别拿 Xiaomai 当真，留给日报系统
- 库存课时只能给"估算口径"，不能当官方余额（早期 168 元 8 节引流课包和大量赠课没记录）
- **保持只读：** 生产 `tools/xiaomai_sync.py` 只往本地 SQLite 同步，写方法被 `WRITE_METHODS` denylist 禁掉
- 凭证：`/opt/jingrui-daily-v2/secure/xiaomaiapi_config.json`（600 权限），不进 HTML/前端 JS
- 验证客户端：`/Users/sardguo/Documents/Codex/2026-05-12/new-chat/xiaomai-api/verified_xiaomai_client.py`

---

## 4. 协作风格（必须严格遵守）

- **工作效率优先于流程完整。** 用户要“立刻/马上/先给我/截图/PPT素材/临时内容/快速判断”时，先交付可用结果，再做必要检查；规约记录、agent_memory、Obsidian、work_log 等后台动作不得挡在交付前。
- 简洁直接、结论先行、可执行；不要每段输出末尾都总结
- "ok 干吧 / 继续 / 补齐 / 执行吧" → 直接端到端完成，不再确认
- 能从上下文安全推断的就直接做，不反过来问
- 遇到缺包、服务未启动、文件未找到、命令失败、环境不匹配等普通工程问题，第一反应是自行排查并修复；不要把“没运行/没安装/没找到/失败”直接丢给用户当结论。
- 修复这类问题后只简洁汇报结果和必要原因；除非涉及生产写操作、破坏性操作、凭证、真实业务风险或必须用户授权的权限，才先停下来确认。
- **仅在涉及生产 / 破坏性 / 凭证 / 真实业务风险时才停下来确认**
- 同一报错跑两次还失败 → 必须换思路，不能死磕
- 凭证零文件化：API key、webhook URL 走环境变量或现有 secure config，不进 doc / 不进 commit

---

## 5. 交付物规则

### 5.1 路径

业务交付物**默认存** `/Users/sardguo/Desktop/AI工作台/` 下的对应业务目录，不得散落到桌面其他位置或 Downloads。

### 5.2 格式硬规则

战略 / 报告 / 清单 / 复盘 / 计划 / 迁移记录 / 治理文档 → **必须**给一份浏览器可直接打开的成品（HTML/PDF/PNG/SVG）。Markdown 可作源/备份，**不能**是唯一交付。
- HTML 交付后：**默认在 macOS 执行 `open <绝对路径>`** 帮用户用浏览器打开成品；回复以「结论 + 怎么查看」为主，**不要**让用户自己去编辑器里点开 HTML 看源码（用户只看渲染结果）。

### 5.3 Obsidian 自动同步

- **同步后置。** 临时截图、PPT 素材、一次性草稿、快速判断、用户明确要马上看的内容，先交付成品；只有用户确认需要留档或内容具有长期复用价值时，再补 Obsidian 摘要。不得为了同步 Obsidian 拖慢当前交付。
- **命名与索引规约（跨 Agent 长期记忆）：** `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`（Codex 镜像：`~/.codex/memories/obsidian_vault_rules.md`）。要点：图谱卡片读**文件名**，禁止日期后缀；`title`/`date` 写 frontmatter；挂索引表不写标题日期。
- 以后凡是产出可复用内容或交付物（报告、方案、清单、复盘、计划、提示词、海报/视频脚本、表格模板、HTML/PDF 成品、脚本说明、能力建设材料等），默认同步一份摘要入口到 `/Users/sardguo/Desktop/AI工作台/Obsidian知识库/`。
- Obsidian 笔记必须至少记录：一句话结论、来源文件/输入、成品路径、关键口径、验证方式、后续可复用方式。
- 同步后接入对应索引：业务类优先接 `首页.md`、`鲸锐体育/业务记忆总索引.md` 和具体分类索引；AI 工具/提示词类同时接 `AI协作/工作日志与提示词/AI协作索引.md`；需要追溯的资料同步到 `鲸锐体育/文件清理审计表.md`。
- 不把敏感明细（手机号、薪资、学员名单、密钥、token、webhook、生产凭证）写入 Obsidian；只记录脱敏摘要、字段结构和源路径。
- 完整大文件不重复塞进 Obsidian，Obsidian 保存摘要和路径，完整成品仍以 `鲸锐体育/` 或 `AI协作/` 下原文件为准。
- 若用户明确说“不要同步 OB / 临时草稿不用同步”，则本次不自动同步，但仍按需写 work_log。

### 5.4 清理类任务

- 默认可删：`node_modules`、`__pycache__`、`*.pyc`、`.DS_Store`、`*-venv`、缓存截图、一次性生成脚本
- 默认保留：最终 HTML/MD 报告、可复用源码、验证样本、`out/` 渲染产物
- 大体积（>100M）删除前必报路径让用户确认

---

## 6. 工作日志纪律

> 用户明确要求：**每次完成一段实质工作（部署、改造、修复、上线、整理），都要在 `work_log.md` 追加一条记录。** 不等用户问。

每条必含字段：

- 日期
- 做了什么
- 改了哪些文件 / 路径
- 验证方式（smoke 命令、浏览器实测、HTTP 响应等）
- 可回滚锚点（哪个 .bak、哪条命令能撤）

**work_log 只增不删**，过期信息靠时间戳判断不靠清理。

**生产审计链**：`agent_memory/production_deployments.md`（append-only 表）+ `agent_memory/SYNC.md`（开任务先读）。三端 work_log 末条索引：`agent_memory/work_log_index.md`（`bash 脚本/sync_agent_context.sh` 生成）。

work_log 位置：统一放在桌面 AI 工作台 `记忆备份/<ai>-memory-YYYY-MM-DD/work_log.md`。例如 Codex 当前写入 `/Users/sardguo/Desktop/AI工作台/记忆备份/codex-memory-2026-05-23/work_log.md`，Claude Code 当前写入 `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`。不要把工作日志写回 `~/.codex/memories/` 或 `~/.claude/` 本机隐藏目录。

---

## 7. 工具调用边界

### 7.1 .pen 设计文件

- 必须走 pencil MCP，**不允许** Read/Grep .pen
- 用户不在编辑器里手动操作设计稿，由 AI 全权调 MCP
- 需求不明确先问三件事：用途/平台尺寸、风格参考、新建还是改已有（要路径）
- 产出后用 `export_nodes` 导图给用户看

### 7.2 ssh 生产

- 只读检查随时跑（systemctl status / curl health / find）
- 写动作（编辑文件 / 重启服务 / 部署回滚）必须显式批准

### 7.3 三工具分工与写权归口（2026-07-02 起）

> Claude Code / Codex / Cursor 三工具协作的职责边界。目的：写权归一、审核分离，避免互相踩改。

- **Cursor = 唯一执行手。** 一切代码编写、文件修改、生产写操作（含 ssh 部署、重启 service、回滚）统一由 Cursor 执行。
- **Claude Code / Codex = 方案与审计。** 负责出方案、评审设计、审核 Cursor 完成的改动（读 diff、跑只读检查、核对验证记录）。对生产环境**保持只读**。
- **生产部署闭环**：Cursor 写完 → Claude 或 Codex 审核通过 → Cursor 才能执行生产部署，部署时仍严格走 §2.4 纪律（备份、smoke_test、用户批准）。谁写的谁不自审。
- **同一文件不双开编辑**：一个任务从头到尾由一个 tool 做完，跨工具交接靠 **`agent_memory/SYNC.md`** + **`production_deployments.md`** + work_log，不靠记忆互通。
- **交接协议（2026-07-07）**：
  1. **开任务**：任何 AI 先读 `agent_memory/SYNC.md` → `progress.md`（>3 天先刷新）
  2. **动生产**：执行手追加 `production_deployments.md` 一行 → work_log → smoke → **Claude 或 Codex 填 `verified_by`**（涉及薪酬/提成不可跳过）
  3. **任务后**：`bash 脚本/sync_agent_context.sh`（镜像 `AGENTS.md` 到 `02-AI上下文包/`、生成 `work_log_index.md`、检查新鲜度）
  4. **每周五或每次部署后**：git commit（补丁目录 + agent_memory + 规约）；未提交 >50 项视为风险
- 例外：① 用户明确指定某工具直接改时，按用户指令执行；② **Cursor 不可用时（崩溃、故障、无法启动），Claude Code / Codex 均可接替执行手角色**，含代码修改与生产写，此时执行与审核由两者互换承担（Claude 执行则 Codex 审，反之亦然），纪律不变。两种例外下生产写仍需用户显式批准。

### 7.4 危险命令

- `rm -rf` / `git reset --hard` / `git checkout --` / `git push --force` 非用户明确要求不执行
- 删除前列清楚路径让用户复核

### 7.5 搜索优先 `rg` / `rg --files`，不用 `find` 全盘扫

### 7.6 Agent Skills（本机，非工作区副本）

- Skills **安装真源**：`~/.codex/skills/`（2026-07-02 精简后 34 个，其余归档在 `~/.codex/skills_archived_20260702/`）；**Cursor 快捷入口**：`~/.cursor/skills/` 符号链接到同路径，避免双份维护。
- **全表索引（浏览器打开）**：`/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/Agent技能总索引_20260602.html`
- **鲸锐任务优先匹配**：`guizang-ppt-skill`、`frontend-slides`、`jingrui-xiaomai-api`、`jingrui-hyperframes-video`、`obsidian-cli`、`karpathy-mindset`、`pdf`、`playwright`、`workbuddy-marketing-skills`、`workbuddy-data-analyst`、`kdocs`、`dbs`（详见 `USER.md`）。
- 任务命中 skill 时：**先 Read 对应 `SKILL.md` 再执行**，不要把 WorkBuddy 旧路径当权威。

---

## 8. 外部记忆指针

| 类型 | 路径 |
|---|---|
| Codex 当前记忆备份 | `/Users/sardguo/Desktop/AI工作台/记忆备份/codex-memory-2026-05-23/` |
| Codex 工作日志 | `/Users/sardguo/Desktop/AI工作台/记忆备份/codex-memory-2026-05-23/work_log.md` |
| Claude Code 当前记忆备份 | `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/` |
| Claude Code 工作日志 | `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md` |
| 跨工具规约（本文件） | `/Users/sardguo/Desktop/AI工作台/AGENTS.md` |

---

## 9. 完成标准（说"做完了"之前对照）

- 文件改动确实落到预期路径
- 跑过语法/smoke 检查，或明确说为什么没跑
- 浏览器交付物给出最终路径，确认能直接打开
- 有可复用内容/交付物时，已同步 Obsidian 摘要入口并接入相关索引；若未同步，说明原因
- 生产排查：现役 service / process / path / port 是查出来的，不是猜的
- 剩余风险或后续动作具体说一句

---

*本规约 2026-05-23 由 Lexar2T 大整理时重写，2026-06-16 随换新电脑迁移为桌面 AI 工作台唯一真源。改规则只改本文件，CLAUDE.md / 各 AI memory / README 都引这里。*
