#!/usr/bin/env bash
set -euo pipefail

# 兼容旧入口：离线队列 + agent_memory 镜像统一走 Lexar 真源脚本
exec "/Volumes/Lexar2T/AI协作/脚本/sync_ai_memory_mirror.sh" "$@"
