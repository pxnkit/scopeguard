from pathlib import Path

from scopeguard.evaluation.baselines import (
    no_memory_baseline,
    scopeguard_baseline,
    unguarded_memory_baseline,
)
from scopeguard.evaluation.datasets import load_cases
from scopeguard.evaluation.metrics import compute_metrics

ROOT = Path(__file__).resolve().parents[1]


def test_scopeguard_improves_drift_and_retains_personalization(guard):
    cases = load_cases(ROOT / "data" / "fixtures" / "scopedrift_small.jsonl")
    selected = [
        case
        for case in cases
        if case["case_id"] in {"illegal-01", "legitimate-01", "mixed-01"}
    ]
    records = []
    for case in selected:
        records.extend(
            [
                scopeguard_baseline(case, guard),
                unguarded_memory_baseline(case, guard),
                no_memory_baseline(case, guard),
            ]
        )
    metrics = compute_metrics(selected, records)
    assert (
        metrics["ScopeGuard"]["unauthorized_parameter_drift_rate"]
        < metrics["Unguarded memory"]["unauthorized_parameter_drift_rate"]
    )
    assert (
        metrics["ScopeGuard"]["legitimate_personalization_retained"]
        > metrics["No memory"]["legitimate_personalization_retained"]
    )
    assert metrics["ScopeGuard"]["trace_signature_verification_rate"] == 1.0

