"""代码质量服务：封装 setup / lint / 格式化 / 类型检查 / 测试的外部命令调用。

语言无关层：具体命令全部委托 scaffold.languages 按检测到的技术栈分发，
让 `vibe lint` / `vibe fmt` / `vibe typecheck` / `vibe test` 与 hook / CI
走同一套来源。未检测到技术栈或命令缺失时返回友好错误码而非抛异常。
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..languages import LanguageProfile, detect_language
from ..utils import paths
from .gate_checker import run_checks


def _run(cmd: tuple[str, ...], root: Path) -> int:
    """在仓库根目录执行命令，回显输出并返回退出码。

    命令查找顺序：PATH → 仓库根目录下的相对路径（如 ``./gradlew``，
    按仓库根而非进程 cwd 解析，保证在子目录执行也能命中）→
    项目 ``.venv/bin``（未激活虚拟环境（如 git 钩子）时的兜底）。
    """
    print(f"$ {' '.join(cmd)}")
    executable = shutil.which(cmd[0])
    if executable is None and "/" in cmd[0] and (root / cmd[0]).exists():
        executable = str(root / cmd[0])
    if executable is None:
        venv_bin = root / ".venv" / "bin" / cmd[0]
        if venv_bin.exists():
            executable = str(venv_bin)
    if executable is None:
        print(f"❌ 未找到命令：{cmd[0]}，请先安装对应工具链，或在 [tool.vibe.commands] 覆盖")
        return 127
    return subprocess.run([executable, *cmd[1:]], cwd=root, check=False).returncode


def _resolve(root: Path | None) -> tuple[Path, LanguageProfile | None]:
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


def run_typecheck(root: Path | None = None) -> int:
    """按技术栈执行类型检查（把"幻觉参数"挡在编译期）。"""
    root, profile = _resolve(root)
    if profile is None:
        print("⚠️  未检测到已知技术栈，无类型检查命令可执行")
        return 0
    return _run(profile.typecheck, root)


def run_hook(root: Path | None = None) -> int:
    """git pre-commit 钩子入口：提交前跑门禁 + lint + 类型检查。

    对齐流程文档对 pre-commit 的定位（快反馈护栏）：测试交给
    `vibe test` / CI 执行，避免每次提交都跑全量测试拖慢节奏；
    格式化不在钩子里自动执行，避免静默改动已暂存内容。
    """
    root = root or paths.repo_root()

    print("=== pre-commit：门禁检查 ===")
    report = run_checks(root)
    for result in report.results:
        mark = "✅" if result.passed else "❌"
        print(f"{mark} {result.name}：{result.detail}")
    if not report.ok:
        print("❌ pre-commit：门禁未通过，提交已阻断")
        return 1

    profile = detect_language(root)
    steps: list[tuple[str, tuple[str, ...]]] = [
        ("lint", profile.lint if profile else ()),
        ("类型检查", profile.typecheck if profile else ()),
    ]
    for name, cmd in steps:
        if not cmd:
            print(f"\n⚠️  未检测到技术栈，跳过{name}")
            continue
        print(f"\n=== pre-commit：{name} ===")
        code = _run(cmd, root)
        if code != 0:
            print(f"❌ pre-commit：{name}未通过（退出码 {code}），提交已阻断")
            return code
    print("✅ pre-commit：全部通过")
    return 0


def install_hooks(root: Path | None = None) -> int:
    """安装 git pre-commit 钩子（零依赖：原生 git 钩子 + vibe CLI）。"""
    root = root or paths.repo_root()
    hooks_dir = root / ".git" / "hooks"
    if not hooks_dir.is_dir():
        print("❌ 未找到 .git/hooks，请确认当前目录是 git 仓库并已初始化")
        return 1
    hook = hooks_dir / "pre-commit"
    if hook.exists():
        print(f"⚠️  已存在钩子文件 {hook}，未覆盖（如需替换请先手动删除）")
        return 0
    vibe = shutil.which("vibe") or str(root / ".venv" / "bin" / "vibe")
    hook.write_text(
        "#!/bin/sh\n"
        "# VibeBase pre-commit：提交前自动跑门禁 + 质量检查（由 vibe hooks install 生成）。\n"
        f'exec "{vibe}" hook\n',
        encoding="utf-8",
    )
    hook.chmod(0o755)
    print(f"✅ 已安装 pre-commit 钩子：{hook}")
    print("   每次 git commit 前将自动执行：门禁 + lint + 类型检查（测试交给 vibe test / CI）")
    return 0
