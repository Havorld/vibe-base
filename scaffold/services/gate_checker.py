"""收尾门禁校验服务：对仓库做瞬时一致性检查。

落地"门禁校验它"原则：核对结构完整性与状态约束，输出可读检查项与退出码，
可直接用于会话收尾或 CI。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..core.models import IN_PROGRESS, PASSING
from ..utils import io, paths


@dataclass
class CheckResult:
    """单项检查结果。"""

    name: str
    passed: bool
    detail: str = ""


@dataclass
class GateReport:
    """门禁汇总报告。"""

    results: list[CheckResult] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """是否全部通过。"""
        return all(r.passed for r in self.results)

    def add(self, name: str, passed: bool, detail: str = "") -> None:
        self.results.append(CheckResult(name, passed, detail))


def run_checks(root: Path | None = None) -> GateReport:
    """执行全部门禁检查并返回报告。"""
    root = root or paths.repo_root()
    report = GateReport()

    # 1. 结构完整性：handoff 三件套 + 核心规则/项目状态文档必须存在
    #    （清单唯一来源在这里，check.sh 等入口只做委托，避免两处漂移）。
    required = {
        "feature_list.json": paths.feature_list_path(root),
        "progress.md": paths.progress_path(root),
        "checklist.md": paths.checklist_path(root),
        "AGENTS.md": root / "AGENTS.md",
        "PROJECT_SPEC.md": root / "docs" / "project" / "PROJECT_SPEC.md",
        "TASKS.md": root / "docs" / "project" / "TASKS.md",
    }
    for name, path in required.items():
        report.add(f"文档存在：{name}", path.exists(), str(path))

    feature_file = required["feature_list.json"]
    if not feature_file.exists():
        return report

    # 门禁作为校验器，对损坏数据要报告问题而非自身崩溃。
    try:
        data = io.read_json(feature_file)
        features = data.get("features", [])
    except (json.JSONDecodeError, AttributeError) as exc:
        report.add("feature_list.json 可解析", False, f"解析失败：{exc}")
        return report
    if not isinstance(features, list):
        report.add("features 字段为列表", False, f"实际类型：{type(features).__name__}")
        return report
    if not all(isinstance(f, dict) for f in features):
        report.add("features 条目均为对象", False, "存在非对象条目")
        return report

    # 2. 功能条目必须有 id，否则后续检查与 CLI 定位都会失效。
    missing_id = [i for i, f in enumerate(features) if not f.get("id")]
    report.add(
        "功能条目均有 id",
        not missing_id,
        f"缺 id 的条目序号：{missing_id}" if missing_id else "全部合规",
    )

    # 3. 同区域单活跃：每个 area 最多一个 in_progress。
    active_by_area: dict[str, list[str]] = {}
    for feature in features:
        if feature.get("status") == IN_PROGRESS:
            active_by_area.setdefault(feature.get("area", ""), []).append(feature.get("id", ""))
    overflow = {area: ids for area, ids in active_by_area.items() if len(ids) > 1}
    report.add(
        "同区域单活跃约束",
        not overflow,
        f"冲突区域：{overflow}" if overflow else "无冲突",
    )

    # 4. passing 必须带证据。
    missing_evidence = [
        f.get("id", "") for f in features if f.get("status") == PASSING and not f.get("evidence")
    ]
    report.add(
        "passing 均附带证据",
        not missing_evidence,
        f"缺证据：{missing_evidence}" if missing_evidence else "全部合规",
    )

    # 5. last_updated 不应保留占位符。
    last_updated = data.get("last_updated", "")
    report.add(
        "last_updated 已填写",
        last_updated not in ("", "YYYY-MM-DD"),
        f"当前值：{last_updated}",
    )

    return report
