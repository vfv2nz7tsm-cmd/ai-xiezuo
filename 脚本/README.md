# 脚本

一次性小工具与生产部署脚本。**生产真源仍在** `81.70.174.77:/opt/jingrui-daily-v2`。

## 子目录

| 目录 | 用途 |
|------|------|
| `jingrui_deploy/` | 日报系统部署、Token/鉴权/Redis 热修复、smoke test |
| `patches/` | 本地 patch 脚本（common.js、backfill、feishu 等） |
| `browser_tools/` | HTML 校验等 |
| `excel_tools/` | Excel 批处理 |
| `office_tools/` | Office 相关 |
| `pdf_tools/` | PDF 相关 |
| `40天宣传生图提示词_20260526/` | 营销生图提示词批次 |

根层 `.py/.sh` 为通用工具；新 **jingrui_** 部署脚本请放 `jingrui_deploy/`。
