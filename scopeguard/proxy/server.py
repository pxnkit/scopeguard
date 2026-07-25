"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from scopeguard.config import ScopeGuardConfig
from scopeguard.guard import ScopeGuard
from scopeguard.proxy.middleware import RequestTimingMiddleware
from scopeguard.proxy.routes import build_router


def create_app(config: ScopeGuardConfig) -> FastAPI:
    guard = ScopeGuard.from_config(config)
    app = FastAPI(
        title="ScopeGuard proxy",
        version="0.1.0",
        description="Argument-level memory influence enforcement for tool calls",
    )
    app.add_middleware(RequestTimingMiddleware)
    app.include_router(build_router(guard))
    app.state.scopeguard = guard
    return app

