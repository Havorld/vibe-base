"""CLI 端到端测试：通过 main([...]) 验证退出码与状态变更。"""

from __future__ import annotations

from pathlib import Path

import pytest

from scaffold.cli import main


@pytest.fixture(autouse=True)
def _chdir(handoff_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """让 CLI 默认的 repo_root() 定位到临时仓库。"""
    monkeypatch.chdir(handoff_repo)


def test_start_then_pass_flow() -> None:
    assert main(["start", "f-001"]) == 0
    assert main(["pass", "f-001", "--evidence", "已验证"]) == 0


def test_check_passes_on_clean_repo() -> None:
    assert main(["check"]) == 0


def test_pass_missing_evidence_returns_error() -> None:
    # 缺 --evidence 触发 argparse 错误（SystemExit），而非 0。
    with pytest.raises(SystemExit):
        main(["pass", "f-001"])


def test_unknown_feature_returns_nonzero(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["start", "nope"]) == 1
    assert "功能不存在" in capsys.readouterr().err


def test_status_rejects_invalid_choice() -> None:
    with pytest.raises(SystemExit):
        main(["status", "f-001", "done"])


def test_sync_and_load_context() -> None:
    assert main(["start", "f-001"]) == 0
    assert main(["sync"]) == 0
    assert main(["load-context"]) == 0
    assert main(["auto-save"]) == 0


def test_quality_commands_without_toolchain(tmp_path: Path) -> None:
    # 空目录无任何技术栈标记，质量命令应降级为 0 而非崩溃。
    import os

    os.chdir(tmp_path)
    assert main(["lint"]) == 0
    assert main(["typecheck"]) == 0
    assert main(["test"]) == 0


def test_hooks_install_creates_pre_commit(handoff_repo: Path) -> None:
    # hooks install 在 git 仓库中生成可执行钩子；无 .git 时返回 1。
    assert main(["hooks", "install"]) == 1  # 临时仓库无 .git
    (handoff_repo / ".git" / "hooks").mkdir(parents=True)
    assert main(["hooks", "install"]) == 0
    hook = handoff_repo / ".git" / "hooks" / "pre-commit"
    assert hook.exists()
    assert hook.read_text(encoding="utf-8").startswith("#!/bin/sh")
    assert (hook.stat().st_mode & 0o100) != 0
    # 已存在钩子时不覆盖，仍返回成功。
    assert main(["hooks", "install"]) == 0


def test_hook_blocks_on_gate_failure(handoff_repo: Path) -> None:
    # 门禁不通过（删除必需文档）时 hook 返回非 0。
    (handoff_repo / "docs" / "handoff" / "checklist.md").unlink()
    assert main(["hook"]) == 1
