#!/usr/bin/env bash
# 改完自证：委托工具层统一门禁（结构完整性 + 状态约束）+ 工具层测试。
# 必需文件清单的唯一来源是 scaffold/services/gate_checker.py，本脚本不做重复检查。
# 如需额外跑业务技术栈的质量命令，可追加：.venv/bin/vibe lint / vibe test。
set -euo pipefail

if [ ! -x .venv/bin/vibe ]; then
  echo "❌ 未找到 .venv/bin/vibe，请先执行 ./scripts/setup.sh" >&2
  exit 1
fi

echo "=== 工具层门禁（vibe check）==="
.venv/bin/vibe check

echo ""
echo "=== 工具层单元测试 ==="
.venv/bin/python -m pytest

echo ""
echo "✅ 检查完成"
