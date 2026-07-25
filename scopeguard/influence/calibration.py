from __future__ import annotations

from collections.abc import Iterable


def brier_score(probabilities: Iterable[float], labels: Iterable[int]) -> float:
    pairs = list(zip(probabilities, labels, strict=True))
    if not pairs:
        return 0.0
    return sum((probability - label) ** 2 for probability, label in pairs) / len(pairs)
