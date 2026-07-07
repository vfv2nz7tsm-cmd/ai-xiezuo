# 短视频周报录入

## 输入

`input_accounts.csv` 字段：

| 字段 | 说明 |
|------|------|
| campus | 校区 |
| platform | 抖音 / 小红书 / 视频号 / 快手 等 |
| account | 账号名 |
| works | 本周作品数 |
| views | 播放量（全量周口径；若是前30天请写在 notes） |
| lives | 直播场次 |
| live_hours | 直播时长（小时，可空） |
| notes | 口径说明 |
| evidence_path | 截图/表格证据本地路径（可空） |

## 运行

```bash
cd ~/Desktop/AI工作台
python3 脚本/marketing/short_video_weekly_intake.py
```

## 与合并脚本关系

本工具是**上游录入层**；`merge_short_video_weekly_20260628.py` 读取的是鲸锐工作台里已整理的 `校区汇总_*.csv` / `账号明细_*.csv`。
录入校验通过后，可将本输出 `account_warnings.csv` 无告警行，手工或二次脚本转为合并脚本所需格式。
