"""Локальные проверки манифеста этапа 4 без сборки ядра."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_stage4


class Stage4Test(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.config = Path(work.name) / "stage4.json"
        self.data = json.loads(validate_stage4.MANIFEST.read_text(encoding="utf-8"))

    def validate(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(validate_stage4, "MANIFEST", self.config), \
                contextlib.redirect_stdout(io.StringIO()):
            return validate_stage4.main()

    def test_manifest_is_valid(self):
        self.assertEqual(self.validate(), 0)

    def test_source_pin_is_required(self):
        self.data["source"]["commit"] = "0" * 40
        self.assertEqual(self.validate(), 1)

    def test_input_digest_is_checked(self):
        self.data["inputs"]["kernel/config/full.config"] = "0" * 64
        self.assertEqual(self.validate(), 1)

    def test_artifact_digest_format_is_checked(self):
        self.data["artifacts"]["full_image_gz"]["sha256"] = "bad"
        self.assertEqual(self.validate(), 1)

    def test_reproducibility_and_vermagic_are_required(self):
        self.data["checks"]["reproducible"] = False
        self.assertEqual(self.validate(), 1)
        self.data["checks"]["reproducible"] = True
        self.data["checks"]["module_vermagic"] = "other"
        self.assertEqual(self.validate(), 1)

    def test_document_mentions_manifest_values(self):
        self.data["source"]["sha512"] = "1" * 128
        self.assertEqual(self.validate(), 1)


if __name__ == "__main__":
    unittest.main()
