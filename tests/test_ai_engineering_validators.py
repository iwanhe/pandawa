from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.audit_skill_library import _audit_archive
from scripts.validate_canonical_skill_registry import _resolve_repo_file


class ArchiveAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.archive = self.root / "sample.zip"

    def tearDown(self):
        self.tmp.cleanup()

    def test_accepts_small_stored_or_deflated_archive(self):
        with zipfile.ZipFile(self.archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("skill/SKILL.md", "name: sample\n")
        errors = []
        self.assertTrue(_audit_archive(self.archive, self.root, errors))
        self.assertEqual([], errors)

    def test_rejects_parent_traversal_before_reading_members(self):
        with zipfile.ZipFile(self.archive, "w") as zf:
            zf.writestr("../outside.txt", "unsafe")
        errors = []
        self.assertFalse(_audit_archive(self.archive, self.root, errors))
        self.assertTrue(any("unsafe archive path" in error for error in errors))

    def test_rejects_high_compression_ratio(self):
        with zipfile.ZipFile(self.archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("large.txt", "A" * (2 * 1024 * 1024))
        errors = []
        self.assertFalse(_audit_archive(self.archive, self.root, errors))
        self.assertTrue(any("compression ratio exceeds" in error for error in errors))


class RegistryPathTests(unittest.TestCase):
    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertIsNone(_resolve_repo_file(root, "../outside.txt"))

    def test_accepts_file_inside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills").mkdir()
            target = root / "skills" / "SKILL.md"
            target.write_text("safe", encoding="utf-8")
            self.assertEqual(target.resolve(), _resolve_repo_file(root, "skills/SKILL.md"))

    def test_rejects_symlink_escape(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            external = Path(outside) / "outside.txt"
            external.write_text("outside", encoding="utf-8")
            (root / "escape.txt").symlink_to(external)
            self.assertIsNone(_resolve_repo_file(root, "escape.txt"))


if __name__ == "__main__":
    unittest.main()
