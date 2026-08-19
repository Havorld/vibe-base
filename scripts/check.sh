#!/usr/bin/env bash
# 质量检查入口：lint + 测试。复制模板后按实际技术栈改写命令。
# AI 助手在"改完自证"环节应优先运行本脚本。
set -euo pipefail

echo "==> 运行质量检查"

# --- 示例：Python 项目 ---
# ruff check .
# ruff format --check .
# pytest -q

# --- 示例：Node/TS 项目 ---
# pnpm lint
# pnpm test

echo "==> 检查通过"
