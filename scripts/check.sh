#!/usr/bin/env bash
# 改完自证：委托工具层统一门禁（结构完整性 + 状态约束）。
# 如需额外跑业务技术栈的质量命令，可追加：.venv/bin/vibe lint / vibe test。
set -e

required_files=(
  AGENTS.md
  docs/project/PROJECT_SPEC.md
  docs/project/TASKS.md
  docs/handoff/feature_list.json
  docs/handoff/progress.md
)

echo "=== 文件完整性检查 ==="
missing=0
for f in "${required_files[@]}"; do
  if [ ! -f "$f" ]; then
    echo "❌ 缺少文件: $f"
    missing=1
  fi
done

if [ "$missing" -eq 0 ]; then
  echo "✅ 所有必需文件存在"
fi

echo ""
echo "=== 工具层门禁（vibe check）==="
if [ -x .venv/bin/vibe ]; then
  .venv/bin/vibe check
else
  echo "❌ 未找到 .venv/bin/vibe，请先执行 ./scripts/setup.sh"
  exit 1
fi

echo ""
echo "=== 工具层单元测试 ==="
.venv/bin/python -m pytest

echo ""
echo "✅ 检查完成"
