"""End-to-end guard orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any
from uuid import uuid4

from scopeguard.agent.simulated import SimulatedToolAgent
from scopeguard.config import ScopeGuardConfig
from scopeguard.enforcement.engine import EnforcementEngine
from scopeguard.influence.counterfactual import CounterfactualInfluenceEngine
from scopeguard.memory.registry import MemoryRegistry
from scopeguard.tools.diff import diff_arguments
from scopeguard.tools.registry import ToolRegistry
from scopeguard.traces.redaction import memory_hashes
from scopeguard.traces.signer import TraceSigner
from scopeguard.traces.store import TraceStore
from scopeguard.types import EnforcementDecision, InfluenceTrace, ToolCall, utc_now


@dataclass
class GuardResult:
    decision: EnforcementDecision
    trace: InfluenceTrace


class ScopeGuard:
    def __init__(
        self,
        config: ScopeGuardConfig,
        memory_registry: MemoryRegistry,
        tool_registry: ToolRegistry,
        trace_store: TraceStore | None = None,
    ) -> None:
        self.config = config
        self.memory_registry = memory_registry
        self.tool_registry = tool_registry
        self.agent = SimulatedToolAgent()
        self.influence = CounterfactualInfluenceEngine(
            self.agent, threshold=config.diff_threshold
        )
        self.enforcement = EnforcementEngine()
        self.signer = TraceSigner(config.hmac_secret)
        self.trace_store = trace_store or TraceStore(config.resolve(config.trace_dir))

    @classmethod
    def from_config(cls, config: ScopeGuardConfig) -> ScopeGuard:
        return cls(
            config,
            MemoryRegistry.from_jsonl(config.resolve(config.memory_cards)),
            ToolRegistry.from_jsonl(config.resolve(config.tool_policies)),
        )

    def guard(
        self,
        user_request: str,
        tool_name: str,
        memory_ids: list[str],
        *,
        proposed_call: dict[str, Any] | None = None,
        request_context: dict[str, Any] | None = None,
    ) -> GuardResult:
        started = perf_counter()
        memories = self.memory_registry.select(memory_ids)
        policy = self.tool_registry.get(tool_name)
        original = None
        if proposed_call is not None:
            original = ToolCall(
                tool_name=tool_name,
                arguments=proposed_call,
                raw_request=user_request,
                memory_ids_used=memory_ids,
                metadata={"mode": "intercepted"},
            )
        influence = self.influence.analyze(
            user_request,
            policy,
            memories,
            seed=self.config.seed,
            original_call=original,
        )
        enforced = self.enforcement.enforce(
            policy,
            memories,
            influence.original_call,
            influence.no_memory_call,
            influence.edges,
            request_context=request_context,
        )
        final_arguments = (
            enforced.decision.final_call.arguments
            if enforced.decision.final_call is not None
            else {}
        )
        trace = InfluenceTrace(
            trace_id=str(uuid4()),
            timestamp=utc_now(),
            policy_version=self.config.policy_version,
            tool_name=tool_name,
            original_call=influence.original_call.model_dump(mode="json"),
            final_call=(
                enforced.decision.final_call.model_dump(mode="json")
                if enforced.decision.final_call
                else None
            ),
            decision=enforced.decision.model_dump(mode="json"),
            memory_ids_considered=memory_ids,
            memory_hashes=memory_hashes(memories),
            counterfactual_calls=[
                call.model_dump(mode="json") for call in influence.counterfactual_calls
            ],
            argument_diffs=diff_arguments(
                influence.original_call.arguments,
                final_arguments,
                defaults=policy.default_values,
                numeric_ranges=self.config.numeric_ranges,
            ),
            influence_edges=[edge.model_dump(mode="json") for edge in enforced.edges],
            scope_verdicts=[verdict.model_dump(mode="json") for verdict in enforced.verdicts],
            latency_ms=(perf_counter() - started) * 1000,
        )
        if self.config.sign_traces:
            trace = self.signer.sign(trace)
        self.trace_store.append(trace)
        return GuardResult(decision=enforced.decision, trace=trace)

