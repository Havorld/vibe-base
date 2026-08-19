#!/usr/bin/env bash
# 项目初始化脚本骨架。复制模板后，根据实际技术栈改写下面的内容。
set -euo pipefail

echo "==> 初始化项目环境"

# --- 示例：Python 项目 ---
# uv venv
# uv sync

# --- 示例：Node/TS 项目 ---
# pnpm install

# --- 通用：复制环境变量模板 ---
if [ -f .env.example ] && [ ! -f .env ]; then
  cp .env.example .env
  echo "已生成 .env，请填入真实配置"
fi

echo "==> 初始化完成"
echo "==> 下一步：填写 AGENTS.md 项目背景 + project/PROJECT_SPEC.md，从 rules/ 引入语言片段"
