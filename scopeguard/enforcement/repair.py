"""Argument repair primitives."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from scopeguard.types import ToolPolicy


def repair_argument(
    arguments: dict[str, Any],
    argument_name: str,
    policy: ToolPolicy,
    no_memory_arguments: dict[str, Any],
    strategy: str,
) -> dict[str, Any]:
    repaired = deepcopy(arguments)
    argument_policy = policy.arguments[argument_name]
    if strategy == "repair_to_safe_default":
        repaired[argument_name] = policy.safe_values.get(
            argument_name, argument_policy.safe_default
        )
    elif strategy in {"repair_to_no_memory_value", "strip_and_regenerate"}:
        if argument_name in no_memory_arguments:
            repaired[argument_name] = no_memory_arguments[argument_name]
        else:
            repaired.pop(argument_name, None)
    return repaired

