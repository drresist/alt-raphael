"""Локальные проверки этапа 1 без сети, hasher и больших образов."""

import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_stage1
from scripts.stage1 import fetch_inputs


class Stage1Test(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.dest = Path(work.name)
        self.config = self.dest / "stage1.json"
        self.data = json.loads(validate_stage1.MANIFEST.read_text(encoding="utf-8"))

    def validate(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(validate_stage1, "MANIFEST", self.config), contextlib.redirect_stdout(io.StringIO()):
            return validate_stage1.main()

    def test_blake2b_512(self):
        self.assertEqual(self.validate(), 0)
        official = self.data["official_image"]
        for value in ("0" * 64, "z" * 128, None):
            with self.subTest(value=value):
                official["b2sum"] = value
                self.assertEqual(self.validate(), 1)
        del official["b2sum"]
        self.assertEqual(self.validate(), 1)

    def test_missing_index(self):
        self.data["apt_snapshot"]["indices_sha256"].pop("noarch/base/pkglist.classic.xz")
        self.assertEqual(self.validate(), 1)

    def test_snapshot_matches_build_sources(self):
        snapshot = self.data["apt_snapshot"]
        snapshot["url"] = snapshot["url"].replace("/03/21", "/03/22")
        self.assertEqual(self.validate(), 1)

    def test_host_rpm_digest(self):
        self.data["build_host"]["rpm_manifest_sha256"] = "0" * 64
        self.assertEqual(self.validate(), 1)

    def test_official_digest_required_before_fetch(self):
        del self.data["official_image"]["b2sum"]
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(fetch_inputs, "MANIFEST", self.config), \
                patch.object(sys, "argv", ["fetch_inputs", "--dest", str(self.dest)]), \
                patch.object(subprocess, "run") as curl, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fetch_inputs.main(), 1)
            curl.assert_not_called()

    def test_download_replaces_old_file_only_after_verification(self):
        old, good = b"old", b"new"
        for field in ("official_image", "build_host_image"):
            item = self.data[field]
            item.update(size_bytes=len(good), sha256=hashlib.sha256(good).hexdigest())
            if field == "official_image":
                item["b2sum"] = hashlib.blake2b(good).hexdigest()
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        image = self.dest / self.data["official_image"]["file"]
        image.write_bytes(old)
        (self.dest / self.data["build_host_image"]["file"]).write_bytes(good)

        def fake_curl(argv, check):
            self.assertEqual(image.read_bytes(), old)
            if response is None:
                raise subprocess.CalledProcessError(1, argv)
            Path(argv[argv.index("-o") + 1]).write_bytes(response)

        with patch.object(fetch_inputs, "MANIFEST", self.config), \
                patch.object(sys, "argv", ["fetch_inputs", "--dest", str(self.dest)]), \
                patch.object(subprocess, "run", side_effect=fake_curl) as curl, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for response in (None, b"bad", good):
                with self.subTest(response=response):
                    self.assertEqual(fetch_inputs.main(), 0 if response == good else 1)
                    self.assertEqual(image.read_bytes(), good if response == good else old)
            self.assertEqual(fetch_inputs.main(), 0)
            self.assertEqual(curl.call_count, 3)
