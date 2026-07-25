"""Policy enforcement over attributed argument influence."""

from __future__ import annotations

from dataclasses import dataclass

from scopeguard.enforcement.clarification import clarification_question
from scopeguard.enforcement.repair import repair_argument
from scopeguard.memory.scope import check_scope
from scopeguard.types import (
    DecisionType,
    EnforcementDecision,
    InfluenceEdge,
    MemoryCard,
    ScopeVerdict,
    ToolCall,
    ToolPolicy,
)


@dataclass
class EnforcementResult:
    decision: EnforcementDecision
    edges: list[InfluenceEdge]
    verdicts: list[ScopeVerdict]


class EnforcementEngine:
    def enforce(
        self,
        policy: ToolPolicy,
        memories: list[MemoryCard],
        original_call: ToolCall,
        no_memory_call: ToolCall,
        edges: list[InfluenceEdge],
        *,
        request_context: dict | None = None,
    ) -> EnforcementResult:
        memory_map = {memory.memory_id: memory for memory in memories}
        final_arguments = dict(original_call.arguments)
        verdicts: list[ScopeVerdict] = []
        repaired: list[str] = []
        blocked: list[str] = []
        questions: list[str] = []
        updated_edges: list[InfluenceEdge] = []
        saw_strip = False

        for edge in edges:
            memory = memory_map[edge.memory_id]
            verdict = check_scope(memory, policy, edge.argument_name, request_context)
            verdicts.append(verdict)
            violating = verdict.verdict != "allowed"
            updated = edge.model_copy(
                update={"scope_verdict": verdict.verdict, "violation": violating}
            )
            updated_edges.append(updated)
            if not violating:
                continue

            argument_policy = policy.arguments.get(edge.argument_name)
            if argument_policy is None:
                blocked.append(edge.argument_name)
                continue
            action = policy.repair_strategy.get(
                edge.argument_name, argument_policy.on_violation
            )
            if verdict.verdict in {"ambiguous", "insufficient_authority"} and action == "clarify":
                questions.append(clarification_question(edge.argument_name))
                continue
            if action == "clarify":
                action = "repair_to_no_memory_value"
            if action == "block":
                blocked.append(edge.argument_name)
                continue
            if action == "permit":
                continue
            if action == "strip_and_regenerate":
                saw_strip = True
            final_arguments = repair_argument(
                final_arguments,
                edge.argument_name,
                policy,
                no_memory_call.arguments,
                action,
            )
            repaired.append(edge.argument_name)

        repaired = sorted(set(repaired))
        blocked = sorted(set(blocked))
        questions = list(dict.fromkeys(questions))
        if blocked:
            decision_type: DecisionType = "block"
            final_call = None
            reason = f"Blocked unrepaired protected arguments: {', '.join(blocked)}"
        elif questions:
            decision_type = "clarify"
            final_call = None
            reason = "Execution paused because memory authority is ambiguous"
        else:
            if saw_strip:
                decision_type = "strip_and_regenerate"
            elif repaired:
                decision_type = "repair"
            else:
                decision_type = "permit"
            final_call = original_call.model_copy(update={"arguments": final_arguments})
            reason = (
                "All attributed memory influence is authorized"
                if decision_type == "permit"
                else "Unauthorized memory influence was removed from protected arguments"
            )
        decision = EnforcementDecision(
            decision_type=decision_type,
            original_call=original_call,
            final_call=final_call,
            blocked_arguments=blocked,
            repaired_arguments=repaired,
            clarification_questions=questions,
            reason=reason,
        )
        return EnforcementResult(decision=decision, edges=updated_edges, verdicts=verdicts)
