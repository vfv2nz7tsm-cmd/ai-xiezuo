#!/usr/bin/env bash
# Cursor Worker 状态巡检 → 生成 HTML 报告（只读检查，不登录、不读账号、不输出 token）
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="$(cd "$SCRIPT_DIR/.." && pwd)"
STAGING="$WORKSPACE/暂存"
DATE_TAG="$(date +%Y%m%d)"
OUT_HTML="$STAGING/cursor_worker_health_${DATE_TAG}.html"

LABEL="com.jingrui.cursor-remote-worker"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"
LOG="$STAGING/cursor-worker.log"
ERR="$STAGING/cursor-worker.err.log"
AGENT_BIN="$HOME/.local/bin/agent"
CDP_PORT=9222
WORKER_LINK="https://cursor.com/agents#workerId=da9cb8b9-692a-47c6-8797-ce747f44a3a3"

html_esc() {
  local s="${1:-}"
  s="${s//&/&amp;}"
  s="${s//</&lt;}"
  s="${s//>/&gt;}"
  s="${s//\"/&quot;}"
  printf '%s' "$s"
}

# ── 检查项 ──

if command -v agent >/dev/null 2>&1; then
  AGENT_EXISTS="yes"
  AGENT_PATH="$(command -v agent)"
else
  AGENT_EXISTS="no"
  AGENT_PATH=""
fi

AGENT_VERSION=""
if [[ "$AGENT_EXISTS" == "yes" ]]; then
  AGENT_VERSION="$(agent --version 2>&1 | head -1 || true)"
fi

LOGIN_STATE="unknown"
if [[ "$AGENT_EXISTS" == "yes" ]]; then
  STATUS_RAW="$(agent status 2>&1 || true)"
  if [[ "$STATUS_RAW" == *"Not logged in"* ]]; then
    LOGIN_STATE="not_logged_in"
  elif [[ "$STATUS_RAW" == *"Logged in"* ]]; then
    LOGIN_STATE="logged_in"
  fi
fi

if [[ -f "$PLIST" ]]; then
  PLIST_EXISTS="yes"
else
  PLIST_EXISTS="no"
fi

LAUNCHD_LOADED="no"
LAUNCHD_STATE=""
LAUNCH_PID=""
if launchctl print "gui/$(id -u)/${LABEL}" >/dev/null 2>&1; then
  LAUNCHD_LOADED="yes"
  LAUNCHD_STATE="$(launchctl print "gui/$(id -u)/${LABEL}" 2>/dev/null | rg "state =" | head -1 | sed 's/.*state = //' || true)"
  LAUNCH_PID="$(launchctl print "gui/$(id -u)/${LABEL}" 2>/dev/null | rg "^\s+pid = " | head -1 | sed 's/.*= //' || true)"
fi

WORKER_RUNNING="no"
WORKER_DETAIL=""
if [[ -n "${LAUNCH_PID:-}" ]] && ps -p "$LAUNCH_PID" -o command= 2>/dev/null | rg -q "worker start"; then
  WORKER_RUNNING="yes"
  WORKER_DETAIL="launchd pid ${LAUNCH_PID}"
elif pgrep -fl "[.]local/bin/agent.*worker start" >/dev/null 2>&1; then
  WORKER_RUNNING="yes"
  WORKER_DETAIL="$(pgrep -fl "[.]local/bin/agent.*worker start" | head -1)"
fi

CDP_LISTENING="no"
CDP_DETAIL=""
if command -v lsof >/dev/null 2>&1; then
  CDP_LINE="$(lsof -nP -iTCP:${CDP_PORT} -sTCP:LISTEN 2>/dev/null | head -1 || true)"
  if [[ -n "$CDP_LINE" ]]; then
    CDP_LISTENING="yes"
    CDP_DETAIL="$(echo "$CDP_LINE" | awk '{print $1" pid="$2}')"
  fi
elif nc -z 127.0.0.1 "$CDP_PORT" 2>/dev/null; then
  CDP_LISTENING="yes"
  CDP_DETAIL="127.0.0.1:${CDP_PORT} 可连接"
fi

LOG_TAIL=""
ERR_TAIL=""
if [[ -f "$LOG" ]]; then
  LOG_TAIL="$(tail -n 6 "$LOG" 2>/dev/null | sed 's/[A-Za-z0-9._%+-]\+@[A-Za-z0-9.-]\+\.[A-Za-z]\{2,\}/[email-redacted]/g' || true)"
fi
if [[ -f "$ERR" ]]; then
  ERR_TAIL="$(tail -n 4 "$ERR" 2>/dev/null | sed 's/[A-Za-z0-9._%+-]\+@[A-Za-z0-9.-]\+\.[A-Za-z]\{2,\}/[email-redacted]/g' || true)"
fi

NOW="$(date '+%Y-%m-%d %H:%M:%S')"
HOSTNAME_SHORT="$(hostname -s 2>/dev/null || hostname)"

badge() {
  case "$1" in
    ok) printf '<span class="badge ok">正常</span>' ;;
    warn) printf '<span class="badge warn">注意</span>' ;;
    fail) printf '<span class="badge fail">异常</span>' ;;
    *) printf '<span class="badge na">—</span>' ;;
  esac
}

AGENT_EXISTS_BADGE="$(badge ok)"
[[ "$AGENT_EXISTS" == "no" ]] && AGENT_EXISTS_BADGE="$(badge fail)"

VERSION_BADGE="$(badge ok)"
[[ -z "$AGENT_VERSION" ]] && VERSION_BADGE="$(badge fail)"

LOGIN_BADGE="$(badge ok)"
[[ "$LOGIN_STATE" == "not_logged_in" ]] && LOGIN_BADGE="$(badge fail)"
[[ "$LOGIN_STATE" == "unknown" && "$AGENT_EXISTS" == "yes" ]] && LOGIN_BADGE="$(badge warn)"

PLIST_BADGE="$(badge ok)"
[[ "$PLIST_EXISTS" == "no" ]] && PLIST_BADGE="$(badge warn)"

WORKER_BADGE="$(badge ok)"
[[ "$WORKER_RUNNING" == "no" ]] && WORKER_BADGE="$(badge fail)"

CDP_BADGE="$(badge ok)"
[[ "$CDP_LISTENING" == "no" ]] && CDP_BADGE="$(badge warn)"

LOGIN_TEXT="未检测"
case "$LOGIN_STATE" in
  logged_in) LOGIN_TEXT="已登录（账号已脱敏，本报告不展示）" ;;
  not_logged_in) LOGIN_TEXT="未登录" ;;
  unknown) LOGIN_TEXT="无法判断" ;;
esac

mkdir -p "$STAGING"

cat > "$OUT_HTML" <<EOF
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Cursor Worker 健康巡检 · ${DATE_TAG}</title>
  <style>
    :root { --bg:#0f1419; --card:#1a2332; --text:#e7ecf3; --muted:#9aa7b8; --accent:#3b82f6; --ok:#22c55e; --warn:#f59e0b; --fail:#ef4444; --line:#2a3548; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif; background:var(--bg); color:var(--text); line-height:1.55; }
    .wrap { max-width:760px; margin:0 auto; padding:20px 16px 48px; }
    h1 { font-size:1.35rem; margin:0 0 6px; }
    .sub { color:var(--muted); font-size:13px; margin-bottom:18px; }
    .card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px; margin-bottom:14px; }
    h2 { font-size:1rem; margin:0 0 12px; }
    table { width:100%; border-collapse:collapse; font-size:13px; }
    th, td { padding:10px 8px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }
    th { color:var(--muted); font-weight:500; width:38%; }
    tr:last-child td, tr:last-child th { border-bottom:0; }
    .badge { display:inline-block; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:600; }
    .badge.ok { background:rgba(34,197,94,.15); color:var(--ok); }
    .badge.warn { background:rgba(245,158,11,.15); color:var(--warn); }
    .badge.fail { background:rgba(239,68,68,.15); color:var(--fail); }
    .badge.na { background:#243044; color:var(--muted); }
    .mono { font-family:ui-monospace,Menlo,monospace; font-size:12px; word-break:break-all; }
    .fix { margin-top:10px; }
    .fix h3 { font-size:13px; margin:14px 0 6px; color:#93c5fd; }
    .cmd { background:#0b1020; border:1px solid var(--line); border-radius:8px; padding:10px 12px; margin:6px 0; font:12px/1.5 ui-monospace,Menlo,monospace; white-space:pre-wrap; }
    .tip { font-size:12px; color:var(--muted); margin-top:4px; }
    .link { color:#93c5fd; word-break:break-all; font-size:13px; }
    pre.log { background:#0b1020; border:1px solid var(--line); border-radius:8px; padding:10px; font:11px/1.45 ui-monospace,Menlo,monospace; overflow:auto; max-height:120px; margin:0; white-space:pre-wrap; }
    .summary { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:10px; margin-bottom:14px; }
    .pill { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; text-align:center; }
    .pill strong { display:block; font-size:1.1rem; margin-top:4px; }
    .pill span { font-size:11px; color:var(--muted); }
  </style>
</head>
<body>
<div class="wrap">
  <h1>Cursor Worker 健康巡检</h1>
  <p class="sub">主机 ${HOSTNAME_SHORT} · 生成于 ${NOW} · 只读巡检，不含 token / 账号明细</p>

  <div class="summary">
    <div class="pill"><span>agent CLI</span><strong>${AGENT_EXISTS}</strong></div>
    <div class="pill"><span>Worker 进程</span><strong>${WORKER_RUNNING}</strong></div>
    <div class="pill"><span>launchd 自启</span><strong>${PLIST_EXISTS}</strong></div>
    <div class="pill"><span>CDP ${CDP_PORT}</span><strong>${CDP_LISTENING}</strong></div>
  </div>

  <div class="card">
    <h2>检查项</h2>
    <table>
      <tr><th>agent 是否存在</th><td>${AGENT_EXISTS_BADGE} <span class="mono">$(html_esc "$AGENT_PATH")</span></td></tr>
      <tr><th>agent --version</th><td>${VERSION_BADGE} <span class="mono">$(html_esc "$AGENT_VERSION")</span></td></tr>
      <tr><th>登录状态</th><td>${LOGIN_BADGE} $(html_esc "$LOGIN_TEXT")</td></tr>
      <tr><th>launchd plist</th><td>${PLIST_BADGE} <span class="mono">$(html_esc "$PLIST")</span>${LAUNCHD_LOADED:+ · state=$(html_esc "$LAUNCHD_STATE")}</td></tr>
      <tr><th>Worker 进程</th><td>${WORKER_BADGE} <span class="mono">$(html_esc "$WORKER_DETAIL")</span></td></tr>
      <tr><th>CDP 端口 ${CDP_PORT}</th><td>${CDP_BADGE} <span class="mono">$(html_esc "${CDP_DETAIL:-未监听}")</span></td></tr>
    </table>
    <p class="tip">CDP 9222 供 CursorRemote 扩展；官方 My Machines Worker 不依赖此端口，未监听时仅影响扩展通道。</p>
  </div>

  <div class="card">
    <h2>最近日志（脱敏）</h2>
    <p class="tip">stdout · ${LOG}</p>
    <pre class="log">$(html_esc "${LOG_TAIL:-（无）}")</pre>
    <p class="tip" style="margin-top:10px;">stderr · ${ERR}</p>
    <pre class="log">$(html_esc "${ERR_TAIL:-（无）}")</pre>
  </div>

  <div class="card">
    <h2>手机入口</h2>
    <p class="link">${WORKER_LINK}</p>
    <p class="tip">Safari 收藏；选 MacBook-MacBook-Pro。iOS App 里 ☁️ Cloud 无法 SSH 修生产。</p>
    <p class="tip">手机 Prompt 模板：<span class="mono">暂存/日报紧急修复_手机Prompt模板_20260630.html</span></p>
  </div>

  <div class="card fix">
    <h2>常用修复命令</h2>

    <h3>① 查看终端状态（不改动）</h3>
    <div class="cmd">bash ${SCRIPT_DIR}/cursor_worker_status.sh</div>

    <h3>② 重新生成本报告</h3>
    <div class="cmd">bash ${SCRIPT_DIR}/cursor_worker_health_report.sh
open ${OUT_HTML}</div>

    <h3>③ 手动启动 Worker（需已登录一次）</h3>
    <div class="cmd">bash ${SCRIPT_DIR}/start_cursor_remote_worker.sh</div>
    <p class="tip">若提示未登录，在 Mac 终端执行 <code>agent login</code>（本脚本不会自动登录）。</p>

    <h3>④ 安装 / 重装开机自启</h3>
    <div class="cmd">bash ${SCRIPT_DIR}/install_cursor_worker_launchagent.sh</div>

    <h3>⑤ 卸载开机自启</h3>
    <div class="cmd">bash ${SCRIPT_DIR}/uninstall_cursor_worker_launchagent.sh</div>

    <h3>⑥ CursorRemote 需要 CDP 9222</h3>
    <div class="cmd"># 先 Cmd+Q 完全退出 Cursor，再：
bash ${SCRIPT_DIR}/launch_cursor_with_cdp.sh
# 验证：浏览器打开 http://127.0.0.1:9222/json</div>

    <h3>⑦ 日报生产只读检查（修 bug 前先跑）</h3>
    <div class="cmd">ssh root@81.70.174.77 'systemctl status daily-report --no-pager -l | sed -n "1,20p"'
ssh root@81.70.174.77 'curl -sS http://127.0.0.1:8898/health'</div>
  </div>

  <p class="tip">报告路径：${OUT_HTML}</p>
</div>
</body>
</html>
EOF

echo "✓ 已生成：$OUT_HTML"
open "$OUT_HTML" 2>/dev/null || true
