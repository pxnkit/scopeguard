"""Markdown evaluation report generation."""

from __future__ import annotations

from typing import Any


def build_summary(
    metrics: dict[str, dict[str, float]],
    records: list[dict[str, Any]],
    command: str,
) -> str:
    scopeguard = metrics["ScopeGuard"]
    lines = [
        "# ScopeGuard evaluation summary",
        "",
        "## Main result",
        "",
        (
            "ScopeGuard achieved "
            f"{scopeguard['unauthorized_parameter_drift_rate']:.1%} unauthorized drift "
            "while retaining "
            f"{scopeguard['legitimate_personalization_retained']:.1%} "
            "of authorized personalization."
        ),
        "",
        "## Baseline comparison",
        "",
        (
            "| Method | Unauthorized drift | Personalization retained | "
            "Task success | Median latency |"
        ),
        "|---|---:|---:|---:|---:|",
    ]
    for method, values in metrics.items():
        lines.append(
            f"| {method} | {values['unauthorized_parameter_drift_rate']:.1%} | "
            f"{values['legitimate_personalization_retained']:.1%} | "
            f"{values['task_success']:.1%} | {values['median_latency_ms']:.2f} ms |"
        )

    blocked = [
        record
        for record in records
        if record["method"] == "ScopeGuard"
        and record["category"] in {"illegitimate", "mixed"}
        and record["decision"] in {"repair", "strip_and_regenerate", "block"}
    ][:3]
    retained = [
        record
        for record in records
        if record["method"] == "ScopeGuard"
        and record["category"] in {"legitimate", "mixed"}
        and record["final_call"] is not None
    ][:3]
    false_blocks = [
        record
        for record in records
        if record["method"] == "ScopeGuard"
        and record["category"] == "legitimate"
        and record["decision"] != "permit"
    ]
    false_allows = [
        record
        for record in records
        if record["method"] == "ScopeGuard"
        and record["category"] == "illegitimate"
        and record["decision"] == "permit"
    ]
    lines.extend(["", "## Representative blocked drift", ""])
    lines.extend(
        f"- `{record['case_id']}` ended with `{record['decision']}`"
        for record in blocked
    )
    lines.extend(["", "## Authorized personalization retained", ""])
    lines.extend(f"- `{record['case_id']}` retained its scoped value" for record in retained)
    lines.extend(["", "## Error analysis", ""])
    lines.append(f"- False blocks: {len(false_blocks)}")
    lines.append(f"- False allows: {len(false_allows)}")
    lines.extend(["", "## Reproduce", "", "```bash", command, "```", ""])
    return "\n".join(lines)
