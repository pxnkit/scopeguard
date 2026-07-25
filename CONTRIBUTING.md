# Contributing

ScopeGuard welcomes focused contributions that improve correctness, auditability, evaluation quality, or integration boundaries.

## Development setup

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
pytest
```

## Pull request expectations

- Add tests for every behavior change
- Keep the default path deterministic and offline
- Do not add external datasets or paper artifacts
- Redact raw memory content from persisted traces
- Update method or policy documentation when contracts change
- Keep fixtures synthetic and document their intended failure mode

## Design review

Changes to authority ordering, protected argument defaults, trace canonicalization, or enforcement precedence require an explicit rationale in the pull request.

