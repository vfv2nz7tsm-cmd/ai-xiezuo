#!/usr/bin/env bash
set -euo pipefail

LABEL="com.jingrui.cursor-remote-worker"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"
UID_NUM="$(id -u)"

launchctl bootout "gui/${UID_NUM}/${LABEL}" 2>/dev/null || true
rm -f "$PLIST"
echo "✓ 已卸载开机自启 Worker"
echo "  若终端里还有手动 Worker，在对应窗口 Ctrl+C 停止"
