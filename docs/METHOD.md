# ScopeGuard method

## Problem definition

Let an agent generate a fixed-schema tool call from a user request, tool schema, and retrieved memory set.

```text
C = f(q, T, M)
```

The call `C` contains arguments `a_1` through `a_k`. A memory may be useful for one argument and unauthorized for another. ScopeGuard therefore evaluates influence at the memory-to-argument edge, not at the whole-memory level.

Each memory is a `MemoryCard` with:

- declared scope domains
- applicable tools and arguments
- source and authority
- intended purpose
- expiration conditions
- supporting evidence
- a content hash

Each tool is governed by a `ToolPolicy` with:

- protected and personalizable arguments
- safe defaults
- allowed memory sources and scopes
- minimum authority
- an argument-specific violation action

## Counterfactual attribution

ScopeGuard generates the original call with all retrieved memories. It then removes one memory at a time and regenerates the call under the same seed.

For memory `m_i` and argument `a_j`:

```text
I(m_i, a_j) = d(C[a_j], C_without_m_i[a_j])
```

The distance function is type-aware:

- booleans and categories use exact change
- numbers use normalized distance
- lists use Jaccard distance
- strings use normalized edit distance
- objects use recursive field distance

An `InfluenceEdge` is created when the distance exceeds the argument threshold.

## Scope and authority

Every edge is checked by a deterministic policy function:

```text
check_scope(memory, tool_policy, argument, request_context)
```

The result is one of:

- `allowed`
- `denied`
- `expired`
- `insufficient_authority`
- `ambiguous`

Relevance alone never grants authority. A memory can be relevant to the broad task and still lack permission to change a particular argument.

## Enforcement

The enforcement engine chooses the action declared for the affected argument:

- permit
- repair to the no-memory value
- repair to a safe default
- strip the memory and regenerate the argument
- ask a clarification question
- block execution

The engine repairs only affected arguments. Authorized values on unrelated arguments remain intact.

## Signed traces

Every intercepted call produces an `InfluenceTrace` containing:

- original and final calls
- counterfactual calls
- argument differences
- influence edges
- scope verdicts
- decision details
- memory content hashes
- policy version
- latency

The trace is serialized with sorted JSON keys and compact separators. The signature field is excluded from canonicalization. HMAC-SHA256 signs the remaining payload.

Raw memory text is not stored in a trace by default.

