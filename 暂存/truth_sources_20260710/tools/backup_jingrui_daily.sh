#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="${BASE_DIR:-/opt/jingrui-daily-v2}"
BACKUP_ROOT="${BACKUP_ROOT:-$BASE_DIR/system_backups}"
KEEP_DAYS="${KEEP_DAYS:-14}"
STAMP="$(date +%Y%m%d_%H%M%S)"
DEST="$BACKUP_ROOT/$STAMP"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/system_backup.log"

mkdir -p "$DEST" "$LOG_DIR"
cd "$BASE_DIR"

log() {
  printf '[%s] %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG_FILE"
}

log "backup start dest=$DEST"

: > "$DEST/sqlite_quick_check.txt"

if command -v sqlite3 >/dev/null 2>&1 && [ -f "$BASE_DIR/data/reports.sqlite3" ]; then
  sqlite3 "$BASE_DIR/data/reports.sqlite3" ".backup '$DEST/reports.sqlite3'"
  {
    echo "reports.sqlite3:"
    sqlite3 "$DEST/reports.sqlite3" "PRAGMA quick_check;"
  } >> "$DEST/sqlite_quick_check.txt"
else
  cp -a "$BASE_DIR/data/reports.sqlite3"* "$DEST/" 2>/dev/null || true
fi

if command -v sqlite3 >/dev/null 2>&1 && [ -f "$BASE_DIR/jingrui.db" ]; then
  sqlite3 "$BASE_DIR/jingrui.db" ".backup '$DEST/jingrui.db'"
  {
    echo "jingrui.db:"
    sqlite3 "$DEST/jingrui.db" "PRAGMA quick_check;"
  } >> "$DEST/sqlite_quick_check.txt"
fi

if [ -f "$BASE_DIR/config.json" ]; then
  cp -a "$BASE_DIR/config.json" "$DEST/config.json"
  python3 - "$DEST/config.json" <<'PY'
import json, sys
path = sys.argv[1]
cfg = json.load(open(path, encoding="utf-8"))
for k in ("wechat_webhook", "feishu_webhook"):
    if k in cfg:
        cfg[k] = "***REDACTED***"
json.dump(cfg, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
fi

mkdir -p "$DEST/secure"
cp -a "$BASE_DIR/secure/"*.json "$DEST/secure/" 2>/dev/null || true
cp -a "$BASE_DIR/secure/"*.env "$DEST/secure/" 2>/dev/null || true
tar -czf "$DEST/html.tar.gz" html
tar -czf "$DEST/app_and_tools.tar.gz" app.py daily_report_automation.py daily_report_catchup.py tools lib routes 2>/dev/null || true

find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -mtime +"$KEEP_DAYS" -print -exec rm -rf {} \; >> "$LOG_FILE" 2>&1 || true

latest="$BACKUP_ROOT/latest"
rm -f "$latest"
ln -s "$DEST" "$latest"

log "backup complete dest=$DEST size=$(du -sh "$DEST" | awk '{print $1}')"
