#!/usr/bin/env python3
"""Проверяет манифест этапа 4 и согласованность docs/kernel.md."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs" / "stage4.json"
DOC = ROOT / "docs" / "kernel.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SHA512_RE = re.compile(r"^[0-9a-f]{128}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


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
    except (OSError, json.JSONDecodeError) as exc:
        print(f"stage4: не читается {MANIFEST.relative_to(ROOT)}: {exc}")
        return 1
    if not DOC.is_file():
        print(f"stage4: нет {DOC.relative_to(ROOT)}")
        return 1
    doc = DOC.read_text(encoding="utf-8")

    if m.get("stage") != 4:
        errors.append("stage4: stage должен быть 4")
    if m.get("arch") != "aarch64":
        errors.append("stage4: arch должен быть aarch64")
    if m.get("date") != "2026-12-22":
        errors.append("stage4: date должен быть 2026-12-22")

    source = m.get("source", {})
    if not COMMIT_RE.fullmatch(source.get("commit", "")):
        errors.append("stage4: source.commit должен быть 40 hex")
    if source.get("version") != "6.16.9":
        errors.append("stage4: source.version должен быть 6.16.9")
    if source.get("branch") != "linux-xiaomi-6.16.y":
        errors.append("stage4: source.branch должен быть linux-xiaomi-6.16.y")
    if not str(source.get("url", "")).startswith("https://github.com/"):
        errors.append("stage4: source.url должен быть GitHub URL")
    if not SHA256_RE.fullmatch(source.get("sha256", "")):
        errors.append("stage4: source.sha256 должен быть 64 hex")
    if not SHA512_RE.fullmatch(source.get("sha512", "")):
        errors.append("stage4: source.sha512 должен быть 128 hex")
    if not isinstance(source.get("size_bytes"), int) or source["size_bytes"] <= 0:
        errors.append("stage4: source.size_bytes должен быть положительным")
    archive_sha512 = source.get("sha512", "")
    archive_sha256 = source.get("sha256", "")

    nura = m.get("nura_config", {})
    if not SHA256_RE.fullmatch(nura.get("sha256", "")):
        errors.append("stage4: nura_config.sha256 должен быть 64 hex")
    nura_config_sha = nura.get("sha256", "")

    inputs = m.get("inputs", {})
    if not isinstance(inputs, dict) or not inputs:
        errors.append("stage4: inputs должен быть непустым словарём path -> sha256")
    else:
        for name, expected in inputs.items():
            if not SHA256_RE.fullmatch(expected):
                errors.append(f"stage4: inputs[{name}] не SHA256")
                continue
            path = ROOT / name
            if not path.is_file():
                errors.append(f"stage4: нет входного файла {name}")
            elif sha256_file(path) != expected:
                errors.append(f"stage4: SHA256 {name} не совпадает с манифестом")

    for required in (
        "kernel/config/full.config",
        "kernel/config/ram.config",
        "kernel/config/qemu-test.config",
        "kernel/raphael-ram.dts",
        "kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch",
    ):
        if required not in inputs:
            errors.append(f"stage4: в inputs нет {required}")

    artifacts = m.get("artifacts", {})
    if not isinstance(artifacts, dict) or not artifacts:
        errors.append("stage4: artifacts должен быть непустым словарём")
    else:
        for name, entry in artifacts.items():
            if not isinstance(entry, dict):
                errors.append(f"stage4: artifacts.{name} не объект")
                continue
            if not SHA256_RE.fullmatch(entry.get("sha256", "")):
                errors.append(f"stage4: artifacts.{name}.sha256 не SHA256")
            if not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] <= 0:
                errors.append(f"stage4: artifacts.{name}.size_bytes не положительное число")
            if not entry.get("path", "").startswith("artifacts/stage4/"):
                errors.append(f"stage4: artifacts.{name}.path вне artifacts/stage4/")

    checks = m.get("checks", {})
    if checks.get("module_vermagic") != "6.16.9-alt-raphael SMP mod_unload aarch64":
        errors.append("stage4: неверный checks.module_vermagic")
    for key in ("module_count", "build_warnings"):
        if not isinstance(checks.get(key), int):
            errors.append(f"stage4: checks.{key} должен быть числом")
    if checks.get("reproducible") is not True:
        errors.append("stage4: checks.reproducible должен быть true")

    if not isinstance(m.get("build", {}).get("toolchain"), str):
        errors.append("stage4: build.toolchain отсутствует")
    if m.get("build", {}).get("source_date_epoch") != 1797897600:
        errors.append("stage4: build.source_date_epoch должен быть 1797897600")

    for token in (source.get("commit"), archive_sha512, archive_sha256,
                  nura_config_sha, *(e.get("sha256") for e in artifacts.values())):
        if isinstance(token, str) and token and token not in doc:
            errors.append(f"stage4: значение {token} не найдено в docs/kernel.md")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print("OK: манифест этапа 4 согласован с docs/kernel.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
