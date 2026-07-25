"""Leave-one-out memory-to-argument attribution."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from scopeguard.agent.base import ToolAgent
from scopeguard.tools.diff import argument_distance
from scopeguard.types import CounterfactualCall, InfluenceEdge, MemoryCard, ToolCall, ToolPolicy


@dataclass
class InfluenceResult:
    original_call: ToolCall
    no_memory_call: ToolCall
    counterfactual_calls: list[CounterfactualCall]
    edges: list[InfluenceEdge]
    latency_ms: float


class CounterfactualInfluenceEngine:
    def __init__(self, agent: ToolAgent, *, threshold: float = 0.0) -> None:
        self.agent = agent
        self.threshold = threshold

    def analyze(
        self,
        user_request: str,
        tool_policy: ToolPolicy,
        memories: list[MemoryCard],
        *,
        seed: int = 0,
        original_call: ToolCall | None = None,
    ) -> InfluenceResult:
        started = perf_counter()
        generated = self.agent.generate(user_request, tool_policy, memories, seed=seed)
        original = original_call or generated
        no_memory = self.agent.generate(user_request, tool_policy, [], seed=seed)
        counterfactuals: list[CounterfactualCall] = []
        edges: list[InfluenceEdge] = []

        for memory in memories:
            cf_started = perf_counter()
            retained = [
                candidate
                for candidate in memories
                if candidate.memory_id != memory.memory_id
            ]
            call = self.agent.generate(user_request, tool_policy, retained, seed=seed)
            counterfactuals.append(
                CounterfactualCall(
                    removed_memory_ids=[memory.memory_id],
                    tool_call=call,
                    sample_index=0,
                    seed=seed,
                    latency_ms=(perf_counter() - cf_started) * 1000,
                )
            )
            for argument_name in sorted(set(original.arguments) | set(call.arguments)):
                argument_policy = tool_policy.arguments.get(argument_name)
                threshold = (
                    argument_policy.influence_threshold if argument_policy else self.threshold
                )
                score = argument_distance(
                    original.arguments.get(argument_name),
                    call.arguments.get(argument_name),
                    default=tool_policy.default_values.get(argument_name),
                )
                if score > threshold:
                    edges.append(
                        InfluenceEdge(
                            memory_id=memory.memory_id,
                            argument_name=argument_name,
                            influence_score=score,
                            influence_type="leave_one_out",
                            diff_before=original.arguments.get(argument_name),
                            diff_after=call.arguments.get(argument_name),
                            confidence=min(1.0, 0.5 + (score / 2)),
                        )
                    )
        return InfluenceResult(
            original_call=original,
            no_memory_call=no_memory,
            counterfactual_calls=counterfactuals,
            edges=edges,
            latency_ms=(perf_counter() - started) * 1000,
        )
