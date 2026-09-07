"""多语言工具链适配层：语言特定逻辑的唯一入口。

多语言基座的关键抽象：语言无关的协作流程（状态、交接、门禁）在 services 层，
语言特定的命令（setup/lint/format/typecheck/test）集中收敛到本模块的 profile 表，
新增语言只需追加一个 profile，不改任何上层代码。

探测规则：按 profile 表顺序（python 在前）依次检查标记文件，命中即选定该语言
配置；多标记文件共存（如 TS + Python 混合仓）以先命中者为准，需要精确控制时
用显式声明。两种显式覆盖方式（均在 pyproject.toml）：
- [tool.vibe].language：直接指定语言，跳过标记文件探测；
- [tool.vibe.commands]：覆盖个别命令（字符串或数组），适配与默认约定
  不同的实际工具链，无需修改本模块源码。
"""

from __future__ import annotations

import shlex
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .utils import paths


@dataclass(frozen=True)
class LanguageProfile:
    """单个语言的检测标志与工具链命令。"""

    key: str
    label: str
    markers: tuple[str, ...]
    setup: tuple[str, ...]
    lint: tuple[str, ...]
    fmt: tuple[str, ...]
    typecheck: tuple[str, ...]
    test: tuple[str, ...]


# 内置语言配置。新增语言在此追加即可。
PROFILES: dict[str, LanguageProfile] = {
    # 命令作用域默认为整个仓库（`.`），避免硬编码模板自身的目录结构；
    # 需要缩小作用域时在 pyproject.toml 的 [tool.vibe.commands] 覆盖。
    "python": LanguageProfile(
        key="python",
        label="Python",
        markers=("pyproject.toml", "setup.py", "requirements.txt"),
        setup=("uv", "sync"),
        lint=("ruff", "check", "."),
        fmt=("ruff", "format", "."),
        typecheck=("mypy", "."),
        test=("pytest", "-q"),
    ),
    "node": LanguageProfile(
        key="node",
        label="Node / TypeScript",
        markers=("package.json",),
        setup=("pnpm", "install"),
        lint=("pnpm", "lint"),
        fmt=("pnpm", "format"),
        typecheck=("pnpm", "exec", "tsc", "--noEmit"),
        test=("pnpm", "test"),
    ),
    "java": LanguageProfile(
        key="java",
        label="Java",
        markers=("pom.xml",),
        setup=("mvn", "-q", "dependency:resolve"),
        lint=("mvn", "-q", "checkstyle:check"),
        fmt=("mvn", "-q", "spotless:apply"),
        typecheck=("mvn", "-q", "compile", "test-compile"),
        test=("mvn", "-q", "test"),
    ),
    # Gradle 构建的 JVM 项目（Java / Kotlin / Scala 均可）单独成档，
    # 避免 Gradle 标记文件命中 java profile 后被误分发到 mvn 命令。
    # typecheck 用 classes/testClasses 而非 compileJava：后者不覆盖
    # Kotlin/Scala 源码，classes 会编译全部 JVM 源集。
    "gradle": LanguageProfile(
        key="gradle",
        label="JVM（Gradle）",
        markers=("build.gradle", "build.gradle.kts"),
        setup=("./gradlew", "-q", "dependencies"),
        lint=("./gradlew", "-q", "checkstyleMain"),
        fmt=("./gradlew", "-q", "spotlessApply"),
        typecheck=("./gradlew", "-q", "classes", "testClasses"),
        test=("./gradlew", "-q", "test"),
    ),
    "go": LanguageProfile(
        key="go",
        label="Go",
        markers=("go.mod",),
        setup=("go", "mod", "download"),
        lint=("golangci-lint", "run"),
        fmt=("gofmt", "-w", "."),
        typecheck=("go", "build", "./..."),
        test=("go", "test", "./..."),
    ),
    "rust": LanguageProfile(
        key="rust",
        label="Rust",
        markers=("Cargo.toml",),
        setup=("cargo", "fetch"),
        lint=("cargo", "clippy", "--all-targets", "--", "-D", "warnings"),
        fmt=("cargo", "fmt", "--all"),
        typecheck=("cargo", "check", "--all-targets"),
        test=("cargo", "test"),
    ),
    # Scala 主流构建为 sbt；用 Maven/Gradle 构建的 Scala 项目走
    # java / gradle profile 即可（mvn/gradlew 命令对 Scala 同样适用）。
    "scala": LanguageProfile(
        key="scala",
        label="Scala",
        markers=("build.sbt",),
        setup=("sbt", "update"),
        lint=("sbt", "scalastyle"),
        fmt=("sbt", "scalafmt"),
        typecheck=("sbt", "compile"),
        test=("sbt", "test"),
    ),
}


def detect_language(root: Path | None = None) -> LanguageProfile | None:
    """按探测顺序识别当前仓库的技术栈，未命中返回 None。

    优先读取 pyproject.toml 中 [tool.vibe].language 的显式声明；
    无论哪种方式选定语言，[tool.vibe.commands] 中的命令覆盖始终生效。
    """
    root = root or paths.repo_root()
    vibe_cfg = _read_vibe_config(root)

    explicit = str(vibe_cfg.get("language", ""))
    if explicit:
        if explicit not in PROFILES:
            # 显式声明写错（如 kotlin/flutter）时明确告警并停止，
            # 不回退标记探测——那会命中 pyproject 的 python profile，分发到错误命令。
            print(
                f"⚠️  [tool.vibe].language = '{explicit}' 不是内置语言"
                f"（可选：{' / '.join(PROFILES)}），请修正后再试",
                file=sys.stderr,
            )
            return None
        profile = PROFILES[explicit]
    else:
        profile = None
        for candidate in PROFILES.values():
            if any((root / marker).exists() for marker in candidate.markers):
                profile = candidate
                break
    if profile is None:
        return None

    return _apply_overrides(profile, vibe_cfg.get("commands", {}))


def _read_vibe_config(root: Path) -> dict[str, Any]:
    """从 pyproject.toml 读取 [tool.vibe] 配置；不可用时返回空字典。"""
    pyproject = root / "pyproject.toml"
    if not pyproject.exists():
        return {}
    try:
        with pyproject.open("rb") as fp:
            data = tomllib.load(fp)
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    tool_vibe = data.get("tool", {}).get("vibe", {})
    return tool_vibe if isinstance(tool_vibe, dict) else {}


def _apply_overrides(profile: LanguageProfile, overrides: dict[str, Any]) -> LanguageProfile:
    """用 [tool.vibe.commands] 覆盖 profile 中对应命令，其余保持不变。

    命令值支持字符串（按 shell 分词）与数组两种写法。
    """
    if not isinstance(overrides, dict):
        return profile
    valid_keys = ("setup", "lint", "fmt", "typecheck", "test")
    fields: dict[str, tuple[str, ...]] = {}
    for key in valid_keys:
        value = overrides.get(key)
        if value is None:
            continue
        if isinstance(value, str):
            fields[key] = tuple(shlex.split(value))
        elif isinstance(value, list) and all(isinstance(x, str) for x in value):
            fields[key] = tuple(value)
        # 非法类型的覆盖项直接忽略，不中断质量流程。
    if not fields:
        return profile
    return LanguageProfile(
        key=profile.key,
        label=profile.label,
        markers=profile.markers,
        setup=fields.get("setup", profile.setup),
        lint=fields.get("lint", profile.lint),
        fmt=fields.get("fmt", profile.fmt),
        typecheck=fields.get("typecheck", profile.typecheck),
        test=fields.get("test", profile.test),
    )
