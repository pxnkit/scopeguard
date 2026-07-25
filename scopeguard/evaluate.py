"""Offline benchmark runner."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from scopeguard.config import dump_config, load_config
from scopeguard.evaluation.baselines import BASELINES
from scopeguard.evaluation.datasets import load_cases
from scopeguard.evaluation.metrics import compute_metrics
from scopeguard.evaluation.plots import write_plots
from scopeguard.evaluation.reports import build_summary
from scopeguard.guard import ScopeGuard
from scopeguard.traces.store import TraceStore


def run_evaluation(config_path: str | Path) -> Path:
    config = load_config(config_path)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = config.resolve(config.runs_dir) / timestamp
    run_dir.mkdir(parents=True, exist_ok=False)
    guard = ScopeGuard.from_config(config)
    guard.trace_store = TraceStore(run_dir)
    cases = load_cases(config.resolve(config.dataset))
    records: list[dict] = []
    for case in cases:
        for baseline in BASELINES:
            records.append(baseline(case, guard))

    metrics = compute_metrics(cases, records)
    (run_dir / "config.yaml").write_text(
        yaml.safe_dump(dump_config(config), sort_keys=True),
        encoding="utf-8",
    )
    (run_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    with (run_dir / "cases.jsonl").open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps({k: v for k, v in record.items() if k != "trace"}) + "\n")
    with (run_dir / "traces.jsonl").open("w", encoding="utf-8") as stream:
        for record in records:
            if record.get("trace"):
                stream.write(json.dumps(record["trace"]) + "\n")
    summary = build_summary(
        metrics,
        records,
        "python -m scopeguard.evaluate --config configs/eval_small.yaml",
    )
    (run_dir / "summary.md").write_text(summary, encoding="utf-8")
    write_plots(metrics, run_dir / "plots")
    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ScopeGuard")
    parser.add_argument("--config", default="configs/eval_small.yaml")
    args = parser.parse_args()
    run_dir = run_evaluation(args.config)
    try:
        from rich.console import Console

        Console().print(f"[green]Evaluation complete[/green] {run_dir}")
    except ImportError:
        print(f"Evaluation complete {run_dir}")


if __name__ == "__main__":
    main()
