---
name: local-workspace-rules
description: 本地 /Volumes/Lexar2T 目录治理后的范围/规则/常用命令/完成标准——AGENTS.md 的镜像
metadata: 
  node_type: memory
  type: project
  originSessionId: fa57d73e-beed-4580-a039-0bcae3fbeab4
---

跨工具规约主体在 `/Volumes/Lexar2T/AI协作/AGENTS.md`（Codex / Claude Code / WorkBuddy 共读）。处理本地任务前先按它对齐。

**Lexar2T 目录约定（2026-05-23 大整理后定型）：**
- `鲸锐体育/` — 业务唯一根目录，子目录：`数据/`、`营销/`、`文档/`、`学习资料/`、`技术系统/`
- `AI协作/` — 唯一 AI 工作区，子目录：`暂存/`、`脚本/`、`记忆备份/`、`Codex能力建设/`，附 `AGENTS.md` / `CLAUDE.md` / `README.md`
- `光耀集团/`、`安康通资料/`、`德佑门店资料/`、`工具杂项/` — 不动
- **已废弃：** `/Volumes/Lexar2T/vs code/` 和 `/Volumes/Lexar2T/workbuddy/`（已删除，禁止重建）

**项目范围（最关键，不能搞错）：**
- `AI协作/` 是 AI 协作的草稿与暂存区，**不是**鲸锐日报生产代码库
- AI 资产包括：一次性脚本（`AI协作/脚本/` 下 image2_tool / make_id_scans / id_scan_correct）、暂存交付物（`AI协作/暂存/`）、跨工具能力文档（`AI协作/Codex能力建设/`）
- 鲸锐日报生产源**只在** `81.70.174.77:/opt/jingrui-daily-v2`，端口 8898。任何本地 app.py / html/ 不是生产文件
- 生产改动前必须显式确认

**工作规则：**
- 业务交付按 `AI协作/AGENTS.md §1` 分桶到 `鲸锐体育/<桶>/`，不允许散落
- AI 工具产物先放 `AI协作/暂存/`，定稿再归位
- 交付物浏览器友好：报告/策略/清单/复盘/计划这类，**不能只给 Markdown**，要顺手出 HTML/PDF/PNG/SVG（与 [[deliverable-rules]] 一致）
- 凭证零文件化：API key、webhook URL 走环境变量或现有 secure config，不进 doc / 不进 commit
- Scoped edits：只改请求涉及的文件
- 搜索优先 `rg` / `rg --files`
- 危险命令（`rm`、`git reset --hard`、`git checkout --`）非用户明确要求不执行
- 生产/云端：先只读检查报告现状，再谈改动

**常用命令清单：**
- 目录健康：`ls /Volumes/Lexar2T/` / `du -sh /Volumes/Lexar2T/*/`
- AI 脚本现状：`ls "/Volumes/Lexar2T/AI协作/脚本/"`
- Python 编译检查：`python3 -m py_compile "/Volumes/Lexar2T/AI协作/脚本/image2_tool.py" "/Volumes/Lexar2T/AI协作/脚本/make_id_scans.py"`
- 图片工具：`python3 "/Volumes/Lexar2T/AI协作/脚本/image2_tool.py" show-config / generate --prompt ... --output ... / edit --image ... --prompt ... --output ...`
- ID 扫描：`python3 "/Volumes/Lexar2T/AI协作/脚本/make_id_scans.py" --front X --back Y --out-dir "/Volumes/Lexar2T/AI协作/脚本/id_scan_outputs"`
- macOS Vision 校正：`swift "/Volumes/Lexar2T/AI协作/脚本/id_scan_correct.swift" INPUT OUT_BASE 0`
- 静态 HTML：直接用文件路径浏览器打开，除非真需要才起 dev server

**生产只读检查（动手前先跑）：**
```sh
ssh root@81.70.174.77 'systemctl status daily-report --no-pager -l | sed -n "1,100p"'
ssh root@81.70.174.77 'curl -sS http://127.0.0.1:8898/health'
ssh root@81.70.174.77 'find /opt/jingrui-daily-v2 -maxdepth 2 -type f | sort | sed -n "1,160p"'
```
注意 service 名是 `daily-report`，不是 `jingrui-daily-v2`。生产任何写动作（编辑文件 / 重启服务 / 部署回滚）必须显式批准。

**完成标准（说"做完了"之前对照过）：**
- 文件改动确实落到预期路径
- 跑过语法/smoke 检查，或者明确说为什么没跑
- 浏览器交付物给出最终路径，确认能直接打开
- 生产排查：现役 service / process / path / port 是查出来的，不是猜的
- 剩余风险或后续动作具体说一句

**Why:** 这份规约就是为了避免"误把本地当生产"和"用 Markdown 糊弄结构化交付"两类事故；它对齐了 `/Volumes/Lexar2T/AI协作/AGENTS.md`，所有 AI 工具用一套规则。

**How to apply:** 任何涉及本地工作区文件的任务都先按这条规约对一遍范围；与 [[business-systems]] / [[deliverable-rules]] / [[collaboration-style]] 共同生效，本规约偏"操作边界与命令"，那几条偏"价值观与风格"。

参见 [[business-systems]] [[deliverable-rules]] [[collaboration-style]] [[work-log]]
