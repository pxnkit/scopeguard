"""Memory validation helpers."""

from __future__ import annotations

from typing import Any

from scopeguard.types import MemoryCard


def validate_memory_card(payload: dict[str, Any]) -> MemoryCard:
    return MemoryCard.model_validate(payload)

