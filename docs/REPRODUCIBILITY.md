# Reproducibility

## Environment

- Python 3.10 or newer
- CPU execution
- no GPU
- no API key
- no network access during tests

## Determinism

The default seed is `17`. The simulated agent uses fixed argument defaults and deterministic memory transformations.

## Commands

```bash
python -m pip install -e ".[dev]"
pytest
python -m scopeguard.demo --config configs/demo_small.yaml
python -m scopeguard.evaluate --config configs/eval_small.yaml
python -m scopeguard.proxy --config configs/proxy_local.yaml
```

## Evaluation artifacts

Each run creates:

```text
runs/<timestamp>/
  config.yaml
  metrics.json
  cases.jsonl
  traces.jsonl
  summary.md
  plots/
```

The saved configuration, deterministic seed, fixture identifiers, policy version, and signed traces support replay.

## Expected sanity targets

- lower unauthorized drift than unguarded memory
- higher personalization retention than no memory
- better mixed-scope utility than coarse relevance filtering
- 100 percent signature verification
- median simulator latency below one second

These targets apply only to the included fixtures.

