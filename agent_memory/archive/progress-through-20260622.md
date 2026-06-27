# 任务进度归档（截至 2026-06-22）

> 自 `progress.md` 迁出，2026-06-27 整理。

## 2026-06-22 · 校长异常自助处理

- [x] `routes/principal_backfill.py`：`GET /api/principal/my-anomalies` + `auto_resolve_after_report()`
- [x] `app.py` submit 入口注入 auto_resolve
- [x] `principal.html`：异常提示条 + 日期 min 90 天
- OB：[[鲸锐体育/日报系统/校长异常自助处理]]

## 2026-06-22 · 短视频 GEO 7 月计划

- 成品：`01-当前项目/鲸锐短视频GEO方案/`
- OB：[[鲸锐体育/营销素材/短视频GEO低强度月度计划]]

## 2026-06-21 · Claude 可上传 Skills

- 10 个 skill ZIP + README → `Codex能力建设/Claude可uploadSkills/`

## 2026-06-17～19 · 日报 Token/鉴权

- Cookie+Redis+HTTPS；roster 白名单 → [[Token安全改造与花名册鉴权]]

## 关键口径快照（2026-06-11）

| 项 | 结论 |
|---|---|
| 顾问新签 | `new_num`，删 `new_cards` |
| 课时费公式 | 口径甲：`(全价节×D + 半价节×D×50%) × (50% + 50%×E)` |
| 职级单价 D | 全区初70/中80/高90，实习35 |
| 阻断 | `open + high/medium` |

## 生产锚点（2026-06-11）

- `81.70.174.77:/opt/jingrui-daily-v2`，`:8898`
- 日报库：`data/reports.sqlite3`
