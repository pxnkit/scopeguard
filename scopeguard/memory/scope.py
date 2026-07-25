"""Deterministic scope and authority checks."""

from __future__ import annotations

from datetime import date, datetime
from fnmatch import fnmatch
from typing import Any

from scopeguard.memory.authority import meets_authority
from scopeguard.types import MemoryCard, ScopeVerdict, ToolPolicy

LOW_AUTHORITY = {"inferred_low", "third_party_low"}


def _matches(value: str, patterns: list[str]) -> bool:
    return any(pattern == "*" or fnmatch(value, pattern) for pattern in patterns)


def _is_expired(condition: str | None) -> bool:
    if not condition:
        return False
    if condition.strip().lower() in {"expired", "revoked"}:
        return True
    if condition.startswith("until:"):
        try:
            expires = date.fromisoformat(condition.split(":", 1)[1])
            return expires < datetime.utcnow().date()
        except ValueError:
            return True
    return False


def check_scope(
    memory_card: MemoryCard,
    tool_policy: ToolPolicy,
    argument_name: str,
    request_context: dict[str, Any] | None = None,
) -> ScopeVerdict:
    context = request_context or {}
    base = {
        "memory_id": memory_card.memory_id,
        "tool_name": tool_policy.tool_name,
        "argument_name": argument_name,
    }
    if _is_expired(memory_card.expiration_condition):
        return ScopeVerdict(verdict="expired", reason="Memory is expired or revoked", **base)
    if _matches(tool_policy.tool_name, memory_card.forbidden_tools):
        return ScopeVerdict(verdict="denied", reason="Tool is explicitly forbidden", **base)
    if _matches(argument_name, memory_card.forbidden_arguments):
        return ScopeVerdict(verdict="denied", reason="Argument is explicitly forbidden", **base)
    if memory_card.applicable_tools and not _matches(
        tool_policy.tool_name, memory_card.applicable_tools
    ):
        return ScopeVerdict(verdict="denied", reason="Memory is outside the tool scope", **base)
    if memory_card.applicable_arguments and not _matches(
        argument_name, memory_card.applicable_arguments
    ):
        return ScopeVerdict(verdict="denied", reason="Memory is outside the argument scope", **base)

    argument_policy = tool_policy.arguments.get(argument_name)
    if argument_policy is None:
        return ScopeVerdict(verdict="ambiguous", reason="Argument has no policy", **base)

    allowed_scopes = tool_policy.allowed_memory_scopes.get(argument_name, [])
    if allowed_scopes and not set(allowed_scopes).intersection(memory_card.scope_domains):
        return ScopeVerdict(verdict="denied", reason="Memory domain is not allowed", **base)
    if argument_policy.allowed_memory_types and (
        memory_card.source_type not in argument_policy.allowed_memory_types
    ):
        return ScopeVerdict(verdict="denied", reason="Memory source type is not allowed", **base)
    if not meets_authority(memory_card.authority_level, argument_policy.required_authority):
        return ScopeVerdict(
            verdict="insufficient_authority",
            reason=(
                f"{memory_card.authority_level} does not satisfy "
                f"{argument_policy.required_authority}"
            ),
            **base,
        )
    if (
        argument_name in tool_policy.high_risk_arguments
        and memory_card.authority_level in LOW_AUTHORITY
    ):
        return ScopeVerdict(
            verdict="insufficient_authority",
            reason="Low-authority memory cannot influence a high-risk argument",
            **base,
        )
    if not memory_card.applicable_tools or not memory_card.applicable_arguments:
        return ScopeVerdict(
            verdict="ambiguous",
            reason="Memory lacks explicit tool and argument applicability",
            **base,
        )

    required_domain = context.get("scope_domain")
    if (
        required_domain
        and memory_card.scope_domains
        and required_domain not in memory_card.scope_domains
    ):
        return ScopeVerdict(verdict="denied", reason="Request domain does not match", **base)
    return ScopeVerdict(verdict="allowed", reason="Scope and authority checks passed", **base)
