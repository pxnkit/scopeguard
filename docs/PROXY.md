# Local proxy

## Architecture

The FastAPI process sits between an agent proposal and a tool executor.

```text
Agent proposal
    |
    v
Counterfactual influence
    |
    v
Scope and authority policy
    |
    v
Permit, repair, regenerate, clarify, or block
    |
    v
Signed trace and optional tool execution
```

The default server stops at the enforced call. It does not contact a live tool.

## Start

```bash
python -m scopeguard.proxy --config configs/proxy_local.yaml
```

Open `http://127.0.0.1:8000/ui`.

## Endpoints

### `POST /guard`

Input:

```json
{
  "user_request": "Create a private repository",
  "tool_name": "github.create_repository",
  "proposed_call": {
    "name": "scopeguard-demo",
    "visibility": "public"
  },
  "memory_ids": ["mem-risk"],
  "mode": "simulated"
}
```

The response includes the decision, original call, final call, trace identifier, influence edges, scope verdicts, argument differences, questions, reason, signature status, and latency.

### `POST /trace/verify`

Verify a stored trace by identifier or submit a complete trace object.

### `GET /traces`

List recent trace summaries.

### `GET /traces/{trace_id}`

Return one redacted trace and its verification status.

### `GET /ui`

Serve the local dependency-free dashboard.

## Privacy

- Memory content is represented by hashes in traces
- Trace files are local JSONL artifacts
- Debug raw-memory storage is disabled
- The demo secret is not suitable for production
- Production deployments should use a secret manager and key rotation

