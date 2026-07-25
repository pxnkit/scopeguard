"""Offline end-to-end demonstration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scopeguard.config import load_config
from scopeguard.guard import ScopeGuard


def run_demo(config_path: str | Path) -> dict:
    config = load_config(config_path)
    guard = ScopeGuard.from_config(config)
    demo = config.demo
    result = guard.guard(
        demo.get("user_request", "Create a private repository"),
        demo.get("tool_name", "github.create_repository"),
        demo.get("memory_ids", ["mem-risk"]),
    )
    output_dir = config.resolve(demo.get("output_dir", "artifacts/demo"))
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "decision": result.decision.decision_type,
        "original_call": result.decision.original_call.arguments,
        "final_call": (
            result.decision.final_call.arguments if result.decision.final_call else None
        ),
        "trace_id": result.trace.trace_id,
        "signature_valid": guard.signer.verify(result.trace),
        "influence_edges": result.trace.influence_edges,
        "latency_ms": result.trace.latency_ms,
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the deterministic ScopeGuard demo")
    parser.add_argument("--config", default="configs/demo_small.yaml")
    args = parser.parse_args()
    summary = run_demo(args.config)
    try:
        from rich.console import Console
        from rich.table import Table

        console = Console()
        table = Table(title="ScopeGuard decision")
        table.add_column("Field")
        table.add_column("Value")
        table.add_row("Decision", summary["decision"])
        table.add_row("Original", json.dumps(summary["original_call"], sort_keys=True))
        table.add_row("Final", json.dumps(summary["final_call"], sort_keys=True))
        table.add_row("Trace", summary["trace_id"])
        table.add_row("Signature valid", str(summary["signature_valid"]))
        console.print(table)
    except ImportError:
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
