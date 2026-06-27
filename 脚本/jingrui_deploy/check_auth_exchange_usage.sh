#!/bin/bash
# 监控 /api/auth/exchange 调用量（阶段一保留 exchange，7 月中旬评估删除）
# 用法：在服务器执行 bash check_auth_exchange_usage.sh [天数，默认7]
# 或 cron：0 9 * * 1 root bash /opt/jingrui-daily-v2/tools/check_auth_exchange_usage.sh 7 | mail ...

DAYS="${1:-7}"
LOG="/var/log/nginx/access.log"
ARCHIVE_GLOB="/var/log/nginx/access.log*"

echo "=== 鲸锐日报 auth/exchange 监控 ==="
echo "统计窗口：近 ${DAYS} 天"
echo "时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo ""

if ! command -v python3 >/dev/null; then
  echo "需要 python3"
  exit 1
fi

python3 << PY
import gzip
import re
from datetime import datetime, timedelta
from pathlib import Path

days = int("${DAYS}")
cutoff = datetime.now() - timedelta(days=days)
pat = re.compile(r"auth/exchange")
# nginx: IP - - [23/Jun/2026:08:32:54 +0800]
ts_pat = re.compile(r"\[(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2})")

def parse_ts(s):
    return datetime.strptime(s, "%d/%b/%Y:%H:%M:%S")

rows = []
for path in sorted(Path("/var/log/nginx").glob("access.log*")):
    opener = gzip.open if path.suffix == ".gz" else open
    try:
        with opener(path, "rt", errors="ignore") as f:
            for line in f:
                if "auth/exchange" not in line:
                    continue
                m = ts_pat.search(line)
                if not m:
                    continue
                ts = parse_ts(m.group(1))
                if ts < cutoff:
                    continue
                ip = line.split(" ", 1)[0]
                ua = "curl" if "curl/" in line else ("bot" if "bot" in line.lower() else "browser")
                ref = ""
                parts = line.split('"')
                if len(parts) > 1:
                    ref = parts[1][:80]
                rows.append((ts, ip, ua, ref))
    except Exception as e:
        print(f"skip {path}: {e}")

human = [r for r in rows if r[2] == "browser"]
curl = [r for r in rows if r[2] == "curl"]
bot = [r for r in rows if r[2] == "bot"]

print(f"总调用：{len(rows)}（真人浏览器 {len(human)} / curl {len(curl)} / bot {len(bot)}）")
print()
if human:
    print("真人浏览器调用明细：")
    for ts, ip, _, ref in sorted(human):
        print(f"  {ts}  {ip}  referer={ref}")
else:
    print("近窗口内无真人浏览器 exchange 调用。")
print()
if len(human) == 0:
    print("结论：可考虑进入 legacy_session 删除评估（仍需满 1 周观察期）。")
else:
    print("结论：仍有真人使用 exchange，暂勿删 legacy_session。")
PY
