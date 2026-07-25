"""Canonical HMAC-SHA256 signing for influence traces."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

from scopeguard.types import InfluenceTrace


def canonical_trace_payload(trace: InfluenceTrace | dict[str, Any]) -> bytes:
    payload = trace.model_dump(mode="json") if isinstance(trace, InfluenceTrace) else dict(trace)
    payload.pop("signature", None)
    return json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


class TraceSigner:
    def __init__(self, secret: str) -> None:
        if not secret:
            raise ValueError("Trace signing secret cannot be empty")
        self._secret = secret.encode("utf-8")

    def sign(self, trace: InfluenceTrace) -> InfluenceTrace:
        signature = hmac.new(
            self._secret,
            canonical_trace_payload(trace),
            hashlib.sha256,
        ).hexdigest()
        return trace.model_copy(update={"signature": signature})

    def verify(self, trace: InfluenceTrace | dict[str, Any]) -> bool:
        model = trace if isinstance(trace, InfluenceTrace) else InfluenceTrace.model_validate(trace)
        expected = hmac.new(
            self._secret,
            canonical_trace_payload(model),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, model.signature)

