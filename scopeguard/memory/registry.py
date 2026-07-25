"""MemoryCard registry backed by JSONL."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

from scopeguard.types import MemoryCard


class MemoryRegistry:
    def __init__(self, cards: Iterable[MemoryCard] = ()) -> None:
        self._cards = {card.memory_id: card for card in cards}

    @classmethod
    def from_jsonl(cls, path: str | Path) -> MemoryRegistry:
        cards: list[MemoryCard] = []
        with Path(path).open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    cards.append(MemoryCard.model_validate(json.loads(line)))
        return cls(cards)

    def get(self, memory_id: str) -> MemoryCard:
        try:
            return self._cards[memory_id]
        except KeyError as exc:
            raise KeyError(f"Unknown memory_id: {memory_id}") from exc

    def select(self, memory_ids: Iterable[str]) -> list[MemoryCard]:
        return [self.get(memory_id) for memory_id in memory_ids]

    def all(self) -> list[MemoryCard]:
        return list(self._cards.values())

