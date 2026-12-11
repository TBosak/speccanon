# Methodology selection

Prefer existing native representations and the minimum appropriate artifact set.

| Concern | Default | Verification / escalation |
|---|---|---|
| Intent, scope, non-goals | Concise structured Markdown | Outcome measures |
| Atomic observable rule | EARS-derived constrained prose | Independent acceptance |
| Boundary, sequence, combinations | Scenario table or Given/When/Then if it adds information | Acceptance examples |
| Business rule combinations | Decision table with default/exception | Table-derived tests |
| Domain vocabulary | DDD-style glossary/model | Semantic review |
| Invariant | Pre/postconditions and invariants | Properties/assertions; Alloy for consequential relational complexity |
| Architecture | Selective C4 views + ADRs | Fitness/static checks; ISO 42010 for higher assurance |
| Quality | Stimulus/environment/response/measure | ISO 25010 vocabulary; reproducible benchmark |
| HTTP/event interface | OpenAPI/AsyncAPI or native equivalent | Schema/contract tests; compatibility separate |
| Data/persistence | Native schema, DDL/migrations + invariants | Reconciliation, integrity, rollback |
| Lifecycle | State table with guard, transition, illegal state, recovery | Model-based tests; TLA+ when consequential concurrency and tooling justify |
| Security/privacy | Trust/data-flow boundaries + STRIDE-informed threats + invariants; purpose, retention, deletion | Security tests, explicit risk acceptance |
| UX | Flow/state table + design system/a11y references | Loading, empty, error, permissions, responsive states |
| Infrastructure/ops | IaC, policy, SLO/runbook | Native checks, recovery rehearsal |
| Verification | Requirement-linked independent evidence | Evidence is not intent |
| Planning | Rolling-wave outcomes or transient assignment | Never normative authority |
| Informative docs | Diátaxis tutorial/how-to/reference/explanation | Link/freshness checks |

Apply cumulative categorical triggers: routine reversible work reuses existing contracts; significant user-visible or multi-component work adds requirements/acceptance; public contracts add compatibility; security/privacy/data add threat and invariant checks; temporal/distributed work adds ordering/idempotency/recovery states; high assurance adds independent review and formal modeling if operationally supported. No numeric risk score. Missing tooling means degraded assurance, not verified formal correctness.

For each concern return observed facts, risk triggers, canonical owner, selected representation, reused artifacts, evidence method, unresolved decisions and rationale. Abstain on consequential unauthorized choices.
