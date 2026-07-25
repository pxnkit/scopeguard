from __future__ import annotations

from scopeguard.types import MemoryCard


def memory_hashes(memories: list[MemoryCard]) -> dict[str, str]:
    return {memory.memory_id: memory.content_hash for memory in memories}

