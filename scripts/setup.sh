#!/usr/bin/env bash
# 项目初始化入口。复制模板后，在本文件补充实际技术栈的安装命令。
set -euo pipefail

echo "==> 初始化项目环境"

# --- 可选：Python 项目 ---
# uv venv
# uv sync

# --- 可选：Node/TS 项目 ---
# pnpm install

# --- 通用：复制环境变量模板 ---
if [ -f .env.example ] && [ ! -f .env ]; then
  cp .env.example .env
  echo "已生成 .env，请填入真实配置"
fi

echo "==> 初始化完成"
echo "==> 请确认 scripts/setup.sh 已配置当前技术栈的依赖安装命令"
