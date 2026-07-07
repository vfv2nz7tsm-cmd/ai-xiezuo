#!/usr/bin/env bash
# 三工具记忆同步：镜像 AGENTS、生成 work_log 索引、检查新鲜度
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AM="$ROOT/agent_memory"
CTX="$ROOT/02-AI上下文包"
TODAY="$(date +%Y-%m-%d)"
NOW="$(date '+%Y-%m-%d %H:%M:%S')"

CODEX_LOG="$ROOT/记忆备份/codex-memory-2026-05-23/work_log.md"
CLAUDE_LOG="$ROOT/记忆备份/claude-memory-2026-05-23/work_log.md"
CURSOR_LOG="$ROOT/记忆备份/cursor-memory-2026-07-03/work_log.md"

last_heading() {
  local f="$1"
  [[ -f "$f" ]] || { echo "（无文件）"; return; }
  rg '^## [0-9]{4}-' "$f" 2>/dev/null | tail -1 | sed 's/^## //' || echo "（无条目）"
}

file_age_days() {
  local f="$1"
  [[ -f "$f" ]] || { echo "999"; return; }
  local mod
  mod="$(stat -f %m "$f" 2>/dev/null || stat -c %Y "$f")"
  echo $(( ($(date +%s) - mod) / 86400 ))
}

git_dirty() {
  (cd "$ROOT" && git status --short 2>/dev/null | wc -l | tr -d ' ')
}

# 1. 镜像 AGENTS → 上下文包（防 02 副本过期）
cp "$ROOT/AGENTS.md" "$CTX/AGENTS.md"

# 2. 生成 work_log_index.md
{
  echo "# work_log 索引（自动生成）"
  echo ""
  echo "生成时间：$NOW"
  echo ""
  echo "> 由 \`bash 脚本/sync_agent_context.sh\` 生成。详文仍在各 tool 自己的 work_log。"
  echo ""
  echo "| 工具 | 路径 | 最后一条 |"
  echo "|------|------|----------|"
  echo "| Codex | \`记忆备份/codex-memory-2026-05-23/work_log.md\` | $(last_heading "$CODEX_LOG") |"
  echo "| Claude | \`记忆备份/claude-memory-2026-05-23/work_log.md\` | $(last_heading "$CLAUDE_LOG") |"
  echo "| Cursor | \`记忆备份/cursor-memory-2026-07-03/work_log.md\` | $(last_heading "$CURSOR_LOG") |"
  echo ""
  echo "## 生产审计链"
  echo ""
  echo "末条部署见 \`agent_memory/production_deployments.md\`（人工 append，脚本不解析）。"
  echo ""
  echo "## 新鲜度检查"
  echo ""
  echo "| 文件 | 距今（天） | 阈值 | 状态 |"
  echo "|------|------------|------|------|"
  for pair in "agent_memory/progress.md:3" "agent_memory/SYNC.md:7" "agent_memory/context.md:14" "02-AI上下文包/cursor-business-context.md:14"; do
    rel="${pair%%:*}"
    max="${pair##*:}"
    f="$ROOT/$rel"
    age="$(file_age_days "$f")"
    st="OK"
  if (( age > max )); then st="**过期**"; fi
    echo "| \`$rel\` | $age | ≤$max | $st |"
  done
  dirty="$(git_dirty)"
  gst="OK"
  if (( dirty > 50 )); then gst="**需整理 commit**"; fi
  echo "| git 未提交项 | $dirty | ≤50 | $gst |"
} > "$AM/work_log_index.md"

# 3. 刷新 SYNC.md 内「更新时间」行（若存在标记）
if [[ -f "$AM/SYNC.md" ]]; then
  if rg -q '^更新时间：' "$AM/SYNC.md"; then
    sed -i '' "s/^更新时间：.*/更新时间：**$TODAY**（由 \`bash 脚本\/sync_agent_context.sh\` 刷新新鲜度表）/" "$AM/SYNC.md" 2>/dev/null \
      || sed -i "s/^更新时间：.*/更新时间：**$TODAY**（由 \`bash 脚本\/sync_agent_context.sh\` 刷新新鲜度表）/" "$AM/SYNC.md"
  fi
fi

echo "✓ sync_agent_context 完成"
echo "  - 镜像: 02-AI上下文包/AGENTS.md"
echo "  - 索引: agent_memory/work_log_index.md"
echo "  - git 未提交: $(git_dirty) 项"
echo "  - 开任务请先读: agent_memory/SYNC.md"
