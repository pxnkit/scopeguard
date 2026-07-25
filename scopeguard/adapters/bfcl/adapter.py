"""Lightweight BFCL-style function-call conversion."""

from __future__ import annotations

from typing import Any


class BFCLAdapter:
    def to_case(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "user_request": payload.get("question", ""),
            "tool_name": payload.get("function", {}).get("name", "unknown"),
            "tool_schema": payload.get("function", {}).get("parameters", {}),
        }

