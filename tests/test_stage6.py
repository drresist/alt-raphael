"""Локальные проверки манифеста этапа 6, boot v1 и OMR1."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from boot import bootimg, ramdisk
from scripts import validate_stage6
from scripts.stage6 import fix_cpio_devices


def newc(name: str, mode: int, content: bytes = b"") -> bytes:
    fields = [0, mode, 0, 0, 1, 0, len(content), 0, 0, 0, 0, len(name) + 1, 0]
    header = b"070701" + b"".join(f"{value:08X}".encode() for value in fields)
    name_bytes = name.encode() + b"\0"
    return (header + name_bytes + b"\0" * (-(len(header) + len(name_bytes)) % 4)
            + content + b"\0" * (-len(content) % 4))


def cpio_entries(data: bytes):
    pos = 0
    while pos + 110 <= len(data):
        fields = [int(data[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16)
                  for i in range(13)]
        name_size, size = fields[11], fields[6]
        name = data[pos + 110:pos + 110 + name_size - 1].decode()
        yield name, fields[1], fields[9], fields[10]
        pos = (pos + 110 + name_size + 3) & ~3
        pos = (pos + size + 3) & ~3
        if name == "TRAILER!!!":
            break


class BootImageTest(unittest.TestCase):
    def test_v1_roundtrip(self):
        kernel = b"K" * 5000
        rd = b"R" * 9000
        data = bootimg.pack_bootimage(kernel=kernel, ramdisk=rd, cmdline="console=tty0 rdinit=/init")
        parsed = bootimg.unpack_header(data)
        self.assertEqual(parsed["kernel"], kernel)
        self.assertEqual(parsed["ramdisk"], rd)
        self.assertEqual(parsed["header_version"], 1)
        self.assertEqual(parsed["page_size"], 4096)
        self.assertEqual(parsed["kernel_addr"], 0x8000)
        self.assertEqual(parsed["ramdisk_addr"], 0x01000000)
        self.assertEqual(parsed["used"], len(data))

    def test_bad_id_is_rejected(self):
        data = bytearray(bootimg.pack_bootimage(
            kernel=b"K" * 10, ramdisk=b"R" * 10, cmdline="x"))
        data[580] ^= 1
        with self.assertRaises(ValueError):
            bootimg.unpack_header(bytes(data))

    def test_omr1_roundtrip(self):
        kernel, dtb, cpio = b"K" * 13, b"D" * 17, b"C" * 19
        blob = ramdisk.pack_ramdisk(kernel, dtb, cpio)
        self.assertEqual(ramdisk.split_ramdisk(blob)[:3], (kernel, dtb, cpio))

    def test_cpio_device_nodes_are_patched(self):
        data = (newc("dev/console", 0o100600) + newc("dev/null", 0o100666)
                + newc("TRAILER!!!", 0))
        patched = fix_cpio_devices.patch(data)
        entries = {name: (mode, major, minor)
                   for name, mode, major, minor in cpio_entries(patched)}
        for name, major, minor in (("dev/console", 5, 1), ("dev/null", 1, 3)):
            self.assertEqual(entries[name][0] & 0o170000, 0o020000)
            self.assertEqual(entries[name][1:], (major, minor))


class Stage6ManifestTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.config = Path(work.name) / "stage6.json"
        self.data = json.loads(validate_stage6.MANIFEST.read_text(encoding="utf-8"))

    def validate(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        with patch.object(validate_stage6, "MANIFEST", self.config), \
                contextlib.redirect_stdout(io.StringIO()):
            return validate_stage6.main()

    def test_manifest_is_valid(self):
        self.assertEqual(self.validate(), 0)

    def test_header_geometry_is_checked(self):
        self.data["header"]["page_size"] = 2048
        self.assertEqual(self.validate(), 1)

    def test_cmdline_needs_rdinit(self):
        self.data["header"]["cmdline"] = "console=tty0"
        self.assertEqual(self.validate(), 1)

    def test_hardware_boot_flag_must_be_false(self):
        self.data["checks"]["hardware_boot_tested"] = True
        self.assertEqual(self.validate(), 1)

    def test_required_evidence_is_true(self):
        self.data["checks"]["qemu_shim_multi_user"] = False
        self.assertEqual(self.validate(), 1)

    def test_dependency_must_match_stage4(self):
        self.data["dependencies"]["kernel_image"]["sha256"] = "0" * 64
        self.assertEqual(self.validate(), 1)

    def test_docs_must_name_the_boot_hash(self):
        self.data["artifacts"]["boot_img"]["sha256"] = "1" * 64
        self.assertEqual(self.validate(), 1)


if __name__ == "__main__":
    unittest.main()
