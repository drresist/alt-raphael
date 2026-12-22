#!/usr/bin/env python3
"""Проверяет манифест этапа 7 и отчёт о первой загрузке на raphael."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from boot import bootimg, ramdisk  # noqa: E402

MANIFEST = ROOT / "configs" / "stage7.json"
REPORT = ROOT / "docs" / "reports" / "stage-7.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    errors: list[str] = []
    try:
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        report = REPORT.read_text(encoding="utf-8")
        stage4 = json.loads((ROOT / "configs" / "stage4.json").read_text(encoding="utf-8"))
        stage5 = json.loads((ROOT / "configs" / "stage5.json").read_text(encoding="utf-8"))
        stage6 = json.loads((ROOT / "configs" / "stage6.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"stage7: не читается манифест/отчёт: {exc}")
        return 1

    for key, value in (("stage", 7), ("date", "2026-12-22"),
                       ("arch", "aarch64"), ("device", "raphael"),
                       ("result", "success")):
        if m.get(key) != value:
            errors.append(f"stage7: {key} = {m.get(key)!r}, ожидалось {value!r}")

    deps = m.get("dependencies", {})
    expected = {
        "stage6_boot_img_sha256": stage6["artifacts"]["boot_img"]["sha256"],
        "kernel_image_sha256": stage4["artifacts"]["ram_image"]["sha256"],
        "ram_dtb_sha256": stage4["artifacts"]["ram_ram_dtb"]["sha256"],
        "rootfs_tar_zst_sha256": stage5["artifacts"]["rootfs_tar_zst"]["sha256"],
    }
    for key, value in expected.items():
        if deps.get(key) != value:
            errors.append(f"stage7: dependencies.{key} не совпадает с этапом-источником")
    for key in ("shim_sha256", "soc_dtb_board_sha256"):
        if not SHA256_RE.fullmatch(deps.get(key, "")):
            errors.append(f"stage7: dependencies.{key} не SHA256")

    boot = m.get("successful_boot", {})
    for key in ("image_sha256", "initramfs_sha256", "boot_manifest_sha256"):
        if not SHA256_RE.fullmatch(boot.get(key, "")):
            errors.append(f"stage7: successful_boot.{key} не SHA256")
    if not re.fullmatch(r"[0-9a-f]{40}", boot.get("id_sha1", "")):
        errors.append("stage7: successful_boot.id_sha1 не 40 hex")
    if boot.get("initrd_bytes") != boot.get("initramfs_size_bytes"):
        errors.append("stage7: initrd_bytes не равен размеру initramfs")
    try:
        if int(boot.get("initrd_end", "0"), 16) - int(boot.get("initrd_start", "0"), 16) != \
                boot.get("initrd_bytes"):
            errors.append("stage7: initrd_end - initrd_start не равен initrd_bytes")
    except ValueError:
        errors.append("stage7: initrd_start/end должны быть hex")

    checks = m.get("checks", {})
    required_true = (
        "backup_hashes_verified_before_and_after",
        "fastboot_allowlisted_fields_verified",
        "hardware_booted",
        "ram_rootfs_mounted",
        "systemd_multi_user_reached",
        "usb_gadget_configured",
        "usb_network_usb0",
        "serial_console_autologin",
        "ssh_publickey_login",
        "dmesg_journal_collected",
        "orange_fox_restored",
        "partition_hashes_unchanged",
    )
    for key in required_true:
        if checks.get(key) is not True:
            errors.append(f"stage7: checks.{key} должен быть true")
    if checks.get("canonical_stage6_boot_img_booted") is not False:
        errors.append("stage7: канонический stage6 boot.img не должен считаться загруженным")

    attempts = m.get("attempts", [])
    if len(attempts) != 4:
        errors.append("stage7: ожидается четыре аппаратных попытки")
    for i, attempt in enumerate(attempts):
        if not SHA256_RE.fullmatch(attempt.get("image_sha256", "")):
            errors.append(f"stage7: attempts[{i}].image_sha256 не SHA256")
        if not isinstance(attempt.get("result"), str):
            errors.append(f"stage7: attempts[{i}].result не строка")

    # Хеши успешного образа должны быть явно названы в отчёте.
    for key in ("image_sha256", "initramfs_sha256", "boot_manifest_sha256"):
        if boot.get(key, "") not in report:
            errors.append(f"stage7: {key} не найден в docs/reports/stage-7.md")
    for token in ("journalctl", "dmesg", "SSH", "OrangeFox"):
        if token not in report:
            errors.append(f"stage7: в отчёте нет {token}")
    if re.search(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b", report):
        errors.append("stage7: в отчёте похоже на MAC-адрес")
    if "fe80::" in report:
        errors.append("stage7: в отчёте не должно быть конкретного IPv6 link-local")

    artifacts = m.get("artifacts", {})
    for name, entry in artifacts.items():
        if not isinstance(entry, dict):
            errors.append(f"stage7: artifacts.{name} не объект")
            continue
        if not SHA256_RE.fullmatch(entry.get("sha256", "")):
            errors.append(f"stage7: artifacts.{name}.sha256 не SHA256")
        if not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] <= 0:
            errors.append(f"stage7: artifacts.{name}.size_bytes")
        if not entry.get("path", "").startswith("artifacts/stage7/"):
            errors.append(f"stage7: artifacts.{name}.path вне artifacts/stage7/")
        path = ROOT / entry.get("path", "")
        if path.is_file() and sha256_file(path) != entry.get("sha256"):
            errors.append(f"stage7: SHA256 файла {path.name} не совпадает")

    # Если артефакты присутствуют, проверяем сам успешный boot.img и OMR1.
    image_path = ROOT / boot.get("image_path", "")
    manifest_path = ROOT / boot.get("boot_manifest_path", "")
    if image_path.is_file() and manifest_path.is_file():
        try:
            bm = json.loads(manifest_path.read_text(encoding="utf-8"))
            if sha256_file(image_path) != boot.get("image_sha256"):
                errors.append("stage7: SHA256 успешного boot.img не совпадает")
            if bm.get("boot_sha256") != boot.get("image_sha256"):
                errors.append("stage7: boot_sha256 не совпадает с manifest")
            if bm.get("boot_bytes") != boot.get("image_size_bytes"):
                errors.append("stage7: размер boot.img не совпадает с manifest")
            if bm.get("initramfs_sha256") != boot.get("initramfs_sha256"):
                errors.append("stage7: initramfs_sha256 не совпадает с manifest")
            if bm.get("kernel_sha256") != deps.get("kernel_image_sha256"):
                errors.append("stage7: kernel_sha256 не совпадает с dependencies")
            if bm.get("dtb_sha256") != deps.get("ram_dtb_sha256"):
                errors.append("stage7: dtb_sha256 не совпадает с dependencies")
            if int(bm["header"]["ramdisk_size"], 16) != boot.get("ramdisk_size_bytes"):
                errors.append("stage7: ramdisk_size_bytes не совпадает с manifest")
            parsed = bootimg.unpack_header(image_path.read_bytes())
            if parsed["cmdline"] != bm["header"]["cmdline"]:
                errors.append("stage7: cmdline boot.img не совпадает с manifest")
            for key in ("kernel_size", "ramdisk_size", "used"):
                if parsed[key] != int(bm["header"][key], 16):
                    errors.append(f"stage7: boot.img {key} не совпадает с manifest")
            if parsed["id_sha1"] != bm["header"]["id_sha1"]:
                errors.append("stage7: boot.img id_sha1 не совпадает с manifest")
            k, d, c, _ = ramdisk.split_ramdisk(parsed["ramdisk"])
            for label, payload, digest in (
                ("kernel", k, deps["kernel_image_sha256"]),
                ("dtb", d, deps["ram_dtb_sha256"]),
                ("initramfs", c, boot["initramfs_sha256"]),
            ):
                if hashlib.sha256(payload).hexdigest() != digest:
                    errors.append(f"stage7: OMR1 {label} не совпадает по SHA256")
        except (OSError, ValueError, KeyError) as exc:
            errors.append(f"stage7: успешный boot.img не разбирается: {exc}")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print("OK: манифест этапа 7 согласован с отчётом и успешным boot.img")
    return 0


if __name__ == "__main__":
    sys.exit(main())
