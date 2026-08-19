#!/usr/bin/env bash
# 质量检查入口。复制模板后必须按实际技术栈改写检查命令。
# AI 助手在“改完自证”环节应优先运行本脚本。
set -euo pipefail

required_files=(AGENTS.md project/PROJECT_SPEC.md project/TASKS.md)

for file_path in "${required_files[@]}"; do
  if [ ! -f "$file_path" ]; then
    echo "缺少模板必需文件：$file_path" >&2
    exit 1
  fi
done

if [ -f package.json ] || [ -f pyproject.toml ] || [ -f pom.xml ] || [ -f build.gradle ] || [ -f build.gradle.kts ]; then
  echo "检测到业务技术栈，但 scripts/check.sh 仍是模板。" >&2
  echo "请替换为当前项目的 lint、类型检查和测试命令后重试。" >&2
  exit 2
fi

# 模板自身只校验基础文件存在。业务项目请替换本段。
# --- Python 示例 ---
# ruff check .
# ruff format --check .
# pytest -q

# --- Node/TS 示例 ---
# pnpm lint
# pnpm test

echo "==> 模板结构检查通过（业务质量检查命令尚未配置）"
