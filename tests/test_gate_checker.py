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


def test_missing_core_docs_fails(handoff_repo: Path) -> None:
    # 核心规则与项目状态文档（AGENTS / PROJECT_SPEC / TASKS）纳入门禁。
    (handoff_repo / "AGENTS.md").unlink()
    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "AGENTS.md" in r.name for r in report.results)


def test_corrupted_feature_list_fails_gracefully(handoff_repo: Path) -> None:
    # 损坏 JSON 应转化为失败检查项，而非抛异常崩溃。
    (handoff_repo / "docs" / "handoff" / "feature_list.json").write_text(
        "{ broken", encoding="utf-8"
    )
    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "可解析" in r.name for r in report.results)


def test_missing_feature_id_fails(handoff_repo: Path) -> None:
    # 条目缺 id 时报告数据问题，而非 KeyError 崩溃。
    from scaffold.services.feature_tracker import FeatureTracker

    tracker = FeatureTracker(root=handoff_repo)
    data = tracker.load()
    del data["features"][0]["id"]
    tracker.save(data)

    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "id" in r.name for r in report.results)


def test_last_updated_placeholder_fails(handoff_repo: Path) -> None:
    # last_updated 保留占位符说明从未经 vibe CLI 流转过状态。
    # 直接写文件（tracker.save 会刷新时间戳，测不出占位符场景）。
    import json

    feature_file = handoff_repo / "docs" / "handoff" / "feature_list.json"
    data = json.loads(feature_file.read_text(encoding="utf-8"))
    data["last_updated"] = "YYYY-MM-DD"
    feature_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    report = run_checks(handoff_repo)
    assert not report.ok
    assert any(not r.passed and "last_updated" in r.name for r in report.results)
