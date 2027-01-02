from __future__ import annotations

import unittest

from scripts.validate_r1_3_audit import validate_payload


def valid_payload():
    repositories = [
        {"repository": f"owner/repo-{i}", "commit": f"{i:040x}", "license": "MIT", "decision": "benchmark"}
        for i in range(10)
    ]
    audit = {
        "external_repositories": repositories,
        "pandawa_inventory": {
            "source_review": {
                "batches": 18,
                "reviewed_file_records": 135,
                "unique_paths": 134,
                "findings": 113,
                "severity": {"high": 36, "medium": 74, "low": 3},
            }
        },
        "safety": {
            "upstream_code_copied": False,
            "upstream_scripts_executed": False,
            "upstream_hooks_enabled": False,
            "external_dependencies_installed": False,
            "existing_pandawa_skill_files_modified": False,
            "backup_or_archive_files_modified": False,
            "production_systems_accessed": False,
            "main_modified": False,
            "merge_performed": False,
        },
        "external_repository_technical_review": {
            "tree_and_entrypoint_reviews": 10,
            "upstream_files_copied": 0,
            "upstream_projects_installed_or_executed": 0,
        },
    }
    status = {"r1_2_2": {"audit_summary": {
        "source_review_batches": 18,
        "unique_reviewed_paths": 134,
        "findings": 113,
        "severity_counts": {"high": 36, "medium": 74, "low": 3},
    }}}
    registry = {"entries": [{"promotion_eligible": False} for _ in range(241)]}
    return audit, status, registry


class R13AuditValidationTests(unittest.TestCase):
    def test_accepts_consistent_evidence(self):
        audit, status, registry = valid_payload()
        self.assertEqual([], validate_payload(audit, status, registry, True))

    def test_rejects_missing_repository(self):
        audit, status, registry = valid_payload()
        audit["external_repositories"].pop()
        errors = validate_payload(audit, status, registry, True)
        self.assertTrue(any("exactly ten" in error for error in errors))

    def test_rejects_invalid_sha(self):
        audit, status, registry = valid_payload()
        audit["external_repositories"][0]["commit"] = "not-a-sha"
        errors = validate_payload(audit, status, registry, True)
        self.assertTrue(any("40-character SHA" in error for error in errors))

    def test_rejects_rollup_drift(self):
        audit, status, registry = valid_payload()
        audit["pandawa_inventory"]["source_review"]["findings"] = 103
        errors = validate_payload(audit, status, registry, True)
        self.assertTrue(any("findings must equal 113" in error for error in errors))

    def test_rejects_promotion_and_missing_technical_review(self):
        audit, status, registry = valid_payload()
        registry["entries"][0]["promotion_eligible"] = True
        errors = validate_payload(audit, status, registry, False)
        self.assertTrue(any("promotion-ineligible" in error for error in errors))
        self.assertTrue(any("technical deep-review" in error for error in errors))

    def test_accepts_registry_growth(self):
        audit, status, registry = valid_payload()
        registry["entries"].append({"promotion_eligible": False})
        self.assertEqual([], validate_payload(audit, status, registry, True))

    def test_rejects_empty_registry(self):
        audit, status, registry = valid_payload()
        registry["entries"] = []
        errors = validate_payload(audit, status, registry, True)
        self.assertTrue(any("canonical registry" in error for error in errors))

    def test_accepts_truthful_merge_status(self):
        audit, status, registry = valid_payload()
        audit["safety"]["main_modified"] = True
        audit["safety"]["merge_performed"] = True
        self.assertEqual([], validate_payload(audit, status, registry, True))

    def test_rejects_missing_merge_status(self):
        audit, status, registry = valid_payload()
        del audit["safety"]["merge_performed"]
        errors = validate_payload(audit, status, registry, True)
        self.assertEqual(["safety.merge_performed must be true or false"], errors)


if __name__ == "__main__":
    unittest.main()
