#!/usr/bin/env python3
"""Read-only structural audit for PANDAWA skill assets.

Archive metadata is screened before bounded streaming CRC validation. Skill-provided
scripts are never imported or executed by this tool.
"""
from __future__ import annotations

import ast
import bz2
import lzma
import zlib
import json
import re
import stat
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
NAME = re.compile(r"""^name:\s*["']?([a-zA-Z0-9._-]+)""", re.M)
DESCRIPTION = re.compile(r"^description:\s*(.+)", re.M)
SAFE_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Resource budgets are deliberately conservative for a CI metadata audit.
MAX_ARCHIVE_MEMBERS = 10_000
MAX_MEMBER_UNCOMPRESSED = 100 * 1024 * 1024
MAX_ARCHIVE_UNCOMPRESSED = 500 * 1024 * 1024
MAX_COMPRESSION_RATIO = 1_000
CRC_CHUNK_SIZE = 1024 * 1024
ALLOWED_COMPRESSION = {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED, zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA}


def _safe_member_name(raw_name: str) -> bool:
    if not raw_name or "\x00" in raw_name:
        return False
    normalized = raw_name.replace("\\\\", "/")
    if normalized.endswith("/"):
        normalized = normalized[:-1]
    if not normalized:
        return False
    path = PurePosixPath(normalized)
    if path.is_absolute() or re.match(r"^[A-Za-z]:", normalized):
        return False
    return all(part not in {"", ".", ".."} for part in normalized.split("/"))


def _audit_archive(archive: Path, root: Path, errors: list[str]) -> bool:
    """Validate archive metadata first, then CRC-check with bounded streaming reads."""
    rel = archive.relative_to(root)
    try:
        with zipfile.ZipFile(archive) as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ARCHIVE_MEMBERS:
                errors.append(f"{rel}: member count {len(infos)} exceeds {MAX_ARCHIVE_MEMBERS}")
                return False

            declared_total = 0
            normalized_names: set[str] = set()
            invalid = False
            for info in infos:
                name = info.filename
                if not _safe_member_name(name):
                    errors.append(f"{rel}: unsafe archive path {name!r}")
                    invalid = True
                    continue
                normalized = name.replace("\\", "/").casefold()
                if normalized in normalized_names:
                    errors.append(f"{rel}: duplicate/case-colliding archive path {name!r}")
                    invalid = True
                normalized_names.add(normalized)

                mode = (info.external_attr >> 16) & 0o170000
                if mode == stat.S_IFLNK:
                    errors.append(f"{rel}: symlink member is not allowed: {name!r}")
                    invalid = True
                if info.flag_bits & 0x1:
                    errors.append(f"{rel}: encrypted member is not allowed: {name!r}")
                    invalid = True
                if info.compress_type not in ALLOWED_COMPRESSION:
                    errors.append(f"{rel}: unsupported compression method for {name!r}")
                    invalid = True
                if info.file_size < 0 or info.compress_size < 0:
                    errors.append(f"{rel}: invalid negative size metadata for {name!r}")
                    invalid = True
                if info.file_size > MAX_MEMBER_UNCOMPRESSED:
                    errors.append(f"{rel}: oversized member {name!r} ({info.file_size} bytes)")
                    invalid = True
                declared_total += info.file_size
                if info.file_size and not info.compress_size:
                    errors.append(f"{rel}: invalid zero compressed size for non-empty member {name!r}")
                    invalid = True
                elif info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                    errors.append(f"{rel}: compression ratio exceeds {MAX_COMPRESSION_RATIO}: {name!r}")
                    invalid = True

            if declared_total > MAX_ARCHIVE_UNCOMPRESSED:
                errors.append(f"{rel}: declared uncompressed size {declared_total} exceeds {MAX_ARCHIVE_UNCOMPRESSED}")
                invalid = True
            if invalid:
                return False

            actual_total = 0
            for info in infos:
                if info.is_dir():
                    continue
                actual_member = 0
                try:
                    with zf.open(info, "r") as stream:
                        while True:
                            chunk = stream.read(CRC_CHUNK_SIZE)
                            if not chunk:
                                break
                            actual_member += len(chunk)
                            actual_total += len(chunk)
                            if actual_member > MAX_MEMBER_UNCOMPRESSED or actual_total > MAX_ARCHIVE_UNCOMPRESSED:
                                errors.append(f"{rel}: streamed content exceeded configured budget at {info.filename!r}")
                                return False
                    if actual_member != info.file_size:
                        errors.append(f"{rel}: size mismatch for {info.filename!r}: metadata={info.file_size}, streamed={actual_member}")
                        return False
                except (OSError, RuntimeError, EOFError, zipfile.BadZipFile, NotImplementedError, zlib.error, lzma.LZMAError, EOFError) as exc:
                    errors.append(f"{rel}: CRC/read failure at {info.filename!r}: {exc}")
                    return False
            return True
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        errors.append(f"{rel}: invalid archive: {exc}")
        return False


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
    for archive in archives:
        if _audit_archive(archive, ROOT, errors):
            archive_summary[archive.suffix.lower()] += 1

    syntax_errors = []
    for path in py_files:
        try:
            ast.parse(path.read_text(encoding="utf-8", errors="replace"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError) as exc:
            syntax_errors.append(f"{path.relative_to(ROOT)}: {exc}")

    errors.extend(syntax_errors)
    report = {
        "skill_markdown_total": len(skill_docs),
        "active_skill_markdown": len(active_docs),
        "backup_skill_markdown": len(backup_docs),
        "python_files_syntax_checked": len(py_files),
        "archive_files_checked": sum(archive_summary.values()),
        "archive_types": dict(archive_summary),
        "archive_limits": {
            "max_members": MAX_ARCHIVE_MEMBERS,
            "max_member_uncompressed_bytes": MAX_MEMBER_UNCOMPRESSED,
            "max_archive_uncompressed_bytes": MAX_ARCHIVE_UNCOMPRESSED,
            "max_compression_ratio": MAX_COMPRESSION_RATIO,
            "allowed_compression": ["stored", "deflated"],
        },
        "duplicate_skill_names": duplicates,
        "missing_metadata_counts": dict(missing_meta),
        "warnings": warnings,
        "errors": errors,
        "note": "Python scripts were parsed, never executed. Archive members were metadata-screened before bounded streaming CRC validation. This is structural validation, not a security certification."
    }
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
