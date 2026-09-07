"""交接区块写入测试：锚点覆盖与流水保护。"""

from __future__ import annotations

from pathlib import Path

from scaffold.services import progress_writer

_GIT = {"branch": "main", "last_commit": "abc1234 test", "changed_files": "3"}


def test_sync_replaces_anchor_block(handoff_repo: Path) -> None:
    progress_writer.sync_handoff([{"id": "f-001", "title": "功能一"}], _GIT, root=handoff_repo)
    content = (handoff_repo / "docs" / "handoff" / "progress.md").read_text(encoding="utf-8")
    assert "当前交接" in content
    assert "`f-001`" in content
    assert "占位" not in content
    # 锚点外的手写流水必须保留。
    assert "手写内容不应被覆盖" in content


def test_sync_without_active_features(handoff_repo: Path) -> None:
    progress_writer.sync_handoff([], _GIT, root=handoff_repo)
    content = (handoff_repo / "docs" / "handoff" / "progress.md").read_text(encoding="utf-8")
    assert "当前无进行中的功能" in content


def test_sync_inserts_block_when_missing_anchors(tmp_path: Path) -> None:
    handoff = tmp_path / "docs" / "handoff"
    handoff.mkdir(parents=True)
    (handoff / "progress.md").write_text("# 旧内容无锚点\n", encoding="utf-8")
    progress_writer.sync_handoff([], _GIT, root=tmp_path)
    content = (handoff / "progress.md").read_text(encoding="utf-8")
    assert content.startswith(progress_writer.BEGIN)
    assert "旧内容无锚点" in content


def test_sync_preserves_content_when_anchors_disordered(tmp_path: Path) -> None:
    # 锚点顺序错乱（END 在 BEGIN 前）时走插入分支，手写流水不得被丢弃。
    handoff = tmp_path / "docs" / "handoff"
    handoff.mkdir(parents=True)
    (handoff / "progress.md").write_text(
        f"# 手误文件\n\n{progress_writer.END}\n旧占位\n{progress_writer.BEGIN}\n\n"
        "## 会话流水\n手写内容不应被丢弃\n",
        encoding="utf-8",
    )
    progress_writer.sync_handoff([], _GIT, root=tmp_path)
    content = (handoff / "progress.md").read_text(encoding="utf-8")
    assert "手写内容不应被丢弃" in content
    assert "当前交接" in content
