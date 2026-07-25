from __future__ import annotations


def threshold_influence(score: float, threshold: float = 0.0) -> bool:
    return score > threshold

