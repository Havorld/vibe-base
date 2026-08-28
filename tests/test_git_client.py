"""Git 采集服务测试：真实仓库采集与缺失仓库降级。"""

from __future__ import annotations

import subprocess
from pathlib import Path

from scaffold.services import git_client


def _git(args: list[str], root: Path) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def test_summary_in_real_repo(tmp_path: Path) -> None:
    _git(["init", "-b", "main"], tmp_path)
    _git(["config", "user.email", "test@example.com"], tmp_path)
    _git(["config", "user.name", "test"], tmp_path)
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    _git(["add", "a.txt"], tmp_path)
    _git(["commit", "-m", "init"], tmp_path)
    (tmp_path / "b.txt").write_text("world", encoding="utf-8")

    result = git_client.summary(tmp_path)
    assert result["branch"] == "main"
    assert "init" in result["last_commit"]
    assert result["changed_files"] == "1"


def test_summary_without_git_repo(tmp_path: Path) -> None:
    result = git_client.summary(tmp_path)
    # 无 git 仓库时给出可读降级值，不抛异常。
    assert result["branch"] == "unknown"
    assert result["last_commit"] == "无提交记录"
    assert result["changed_files"] == "0"
