---
title: Backup共享盘回拷Lexar精选
type: note
tags:
  - 鲸锐体育
  - 营销素材
  - 文件整理
  - Backup共享盘
date: 2026-06-06
---
> **路径说明（2026-06-27）：** 本文档记录 Lexar/workbuddy 时代路径，作历史留档。 当前业务真源：`~/Desktop/鲸锐工作台/` · AI 真源：`~/Desktop/AI工作台/`。


# Backup共享盘回拷Lexar精选

## 一句话结论

Backup 共享盘中的高价值鲸锐资料已精选复制回 Lexar2T，并按正式业务目录落位；Backup 原件未移动、未删除，后续继续作为共享硬盘使用。

## 来源文件 / 输入

- 源盘：`/Volumes/Backup`
- 复制计划：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545/lists/copy_plan.tsv`
- 执行日志：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545/logs/rsync_all.log`
- 校验清单：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545/lists/copy_verify.tsv`

## 成品路径

- HTML 报告：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545/reports/Backup回拷Lexar精选报告_20260606.html`
- Markdown 报告：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545/reports/Backup回拷Lexar精选报告_20260606.md`
- 工作区：`/Users/sardguo/Desktop/AI工作台/暂存/backup_to_lexar_20260606_1545`

## 回拷目标

- 营销历史素材：`/Volumes/Lexar2T/鲸锐体育/营销/90_历史素材库/历史营销素材库_来自Backup_20260606/`
- 校区场馆素材：`/Volumes/Lexar2T/鲸锐体育/营销/05_校区场馆素材/校区场馆素材_来自Backup_20260606/`
- 口播采访素材：`/Volumes/Lexar2T/鲸锐体育/营销/06_视频口播采访素材/视频口播采访素材_来自Backup_20260606/`
- 赛事素材：`/Volumes/Lexar2T/鲸锐体育/数据/08_赛事数据与运营/赛事/历史赛事素材_来自Backup_20260606/`
- 合同资料：`/Volumes/Lexar2T/鲸锐体育/数据/04_合同协议/合同/`
- 证照审批：`/Volumes/Lexar2T/鲸锐体育/数据/05_证照审批与图纸/证照/`
- 财务资料：`/Volumes/Lexar2T/鲸锐体育/数据/06_财务发票/财务资料_来自Backup_20260606/`
- 报表资料：`/Volumes/Lexar2T/鲸锐体育/数据/01_经营报表与台账/报表/`
- HR 资料：`/Volumes/Lexar2T/鲸锐体育/数据/02_HR人事与考勤/HR/`
- 调研经营资料：`/Volumes/Lexar2T/鲸锐体育/文档/01_经营分析与决策报告/历史调研与经营资料_来自Backup_20260606/`

## 关键口径

- 本次是复制，不是剪切；不删除 Backup。
- 使用 `rsync --ignore-existing`，同名已存在文件不覆盖。
- 排除 `.DS_Store`、`._*`、`.__*`、`Thumbs.db`、`desktop.ini`、`.Spotlight-V100`、`.fseventsd`。
- `_90_待确认旧资料` 暂不复制回 Lexar；它文件数太碎、业务价值不确定，更适合作为共享盘“谁用谁拿”的待取资料。
- Obsidian 只保存摘要、路径和规则，不保存敏感明细。

## 验证方式

- `rsync` 全部任务退出码为 0。
- `copy_verify.tsv` 显示逐项目标文件数等于源文件数。
- `rg "error|failed|permission denied|No space|Input/output" rsync_all.log` 未发现错误。
- HTML 报告已生成并用 macOS `open` 打开。

## 后续可复用方式

- AI 或人工找素材优先查 Lexar2T 正式业务目录，不再回头依赖 Backup 临时结构。
- Backup 作为共享盘保留，适合给团队成员临时拿资料。
- 后续如要处理 `_90_待确认旧资料`，先生成索引，再按主题小批量复制进 Lexar，避免把旧桌面残留重新污染正式资料库。

## 接入索引

- [[鲸锐体育/业务记忆总索引]]
- [[鲸锐体育/营销素材/营销素材索引]]
- [[鲸锐体育/文件清理审计表]]

## 2026-06-06 目录治理后路径更新

本笔记中的回拷目标已随 [[鲸锐体育/文档/鲸锐体育目录治理|鲸锐体育目录治理]] 更新为新二级目录结构。目录迁移执行记录见：`/Users/sardguo/Desktop/AI工作台/暂存/jingrui_folder_governance_20260606_1700/lists/directory_move_executed.tsv`。
