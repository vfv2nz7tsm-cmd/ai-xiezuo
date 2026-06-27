#!/usr/bin/env bash
set -euo pipefail

# Lexar2T ↔ 桌面 AI 工作台 · agent_memory 镜像同步
# 真源：~/Desktop/AI工作台/agent_memory/（2026-06-27 起）
# 备份：/Volumes/Lexar2T/AI协作/agent_memory/

LEXAR_ROOT="${LEXAR_ROOT:-/Volumes/Lexar2T/AI协作}"
DESKTOP_ROOT="${DESKTOP_ROOT:-$HOME/Desktop/AI工作台}"
LEXAR_AGENT="$LEXAR_ROOT/agent_memory"
DESKTOP_AGENT="$DESKTOP_ROOT/agent_memory"
DESKTOP_CTX="$DESKTOP_ROOT/02-AI上下文包"
DESKTOP_SNAP="$DESKTOP_CTX/_离线快照"
QUEUE="$DESKTOP_AGENT/lexar_offline_queue"
STAMP="$(date '+%Y%m%d_%H%M%S')"
MANIFEST="$QUEUE/manifests/synced_$STAMP.txt"

CODEX_LOG="$LEXAR_ROOT/记忆备份/codex-memory-2026-05-23/work_log.md"
OB_DEST="$LEXAR_ROOT/Obsidian知识库/AI协作/工作日志与提示词/离线同步待整理"
DELIVERABLE_DEST="$LEXAR_ROOT/暂存/离线同步待归位/$STAMP"
MEMORY_BACKUP_DEST="$LEXAR_ROOT/记忆备份/desktop-ai-workspace-offline-sync/$STAMP"
LEXAR_CONTEXT_DEST="$LEXAR_ROOT/Codex能力建设/桌面AI工作台上下文快照"
CLAUDE_DESKTOP_MEMORY="$HOME/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md"

MEMORY_NAMES=(context progress bugs)
CONTEXT_MAP=(
  "context:agent_memory_context.md"
  "progress:agent_memory_progress.md"
  "bugs:agent_memory_bugs.md"
)

die() {
  echo "错误：$*" >&2
  exit 1
}

require_lexar() {
  [[ -d "$LEXAR_ROOT" ]] || die "Lexar2T 未挂载：$LEXAR_ROOT"
}

file_mtime() {
  stat -f '%m' "$1" 2>/dev/null || echo 0
}

file_md5() {
  md5 -q "$1" 2>/dev/null || echo missing
}

reconcile_agent_memory() {
  local name src dest lexar_file desktop_file lexar_md5 desktop_md5 lexar_mtime desktop_mtime
  for name in "${MEMORY_NAMES[@]}"; do
    lexar_file="$LEXAR_AGENT/$name.md"
    desktop_file="$DESKTOP_AGENT/$name.md"
    [[ -f "$lexar_file" || -f "$desktop_file" ]] || continue

    if [[ -f "$lexar_file" && ! -f "$desktop_file" ]]; then
      mkdir -p "$DESKTOP_AGENT"
      rsync -a "$lexar_file" "$desktop_file"
      echo "reconcile: lexar -> desktop ($name.md, desktop 缺失)"
      continue
    fi
    if [[ ! -f "$lexar_file" && -f "$desktop_file" ]]; then
      mkdir -p "$LEXAR_AGENT"
      rsync -a "$desktop_file" "$lexar_file"
      echo "reconcile: desktop -> lexar ($name.md, lexar 缺失)"
      continue
    fi

    lexar_md5="$(file_md5 "$lexar_file")"
    desktop_md5="$(file_md5 "$desktop_file")"
    if [[ "$lexar_md5" == "$desktop_md5" ]]; then
      echo "reconcile: unchanged ($name.md)"
      continue
    fi

    lexar_mtime="$(file_mtime "$lexar_file")"
    desktop_mtime="$(file_mtime "$desktop_file")"
    if [[ "$desktop_mtime" -gt "$lexar_mtime" ]]; then
      rsync -a "$desktop_file" "$lexar_file"
      echo "reconcile: desktop -> lexar ($name.md, desktop 较新)"
    else
      rsync -a "$lexar_file" "$desktop_file"
      echo "reconcile: lexar -> desktop ($name.md, lexar 较新或同刻)"
    fi
  done
}

mirror_lexar_to_desktop() {
  local pair name ctx_name lexar_file
  mkdir -p "$DESKTOP_AGENT" "$DESKTOP_CTX" "$DESKTOP_SNAP" "$DESKTOP_AGENT/archive"

  for name in "${MEMORY_NAMES[@]}"; do
    lexar_file="$LEXAR_AGENT/$name.md"
    [[ -f "$lexar_file" ]] || continue
    rsync -a "$lexar_file" "$DESKTOP_AGENT/$name.md"
  done

  if [[ -d "$LEXAR_AGENT/archive" ]]; then
    rsync -a "$LEXAR_AGENT/archive/" "$DESKTOP_AGENT/archive/"
  fi

  for pair in "${CONTEXT_MAP[@]}"; do
    name="${pair%%:*}"
    ctx_name="${pair##*:}"
    lexar_file="$LEXAR_AGENT/$name.md"
    [[ -f "$lexar_file" ]] || continue
    rsync -a "$lexar_file" "$DESKTOP_CTX/$ctx_name"
    rsync -a "$lexar_file" "$DESKTOP_SNAP/$ctx_name"
  done

  for src in \
    "$LEXAR_ROOT/AGENTS.md" \
    "$LEXAR_ROOT/USER.md" \
    "$LEXAR_ROOT/Codex能力建设/cursor-business-context.md"; do
    [[ -f "$src" ]] || continue
    base="$(basename "$src")"
    rsync -a "$src" "$DESKTOP_CTX/$base"
    rsync -a "$src" "$DESKTOP_SNAP/$base"
    rsync -a "$src" "$LEXAR_CONTEXT_DEST/$base"
  done

  if [[ -f "$DESKTOP_CTX/claude_project_MEMORY.md" ]]; then
    rsync -a "$DESKTOP_CTX/claude_project_MEMORY.md" "$LEXAR_CONTEXT_DEST/claude_project_MEMORY.md"
  fi

  for extra in \
    "$DESKTOP_ROOT/00-每日入口/AI记忆连续性自检.md" \
    "$DESKTOP_ROOT/99-同步说明/README.md"; do
    [[ -f "$extra" ]] || continue
    rsync -a "$extra" "$LEXAR_CONTEXT_DEST/$(basename "$extra")"
  done
}

verify_mirror() {
  local name lexar_file desktop_file ctx_file
  local failed=0
  for name in "${MEMORY_NAMES[@]}"; do
    lexar_file="$LEXAR_AGENT/$name.md"
    desktop_file="$DESKTOP_AGENT/$name.md"
    [[ -f "$lexar_file" && -f "$desktop_file" ]] || continue
    if [[ "$(file_md5 "$lexar_file")" != "$(file_md5 "$desktop_file")" ]]; then
      echo "校验失败：$name.md Lexar 与桌面 agent_memory 不一致" >&2
      failed=1
    fi
  done
  for pair in "${CONTEXT_MAP[@]}"; do
    name="${pair%%:*}"
    ctx_name="${pair##*:}"
    lexar_file="$LEXAR_AGENT/$name.md"
    ctx_file="$DESKTOP_CTX/$ctx_name"
    [[ -f "$lexar_file" && -f "$ctx_file" ]] || continue
    if [[ "$(file_md5 "$lexar_file")" != "$(file_md5 "$ctx_file")" ]]; then
      echo "校验失败：$ctx_name 与 Lexar $name.md 不一致" >&2
      failed=1
    fi
  done
  [[ "$failed" -eq 0 ]] || die "镜像校验未通过，请检查 reconcile 逻辑"
}

process_offline_queue() {
  [[ -d "$QUEUE" ]] || return 0
  mkdir -p "$QUEUE"/{work_logs,obsidian_notes,deliverables,memory_snapshots,manifests}
  mkdir -p "$(dirname "$CODEX_LOG")" "$OB_DEST" "$DELIVERABLE_DEST" "$MEMORY_BACKUP_DEST" "$LEXAR_CONTEXT_DEST"

  : > "$MANIFEST"
  {
    echo "# Lexar2T 离线队列同步记录"
    echo ""
    echo "- 时间：$(date '+%Y-%m-%d %H:%M:%S %z')"
    echo "- 工作区：$DESKTOP_ROOT"
    echo "- 外置硬盘：$LEXAR_ROOT"
    echo "- 模式：agent_memory 镜像（非追加合并）"
    echo ""
  } >> "$MANIFEST"

  local memory_count=0 log_count=0 note_count=0 deliverable_count=0
  for file in "$LEXAR_AGENT/context.md" "$LEXAR_AGENT/progress.md" "$LEXAR_AGENT/bugs.md" "$DESKTOP_CTX/claude_project_MEMORY.md"; do
    [[ -s "$file" ]] || continue
    rsync -a "$file" "$MEMORY_BACKUP_DEST/$(basename "$file")"
    echo "memory_backup -> $MEMORY_BACKUP_DEST/$(basename "$file") : $file" >> "$MANIFEST"
    memory_count=$((memory_count + 1))
  done

  echo "" >> "$MANIFEST"
  echo "## 离线工作日志" >> "$MANIFEST"
  local synced_archive="$QUEUE/work_logs/_synced/$STAMP"
  while IFS= read -r file; do
    [[ -s "$file" ]] || continue
    [[ "$file" == *"/work_logs/_synced/"* ]] && continue
    if grep -qF "<!-- offline-sync: $(basename "$file")" "$CODEX_LOG" 2>/dev/null; then
      mkdir -p "$synced_archive"
      rsync -a "$file" "$synced_archive/$(basename "$file")"
      rm -f "$file"
      echo "work_log_skip_duplicate -> archived $(basename "$file")" >> "$MANIFEST"
      continue
    fi
    {
      echo ""
      echo "<!-- offline-sync: $(basename "$file") @ $STAMP -->"
      cat "$file"
      echo ""
    } >> "$CODEX_LOG"
    mkdir -p "$synced_archive"
    rsync -a "$file" "$synced_archive/$(basename "$file")"
    rm -f "$file"
    echo "work_log -> $CODEX_LOG : $file (archived -> $synced_archive)" >> "$MANIFEST"
    log_count=$((log_count + 1))
  done < <(find "$QUEUE/work_logs" -maxdepth 1 -type f \( -name '*.md' -o -name '*.txt' \) -print 2>/dev/null | sort)

  echo "" >> "$MANIFEST"
  echo "## Obsidian 摘要" >> "$MANIFEST"
  while IFS= read -r file; do
    rel="${file#"$QUEUE/obsidian_notes/"}"
    mkdir -p "$OB_DEST/$(dirname "$rel")"
    rsync -a "$file" "$OB_DEST/$rel"
    echo "obsidian_note -> $OB_DEST/$rel : $file" >> "$MANIFEST"
    note_count=$((note_count + 1))
  done < <(find "$QUEUE/obsidian_notes" -type f -print 2>/dev/null | sort)

  echo "" >> "$MANIFEST"
  echo "## 交付物" >> "$MANIFEST"
  if find "$QUEUE/deliverables" -mindepth 1 -print -quit 2>/dev/null | grep -q .; then
    rsync -a "$QUEUE/deliverables"/ "$DELIVERABLE_DEST"/
    while IFS= read -r file; do
      rel="${file#"$QUEUE/deliverables/"}"
      echo "deliverable -> $DELIVERABLE_DEST/$rel : $file" >> "$MANIFEST"
    done < <(find "$QUEUE/deliverables" -type f -print 2>/dev/null | sort)
    deliverable_count="$(find "$QUEUE/deliverables" -type f 2>/dev/null | wc -l | tr -d ' ')"
  fi

  {
    echo ""
    echo "- 日志文件数：$log_count"
    echo "- 本机记忆备份数：$memory_count"
    echo "- Obsidian 摘要数：$note_count"
    echo "- 交付物文件数：$deliverable_count"
  } >> "$MANIFEST"
}

refresh_claude_project_memory() {
  local src="$DESKTOP_CTX/claude_project_MEMORY.md"
  [[ -f "$src" ]] || return 0
  mkdir -p "$(dirname "$CLAUDE_DESKTOP_MEMORY")"
  rsync -a "$src" "$CLAUDE_DESKTOP_MEMORY"
  echo "claude_project_memory -> $CLAUDE_DESKTOP_MEMORY"
}

main() {
  require_lexar
  [[ -d "$DESKTOP_ROOT" ]] || die "桌面 AI 工作台不存在：$DESKTOP_ROOT"

  process_offline_queue
  reconcile_agent_memory
  mirror_lexar_to_desktop
  verify_mirror
  refresh_claude_project_memory

  echo "记忆镜像同步完成。"
  echo "桌面真源：$DESKTOP_AGENT"
  echo "Lexar 备份：$LEXAR_AGENT"
  echo "上下文包：$DESKTOP_CTX"
  [[ -f "$MANIFEST" ]] && echo "同步记录：$MANIFEST"
}

main "$@"
