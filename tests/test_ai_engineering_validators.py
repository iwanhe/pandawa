from __future__ import annotations

import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.audit_skill_library import _audit_archive
from scripts.validate_canonical_skill_registry import _resolve_repo_file, _tree_drift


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


class RegistryTreeDriftTests(unittest.TestCase):
    CONTENT = b"---\nname: sample\n---\n"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.skill = self._write("skills/sample/SKILL.md", self.CONTENT)
        header = f"blob {len(self.CONTENT)}\0".encode()
        self.entries = [{
            "path": "skills/sample/SKILL.md",
            "blob_sha": hashlib.sha1(header + self.CONTENT).hexdigest(),
        }]

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, relative, content):
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return target

    def test_accepts_unchanged_skill(self):
        self.assertEqual([], _tree_drift(self.root, self.entries))

    def test_rejects_edited_skill_content(self):
        self.skill.write_bytes(self.CONTENT + b"tampered\n")
        errors = _tree_drift(self.root, self.entries)
        self.assertEqual(1, len(errors))
        self.assertIn("content SHA mismatch", errors[0])

    def test_rejects_unregistered_skill(self):
        self._write("skills/new-skill/SKILL.md", b"new")
        errors = _tree_drift(self.root, self.entries)
        self.assertEqual(["unregistered active skill: skills/new-skill/SKILL.md"], errors)

    def test_ignores_backup_snapshots(self):
        self._write("skills/_backup_old/sample/SKILL.md", b"old")
        self.assertEqual([], _tree_drift(self.root, self.entries))

    def test_accepts_windows_crlf_checkout(self):
        self.skill.write_bytes(self.CONTENT.replace(b"\n", b"\r\n"))
        self.assertEqual([], _tree_drift(self.root, self.entries))


if __name__ == "__main__":
    unittest.main()
