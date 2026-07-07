#!/bin/zsh
# CC Switch 从 Dock 启动时 PATH 过窄，npm 升级会误报 registry unreachable。
# 用本脚本启动可带上 node/npm 路径。
export PATH="/Users/sardguo/.local/bin:/Users/sardguo/.npm-global/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
open -a "CC Switch"
