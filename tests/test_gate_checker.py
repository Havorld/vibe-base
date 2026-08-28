"""门禁校验服务测试。"""

from __future__ import annotations

from pathlib import Path

from scaffold.services.gate_checker import run_checks


def test_clean_repo_passes(handoff_repo: Path) -> None:
    report = run_checks(handoff_repo)
    assert report.ok


def test_missing_handoff_docs_fails(tmp_path: Path) -> None:
    report = run_checks(tmp_path)
    assert not report.ok
    assert any(not r.passed and "文档存在" in r.name for r in report.results)


def test_passing_without_evidence_fails(handoff_repo: Path) -> None:
    from scaffold.services.feature_tracker import FeatureTracker

    tracker = FeatureTracker(root=handoff_repo)
    tracker.mark_pass("f-001", "已验证")
    # 人为抹掉证据，模拟手改文件造成的非法状态。
    data = tracker.load()
    data["features"][0]["evidence"] = []
    tracker.save(data)

    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "证据" in r.name for r in report.results)


def test_duplicate_active_in_area_fails(handoff_repo: Path) -> None:
    from scaffold.services.feature_tracker import FeatureTracker

    tracker = FeatureTracker(root=handoff_repo)
    data = tracker.load()
    data["features"][0]["status"] = "in_progress"
    data["features"][1]["area"] = "alpha"
    data["features"][1]["status"] = "in_progress"
    tracker.save(data)

    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "单活跃" in r.name for r in report.results)
