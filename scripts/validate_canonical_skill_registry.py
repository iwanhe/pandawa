#!/usr/bin/env python3
"""Strict, non-destructive validation of PANDAWA's canonical skill registry."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "ai-engineering" / "CANONICAL-SKILL-REGISTRY.json"
INVENTORY = ROOT / "ai-engineering" / "SKILL-INVENTORY.json"
SHA1 = re.compile(r"^[0-9a-f]{40}$")
CANONICAL_ID = re.compile(r"^pandawa\.[a-z0-9]+(?:[.-][a-z0-9]+)*$")
DOMAINS = {"oracle-core", "product-delivery", "engineering", "domain-optional"}
RISK_TIERS = {
    "R1-advisory-or-local",
    "R2-domain-expert-validation",
    "R3-security-sensitive",
    "R3-external-integration-or-execution",
    "R3-personal-data-and-production-form-changes",
    "R4-privileged-data-or-deployment",
    "R4-production-operations",
    "R4-secrets-and-identity-administration",
}
LIFECYCLES = {"retain-pending-review"}


def _resolve_repo_file(root: Path, relative: str) -> Path | None:
    """Resolve a POSIX repository path and reject traversal or symlink escape."""
    if not isinstance(relative, str) or not relative or "\\" in relative or "\x00" in relative:
        return None
    posix = PurePosixPath(relative)
    if posix.is_absolute() or any(part in {"", ".", ".."} for part in relative.split("/")):
        return None
    try:
        resolved_root = root.resolve(strict=True)
        resolved = (resolved_root / Path(*posix.parts)).resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if not resolved.is_relative_to(resolved_root) or not resolved.is_file():
        return None
    return resolved


def _git_blob_sha(content: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()


def _tree_drift(root: Path, entries: list) -> list[str]:
    """Compare registry entries with the SKILL.md files that are actually on disk."""
    errors: list[str] = []
    registered: set[str] = set()
    for item in entries:
        path = item.get("path") if isinstance(item, dict) else None
        if not isinstance(path, str):
            continue
        registered.add(path)
        target = _resolve_repo_file(root, path)
        if target is None:
            continue  # reported by the per-entry path check
        content = target.read_bytes()
        # Git on Windows may check text out as CRLF; the recorded blob is LF.
        accepted = {_git_blob_sha(content), _git_blob_sha(content.replace(b"\r\n", b"\n"))}
        if item.get("blob_sha") not in accepted:
            errors.append(
                f"content SHA mismatch: {path} (file={_git_blob_sha(content)}, bytes={len(content)}); "
                "review the change, then update the inventory and canonical registry"
            )

    for doc in sorted((root / "skills").rglob("SKILL.md")):
        relative = doc.relative_to(root)
        if any(part.startswith("_backup_") for part in relative.parts):
            continue
        if relative.as_posix() not in registered:
            errors.append(f"unregistered active skill: {relative.as_posix()}")
    return errors


def main() -> int:
    errors: list[str] = []
    try:
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read registry/inventory JSON: {exc}")
        return 1

    if not isinstance(registry, dict) or not isinstance(inventory, dict):
        print("ERROR: registry and inventory roots must be JSON objects")
        return 1
    actual = registry.get("entries")
    inventory_entries = inventory.get("entries")
    if not isinstance(actual, list) or not isinstance(inventory_entries, list):
        print("ERROR: registry.entries and inventory.entries must be arrays")
        return 1

    expected = {
        item.get("path"): item
        for item in inventory_entries
        if isinstance(item, dict)
        and item.get("kind") == "skill-markdown"
        and item.get("backup") is False
        and isinstance(item.get("path"), str)
    }
    ids: set[str] = set()
    paths: set[str] = set()
    for i, item in enumerate(actual):
        prefix = f"entries[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        path = item.get("path")
        skill_id = item.get("canonical_id")
        if not isinstance(path, str) or not path:
            errors.append(f"{prefix}.path: must be a non-empty string")
            continue
        if path in paths:
            errors.append(f"{prefix}: duplicate path {path!r}")
        paths.add(path)

        if not isinstance(skill_id, str) or not CANONICAL_ID.fullmatch(skill_id):
            errors.append(f"{prefix}.canonical_id: invalid canonical ID {skill_id!r}")
        elif skill_id in ids:
            errors.append(f"{prefix}: duplicate canonical_id {skill_id!r}")
        else:
            ids.add(skill_id)

        source = expected.get(path)
        if source is None:
            errors.append(f"{prefix}: path is not an active inventory entry: {path}")
        else:
            if source.get("blob_sha") != item.get("blob_sha"):
                errors.append(f"{prefix}: blob SHA mismatch: {path}")
            if item.get("bytes") != source.get("bytes"):
                errors.append(f"{prefix}: byte-size mismatch: {path}")

        if not isinstance(item.get("blob_sha"), str) or not SHA1.fullmatch(item["blob_sha"]):
            errors.append(f"{prefix}.blob_sha: must be a 40-character lowercase SHA-1")
        if not isinstance(item.get("bytes"), int) or isinstance(item.get("bytes"), bool) or item["bytes"] < 0:
            errors.append(f"{prefix}.bytes: must be a non-negative integer")
        if item.get("domain") not in DOMAINS:
            errors.append(f"{prefix}.domain: unsupported domain {item.get('domain')!r}")
        if item.get("risk_tier") not in RISK_TIERS:
            errors.append(f"{prefix}.risk_tier: unsupported risk tier {item.get('risk_tier')!r}")
        if item.get("lifecycle") not in LIFECYCLES:
            errors.append(f"{prefix}.lifecycle: unsupported lifecycle {item.get('lifecycle')!r}")
        if item.get("promotion_eligible") is not False:
            errors.append(f"{prefix}.promotion_eligible must remain false")

        review = item.get("review")
        if not isinstance(review, dict):
            errors.append(f"{prefix}.review must be an object")
        else:
            allowed_review = {
                "inventory": {"verified-from-git-tree"},
                "semantic": {"focused-review-performed", "initial-content-reviewed"},
                "provenance": {"pending"},
                "license": {"pending-or-source-specific"},
                "runtime": {"not-tested"},
            }
            for field, allowed in allowed_review.items():
                if review.get(field) not in allowed:
                    errors.append(f"{prefix}.review.{field}: unsupported value {review.get(field)!r}")

        if _resolve_repo_file(ROOT, path) is None:
            errors.append(f"{prefix}: unsafe, missing, non-file, or symlink-escaping path: {path!r}")

    errors.extend(_tree_drift(ROOT, actual))

    missing = sorted(set(expected) - paths)
    if missing:
        errors.append(f"registry omits {len(missing)} active inventory paths")
    if len(actual) != len(expected):
        errors.append(f"record count {len(actual)} != active inventory count {len(expected)}")

    counts = registry.get("counts")
    if not isinstance(counts, dict):
        errors.append("registry.counts must be an object")
    else:
        if counts.get("records") != len(actual):
            errors.append("registry.counts.records does not match entries length")
        if counts.get("inventory_active_skill_markdown") != len(expected):
            errors.append("registry.counts.inventory_active_skill_markdown does not match inventory")

    if errors:
        print("\n".join("ERROR: " + error for error in errors))
        return 1
    print(f"OK: {len(actual)} active paths; schema, IDs, hashes, sizes, risk/lifecycle, containment and promotion gates valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
