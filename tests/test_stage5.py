"""Локальные проверки манифеста этапа 5 без hasher и образов."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_stage5


class Stage5Test(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.config = Path(work.name) / "stage5.json"
        self.data = json.loads(validate_stage5.MANIFEST.read_text(encoding="utf-8"))

    def validate(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(validate_stage5, "MANIFEST", self.config), \
                contextlib.redirect_stdout(io.StringIO()):
            return validate_stage5.main()

    def test_manifest_is_valid(self):
        self.assertEqual(self.validate(), 0)

    def test_input_digest_is_checked(self):
        self.data["inputs"]["rootfs/console.list"] = "0" * 64
        self.assertEqual(self.validate(), 1)

    def test_artifact_digest_format_is_checked(self):
        self.data["artifacts"]["rootfs_tar_zst"]["sha256"] = "bad"
        self.assertEqual(self.validate(), 1)

    def test_security_checks_are_required(self):
        for key, bad in (("empty_password_fields", 1), ("key_files", 1),
                         ("machine_id_bytes", 33), ("qemu_multi_user", False)):
            with self.subTest(key=key):
                original = self.data["checks"][key]
                self.data["checks"][key] = bad
                self.assertEqual(self.validate(), 1)
                self.data["checks"][key] = original

    def test_document_mentions_artifact_hash(self):
        self.data["artifacts"]["rootfs_tar_zst"]["sha256"] = "1" * 64
        self.assertEqual(self.validate(), 1)

    def test_module_count_matches_stage4(self):
        self.data["checks"]["module_count"] = 1
        self.assertEqual(self.validate(), 1)


if __name__ == "__main__":
    unittest.main()
