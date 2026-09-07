"""功能状态追踪服务：对 feature_list.json 进行读取与状态流转。

这是"状态存一处"原则的落地点：所有对功能真值状态的修改都必须经过本服务，
其它文档只引用、不复制状态。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core.models import IN_PROGRESS, NOT_STARTED, PASSING, is_valid_status
from ..utils import io, paths


class FeatureError(Exception):
    """功能状态操作相关的业务异常。"""


class FeatureTracker:
    """读写 feature_list.json 并维护状态流转约束。"""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or paths.repo_root()
        self.path = paths.feature_list_path(self.root)

    def load(self) -> dict[str, Any]:
        """加载功能清单；文件缺失或损坏时抛出 FeatureError 给出明确提示。"""
        if not self.path.exists():
            raise FeatureError(f"未找到功能清单：{self.path}")
        try:
            return io.read_json(self.path)
        except json.JSONDecodeError as exc:
            raise FeatureError(f"功能清单不是合法 JSON：{self.path}（{exc}）") from exc

    def save(self, data: dict[str, Any]) -> None:
        """写回功能清单，并刷新 last_updated 时间戳。"""
        data["last_updated"] = io.today()
        io.write_json(self.path, data)

    def _find(self, data: dict[str, Any], feature_id: str) -> dict[str, Any]:
        """按 id 定位功能条目，找不到则报错。"""
        for feature in data.get("features", []):
            if feature.get("id") == feature_id:
                return feature
        raise FeatureError(f"功能不存在：{feature_id}")

    def add(
        self, feature_id: str, title: str, area: str = "", priority: int | None = None
    ) -> dict[str, Any]:
        """登记新功能（not_started），让"登记→流转"全程走 CLI。

        拒绝重复 id；priority 缺省时按现有最大值 +1 自动编号。
        """
        data = self.load()
        features = data.get("features", [])
        if not isinstance(features, list):
            raise FeatureError(f"features 字段不是列表，无法登记新功能：{self.path}")
        if any(isinstance(f, dict) and f.get("id") == feature_id for f in features):
            raise FeatureError(f"功能已存在：{feature_id}")
        if priority is None:
            existing = [
                f["priority"]
                for f in features
                if isinstance(f, dict) and isinstance(f.get("priority"), int)
            ]
            priority = max(existing, default=0) + 1
        feature: dict[str, Any] = {
            "id": feature_id,
            "priority": priority,
            "area": area,
            "title": title,
            "status": NOT_STARTED,
            "evidence": [],
        }
        features.append(feature)
        data["features"] = features
        self.save(data)
        return feature

    def start(self, feature_id: str) -> dict[str, Any]:
        """将目标功能置为 in_progress，并强制"同区域单活跃"约束。"""
        data = self.load()
        target = self._find(data, feature_id)
        area = target.get("area")

        # 同一 area 下已有其它 in_progress 功能时拒绝，避免并行漂移。
        for feature in data["features"]:
            if (
                feature is not target
                and feature.get("area") == area
                and feature.get("status") == IN_PROGRESS
            ):
                raise FeatureError(
                    f"区域 '{area}' 已存在进行中的功能：{feature['id']}，请先完成或调整其状态。"
                )

        target["status"] = IN_PROGRESS
        self.save(data)
        return target

    def mark_pass(self, feature_id: str, evidence: str) -> dict[str, Any]:
        """将目标功能置为 passing 并追加证据（passing 必须带证据）。"""
        if not evidence.strip():
            raise FeatureError("标记 passing 必须提供非空 evidence。")
        data = self.load()
        target = self._find(data, feature_id)
        target["status"] = PASSING
        target.setdefault("evidence", []).append(evidence.strip())
        self.save(data)
        return target

    def set_status(self, feature_id: str, status: str) -> dict[str, Any]:
        """设置任意合法状态（如 blocked / not_started）。

        passing 不在此列：它必须带证据，只能经 mark_pass 流转，
        否则会制造出门禁必挂的非法状态。
        """
        if not is_valid_status(status):
            raise FeatureError(f"非法状态：{status}")
        if status == PASSING:
            raise FeatureError("passing 必须附带证据，请使用 vibe pass <id> --evidence")
        data = self.load()
        target = self._find(data, feature_id)
        target["status"] = status
        self.save(data)
        return target
