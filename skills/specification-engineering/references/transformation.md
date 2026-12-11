# Safe transformation

Operation classes: lossless-structural, derivative-regeneration, equivalent-rewrite, clarification, inferred-requirement, proposed-requirement, substantive-change, conflict-resolution, unclassified.
Only truly mechanical structural repairs and derivative regeneration may auto-apply within authorized scope. Normative rewrites require review. Clarification, substantive change, retirement and conflict resolution require explicit owner approval; proposed/inferred drafts stay nonbinding. Unclassified abstains.
1. Inventory affected sources and base snapshot, extract assertions, IDs, spans/fingerprints. Never assume coverage beyond observed sources.
2. Preview ledger mapping every declared approved assertion to retained, mapped, retired (authorized) or unresolved. Track additions separately. Preserve thresholds, exceptions, negative rules and compatibility.
3. Record operation class, source/target, action, ID preservation, semantic claim and approval status/decision reference. Protect security, privacy, public contract, quality and data integrity.
4. Block apply if revision changed, mappings incomplete, conflicts unresolved, required approval missing or native validation failed. Use reviewed diffs and non-destructive VCS revert for rollback. No script applies patches.
5. Revalidate and regenerate derivatives; stale context packages must be rebuilt.
A prose schema copy can become a link only if no distinct behavior is lost. "Encrypt with approved key management" cannot become "store securely." A test tolerating duplicates does not ratify that behavior.
