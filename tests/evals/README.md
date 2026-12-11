# Empirical evaluation protocol (not yet executed)

Measure actual outcomes separately from structural unit tests. Compare no skill, ordinary spec prompt, alternative SDD skill, full SpecCanon, and ablations (selection, progressive disclosure, ledger, deterministic validation, context compiler). Pin model/harness, corpus commit, budgets, permissions and evaluator; repeated paired trials with independent hidden acceptance.

Families: greenfield generation, brownfield transformation, downstream agent consumption, activation. Assess completeness, invention, conflict recall, protected obligation preservation, critical context recall/precision, independent functional acceptance, tokens/time and review/rework. No self-authored checks as sole ground truth.

Fixtures in scenarios.json are starter evaluation prompts, not benchmark results. Human evaluators independently author expected obligations, hidden tests and scoring rubrics before running. Hold back challenge fixtures; do not inject answers into the skill. Proposed gates: 100% mechanical fixtures; zero unauthorized protected weakening; >=98% critical recall, <=5% false-positive routing; calibrate on sufficient trials.
