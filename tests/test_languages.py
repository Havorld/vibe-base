"""多语言适配层测试：探测、显式声明与未知语言处理。"""

from __future__ import annotations

from pathlib import Path

import pytest

from scaffold.languages import PROFILES, detect_language


def test_detect_python_by_pyproject(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "python"


def test_detect_node_by_package_json(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text("{}", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "node"


def test_detect_go_by_go_mod(tmp_path: Path) -> None:
    (tmp_path / "go.mod").write_text("module example.com/m", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "go"


def test_detect_java_by_pom(tmp_path: Path) -> None:
    (tmp_path / "pom.xml").write_text("<project/>", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "java"


def test_detect_gradle_by_build_gradle(tmp_path: Path) -> None:
    # Gradle 项目不应被误分发到 java profile 的 mvn 命令。
    (tmp_path / "build.gradle").write_text("// gradle", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "gradle"
    assert profile.test[0] == "./gradlew"


def test_all_profiles_have_typecheck_command() -> None:
    # 每个内置 profile 都必须配置类型检查命令（流程要求的护栏之一）。
    for key, profile in PROFILES.items():
        assert profile.typecheck, f"{key} 缺少 typecheck 命令"


def test_detect_rust_by_cargo_toml(tmp_path: Path) -> None:
    (tmp_path / "Cargo.toml").write_text("[package]\nname = 'x'\n", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "rust"
    assert profile.test == ("cargo", "test")


def test_detect_scala_by_build_sbt(tmp_path: Path) -> None:
    (tmp_path / "build.sbt").write_text("// sbt", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "scala"
    assert profile.test == ("sbt", "test")


def test_detect_returns_none_on_empty_dir(tmp_path: Path) -> None:
    assert detect_language(tmp_path) is None


def test_unknown_explicit_language_warns_and_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # 显式声明写错（如 kotlin）时明确告警并返回 None，
    # 不回退标记探测（否则 pyproject 标记会误命中 python profile）。
    (tmp_path / "pyproject.toml").write_text("[tool.vibe]\nlanguage = 'kotlin'\n", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is None
    assert "kotlin" in capsys.readouterr().err


def test_explicit_language_overrides_detection(tmp_path: Path) -> None:
    # 同时存在 package.json 与 pyproject.toml，显式声明 node 应优先生效。
    (tmp_path / "package.json").write_text("{}", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[tool.vibe]\nlanguage = 'node'\n", encoding="utf-8")
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "node"


def test_command_overrides_from_pyproject(tmp_path: Path) -> None:
    # [tool.vibe.commands] 支持覆盖个别命令，字符串与数组两种写法均可。
    # pyproject.toml 同时作为 python 标记，未覆盖的命令保持默认。
    (tmp_path / "pyproject.toml").write_text(
        '[tool.vibe.commands]\nlint = \'ruff check src\'\ntest = ["pytest", "tests/unit"]\n',
        encoding="utf-8",
    )
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "python"
    assert profile.lint == ("ruff", "check", "src")
    assert profile.test == ("pytest", "tests/unit")
    assert profile.setup == ("uv", "sync")


def test_command_overrides_apply_with_explicit_language(tmp_path: Path) -> None:
    # 显式声明 language 时，命令覆盖同样生效。
    (tmp_path / "pyproject.toml").write_text(
        "[tool.vibe]\nlanguage = 'gradle'\n[tool.vibe.commands]\nlint = 'gradle spotlessCheck'\n",
        encoding="utf-8",
    )
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "gradle"
    assert profile.lint == ("gradle", "spotlessCheck")


def test_invalid_command_override_is_ignored(tmp_path: Path) -> None:
    # 非法类型的覆盖项被忽略，不中断质量流程。
    # 非 Python 项目借 pyproject.toml 配置 vibe 时需显式声明 language。
    (tmp_path / "go.mod").write_text("module m", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(
        "[tool.vibe]\nlanguage = 'go'\n[tool.vibe.commands]\ntest = 42\n",
        encoding="utf-8",
    )
    profile = detect_language(tmp_path)
    assert profile is not None
    assert profile.key == "go"
    assert profile.test == ("go", "test", "./...")


def test_all_profiles_have_complete_commands() -> None:
    # 每个语言配置必须四件套齐全，避免运行时空命令。
    for profile in PROFILES.values():
        assert profile.setup and profile.lint and profile.fmt and profile.test
