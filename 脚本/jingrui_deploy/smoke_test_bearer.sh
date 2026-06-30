#!/bin/bash
# Snapshot all GET endpoints' responses for before/after comparison.
TOKEN=$(python3 -c 'import json; print(json.load(open("/opt/jingrui-daily-v2/config.json"))["access_token"])')
BASE="http://127.0.0.1:8898"
OUT_DIR="${1:-/tmp/smoke_$(date +%s)}"
mkdir -p "$OUT_DIR"

DATE=$(date +%Y-%m-%d)
YESTERDAY=$(date -d 'yesterday' +%Y-%m-%d)
START_DATE=$(date -d '7 days ago' +%Y-%m-%d)

declare -a ENDPOINTS=(
  "/health"
  "/health/deep"
  "/api/my-reports?month=${DATE:0:7}&campus=12小校区&name=测试"
  "/api/check-submitted?date=${DATE}&campus=12小校区&name=测试"
  "/api/reports?date=${DATE}"
  "/api/reports?date=${YESTERDAY}"
  "/api/data-quality?date=${DATE}"
  "/api/quality/issues?date=${DATE}&status=open&limit=50"
  "/api/analytics?start_date=${START_DATE}&end_date=${DATE}"
  "/api/xiaomai/status"
  "/api/xiaomai/dashboard?date=${DATE}"
  "/api/xiaomai/students?limit=20&page=1"
  "/api/ops/health-summary?date=${DATE}"
  "/api/audit-logs?limit=20&date=${DATE}"
  "/api/admin/config"
  "/api/roster"
  "/api/goals"
  "/api/dashboard?date=${DATE}"
)

for ep in "${ENDPOINTS[@]}"; do
  url="${BASE}${ep}"
  fname=$(echo "$ep" | tr '/?&=' '____' | tr -d ' ' | head -c 100)
  if [[ "$ep" == "/health" || "$ep" == "/health/deep" || "$ep" == "/api/roster" || "$ep" == "/api/check-submitted"* || "$ep" == "/api/my-reports"* ]]; then
    curl -s "$url" > "${OUT_DIR}/${fname}.json" 2>&1
  else
    curl -s -H "Authorization: Bearer ${TOKEN}" "$url" > "${OUT_DIR}/${fname}.json" 2>&1
  fi
  echo "${ep} -> $(wc -c < "${OUT_DIR}/${fname}.json") bytes"
done

# HTML smoke (just status)
for h in summary.html summary_report.html ops_dashboard.html xiaomai_dashboard.html admin_config.html entry.html; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "${BASE}/${h}")
  echo "${h} -> ${code}"
done

echo "OUT: $OUT_DIR"
