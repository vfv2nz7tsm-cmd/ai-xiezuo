# missing_lesson_sessions_input.csv 说明

## 用途

供 `脚本/jingrui_daily/build_missing_lesson_sessions_packet.py` 生成本地催办包（HTML / 分校区 CSV / 话术）。

**本文件不含真实薪资或手机号；请用脱敏导出替换 sample。**

## 字段

| 字段 | 说明 |
|------|------|
| campus | 校区名 |
| name | 教练姓名 |
| role | 建议填 `coach` |
| report_date | 日报日期 YYYY-MM-DD |
| status | 如 `missing_lesson_sessions` |
| missing_reason | 缺明细原因简述 |
| amended_url | 补填链接（可空，脚本自动生成 coach.html 链接） |

## 如何用只读方式从生产导出（人工执行，勿把密钥写入本机）

1. 登录生产服务器只读会话（需已有授权）。
2. 在服务器上对 `data/reports.sqlite3` 执行只读查询，**不要**把数据库文件长期拷到本机仓库。

示例 SQL（在服务器上执行，结果重定向为 CSV 后下载到本机 `暂存/`）：

```sql
SELECT
  campus,
  name,
  'coach' AS role,
  date AS report_date,
  'missing_lesson_sessions' AS status,
  'payload 无 lesson_sessions 或为空' AS missing_reason,
  '' AS amended_url
FROM reports
WHERE type = 'coach'
  AND date LIKE '2026-06-%'
  AND (
    payload_json IS NULL
    OR payload_json NOT LIKE '%lesson_sessions%'
    OR payload_json LIKE '%"lesson_sessions":[]%'
    OR payload_json LIKE '%"lesson_sessions": null%'
  )
ORDER BY campus, name, date;
```

3. 将导出 CSV 列名对齐上表，保存为：

`~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv`

4. 本地生成催办包：

```bash
python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py
```

**管恩惠逐步清单（推荐）：** `暂存/课节明细导出催办操作清单_管恩惠_20260701.html`

**生产只读导出脚本模板：** `脚本/jingrui_daily/export_missing_lesson_sessions_on_server.sh`（在服务器上执行，勿在本机直接连库）

## 参考口径

- 2026-06-27 生产实查：6 月教练日报 470 条中约 283 条缺 `lesson_sessions`（见 `00-每日入口/开放待办核验_20260627.md`）。
- 缺明细会导致课节课时费按 0 计，影响薪酬复核。
