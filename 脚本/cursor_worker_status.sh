#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"
LABEL="com.jingrui.cursor-remote-worker"
LOG="/Users/sardguo/Desktop/AI工作台/暂存/cursor-worker.log"
ERR="/Users/sardguo/Desktop/AI工作台/暂存/cursor-worker.err.log"

echo "=== Cursor CLI ==="
if command -v agent >/dev/null 2>&1; then
  agent status 2>&1 || true
else
  echo "agent 未安装"
fi

echo ""
echo "=== launchd (${LABEL}) ==="
if launchctl print "gui/$(id -u)/${LABEL}" >/dev/null 2>&1; then
  launchctl print "gui/$(id -u)/${LABEL}" | rg "state =|pid =|last exit" || true
else
  echo "未安装自启（运行 install_cursor_worker_launchagent.sh）"
fi

echo ""
echo "=== 进程 ==="
LAUNCH_PID="$(launchctl print "gui/$(id -u)/${LABEL}" 2>/dev/null | rg "^\s+pid = " | head -1 | sed 's/.*= //' || true)"
if [[ -n "${LAUNCH_PID:-}" ]] && ps -p "$LAUNCH_PID" -o command= 2>/dev/null | rg -q "worker start"; then
  ps -p "$LAUNCH_PID" -o pid=,command=
elif pgrep -fl "[.]local/bin/agent.*worker start" >/dev/null 2>&1; then
  pgrep -fl "[.]local/bin/agent.*worker start"
else
  echo "pgrep 未命中（若 launchd state=running 且日志正常，可忽略）"
fi

echo ""
echo "=== 最近日志（stdout 末 8 行）==="
if [[ -f "$LOG" ]]; then tail -n 8 "$LOG"; else echo "（无）"; fi

echo ""
echo "=== 最近错误（stderr 末 5 行）==="
if [[ -f "$ERR" ]]; then tail -n 5 "$ERR"; else echo "（无）"; fi
