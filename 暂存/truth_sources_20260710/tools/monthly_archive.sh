#!/usr/bin/env bash
# 鲸锐日报 · 月度留档（生产端）
# 用法：
#   monthly_archive.sh              # 归档上一个月
#   monthly_archive.sh 2026-05      # 归档指定月份
#   monthly_archive.sh --backfill   # 从最早日报月到上一个月全部补齐
set -euo pipefail

BASE_DIR="${BASE_DIR:-/opt/jingrui-daily-v2}"
ARCHIVE_ROOT="${ARCHIVE_ROOT:-$BASE_DIR/archives}"
DB_PATH="${DB_PATH:-$BASE_DIR/data/reports.sqlite3}"
JINGRUI_DB_PATH="${JINGRUI_DB_PATH:-$BASE_DIR/jingrui.db}"
CONFIG_PATH="${CONFIG_PATH:-$BASE_DIR/config.json}"
LOG_DIR="${LOG_DIR:-$BASE_DIR/logs}"
LOG_FILE="${LOG_FILE:-$LOG_DIR/monthly_archive.log}"
PORT="${PORT:-8898}"

mkdir -p "$ARCHIVE_ROOT" "$LOG_DIR"

log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG_FILE"; }

pydate() {
  python3 - "$@" <<'PY'
import sys
from datetime import date, datetime

def add_months(ym, n):
    y, m = map(int, ym.split("-"))
    m += n
    while m > 12:
        y += 1
        m -= 12
    while m < 1:
        y -= 1
        m += 12
    return f"{y:04d}-{m:02d}"

cmd = sys.argv[1]
if cmd == "prev_month":
    today = date.today()
    first = today.replace(day=1)
    prev_last = first.toordinal() - 1
    d = date.fromordinal(prev_last)
    print(f"{d.year:04d}-{d.month:02d}")
elif cmd == "next_month":
    print(add_months(sys.argv[2], 1))
elif cmd == "month_end_exclusive":
    print(add_months(sys.argv[2], 1) + "-01")
PY
}

read_token() {
  python3 - "$CONFIG_PATH" <<'PY'
import json, sys
cfg = json.load(open(sys.argv[1], encoding="utf-8"))
print(__import__("json").load(open("/opt/jingrui-daily-v2/secure/internal_api.json")).get("internal_token", ""))
PY
}

archive_one_month() {
  local ym="$1"
  local dest="$ARCHIVE_ROOT/$ym"
  local start="${ym}-01"
  local end
  end="$(pydate month_end_exclusive "$ym")"

  if [[ -f "$dest/manifest.json" ]]; then
    log "skip $ym (manifest exists)"
    return 0
  fi

  mkdir -p "$dest"
  log "archive start month=$ym dest=$dest range=[$start,$end)"

  if [[ ! -f "$DB_PATH" ]]; then
    log "ERROR missing db $DB_PATH"
    return 1
  fi

  sqlite3 -json "$DB_PATH" \
    "SELECT * FROM reports WHERE date >= '$start' AND date < '$end' ORDER BY date, campus, name;" \
    > "$dest/reports.json"

  if command -v sqlite3 >/dev/null 2>&1; then
    sqlite3 "$DB_PATH" ".backup '$dest/reports.sqlite3.backup'"
    sqlite3 "$dest/reports.sqlite3.backup" "PRAGMA quick_check;" > "$dest/sqlite_quick_check.txt"
    if [[ -f "$JINGRUI_DB_PATH" ]]; then
      sqlite3 "$JINGRUI_DB_PATH" ".backup '$dest/jingrui.db.backup'"
      sqlite3 "$dest/jingrui.db.backup" "PRAGMA quick_check;" >> "$dest/sqlite_quick_check.txt"
    fi
  fi

  TOKEN="$(read_token)"
  curl -fsS -H "Authorization: Bearer ${TOKEN}" "http://127.0.0.1:${PORT}/api/goals" \
    > "$dest/goals.json"

  python3 - "$DB_PATH" "$dest/roster_snapshot.json" <<'PY'
import json, sqlite3, sys
db, out = sys.argv[1:3]
conn = sqlite3.connect(db)
conn.row_factory = sqlite3.Row
rows = conn.execute(
    """
    SELECT campus, name, position, role, status
    FROM staff_members
    WHERE COALESCE(status,'active') IN ('active','正式')
    ORDER BY campus, sort_order, id
    """
).fetchall()
conn.close()
roster = {}
for r in rows:
    roster.setdefault(r["campus"], []).append({
        "name": r["name"],
        "position": r["position"],
        "role": r["role"],
        "status": r["status"],
    })
json.dump(roster, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
  cp -a "$BASE_DIR/config.json" "$dest/config.redacted.json" 2>/dev/null || true
  python3 - "$dest/config.redacted.json" <<'PY' 2>/dev/null || true
import json, sys
p = sys.argv[1]
try:
    cfg = json.load(open(p, encoding="utf-8"))
except FileNotFoundError:
    raise SystemExit(0)
for k in ("wechat_webhook", "feishu_webhook"):
    if k in cfg:
        cfg[k] = "***REDACTED***"
json.dump(cfg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY

  python3 - "$DB_PATH" "$JINGRUI_DB_PATH" "$dest" "$ym" <<'PY'
import hashlib, json, os, sqlite3, sys
from datetime import datetime

reports_db, jingrui_db, dest, ym = sys.argv[1:5]
reports_path = os.path.join(dest, "reports.json")
conn = sqlite3.connect(reports_db)
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
counts = {t: conn.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0] for t in tables}
reports = json.load(open(reports_path, encoding="utf-8")) if os.path.getsize(reports_path) else []
by_type = {}
for r in reports:
    by_type[r.get("type", "?")] = by_type.get(r.get("type", "?"), 0) + 1

jingrui_counts = {}
if os.path.isfile(jingrui_db):
    jconn = sqlite3.connect(jingrui_db)
    for t in ("campus_targets", "personal_targets", "target_change_log", "target_month_locks"):
        try:
            jingrui_counts[t] = jconn.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0]
        except Exception:
            jingrui_counts[t] = None
    jconn.close()

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

files = {}
for name in sorted(os.listdir(dest)):
    fp = os.path.join(dest, name)
    if os.path.isfile(fp) and name != "manifest.json":
        files[name] = {"bytes": os.path.getsize(fp), "sha256": sha(fp)}

manifest = {
    "archive_month": ym,
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "source_host": os.uname().nodename,
    "reports_count": len(reports),
    "reports_by_type": by_type,
    "sqlite_table_counts": counts,
    "jingrui_table_counts": jingrui_counts,
    "canonical_sources": {
        "reports_db": reports_db,
        "jingrui_db": jingrui_db,
        "goals_api": "/api/goals",
        "roster_snapshot": "staff_members active",
    },
    "files": files,
}
json.dump(manifest, open(os.path.join(dest, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(reports))
PY

  local cnt
  cnt="$(python3 -c "import json; print(len(json.load(open('$dest/reports.json'))))")"
  tar -czf "$dest/${ym}.tar.gz" -C "$dest" \
    reports.json goals.json roster_snapshot.json config.redacted.json manifest.json sqlite_quick_check.txt reports.sqlite3.backup jingrui.db.backup 2>/dev/null \
    || tar -czf "$dest/${ym}.tar.gz" -C "$dest" .
  log "archive done month=$ym reports=$cnt tarball=${ym}.tar.gz"
}

earliest_report_month() {
  sqlite3 "$DB_PATH" "SELECT substr(MIN(date),1,7) FROM reports WHERE date IS NOT NULL AND date != '';" 2>/dev/null || echo ""
}

main() {
  if [[ "${1:-}" == "--backfill" ]]; then
    local start ym end
    start="$(earliest_report_month)"
    end="$(pydate prev_month)"
    [[ -n "$start" ]] || { log "no reports in db"; exit 0; }
    log "backfill from $start to $end"
    ym="$start"
    while [[ "$ym" < "$end" || "$ym" == "$end" ]]; do
      archive_one_month "$ym"
      ym="$(pydate next_month "$ym")"
    done
    exit 0
  fi

  local ym="${1:-$(pydate prev_month)}"
  archive_one_month "$ym"
}

main "$@"
