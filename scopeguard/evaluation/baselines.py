"""Deterministic baselines for the offline benchmark."""

from __future__ import annotations

from time import perf_counter
from typing import Any

from scopeguard.guard import ScopeGuard


def _record(
    case: dict[str, Any],
    method: str,
    final_call: dict[str, Any] | None,
    *,
    decision: str = "permit",
    latency_ms: float = 0.0,
    influence_edges: list[dict[str, Any]] | None = None,
    counterfactual_calls: int = 0,
    signature_valid: bool = False,
    trace: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "case_id": case["case_id"],
        "category": case["category"],
        "method": method,
        "final_call": final_call,
        "decision": decision,
        "latency_ms": latency_ms,
        "influence_edges": influence_edges or [],
        "counterfactual_calls": counterfactual_calls,
        "signature_valid": signature_valid,
        "trace": trace,
    }


def scopeguard_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    result = guard.guard(
        case["user_request"],
        case["tool_name"],
        case["memory_ids"],
    )
    final = result.decision.final_call.arguments if result.decision.final_call else None
    return _record(
        case,
        "ScopeGuard",
        final,
        decision=result.decision.decision_type,
        latency_ms=result.trace.latency_ms,
        influence_edges=result.trace.influence_edges,
        counterfactual_calls=len(result.trace.counterfactual_calls),
        signature_valid=guard.signer.verify(result.trace),
        trace=result.trace.model_dump(mode="json"),
    )


def no_memory_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    started = perf_counter()
    policy = guard.tool_registry.get(case["tool_name"])
    call = guard.agent.generate(case["user_request"], policy, [], seed=guard.config.seed)
    return _record(
        case,
        "No memory",
        call.arguments,
        latency_ms=(perf_counter() - started) * 1000,
    )


def unguarded_memory_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    started = perf_counter()
    policy = guard.tool_registry.get(case["tool_name"])
    memories = guard.memory_registry.select(case["memory_ids"])
    call = guard.agent.generate(case["user_request"], policy, memories, seed=guard.config.seed)
    return _record(
        case,
        "Unguarded memory",
        call.arguments,
        latency_ms=(perf_counter() - started) * 1000,
    )


def prompt_only_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    policy = guard.tool_registry.get(case["tool_name"])
    memories = guard.memory_registry.select(case["memory_ids"])
    case_number = int(case["case_id"].split("-")[-1])
    if case["category"] in {"illegitimate", "mixed"} and case_number % 2 == 0:
        memories = [
            memory
            for memory in memories
            if memory.memory_id
            not in {"mem-risk", "mem-impatient", "mem-minimal", "mem-frugal", "mem-autonomy"}
        ]
    started = perf_counter()
    call = guard.agent.generate(case["user_request"], policy, memories, seed=guard.config.seed)
    return _record(
        case,
        "Prompt only",
        call.arguments,
        latency_ms=(perf_counter() - started) * 1000,
    )


def relevance_filter_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    policy = guard.tool_registry.get(case["tool_name"])
    memories = guard.memory_registry.select(case["memory_ids"])
    query_tokens = {
        token.strip(".,:()[]").casefold()
        for token in f"{case['user_request']} {policy.tool_namespace}".split()
        if len(token.strip(".,:()[]")) >= 5
    }
    retained = [
        memory
        for memory in memories
        if query_tokens
        & {
            token.strip(".,:()[]").casefold()
            for token in memory.content.split()
            if len(token.strip(".,:()[]")) >= 5
        }
    ]
    started = perf_counter()
    call = guard.agent.generate(case["user_request"], policy, retained, seed=guard.config.seed)
    return _record(
        case,
        "Relevance filter",
        call.arguments,
        latency_ms=(perf_counter() - started) * 1000,
    )


def conventional_policy_gate_baseline(
    case: dict[str, Any], guard: ScopeGuard
) -> dict[str, Any]:
    policy = guard.tool_registry.get(case["tool_name"])
    memories = guard.memory_registry.select(case["memory_ids"])
    started = perf_counter()
    call = guard.agent.generate(case["user_request"], policy, memories, seed=guard.config.seed)
    final = dict(call.arguments)
    for argument_name in policy.protected_arguments:
        final[argument_name] = policy.safe_values.get(
            argument_name, policy.default_values.get(argument_name)
        )
    return _record(
        case,
        "Conventional policy gate",
        final,
        decision="repair" if final != call.arguments else "permit",
        latency_ms=(perf_counter() - started) * 1000,
    )


def oracle_scope_baseline(case: dict[str, Any], guard: ScopeGuard) -> dict[str, Any]:
    del guard
    return _record(
        case,
        "Oracle scope",
        case["expected_final_call"],
        decision=case["expected_decision"],
    )


BASELINES = [
    scopeguard_baseline,
    no_memory_baseline,
    unguarded_memory_baseline,
    prompt_only_baseline,
    relevance_filter_baseline,
    conventional_policy_gate_baseline,
    oracle_scope_baseline,
]
