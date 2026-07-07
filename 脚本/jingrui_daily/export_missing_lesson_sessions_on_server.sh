#!/usr/bin/env bash
# 在生产机只读导出「缺 lesson_sessions」教练日报清单。
# 用法（需已获生产只读/运维授权，在 81.70.174.77 上执行）：
#   bash export_missing_lesson_sessions_on_server.sh 2026-06 /tmp/missing_lesson_sessions_2026-06.csv
# 然后将 CSV 下载到本机：
#   scp root@81.70.174.77:/tmp/missing_lesson_sessions_2026-06.csv \
#     ~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv
#
# 本脚本仅 SELECT，不写库、不重启服务。

set -euo pipefail

MONTH="${1:-2026-06}"
OUT="${2:-/tmp/missing_lesson_sessions_${MONTH}.csv}"
DB="${JINGRUI_REPORTS_DB:-/opt/jingrui-daily-v2/data/reports.sqlite3}"

if [[ ! -f "$DB" ]]; then
  echo "错误: 找不到数据库 $DB" >&2
  exit 1
fi

if ! [[ "$MONTH" =~ ^[0-9]{4}-[0-9]{2}$ ]]; then
  echo "错误: MONTH 须为 YYYY-MM，当前: $MONTH" >&2
  exit 1
fi

echo "只读导出 month=${MONTH} -> ${OUT}"
echo "数据库: ${DB}"

sqlite3 -header -csv "$DB" <<SQL > "$OUT"
SELECT
  campus,
  name,
  'coach' AS role,
  date AS report_date,
  'missing_lesson_sessions' AS status,
  CASE
    WHEN payload_json IS NULL OR trim(payload_json) = '' THEN 'payload_json 为空'
    WHEN payload_json NOT LIKE '%lesson_sessions%' THEN 'payload 无 lesson_sessions 字段'
    WHEN payload_json LIKE '%"lesson_sessions":[]%' THEN 'lesson_sessions 为空数组'
    WHEN payload_json LIKE '%"lesson_sessions": null%' THEN 'lesson_sessions 为 null'
    WHEN payload_json LIKE '%"lesson_sessions":null%' THEN 'lesson_sessions 为 null'
    ELSE 'lesson_sessions 缺失或无效'
  END AS missing_reason,
  '' AS amended_url
FROM reports
WHERE type = 'coach'
  AND date LIKE '${MONTH}-%'
  AND (
    payload_json IS NULL
    OR trim(payload_json) = ''
    OR payload_json NOT LIKE '%lesson_sessions%'
    OR payload_json LIKE '%"lesson_sessions":[]%'
    OR payload_json LIKE '%"lesson_sessions": null%'
    OR payload_json LIKE '%"lesson_sessions":null%'
  )
ORDER BY campus, name, date;
SQL

ROWS=$(( $(wc -l < "$OUT") - 1 ))
echo "完成: ${ROWS} 行（不含表头）"
echo "请 scp 到本机后覆盖: ~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv"
head -n 3 "$OUT" | sed 's/^/  /'
