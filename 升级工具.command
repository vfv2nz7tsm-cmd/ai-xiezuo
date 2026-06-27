#!/bin/bash
echo "升级 Claude Code..."
npm install -g @anthropic-ai/claude-code@latest

echo "升级 Codex..."
npm install -g @openai/codex@latest

echo "✅ 全部升级完成"


read -p "按回车键关闭..."
