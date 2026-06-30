#!/usr/bin/env bash
# 用 CDP 调试端口启动 Cursor（CursorRemote 必需）
# 用法：先 Cmd+Q 完全退出 Cursor，再运行本脚本
osascript -e 'quit app "Cursor"' 2>/dev/null || true
sleep 2
open -a Cursor --args --remote-debugging-port=9222
echo "已启动 Cursor（CDP 9222）。验证：浏览器打开 http://127.0.0.1:9222/json"
