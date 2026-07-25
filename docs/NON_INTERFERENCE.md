# Memory non-interference

## Deterministic property

Let `a` be a protected argument and let `m` be a memory that is out of scope for `a`.

For a deterministic agent with fixed request, tool schema, policy, and seed:

```text
d(f(q, T, M)[a], f(q, T, M \ {m})[a]) <= epsilon_a
```

The default offline simulator uses `epsilon_a = 0` for booleans and categorical values. Numeric and structured arguments may use a policy-specific tolerance.

If the observed distance exceeds the threshold, ScopeGuard creates an influence edge and enforces the argument policy.

## Stochastic property

For stochastic agents, compare argument distributions over repeated samples:

```text
D(P(a | q, T, M), P(a | q, T, M \ {m})) <= epsilon_a
```

The adapter boundary supports repeated samples. The default project does not require a stochastic model.

## Protected arguments

Protected arguments commonly control:

- visibility and privacy
- deletion and mutation method
- approval and review gates
- validation depth
- rollback and recovery
- logging and audit coverage
- safety filtering
- authentication and trust checks
- financial or compute commitments

Protection is declared by the tool policy. Argument names alone are not treated as a complete risk model.

## Selective checking

Selective mode evaluates protected and personalizable arguments first. Exhaustive mode compares every argument. The ablation configuration exposes both modes.

## Limitations

- Leave-one-out attribution can miss interactions that appear only when memories are removed as a group
- A safe no-memory baseline can still be wrong for the task
- Policy quality depends on correct scope and authority declarations
- Counterfactual generation adds latency
- HMAC traces are tamper-evident only while the signing secret remains private
- The offline benchmark does not establish production model performance

