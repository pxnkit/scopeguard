"""Schema normalization for externally managed MCP tools."""

from __future__ import annotations

from typing import Any


class MCPToolAdapter:
    def normalize_schema(self, tool: dict[str, Any]) -> dict[str, Any]:
        return {
            "name": tool.get("name", "unknown"),
            "description": tool.get("description", ""),
            "input_schema": tool.get("inputSchema", tool.get("input_schema", {})),
        }

