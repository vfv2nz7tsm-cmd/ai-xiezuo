#!/usr/bin/env bash
set -euo pipefail

# 兼容旧入口：离线队列 + agent_memory 镜像（真源在桌面 AI工作台）
exec "$HOME/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh" "$@"
