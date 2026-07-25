"""FastAPI routes for guarding and inspecting calls."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from scopeguard.guard import ScopeGuard
from scopeguard.types import InfluenceTrace
from scopeguard.ui.dashboard import dashboard_html


class GuardRequest(BaseModel):
    user_request: str
    tool_name: str
    proposed_call: dict[str, Any] | None = None
    memory_ids: list[str] = Field(default_factory=list)
    mode: str = "simulated"
    request_context: dict[str, Any] = Field(default_factory=dict)


class VerifyRequest(BaseModel):
    trace_id: str | None = None
    trace: dict[str, Any] | None = None


def build_router(guard: ScopeGuard) -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "mode": "offline"}

    @router.post("/guard")
    def guard_call(payload: GuardRequest) -> dict[str, Any]:
        if payload.mode != "simulated":
            raise HTTPException(400, "Only simulated mode is available without an adapter")
        try:
            result = guard.guard(
                payload.user_request,
                payload.tool_name,
                payload.memory_ids,
                proposed_call=payload.proposed_call,
                request_context=payload.request_context,
            )
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc
        return {
            "decision": result.decision.decision_type,
            "final_call": (
                result.decision.final_call.arguments
                if result.decision.final_call
                else None
            ),
            "original_call": result.decision.original_call.arguments,
            "trace_id": result.trace.trace_id,
            "influence_edges": result.trace.influence_edges,
            "scope_verdicts": result.trace.scope_verdicts,
            "argument_diffs": result.trace.argument_diffs,
            "clarification_questions": result.decision.clarification_questions,
            "reason": result.decision.reason,
            "signature_valid": guard.signer.verify(result.trace),
            "latency_ms": result.trace.latency_ms,
        }

    @router.post("/trace/verify")
    def verify_trace(payload: VerifyRequest) -> dict[str, Any]:
        try:
            trace = (
                guard.trace_store.get(payload.trace_id)
                if payload.trace_id
                else InfluenceTrace.model_validate(payload.trace)
            )
        except (KeyError, ValueError) as exc:
            raise HTTPException(404, str(exc)) from exc
        return {"valid": guard.signer.verify(trace), "trace_id": trace.trace_id}

    @router.get("/traces")
    def list_traces(limit: int = 50) -> list[dict[str, Any]]:
        return [
            {
                "trace_id": trace.trace_id,
                "timestamp": trace.timestamp,
                "tool_name": trace.tool_name,
                "decision": trace.decision["decision_type"],
                "signature_valid": guard.signer.verify(trace),
            }
            for trace in guard.trace_store.list(limit=min(max(limit, 1), 250))
        ]

    @router.get("/traces/{trace_id}")
    def get_trace(trace_id: str) -> dict[str, Any]:
        try:
            trace = guard.trace_store.get(trace_id)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc
        payload = trace.model_dump(mode="json")
        payload["signature_valid"] = guard.signer.verify(trace)
        return payload

    @router.get("/ui", response_class=HTMLResponse)
    def ui() -> str:
        return dashboard_html()

    return router

