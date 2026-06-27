#!/usr/bin/env bash
# 鲸锐日报 · 从生产拉取月度留档到 Lexar2T
# 用法：
#   pull_monthly_archive.sh           # 拉取全部 archives
#   pull_monthly_archive.sh 2026-05   # 只拉指定月份
set -euo pipefail

SERVER="${JINGRUI_SSH:-root@81.70.174.77}"
REMOTE_ROOT="${JINGRUI_REMOTE_ARCHIVE:-/opt/jingrui-daily-v2/archives}"
LOCAL_ROOT="${JINGRUI_LOCAL_ARCHIVE:-/Volumes/Lexar2T/鲸锐体育/数据/日报历史}"
LOG_DIR="/Volumes/Lexar2T/AI协作/脚本/日报归档/logs"
LOG_FILE="$LOG_DIR/pull_archive.log"

mkdir -p "$LOG_DIR" "$LOCAL_ROOT"

log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG_FILE"; }

if [[ ! -d "/Volumes/Lexar2T" ]]; then
  log "ERROR Lexar2T 未挂载，跳过拉取"
  exit 1
fi

mkdir -p "$LOCAL_ROOT"

pull_dir() {
  local remote="$1" local_dir="$2"
  mkdir -p "$local_dir"
  scp -r "$SERVER:$remote/." "$local_dir/"
}

if [[ -n "${1:-}" ]]; then
  log "pull one month=$1"
  pull_dir "$REMOTE_ROOT/$1" "$LOCAL_ROOT/$1"
else
  log "pull all archives"
  for ym in $(ssh "$SERVER" "ls -1 $REMOTE_ROOT 2>/dev/null"); do
    pull_dir "$REMOTE_ROOT/$ym" "$LOCAL_ROOT/$ym"
  done
fi

# 写本地索引
python3 - "$LOCAL_ROOT" <<'PY'
import json, os, sys
root = sys.argv[1]
months = []
for name in sorted(os.listdir(root)):
    mp = os.path.join(root, name, "manifest.json")
    if os.path.isfile(mp):
        m = json.load(open(mp, encoding="utf-8"))
        months.append({
            "month": name,
            "reports_count": m.get("reports_count"),
            "generated_at": m.get("generated_at"),
            "tarball": os.path.isfile(os.path.join(root, name, f"{name}.tar.gz")),
        })
index = {
    "updated_at": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "local_root": root,
    "months": months,
}
json.dump(index, open(os.path.join(root, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"indexed {len(months)} months")
PY

log "done -> $LOCAL_ROOT"
