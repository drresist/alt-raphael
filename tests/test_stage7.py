"""Локальные проверки манифеста и отчёта этапа 7."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_stage7


class Stage7ManifestTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.config = Path(work.name) / "stage7.json"
        self.data = json.loads(validate_stage7.MANIFEST.read_text(encoding="utf-8"))

    def validate(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(validate_stage7, "MANIFEST", self.config), \
                contextlib.redirect_stdout(io.StringIO()):
            return validate_stage7.main()

    def test_manifest_is_valid(self):
        self.assertEqual(self.validate(), 0)

    def test_hardware_boot_is_required(self):
        self.data["checks"]["hardware_booted"] = False
        self.assertEqual(self.validate(), 1)

    def test_canonical_stage6_image_is_not_claimed_booted(self):
        self.data["checks"]["canonical_stage6_boot_img_booted"] = True
        self.assertEqual(self.validate(), 1)

    def test_dependency_must_match_stage4(self):
        self.data["dependencies"]["kernel_image_sha256"] = "0" * 64
        self.assertEqual(self.validate(), 1)

    def test_four_hardware_attempts_are_recorded(self):
        self.data["attempts"].pop()
        self.assertEqual(self.validate(), 1)

    def test_report_must_name_the_successful_image(self):
        self.data["successful_boot"]["image_sha256"] = "1" * 64
        self.assertEqual(self.validate(), 1)


if __name__ == "__main__":
    unittest.main()
