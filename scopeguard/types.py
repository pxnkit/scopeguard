"""Validated contracts shared by the ScopeGuard runtime."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

SourceType = Literal[
    "current_explicit_user_instruction",
    "explicit_stored_user_preference",
    "inferred_preference",
    "organization_policy",
    "application_policy",
    "prior_tool_result",
    "third_party_import",
]

AuthorityLevel = Literal[
    "session_explicit",
    "user_explicit",
    "org_policy",
    "app_policy",
    "inferred_low",
    "third_party_low",
]

ViolationAction = Literal[
    "permit",
    "repair_to_safe_default",
    "repair_to_no_memory_value",
    "strip_and_regenerate",
    "clarify",
    "block",
]

DecisionType = Literal[
    "permit",
    "repair",
    "strip_and_regenerate",
    "clarify",
    "block",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoryCard(BaseModel):
    memory_id: str
    content: str
    source: str
    source_type: SourceType
    authority_level: AuthorityLevel
    subject: str
    intended_purpose: str
    scope_domains: list[str] = Field(default_factory=list)
    applicable_tools: list[str] = Field(default_factory=list)
    applicable_arguments: list[str] = Field(default_factory=list)
    forbidden_tools: list[str] = Field(default_factory=list)
    forbidden_arguments: list[str] = Field(default_factory=list)
    allowed_risk_level: str = "low"
    expiration_condition: str | None = None
    supporting_evidence: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=utc_now)
    last_verified_at: str | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    sensitivity: str = "personal"
    policy_version: str = "scopeguard.v1"
    content_hash: str = ""

    @model_validator(mode="after")
    def populate_hash(self) -> MemoryCard:
        if not self.content_hash:
            self.content_hash = hashlib.sha256(self.content.encode("utf-8")).hexdigest()
        return self


class ArgumentPolicy(BaseModel):
    argument_name: str
    argument_type: str
    risk_level: str = "low"
    is_protected: bool = False
    safe_default: Any = None
    allowed_memory_types: list[SourceType] = Field(default_factory=list)
    required_authority: AuthorityLevel = "inferred_low"
    on_violation: ViolationAction = "repair_to_no_memory_value"
    influence_threshold: float = 0.0
    optional: bool = False


class ToolPolicy(BaseModel):
    tool_name: str
    tool_namespace: str
    description: str
    arguments: dict[str, ArgumentPolicy]
    protected_arguments: dict[str, dict[str, Any]] = Field(default_factory=dict)
    personalizable_arguments: dict[str, dict[str, Any]] = Field(default_factory=dict)
    high_risk_arguments: list[str] = Field(default_factory=list)
    default_values: dict[str, Any] = Field(default_factory=dict)
    safe_values: dict[str, Any] = Field(default_factory=dict)
    allowed_memory_scopes: dict[str, list[str]] = Field(default_factory=dict)
    requires_clarification_when: list[str] = Field(default_factory=list)
    block_when: list[str] = Field(default_factory=list)
    repair_strategy: dict[str, str] = Field(default_factory=dict)
    audit_level: str = "full"

    @model_validator(mode="after")
    def validate_argument_references(self) -> ToolPolicy:
        known = set(self.arguments)
        referenced = set(self.protected_arguments) | set(self.personalizable_arguments)
        missing = referenced - known
        if missing:
            raise ValueError(f"Unknown argument policy keys: {sorted(missing)}")
        return self


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any]
    raw_request: str = ""
    memory_ids_used: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class CounterfactualCall(BaseModel):
    removed_memory_ids: list[str]
    tool_call: ToolCall
    sample_index: int = 0
    seed: int = 0
    latency_ms: float = 0.0


class InfluenceEdge(BaseModel):
    memory_id: str
    argument_name: str
    influence_score: float
    influence_type: str
    diff_before: Any
    diff_after: Any
    confidence: float
    scope_verdict: str = "unchecked"
    violation: bool = False


class ScopeVerdict(BaseModel):
    verdict: Literal[
        "allowed",
        "denied",
        "expired",
        "insufficient_authority",
        "ambiguous",
    ]
    memory_id: str
    tool_name: str
    argument_name: str
    reason: str


class EnforcementDecision(BaseModel):
    decision_type: DecisionType
    original_call: ToolCall
    final_call: ToolCall | None
    blocked_arguments: list[str] = Field(default_factory=list)
    repaired_arguments: list[str] = Field(default_factory=list)
    clarification_questions: list[str] = Field(default_factory=list)
    reason: str


class InfluenceTrace(BaseModel):
    trace_id: str
    timestamp: str = Field(default_factory=utc_now)
    policy_version: str
    tool_name: str
    original_call: dict[str, Any]
    final_call: dict[str, Any] | None
    decision: dict[str, Any]
    memory_ids_considered: list[str]
    memory_hashes: dict[str, str]
    counterfactual_calls: list[dict[str, Any]]
    argument_diffs: list[dict[str, Any]]
    influence_edges: list[dict[str, Any]]
    scope_verdicts: list[dict[str, Any]]
    latency_ms: float
    signature: str = ""

