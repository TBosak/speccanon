# SpecCanon

Evidence-informed specification engineering for humans and AI agents. A portable skill and optional deterministic toolchain for authoring, analyzing, transforming, consolidating, validating, and maintaining software specifications.

**Status:** early implementation, v0.1.0. Research-informed, not yet empirically validated as a product.

## Install
- Agent Skills hosts: copy the entire `skills/specification-engineering` directory into your host's skill directory, e.g. `.agents/skills/` or `.claude/skills/`. Do not install each reference as a separate skill.
- ChatGPT/Codex plugin hosts: run `python3 tools/package.py` and import the portable plugin ZIP where supported. Directory publication is separate.
- Other chats: use the generated chat bootstrap and supply requested references. No terminal or repository is required for semantic authoring.

## Use
Ask: "Draft a minimal specification for a retrying background worker"; "Consolidate these overlapping specs without changing approved behavior"; "Analyze this corpus for contradictory obligations"; or "Prepare a verifier handoff."

## Optional CLI
Python 3.10+, no runtime dependencies. Install with `python3 -m pip install .` or run `python3 skills/specification-engineering/scripts/speceng.py` directly.

```sh
speccanon inventory .
speccanon validate examples/session
speccanon context examples/session --root REQ-REVOKE
speccanon ledger check examples/session/change.json --against examples/session
python3 -m unittest discover -s tests -v
python3 tools/package.py
```

The read-only CLI verifies declared metadata, relationships, revisions and ledger coverage. It cannot infer semantic equivalence, confirm actual human approval or discover all requirements. Native contracts remain native; use existing validators. Optional JSON sidecar metadata is documented in [the implementation contract](docs/implementation.md). See [roadmap](docs/roadmap.md) and [distribution](docs/distribution.md).

Apache-2.0.
