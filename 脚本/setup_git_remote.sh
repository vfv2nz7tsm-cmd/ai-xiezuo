#!/usr/bin/env bash
# 创建云端 Git 仓库并推送 main（GitHub 或 Gitee）
# 用法：
#   GITHUB_TOKEN=ghp_xxx ./脚本/setup_git_remote.sh github
#   GITEE_TOKEN=xxx     ./脚本/setup_git_remote.sh gitee
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REPO_NAME="ai-xiezuo"
cd "$ROOT"

provider="${1:-github}"

push_local_backup() {
  local bare="/Volumes/Lexar2T/.git-repos/${REPO_NAME}.git"
  mkdir -p "$(dirname "$bare")"
  if [[ ! -d "$bare" ]]; then
    git init --bare "$bare"
  fi
  git remote set-url backup "file://${bare}"
  git push backup main
  echo "✓ 本地备份已推送: file://${bare}"
}

setup_github() {
  if [[ -z "${GITHUB_TOKEN:-}" ]]; then
    if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
      gh repo create "sardguo/${REPO_NAME}" --private --source=. --remote=origin --push
      return
    fi
    echo "请设置 GITHUB_TOKEN 或先运行: gh auth login -h github.com -p https -w -s repo" >&2
    exit 1
  fi
  echo "$GITHUB_TOKEN" | gh auth login --with-token
  gh repo create "sardguo/${REPO_NAME}" --private --source=. --remote=origin --push
}

setup_gitee() {
  if [[ -z "${GITEE_TOKEN:-}" ]]; then
    echo "请设置 GITEE_TOKEN（Gitee → 设置 → 私人令牌，scope: projects）" >&2
    exit 1
  fi
  curl -sS -X POST "https://gitee.com/api/v5/user/repos" \
    -d "access_token=${GITEE_TOKEN}" \
    -d "name=${REPO_NAME}" \
    -d "private=true" \
    -d "description=Lexar2T AI 协作工作区" | grep -q '"full_name"' || {
      echo "Gitee 建库失败，可能仓库已存在或 token 无效" >&2
      exit 1
    }
  git remote set-url origin "https://oauth2:${GITEE_TOKEN}@gitee.com/sardguo/${REPO_NAME}.git"
  git push -u origin main
}

push_local_backup

case "$provider" in
  github) setup_github ;;
  gitee)  setup_gitee ;;
  *) echo "用法: $0 {github|gitee}" >&2; exit 1 ;;
esac

echo "✓ 云端推送完成: origin -> $(git remote get-url origin)"
