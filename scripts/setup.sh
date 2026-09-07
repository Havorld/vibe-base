#!/usr/bin/env bash
# 基础环境初始化：为工具层（scaffold/）准备运行环境。
#
# 设计目标：接入方对 Python 无感知。
# - 主路径：uv 引导（缺失时自动安装 uv，由 uv 按 pyproject 的 requires-python
#   自动下载管理 Python 解释器，团队无需预装任何 Python）。
# - 兜底路径：离线或无网络时，回退到系统已有的 python3.11+ 自建虚拟环境。
#
# 业务技术栈的依赖安装不在这里做，由 `vibe setup` 按检测到的技术栈分发。
set -e

PYTHON_VERSION="3.11"

echo "=== VibeBase 环境初始化 ==="

# 1. 确保 uv 可用（优先已安装，否则用官方脚本安装）。
if ! command -v uv >/dev/null 2>&1; then
  echo "未找到 uv，正在安装..."
  if command -v brew >/dev/null 2>&1; then
    brew install uv
  elif command -v curl >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
    # 安装脚本把 uv 放到 ~/.local/bin，当前会话需要补进 PATH。
    export PATH="$HOME/.local/bin:$PATH"
  else
    echo "❌ 未找到 brew 或 curl，无法自动安装 uv" >&2
    echo "   请手动安装 uv（https://docs.astral.sh/uv/）后重试" >&2
    exit 1
  fi
fi
echo "uv 版本：$(uv --version)"

# 2. 用 uv 创建虚拟环境并按 lockfile 安装工具层（可编辑安装 + dev 依赖组，
#    含 pytest / mypy / ruff，与 pyproject.toml 的 [dependency-groups] 单一来源）。
#    --python 指定版本：缺失时 uv 会自动下载对应解释器，用户无感知。
#    两步分开判断且不吞 stderr：安装失败时保留真实报错，便于排查。
if uv venv .venv --python "$PYTHON_VERSION" && uv sync --quiet; then
  echo "✅ 环境初始化完成（uv 引导）。"
else
  # 3. 兜底：无网络等场景下，回退系统 Python 自建环境。
  #    pip 不识别 PEP 735 依赖组，工具清单与 [dependency-groups] 保持手动同步。
  echo "⚠️  uv 引导失败，尝试系统 Python 兜底..."
  PYTHON_BIN=""
  for candidate in python3.11 python3.12 python3.13 python3.14 python3; do
    if command -v "$candidate" >/dev/null 2>&1 \
      && "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
  if [ -z "$PYTHON_BIN" ]; then
    echo "❌ 未找到 Python 3.11+，且 uv 引导失败（可能无网络）" >&2
    exit 1
  fi
  echo "使用系统 $PYTHON_BIN 创建虚拟环境..."
  "$PYTHON_BIN" -m venv .venv
  ./.venv/bin/pip install -q --upgrade pip
  ./.venv/bin/pip install -q -e . pytest pytest-cov mypy ruff
  echo "✅ 环境初始化完成（系统 Python 兜底）。"
fi

# 4. 安装 git pre-commit 钩子（提交前自动跑门禁 + lint + 类型检查）。
#    CI 等非交互场景设 VIBE_NO_HOOKS=1 跳过。
if [ "${VIBE_NO_HOOKS:-0}" != "1" ]; then
  ./.venv/bin/vibe hooks install
fi

echo ""
echo "常用命令（可先执行 source .venv/bin/activate）："
echo "  vibe check       门禁检查"
echo "  vibe setup       按业务技术栈安装依赖"
echo "  vibe typecheck   按业务技术栈执行类型检查"
echo "  vibe test        按业务技术栈运行测试"
