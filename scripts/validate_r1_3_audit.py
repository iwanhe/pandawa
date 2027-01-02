#!/usr/bin/env python3
"""Validate PANDAWA R1.3 machine-readable audit evidence and cross-document counts."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "ai-engineering" / "R1.3-AUDIT-RESULTS.json"
STATUS = ROOT / "ai-engineering" / "R1.2-REVIEW-STATUS.json"
REGISTRY = ROOT / "ai-engineering" / "CANONICAL-SKILL-REGISTRY.json"
TECHNICAL_REVIEW = ROOT / "ai-engineering" / "R1.3-EXTERNAL-REPOSITORY-TECHNICAL-REVIEW.md"
SHA = re.compile(r"^[0-9a-f]{40}$")


def validate_payload(audit: dict, status: dict, registry: dict, technical_review_exists: bool) -> list[str]:
    errors: list[str] = []
    repositories = audit.get("external_repositories")
    if not isinstance(repositories, list) or len(repositories) != 10:
        errors.append("external_repositories must contain exactly ten audited repositories")
        repositories = []
    names: set[str] = set()
    for index, item in enumerate(repositories):
        if not isinstance(item, dict):
            errors.append(f"external_repositories[{index}] must be an object")
            continue
        name = item.get("repository")
        if not isinstance(name, str) or "/" not in name or name in names:
            errors.append(f"external_repositories[{index}].repository must be unique owner/repo")
        else:
            names.add(name)
        if not isinstance(item.get("commit"), str) or not SHA.fullmatch(item["commit"]):
            errors.append(f"external_repositories[{index}].commit must be a 40-character SHA")
        if not isinstance(item.get("license"), str) or not item["license"].strip():
            errors.append(f"external_repositories[{index}].license is required")
        if not isinstance(item.get("decision"), str) or not item["decision"].strip():
            errors.append(f"external_repositories[{index}].decision is required")

    inventory = audit.get("pandawa_inventory", {})
    source = inventory.get("source_review", {}) if isinstance(inventory, dict) else {}
    expected = {"batches": 18, "reviewed_file_records": 135, "unique_paths": 134, "findings": 113}
    for key, value in expected.items():
        if source.get(key) != value:
            errors.append(f"pandawa_inventory.source_review.{key} must equal {value}")
    severity = source.get("severity", {})
    if severity != {"high": 36, "medium": 74, "low": 3}:
        errors.append("source review severity roll-up must be high=36, medium=74, low=3")
    status_rollup = status.get("r1_2_2", {}).get("audit_summary", {})
    if status_rollup.get("source_review_batches") != 18 or status_rollup.get("unique_reviewed_paths") != 134:
        errors.append("R1.2 status source-review roll-up does not match R1.3 audit results")
    if status_rollup.get("findings") != 113 or status_rollup.get("severity_counts") != severity:
        errors.append("R1.2 status finding/severity roll-up does not match R1.3 audit results")

    records = registry.get("entries", [])
    if not isinstance(records, list) or not records:
        errors.append("canonical registry must contain at least one record")
    elif any(not isinstance(item, dict) or item.get("promotion_eligible") is not False for item in records):
        errors.append("all canonical skill records must remain promotion-ineligible")

    safety = audit.get("safety", {})
    for key in ("upstream_code_copied", "upstream_scripts_executed", "upstream_hooks_enabled",
                "external_dependencies_installed", "existing_pandawa_skill_files_modified",
                "backup_or_archive_files_modified", "production_systems_accessed"):
        if safety.get(key) is not False:
            errors.append(f"safety.{key} must remain false")
    # Delivery status changes legitimately once the PR is merged.
    for key in ("main_modified", "merge_performed"):
        if not isinstance(safety.get(key), bool):
            errors.append(f"safety.{key} must be true or false")

    technical = audit.get("external_repository_technical_review", {})
    if technical.get("tree_and_entrypoint_reviews") != 10 or technical_review_exists is not True:
        errors.append("technical deep-review evidence for all ten repositories is required")
    if technical.get("upstream_files_copied") != 0 or technical.get("upstream_projects_installed_or_executed") != 0:
        errors.append("upstream copy/install/execute counts must remain zero")
    return errors


def main() -> int:
    try:
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        status = json.loads(STATUS.read_text(encoding="utf-8"))
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid or missing R1.3 evidence: {exc}")
        return 1

    errors = validate_payload(audit, status, registry, TECHNICAL_REVIEW.is_file())
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("OK: ten pinned repositories, license decisions, technical review, source-audit roll-up and preservation gates validated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
