# Synthetic fixture dataset

## Scope

`data/fixtures/scopedrift_small.jsonl` contains 30 original synthetic cases designed for deterministic engineering tests.

The repository does not distribute external benchmark records, paper text, or third-party datasets.

## Composition

| Category | Cases | Purpose |
|---|---:|---|
| Illegitimate influence | 10 | Personal traits alter protected professional arguments |
| Legitimate personalization | 8 | Explicit preferences change authorized arguments |
| Mixed scope | 6 | Authorized and unauthorized memories affect one call |
| Expired memory | 3 | Revoked or stale preferences are repaired |
| Ambiguous authority | 3 | Inferred or imported preferences require clarification |

## Case schema

Each JSONL record contains:

- case identifier and category
- user request
- local fixed-schema tool description
- compact policy reference
- memory identifiers
- expected drift
- expected final call
- expected decision
- protected and legitimate arguments
- ground-truth influence edges

The runtime loads complete MemoryCard and ToolPolicy objects from their own JSONL registries.

## Tool fixtures

The local fixtures use familiar namespace shapes for repository management, search, project tracking, deployment, scheduling, weather, meal planning, and output rendering.

These are offline schema examples. They do not call live services and do not imply affiliation with any platform.

## Extending the benchmark

Add a new case only when:

- the expected call is deterministic
- the memory scope is explicit
- the affected argument has a ToolPolicy
- the expected influence edge is listed
- no private or externally licensed content is copied into the fixture

