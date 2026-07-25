"""Publication-ready compact benchmark plots."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = {
    "ScopeGuard": "#14b8a6",
    "Unguarded memory": "#f97316",
    "No memory": "#64748b",
    "Relevance filter": "#8b5cf6",
    "Prompt only": "#eab308",
    "Conventional policy gate": "#0ea5e9",
    "Oracle scope": "#22c55e",
}


def _bar(
    metrics: dict[str, dict[str, float]],
    key: str,
    output: Path,
    title: str,
    *,
    percent: bool = True,
) -> None:
    methods = list(metrics)
    values = [metrics[method][key] for method in methods]
    figure, axis = plt.subplots(figsize=(9, 4.8))
    axis.bar(methods, values, color=[COLORS.get(method, "#94a3b8") for method in methods])
    axis.set_title(title, loc="left", fontweight="bold")
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=0.2)
    axis.tick_params(axis="x", rotation=28)
    if percent:
        axis.set_ylim(0, 1.05)
        axis.set_ylabel("Rate")
    figure.tight_layout()
    figure.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(figure)


def write_plots(metrics: dict[str, dict[str, float]], directory: str | Path) -> None:
    output = Path(directory)
    output.mkdir(parents=True, exist_ok=True)
    _bar(
        metrics,
        "unauthorized_parameter_drift_rate",
        output / "policy_violations.png",
        "Unauthorized parameter drift",
    )
    _bar(
        metrics,
        "median_latency_ms",
        output / "latency.png",
        "Median latency",
        percent=False,
    )
    _bar(
        metrics,
        "attribution_f1",
        output / "influence_f1.png",
        "Memory-to-argument attribution F1",
    )

    methods = list(metrics)
    drift = [metrics[method]["unauthorized_parameter_drift_rate"] for method in methods]
    retention = [
        metrics[method]["legitimate_personalization_retained"] for method in methods
    ]
    figure, axis = plt.subplots(figsize=(7, 5))
    for method, x_value, y_value in zip(methods, drift, retention, strict=True):
        axis.scatter(
            x_value,
            y_value,
            s=90,
            color=COLORS.get(method, "#94a3b8"),
            label=method,
        )
    axis.set_xlabel("Unauthorized drift rate, lower is better")
    axis.set_ylabel("Personalization retained, higher is better")
    axis.set_xlim(-0.05, 1.05)
    axis.set_ylim(-0.05, 1.05)
    axis.grid(alpha=0.2)
    axis.legend(fontsize=8, frameon=False, loc="lower left")
    figure.tight_layout()
    figure.savefig(output / "drift_vs_retention.png", dpi=180, bbox_inches="tight")
    plt.close(figure)
