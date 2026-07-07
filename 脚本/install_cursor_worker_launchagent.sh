#!/usr/bin/env bash
# 安装 Cursor Worker 开机自启（需已 agent login 过一次）
set -euo pipefail

LABEL="com.jingrui.cursor-remote-worker"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"
LOG_DIR="/Users/sardguo/Desktop/AI工作台/暂存"
WORKER_NAME="MacBook-MacBook-Pro"
WORKER_DIR="/Users/sardguo/Desktop/AI工作台"
AGENT_BIN="$HOME/.local/bin/agent"

mkdir -p "$LOG_DIR"

if [[ ! -x "$AGENT_BIN" ]]; then
  echo "未找到 $AGENT_BIN，请先安装：curl -sS https://cursor.com/install | bash"
  exit 1
fi

if ! "$AGENT_BIN" status 2>&1 | rg -q "Logged in as"; then
  echo "尚未登录，请先执行：agent login"
  exit 1
fi

if pgrep -f "[.]local/bin/agent.*worker start" >/dev/null 2>&1; then
  echo "检测到终端里已有手动 Worker 在跑。"
  echo "建议先在那个终端 Ctrl+C 停掉，再装自启，避免双实例。"
  read -r -p "仍继续安装自启？[y/N] " ans
  [[ "${ans:-}" =~ ^[Yy]$ ]] || exit 0
fi

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>
  <key>Comment</key>
  <string>Cursor My Machines Worker for 鲸锐日报远程修复</string>
  <key>ProgramArguments</key>
  <array>
    <string>${AGENT_BIN}</string>
    <string>worker</string>
    <string>start</string>
    <string>--worker-dir</string>
    <string>${WORKER_DIR}</string>
    <string>--name</string>
    <string>${WORKER_NAME}</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>HOME</key>
    <string>${HOME}</string>
    <key>PATH</key>
    <string>${HOME}/.local/bin:/usr/local/bin:/usr/bin:/bin</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>ThrottleInterval</key>
  <integer>10</integer>
  <key>StandardOutPath</key>
  <string>${LOG_DIR}/cursor-worker.log</string>
  <key>StandardErrorPath</key>
  <string>${LOG_DIR}/cursor-worker.err.log</string>
</dict>
</plist>
EOF

UID_NUM="$(id -u)"
DOMAIN="gui/${UID_NUM}"

# Bootstrap failed: 5 常见原因：
# 1) 同名服务已在 launchd 加载 → 用 plist 路径 bootout
# 2) macOS Sequoia+ 服务在 disabled 列表 → 必须先 enable 再 bootstrap
launchctl bootout "${DOMAIN}" "$PLIST" 2>/dev/null || true
launchctl bootout "${DOMAIN}/${LABEL}" 2>/dev/null || true
sleep 1

if launchctl print "${DOMAIN}/${LABEL}" >/dev/null 2>&1; then
  echo "launchd 仍有旧条目，强制 kickstart -k 后再卸…"
  launchctl kickstart -k "${DOMAIN}/${LABEL}" 2>/dev/null || true
  launchctl bootout "${DOMAIN}" "$PLIST" 2>/dev/null || true
  launchctl bootout "${DOMAIN}/${LABEL}" 2>/dev/null || true
  sleep 1
fi

launchctl enable "${DOMAIN}/${LABEL}"

if ! launchctl bootstrap "${DOMAIN}" "$PLIST"; then
  echo ""
  echo "Bootstrap 仍失败。请依次执行："
  echo "  launchctl enable gui/${UID_NUM}/${LABEL}"
  echo "  launchctl bootout gui/${UID_NUM} \"${PLIST}\""
  echo "  launchctl bootstrap gui/${UID_NUM} \"${PLIST}\""
  echo ""
  echo "或先卸载再装："
  echo "  bash $(dirname "$0")/uninstall_cursor_worker_launchagent.sh"
  echo "  bash $(dirname "$0")/install_cursor_worker_launchagent.sh"
  exit 1
fi
sleep 2

echo ""
echo "✓ 开机自启已安装"
echo "  plist：$PLIST"
echo "  Worker：${WORKER_NAME}"
echo "  工作区：${WORKER_DIR}"
echo "  日志：${LOG_DIR}/cursor-worker.log"
echo ""
echo "手机入口（Safari 收藏）："
echo "  https://cursor.com/agents#workerId=da9cb8b9-692a-47c6-8797-ce747f44a3a3"
echo ""
echo "常用命令："
echo "  状态：bash $(dirname "$0")/cursor_worker_status.sh"
echo "  卸载：bash $(dirname "$0")/uninstall_cursor_worker_launchagent.sh"
