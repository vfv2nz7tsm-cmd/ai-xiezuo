#!/usr/bin/env bash
# Weekly backup restore verification (sqlite quick_check only, no service stop).
set -euo pipefail

BASE_DIR="${BASE_DIR:-/opt/jingrui-daily-v2}"
LATEST="${BASE_DIR}/system_backups/latest"
LOG="${BASE_DIR}/logs/backup_verify.log"
STAMP="$(date '+%F %T')"

log() { printf '[%s] %s\n' "$STAMP" "$*" | tee -a "$LOG"; }

if [[ ! -L "$LATEST" && ! -d "$LATEST" ]]; then
  log "FAIL: latest backup missing"
  exit 1
fi

TARGET="$(readlink -f "$LATEST")"
REPORTS_DB="${TARGET}/reports.sqlite3"
JINGRUI_DB="${TARGET}/jingrui.db"

if [[ ! -f "$REPORTS_DB" ]]; then
  log "FAIL: reports sqlite missing in $TARGET"
  exit 1
fi

if [[ ! -f "$JINGRUI_DB" ]]; then
  log "FAIL: jingrui.db missing in $TARGET"
  exit 1
fi

for db in "$REPORTS_DB" "$JINGRUI_DB"; do
  QC="$(sqlite3 "$db" 'PRAGMA quick_check;' 2>&1 || true)"
  if [[ "$QC" != "ok" ]]; then
    log "FAIL: quick_check=$QC path=$db"
    exit 1
  fi
done

CT_CAMPUS="$(sqlite3 "$JINGRUI_DB" 'SELECT COUNT(*) FROM campus_targets;' 2>/dev/null || echo 0)"
CT_PERSONAL="$(sqlite3 "$JINGRUI_DB" 'SELECT COUNT(*) FROM personal_targets;' 2>/dev/null || echo 0)"
if [[ "$CT_CAMPUS" -lt 1 || "$CT_PERSONAL" -lt 1 ]]; then
  log "FAIL: jingrui target tables empty campus=$CT_CAMPUS personal=$CT_PERSONAL"
  exit 1
fi

SIZE="$(du -sh "$TARGET" | awk '{print $1}')"
log "PASS: backup=$TARGET size=$SIZE quick_check=ok campus_targets=$CT_CAMPUS personal_targets=$CT_PERSONAL"
exit 0
