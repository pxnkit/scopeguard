"""Append-only JSONL trace store."""

from __future__ import annotations

import builtins
import json
from pathlib import Path

from scopeguard.types import InfluenceTrace


class TraceStore:
    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.path = self.directory / "traces.jsonl"

    def append(self, trace: InfluenceTrace) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(trace.model_dump_json() + "\n")

    def list(self, limit: int = 100) -> builtins.list[InfluenceTrace]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return [InfluenceTrace.model_validate_json(line) for line in lines[-limit:]][::-1]

    def get(self, trace_id: str) -> InfluenceTrace:
        for trace in self.list(limit=10000):
            if trace.trace_id == trace_id:
                return trace
        raise KeyError(f"Unknown trace_id: {trace_id}")

    def export(self) -> builtins.list[dict]:
        return [json.loads(trace.model_dump_json()) for trace in self.list(limit=10000)]
