# marketing · 短视频直播周报

本地批处理，**不调用 AI API、不写生产、不自动发帖**。

---

## short_video_weekly_intake.py

### 用途

校区短视频/直播账号**周报录入校验**：按校区与平台汇总、质量告警、生成 7 月每周五 **GEO 选题模板**（规则模板，非大模型生成）。

### 输入文件格式

**默认路径：** `~/Desktop/AI工作台/暂存/短视频周报录入/input_accounts.csv`

| 字段 | 必填 | 说明 |
|------|------|------|
| campus | 是 | 校区名（与经营 10 校一致） |
| platform | 是 | `抖音` / `小红书` / `视频号` / `快手` / `B站` / `其他` |
| account | 是 | 账号名或 ID |
| works | 建议 | 作品数（整数） |
| views | 建议 | 播放量（整数） |
| lives | 建议 | 直播场次 |
| live_hours | 否 | 直播时长（小时，可小数） |
| notes | 否 | 口径备注（如「近30天」「单场复盘」） |
| evidence_path | 建议 | 截图证据的**本机绝对路径** |

**输入不存在时：** 自动生成 sample（4 行）+ `input_accounts.README.md`，不报错退出。

### 输出目录

`~/Desktop/AI工作台/暂存/短视频周报录入/output_YYYYMMDD/`

| 文件 | 说明 |
|------|------|
| `report.html` | KPI、校区/平台汇总、账号告警表 |
| `campus_summary.csv` | 按校区聚合 |
| `account_warnings.csv` | 逐账号 errors / warnings |
| `merge_ready_campus_summary.csv` | **merge 适配** 校区汇总（中文字段，兼容 `norm_summary`） |
| `merge_ready_account_detail.csv` | **merge 适配** 账号明细（兼容 `normalize_detail`） |
| `geo_topics.md` | 每周五 GEO 选题草稿（规则生成） |

### 质量告警规则

| 条件 | 告警 |
|------|------|
| 有作品、播放量为空 | 缺播放量 |
| 抖音无直播场次且 notes 未说明 | 缺直播数 |
| notes 含「前30天/近30天/单场复盘」等 | 疑似前30天口径 |
| evidence_path 为空或文件不存在 | 截图证据缺失 |

### 运行命令

```bash
cd ~/Desktop/AI工作台

# 默认输入 + 当天 output 目录
python3 脚本/marketing/short_video_weekly_intake.py

# 指定路径
python3 脚本/marketing/short_video_weekly_intake.py \
  --input 暂存/短视频周报录入/input_accounts.csv \
  --output-dir 暂存/短视频周报录入/output_20260701

open 暂存/短视频周报录入/output_$(date +%Y%m%d)/report.html
```

### 样例

| 项 | 值 |
|----|-----|
| 样例输入 | `暂存/短视频周报录入/input_accounts.csv` |
| 样例产出 | `暂存/短视频周报录入/output_20260701/` |
| 样例指标 | 4 账号 · 0 校验错误 · 4 质量告警（故意缺字段） |
| Smoke | `暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`（Tool 3） |

### 风险边界

- 播放量口径以运营备注为准；脚本只做规则提示，**不裁决**真实数据。
- `evidence_path` 仅检查文件是否存在，不上传云端。
- GEO 选题为模板草稿，发布前须营销负责人改写。

### 不能做什么

- ❌ 不能调用抖音/小红书 API 拉取后台数据
- ❌ 不能自动发帖、不能改鲸锐工作台生产文件
- ❌ 不能替代 `merge_short_video_weekly_20260628.py` 做跨周总汇总（见下节）
- ❌ 不能把含账号隐私的原始 CSV 写入 Obsidian

### 删除 / 回滚

```bash
rm -rf 暂存/短视频周报录入/output_YYYYMMDD
```

---

## 与 merge_short_video_weekly_20260628.py 的关系

| 工具 | 路径 | 角色 |
|------|------|------|
| **short_video_weekly_intake.py** | `脚本/marketing/` | **上游**：单表录入、校验、告警、GEO 选题 |
| **merge_short_video_weekly_20260628.py** | `脚本/` 根目录 | **下游**：合并鲸锐工作台 `短视频直播周报/` 下已整理的 `校区汇总_*.csv`、`账号明细_*.csv` → 总汇总 HTML/Excel |

**推荐流程（v2 · 可直接衔接 merge）：**

1. 编辑 `input_accounts.csv` → 跑 intake → 修掉 `account_warnings.csv` 告警  
2. 将输出目录中的 **`merge_ready_campus_summary.csv`**、**`merge_ready_account_detail.csv`** 复制到鲸锐工作台营销周报目录，或作为 merge 脚本额外输入  
3. 跑 `python3 脚本/merge_short_video_weekly_20260628.py` 刷新总报告  

`merge_ready_*` 字段已对齐 merge 脚本的 `norm_summary` / `normalize_detail` 中文列名，无需手工映射。

**旧流程（手工映射，仍可用）：**

| intake | merge |
|--------|-------|
| campus | 校区 |
| platform | 平台 |
| account | 账号 |
| works | 视频数量 |
| views | 播放量 |
| lives | 直播场次 |
| evidence_path | 截图证据 |
| notes | 备注 |

两脚本英文列 `campus_summary.csv` 与 merge 不直接互读；请优先用 **`merge_ready_*.csv`**。

---

## 相关文档

- 总索引：`脚本/README.md`
- 合并脚本说明：`脚本/README.md` § merge_short_video_weekly_20260628.py
- 验收总控台：`暂存/Cursor冲刺成果验收_20260701/report.html`
