"""Optional adapter for externally managed LLM function callers."""

from __future__ import annotations

from collections.abc import Callable

from scopeguard.agent.base import ToolAgent
from scopeguard.types import MemoryCard, ToolCall, ToolPolicy


class LLMToolAgent(ToolAgent):
    def __init__(
        self,
        caller: Callable[[str, ToolPolicy, list[MemoryCard], int], ToolCall],
    ) -> None:
        self._caller = caller

    def generate(
        self,
        user_request: str,
        tool_policy: ToolPolicy,
        memories: list[MemoryCard],
        *,
        seed: int = 0,
    ) -> ToolCall:
        return self._caller(user_request, tool_policy, memories, seed)

