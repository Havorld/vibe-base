"""代码质量服务：封装 setup / lint / 格式化 / 测试的外部命令调用。

语言无关层：具体命令全部委托 scaffold.languages 按检测到的技术栈分发，
让 `vibe lint` / `vibe fmt` / `vibe test` 与 hook / CI 走同一套来源。
未检测到技术栈或命令缺失时返回友好错误码而非抛异常。
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..languages import detect_language
from ..utils import paths


def _run(cmd: tuple[str, ...], root: Path) -> int:
    """在仓库根目录执行命令，回显输出并返回退出码。"""
    print(f"$ {' '.join(cmd)}")
    executable = shutil.which(cmd[0])
    if executable is None:
        print(f"❌ 未找到命令：{cmd[0]}，请先安装对应工具链")
        return 127
    return subprocess.run(list(cmd), cwd=root, check=False).returncode


def _resolve(root: Path | None) -> tuple[Path, object]:
    root = root or paths.repo_root()
    return root, detect_language(root)


def run_setup(root: Path | None = None) -> int:
    """按技术栈执行依赖安装。"""
    root, profile = _resolve(root)
    if profile is None:
        print("⚠️  未检测到已知技术栈，跳过依赖安装")
        return 0
    return _run(profile.setup, root)


def run_lint(root: Path | None = None) -> int:
    """只读检查：按技术栈执行 lint。"""
    root, profile = _resolve(root)
    if profile is None:
        print("⚠️  未检测到已知技术栈，无 lint 命令可执行")
        return 0
    return _run(profile.lint, root)


def run_format(root: Path | None = None) -> int:
    """就地格式化：按技术栈执行。"""
    root, profile = _resolve(root)
    if profile is None:
        print("⚠️  未检测到已知技术栈，无格式化命令可执行")
        return 0
    return _run(profile.fmt, root)


def run_tests(root: Path | None = None) -> int:
    """按技术栈执行测试。"""
    root, profile = _resolve(root)
    if profile is None:
        print("⚠️  未检测到已知技术栈，无测试命令可执行")
        return 0
    return _run(profile.test, root)
