# 当前任务进度

更新时间：2026-06-09

> 历史长日志已归档至 `agent_memory/archive/`。

## 任务描述（当前）

按《教练课时费日报字段与薪酬计算改造方案》上线教练日报 `lesson_sessions` 课节明细采集、后端校验、质量中心薪酬阻断、6 月起逐节课时费计算。

## 成功标准

- [x] `coach.html` 增加课节明细 UI 与 `lesson_sessions` payload
- [x] `tools/lesson_sessions.py` 规范化 + 校验 + 逐节计费
- [x] 质量中心新增缺明细/节数不一致；缺明细纳入薪酬阻断
- [x] `routes/salary.py` 6 月起按 `lesson_sessions` 计课时费；主管 2026-06 起片区计提
- [x] 生产备份、部署、smoke 通过
- [ ] `salary_content.html` 课时费明细展示（下一轮）
- [ ] 5 月课节台账 HR 导入（下一轮）

## 范围边界

范围内：教练日报字段、提交校验、质量规则、薪酬只读计算口径。

范围外：薪酬写库执行、5 月历史补账导入、教学主管个人提佣最终政策确认。

## 当前状态

- [x] 拉取生产 `coach.html` / `salary.py` / `quality_field_rules.py` 并改造
- [x] 本地验收用例 7/7 通过
- [x] 生产部署：`html/coach.html`、`tools/lesson_sessions.py`、`quality_field_rules.py`、`routes/salary.py` 等
- [x] `smoke_readonly` 9/9 PASS；`smoke_test` → `/tmp/smoke_1781010930`
- [x] 上线报告 HTML：`鲸锐体育/技术系统/01_日报系统/教练课时费课节明细上线报告_20260609.html`

## 已完成业务状态摘要

- 第 1 步总控台入口完成。
- 第 2 步日报链路部分完成，字段规则未批量启用。
- 第 3 步薪酬链路部分完成，2026-05 系统佣金只读 preview 表已生成，等待 HR 人工提成表与 5 月目标。
- 第 4 步异常中心轻闭环完成。
- 第 5 步小麦数据只读报表与库存估算口径完成。
- 第 6 步物资考勤 SOP 与试点准备完成，等待业务人员实操。
- 第 7 步运营保障 P0 完成，`smoke_readonly.sh` 和 `quality_monitor.py` 已真只读。

## 回滚锚点

本次不改生产。若需撤销记忆同步：

- 删除 Obsidian 笔记 `鲸锐体育/技术系统/内部SaaS总控台稳定化第一轮验收.md`。
- 从三个 Obsidian 索引中移除对应链接。
- 恢复 `agent_memory/progress.md`：从 `archive/progress-before-7step-stabilization-sync-20260609.md` 或 `archive/progress-history-through-20260608.md` 选取。

## 下一步边界

1. 浏览器实测教练提报：填 2 节课、合班补充学员、确认半价/全价预览
2. 补 `salary_content.html` 课时费来源展示
3. 5 月课节台账导入模板 + HR 流程

---

## 2026-06-09 AI 工作台软件技能与环境补齐

- 已按当前工作内容补齐本机系统工具：`pandoc`、`poppler`、`qpdf`、`graphviz`。
- 已创建工作台 Python 环境 `/Users/sardguo/Desktop/AI工作台/.venv`，覆盖 Excel、Word、PPT、PDF、HTML、图表、OCR、数据分析常用包。
- 已升级 Claude Code CLI 到 npm 当前最新版。
- 已补充工作台启动脚本、Cursor CLI 包装入口和全局 `cursor` 符号链接。
- 环境说明已固化到 `/Users/sardguo/Desktop/AI工作台/AI工作台环境清单.md`，HTML 成品已打开并归档到 Lexar `Codex能力建设/`。
- 已按用户追加要求安装 7 个 skills 来源：`agentreach`、`khazix-skills`、`opencli`、`notelm`、`humanizer`、`dbs`、`baoyu`。其中 `dbs` 已存在；其余新增标准 skill 52 个，请求范围合计 53 个均验证 `SKILL.md` 落位；`notelm/board-engine` 作为支持文档补入。
- 已修复 Cursor skills 可见性：`~/.cursor/skills` 原为旧目录，只能看到 13 个旧 skills；已备份为 `~/.cursor/skills.backup.20260609_173621`，并改为符号链接到 `~/.codex/skills`，Cursor 现在可见 134 个标准 skills。
