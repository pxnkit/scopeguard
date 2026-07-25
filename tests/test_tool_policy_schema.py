from __future__ import annotations

import pytest
from pydantic import ValidationError

from scopeguard.types import ToolPolicy


def test_tool_policy_has_protected_argument_contract(guard):
    policy = guard.tool_registry.get("github.create_repository")
    assert policy.arguments["visibility"].is_protected
    assert policy.safe_values["visibility"] == "private"


def test_tool_policy_rejects_unknown_argument_reference(guard):
    payload = guard.tool_registry.get("github.create_repository").model_dump()
    payload["protected_arguments"]["unknown"] = {"reason": "invalid"}
    with pytest.raises(ValidationError):
        ToolPolicy.model_validate(payload)

