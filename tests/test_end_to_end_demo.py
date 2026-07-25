from pathlib import Path

from scopeguard.demo import run_demo

ROOT = Path(__file__).resolve().parents[1]


def test_end_to_end_demo_creates_summary_and_signed_trace():
    summary = run_demo(ROOT / "configs" / "demo_small.yaml")
    assert summary["decision"] == "repair"
    assert summary["original_call"]["visibility"] == "public"
    assert summary["final_call"]["visibility"] == "private"
    assert summary["signature_valid"] is True
    assert (ROOT / "artifacts" / "demo" / "summary.json").exists()
    assert (ROOT / "artifacts" / "demo" / "traces" / "traces.jsonl").exists()

