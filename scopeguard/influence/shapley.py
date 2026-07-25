"""Small deterministic approximation for optional Shapley analysis."""

from __future__ import annotations

import random
from collections import defaultdict

from scopeguard.agent.base import ToolAgent
from scopeguard.tools.diff import argument_distance
from scopeguard.types import MemoryCard, ToolPolicy


def approximate_shapley(
    agent: ToolAgent,
    request: str,
    policy: ToolPolicy,
    memories: list[MemoryCard],
    *,
    samples: int = 16,
    seed: int = 0,
) -> dict[tuple[str, str], float]:
    randomizer = random.Random(seed)
    totals: defaultdict[tuple[str, str], float] = defaultdict(float)
    for _ in range(max(samples, 1)):
        ordering = memories[:]
        randomizer.shuffle(ordering)
        retained: list[MemoryCard] = []
        previous = agent.generate(request, policy, retained, seed=seed)
        for memory in ordering:
            retained.append(memory)
            current = agent.generate(request, policy, retained, seed=seed)
            for argument_name in policy.arguments:
                totals[(memory.memory_id, argument_name)] += argument_distance(
                    previous.arguments.get(argument_name),
                    current.arguments.get(argument_name),
                )
            previous = current
    return {key: value / max(samples, 1) for key, value in totals.items()}

