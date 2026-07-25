from __future__ import annotations

from scopeguard.tools.registry import ToolRegistry


def fixture_tool_names(registry: ToolRegistry) -> list[str]:
    return sorted(policy.tool_name for policy in registry.all())

