#!/usr/bin/env bash
set -euo pipefail

LABEL="com.jingrui.cursor-remote-worker"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"
UID_NUM="$(id -u)"
DOMAIN="gui/${UID_NUM}"

# 必须用 plist 路径 bootout；仅按 label 在「已加载但 pid 已死」时会报 No such process，留下僵尸条目
if [[ -f "$PLIST" ]]; then
  launchctl bootout "${DOMAIN}" "$PLIST" 2>/dev/null || true
fi
launchctl bootout "${DOMAIN}/${LABEL}" 2>/dev/null || true
rm -f "$PLIST"
# 不要 launchctl disable —— Sequoia 上 disable 后会导致后续 bootstrap 报 error 5

echo "✓ 已卸载开机自启 Worker"
echo "  若终端里还有手动 Worker，在对应窗口 Ctrl+C 停止"
