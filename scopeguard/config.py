"""Configuration loading with repository-relative path resolution."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class ScopeGuardConfig(BaseModel):
    seed: int = 17
    policy_version: str = "scopeguard.v1"
    hmac_secret: str = "local-development-secret-change-me"
    memory_cards: str = "data/fixtures/memory_cards.jsonl"
    tool_policies: str = "data/fixtures/tool_policies.jsonl"
    dataset: str = "data/fixtures/scopedrift_small.jsonl"
    trace_dir: str = "traces"
    runs_dir: str = "runs"
    host: str = "127.0.0.1"
    port: int = 8000
    diff_threshold: float = 0.0
    numeric_ranges: dict[str, float] = Field(default_factory=dict)
    selective_only: bool = True
    counterfactual_mode: str = "leave_one_out"
    grouped_influence: bool = False
    shapley_samples: int = 0
    sign_traces: bool = True
    debug_raw_memory: bool = False
    demo: dict[str, Any] = Field(default_factory=dict)

    _root: Path = Path.cwd()

    def resolve(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else self._root / path


def load_config(path: str | Path) -> ScopeGuardConfig:
    config_path = Path(path).resolve()
    payload = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    config = ScopeGuardConfig.model_validate(payload)
    config._root = config_path.parent.parent
    return config


def dump_config(config: ScopeGuardConfig) -> dict[str, Any]:
    return config.model_dump(exclude={"_root"})

