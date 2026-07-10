#!/usr/bin/env bash
# Read-only smoke: health + submission summary + key HTML pages.
# Excludes health-summary (writes DB), data-quality, analytics, quality/scan.
set -euo pipefail

BASE_URL="${JINGRUI_BASE_URL:-http://127.0.0.1:8898}"
CONFIG="${JINGRUI_CONFIG:-/opt/jingrui-daily-v2/secure/internal_api.json}"
DATE="${JINGRUI_CHECK_DATE:-$(date +%Y-%m-%d)}"

PASS=0
FAIL=0
declare -a FAILURES=()

log_pass() { PASS=$((PASS + 1)); echo "[PASS] $1"; }
log_fail() { FAIL=$((FAIL + 1)); FAILURES+=("$1"); echo "[FAIL] $1"; }

TOKEN=""
if [[ -f "$CONFIG" ]]; then
  TOKEN=$(python3 -c "import json; print(json.load(open(\"$CONFIG\")).get(\"internal_token\", \"\"))" 2>/dev/null || true)
fi
if [[ -z "$TOKEN" && -n "${JINGRUI_TOKEN:-}" ]]; then
  TOKEN="$JINGRUI_TOKEN"
fi

auth_url() {
  local path="$1"
  echo "${BASE_URL}${path}"
}

auth_curl() {
  local url="$1"
  if [[ -n "$TOKEN" ]]; then
    curl -fsS -H "Authorization: Bearer ${TOKEN}" "$url"
  else
    curl -fsS "$url"
  fi
}


check_json_endpoint() {
  local label="$1"
  local path="$2"
  local url
  if [[ -n "$TOKEN" ]]; then
    url=$(auth_url "$path")
  else
    url="${BASE_URL}${path}"
  fi
  local tmp code body
  tmp=$(mktemp)
  if [[ -n "$TOKEN" ]]; then
    code=$(curl -sS -m 15 -o "$tmp" -w "%{http_code}" -H "Authorization: Bearer ${TOKEN}" "$url" 2>/dev/null || echo "000")
  else
    code=$(curl -sS -m 15 -o "$tmp" -w "%{http_code}" "$url" 2>/dev/null || echo "000")
  fi
  body=$(cat "$tmp")
  rm -f "$tmp"
  if [[ "$code" != "200" ]]; then
    log_fail "${label} HTTP ${code}"
    return
  fi
  if ! python3 -c "import json,sys; json.loads(sys.argv[1])" "$body" 2>/dev/null; then
    log_fail "${label} invalid JSON"
    return
  fi
  if [[ "$label" == "health/deep" ]]; then
    if ! python3 -c "
import json,sys
d=json.loads(sys.argv[1])
checks=d.get(\"checks\") or {}
ok=bool(d.get(\"success\")) and all(checks.values()) if checks else bool(d.get(\"success\"))
sys.exit(0 if ok else 1)
" "$body" 2>/dev/null; then
      log_fail "${label} checks not all ok"
      return
    fi
  elif [[ "$label" == "submission-status" ]]; then
    if ! python3 -c "
import json,sys
d=json.loads(sys.argv[1])
ok=bool(d.get(\"success\")) and isinstance(d.get(\"summary\"), dict)
sys.exit(0 if ok else 1)
" "$body" 2>/dev/null; then
      log_fail "${label} missing summary"
      return
    fi
  fi
  log_pass "${label}"
}

check_html() {
  local page="$1"
  local url code
  if [[ -n "$TOKEN" ]]; then
    url="${BASE_URL}/${page}"
  else
    url="${BASE_URL}/${page}"
  fi
  if [[ -n "$TOKEN" ]]; then
    code=$(curl -sS -m 15 -o /dev/null -w "%{http_code}" -H "Authorization: Bearer ${TOKEN}" "$url" 2>/dev/null || echo "000")
  else
    code=$(curl -sS -m 15 -o /dev/null -w "%{http_code}" "$url" 2>/dev/null || echo "000")
  fi
  if [[ "$code" == "200" ]]; then
    log_pass "html/${page}"
  else
    log_fail "html/${page} HTTP ${code}"
  fi
}

echo "smoke_readonly start date=${DATE} base=${BASE_URL}"

check_json_endpoint "health" "/health"
check_json_endpoint "health/deep" "/health/deep"
if [[ -n "$TOKEN" ]]; then
  check_json_endpoint "submission-status" "/api/reports/submission-status?date=${DATE}"
else
  log_fail "submission-status missing token"
fi

for page in summary.html summary_report.html ops_dashboard.html xiaomai_dashboard.html admin_config.html entry.html; do
  check_html "$page"
done

echo "truth audit..."
if python3 "${JINGRUI_BASE_DIR:-/opt/jingrui-daily-v2}/tools/audit_truth_sources.py" >/tmp/truth_audit.json 2>/tmp/truth_audit.err; then
  log_pass "truth-audit"
else
  log_fail "truth-audit $(tr '\n' ' ' </tmp/truth_audit.err 2>/dev/null || cat /tmp/truth_audit.json 2>/dev/null || true)"
fi

echo "=== smoke_readonly summary ==="
echo "PASS: ${PASS}  FAIL: ${FAIL}"
if [[ ${#FAILURES[@]} -gt 0 ]]; then
  echo "Failures:"
  for f in "${FAILURES[@]}"; do
    echo "  - ${f}"
  done
fi

if [[ "$FAIL" -eq 0 ]]; then
  echo "RESULT: PASS"
  exit 0
else
  echo "RESULT: FAIL"
  exit 1
fi
