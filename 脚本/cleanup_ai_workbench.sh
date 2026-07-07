#!/usr/bin/env bash
# AI 工作台随手打扫 — 按 AGENTS.md §5.4，只删可再生缓存/重复中间产物
set -euo pipefail

WORKSPACE="$(cd "$(dirname "$0")/.." && pwd)"
DRY_RUN=0
STRIP_NODE=0

usage() {
  cat <<'EOF'
用法: bash 脚本/cleanup_ai_workbench.sh [选项]

选项:
  --dry-run        只打印将删除项，不真删
  --node-modules   同时删除 暂存/**/node_modules（需 npm install 恢复）
  -h, --help       帮助

默认可删: __pycache__/*.pyc、.DS_Store、cursor-worker*.log、
          暂存内重复的 *_fix 巡检目录（保留带修复摘要的主目录）
保留: HTML/CSV 成品、归档、可复用脚本、Obsidian、package-lock.json
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --node-modules) STRIP_NODE=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $1" >&2; usage; exit 1 ;;
  esac
done

removed=0
bytes=0

rm_path() {
  local p="$1"
  [[ -e "$p" ]] || return 0
  local sz
  sz=$(du -sk "$p" 2>/dev/null | awk '{print $1}')
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] 删除: $p (${sz}K)"
  else
    rm -rf "$p"
    echo "已删: $p (${sz}K)"
  fi
  removed=$((removed + 1))
  bytes=$((bytes + sz))
}

echo "=== AI 工作台打扫 · $WORKSPACE ==="
echo "模式: $([[ $DRY_RUN -eq 1 ]] && echo dry-run || echo 执行)"

# Python 缓存
while IFS= read -r d; do
  rm_path "$d"
done < <(find "$WORKSPACE/脚本" "$WORKSPACE/暂存/归档" -type d -name __pycache__ 2>/dev/null || true)

while IFS= read -r f; do
  rm_path "$f"
done < <(find "$WORKSPACE/脚本" "$WORKSPACE/暂存" -name '*.pyc' 2>/dev/null || true)

# macOS 垃圾
while IFS= read -r f; do
  rm_path "$f"
done < <(find "$WORKSPACE" -name .DS_Store -not -path '*/.git/*' 2>/dev/null || true)

# Worker 运行时日志（launchd 会再写）
for f in "$WORKSPACE/暂存/cursor-worker.log" "$WORKSPACE/暂存/cursor-worker.err.log"; do
  if [[ -f "$f" ]]; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[dry-run] 清空: $f"
    else
      : >"$f"
      echo "已清空: $f"
    fi
    removed=$((removed + 1))
  fi
done

# 断链巡检重复目录（保留含修复摘要的主目录）
if [[ -d "$WORKSPACE/暂存/AI工作台巡检_20260701_fix" ]] && [[ -d "$WORKSPACE/暂存/AI工作台巡检_20260701" ]]; then
  rm_path "$WORKSPACE/暂存/AI工作台巡检_20260701_fix"
fi

# 可选：暂存内 node_modules
if [[ "$STRIP_NODE" -eq 1 ]]; then
  while IFS= read -r d; do
    rm_path "$d"
  done < <(find "$WORKSPACE/暂存" -type d -name node_modules 2>/dev/null || true)
fi

echo ""
echo "处理项: $removed  约释放: $((bytes / 1024))MB（node_modules 未计入除非加 --node-modules）"
du -sh "$WORKSPACE" 2>/dev/null | awk '{print "工作区当前: "$1}'
echo "完成。干完活可定期跑: bash 脚本/cleanup_ai_workbench.sh --node-modules"
