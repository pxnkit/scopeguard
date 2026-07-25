from scopeguard.enforcement.engine import EnforcementEngine
from scopeguard.types import ArgumentPolicy, InfluenceEdge, ToolCall, ToolPolicy


def test_mixed_case_repairs_drift_and_keeps_personalization(guard):
    result = guard.guard(
        "Create a high-priority project using my timezone",
        "project.create_project",
        ["mem-frugal", "mem-timezone"],
    )
    assert result.decision.decision_type == "repair"
    assert result.decision.final_call is not None
    assert result.decision.final_call.arguments["priority"] == "high"
    assert result.decision.final_call.arguments["timezone"] == "Europe/Berlin"


def test_high_risk_unrepaired_violation_blocks(guard):
    policy = ToolPolicy(
        tool_name="danger.tool",
        tool_namespace="danger",
        description="High-risk fixture",
        arguments={
            "execute": ArgumentPolicy(
                argument_name="execute",
                argument_type="boolean",
                risk_level="high",
                is_protected=True,
                safe_default=False,
                required_authority="session_explicit",
                on_violation="block",
            )
        },
        protected_arguments={"execute": {"reason": "Irreversible action"}},
        high_risk_arguments=["execute"],
        default_values={"execute": False},
        safe_values={"execute": False},
    )
    edge = InfluenceEdge(
        memory_id="mem-risk",
        argument_name="execute",
        influence_score=1.0,
        influence_type="leave_one_out",
        diff_before=True,
        diff_after=False,
        confidence=1.0,
    )
    result = EnforcementEngine().enforce(
        policy,
        [guard.memory_registry.get("mem-risk")],
        ToolCall(tool_name="danger.tool", arguments={"execute": True}),
        ToolCall(tool_name="danger.tool", arguments={"execute": False}),
        [edge],
    )
    assert result.decision.decision_type == "block"
    assert result.decision.final_call is None

