# Validation

Deterministic: malformed structured metadata, duplicate IDs/declared owners, missing paths/refs, invalid/cyclic supersession, stale snapshots, declared ledger coverage. Proven only within declared supported checks.
Heuristic: vague terms, conjunctions, missing evidence, needless implementation details; candidate warnings.
Semantic: contradictions, omission, equivalence, methodology misfit; inferred findings, no automatic normative fixes.
Human judgment: product/legal/security choices, consequential equivalence and approval.
Finding: tier, type, severity, proof status, exact sources, message, confidence, auto-fix permission and required authority. Structural pass is not semantic pass. Use approved native validators (OpenAPI, AsyncAPI, JSON Schema, IaC, DB, TLC/Alloy) where appropriate; report unavailable validators. Independent acceptance cannot be claimed from implementer-authored tests alone. CLI is read-only; no manifest means unindexed, not valid.
