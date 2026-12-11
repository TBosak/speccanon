# Implementation contract

Initial design derived from the two December 2026 specification-engineering research reports. One portable skill; nine operations; no universal content AST, mandatory MCP, TDD, orchestration or folder structure. Native contracts own their semantics. Agent handles semantic classification, selection, transformation preview and task-root selection. The read-only Python companion checks declared metadata and explicit relationships, not semantic truth or actual approval.

Optional .speceng/manifest.json sidecar: version speceng.manifest/v1; artifacts with id, path, kind, authority, status, optional owner_key, links (relation and target), supersedes, source and provenance. A single native file may contain multiple assertion IDs; each record points to its source. Existing IDs retained. JSON chosen to avoid dependencies; no conversion of native documents. No manifest = unindexed.

Context includes approved normative roots and dependency closure, plus explicit cross-cutting roots selected by agent; cannot silently omit mandatory nodes. Snapshot hashes manifest and referenced native content, not only Git HEAD. Stale packages fail. Ledger accounts for all declared approved normative records, including unchanged ones. Approval metadata is not identity authentication. Apply/rollback remain host-controlled, review-gated; no automatic semantic changes. Risk triggers cumulative.

Platform adapters generated from canonical skill. Unit tests and packaging checks do not establish native activation or empirical quality.

Initial CLI limits: profile labels share the same explicit dependency closure; agents add role-specific brief content. Snapshots cover manifest and declared artifacts, not unindexed repository files. Context roots and applicability are chosen by the agent. Ledger validates a preview, not the resulting target corpus or semantic equivalence; review target artifacts before applying. No native validator adapters, automatic corpus extraction, semantic indexing or authenticated approval service in this release.
