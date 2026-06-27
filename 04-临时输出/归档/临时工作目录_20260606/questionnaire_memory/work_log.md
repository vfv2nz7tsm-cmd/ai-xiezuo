# Codex Work Log

## 2026-06-05 12:47:00 CST

- 做了什么：根据用户希望“所有 AI 软件全部关闭后，再打开时一切都自动就位”的要求，新增 AI 工作台一键启动脚本和 Cursor 单独启动脚本。
- 改了哪些文件 / 路径：
  - 新增 `/Users/sardguo/Desktop/AI工作台/打开Cursor工作台.command`
  - 新增 `/Users/sardguo/Desktop/AI工作台/一键启动AI工作台.command`
  - 新增 `/Users/sardguo/Desktop/AI工作台/只打开图形AI工作台.command`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`ls -l /Users/sardguo/Desktop/AI工作台/*command` 确认所有启动脚本有执行权限；读取 `一键启动AI工作台.command`、`打开Cursor工作台.command`、`只打开图形AI工作台.command` 确认 Cursor / VS Code / Codex.app / Claude Code / Codex CLI 均指向 `/Users/sardguo/Desktop/AI工作台`。
- 可回滚锚点：删除上述 3 个 `.command` 文件即可；不影响原有单独启动脚本和上下文同步机制。

## 2026-06-05 12:45:00 CST

- 做了什么：补齐 VS Code 和 Codex 桌面端的 AI 工作台入口，让用户可双击脚本打开同一个 `/Users/sardguo/Desktop/AI工作台` 项目环境。
- 改了哪些文件 / 路径：
  - 新增 `/Users/sardguo/Desktop/AI工作台/打开VSCode工作台.command`
  - 新增 `/Users/sardguo/Desktop/AI工作台/打开Codex桌面端.command`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`ls -l /Users/sardguo/Desktop/AI工作台/*command` 确认新增脚本有执行权限；读取两个 `.command` 文件确认 VS Code 指向 `AI工作台.code-workspace`，Codex.app 指向 `/Users/sardguo/Desktop/AI工作台`；读取 `AI工作台.code-workspace` 确认工作区根目录为 `.`。
- 可回滚锚点：删除上述两个 `.command` 文件即可；不影响已配置的 Cursor、Claude Code、Codex CLI 入口。

## 2026-06-05 12:42:00 CST

- 做了什么：在用户已将 Cursor 指向桌面 AI 工作台后，继续配置 Claude Code / Codex 的本机快捷入口，避免用户每次手动切换目录。
- 改了哪些文件 / 路径：
  - 备份 `/Users/sardguo/.zshrc` 到 `/Users/sardguo/.zshrc.bak.aiwork_20260605_1240`
  - 更新 `/Users/sardguo/.zshrc`，新增 `AI_WORKBENCH`、`aiwork`、`claude-ai`、`codex-ai`
  - 新增 `/Users/sardguo/Desktop/AI工作台/启动ClaudeCode.command`
  - 新增 `/Users/sardguo/Desktop/AI工作台/启动Codex.command`
  - 新增 `/Users/sardguo/Desktop/AI工作台/打开AI工作台终端.command`
- 验证方式：`zsh -lc 'source ~/.zshrc ...; type claude-ai; type codex-ai; type aiwork'` 确认三个函数已注册；`aiwork; pwd` 确认自动进入 `/Users/sardguo/Desktop/AI工作台`；`ls -l /Users/sardguo/Desktop/AI工作台/*command` 确认三个双击脚本可执行。
- 可回滚锚点：用 `/Users/sardguo/.zshrc.bak.aiwork_20260605_1240` 恢复 `.zshrc`，删除桌面工作台下三个 `.command` 文件即可。

## 2026-06-05 12:35:00 CST

- 做了什么：根据用户要求“不靠手动拖文件，要让 Agent 自动识别”，将桌面 AI 工作台升级为自动识别项目，并建立与 Lexar2T 真源的同步机制。
- 改了哪些文件 / 路径：
  - 新增/配置 `/Users/sardguo/Desktop/AI工作台/AGENTS.md` 符号链接，指向 `/Volumes/Lexar2T/AI协作/AGENTS.md`
  - 新增 `/Users/sardguo/Desktop/AI工作台/CLAUDE.md`
  - 新增 `/Users/sardguo/Desktop/AI工作台/.cursorrules`
  - 新增 `/Users/sardguo/Desktop/AI工作台/.cursor/rules/jingrui-auto-context.mdc`
  - 新增 `/Users/sardguo/Desktop/AI工作台/AI工作台.code-workspace`
  - 将 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/` 中常用上下文改为指向 Lexar2T 真源的符号链接，并保留 `_离线快照/`
  - 将 `/Users/sardguo/Desktop/AI工作台/01-当前项目/获客体系` 改为指向 `/Volumes/Lexar2T/AI协作/暂存/鲸锐获客体系` 的符号链接，并保留 `_获客体系_离线快照/`
  - 新增 `/Users/sardguo/Desktop/AI工作台/99-同步说明/刷新离线快照.sh`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/本地AI工作台迁移方案.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`ls -la /Users/sardguo/Desktop/AI工作台` 确认根目录规则入口存在；读取 `.cursor/rules/jingrui-auto-context.mdc` 确认 Cursor 自动规则内容；`ls -l 02-AI上下文包` 确认常用上下文为符号链接；执行 `/Users/sardguo/Desktop/AI工作台/99-同步说明/刷新离线快照.sh` 成功刷新离线快照。
- 可回滚锚点：删除桌面工作台新增的 `AGENTS.md` 链接、`CLAUDE.md`、`.cursorrules`、`.cursor/`、`AI工作台.code-workspace`、`99-同步说明/刷新离线快照.sh`，并将 `_离线快照` 中的文件复制回 `02-AI上下文包/` 即可回到纯本地快照模式；Lexar2T 真源未被移动。

## 2026-06-05 12:29:00 CST

- 做了什么：按已确认方案执行第一批本地 AI 工作台迁移，在桌面创建轻量工作台，复制常用上下文和当前获客体系材料，并创建 Lexar2T 关键目录快捷入口；未移动外置硬盘原文件，未复制大素材、密钥、生产源码或敏感明细。
- 改了哪些文件 / 路径：
  - 新建 `/Users/sardguo/Desktop/AI工作台/`
  - 复制到 `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/`：`AGENTS.md`、`USER.md`、`cursor-business-context.md`、`agent_memory_context.md`、`agent_memory_progress.md`、`agent_memory_bugs.md`
  - 复制 `/Volumes/Lexar2T/AI协作/暂存/鲸锐获客体系/` 到 `/Users/sardguo/Desktop/AI工作台/01-当前项目/获客体系/`
  - 新建快捷入口：`/Users/sardguo/Desktop/AI工作台/00-每日入口/鲸锐体育资料库`、`AI协作真源`、`Obsidian知识库`
  - 新增本机说明和模板：`AI使用说明.md`、`常用路径索引.md`、`今日任务看板.md`、`交付物检查清单.md`、`日报排查提示词.md`、`营销方案模板.md`、`99-同步说明/README.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/本地AI工作台迁移方案.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`du -sh /Users/sardguo/Desktop/AI工作台` 显示约 152K；`find /Users/sardguo/Desktop/AI工作台 -maxdepth 2 -print` 确认目录和文件落位；`sed -n` 读取 `AI使用说明.md` 确认内容正常；`ls -l` 确认 3 个 Lexar2T 快捷入口为符号链接。
- 可回滚锚点：删除 `/Users/sardguo/Desktop/AI工作台/` 即可撤销本机工作台；外置硬盘原文件未移动、不受影响。

## 2026-06-05 12:20:36 CST

- 做了什么：根据用户“常用文件放本机、外置硬盘保留素材和历史内容”的想法，制定本地 AI 工作台迁移方案，明确本机 / Lexar2T / 生产服务器三层边界；本次只出方案，未复制或移动文件。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/本地AI工作台迁移方案_20260605.html`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/本地AI工作台迁移方案.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：确认 HTML 成品生成并用 `open` 打开；确认 Obsidian 摘要已接入 `AI协作索引.md`；确认 `agent_memory/progress.md` 已记录方案结论。
- 可回滚锚点：删除新增 HTML 和 Obsidian 摘要，恢复 `AI协作索引.md`、`agent_memory/progress.md`、本日志中本次新增记录即可；无业务资料原文件改动。

## 2026-06-05 12:12:57 CST

- 做了什么：按用户要求对 `/Volumes/Lexar2T/AI协作/` 做只读目录整理体检，盘点一级目录体积、文件类型、缓存/虚拟环境/暂存副本/Git 对象等可清理候选；未删除、未移动任何文件。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/AI协作目录整理体检_20260605.html`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：执行 `du -hd 1 .` 确认总量约 203M；执行 `du -hd 2 脚本`、`du -hd 2 暂存`、`git count-objects -vH`、`rg --files` 系列命令识别体积与垃圾文件；已用 `open` 打开 HTML 报告。
- 可回滚锚点：删除新增 HTML 报告，并从本日志和 `agent_memory/progress.md` 移除本次体检记录即可；本次没有改动业务原文件。

## 2026-05-25 09:32:06 CST

- 做了什么：按用户“你来做吧”要求，为 Obsidian 业务记忆库新增两个核心入口：`权威资料清单` 和 `鲸锐体育常用问答入口`。前者规定 AI 查询业务资料时优先读哪份，后者把高频问题直接链接到已确认/已导入资料。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/鲸锐体育常用问答入口.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：读取两份新增 Markdown，确认包含人员花名册、价格体系、三周年活动、课程教案、学习资料、日报系统等入口；确认首页和业务记忆总索引已加入链接。
- 可回滚锚点：删除上述两个新增文件，并恢复首页和业务记忆总索引中新增的两条链接。无原始业务文件改动。

## 2026-05-25 09:27:00 CST

- 做了什么：按用户修正后的范围，只将学习资料中的 3 份指定 HTML 成品同步到 Obsidian：鲸锐体育 AI 增长操作系统、鲸锐体育短视频操作动作清单及运营策略、鲸锐体育集团汇报-成交型内容营销落地方案。未导入其他 PDF 课件。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/学习资料索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/鲸锐体育AI增长操作系统.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/鲸锐体育短视频操作动作清单及运营策略.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/鲸锐体育集团汇报-成交型内容营销落地方案.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`rg --files /Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料` 确认 4 个文件落位；`wc -l` 统计 3 篇学习资料笔记加索引共 909 行；读取 `学习资料索引.md` 确认 3 份来源路径、更新时间和链接均存在。
- 可回滚锚点：无原始学习资料改动。若需撤销，删除 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/`，并恢复首页、业务记忆总索引、资料确认工作台中新增的学习资料链接。

## 2026-05-25 09:13:14 CST

- 做了什么：按用户要求将 `/Volumes/Lexar2T/鲸锐体育/数据/教案整理/` 文件夹内容导入 Obsidian。共导入 9 份资料：2 个 Markdown 直接导入，7 个 docx 通过 `textutil` 转为可搜索文本后写入笔记；创建课程教案索引，并接入首页、业务记忆总索引、经营规则索引和资料确认工作台。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/课程教案索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/完整教案体系.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/标准化教案体系.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育标准化教案体系.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育教案执行检查表模板.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育教学日志模板.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育学生技能考核表模板.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育家长沟通模板手册.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育校区运营报表模板.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/鲸锐体育课程销售话术手册.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/经营规则/经营规则索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`rg --files /Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案` 确认 10 个文件（含索引）落位；`wc -l` 统计课程教案笔记共 973 行；读取 `课程教案索引.md` 确认 9 个源文件均有来源路径和链接。
- 可回滚锚点：无原始教案文件改动。若需撤销，删除 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/课程教案/`，并恢复首页、业务记忆总索引、经营规则索引、资料确认工作台中新增的课程教案链接。

## 2026-05-25 09:07:31 CST

- 做了什么：根据用户补充说明，花名册此前人数不一致是因为已删除一名离职员工；另确认中海环宇校区赵虹瑶已离职。已从 Obsidian 当前有效花名册中移除赵虹瑶，重新按校区排列，并重算人数统计。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/鲸锐体育人员花名册-已确认最新版.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员花名册索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/bugs.md`
- 验证方式：重新读取源 Excel 后在 Obsidian 导出时过滤 `赵虹瑶`；`rg -n '赵虹瑶|当前有效人数|中海环宇校区|正式：|试用：'` 确认笔记标注“赵虹瑶已移除”，当前有效人数 44 人，正式 30 人，试用 14 人，中海环宇校区 5 人。
- 可回滚锚点：无原始 Excel 改动。若需恢复赵虹瑶，可从源 Excel 重新导入或手动恢复该行。

## 2026-05-25 09:04:10 CST

- 做了什么：按用户确认，将最新版人员花名册完整导入 Obsidian；将用户提供的价格体系公告和 3 周年校庆活动方案导入为业务记忆笔记；同步更新 Obsidian 总索引、分类索引和资料确认工作台。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/鲸锐体育人员花名册-已确认最新版.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/价格体系/课程与价格体系双升级公告-20260425执行.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/3周年校庆活动方案-20260506-0630.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员花名册索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/价格体系/价格体系索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/政策与活动索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/bugs.md`
- 验证方式：用 `openpyxl` 读取 `/Volumes/Lexar2T/鲸锐体育/数据/HR/鲸锐体育人员花名册-排版版.xlsx` 并导出 45 条可读取人员明细；用 HTML 文本抽取方式读取 `/Volumes/Lexar2T/鲸锐体育/数据/宣传/鲸锐体育_价格调整群公告_20260412.html` 和 `/Volumes/Lexar2T/鲸锐体育/数据/宣传/鲸锐体育_3周年校庆活动方案_20260412.html`；`rg --files` 和 `wc -l` 确认新笔记已落位。
- 可回滚锚点：无原始业务文件改动。若需撤销，删除上述 3 个新增 Obsidian 笔记，并恢复相关索引文件上一版。注意：花名册源表底部汇总写 46 人/试用 16 人，但可读取明细为 45 人/试用 15 人，序号缺 11；已在 Obsidian 和 bugs.md 标注复核提示。

## 2026-05-25 08:53:29 CST

- 做了什么：按用户要求安装 Excel 解析库。Homebrew Python 因 PEP 668 拦截用户级 pip 安装，因此创建专用虚拟环境并安装 `openpyxl 3.1.5`；新增一个可复用的 Excel 结构预览脚本，后续用于把价格、政策、花名册等表格抽取进 Obsidian 业务记忆。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/脚本/excel_tools/.venv/`
  - 新增 `/Volumes/Lexar2T/AI协作/脚本/excel_tools/inspect_excel.py`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`/Volumes/Lexar2T/AI协作/脚本/excel_tools/.venv/bin/python -c "import openpyxl; print(openpyxl.__version__)"` 输出 `3.1.5`；使用该环境读取 `鲸锐体育2025年定价体系终稿.xlsx`、`鲸锐体育人员花名册-排版版.xlsx`、`2026-鲸锐体育-校长薪酬方案（定稿）.xlsx`，成功输出工作表和前几行内容。
- 可回滚锚点：如需撤销，删除 `/Volumes/Lexar2T/AI协作/脚本/excel_tools/.venv/` 和 `/Volumes/Lexar2T/AI协作/脚本/excel_tools/inspect_excel.py`。未改动任何业务原始 Excel。

## 2026-05-25 08:50:05 CST

- 做了什么：根据用户“迫切需要 Obsidian 记住政策、价格、人员花名册”等诉求，使用 file-organizer 与 workbuddy-local-data-ai 思路做第一阶段只读盘点；不移动、不删除原文件，只把价格体系、人员花名册、薪酬绩效、政策与活动的权威候选源整理进 Obsidian，并标注敏感信息处理规则。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/价格体系/价格体系索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员花名册索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/薪酬绩效/薪酬绩效索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/政策与活动索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/bugs.md`
- 验证方式：`rg --files /Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育` 确认新增索引文件已落位；只读解析关键 `.xlsx` 的工作表名，确认价格体系、花名册、薪酬方案、沉默学员名单等源文件结构；只读读取营销政策 HTML 标题与关键词，抽出 5 月政策片段。
- 可回滚锚点：无原始业务文件改动。若需撤销本次 Obsidian 索引，可删除上述 5 个新增索引文件，并恢复 `首页.md` 里新增的业务记忆入口；`agent_memory` 可手动恢复上一版。

## 2026-05-25 08:38:03 CST

- 做了什么：按用户要求安装 Obsidian，并在 Lexar2T AI 协作区初始化一个轻量 Obsidian 知识库，用于沉淀鲸锐体育经营规则、日报系统、活动复盘、会议决策和 AI 协作上下文。
- 改了哪些文件 / 路径：
  - 安装 `/Applications/Obsidian.app`
  - 创建命令行链接 `/opt/homebrew/bin/obsidian`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/经营规则/经营规则索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/活动复盘/活动复盘索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/会议与决策/会议与决策索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/.obsidian/{app.json,appearance.json,core-plugins.json}`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`brew install --cask obsidian` 在跳过自动更新后成功安装 Obsidian 1.12.7；`ls -la /Applications/Obsidian.app /opt/homebrew/bin/obsidian` 确认应用和 CLI 链接存在；`rg --files /Volumes/Lexar2T/AI协作/Obsidian知识库` 确认首页和索引文件已落位；执行 `open -a Obsidian /Volumes/Lexar2T/AI协作/Obsidian知识库` 打开应用。
- 可回滚锚点：如需卸载应用可执行 `brew uninstall --cask obsidian`；如需删除知识库可删除 `/Volumes/Lexar2T/AI协作/Obsidian知识库/`。本次未移动现有业务文件、未安装第三方插件、未配置 Obsidian Sync。

## 2026-05-25 07:57:30 CST

- 做了什么：按用户要求，对比 Open Design 设计/改版后的日报提交页与当前生产提报页；只读确认生产三端页面实际已上线的能力，梳理当前仍值得增加和完善的方向，并生成浏览器可打开的 HTML 对比建议草稿。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/日报提交页对比_20260525/日报提交页对比建议.html`
- 验证方式：只读执行 `ssh root@81.70.174.77 'systemctl status daily-report --no-pager -l | sed -n "1,60p"'`，确认 `daily-report.service` active running；执行 `curl http://127.0.0.1:8898/health` 返回 `{"success": true, "status": "healthy", "version": "v2"}`；grep 生产 `principal_feishu.html`、`coach_feishu.html`、`consult_feishu.html` 确认 `draftBar`、`confirmModal`、`tomorrowActionsList`、`focusStudentsList`、`objectionsGrid`、`/api/submit` 等关键能力存在。
- 可回滚锚点：无生产改动。若需撤销本次本地草稿，删除 `/Volumes/Lexar2T/AI协作/暂存/日报提交页对比_20260525/`；若需撤销记忆状态，手动恢复 `agent_memory/progress.md` 上一版内容。

## 2026-05-23 - 清理云端 openclaw PM2 残留

- 做了什么：只读确认 `81.70.174.77` 上 `openclaw` 命令已不存在，但 PM2 仍保留 stopped 状态的 `openclaw` 进程项；删除该 PM2 残留项并强制保存当前 PM2 dump，避免开机恢复旧配置。
- 改了哪些文件 / 路径：远端 `/root/.pm2/dump.pm2` 已更新；远端备份 `/root/.pm2/dump.pm2.bak.remove-openclaw-20260523` 已创建；未改动 `/opt/jingrui-daily-v2`。
- 验证方式：`pm2 list` 不再出现 `openclaw`；`grep -i openclaw /root/.pm2/dump.pm2` 无输出；`ps aux` 无 `openclaw` 进程；`ss -ltnp` 未见 `openclaw` 端口；`daily-report.service` 仍 active running，`curl http://127.0.0.1:8898/health` 返回 healthy。
- 可回滚锚点：如需恢复旧 PM2 dump，可在远端执行 `cp /root/.pm2/dump.pm2.bak.remove-openclaw-20260523 /root/.pm2/dump.pm2 && pm2 resurrect`。

## 2026-05-23 - 修正 Codex 记忆目录写入规则

- 做了什么：根据用户纠正，将 Lexar2T/Jingrui 相关 Codex 工作日志位置修正为外置硬盘 `AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`，不再写回本机 `~/.codex/memories/work_log.md`。
- 改了哪些文件 / 路径：更新 `/Volumes/Lexar2T/AI协作/AGENTS.md`；新增本日志 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`。
- 验证方式：确认 `AGENTS.md` 第 6 节和第 8 节均指向外置硬盘记忆备份路径。
- 可回滚锚点：如需回滚，恢复 `/Volumes/Lexar2T/AI协作/AGENTS.md` 修改前内容，并删除 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/`。

## 2026-05-23 - Codex 本机长期记忆外置备份

- 做了什么：确认 `/Users/sardguo/.codex/memories/MEMORY.md` 和 `/Users/sardguo/.codex/memories/memory_summary.md` 不应从本机移动；它们是 Codex 当前可读的工作副本。按新规约将两者同步备份到 Lexar2T 的 AI 协作记忆备份目录。
- 改了哪些文件 / 路径：复制更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/MEMORY.md` 和 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/memory_summary.md`；追加本日志 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`。
- 验证方式：`ls -lh` 确认外置备份目录存在 `MEMORY.md`、`memory_summary.md`、`work_log.md`，且 `memory_summary.md` 大小约 15K。
- 可回滚锚点：如需撤销本次备份，可删除外置备份目录中的 `MEMORY.md` 与 `memory_summary.md`；不要删除本机 `/Users/sardguo/.codex/memories/` 下的工作副本。

## 2026-05-23 - 建立 Codex 项目对话索引

- 做了什么：落实 VS Code / API 模式下的项目化对话整理方案，新增项目对话摘要目录，并建立可浏览器直接打开的 HTML 索引页，作为 Codex app 稳定前的文件系统版项目工作台。
- 改了哪些文件 / 路径：新增 `/Volumes/Lexar2T/AI协作/暂存/项目对话摘要/README.md`、`鲸锐日报系统-对话摘要.md`、`小麦API-对话摘要.md`、`目录治理-对话摘要.md`、`营销活动-对话摘要.md`、`薪酬绩效-对话摘要.md`、`AI协作规则-对话摘要.md`；新增 `/Volumes/Lexar2T/AI协作/Codex能力建设/2026-05/Codex项目对话索引.html`；追加本日志。
- 验证方式：`rg --files 暂存/项目对话摘要 Codex能力建设/2026-05` 确认文件已落位；人工检查 HTML 相对链接从 `Codex能力建设/2026-05/` 指向 `../../暂存/项目对话摘要/` 正确。
- 可回滚锚点：如需撤销，可删除 `/Volumes/Lexar2T/AI协作/暂存/项目对话摘要/` 和 `/Volumes/Lexar2T/AI协作/Codex能力建设/2026-05/Codex项目对话索引.html`，并保留本日志作为历史记录。

## 2026-05-23 - 安装 frontend-slides Skill

- 做了什么：按用户要求安装 `frontend-slides` Codex skill，用于生成动画丰富的单文件 HTML 演示文稿、PPTX 转网页演示、PDF 导出等。
- 改了哪些文件 / 路径：新增 `/Users/sardguo/.codex/skills/frontend-slides/`；其中包含 `SKILL.md`、`STYLE_PRESETS.md`、`viewport-base.css`、`html-template.md`、`animation-patterns.md` 和 `scripts/`；追加本日志。
- 验证方式：安装器返回 `Installed frontend-slides to /Users/sardguo/.codex/skills/frontend-slides`；`sed -n '1,220p' /Users/sardguo/.codex/skills/frontend-slides/SKILL.md` 可正常读取；`rg --files /Users/sardguo/.codex/skills/frontend-slides` 确认模板和脚本文件存在。
- 可回滚锚点：如需撤销，可删除 `/Users/sardguo/.codex/skills/frontend-slides/`；之后重启 Codex 让技能列表刷新。

## 2026-05-23 18:02:32 CST

- 做了什么：基于 3 份得到新商学 AI 课程 PDF，为鲸锐体育生成“AI 增长操作系统”杂志风横向翻页 HTML PPT；补装隔离 PDF 解析环境，下载本地 Tesseract 简体中文语言包，对图片型 PDF 做 OCR 抽样；根据用户反馈修正草率命名，将交付物改为清晰中文项目名、中文 HTML 成品名和“素材”目录。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/ppt/鲸锐体育AI增长操作系统-杂志版.html`
  - `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/ppt/素材/03-leo-sports-ai.png`
  - `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/ppt/素材/04-jingqiu-marketing.png`
  - `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/ppt/素材/06-miao-ai-series.png`
  - `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/打开说明.md`
  - `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/.venv/`
  - `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/extract_pdf_text.py`
  - `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/ocr_pdf_sample.py`
  - `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/tessdata/chi_sim.traineddata`
  - `/Volumes/Lexar2T/AI协作/暂存/鲸锐体育AI学习杂志PPT/`
- 验证方式：运行 `extract_pdf_text.py` 确认 PDF 为图片型课件；运行 `ocr_pdf_sample.py` 对 3 份 PDF 共 54 个采样页做 OCR；用 Node 检查 HTML 中 slide 数为 11、3 个素材引用均存在；grep 确认 `[必填]` 与 `SLIDES_HERE` 占位符已清空；检查主题节奏无连续 3 页同主题。
- 可回滚锚点：无生产系统改动。若需撤销本次交付物，可删除 `/Volumes/Lexar2T/鲸锐体育/学习资料/鲸锐体育AI增长操作系统-杂志PPT-2026-05-23/`；若需撤销工具环境，可删除 `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/.venv/` 与 `/Volumes/Lexar2T/AI协作/脚本/pdf_tools/tessdata/chi_sim.traineddata`。

## 2026-05-24 09:56:13 CST

- 做了什么：按用户提供的 Tate Agents.md 配置方案，将 Tate 风格工作流配置为 Codex 用户级 `AGENTS.md`；保留原有 Lexar2T / 鲸锐全局规则；新增 `agent_memory` 三个用户级模板文件。
- 改了哪些文件 / 路径：
  - `/Users/sardguo/.codex/AGENTS.md`
  - `/Users/sardguo/.codex/templates/agent_memory/context.md`
  - `/Users/sardguo/.codex/templates/agent_memory/progress.md`
  - `/Users/sardguo/.codex/templates/agent_memory/bugs.md`
- 验证方式：读取 `/Users/sardguo/.codex/AGENTS.md` 确认 Tate 规则与 Lexar2T 规则均存在；读取三个模板文件确认模板已创建。
- 可回滚锚点：如需撤销，可用编辑器恢复 `/Users/sardguo/.codex/AGENTS.md` 为原先仅含 Lexar2T 指针的版本，并删除 `/Users/sardguo/.codex/templates/agent_memory/`。

## 2026-05-24 11:32:30 CST

- 做了什么：停用旧本地日报/WorkBuddy 自动化，清理重新出现的 `/Volumes/Lexar2T/workbuddy/` 残留目录；补齐并更新项目级 `agent_memory`。
- 改了哪些文件 / 路径：
  - 创建/更新 `/Volumes/Lexar2T/AI协作/agent_memory/{context.md,progress.md,bugs.md,archive/}`
  - 备份旧 LaunchAgent 到 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/disabled-launchagents-2026-05-24/`
  - 备份残留 workbuddy 内容到 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/workbuddy-residue-2026-05-24/`
  - 从 `~/Library/LaunchAgents/` 移走并禁用：`com.jingui.daily-report.plist`、`com.jingrui.daily-report-catchup.plist`、`com.jingrui.workbuddy-update.plist`、`com.jingrui.xiaomai-fetch.plist`、`com.jingrui.daily-aggregate.plist`、`com.jingrui.monthly-report.plist`、`com.jingrui.daily-healthcheck.plist`
  - 删除 `/Volumes/Lexar2T/workbuddy/`
- 验证方式：`test ! -e /Volumes/Lexar2T/workbuddy` 返回 `workbuddy removed`；`rg '/Volumes/Lexar2T/workbuddy' ~/Library/LaunchAgents` 返回无旧引用；`launchctl list` 未加载相关 label；云端 `curl http://127.0.0.1:8898/health` 返回 healthy。
- 可回滚锚点：如需恢复某个本地定时任务，将对应 `.plist.disabled` 从 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/disabled-launchagents-2026-05-24/` 复制回 `~/Library/LaunchAgents/` 并执行 `launchctl bootstrap gui/501 <plist>`；如需查看被删残留，使用 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/workbuddy-residue-2026-05-24/`。

## 2026-05-24 17:07:41 CST

- 做了什么：按用户要求安装/补齐 video spec builder 能力；官方 curated skills 无同名项，第三方 `skills.sh` 安装源因 GitHub 认证失败不可直装，因此按 Codex skill 结构本地创建 `video-spec-builder`，用于把视频创意、脚本、营销目标或素材整理成可执行的视频制作规格。
- 改了哪些文件 / 路径：
  - `/Users/sardguo/.codex/skills/video-spec-builder/SKILL.md`
  - `/Users/sardguo/.codex/skills/video-spec-builder/agents/openai.yaml`
- 验证方式：读取 `SKILL.md` 和 `agents/openai.yaml` 确认 frontmatter、触发描述、工作流和 UI 元数据存在；`ls -la /Users/sardguo/.codex/skills/video-spec-builder` 确认目录与文件已落位。
- 可回滚锚点：如需撤销，可删除 `/Users/sardguo/.codex/skills/video-spec-builder/`；之后重启 Codex 让技能列表刷新。

## 2026-05-25 - Obsidian 文件清理审计表

- 做了什么：按用户要求在 Obsidian 知识库中新增“文件清理审计表”，把已同步到 Obsidian 的花名册、价格体系、三周年活动、课程教案和 3 份学习资料登记为可追踪审计项，并标明原件处理建议。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：读取 `文件清理审计表.md` 确认 7 个已同步项目均登记；用 `rg '文件清理审计表'` 确认首页、业务记忆总索引和权威资料清单均已接入入口。
- 可回滚锚点：如需撤销，可删除 `Obsidian知识库/鲸锐体育/文件清理审计表.md`，并移除首页、业务记忆总索引、权威资料清单中对应的 Obsidian 链接。

## 2026-05-25 - Obsidian 日报系统与 AI 协作上下文整理

- 做了什么：按用户要求，把鲸锐日报系统从员工提报到老板总控台、历史导出、生产边界、字段口径、近期 ClaudeCode 改版记录、待办风险，以及 AGENTS/Codex/Claude 记忆中的稳定业务上下文整理进 Obsidian。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统总控台与使用说明.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统生产边界与操作规程.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统改版记录-20260524-20260525.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统字段与数据口径.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统待办与风险.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/日报系统/日报系统索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作与业务上下文总览.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`rg` 检查新 Obsidian 笔记未包含明文日报 token、Webhook 或常见密钥串；`rg` 确认日报系统索引、首页、业务总索引、权威资料清单和 AI 协作索引均已接入；`wc -l` 确认新增/更新日报系统与 AI 协作笔记共 618 行。
- 可回滚锚点：如需撤销，可删除新增的 5 篇日报系统细分笔记和 `AI协作与业务上下文总览.md`，恢复 `日报系统索引.md`、首页、业务总索引、权威资料清单、文件清理审计表和 AI 协作索引的上一版链接。

## 2026-05-25 - Obsidian 人员汇报关系与岗位职责草案

- 做了什么：根据已确认最新版花名册、日报系统角色字段和当前校区运营逻辑，整理人员汇报关系、校区负责人速查和岗位职责草案，写入 Obsidian；明确区分花名册事实和待用户确认的职责推导。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员汇报关系与负责人速查.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/岗位职责草案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员花名册索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：读取两篇新增 Obsidian 笔记确认包含校区负责人速查、各校区团队结构、岗位职责草案和待确认口径；用 `rg` 确认人员花名册索引、业务记忆总索引、文件清理审计表均已接入。
- 可回滚锚点：如需撤销，可删除新增的两篇人员相关笔记，并移除人员花名册索引、业务记忆总索引、文件清理审计表中对应链接。

## 2026-05-25 - OB 知识库 8 类资料采集表

- 做了什么：按用户要求，把“最值得继续放进 Obsidian 的 8 类资料”做成可发给各校区填写的 Excel 采集表，并配套 HTML 填写说明；同时在 Obsidian 建立采集表入口。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/鲸锐体育_OB知识库资料采集表_8类_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/鲸锐体育_OB知识库资料采集表_填写说明.html`
  - `/Volumes/Lexar2T/AI协作/脚本/excel_tools/create_ob_collection_forms.py`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料采集表/OB知识库资料采集表-8类.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 openpyxl 读取工作簿，确认共有 9 个 sheet（填写说明 + 8 类采集表），各 sheet 表头和行列数正常；`ls -lh` 确认 Excel 与 HTML 已落到业务文档目录；`rg` 确认 Obsidian 资料确认工作台、业务总索引、文件清理审计表均已接入。
- 可回滚锚点：如需撤销，可删除 `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/`、脚本 `create_ob_collection_forms.py` 和 Obsidian 中新增的采集表入口，并移除相关索引链接。

## 2026-05-25 - OB 资料采集表拆分为独立 Excel

- 做了什么：按用户要求，将原 8 个 sheet 的总工作簿拆成 8 个独立 Excel 文件，便于把不同内容分发给不同负责人填写；更新填写说明和 Obsidian 入口。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_01当前执行政策_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_02薪酬绩效规则_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_03私域名单索引_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_04日报系统运营手册_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_05校区经营档案_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_06人员职责汇报_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_07营销SOP_20260525.xlsx`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/单独表格/鲸锐体育_OB资料采集_08复盘库_20260525.xlsx`
  - `/Volumes/Lexar2T/AI协作/脚本/excel_tools/create_ob_collection_forms.py`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料采集表/OB知识库资料采集表-8类.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料确认工作台.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`ls -lh` 确认 `单独表格/` 下 8 个 Excel 已生成；用 openpyxl 逐个读取，确认每个文件包含 `填写说明` 和对应单一采集表两个 sheet；`rg` 确认 Obsidian 入口已更新为单独表格目录。
- 可回滚锚点：如需撤销拆分，只删除 `单独表格/` 目录，并把 Obsidian 采集表入口恢复为仅引用总工作簿。

## 2026-05-25 - 跨 AI 协作用个人使用画像

- 做了什么：按用户确认，以 ClaudeCode 版个人画像为主，合并 Codex 侧补充建议和近期 Obsidian / 资料采集项目，生成跨 AI 协作统一个人使用画像 Markdown 源文件与 HTML 浏览版。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Codex能力建设/个人使用画像/郭仲奇_个人使用画像_跨AI协作版_20260525.md`
  - `/Volumes/Lexar2T/AI协作/Codex能力建设/个人使用画像/郭仲奇_个人使用画像_跨AI协作版_20260525.html`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`ls -lh` 确认 Markdown 和 HTML 已生成；`rg` 确认 Obsidian AI 协作索引已接入；`rg` 检查未包含常见真实密钥串或日报明文 token，仅保留“不要输出 API key/webhook/token”的规则描述；`wc -l` 确认 Markdown 175 行、HTML 41 行。
- 可回滚锚点：如需撤销，可删除 `/Volumes/Lexar2T/AI协作/Codex能力建设/个人使用画像/`，并移除 Obsidian AI 协作索引中的两条路径。

## 2026-05-25 - 个人使用画像同步到 Obsidian

- 做了什么：按用户追问，将跨 AI 协作用个人使用画像同步进 Obsidian 知识库，并接入首页、业务记忆总索引、AI 协作索引和文件清理审计表。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/个人使用画像-郭仲奇-跨AI协作版.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`wc -l` 确认 Obsidian 画像文件 175 行；`rg '个人使用画像'` 确认首页、业务总索引、AI 协作索引、文件清理审计表均已接入；`rg` 检查未包含常见真实密钥串或日报明文 token，仅保留“不要输出 API key/webhook/token”的规则描述。
- 可回滚锚点：如需撤销，可删除 Obsidian 中的 `个人使用画像-郭仲奇-跨AI协作版.md`，并移除首页、业务总索引、AI 协作索引、文件清理审计表中的对应链接。

## 2026-05-25 - 合并 WorkBuddy 旧画像补充

- 做了什么：按用户要求，将 WorkBuddy 旧画像中仍有价值的居然之家、个人沟通特点、健身兴趣、教学主管薪酬改革、3 周年营销、全自动工资表、企业微信私域迁移、设计/文案/数据偏好等信息筛选合并进跨 AI 使用画像；同时明确旧日报 token、旧路径、旧巡检方式和投资仓位等不作为通用画像内容。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Codex能力建设/个人使用画像/郭仲奇_个人使用画像_跨AI协作版_20260525.md`
  - `/Volumes/Lexar2T/AI协作/Codex能力建设/个人使用画像/郭仲奇_个人使用画像_跨AI协作版_20260525.html`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/个人使用画像-郭仲奇-跨AI协作版.md`
- 验证方式：`cmp` 确认 Codex能力建设中的 Markdown 源文件与 Obsidian 版本一致；`rg` 检查未写入日报明文 token、投资仓位、身高体重等不适合通用画像的信息，仅保留“不要输出 API key/webhook/token”的规则描述；`wc -l` 确认 Markdown/Obsidian 画像均为 219 行，HTML 42 行。
- 可回滚锚点：如需撤销本次补充，可恢复上述三份文件到上一版，或删除“历史 WorkBuddy 记忆补充”小节及新增的居然之家、工资表、私域迁移、风格偏好相关条目。

## 2026-05-25 - 安装 obsidian-cli Codex skill

- 做了什么：按用户要求安装 Obsidian CEO Kepano 的 `obsidian-cli` Codex skill，用于后续通过 Obsidian CLI 与正在运行的 Obsidian vault 交互。
- 改了哪些文件 / 路径：
  - `/Users/sardguo/.codex/skills/obsidian-cli/SKILL.md`
- 验证方式：通过 skill-installer 从 GitHub `kepano/obsidian-skills` 的 `skills/obsidian-cli` 路径安装成功；读取 `SKILL.md` 确认包含 `obsidian read/create/search/append/property/tasks/backlinks` 等命令说明；`rg --files` 确认 skill 文件已落位。
- 可回滚锚点：如需撤销，可删除 `/Users/sardguo/.codex/skills/obsidian-cli/`；之后重启 Codex 让技能列表刷新。

## 2026-05-25 - OB 校区经营档案回收整理

- 做了什么：按用户提供的 8 份校区回收 Excel，整理“05校区经营档案”；过滤回收表中残留的十二小模板示例行和填写提醒行，生成 8 个校区的 Obsidian 档案、校区经营档案索引和汇总 Excel，并接入首页、业务记忆总索引、经营规则索引、资料采集表、权威资料清单和文件清理审计表。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/脚本/excel_tools/import_campus_profiles_to_ob.py`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/校区经营档案索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/一中校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/二中校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/阅海校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/实验二小校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/湖畔校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/十二小校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/吴忠校区经营档案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/中海环宇校区经营档案.md`
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/整理结果/05校区经营档案/鲸锐体育_校区经营档案汇总_20260525.xlsx`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料采集表/OB知识库资料采集表-8类.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/经营规则/经营规则索引.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：运行导入脚本输出 `rows=8 ignored=3`；用 openpyxl 读取汇总表确认 8 行、16 列，校区为一中、二中、阅海、实验二小、湖畔、十二小、吴忠、中海环宇；读取 Obsidian 索引确认 8 个档案链接存在且只记录 3 行真正模板示例行；用 `rg 校区经营档案` 确认首页、业务总索引、资料采集表、文件清理审计表、权威资料清单、经营规则索引均已接入。
- 可回滚锚点：如需撤销，可删除 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案/` 和汇总 Excel，并移除上述索引/审计页中的“校区经营档案”链接；原始回收 Excel 已保留在 Downloads 和业务回收文件目录，不受影响。

## 2026-05-25 - OB 当前执行政策回收整理

- 做了什么：按用户提供的 `01当前执行政策` 回收 Excel，整理校庆优惠、特殊课包和转介绍政策；将下载目录源表归档到资料收集回收目录，并生成 Obsidian 当前执行政策回收版笔记，接入政策与活动索引、资料采集表、业务记忆总索引、权威资料清单和文件清理审计表。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/回收文件/01当前执行政策/鲸锐体育_OB资料采集_01当前执行政策_20260525.xlsx`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/当前执行政策回收版-20260525.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/政策与活动索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料采集表/OB知识库资料采集表-8类.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用标准库解析 xlsx 内部 XML，确认有效政策记录 17 条；将 Excel 日期序列 46162/46173/46174/46203 转为 2026-05-20/2026-05-31/2026-06-01/2026-06-30；`rg` 检查当前执行政策笔记、索引、资料采集表、权威资料清单、审计表和进度文件均已接入。
- 可回滚锚点：如需撤销，可删除 `当前执行政策回收版-20260525.md` 和回收目录下归档 Excel，并移除上述索引/审计页中的“当前执行政策”相关行；Downloads 原始文件不受影响。

## 2026-05-25 - 修复 Excel 检查脚本 openpyxl 环境兼容

- 做了什么：排查 `openpyxl` 在当前环境不可用的原因，并修复 `inspect_excel.py`。当前 `python3` 指向 Homebrew Python 3.14，但 `openpyxl` 已安装在 Python 3.13 和 3.9 环境；Homebrew Python 3.14 受 PEP 668 外部管理限制，不能直接 `pip --user` 安装。本次改为脚本自动检测缺包并切换到已安装 `openpyxl` 的 `python3.13` 等解释器重跑。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/脚本/excel_tools/inspect_excel.py`
  - `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`python3 脚本/excel_tools/inspect_excel.py /Users/sardguo/Downloads/鲸锐体育_OB资料采集_01当前执行政策_20260525.xlsx --rows 8 --cols 6` 已成功读取 workbook、sheet 名和前 8 行；`python3.13 -c "import openpyxl"` 确认可用版本为 3.1.5。
- 可回滚锚点：如需撤销，可将 `inspect_excel.py` 恢复为直接 `from openpyxl import load_workbook` 的旧实现；不会影响已归档 Excel 和 Obsidian 笔记。

## 2026-05-25 - 固化普通工程问题先自修再汇报规则

- 做了什么：按用户纠正，补充协作风格规则：遇到缺包、服务未启动、文件未找到、命令失败、环境不匹配等普通工程问题，第一时间自行排查并修复，不把失败状态直接作为结论汇报；仅在生产写操作、破坏性操作、凭证、真实业务风险或必须用户授权的权限时先停下来确认。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/AGENTS.md`
  - `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`rg` 检查 `AGENTS.md` 的协作风格章节已新增“普通工程问题先自行排查并修复”的规则。
- 可回滚锚点：如需撤销，可删除 `AGENTS.md` 协作风格章节中本次新增的两条规则。

## 2026-05-26 安装 NANO AI Codex Skill

- 日期：2026-05-26
- 做了什么：按用户提供的下载地址 `https://mcp.nanoai.cn/mcp/skill/download` 下载并安装 NANO AI 图像助手 skill 到 Codex 本机 skills 目录。
- 改了哪些文件 / 路径：新增 `/Users/sardguo/.codex/skills/nano-cn-ai/`，包含 `SKILL.md`、`install.sh`、`install.bat`；临时下载与解包文件位于 `/Volumes/Lexar2T/AI协作/暂存/nano-skill-install/`。
- 验证方式：`curl -I` 确认下载源为 `application/zip`，`unzip -l` 确认包内结构，读取 `SKILL.md` 与安装脚本确认内容；安装后校验 `/Users/sardguo/.codex/skills/nano-cn-ai/SKILL.md` 存在，frontmatter 为 `name: nano-cn-ai`、`version: 1.3.0`。
- 可回滚锚点：删除 `/Users/sardguo/.codex/skills/nano-cn-ai/` 即可回滚本次 skill 安装；如需清理临时文件，可删除 `/Volumes/Lexar2T/AI协作/暂存/nano-skill-install/`。

## 2026-05-26 撤销 NANO AI Codex Skill 安装

- 日期：2026-05-26
- 做了什么：按用户要求删除刚安装的 `nano-cn-ai` skill，并清理对应临时下载/解包目录。
- 改了哪些文件 / 路径：删除 `/Users/sardguo/.codex/skills/nano-cn-ai/`；删除 `/Volumes/Lexar2T/AI协作/暂存/nano-skill-install/`。
- 验证方式：删除后执行路径存在性检查，返回 `skill_removed` 与 `temp_removed`。
- 可回滚锚点：如需恢复，可重新从 `https://mcp.nanoai.cn/mcp/skill/download` 下载并解包安装。

## 2026-05-26 40 天宣传海报 nanobanana 生图提示词

- 日期：2026-05-26 09:42:36 CST
- 做了什么：读取用户提供的 `/Users/sardguo/Downloads/宣传文案.xlsx`，按 `Sheet2` 前 40 条非空文案生成鲸锐体育 40 天宣传海报 nanobanana 生图提示词；统一为阳光、色彩绚烂、有趣、夺目的儿童体能/少儿篮球训练海报方向，并提供 Markdown 源稿和可直接打开的 HTML 成品。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/脚本/40天宣传生图提示词_20260526/generate_prompts.py`
  - `/Volumes/Lexar2T/鲸锐体育/营销/40天宣传生图提示词_20260526/鲸锐体育_40天宣传海报_nanobanana生图提示词_20260526.md`
  - `/Volumes/Lexar2T/鲸锐体育/营销/40天宣传生图提示词_20260526/鲸锐体育_40天宣传海报_nanobanana生图提示词_20260526.html`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 openpyxl 读取源 Excel，确认 `Sheet2` 共 69 条非空文案；脚本生成结果显示 `generated=40`；`rg -c '^## Day '` 校验 Markdown 为 40 条；`rg -c 'class="card"'` 校验 HTML 为 40 张卡片；Python `HTMLParser` 解析 HTML 返回 `html_parse=ok`。
- 可回滚锚点：如需撤销，删除 `/Volumes/Lexar2T/鲸锐体育/营销/40天宣传生图提示词_20260526/` 和 `/Volumes/Lexar2T/AI协作/脚本/40天宣传生图提示词_20260526/`，并将 `agent_memory/progress.md` 恢复到上一任务状态；原始 Excel 未被修改。

## 2026-05-26 同步 40 天宣传海报提示词到 Obsidian

- 日期：2026-05-26 09:50:57 CST
- 做了什么：按用户要求将 40 天 nanobanana 宣传海报提示词成果同步到 Obsidian 业务记忆库；新增“营销素材”入口，保存取数口径、成品路径、统一视觉规则、40 天主题列表和验证记录，并接入首页、业务总索引、AI 协作提示词索引和文件清理审计表。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/营销素材/营销素材索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/营销素材/40天宣传海报nanobanana生图提示词-20260526.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`obsidian` CLI 当前返回 `Vault not found`，因此直接写入本地 vault 文件结构；用 `rg -n '40 天宣传海报|营销素材|nanobanana' /Volumes/Lexar2T/AI协作/Obsidian知识库` 确认首页、业务总索引、AI 协作索引、营销素材索引、主题笔记和文件清理审计表均可检索；读取主题笔记确认包含源文件、成品文件、视觉规则、40 天主题列表和验证记录。
- 可回滚锚点：删除 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/营销素材/`，并移除 `首页.md`、`业务记忆总索引.md`、`AI协作索引.md`、`文件清理审计表.md` 中的“营销素材 / 40 天宣传海报”相关链接即可回滚；不会影响营销目录中的完整成品和原 Excel。

## 2026-05-26 固化交付物自动同步 Obsidian 规则

- 日期：2026-05-26 09:56:40 CST
- 做了什么：按用户要求“以后但凡产出了什么内容，就自动同步到 obsidian 里”，将该规则固化进 Lexar2T 跨工具规约和 Obsidian AI 协作记忆。明确以后凡产出可复用内容或交付物，默认同步 Obsidian 摘要入口并接入相关索引；敏感明细只记录脱敏摘要和源路径；完整大文件仍以原目录成品为准。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/AI协作/AGENTS.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作与业务上下文总览.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
- 验证方式：`rg -n 'Obsidian 自动同步|凡是产出可复用内容|自动同步一份摘要入口|默认同步 Obsidian'` 确认规则已写入 AGENTS、AI 协作与业务上下文总览、AI 协作索引。
- 可回滚锚点：如需撤销，删除 `AGENTS.md` 的 `5.3 Obsidian 自动同步` 小节和完成标准中的同步检查项，并移除两篇 Obsidian AI 协作笔记中的对应规则段落。

## 2026-05-26 - OB 人员职责汇报回收整理

- 做了什么：按用户提供的 `06人员职责汇报` 回收 Excel，整理 42 条人员职责、直接上级、实际工作负责人和日报角色记录；将下载目录源表归档到资料收集回收目录，并生成 Obsidian 人员职责汇报回收版笔记，接入人员花名册索引、汇报关系页、岗位职责草案、资料采集表、业务记忆总索引、权威资料清单和文件清理审计表。
- 改了哪些文件 / 路径：
  - `/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/回收文件/06人员职责汇报/鲸锐体育_OB资料采集_06人员职责汇报_20260525.xlsx`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员职责汇报回收版-20260526.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员花名册索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/人员汇报关系与负责人速查.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/人员花名册/岗位职责草案.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/资料采集表/OB知识库资料采集表-8类.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/权威资料清单.md`
  - `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 `python3.13 + openpyxl` 读取回收表，确认有效记录 42 条；统计岗位分布为总监 1、运营主管 1、人事行政经理 1、校区校长 6、销售主管 2、教练主管 3、教练 17、实习生 7、教务 4；日报角色为校长 8、教练 27、顾问 4、不填日报 3；用 `rg` 检查新笔记和各索引页均可检索。
- 可回滚锚点：如需撤销，可删除 `人员职责汇报回收版-20260526.md` 和回收目录下归档 Excel，并移除上述索引/审计页中的“人员职责汇报”相关行；Downloads 原始文件不受影响。


---

## 2026-05-27 鲸锐体育集团汇报 HTML + karpathy-mindset skill（Claude Code 记录）

### 1. 鲸锐体育集团汇报合并版

**做了什么：** 生成 `鲸锐体育集团汇报-合并版-20260527.html`（1849 行），整合集团层面汇报内容。

**文件路径：**
- `/Volumes/Lexar2T/AI协作/暂存/鲸锐体育集团汇报-合并版-20260527.html`

**验证方式：** 文件存在，1849 行，浏览器可直接打开。

**回滚锚点：** 删除暂存目录下该 HTML 即可，无生产改动。

---

### 2. karpathy-mindset skill 新建（Claude Code 工具链）

**做了什么：** 在 `~/.claude/skills/karpathy-mindset/` 新建 skill，把 Karpathy 方法论结构化为 4 条心法（Context engineering / 几个九可靠性 / Spec-as-code / Eval-first），含防幻觉三色来源标注机制。同步更新 `~/.claude/CLAUDE.md` 技能数 20→21。

**改了哪些文件：**
- 新建 `/Users/sardguo/.claude/skills/karpathy-mindset/SKILL.md`（232 行）
- 改 `/Users/sardguo/.claude/CLAUDE.md`（技能数 +1，索引加条目）

**回滚锚点：** `rm -rf ~/.claude/skills/karpathy-mindset/` + 手工撤 CLAUDE.md 改动。

## 2026-05-28 安装 karpathy-mindset skill 到 Codex

- 日期：2026-05-28 17:51:24 CST
- 做了什么：按用户要求，将 Claude Code 已安装的 `karpathy-mindset` skill 完整同步到 Codex skills 目录，方便在 VS Code 中使用 Codex 时调用同一套 LLM/AI 不确定性任务方法论。
- 改了哪些文件 / 路径：
  - 新增 `/Users/sardguo/.codex/skills/karpathy-mindset/SKILL.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/karpathy-mindset-skill.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：`shasum -a 256 /Users/sardguo/.claude/skills/karpathy-mindset/SKILL.md /Users/sardguo/.codex/skills/karpathy-mindset/SKILL.md` 返回同一 SHA256：`ead25698e8475d9186286e0872bfeece37ebf999408e3b36f0b54654adeb89fb`；`diff -q` 无差异；`wc -l` 显示两边均为 233 行。
- 可回滚锚点：如需撤销 Codex 安装，删除 `/Users/sardguo/.codex/skills/karpathy-mindset/`，并从 Obsidian 摘要和本次 progress 中移除 Codex 同步说明；Claude Code 原 skill 不受影响。

## 2026-05-29 考勤系统基础数据填写模板

- 日期：2026-05-29 08:10:25 CST
- 做了什么：为 2026 年 6 月上线日报服务器独立考勤模块，生成 HR 可填写的基础数据 Excel 模板和浏览器版填写说明。模板覆盖员工主档、校区审批关系、班次与大小周、请假类型、考勤扣款规则、月度报表导出口径、上线检查清单和数据字典。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/脚本/build_attendance_template.py`
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/考勤系统上线准备/鲸锐体育考勤系统基础数据填写模板_2026-06上线.xlsx`
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/考勤系统上线准备/鲸锐体育考勤系统基础数据填写说明_2026-06上线.html`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/数据/HR/考勤系统上线准备/鲸锐体育考勤系统基础数据填写模板_2026-06上线.xlsx`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/数据/HR/考勤系统上线准备/鲸锐体育考勤系统基础数据填写说明_2026-06上线.html`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/薪酬绩效/考勤系统基础数据模板-2026-06上线.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/薪酬绩效/薪酬绩效索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：运行 `python3 脚本/build_attendance_template.py` 生成模板并在脚本内校验 `.xlsx` 必要 XML 结构；用 `python3 -m zipfile -l` 确认业务目录 Excel 含 9 个工作表 XML；用 `wc -c` 确认 HTML 说明文件存在；用 `rg -n '考勤系统基础数据模板|2026-06 上线|attendance'` 确认 Obsidian 首页、业务总索引、薪酬绩效索引、主题笔记和文件清理审计表均可检索。
- 可回滚锚点：删除 `/Volumes/Lexar2T/鲸锐体育/数据/HR/考勤系统上线准备/` 下本次两个成品、删除 `/Volumes/Lexar2T/AI协作/暂存/考勤系统上线准备/` 下副本、删除 `/Volumes/Lexar2T/AI协作/脚本/build_attendance_template.py`、删除 Obsidian 主题笔记，并移除首页、业务总索引、薪酬绩效索引、文件清理审计表中的“考勤系统基础数据模板”相关链接即可回滚；本次没有修改生产日报服务器。
## 2026-05-29 10:44:14 CST

- 做了什么：按用户截图要求，基于近期 Codex/Claude work_log、Obsidian 业务知识库和 agent_memory，整理“近期 AI 推进情况简报”。简报将近期 AI 工作归纳为日报系统升级、业务知识库建设、营销素材生产、HR 考勤数字化准备、跨 AI 协作标准化五条主线，并给出 3000 元前期试点费用补偿与 6 月后 token/账号统一分发的对外口径。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.md`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/近期AI推进情况简报-20260529.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/首页.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 Python 标准库 `HTMLParser` 解析 HTML，返回 `html_parse=ok`；用 `rg` 校验成品和 Obsidian 摘要包含 `3000`、`token`、`日报系统`、`业务知识库`、`40 天宣传海报`、`考勤`、`视频`、`陈总` 等核心口径；`ls -lh` 确认 Markdown 与 HTML 已落到业务文档目录；`rg` 确认 Obsidian 首页和 AI 协作索引已接入。
- 可回滚锚点：删除 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/`，删除 Obsidian 摘要 `近期AI推进情况简报-20260529.md`，并移除首页与 AI 协作索引中的“近期 AI 推进情况简报”链接即可回滚；本次没有修改生产日报服务器。

## 2026-05-29 - AI 推进简报改为正式汇报最终版

- 做了什么：按用户纠正，将“近期 AI 推进情况简报”从建议说明稿改为可直接发给陈总的正式汇报稿。删除非汇报口径，重点补强 AI 推进内容，并加入下一阶段“鲸锐 SaaS 中台搭建、自动佣金核算、人力系统与考勤全部迁移、AI 内容与运营生产线”。
- 改了哪些文件 / 路径：
  - 重写 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.md`
  - 重写 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/近期AI推进情况简报-20260529.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 Python 标准库 `HTMLParser` 解析 HTML，返回 `html_parse=ok`；用 `rg` 校验成品包含“鲸锐 SaaS 中台”“自动佣金核算”“人力系统与考勤全部迁移”“日报系统”“业务知识库”“40 天宣传”等核心口径；检查正式交付稿已从“陈总：”开头，可直接作为汇报正文。
- 可回滚锚点：如需恢复上一版，可从编辑器历史或备份中找回 2026-05-29 10:44 左右版本；本次没有修改生产日报服务器。

## 2026-05-29 - AI 推进简报改为事实型材料并突出海报生产

- 做了什么：按用户再次纠正，将 AI 推进简报从信件式正式稿改为事实型汇报材料；删除信件起头和“汇报正文”结构，扩写“利用 AI 生成鲸锐体育海报素材，初步形成营销内容生产线”作为第一核心进展，并保留下一阶段 SaaS 中台、自动佣金核算、人力系统与考勤迁移等建设方向。
- 改了哪些文件 / 路径：
  - 重写 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.md`
  - 重写 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/近期AI推进情况简报-20260529.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 Python 标准库 `HTMLParser` 解析 HTML，返回 `html_parse=ok`；用 `rg` 校验交付稿包含“AI 生成鲸锐”“海报”“40 天宣传海报”“营销内容生产线”“鲸锐 SaaS 中台”“自动佣金核算”“人力系统与考勤全部迁移”等核心口径；确认业务交付目录中的 Markdown/HTML 不再包含信件式起头和费用/token 口径。
- 可回滚锚点：如需恢复上一版，可从编辑器历史或备份中找回 2026-05-29 10:50 左右版本；本次没有修改生产日报服务器。

## 2026-05-29 - AI 推进简报升级为图文并茂版

- 做了什么：按用户要求，将 AI 推进情况简报从文字版升级为图文展示版。已从 `40 天海报` 文件夹选取真实 AI 海报成品嵌入作品墙；新增 40 天提示词页面视觉、Obsidian 业务知识库关系图谱、日报系统与经营驾驶舱展示图，增强老板查看时的直观感。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
  - 更新 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.md`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/poster-01.png`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/poster-02.png`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/poster-03.png`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/poster-04.png`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/prompt-screen.svg`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/obsidian-graph.svg`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/assets/daily-dashboard.svg`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/近期AI推进情况简报-20260529.md`
- 验证方式：用 Python 标准库 `HTMLParser` 解析 HTML 返回 `html_parse=ok`；检查 HTML 引用的 7 个图像/SVG 素材均存在；用 `rg` 校验“海报成品、作品墙、关系图谱、经营驾驶舱、鲸锐 SaaS 中台、自动佣金核算、人力系统与考勤全部迁移”等核心口径存在。
- 可回滚锚点：如需恢复文字版，可从编辑器历史或备份中找回 2026-05-29 11:00 前后的版本；本次没有修改生产日报服务器。

## 2026-05-29 - AI 推进简报 HTML 改为单文件内嵌图片版

- 做了什么：按用户反馈“HTML 分享出去画面没了”，将图文简报中的外部图片/SVG 引用全部改为 data URI 内嵌资源，使 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html` 单独分享时也能保留海报、提示词图、Obsidian 图谱和日报系统展示图。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
- 验证方式：用 Python `HTMLParser` 解析 HTML 返回 `html_parse=ok`；统计 HTML 内 `data:image/` 共 8 处；用 `rg` 确认已无 `assets/poster`、`assets/prompt`、`assets/obsidian`、`assets/daily` 外部引用；文件大小约 11MB，符合图片已内嵌的预期。
- 可回滚锚点：如需恢复外部资源版，可从编辑器历史或同目录 `assets/` 重新生成外链版；本次没有修改生产日报服务器。

## 2026-05-29 - AI 推进简报 Obsidian 图片替换为真实截图

- 日期：2026-05-29 15:56:19 CST
- 做了什么：按用户提供的桌面截图，将 AI 推进情况简报 HTML 中的 Obsidian 业务知识库关系图谱图片替换为真实截图，并继续保持 HTML 为单文件内嵌图片版，方便直接分享不丢画面。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/鲸锐体育/文档/AI推进简报_20260529/鲸锐体育_AI推进情况简报_20260529.html`
  - 使用来源截图 `/Users/sardguo/Desktop/iShot_2026-05-29_15.52.06.png`
- 验证方式：用 Python 标准库 `HTMLParser` 解析 HTML 返回 `html_parse=ok`；统计 HTML 内 `data:image/` 共 8 处、`data:image/png` 共 6 处；确认仍包含 `Obsidian 业务知识库关系图谱` alt 文案；用 `rg` 确认已无 `assets/poster`、`assets/prompt`、`assets/obsidian`、`assets/daily`、`src="assets` 等外部图片引用；用 `rg` 校验核心口径仍包含“AI 生成鲸锐体育海报素材”“营销内容生产线”“鲸锐 SaaS 中台”“自动佣金核算”“人力系统与考勤全部迁移”。
- 可回滚锚点：如需恢复上一版 Obsidian 图，可从同目录 `assets/obsidian-graph.svg` 重新内嵌，或从编辑器历史恢复本次替换前的 HTML；本次没有修改生产日报服务器。

## 2026-05-29 - 阅海校区六一儿童节活动 500 元执行方案

- 日期：2026-05-29 16:16:00 CST
- 做了什么：读取用户提供的 `/Users/sardguo/Downloads/阅海6.1活动.docx`，对原“六一儿童节亲子趣味篮球嘉年华”方案做执行评估，并在 500 元预算内重做可落地版本。方案保留 120 分钟亲子篮球闯关结构，将高成本“大礼包/篮球周边”改为基础零食包、小奖品、团队奖、号码贴、眼罩、氛围物料和应急补充，并给出时间表、点位规则、人员分工、家长群邀约文案、检查表和风险控制。
- 改了哪些文件 / 路径：
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.md`
  - 新增 `/Volumes/Lexar2T/AI协作/暂存/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.html`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/营销/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.md`
  - 新增 `/Volumes/Lexar2T/鲸锐体育/营销/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.html`
  - 新增 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/阅海校区六一儿童节亲子篮球活动-500元执行方案-20260529.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/政策与活动索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 Python 标准库 `HTMLParser` 解析业务目录 HTML，返回 `html_ok 14073`；用 Python 计算预算分项 `210+90+50+35+20+45+30+20=500`；用 `rg` 校验 Markdown 成品包含“500 元”“30 组”“蒙眼”“家长群邀约”“风险控制”等关键执行内容；用 `ls -la` 确认 Markdown 和 HTML 已落到业务营销目录。
- 可回滚锚点：删除 `/Volumes/Lexar2T/鲸锐体育/营销/阅海六一活动_20260529/`，删除 `/Volumes/Lexar2T/AI协作/暂存/阅海六一活动_20260529/`，删除 Obsidian 摘要 `阅海校区六一儿童节亲子篮球活动-500元执行方案-20260529.md`，并移除政策与活动索引、业务记忆总索引中的对应链接即可回滚；本次没有修改生产日报服务器。

## 2026-05-29 - 修正阅海六一活动方案为校区执行手册口径

- 日期：2026-05-29 16:30:00 CST
- 做了什么：按用户反馈，修正阅海六一活动交付物的呈现口径。删除首屏和正文中的“500 元预算版”“原方案快速评估”“原方案调整判断”等分析型表达，将标题改为“阅海校区六一亲子篮球活动执行手册”，首屏直接呈现执行时间线、30 组亲子家庭、5+1 活动结构和 500 元物料预算，避免交付物像内部评审稿。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/鲸锐体育/营销/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.md`
  - 更新 `/Volumes/Lexar2T/鲸锐体育/营销/阅海六一活动_20260529/阅海校区六一儿童节亲子篮球活动_500元执行方案_20260529.html`
  - 同步更新 `/Volumes/Lexar2T/AI协作/暂存/阅海六一活动_20260529/` 下同名 Markdown 和 HTML 副本
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/政策与活动/阅海校区六一儿童节亲子篮球活动-500元执行方案-20260529.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
- 验证方式：用 `rg -n "预算版|原方案|快速评估|调整判断|降智|大礼包|不能做|超预算"` 检查业务目录、暂存副本和 Obsidian 摘要，返回无匹配；用 Python 标准库 `HTMLParser` 解析业务目录 HTML，返回 `html_ok 13968`；抽查 HTML 首屏确认标题为“阅海校区六一亲子篮球活动执行手册”。
- 可回滚锚点：如需恢复上一版，可从编辑器历史或本次前的 work_log 记录定位；本次没有修改生产日报服务器。

## 2026-05-30 - 修复 VS Code Claude Code 扩展无法启动

- 日期：2026-05-30 12:34:38 CST
- 做了什么：排查用户本机 VS Code 中 Claude Code 面板报 `Unsupported platform: darwin-arm64. No compatible Claude Code binary found.` 的问题。确认 VS Code 为 Universal arm64 可运行版本、Claude CLI 可运行、扩展内置 arm64 binary 本身正常；问题来自 VS Code 扩展自动更新/卸载状态卡住，扩展元数据曾指向 `.bak` 目录。已退出 VS Code，停止残留 Claude 扩展子进程，通过 `code --uninstall-extension anthropic.claude-code --force` 和 `code --install-extension anthropic.claude-code --force` 重写扩展安装状态，并重新打开 VS Code。
- 改了哪些文件 / 路径：
  - 修复本机 VS Code 扩展安装状态：`/Users/sardguo/.vscode/extensions/anthropic.claude-code-2.1.158-darwin-arm64`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/bugs.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`code --locate-extension anthropic.claude-code` 返回标准目录；`code --list-extensions --show-versions` 返回 `anthropic.claude-code@2.1.158`；扩展内置 binary `/Users/sardguo/.vscode/extensions/anthropic.claude-code-2.1.158-darwin-arm64/resources/native-binary/claude --version` 返回 `2.1.158 (Claude Code)`；重新打开 VS Code 后最新日志显示 `Claude code extension is now active?`，且未再匹配 `Unsupported platform` / `No compatible Claude Code binary` / `Error spawning Claude`。
- 可回滚锚点：如需回滚，可在 VS Code 退出后运行 `code --uninstall-extension anthropic.claude-code --force`，再重新安装指定版本；本次没有修改生产日报服务器，没有写入凭证。

## 2026-05-30 - 修复 ccswitch 识别不到 Codex CLI

- 日期：2026-05-30 13:44:19 CST
- 做了什么：排查 ccswitch 本地环境检查中 Codex 显示 `not installed or not executable` 的问题。确认 Codex CLI 本身可运行，但实际入口位于 `/Applications/Codex.app/Contents/Resources/codex`，独立 GUI 应用不一定能发现该 App 内部路径；已在 ccswitch 已能识别 Claude 的用户级 bin 目录创建稳定 `codex` 入口。
- 改了哪些文件 / 路径：
  - 新增/更新软链接 `/Users/sardguo/.npm-global/bin/codex -> /Applications/Codex.app/Contents/Resources/codex`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`/Users/sardguo/.npm-global/bin/codex --version` 返回 `codex-cli 0.135.0-alpha.1`；`ls -l /Users/sardguo/.npm-global/bin/codex` 确认软链接指向 Codex.app 内置可执行文件。
- 可回滚锚点：删除用户级软链接 `rm /Users/sardguo/.npm-global/bin/codex` 即可回滚；本次没有修改生产日报服务器，没有写入凭证。

## 2026-05-30 - 彻底清理 OpenClaw CLI 残留

- 日期：2026-05-30 13:49:16 CST
- 做了什么：按用户要求彻底清理本机已不用的 OpenClaw。确认 `/Applications/ClawX.app` 和 `/Applications/OpenClaw.app` 已不存在，ccswitch 识别到的是用户级 npm 全局包 `openclaw@2026.4.9` 以及坏软链接；已卸载 npm 全局包并删除坏软链接。
- 改了哪些文件 / 路径：
  - 删除 npm 全局包 `openclaw`
  - 删除 npm 全局包 `clawdhub`
  - 删除坏软链接 `/Users/sardguo/.local/bin/openclaw`
  - npm 自动移除 `/Users/sardguo/.npm-global/bin/openclaw` 和对应 `/Users/sardguo/.npm-global/lib/node_modules/openclaw`、`clawdhub`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`command -v openclaw` 返回未找到；`which -a openclaw` 无输出；`npm list -g --depth=0 | rg -i "openclaw|claw"` 无匹配；检查 `/Users/sardguo/.local/bin/openclaw`、`/Users/sardguo/.npm-global/bin/openclaw`、`/Users/sardguo/.npm-global/lib/node_modules/openclaw`、`/Users/sardguo/.npm-global/lib/node_modules/clawdhub` 均不存在；`/Applications/ClawX.app` 和 `/Applications/OpenClaw.app` 均不存在。
- 可回滚锚点：如需恢复，可重新安装对应 npm 包，例如 `npm install -g openclaw clawdhub`；本次没有修改生产日报服务器，没有写入凭证。

## 2026-05-30 - 升级 Claude Code CLI 到 2.1.158

- 日期：2026-05-30 13:51:20 CST
- 做了什么：按用户要求升级 ccswitch 提示可升级的 Claude Code CLI。确认升级前入口为 `/Users/sardguo/.npm-global/bin/claude`，全局 npm 包为 `@anthropic-ai/claude-code@2.1.156`；已通过 npm 升级到 `2.1.158`。
- 改了哪些文件 / 路径：
  - 更新 npm 全局包 `@anthropic-ai/claude-code`：`2.1.156` -> `2.1.158`
  - 更新命令入口对应包内容 `/Users/sardguo/.npm-global/lib/node_modules/@anthropic-ai/claude-code/`
  - 保持软链接 `/Users/sardguo/.npm-global/bin/claude -> ../lib/node_modules/@anthropic-ai/claude-code/bin/claude.exe`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`claude --version` 返回 `2.1.158 (Claude Code)`；`npm list -g --depth=0 | rg -i "@anthropic-ai/claude-code|claude"` 返回 `@anthropic-ai/claude-code@2.1.158`；`ls -l /Users/sardguo/.npm-global/bin/claude` 确认入口仍指向全局包。
- 可回滚锚点：如需回滚，可执行 `npm install -g @anthropic-ai/claude-code@2.1.156`；本次没有修改生产日报服务器，没有写入凭证。


## 2026-05-31 - 修复 VS Code MCP 配置并接入 NanoBanana

- 日期：2026-05-31 10:45:00 CST
- 做了什么：排查 VS Code 中 `MCP: List Servers` 看不到 `nano-banana` 的问题。确认用户级 `mcp.json` 原文件被拼接成两个连续 JSON 对象，导致 VS Code 无法解析；已合并为单个合法 JSON，保留原有 `pencil` MCP，并新增 `nano-banana` SSE 配置，API Key 采用 VS Code `inputs` 密码输入方式，不写入明文密钥。
- 改了哪些文件 / 路径：
  - 备份 `/Users/sardguo/Library/Application Support/Code/User/mcp.json.bak.20260531_nanobanana`
  - 更新 `/Users/sardguo/Library/Application Support/Code/User/mcp.json`
  - 临时生成并删除 `/Volumes/Lexar2T/AI协作/vscode-mcp.fixed.json`，避免 AI 协作根目录留散文件
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`jq . /Users/sardguo/Library/Application Support/Code/User/mcp.json` 成功解析；输出确认 `servers` 下同时包含 `pencil` 与 `nano-banana`，`nano-banana` 使用 `type: sse`、`url: https://mcp.nanoai.cn/sse`、`Authorization: Bearer ${input:nanobanana-api-key}`；`code --version` 返回 `1.122.1`。
- 可回滚锚点：如需恢复本次修改前配置，可执行 `cp /Users/sardguo/Library/Application\ Support/Code/User/mcp.json.bak.20260531_nanobanana /Users/sardguo/Library/Application\ Support/Code/User/mcp.json`；本次没有修改生产日报服务器，没有写入凭证。


## 2026-05-31 - 强制刷新 VS Code NanoBanana MCP 密钥输入槽

- 日期：2026-05-31 11:08:00 CST
- 做了什么：针对 VS Code NanoBanana MCP 反复报 `Error reading SSE stream: TypeError: terminated`，在保持 SSE 地址和服务名不变的前提下，将 VS Code MCP `inputs` 的密钥 ID 从 `nanobanana-api-key` 更换为 `nanobanana-api-key-v2`，强制 VS Code 下次启动该 MCP 时重新弹窗读取 API Key，排除旧密钥缓存或错误输入导致的连接问题。
- 改了哪些文件 / 路径：
  - 备份 `/Users/sardguo/Library/Application Support/Code/User/mcp.json.bak.20260531_nanobanana_v2`
  - 更新 `/Users/sardguo/Library/Application Support/Code/User/mcp.json`
  - 临时生成并删除 `/Volumes/Lexar2T/AI协作/vscode-mcp.nanobanana-v2.json`，避免 AI 协作根目录留散文件
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`jq . /Users/sardguo/Library/Application Support/Code/User/mcp.json` 成功解析；输出确认 `nano-banana` 仍使用 `type: sse` 和 `https://mcp.nanoai.cn/sse`，`Authorization` 改为 `Bearer ${input:nanobanana-api-key-v2}`；未写入明文 API Key。
- 可回滚锚点：如需恢复本次修改前配置，可执行 `cp /Users/sardguo/Library/Application\ Support/Code/User/mcp.json.bak.20260531_nanobanana_v2 /Users/sardguo/Library/Application\ Support/Code/User/mcp.json`；本次没有修改生产日报服务器，没有写入凭证。


## 2026-05-31 - 从 VS Code MCP 配置移除 NanoBanana

- 日期：2026-05-31 11:15:00 CST
- 做了什么：按用户决定停止折腾 NanoBanana MCP，改用网页版。已从 VS Code 用户级 MCP 配置中移除 `nano-banana` SSE 服务及对应 API Key input，仅保留原有 `pencil` MCP。
- 改了哪些文件 / 路径：
  - 备份 `/Users/sardguo/Library/Application Support/Code/User/mcp.json.bak.20260531_remove_nanobanana`
  - 更新 `/Users/sardguo/Library/Application Support/Code/User/mcp.json`
  - 临时生成并删除 `/Volumes/Lexar2T/AI协作/vscode-mcp.pencil-only.json`，避免 AI 协作根目录留散文件
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`jq . /Users/sardguo/Library/Application Support/Code/User/mcp.json` 成功解析；`rg -n "nano|banana|nanobanana" mcp.json` 无匹配；输出确认 `servers` 下仅剩 `pencil`。
- 可回滚锚点：如需恢复移除前配置，可执行 `cp /Users/sardguo/Library/Application\ Support/Code/User/mcp.json.bak.20260531_remove_nanobanana /Users/sardguo/Library/Application\ Support/Code/User/mcp.json`；本次没有修改生产日报服务器，没有写入凭证。


## 2026-05-31 - 从 VS Code MCP 配置移除 Pencil

- 日期：2026-05-31 11:18:00 CST
- 做了什么：按用户要求移除无使用需求的 `pencil` MCP。VS Code 用户级 MCP 配置已改为空 `servers`，当前不再注册任何 MCP 服务。
- 改了哪些文件 / 路径：
  - 备份 `/Users/sardguo/Library/Application Support/Code/User/mcp.json.bak.20260531_remove_pencil`
  - 更新 `/Users/sardguo/Library/Application Support/Code/User/mcp.json`
  - 临时生成并删除 `/Volumes/Lexar2T/AI协作/vscode-mcp.empty.json`，避免 AI 协作根目录留散文件
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`jq . /Users/sardguo/Library/Application Support/Code/User/mcp.json` 成功解析并显示 `{ "servers": {} }`；`rg -n "pencil|nano|banana|servers" mcp.json` 仅匹配空 `servers` 字段，无 MCP 服务名残留。
- 可回滚锚点：如需恢复移除前配置，可执行 `cp /Users/sardguo/Library/Application\ Support/Code/User/mcp.json.bak.20260531_remove_pencil /Users/sardguo/Library/Application\ Support/Code/User/mcp.json`；本次没有修改生产日报服务器，没有写入凭证。

## 2026-06-01 - 升级 Claude Code CLI 到 2.1.159

- 日期：2026-06-01 11:09:27 CST
- 做了什么：按用户要求升级 ccswitch 提示可升级的 Claude Code CLI。确认升级前终端 CLI 和 npm 全局包为 `2.1.158`，VS Code 扩展已自动更新到 `2.1.159`；已通过 npm 将全局 Claude Code CLI 升级到 `2.1.159`，使终端 CLI、npm 全局包、VS Code 扩展三处版本对齐。
- 改了哪些文件 / 路径：
  - 更新 npm 全局包 `@anthropic-ai/claude-code`：`2.1.158` -> `2.1.159`
  - 更新命令入口对应包内容 `/Users/sardguo/.npm-global/lib/node_modules/@anthropic-ai/claude-code/`
  - 保持软链接 `/Users/sardguo/.npm-global/bin/claude -> ../lib/node_modules/@anthropic-ai/claude-code/bin/claude.exe`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`claude --version` 返回 `2.1.159 (Claude Code)`；`npm list -g --depth=0 | rg -i "@anthropic-ai/claude-code|claude"` 返回 `@anthropic-ai/claude-code@2.1.159`；`code --list-extensions --show-versions | rg -i "anthropic|claude"` 返回 `anthropic.claude-code@2.1.159`；`ls -l /Users/sardguo/.npm-global/bin/claude` 确认入口仍指向全局包。
- 可回滚锚点：如需回滚，可执行 `npm install -g @anthropic-ai/claude-code@2.1.158`；本次没有修改生产日报服务器，没有写入凭证。

## 2026-06-02 - Stitch 日报提报页三页设计评估与本地草稿

- 日期：2026-06-02 11:40:00 CST
- 做了什么：评估用户提供的 `stitch_enterprise_smart_ops_hub.zip`，确认三张页面分别对应教练、校长、顾问提报页；对照生产日报系统只读检查后，判断 Stitch 稿是高保真静态 UI，适合做移动端视觉骨架，但不能原样上线。基于现有生产三页的 JS/payload/软校验，制作了三份本地草稿，追加 Stitch 风格移动端顶栏和卡片覆盖。
- 改了哪些文件 / 路径：
  - 解压对照素材到 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/stitch_src/`
  - 拉取生产副本到 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/*.prod.html`
  - 新建本地草稿：
    - `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/coach_feishu.stitch_draft.html`
    - `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/consult_feishu.stitch_draft.html`
    - `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/principal_feishu.stitch_draft.html`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/bugs.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`ssh root@81.70.174.77 'systemctl status daily-report --no-pager -l | sed -n "1,100p"'`、`ssh root@81.70.174.77 'curl -sS http://127.0.0.1:8898/health'`、`rg -n "buildPayload|submitData|/api/submit|mobile-topbar|Stitch Luminous Enterprise refresh"` 对比生产逻辑与草稿覆盖块，确认脚本未被截断；本机没有可用的 Playwright/Chromium，所以只完成结构级 sanity check，未做真实截图。
- 可回滚锚点：本次未覆盖生产文件；若要撤销本地草稿，删除 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/*.stitch_draft.html` 即可。

## 2026-06-02 - 修正 Stitch 提报页草稿顶栏 Logo

- 日期：2026-06-02 12:01:00 CST
- 做了什么：用户指出草稿顶栏 logo 显示不对，并提供原图 `jingrui-logo-primary.png`。已将原来 CSS 伪造的金色弧形/文字替换为真实图片 logo。
- 改了哪些文件 / 路径：
  - 复制 logo 到 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/jingrui-logo-primary.png`
  - 更新 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/coach_feishu.stitch_draft.html`
  - 更新 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/consult_feishu.stitch_draft.html`
  - 更新 `/Volumes/Lexar2T/AI协作/暂存/stitch提报页迁移_20260602/principal_feishu.stitch_draft.html`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`sips -g pixelWidth -g pixelHeight` 确认原图尺寸为 `3463 x 2406`；`view_image` 确认原图为金色透明 logo；`rg -n "mobile-logo|jingrui-logo-primary.png"` 确认三份草稿均引用真实 logo；`ls -lh` 确认本地 logo 文件存在。
- 可回滚锚点：本次未覆盖生产文件；如需撤销，删除草稿目录下 `jingrui-logo-primary.png`，并把三份草稿的 `<img class="mobile-logo"...>` 还原为旧的 `mobile-brand` 文本即可。

## 2026-06-02 - 修正日报汇总续费口径与运营驾驶舱日期范围

- 日期：2026-06-02 13:22:59 CST
- 做了什么：按用户反馈修正生产日报系统两个前端问题。日报汇总页将“新签月卡”目标卡替换为“续费营收”，续费营收只汇总人员/校区提报中的续费字段，不再混入新签；运营驾驶舱新版 v2 模块取消固定近 30 天请求，改为跟随页面当前 `startDate/endDate`，并对趋势数据做日期范围过滤，避免选择 6 月时仍显示 5 月内容。
- 改了哪些文件 / 路径：
  - 生产备份 `/opt/jingrui-daily-v2/html/summary_report.html.bak.renew_opsfix_20260602_132134`
  - 生产备份 `/opt/jingrui-daily-v2/html/ops_dashboard_content.html.bak.renew_opsfix_20260602_132134`
  - 更新生产 `/opt/jingrui-daily-v2/html/summary_report.html`
  - 更新生产 `/opt/jingrui-daily-v2/html/ops_dashboard_content.html`
  - 本地草稿 `/Volumes/Lexar2T/AI协作/暂存/summary_ops修正_20260602/summary_report.fixed.html`
  - 本地草稿 `/Volumes/Lexar2T/AI协作/暂存/summary_ops修正_20260602/ops_dashboard_content.fixed.html`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：生产只读检查确认 `daily-report.service` active、`/health` healthy；本地用 Node 解析两个 fixed HTML 内联脚本成功；生产执行 `cd /opt/jingrui-daily-v2 && tools/smoke_test.sh` 通过，关键接口和页面均 200；带 token 访问 `summary_report.html` 与 `ops_dashboard_content.html` 均返回 200；生产 grep 确认“新签月卡”已移除，驾驶舱 v2 已接入 `loadV2Dashboard(start,end,analytics)`。
- 可回滚锚点：如需回滚，可在生产执行 `cd /opt/jingrui-daily-v2 && cp html/summary_report.html.bak.renew_opsfix_20260602_132134 html/summary_report.html && cp html/ops_dashboard_content.html.bak.renew_opsfix_20260602_132134 html/ops_dashboard_content.html`；本次只改静态 HTML，不涉及数据库、后端接口或服务重启。

## 2026-06-02 - 日报 V2 收尾校验

- 日期：2026-06-02 13:28:55 CST
- 做了什么：在用户确认 Claude Code 已停止编写 V3 内容后，对现有生产 V2 做收尾核验。确认服务状态、页面访问、脚本解析、V3/Claude 残留、运营驾驶舱日期范围、汇总页续费复算口径均正常；本轮未再覆盖生产文件。
- 改了哪些文件 / 路径：
  - 新建本地只读校验副本目录 `/Volumes/Lexar2T/AI协作/暂存/v2收尾校验_20260602/`
  - 拉取生产副本 `/Volumes/Lexar2T/AI协作/暂存/v2收尾校验_20260602/summary_report.production.html`
  - 拉取生产副本 `/Volumes/Lexar2T/AI协作/暂存/v2收尾校验_20260602/ops_dashboard_content.production.html`
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`systemctl status daily-report` 显示 active；`/health` 返回 healthy v2；`tools/smoke_test.sh` 通过；`/summary.html`、`/summary_report.html`、`/ops_dashboard.html`、`/ops_dashboard_content.html` 带 token 均返回 200；Node 解析生产 HTML 内联脚本通过；grep 未发现 V3/Claude/新签月卡残留，`近 30 天` 仅保留在汇总页快捷筛选按钮；`/api/analytics?start=2026-06-01&end=2026-06-02` 只返回 6 月 1 日和 6 月 2 日，真实日报复算新签营收 0、续费营收 13564，与接口口径一致。
- 可回滚锚点：本轮无生产改动，无需回滚；上一轮静态 HTML 覆盖仍可用 `/opt/jingrui-daily-v2/html/summary_report.html.bak.renew_opsfix_20260602_132134` 和 `/opt/jingrui-daily-v2/html/ops_dashboard_content.html.bak.renew_opsfix_20260602_132134` 回滚。

## 2026-06-05 - 核查 Claude Code 2.1.163 升级提示

- 日期：2026-06-05
- 做了什么：按用户要求处理 ccswitch 提示的 Claude Code `2.1.162` -> `2.1.163` 升级。确认本机 CLI 和 npm 全局包当前为 `2.1.162`；尝试安装 `@anthropic-ai/claude-code@2.1.163`，npm 返回该版本不存在；进一步查询 npm registry，确认当前官方发布版本最高仍为 `2.1.162`。
- 改了哪些文件 / 路径：
  - 更新 `/Volumes/Lexar2T/AI协作/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`claude --version` 返回 `2.1.162 (Claude Code)`；`npm list -g --depth=0 | rg -i "@anthropic-ai/claude-code|claude"` 返回 `@anthropic-ai/claude-code@2.1.162`；`npm install -g @anthropic-ai/claude-code@2.1.163` 返回 `ETARGET No matching version found`；`npm view @anthropic-ai/claude-code version versions --json` 返回当前发布版本为 `2.1.162`，版本列表最高也是 `2.1.162`。
- 可回滚锚点：本次未成功安装新版本，CLI 仍保持 `2.1.162`；如后续 npm 发布 `2.1.163`，可重新执行 `npm install -g @anthropic-ai/claude-code@2.1.163`；本次没有修改生产日报服务器，没有写入凭证。

## 2026-06-05 - 建立 Lexar2T 离线同步机制

- 日期：2026-06-05 13:00:00 CST
- 做了什么：按用户要求建立“外置硬盘 Lexar2T 未挂载时先写本机离线队列，重新挂载后同步回外置硬盘”的机制。补齐本机 AI 工作台标准 `agent_memory`，创建离线队列结构，新增挂盘后同步脚本，并把规则写入本机同步说明、Lexar2T 统一规约和 Obsidian AI 协作索引。
- 改了哪些文件 / 路径：
  - 新建 `/Users/sardguo/Desktop/AI工作台/agent_memory/context.md`
  - 新建 `/Users/sardguo/Desktop/AI工作台/agent_memory/progress.md`
  - 新建 `/Users/sardguo/Desktop/AI工作台/agent_memory/bugs.md`
  - 新建 `/Users/sardguo/Desktop/AI工作台/agent_memory/archive/`
  - 新建 `/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/{work_logs,obsidian_notes,deliverables,manifests}/`
  - 新建 `/Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh`
  - 更新 `/Users/sardguo/Desktop/AI工作台/99-同步说明/README.md`
  - 更新 `/Volumes/Lexar2T/AI协作/AGENTS.md`
  - 新建 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/Lexar2T离线同步机制.md`
  - 更新 `/Volumes/Lexar2T/AI协作/Obsidian知识库/AI协作/工作日志与提示词/AI协作索引.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`bash -n /Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh` 返回 `syntax_ok`；在 Lexar2T 已挂载状态下运行 `/Users/sardguo/Desktop/AI工作台/scripts/sync_lexar_offline_queue.sh` 成功生成 manifest：`/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/manifests/synced_20260605_125846.txt`；确认脚本目标路径包含 Codex work_log、Obsidian 待整理目录和交付物待归位目录。
- 可回滚锚点：本次未改生产系统、未写凭证。若要撤销机制，可删除本机 `agent_memory/lexar_offline_queue/` 和 `scripts/sync_lexar_offline_queue.sh`，并从 `/Volumes/Lexar2T/AI协作/AGENTS.md`、Obsidian AI 协作索引中移除“Lexar2T 离线同步机制”条目；work_log 按规则只增不删。

## 2026-06-05 - 卸载 Cherry Studio

- 日期：2026-06-05 13:13:00 CST
- 做了什么：按用户要求卸载本机 Cherry Studio。确认应用 bundle id 为 `com.kangfenmao.CherryStudio`，当前无运行进程；移除应用本体和当前用户 Library 下的常见配置、缓存、HTTPStorage、Saved State 残留。保留 Lexar2T 软件安装包归档，不删除 `/Volumes/Lexar2T/工具杂项/Mac/Cherry-Studio-1.9.6-arm64.dmg`。
- 改了哪些文件 / 路径：
  - 移除 `/Applications/Cherry Studio.app`
  - 移除 `/Users/sardguo/Library/Application Support/CherryStudio`
  - 移除 `/Users/sardguo/Library/Caches/com.kangfenmao.CherryStudio`
  - 移除 `/Users/sardguo/Library/Preferences/com.kangfenmao.CherryStudio.plist`
  - 移除 `/Users/sardguo/Library/HTTPStorages/com.kangfenmao.CherryStudio`
  - 移除 `/Users/sardguo/Library/Saved Application State/com.kangfenmao.CherryStudio.savedState`（如存在）
  - 更新 `/Users/sardguo/Desktop/AI工作台/agent_memory/progress.md`
  - 更新 `/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md`
- 验证方式：`ls -1 /Applications | rg -i 'Cherry Studio|CherryStudio|cherry-studio'` 无输出；`ps aux | rg -i 'Cherry Studio|CherryStudio|cherry-studio' | rg -v rg` 无输出；逐项检查上述 Library 路径均显示 `gone`。
- 可回滚锚点：应用本体和主要用户数据最初移动到废纸篓目录 `~/.Trash/CherryStudio卸载_20260605_131125/`；如需恢复，可从废纸篓还原。Lexar2T 安装包仍保留，可重新安装。


## 2026-06-05｜填写《赢在直播》课前调查问卷

- 日期：2026-06-05
- 做了什么：读取用户提供的《赢在直播》课前调查问卷 DOCX，按光耀集团·鲸锐体育运动有限公司视角填写企业基本信息、直播目标、痛点、变现方式、课程关注项和开放问题，生成可提交的已填写 DOCX。
- 改了哪些文件 / 路径：
  - 原始文件：`/Users/sardguo/Downloads/《赢在直播》课前调查问卷(1).docx`（只读）
  - 本机生成：`/Users/sardguo/Desktop/AI工作台/out/赢在直播课前调查问卷_光耀集团鲸锐体育_已填写.docx`
  - 业务归档：`/Volumes/Lexar2T/鲸锐体育/学习资料/赢在直播课前调查问卷_光耀集团鲸锐体育_已填写.docx`
  - 脚本：`/Users/sardguo/Desktop/AI工作台/scripts/fill_live_questionnaire.py`
  - Obsidian 摘要：`/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/学习资料/赢在直播课前调查问卷.md`
- 验证方式：发现当前 Homebrew Python 无 `python-docx` 后，先尝试联网安装但受沙箱 DNS/审批系统限制；随后定位到 `/Users/sardguo/.codex/venvs/browser-use/bin/python` 已安装 `python-docx 1.2.0`，已改用该环境重新生成 DOCX。运行 `python3 -m zipfile -t out/赢在直播课前调查问卷_光耀集团鲸锐体育_已填写.docx` 验证 DOCX 包结构正常；用 `python-docx` 重新读取成品表格，抽查所有问卷题目、答案和勾选项均已写入。当前环境无 LibreOffice/soffice，未做渲染 PNG 视觉 QA。
- 可回滚锚点：删除或替换上述已填写 DOCX 与 Obsidian 摘要即可回退；原始问卷未修改。


### 2026-06-05 补充说明

用户指出“没有 python-docx 应安装/解决，不应绕过”。已按要求重新排查环境：当前系统 Python 3.14 未安装 `python-docx`，联网安装因沙箱 DNS/审批系统失败；本机 Codex browser-use 虚拟环境已有 `python-docx 1.2.0`，已用该环境重写脚本并重新生成/覆盖归档 DOCX。
