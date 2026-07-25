"""Type-aware argument distance functions."""

from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any


def _jaccard_distance(left: list[Any] | set[Any], right: list[Any] | set[Any]) -> float:
    left_set = {str(value) for value in left}
    right_set = {str(value) for value in right}
    union = left_set | right_set
    return 0.0 if not union else 1.0 - (len(left_set & right_set) / len(union))


def argument_distance(
    left: Any,
    right: Any,
    *,
    numeric_range: float | None = None,
    default: Any = None,
) -> float:
    if left == right:
        return 0.0
    if isinstance(left, bool) and isinstance(right, bool):
        return 1.0
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        denominator = max(numeric_range or 0.0, abs(default or 0.0), 1.0)
        return min(abs(float(left) - float(right)) / denominator, 1.0)
    if isinstance(left, (list, set, tuple)) and isinstance(right, (list, set, tuple)):
        return _jaccard_distance(list(left), list(right))
    if isinstance(left, str) and isinstance(right, str):
        return 1.0 - SequenceMatcher(None, left.casefold(), right.casefold()).ratio()
    if isinstance(left, dict) and isinstance(right, dict):
        keys = set(left) | set(right)
        if not keys:
            return 0.0
        return sum(argument_distance(left.get(key), right.get(key)) for key in keys) / len(keys)
    return 1.0


def diff_arguments(
    before: dict[str, Any],
    after: dict[str, Any],
    *,
    defaults: dict[str, Any] | None = None,
    numeric_ranges: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    defaults = defaults or {}
    numeric_ranges = numeric_ranges or {}
    diffs: list[dict[str, Any]] = []
    for name in sorted(set(before) | set(after)):
        score = argument_distance(
            before.get(name),
            after.get(name),
            numeric_range=numeric_ranges.get(name),
            default=defaults.get(name),
        )
        if score > 0:
            diffs.append(
                {
                    "argument_name": name,
                    "before": before.get(name),
                    "after": after.get(name),
                    "distance": score,
                }
            )
    return diffs

