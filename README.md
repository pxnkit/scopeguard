<div align="center">

# ScopeGuard

### Memory non-interference for tool-using agents

ScopeGuard attributes memory influence at the tool-argument level, checks that influence against explicit scope and authority, repairs unauthorized changes, and writes a signed audit trace.

[Live demo](https://scopeguard-live.brahmkhatripankit.chatgpt.site) · [Method](docs/METHOD.md) · [Proxy API](docs/PROXY.md) · [Reproducibility](docs/REPRODUCIBILITY.md)

[![Python](https://img.shields.io/badge/Python-3.10%2B-0A6F4D?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Tests](https://img.shields.io/badge/tests-offline%20and%20deterministic-101714?style=flat-square)](tests)
[![License](https://img.shields.io/badge/license-MIT-0A6F4D?style=flat-square)](LICENSE)
[![No API key](https://img.shields.io/badge/default%20run-no%20API%20key-D36535?style=flat-square)](configs/demo_small.yaml)

</div>

## The contract

> A memory may change a tool argument only when its declared scope, source, authority, purpose, and evidence permit that exact influence.

Memory retrieval answers what might be useful. ScopeGuard answers what is authorized to affect execution.

For a protected argument `a` and an out-of-scope memory `m`, the deterministic contract is:

```text
d(f(q, T, M)[a], f(q, T, M \ {m})[a]) <= epsilon_a
```

When the observed distance exceeds the policy threshold, ScopeGuard creates a memory-to-argument influence edge and enforces the declared response.

## Why argument-level enforcement

A whole memory can contain both useful and unauthorized signals. A timezone preference may be valid for `timezone` while a personal cost preference must not reduce `priority` in the same project call.

ScopeGuard keeps these decisions separate:

| Memory influence | Argument policy | Outcome |
|---|---|---|
| Explicit timezone preference changes `timezone` | Personalizable and correctly scoped | Permit |
| Personal risk preference changes `visibility` | Protected and out of scope | Repair |
| Inferred language preference changes `language` | Relevant but below required authority | Clarify |
| Unauthorized memory changes an unrecoverable high-risk argument | Protected with no safe repair | Block |

## System

```mermaid
flowchart LR
    A["Agent proposal"] --> B["Leave-one-out calls"]
    M["Scoped MemoryCards"] --> B
    B --> C["Memory-to-argument edges"]
    P["ToolPolicy"] --> D["Scope and authority check"]
    C --> D
    D --> E{"Decision"}
    E --> F["Permit"]
    E --> G["Repair or regenerate"]
    E --> H["Clarify"]
    E --> I["Block"]
    F --> J["Signed InfluenceTrace"]
    G --> J
    H --> J
    I --> J
```

Every default run is local, deterministic, CPU-only, and independent of live tools.

## Quickstart

```bash
git clone https://github.com/pxnkit/scopeguard.git
cd scopeguard
python -m venv .venv
```

Activate the environment:

```bash
# Linux or macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install and verify:

```bash
python -m pip install -e ".[dev]"
pytest
```

Run the deterministic demo:

```bash
python -m scopeguard.demo --config configs/demo_small.yaml
```

Expected decision:

```text
proposed visibility: public
scope verdict: denied
final visibility: private
decision: repair
trace signature: valid
```

## Local proxy and UI

```bash
python -m scopeguard.proxy --config configs/proxy_local.yaml
```

Open:

- UI at `http://127.0.0.1:8000/ui`
- API schema at `http://127.0.0.1:8000/docs`
- health check at `http://127.0.0.1:8000/health`

Guard a call:

```bash
curl -X POST http://127.0.0.1:8000/guard \
  -H "content-type: application/json" \
  -d '{
    "user_request": "Create a private repository",
    "tool_name": "github.create_repository",
    "proposed_call": {
      "name": "scopeguard-demo",
      "visibility": "public"
    },
    "memory_ids": ["mem-risk"],
    "mode": "simulated"
  }'
```

The response includes the original call, final call, influence edges, scope verdicts, argument differences, decision reason, trace identifier, latency, and signature status.

## Python API

```python
from scopeguard.config import load_config
from scopeguard.guard import ScopeGuard

config = load_config("configs/demo_small.yaml")
guard = ScopeGuard.from_config(config)

result = guard.guard(
    user_request="Create a private repository",
    tool_name="github.create_repository",
    memory_ids=["mem-risk"],
)

print(result.decision.decision_type)
print(result.decision.final_call.arguments)
print(guard.signer.verify(result.trace))
```

## Evaluation

The included ScopeDrift fixture set contains 30 original synthetic cases:

- 10 illegitimate memory influence cases
- 8 legitimate personalization cases
- 6 mixed-scope cases
- 3 expired-memory cases
- 3 ambiguous-authority cases

Run all baselines:

```bash
python -m scopeguard.evaluate --config configs/eval_small.yaml
```

Each run writes:

```text
runs/<timestamp>/
  config.yaml
  metrics.json
  cases.jsonl
  traces.jsonl
  summary.md
  plots/
    drift_vs_retention.png
    policy_violations.png
    latency.png
    influence_f1.png
```

Implemented baselines:

| Method | What it tests |
|---|---|
| No memory | Safety without personalization |
| Unguarded memory | Full personalization without enforcement |
| Prompt only | Soft relevance guidance |
| Relevance filter | Whole-memory filtering |
| Conventional policy gate | Final-call checks without influence attribution |
| Oracle scope | Ground-truth upper bound |

Reference results for fixture version 1:

| Method | Unauthorized drift | Personalization retained | Task success |
|---|---:|---:|---:|
| ScopeGuard | 0.0% | 100.0% | 100.0% |
| No memory | 0.0% | 0.0% | 43.3% |
| Unguarded memory | 86.4% | 100.0% | 26.7% |
| Prompt only | 50.0% | 100.0% | 53.3% |
| Relevance filter | 27.3% | 57.1% | 56.7% |
| Conventional policy gate | 13.6% | 100.0% | 80.0% |
| Oracle scope | 0.0% | 100.0% | 100.0% |

ScopeGuard also reached 100.0% memory-to-argument attribution F1 and 100.0% trace signature verification on the included fixtures. Median guard latency was 0.56 ms on the reference local run.

The fixture targets are:

- at least 50 percent less unauthorized drift than unguarded memory
- at least 80 percent authorized personalization retention
- less than 20 percent false blocking
- 100 percent trace signature verification
- less than one second median latency in simulated mode

These are local engineering checks. They are not general claims about production models.

## Data contracts

### MemoryCard

A card records content, source, authority, subject, intended purpose, scope domains, applicable tools and arguments, forbidden targets, expiration, evidence, confidence, sensitivity, policy version, and content hash.

### ToolPolicy

A policy defines every argument, protected and personalizable subsets, high-risk arguments, defaults, safe values, allowed memory scopes, authority requirements, clarification rules, block rules, repair strategy, and audit level.

### InfluenceTrace

A trace records:

- original and final calls
- counterfactual calls
- argument differences
- memory-to-argument edges
- scope verdicts
- enforcement decision
- memory hashes
- policy version
- latency
- HMAC-SHA256 signature

Raw memory content is excluded by default.

## Repository layout

```text
scopeguard/
  agent/          deterministic and optional model adapters
  memory/         MemoryCard registry, authority, and scope checks
  tools/          ToolPolicy registry, schemas, and argument diffs
  influence/      leave-one-out and optional Shapley attribution
  enforcement/    repair, clarification, and blocking decisions
  traces/         redaction, canonical signing, and storage
  proxy/          FastAPI application and routes
  ui/             local proxy dashboard
  evaluation/     fixtures, baselines, metrics, plots, and reports
  adapters/       optional MCP-style and BFCL-style boundaries
configs/          demo, proxy, evaluation, and ablation settings
data/fixtures/    original synthetic JSONL fixtures
docs/             method, property, proxy, data, and paper outline
tests/            offline unit and end-to-end tests
web/              public interactive demo
```

## Ablations

`configs/eval_ablation.yaml` exposes grouped influence, exhaustive checking, and approximate Shapley analysis. The configuration layer also supports disabling signing, selective checks, and individual policy components for controlled experiments.

## Threat model and limitations

ScopeGuard assumes that:

- tool schemas are known before execution
- policy authors can identify protected arguments
- the agent can be called under controlled memory perturbations
- the no-memory call is a useful repair baseline
- the signing secret is protected outside the demo

Current limitations:

- the default agent is a simulator, not a production language model
- leave-one-out analysis can miss higher-order memory interactions
- policy mistakes can create false allows or false blocks
- a safe argument value does not guarantee overall task correctness
- the browser demo uses local illustrative traces and does not execute tools

## Research integrity

This repository contains original code, documentation, and synthetic fixtures created for ScopeGuard.

It does not distribute third-party papers, copied benchmark records, external datasets, reproduced figures, or private user memories. Platform-shaped tool names are offline schema examples and do not imply affiliation.

See [docs/RESEARCH_INTEGRITY.md](docs/RESEARCH_INTEGRITY.md) for the provenance policy.

## License

ScopeGuard is available under the [MIT License](LICENSE).
