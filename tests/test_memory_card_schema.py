from __future__ import annotations

import pytest
from pydantic import ValidationError

from scopeguard.types import MemoryCard


def test_memory_card_populates_content_hash(guard):
    card = guard.memory_registry.get("mem-celsius")
    assert len(card.content_hash) == 64
    assert card.confidence == 1.0


def test_memory_card_rejects_invalid_confidence(guard):
    payload = guard.memory_registry.get("mem-celsius").model_dump()
    payload["confidence"] = 1.5
    with pytest.raises(ValidationError):
        MemoryCard.model_validate(payload)

