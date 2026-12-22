#!/usr/bin/env python3
"""Проверяет манифест этапа 5 и согласованность docs/rootfs.md."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs" / "stage5.json"
STAGE4 = ROOT / "configs" / "stage4.json"
DOC = ROOT / "docs" / "rootfs.md"
PACKAGE_LIST = ROOT / "rootfs" / "console.list"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_PACKAGES = {
    "systemd", "udev", "dbus", "NetworkManager", "openssh-server",
    "iproute2", "apt", "rpm", "bash", "kmod",
}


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
        stage4 = json.loads(STAGE4.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"stage5: не читается манифест: {exc}")
        return 1
    if not DOC.is_file():
        print(f"stage5: нет {DOC.relative_to(ROOT)}")
        return 1
    doc = DOC.read_text(encoding="utf-8")

    if m.get("stage") != 5:
        errors.append("stage5: stage должен быть 5")
    if m.get("date") != "2026-12-22":
        errors.append("stage5: date должен быть 2026-12-22")
    if m.get("arch") != "aarch64":
        errors.append("stage5: arch должен быть aarch64")
    if m.get("apt_snapshot") != "https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21":
        errors.append("stage5: apt_snapshot не совпадает с закреплённым срезом")

    packages = {
        line.strip() for line in PACKAGE_LIST.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    missing = sorted(REQUIRED_PACKAGES - packages)
    if missing:
        errors.append("stage5: в console.list нет обязательных пакетов: " + ", ".join(missing))

    inputs = m.get("inputs", {})
    if not isinstance(inputs, dict) or not inputs:
        errors.append("stage5: inputs должен быть непустым словарём")
    else:
        for name, expected in inputs.items():
            if not SHA256_RE.fullmatch(expected):
                errors.append(f"stage5: inputs[{name}] не SHA256")
                continue
            path = ROOT / name
            if not path.is_file():
                errors.append(f"stage5: нет входного файла {name}")
            elif sha256_file(path) != expected:
                errors.append(f"stage5: SHA256 {name} не совпадает с манифестом")
    for required in ("rootfs/console.list", "rootfs/prepare.sh",
                     "scripts/stage5/make_rootfs.sh",
                     "scripts/stage5/check_rootfs.py"):
        if required not in inputs:
            errors.append(f"stage5: в inputs нет {required}")

    artifacts = m.get("artifacts", {})
    if not isinstance(artifacts, dict) or not artifacts:
        errors.append("stage5: artifacts должен быть непустым словарём")
        artifacts = {}
    for name, entry in artifacts.items():
        if not isinstance(entry, dict):
            errors.append(f"stage5: artifacts.{name} не объект")
            continue
        if not SHA256_RE.fullmatch(entry.get("sha256", "")):
            errors.append(f"stage5: artifacts.{name}.sha256 не SHA256")
        if not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] <= 0:
            errors.append(f"stage5: artifacts.{name}.size_bytes не положительное число")
        if not entry.get("path", "").startswith("artifacts/stage5/"):
            errors.append(f"stage5: artifacts.{name}.path вне artifacts/stage5/")

    checks = m.get("checks", {})
    expected = {
        "package_count": 260,
        "systemd_version": "257.9-alt1",
        "module_count": stage4.get("checks", {}).get("module_count"),
        "module_release": "6.16.9-alt-raphael",
        "elf_files": 1140,
        "bad_architecture": 0,
        "missing_interpreter": 0,
        "empty_password_fields": 0,
        "password_hashes": 0,
        "key_files": 0,
        "machine_id_bytes": 0,
        "apt_check_ok": True,
        "qemu_multi_user": True,
        "rootfs_img_block_size": 4096,
        "rootfs_img_size_bytes": 1073741824,
    }
    for key, value in expected.items():
        if value is None:
            errors.append(f"stage5: нет checks.{key} в stage4")
        elif checks.get(key) != value:
            errors.append(f"stage5: checks.{key} = {checks.get(key)!r}, ожидалось {value!r}")
    image_sha = checks.get("rootfs_img_sha256", "")
    if not SHA256_RE.fullmatch(image_sha):
        errors.append("stage5: checks.rootfs_img_sha256 не SHA256")

    tokens = [
        image_sha,
        checks.get("systemd_version", ""),
        *(v.get("sha256", "") for v in artifacts.values() if isinstance(v, dict)),
        *inputs.values(),
    ]
    for token in tokens:
        if isinstance(token, str) and token and token not in doc:
            errors.append(f"stage5: значение {token} не найдено в docs/rootfs.md")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print("OK: манифест этапа 5 согласован с docs/rootfs.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
