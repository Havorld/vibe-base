"""CLI 端到端测试：通过 main([...]) 验证退出码与状态变更。"""

from __future__ import annotations

from pathlib import Path

import pytest

from scaffold.cli import main
from scaffold.services.feature_tracker import FeatureTracker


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


def test_status_blocked_legal_path() -> None:
    # blocked / not_started 是合法流转；持久化生效。
    assert main(["status", "f-001", "blocked"]) == 0
    tracker = FeatureTracker()
    assert tracker.load()["features"][0]["status"] == "blocked"


def test_status_rejects_passing_bypass() -> None:
    # passing 必须带证据，status 不允许绕过 vibe pass。
    assert main(["status", "f-001", "passing"]) == 1


def test_sync_and_load_context() -> None:
    assert main(["start", "f-001"]) == 0
    assert main(["sync"]) == 0
    assert main(["load-context"]) == 0
    assert main(["auto-save"]) == 0


def test_quality_commands_without_toolchain(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 空目录无任何技术栈标记，质量命令（含 setup / fmt）应降级为 0 而非崩溃。
    monkeypatch.chdir(tmp_path)
    assert main(["setup"]) == 0
    assert main(["lint"]) == 0
    assert main(["fmt"]) == 0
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


def test_check_survives_corrupted_feature_list(handoff_repo: Path) -> None:
    # feature_list.json 损坏时门禁应报告失败而非裸 traceback。
    (handoff_repo / "docs" / "handoff" / "feature_list.json").write_text(
        "{ not valid json", encoding="utf-8"
    )
    assert main(["check"]) == 1


def test_start_reports_corrupted_feature_list(handoff_repo: Path) -> None:
    # 状态命令遇损坏 JSON 应返回 1 并给出可读错误。
    (handoff_repo / "docs" / "handoff" / "feature_list.json").write_text(
        "{ not valid json", encoding="utf-8"
    )
    assert main(["start", "f-001"]) == 1


def test_add_then_start_flow(capsys: pytest.CaptureFixture[str]) -> None:
    # 登记新功能后可直接进入状态流转，登记→流转全程走 CLI。
    assert main(["add", "f-003", "--title", "功能三", "--area", "gamma"]) == 0
    assert "f-003" in capsys.readouterr().out
    assert main(["start", "f-003"]) == 0


def test_add_rejects_duplicate_id(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "f-001", "--title", "重复条目"]) == 1
    assert "已存在" in capsys.readouterr().err


def test_list_shows_all_features(capsys: pytest.CaptureFixture[str]) -> None:
    main(["start", "f-001"])
    main(["pass", "f-002", "--evidence", "已验证"])
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    # 状态真相源的全量视图：所有功能及其当前状态。
    assert "f-001" in out and "f-002" in out
    assert "in_progress" in out and "passing" in out


def test_version_flag_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    # argparse 的 version 动作打印后以 0 退出。
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert "vibe" in capsys.readouterr().out
