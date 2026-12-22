#!/usr/bin/env python3
"""Проверяет манифест этапа 1 и его согласованность с документацией."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs" / "stage1.json"
DOC = ROOT / "docs" / "build-environment.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
BLAKE2B_RE = re.compile(r"^[0-9a-f]{128}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def check_sha256(value: object) -> bool:
    return isinstance(value, str) and bool(SHA256_RE.fullmatch(value))


def main() -> int:
    errors: list[str] = []
    try:
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"stage1: не читается {MANIFEST.relative_to(ROOT)}: {exc}")
        return 1
    if not DOC.is_file():
        print(f"stage1: нет {DOC.relative_to(ROOT)}")
        return 1
    doc = DOC.read_text(encoding="utf-8")

    if m.get("stage") != 1:
        errors.append("stage1: stage должен быть 1")
    for key, expected in (
        ("arch", "aarch64"),
        ("branch", "p11"),
        ("profile", "def"),
        ("target", "vm/alt-mobile-phosh-def.img.xz"),
    ):
        if m.get(key) != expected:
            errors.append(f"stage1: {key} = {m.get(key)!r}, ожидалось {expected!r}")

    profiles = m.get("mkimage_profiles", {})
    commit = profiles.get("commit", "")
    if not isinstance(commit, str) or not COMMIT_RE.fullmatch(commit):
        errors.append("stage1: mkimage_profiles.commit должен быть 40 hex")
    if not profiles.get("url", "").startswith("https://"):
        errors.append("stage1: mkimage_profiles.url должен быть https://")

    snapshot = m.get("apt_snapshot", {})
    if snapshot.get("date") != "2026-03-21":
        errors.append("stage1: дата среза пакетов должна быть 2026-03-21")
    if snapshot.get("url") != "https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21":
        errors.append("stage1: URL не соответствует архивному срезу p11 за 2026-03-21")
    if snapshot.get("components") != ["aarch64 classic", "noarch classic"]:
        errors.append("stage1: компоненты APT не соответствуют build_def.sh")
    indices = snapshot.get("indices_sha256", {})
    if not isinstance(indices, dict):
        indices = {}
    expected_indices = {f"{arch}/base/pkglist.classic.xz" for arch in ("aarch64", "noarch")}
    if set(indices) != expected_indices:
        errors.append("stage1: нужны индексы classic для aarch64 и noarch")
    for name, digest in indices.items():
        if not check_sha256(digest):
            errors.append(f"stage1: некорректный SHA256 индекса {name}")

    for key in ("official_image", "build_host_image"):
        entry = m.get(key, {})
        for field in ("file", "url", "sha256", "size_bytes"):
            if not entry.get(field):
                errors.append(f"stage1: {key}.{field} отсутствует")
        if not check_sha256(entry.get("sha256")):
            errors.append(f"stage1: {key}.sha256 должен быть 64 hex")
        if not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] <= 0:
            errors.append(f"stage1: {key}.size_bytes должен быть положительным")
        if not str(entry.get("url", "")).startswith("https://"):
            errors.append(f"stage1: {key}.url должен быть https://")
    official = m.get("official_image", {})
    b2sum = official.get("b2sum")
    if not isinstance(b2sum, str) or not BLAKE2B_RE.fullmatch(b2sum):
        errors.append("stage1: official_image.b2sum должен быть 128 hex (BLAKE2b-512)")

    result = m.get("result", {})
    for field in ("file", "sha256", "size_bytes"):
        if not result.get(field):
            errors.append(f"stage1: result.{field} отсутствует")
    if result and not check_sha256(result.get("sha256")):
        errors.append("stage1: result.sha256 должен быть 64 hex")

    for section, key, name in (
        ("build_host", "rpm_manifest", "configs/stage1-host-rpm-manifest.txt"),
        ("result", "image_rpm_manifest", "configs/stage1-image-rpm-manifest.txt"),
    ):
        entry = m.get(section, {})
        if entry.get(key) != name:
            errors.append(f"stage1: {section}.{key} должен быть {name}")
        try:
            actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        except OSError as exc:
            errors.append(f"stage1: не читается {name}: {exc}")
            continue
        if actual != entry.get(key + "_sha256"):
            errors.append(f"stage1: SHA256 файла {name} не совпадает с манифестом")

    # Документация должна называть те же значения, что и манифест.
    for token in (
        commit,
        b2sum,
        *indices.values(),
        official.get("sha256"),
        m.get("build_host_image", {}).get("sha256"),
        result.get("sha256"),
    ):
        if isinstance(token, str) and token and token not in doc:
            errors.append(f"stage1: значение {token} из манифеста не найдено в docs/build-environment.md")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print("OK: манифест этапа 1 согласован с docs/build-environment.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
