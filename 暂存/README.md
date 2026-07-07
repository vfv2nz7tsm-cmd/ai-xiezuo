# 暂存

AI 草稿、未定稿交付物、Cursor 冲刺任务的**临时落点**。定稿后归位到 `~/Desktop/鲸锐工作台/` 对应桶。

## 规则

- 新草稿直接放本目录根层（若是一次性任务，可建 `YYYYMMDD_主题/` 子目录）
- **已完成 / 已上线 / 已 supersede** 的任务 → 移入 `归档/`
- 不在暂存长期堆生产源码；部署脚本放 `../脚本/jingrui_deploy/`

## 归档索引（2026-06-27 整理）

| 目录 | 内容 |
|------|------|
| `归档/20260623_Token与小程序/` | Token 阶段一、小程序 MVP 方案、claude-custom-skills |
| `归档/20260625_cursor冲刺/` | data_trust、weekly_review、ops_alerts、auto_nudge 等 6/25 冲刺 |
| `归档/20260619_日报鉴权/` | Token 安全与花名册鉴权 HTML |
| `归档/20260609_课时明细/` | coach-lesson-sessions 快照 |
| `归档/20260607_历史体检/` | Lexar 目录体检、环境补齐 |
| `归档/20260610_视频工作流/` | AI 视频工作流可视化页 |
| `归档/20260616_直播思维导图/` | 直播货品思维导图 |

## 干完活随手打扫

任务收尾时（或每周一次）在 AI 工作台根目录执行：

```bash
bash 脚本/cleanup_ai_workbench.sh --node-modules
```

| 默认可删 | 必须保留 |
|----------|----------|
| `__pycache__` / `*.pyc` | 最终 HTML / PDF / CSV 成品 |
| `.DS_Store` | `归档/`、可复用 `脚本/` |
| `cursor-worker*.log`（清空） | `package-lock.json` |
| `暂存/**/node_modules`（`npm install` 可恢复） | Obsidian 摘要与索引 |
| 重复中间目录（如 `*_fix` 巡检副本） | 业务定稿 → 鲸锐工作台 |

预览将删项：`bash 脚本/cleanup_ai_workbench.sh --dry-run --node-modules`

规约真源：`AGENTS.md` §5.4
