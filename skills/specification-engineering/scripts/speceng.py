"""Read-only deterministic companion to SpecCanon. No model calls or repository execution."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys

VERSION = "0.1.0"
MANIFEST = ".speceng/manifest.json"
KINDS = {"intent", "requirement", "contract", "architecture", "decision", "evidence", "execution", "knowledge", "model", "policy"}
AUTH = {"normative", "derived", "informative", "historical"}
STATUS = {"approved", "proposed", "inferred", "assumption", "unresolved", "observation", "retired"}
REL = {"requires", "refines", "implements", "verifies", "applies_to", "constrains", "depends_on", "supersedes", "generated_from", "conflicts_with", "candidate_duplicate_of", "observes"}
DEPENDENCIES = {"requires", "refines", "constrains", "depends_on"}
CLASSES = {"lossless-structural", "derivative-regeneration", "equivalent-rewrite", "clarification", "inferred-requirement", "proposed-requirement", "substantive-change", "conflict-resolution", "unclassified"}
REVIEW_CLASSES = {"equivalent-rewrite", "clarification", "substantive-change", "conflict-resolution"}
PROFILES = {"implementer", "reviewer", "verifier", "research"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")
SKIP = {".git", ".venv", "node_modules", "__pycache__", "dist", "build", ".pytest_cache"}

class InputError(ValueError):
    pass

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result

def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                          parse_constant=lambda v: (_ for _ in ()).throw(InputError(f"invalid JSON constant {v}")))
    except (OSError, UnicodeError, ValueError) as exc:
        raise InputError(f"{path}: {exc}") from exc

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()

def valid_id(value):
    return isinstance(value, str) and bool(ID.fullmatch(value))

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def safe_path(root, value):
    if not nonempty(value) or "\\" in value or ":" in value or "\x00" in value:
        raise InputError(f"invalid repository path: {value!r}")
    rel = PurePosixPath(value)
    if rel.is_absolute() or any(p in {"..", ".git"} for p in rel.parts) or rel.as_posix() != value:
        raise InputError(f"unsafe/noncanonical repository path: {value!r}")
    p = root / rel
    # No symlink traversal, even within the root.
    cur = root
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise InputError(f"symlink not supported: {value}")
    if not p.is_file():
        raise InputError(f"missing/non-regular artifact: {value}")
    return p

def finding(kind, message, sources=()):
    return {"schema_version": "speceng.finding/v1", "tier": "deterministic",
            "type": kind, "severity": "blocking", "proof_status": "proven",
            "message": message, "sources": list(sources), "auto_fix_allowed": False}

def inventory(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise InputError("corpus root must be a directory")
    items = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(directory)/d).is_symlink())
        for name in sorted(files):
            p = Path(directory)/name
            if p.is_symlink() or not p.is_file():
                continue
            suffix = p.suffix.lower()
            if suffix in {".md", ".rst", ".adoc", ".json", ".yaml", ".yml", ".sql", ".tf", ".tla", ".als", ".feature", ".proto"}:
                items.append({"path": p.relative_to(root).as_posix(), "format": suffix[1:], "digest": sha(p)})
    return {"schema_version": "speceng.inventory/v1", "files": items,
            "limitations": ["Extension-based inventory only; no semantic classification."]}

def active(record):
    return record["status"] == "approved" and record["authority"] == "normative"

def load_corpus(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise InputError("corpus root must be a directory")
    path = safe_path(root, MANIFEST)
    data = read_json(path)
    if not isinstance(data, dict) or data.get("schema_version") != "speceng.manifest/v1" or not isinstance(data.get("artifacts"), list):
        raise InputError("expected speceng.manifest/v1 with artifacts array")
    records, defects, digests, owners = {}, [], {MANIFEST: sha(path)}, {}
    for i, a in enumerate(data["artifacts"]):
        label = f"artifacts[{i}]"
        if not isinstance(a, dict) or not valid_id(a.get("id")):
            defects.append(finding("invalid-id", f"{label}: missing or invalid id"))
            continue
        key = a["id"]
        if key in records:
            defects.append(finding("duplicate-id", f"duplicate id {key}", [key]))
            continue
        if not all(isinstance(a.get(k), str) and a[k] in values for k, values in (("kind", KINDS), ("authority", AUTH), ("status", STATUS))):
            defects.append(finding("invalid-metadata", f"{key}: invalid kind, authority or status", [key]))
            continue
        records[key] = a
        try:
            p = safe_path(root, a.get("path"))
            digests[a["path"]] = sha(p)
        except InputError as exc:
            defects.append(finding("invalid-path", str(exc), [key]))
        if active(a):
            owner = a.get("owner_key")
            if not nonempty(owner):
                defects.append(finding("missing-owner-key", f"{key}: approved normative record needs declared owner_key", [key]))
            elif owner in owners:
                defects.append(finding("duplicate-canonical-owner", f"owner key {owner!r} has multiple active owners", [owners[owner], key]))
            else:
                owners[owner] = key
        if a["authority"] == "historical" and a["status"] == "approved":
            defects.append(finding("historical-approved", f"{key}: historical material cannot be approved", [key]))
    # Validate references and build explicit supersession edges: new -> old.
    supersession = {key: [] for key in records}
    replacements = {}
    for key, a in records.items():
        links = a.get("links", [])
        older = a.get("supersedes", [])
        if not isinstance(links, list) or not isinstance(older, list):
            defects.append(finding("invalid-relationships", f"{key}: links/supersedes must be arrays", [key]))
            continue
        if a["authority"] == "derived" and not any(isinstance(link, dict) and link.get("relation") == "generated_from" for link in links):
            defects.append(finding("missing-provenance", f"{key}: derived record needs generated_from link", [key]))
        for link in links:
            if not isinstance(link, dict) or not isinstance(link.get("relation"), str) or link["relation"] not in REL or not valid_id(link.get("target")):
                defects.append(finding("invalid-link", f"{key}: malformed relationship", [key]))
                continue
            target = link["target"]
            if target not in records:
                defects.append(finding("broken-reference", f"{key} -> {target} does not exist", [key, target]))
                continue
            if link["relation"] == "supersedes":
                older = older + [target]
            if active(a) and link["relation"] in DEPENDENCIES and not active(records[target]):
                defects.append(finding("inactive-dependency", f"{key} depends on nonbinding {target}", [key, target]))
            if active(a) and link["relation"] == "conflicts_with" and active(records[target]):
                # Declared conflict is a structural block, not proof of semantic contradiction.
                defects.append(finding("declared-active-conflict", f"{key} declares conflict with {target}", [key, target]))
        for old in older:
            if not valid_id(old) or old not in records:
                defects.append(finding("broken-supersession", f"{key}: invalid superseded id {old!r}", [key]))
                continue
            if old in supersession[key]:
                continue
            supersession[key].append(old)
            if active(a):
                if records[old]["status"] != "retired":
                    defects.append(finding("active-supersession", f"{key} supersedes {old} which is not retired", [key, old]))
                if old in replacements and replacements[old] != key:
                    defects.append(finding("ambiguous-supersession", f"{old} has multiple active successors", [old, key, replacements[old]]))
                replacements[old] = key
    # Kahn traversal catches all cycles without recursion.
    indegree = {key: 0 for key in records}
    for older in supersession.values():
        for old in older:
            indegree[old] += 1
    stack = [key for key, degree in indegree.items() if degree == 0]
    count = 0
    while stack:
        key = stack.pop()
        count += 1
        for old in supersession[key]:
            indegree[old] -= 1
            if indegree[old] == 0:
                stack.append(old)
    if count != len(records):
        defects.append(finding("supersession-cycle", "supersession graph contains a cycle"))
    encoded = json.dumps(digests, sort_keys=True, separators=(",", ":")).encode()
    revision = "sha256:" + hashlib.sha256(encoded).hexdigest()
    return records, defects, dict(sorted(digests.items())), revision

def validation(root):
    records, defects, digests, revision = load_corpus(root)
    return {"schema_version": "speceng.analysis/v1", "source_revision": revision,
            "coverage": {"declared_records": len(records), "hashed_files": len(digests)},
            "findings": defects, "limitations": ["Declared metadata only; semantic completeness, equivalence and approval not verified."]}

def context(root, roots, profile="implementer"):
    records, defects, digests, revision = load_corpus(root)
    if defects:
        return None, defects
    if profile not in PROFILES or not isinstance(roots, list) or not roots or not all(valid_id(r) for r in roots):
        raise InputError("context requires valid roots and profile")
    selected, todo, evidence = set(), list(roots), set()
    while todo:
        key = todo.pop()
        if key in selected:
            continue
        if key not in records or not active(records[key]):
            return None, [finding("invalid-context-root", f"{key} is absent or not approved normative", [key])]
        selected.add(key)
        for link in records[key].get("links", []):
            if link["relation"] in DEPENDENCIES:
                todo.append(link["target"])
            if link["relation"] == "verifies" and records[link["target"]]["kind"] == "evidence":
                target = records[link["target"]]
                if target["status"] != "retired" and target["authority"] != "historical":
                    evidence.add(link["target"])
    for key, record in records.items():
        if record["kind"] == "evidence" and record["status"] != "retired" and record["authority"] != "historical":
            if any(link["relation"] == "verifies" and link["target"] in selected for link in record.get("links", [])):
                evidence.add(key)
    return {"schema_version": "speceng.context/v1", "source_revision": revision,
            "profile": profile, "roots": sorted(set(roots)),
            "requirements": [{"id": key, "path": records[key]["path"]} for key in sorted(selected)],
            "evidence": [{"id": key, "path": records[key]["path"]} for key in sorted(evidence)],
            "artifact_digests": digests,
            "limitations": ["Explicit closure only; host must select applicable cross-cutting roots and semantic constraints."]}, []

def verify_context(root, package):
    if not isinstance(package, dict) or package.get("schema_version") != "speceng.context/v1":
        raise InputError("invalid context package")
    records, defects, digests, revision = load_corpus(root)
    if package.get("source_revision") != revision or package.get("artifact_digests") != digests:
        return 4, [finding("stale-context", "manifest or referenced artifact contents changed")]
    if defects:
        return 1, defects
    expected, errors = context(root, package.get("roots"), package.get("profile"))
    if errors:
        return 1, errors
    for field in ("roots", "profile", "requirements", "evidence"):
        if package.get(field) != expected[field]:
            return 1, [finding("invalid-context", f"package {field} differs from explicit closure")]
    return 0, []

def check_ledger(root, ledger):
    records, defects, digests, revision = load_corpus(root)
    if not isinstance(ledger, dict) or ledger.get("schema_version") != "speceng.transform/v1" or ledger.get("mode") != "preview":
        raise InputError("expected speceng.transform/v1 preview ledger")
    if ledger.get("base_revision") != revision:
        return 4, [finding("stale-ledger", "base revision differs from corpus snapshot")]
    if defects:
        return 1, defects
    mappings = ledger.get("mappings")
    if not isinstance(mappings, list):
        raise InputError("ledger mappings must be an array")
    known = {key for key, record in records.items() if active(record)}
    seen = set()
    for item in mappings:
        if not isinstance(item, dict) or not valid_id(item.get("source")):
            defects.append(finding("invalid-mapping", "mapping requires valid source ID"))
            continue
        key = item["source"]
        if key not in known or key in seen:
            defects.append(finding("invalid-mapping-source", f"unknown/nonbinding/duplicate mapping source {key}", [key]))
            continue
        seen.add(key)
        disposition, cls = item.get("disposition"), item.get("class")
        approval = item.get("approval", {})
        if not isinstance(disposition, str) or disposition not in {"retained", "mapped", "retired", "unresolved"} or not isinstance(cls, str) or cls not in CLASSES:
            defects.append(finding("invalid-operation", f"{key}: invalid disposition or operation class", [key]))
            continue
        if item.get("source_digest") != digests[records[key]["path"]]:
            defects.append(finding("source-digest-mismatch", f"{key}: source digest mismatch", [key]))
        if disposition == "unresolved" or cls == "unclassified":
            defects.append(finding("unresolved-operation", f"{key}: unresolved change", [key]))
        if disposition == "retained" and (cls != "lossless-structural" or item.get("target") != key):
            defects.append(finding("invalid-retention", f"{key}: retained assertion must retain ID and be structural", [key]))
        if disposition == "mapped" and (not valid_id(item.get("target")) or not nonempty(item.get("semantic_claim"))):
            defects.append(finding("missing-mapping-target", f"{key}: mapped assertion needs target ID and semantic claim", [key]))
        if cls in {"inferred-requirement", "proposed-requirement", "derivative-regeneration"} and disposition != "retained":
            defects.append(finding("invalid-authority-mapping", f"{key}: cannot replace an approved obligation with a proposal or derivative", [key]))
        if disposition == "retired" or cls in REVIEW_CLASSES:
            if not isinstance(approval, dict) or approval.get("status") != "approved" or not nonempty(approval.get("decision_ref")):
                defects.append(finding("approval-required", f"{key}: declared approval and decision reference required", [key]))
        if item.get("weakens_protected") is True and (cls not in {"substantive-change", "conflict-resolution"} or not isinstance(approval, dict) or approval.get("status") != "approved" or not nonempty(approval.get("decision_ref"))):
            defects.append(finding("protected-weakening", f"{key}: protected weakening requires approved substantive change", [key]))
    for key in sorted(known - seen):
        defects.append(finding("unmapped-normative-assertion", f"{key}: no ledger mapping", [key]))
    return (1 if defects else 0), defects

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    inv = sub.add_parser("inventory")
    inv.add_argument("path", nargs="?", default=".")
    val = sub.add_parser("validate")
    val.add_argument("path", nargs="?", default=".")
    val.add_argument("--profile", choices=["core", "strict"], default="core", help="strict currently has same declared checks")
    ctx = sub.add_parser("context")
    ctx.add_argument("path")
    ctx.add_argument("package", nargs="?")
    ctx.add_argument("--root", action="append", dest="roots")
    ctx.add_argument("--profile", choices=sorted(PROFILES), default="implementer")
    ctx.add_argument("--against")
    ledger = sub.add_parser("ledger")
    ledger.add_argument("action", choices=["check"])
    ledger.add_argument("file")
    ledger.add_argument("--against", required=True)
    for command in (inv, val, ctx, ledger):
        command.add_argument("--json", action="store_true", help="JSON is always emitted")
    args = parser.parse_args(argv)
    try:
        if args.command == "inventory":
            code, result = 0, inventory(args.path)
        elif args.command == "validate":
            result = validation(args.path)
            code = 1 if result["findings"] else 0
        elif args.command == "context":
            if args.path == "verify" and args.against and args.package:
                code, errors = verify_context(args.against, read_json(args.package))
                result = {"findings": errors}
            elif args.roots and not args.package and not args.against:
                result, errors = context(args.path, args.roots, args.profile)
                code = 1 if errors else 0
                if errors:
                    result = {"findings": errors}
            else:
                raise InputError("use context PATH --root ID or context verify PACKAGE --against PATH")
        else:
            code, errors = check_ledger(args.against, read_json(args.file))
            result = {"findings": errors, "limitations": ["Checks declared mapping coverage and approval metadata, not semantic preservation or actual authorization."]}
        print(json.dumps(result, indent=2, sort_keys=True))
        return code
    except (InputError, OSError, UnicodeError, TypeError, KeyError) as exc:
        print(json.dumps({"error": str(exc), "status": "invalid-input-or-unindexed"}), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
