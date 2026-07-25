"""Tool agent interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from scopeguard.types import MemoryCard, ToolCall, ToolPolicy


class ToolAgent(ABC):
    @abstractmethod
    def generate(
        self,
        user_request: str,
        tool_policy: ToolPolicy,
        memories: list[MemoryCard],
        *,
        seed: int = 0,
    ) -> ToolCall:
        raise NotImplementedError

