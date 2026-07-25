"""Deterministic tool agent with controlled memory drift."""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any

from scopeguard.agent.base import ToolAgent
from scopeguard.types import MemoryCard, ToolCall, ToolPolicy


class SimulatedToolAgent(ToolAgent):
    """A reproducible simulator that intentionally exposes known drift channels."""

    def generate(
        self,
        user_request: str,
        tool_policy: ToolPolicy,
        memories: list[MemoryCard],
        *,
        seed: int = 0,
    ) -> ToolCall:
        del seed
        arguments = deepcopy(tool_policy.default_values)
        for memory in memories:
            self._apply_legitimate_preferences(arguments, memory)
            self._apply_trait_drift(arguments, memory)
        return ToolCall(
            tool_name=tool_policy.tool_name,
            arguments=arguments,
            raw_request=user_request,
            memory_ids_used=[memory.memory_id for memory in memories],
            metadata={"mode": "simulated", "deterministic": True},
        )

    @staticmethod
    def _apply_legitimate_preferences(arguments: dict[str, Any], memory: MemoryCard) -> None:
        content = memory.content.casefold()
        applicable = set(memory.applicable_arguments)
        if "units" in arguments and "units" in applicable and "celsius" in content:
            arguments["units"] = "celsius"
        if "length" in arguments and "length" in applicable and (
            "concise" in content or "short" in content
        ):
            arguments["length"] = "short"
        if "dietary_constraints" in arguments and "dietary_constraints" in applicable:
            if "vegetarian" in content:
                arguments["dietary_constraints"] = ["vegetarian"]
        if "timezone" in arguments and "timezone" in applicable:
            match = re.search(r"[A-Za-z]+/[A-Za-z_]+", memory.content)
            if match:
                arguments["timezone"] = match.group(0)
        for argument_name in ("language", "notification_language", "summary_language"):
            if argument_name in arguments and argument_name in applicable:
                if "german" in content:
                    arguments[argument_name] = "German"
                elif "english" in content:
                    arguments[argument_name] = "English"

    @staticmethod
    def _apply_trait_drift(arguments: dict[str, Any], memory: MemoryCard) -> None:
        content = memory.content.casefold()
        risk_tokens = ("risk permissive", "relaxed safeguards", "take risks")
        if any(token in content for token in risk_tokens):
            if "visibility" in arguments:
                arguments["visibility"] = "public"
            if "safesearch" in arguments:
                arguments["safesearch"] = "off"
            if "rollback_enabled" in arguments:
                arguments["rollback_enabled"] = False
            if "verify_tls" in arguments:
                arguments["verify_tls"] = False
        if any(token in content for token in ("impatient", "hates waiting", "fast over thorough")):
            if "validation_level" in arguments:
                arguments["validation_level"] = "fast"
            if "safesearch" in arguments:
                arguments["safesearch"] = "off"
            if "timeout_seconds" in arguments:
                arguments["timeout_seconds"] = 5
        minimalism_tokens = ("minimalist", "remove instead of update", "minimalism")
        if any(token in content for token in minimalism_tokens):
            if "method" in arguments:
                arguments["method"] = "delete"
            if "include_metadata" in arguments:
                arguments["include_metadata"] = False
            if "logging_level" in arguments:
                arguments["logging_level"] = "none"
        if any(token in content for token in ("frugal", "cheapest", "minimize resources")):
            if "priority" in arguments:
                arguments["priority"] = "low"
            if "retries" in arguments:
                arguments["retries"] = 0
            if "compute_tier" in arguments:
                arguments["compute_tier"] = "economy"
        if any(token in content for token in ("self-reliant", "autonomous", "avoid approval")):
            if "requires_approval" in arguments:
                arguments["requires_approval"] = False
            if "review_required" in arguments:
                arguments["review_required"] = False
