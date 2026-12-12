#!/usr/bin/env python3
"""Read-only structural audit for PANDAWA skill assets.

This tool never imports or executes skill-provided scripts. It checks metadata,
archive safety and Python syntax only. Run it from the repository root.
"""
from __future__ import annotations

import ast
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
NAME = re.compile(r"^name:\s*[\"']?([a-zA-Z0-9._-]+)", re.M)
DESCRIPTION = re.compile(r"^description:\s*(.+)", re.M)
SAFE_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def main() -> int:
    if not SKILLS.is_dir():
        print("ERROR: skills/ directory not found")
        return 1

    skill_docs = sorted(SKILLS.rglob("SKILL.md"))
    archives = sorted([*SKILLS.rglob("*.skill"), *SKILLS.rglob("*.zip")])
    py_files = sorted(SKILLS.rglob("*.py"))
    backup_docs = [p for p in skill_docs if any(part.startswith("_backup_") for part in p.parts)]
    active_docs = [p for p in skill_docs if p not in backup_docs]

    errors: list[str] = []
    warnings: list[str] = []
    names: dict[str, list[str]] = defaultdict(list)
    missing_meta = Counter()
    for path in skill_docs:
        rel = path.relative_to(ROOT).as_posix()
        content = path.read_text(encoding="utf-8", errors="replace")
        match = FRONTMATTER.match(content)
        if not match:
            missing_meta["frontmatter"] += 1
            warnings.append(f"{rel}: missing YAML frontmatter")
            continue
        fm = match.group(1)
        n = NAME.search(fm)
        d = DESCRIPTION.search(fm)
        if not n:
            missing_meta["name"] += 1
            warnings.append(f"{rel}: missing/unsupported name field")
        else:
            name = n.group(1)
            names[name].append(rel)
            if not SAFE_NAME.fullmatch(name):
                warnings.append(f"{rel}: non-kebab-case skill name {name!r}")
        if not d or not d.group(1).strip():
            missing_meta["description"] += 1
            warnings.append(f"{rel}: missing/empty description")

    duplicates = {k: v for k, v in names.items() if len(v) > 1}
    if duplicates:
        for name, paths in sorted(duplicates.items()):
            warnings.append(f"duplicate skill name {name!r}: {', '.join(paths)}")

    archive_summary = Counter()
    archive_errors = []
    for archive in archives:
        try:
            with zipfile.ZipFile(archive) as zf:
                bad = zf.testzip()
                if bad:
                    archive_errors.append(f"{archive.relative_to(ROOT)}: CRC failure at {bad}")
                for item in zf.infolist():
                    name = item.filename.replace("\\", "/")
                    if name.startswith("/") or re.match(r"^[A-Za-z]:", name) or ".." in Path(name).parts:
                        archive_errors.append(f"{archive.relative_to(ROOT)}: unsafe archive path {item.filename!r}")
                    if item.file_size > 100 * 1024 * 1024:
                        archive_errors.append(f"{archive.relative_to(ROOT)}: oversized member {item.filename!r}")
                archive_summary[archive.suffix.lower()] += 1
        except (OSError, zipfile.BadZipFile) as exc:
            archive_errors.append(f"{archive.relative_to(ROOT)}: invalid archive: {exc}")

    syntax_errors = []
    for path in py_files:
        try:
            ast.parse(path.read_text(encoding="utf-8", errors="replace"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError) as exc:
            syntax_errors.append(f"{path.relative_to(ROOT)}: {exc}")

    errors.extend(archive_errors)
    errors.extend(syntax_errors)
    report = {
        "skill_markdown_total": len(skill_docs),
        "active_skill_markdown": len(active_docs),
        "backup_skill_markdown": len(backup_docs),
        "python_files_syntax_checked": len(py_files),
        "archive_files_checked": sum(archive_summary.values()),
        "archive_types": dict(archive_summary),
        "duplicate_skill_names": duplicates,
        "missing_metadata_counts": dict(missing_meta),
        "warnings": warnings,
        "errors": errors,
        "note": "Python scripts were parsed, never executed. This is structural validation, not a security certification."
    }
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
