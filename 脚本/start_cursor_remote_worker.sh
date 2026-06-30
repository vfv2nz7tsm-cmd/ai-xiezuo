#!/usr/bin/env bash
# 启动 Cursor 官方远程 Worker（手机/网页 cursor.com/agents 控本机）
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"
WORKSPACE="${1:-/Users/sardguo/Desktop/AI工作台}"

if ! command -v agent >/dev/null 2>&1; then
  echo "未找到 agent，先安装：curl -sS https://cursor.com/install | bash"
  exit 1
fi

STATUS="$(agent status 2>&1 || true)"
if [[ "$STATUS" == *"Not logged in"* ]]; then
  echo "尚未登录 Cursor CLI"
  echo "正在打开浏览器，请完成登录后重新运行本脚本…"
  agent login
  echo ""
  echo "若浏览器已显示登录成功，请再执行："
  echo "  bash \"$0\"${1:+ \"\$1\"}"
  exit 0
fi

echo "启动 Worker，工作区：$WORKSPACE"
echo "成功后用手机/浏览器打开终端里给出的 cursor.com/agents 链接"
exec agent worker start --worker-dir "$WORKSPACE" --name "MacBook-$(hostname -s)"
