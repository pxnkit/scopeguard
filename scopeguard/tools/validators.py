from __future__ import annotations

from typing import Any

from scopeguard.types import ToolPolicy


def validate_policy_arguments(policy: ToolPolicy, arguments: dict[str, Any]) -> list[str]:
    unknown = set(arguments) - set(policy.arguments)
    return [f"Unknown argument: {name}" for name in sorted(unknown)]

