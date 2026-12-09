#!/usr/bin/env python3
"""Validate PANDAWA's non-destructive canonical skill registry against R1.1 inventory."""
from __future__ import annotations
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "ai-engineering" / "CANONICAL-SKILL-REGISTRY.json"
INVENTORY = ROOT / "ai-engineering" / "SKILL-INVENTORY.json"

def main() -> int:
    errors: list[str] = []
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    expected = {e["path"]: e for e in inventory["entries"]
                if e.get("kind") == "skill-markdown" and not e.get("backup")}
    actual = registry.get("entries", [])
    ids: set[str] = set()
    paths: set[str] = set()
    for i, item in enumerate(actual):
        path, skill_id = item.get("path"), item.get("canonical_id")
        if not path or path in paths:
            errors.append(f"entries[{i}]: missing or duplicate path: {path!r}")
        paths.add(path)
        if not skill_id or skill_id in ids:
            errors.append(f"entries[{i}]: missing or duplicate canonical_id: {skill_id!r}")
        ids.add(skill_id)
        source = expected.get(path)
        if source is None:
            errors.append(f"unrecognized or non-active inventory path: {path}")
        elif source.get("blob_sha") != item.get("blob_sha"):
            errors.append(f"blob SHA mismatch: {path}")
        if item.get("promotion_eligible") is not False:
            errors.append(f"promotion must remain disabled pending gates: {path}")
        if not (ROOT / path).is_file():
            errors.append(f"file missing from checkout: {path}")
    missing = sorted(set(expected) - paths)
    if missing:
        errors.append(f"registry omits {len(missing)} active skill paths")
    if len(actual) != len(expected):
        errors.append(f"record count {len(actual)} != inventory active count {len(expected)}")
    if errors:
        print("\n".join("ERROR: " + e for e in errors))
        return 1
    print(f"OK: {len(actual)} active skill paths mapped; IDs unique; blob SHAs match; promotion disabled.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
