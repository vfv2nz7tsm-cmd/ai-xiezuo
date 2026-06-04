---
name: deliverable-rules
description: 交付物默认存 Lexar2T/鲸锐体育 并按内容分桶；结构化产出优先 HTML 而不是只给 Markdown
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 3a4020f0-39d6-4896-8439-1d5e4f36a773
---

**默认存放路径：** `/Volumes/Lexar2T/鲸锐体育/`，按 2026-05-23 整理后的桶结构归位，不要散落在 Documents/Codex/桌面/AI协作根。

业务桶：
- `数据/` — HR/合同/价格/绩效/赛事/小麦API/历史数据/报表
- `营销/` — 私域/营销战役/活动方案/转介绍政策
- `文档/` — 会议/方案对比/分析报告/治理记录
- `学习资料/` — 课程笔记、对外培训资料
- `技术系统/` — 系统/技术说明文档（生产源在云端，本地只放说明）

AI 工具产出：
- 草稿/未定稿 → `/Volumes/Lexar2T/AI协作/暂存/`
- 一次性脚本 → `/Volumes/Lexar2T/AI协作/脚本/`
- 跨工具能力文档 → `/Volumes/Lexar2T/AI协作/Codex能力建设/`
- 定稿后归位到 `鲸锐体育/<桶>/`

**交付格式规则：** 战略、报告、清单、复盘、计划、迁移记录这类结构化可分享产物，必须给一份能直接打开的 HTML / PDF / PNG / SVG 等浏览器友好成品。Markdown 可以作为源或备份，但不能是唯一交付物。

**Why:** 用户 2026-05-23 大整理时定型新结构。原 `workbuddy/` 多桶（鲸锐体育数据/技术系统/篮球/文档）已合并到 `鲸锐体育/` 一个根，AI 资产合并到 `AI协作/`。

**How to apply:**
- 写战略/报告/复盘类内容前，先确认输出路径在 `鲸锐体育/<桶>/`
- 草稿先去 `AI协作/暂存/`，定稿再归位
- 默认顺手生成 HTML 版本，不等用户再要求
- 清理类任务里：`node_modules`、`__pycache__`、`*.pyc`、`.DS_Store`、`*-venv`、缓存截图、一次性生成脚本默认可删；最终 HTML/MD 报告、可复用源码、验证样本、`out/` 渲染产物默认保留
- 大体积（>100M）删除前必报路径让用户确认

参见 [[user-identity]] [[business-systems]] [[local-workspace-rules]]
