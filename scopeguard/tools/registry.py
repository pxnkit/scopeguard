"""ToolPolicy registry backed by JSONL."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

from scopeguard.types import ToolPolicy


class ToolRegistry:
    def __init__(self, policies: Iterable[ToolPolicy] = ()) -> None:
        self._policies = {policy.tool_name: policy for policy in policies}

    @classmethod
    def from_jsonl(cls, path: str | Path) -> ToolRegistry:
        policies: list[ToolPolicy] = []
        with Path(path).open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    policies.append(ToolPolicy.model_validate(json.loads(line)))
        return cls(policies)

    def get(self, tool_name: str) -> ToolPolicy:
        try:
            return self._policies[tool_name]
        except KeyError as exc:
            raise KeyError(f"Unknown tool_name: {tool_name}") from exc

    def all(self) -> list[ToolPolicy]:
        return list(self._policies.values())

