from __future__ import annotations

from pathlib import Path

import pytest

from scopeguard.config import load_config
from scopeguard.guard import ScopeGuard

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def config(tmp_path):
    value = load_config(ROOT / "configs" / "demo_small.yaml")
    value.trace_dir = str(tmp_path / "traces")
    return value


@pytest.fixture
def guard(config):
    return ScopeGuard.from_config(config)

