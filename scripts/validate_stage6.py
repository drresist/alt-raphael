#!/usr/bin/env python3
"""Проверяет манифест этапа 6, boot.img v1 и docs/boot-image.md."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from boot import bootimg, ramdisk  # noqa: E402

MANIFEST = ROOT / "configs" / "stage6.json"
STAGE4 = ROOT / "configs" / "stage4.json"
STAGE5 = ROOT / "configs" / "stage5.json"
DOC = ROOT / "docs" / "boot-image.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def aligned(n: int) -> int:
    return bootimg.align(n)


def main() -> int:
    errors: list[str] = []
    try:
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        stage4 = json.loads(STAGE4.read_text(encoding="utf-8"))
        stage5 = json.loads(STAGE5.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"stage6: не читается манифест: {exc}")
        return 1
    if not DOC.is_file():
        print(f"stage6: нет {DOC.relative_to(ROOT)}")
        return 1
    doc = DOC.read_text(encoding="utf-8")

    for key, value in (("stage", 6), ("date", "2026-12-22"),
                       ("arch", "aarch64"), ("device", "raphael"),
                       ("boot_method", "path-a-ram-only")):
        if m.get(key) != value:
            errors.append(f"stage6: {key} = {m.get(key)!r}, ожидалось {value!r}")

    inputs = m.get("inputs", {})
    for name, expected in inputs.items():
        if not SHA256_RE.fullmatch(expected):
            errors.append(f"stage6: inputs[{name}] не SHA256")
            continue
        path = ROOT / name
        if not path.is_file():
            errors.append(f"stage6: нет входного файла {name}")
        elif sha256_file(path) != expected:
            errors.append(f"stage6: SHA256 {name} не совпадает")
    for name in ("boot/shim.S", "initramfs/init",
                 "scripts/stage6/build_boot.py",
                 "scripts/stage6/build_initramfs.sh"):
        if name not in inputs:
            errors.append(f"stage6: в inputs нет {name}")

    deps = m.get("dependencies", {})
    if deps.get("kernel_image", {}).get("sha256") != \
            stage4.get("artifacts", {}).get("ram_image", {}).get("sha256"):
        errors.append("stage6: kernel sha256 не совпадает со stage4 ram_image")
    if deps.get("dtb", {}).get("sha256") != \
            stage4.get("artifacts", {}).get("ram_ram_dtb", {}).get("sha256"):
        errors.append("stage6: dtb sha256 не совпадает со stage4")
    if deps.get("rootfs_tar_zst", {}).get("sha256") != \
            stage5.get("artifacts", {}).get("rootfs_tar_zst", {}).get("sha256"):
        errors.append("stage6: rootfs sha256 не совпадает со stage5")
    for key in ("soc_dtb_factory_sha256", "soc_dtb_board_sha256"):
        if not SHA256_RE.fullmatch(deps.get(key, "")):
            errors.append(f"stage6: dependencies.{key} не SHA256")

    hdr = m.get("header", {})
    fixed = {
        "header_version": 1, "header_size": 1648, "page_size": 4096,
        "kernel_addr": 0x8000, "ramdisk_addr": 0x01000000,
        "tags_addr": 0x100, "os_version": 0,
    }
    for key, value in fixed.items():
        if hdr.get(key) != value:
            errors.append(f"stage6: header.{key} = {hdr.get(key)!r}, ожидалось {value!r}")
    used = aligned(hdr.get("kernel_size", 0)) + aligned(hdr.get("ramdisk_size", 0)) + 4096
    if hdr.get("used") != used:
        errors.append("stage6: header.used не равен размеру v1 образа")
    if hdr.get("used") != m.get("artifacts", {}).get("boot_img", {}).get("size_bytes"):
        errors.append("stage6: размер boot.img не равен header.used")
    if not isinstance(hdr.get("cmdline"), str) or "rdinit=/init" not in hdr["cmdline"]:
        errors.append("stage6: cmdline должен содержать rdinit=/init")
    if not re.fullmatch(r"[0-9a-f]{40}", hdr.get("id_sha1", "")):
        errors.append("stage6: header.id_sha1 должен быть 40 hex")
    if hdr.get("used", 0) > 128 << 20:
        errors.append("stage6: boot.img не помещается в boot-раздел 128 МиБ")

    checks = m.get("checks", {})
    for key in ("header_v1_verified", "shim_host_test", "qemu_direct_multi_user",
                "qemu_shim_multi_user", "qemu_rootsearch_multi_user",
                "qemu_usb_configfs", "qemu_rescue_shell",
                "initramfs_device_nodes",
                "boot_fits_boot_partition"):
        if checks.get(key) is not True:
            errors.append(f"stage6: checks.{key} должен быть true")
    if checks.get("hardware_boot_tested") is not False:
        errors.append("stage6: hardware_boot_tested должен быть false")

    artifacts = m.get("artifacts", {})
    for name, entry in artifacts.items():
        if not isinstance(entry, dict):
            errors.append(f"stage6: artifacts.{name} не объект")
            continue
        if not SHA256_RE.fullmatch(entry.get("sha256", "")):
            errors.append(f"stage6: artifacts.{name}.sha256 не SHA256")
        if not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] <= 0:
            errors.append(f"stage6: artifacts.{name}.size_bytes")
        if not entry.get("path", "").startswith("artifacts/stage6/"):
            errors.append(f"stage6: artifacts.{name}.path вне artifacts/stage6/")
        path = ROOT / entry.get("path", "")
        if path.is_file() and sha256_file(path) != entry.get("sha256"):
            errors.append(f"stage6: SHA256 файла {path.name} не совпадает")

    # Если артефакты присутствуют, проверяем структуру boot.img и OMR1.
    boot_path = ROOT / artifacts.get("boot_img", {}).get("path", "")
    if boot_path.is_file():
        try:
            parsed = bootimg.unpack_header(boot_path.read_bytes())
            if parsed["cmdline"] != hdr["cmdline"]:
                errors.append("stage6: cmdline boot.img не совпадает с manifest")
            for key in ("kernel_size", "ramdisk_size", "used", "id_sha1"):
                if parsed[key] != hdr.get(key):
                    errors.append(f"stage6: boot.img {key} не совпадает с manifest")
            k, d, c, _ = ramdisk.split_ramdisk(parsed["ramdisk"])
            expected_parts = (
                ("kernel", k, deps["kernel_image"]["sha256"]),
                ("dtb", d, deps["dtb"]["sha256"]),
                ("initramfs", c, artifacts["initramfs"]["sha256"]),
            )
            for label, payload, expected in expected_parts:
                if hashlib.sha256(payload).hexdigest() != expected:
                    errors.append(f"stage6: OMR1 {label} не совпадает по SHA256")
            payload = parsed["kernel"]
            if not payload.startswith(b"UNCOMPRESSED_IMG"):
                errors.append("stage6: kernel payload без UNCOMPRESSED_IMG")
            else:
                shim_len, = struct.unpack_from("<I", payload, 16)
                shim = payload[20:20 + shim_len]
                soc = payload[20 + shim_len:]
                if hashlib.sha256(shim).hexdigest() != \
                        json.loads((ROOT / artifacts["boot_manifest"]["path"]).read_text())[
                            "shim_sha256"]:
                    errors.append("stage6: shim sha256 не совпадает с boot manifest")
                if hashlib.sha256(soc).hexdigest() != deps["soc_dtb_board_sha256"]:
                    errors.append("stage6: SOC DTB sha256 не совпадает")
        except (ValueError, KeyError, OSError) as exc:
            errors.append(f"stage6: boot.img не разбирается: {exc}")

    tokens = [
        deps.get("kernel_image", {}).get("sha256", ""),
        deps.get("dtb", {}).get("sha256", ""),
        deps.get("rootfs_tar_zst", {}).get("sha256", ""),
        deps.get("soc_dtb_factory_sha256", ""),
        deps.get("soc_dtb_board_sha256", ""),
        hdr.get("id_sha1", ""),
        str(hdr.get("used", "")),
        *(v.get("sha256", "") for v in artifacts.values() if isinstance(v, dict)),
    ]
    for token in tokens:
        if isinstance(token, str) and token and token not in doc:
            errors.append(f"stage6: значение {token} не найдено в docs/boot-image.md")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print("OK: манифест этапа 6 согласован с docs/boot-image.md и boot.img")
    return 0


if __name__ == "__main__":
    sys.exit(main())
