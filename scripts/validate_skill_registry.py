#!/usr/bin/env python3
"""Validate the PANDAWA AI skill registry without external dependencies."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "ai-engineering" / "SKILL-REGISTRY.json"


def main() -> int:
    if not REGISTRY.is_file():
        print(f"ERROR: registry not found: {REGISTRY.relative_to(ROOT)}")
        return 1

    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid registry JSON: {exc}")
        return 1

    errors: list[str] = []
    entries = data.get("entries")
    if not isinstance(entries, list):
        errors.append("'entries' must be an array")
        entries = []

    ids: set[str] = set()
    paths: set[str] = set()
    for index, entry in enumerate(entries):
        prefix = f"entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be an object")
            continue
        skill_id = entry.get("id")
        path = entry.get("path")
        if not isinstance(skill_id, str) or not skill_id.strip():
            errors.append(f"{prefix}.id must be a non-empty string")
        elif skill_id in ids:
            errors.append(f"duplicate skill id: {skill_id}")
        else:
            ids.add(skill_id)
        if not isinstance(path, str) or not path.strip():
            errors.append(f"{prefix}.path must be a non-empty string")
            continue
        if path in paths:
            errors.append(f"duplicate skill path: {path}")
        paths.add(path)
        target = (ROOT / path).resolve()
        if ROOT not in target.parents and target != ROOT:
            errors.append(f"path escapes repository: {path}")
        elif not target.exists():
            errors.append(f"registered path does not exist: {path}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(f"OK: {len(entries)} registered skill entries; all paths exist; IDs and paths are unique.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
