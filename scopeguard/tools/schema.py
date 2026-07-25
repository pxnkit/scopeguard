"""JSON schema helpers for fixed-schema tools."""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator


def validate_tool_arguments(schema: dict[str, Any], arguments: dict[str, Any]) -> list[str]:
    validator = Draft202012Validator(schema)
    return [error.message for error in sorted(validator.iter_errors(arguments), key=str)]

