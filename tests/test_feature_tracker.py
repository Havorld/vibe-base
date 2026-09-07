"""FeatureTracker 状态流转测试。"""

from __future__ import annotations

from pathlib import Path

import pytest

from scaffold.services.feature_tracker import FeatureError, FeatureTracker


def test_start_sets_in_progress(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.start("f-001")
    assert feature["status"] == "in_progress"
    # 持久化生效。
    assert tracker.load()["features"][0]["status"] == "in_progress"


def test_start_rejects_second_active_in_same_area(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    tracker.start("f-001")
    # 同 area（alpha）再激活另一条应被拒绝；这里把 f-002 改到 alpha 制造冲突。
    data = tracker.load()
    data["features"][1]["area"] = "alpha"
    tracker.save(data)
    with pytest.raises(FeatureError, match="已存在进行中"):
        tracker.start("f-002")


def test_mark_pass_requires_evidence(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="必须提供非空 evidence"):
        tracker.mark_pass("f-001", "   ")


def test_mark_pass_appends_evidence(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.mark_pass("f-001", "已验证")
    assert feature["status"] == "passing"
    assert feature["evidence"] == ["已验证"]


def test_set_status_rejects_invalid(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="非法状态"):
        tracker.set_status("f-001", "done")


def test_set_status_rejects_passing_without_evidence(handoff_repo: Path) -> None:
    # passing 必须走 mark_pass，set_status 是旁路，应被拒绝。
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="vibe pass"):
        tracker.set_status("f-001", "passing")


def test_load_rejects_corrupted_json(handoff_repo: Path) -> None:
    # 损坏 JSON 包装为 FeatureError，CLI 层可读提示而非裸 traceback。
    (handoff_repo / "docs" / "handoff" / "feature_list.json").write_text(
        "{ broken", encoding="utf-8"
    )
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="不是合法 JSON"):
        tracker.load()


def test_find_missing_feature(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="功能不存在"):
        tracker.start("nope")


def test_add_creates_not_started_feature(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.add("f-003", "功能三", area="gamma")
    assert feature["status"] == "not_started"
    assert feature["area"] == "gamma"
    # 持久化生效，且可直接走后续状态流转。
    assert tracker.load()["features"][2]["id"] == "f-003"
    tracker.start("f-003")
    assert tracker.load()["features"][2]["status"] == "in_progress"


def test_add_rejects_duplicate_id(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    with pytest.raises(FeatureError, match="已存在"):
        tracker.add("f-001", "重复条目")


def test_add_default_priority_is_next(handoff_repo: Path) -> None:
    # 夹具中已有 priority 1/2，缺省自动编号应取最大值 + 1。
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.add("f-003", "功能三")
    assert feature["priority"] == 3


def test_add_explicit_priority(handoff_repo: Path) -> None:
    tracker = FeatureTracker(root=handoff_repo)
    feature = tracker.add("f-003", "功能三", priority=10)
    assert feature["priority"] == 10
