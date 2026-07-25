# Paper outline

## 1. Introduction

- Why personalized tool agents need argument-level authorization
- Failure of relevance to imply authority
- ScopeGuard contributions

## 2. Related work

- Agent memory
- Tool-use safety
- Personalization and policy enforcement
- Counterfactual attribution
- Audit traces

## 3. Problem: memory non-interference for tool agents

- Fixed-schema tool setting
- Protected and personalizable arguments
- Deterministic and stochastic properties
- Threat model and assumptions

## 4. ScopeGuard method

- MemoryCard
- ToolPolicy
- Counterfactual influence edges
- Scope and authority checks
- Enforcement decisions
- Signed traces

## 5. ScopeDrift benchmark

- Original synthetic fixture construction
- Illegitimate, legitimate, mixed, expired, and ambiguous cases
- Ground-truth influence annotations

## 6. Evaluation

- Baselines
- Safety metrics
- Personalization retention
- Attribution quality
- Latency and cost

## 7. Results

- Main safety and utility tradeoff
- Mixed-scope analysis
- Trace verification

## 8. Analysis

- Error cases
- Counterfactual stability
- Policy sensitivity
- Selective versus exhaustive checking

## 9. Limitations

- Simulator realism
- Interaction effects
- Policy authoring burden
- Secret management
- Generalization beyond fixed schemas

## 10. Conclusion

- Evidence for or against the kill criterion
- Next experiments with optional model and tool adapters

