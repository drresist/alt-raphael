#!/usr/bin/env python3
"""Скачать и проверить входы этапа 1 по configs/stage1.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "configs" / "stage1.json"


def digest(path: Path, name: str) -> str:
    h = hashlib.new(name)
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check(path: Path, entry: dict) -> list[str]:
    errors: list[str] = []
    if path.stat().st_size != entry["size_bytes"]:
        errors.append(
            f"{path}: размер {path.stat().st_size}, ожидался {entry['size_bytes']}"
        )
    actual_sha = digest(path, "sha256")
    if actual_sha != entry["sha256"]:
        errors.append(f"{path}: SHA256 {actual_sha}, ожидался {entry['sha256']}")
    if entry.get("b2sum"):
        actual_b2 = digest(path, "blake2b")
        if actual_b2 != entry["b2sum"]:
            errors.append(f"{path}: BLAKE2b {actual_b2}, ожидался {entry['b2sum']}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest",
        type=Path,
        default=ROOT / "artifacts" / "stage1" / "downloads",
        help="каталог для скачанных файлов (по умолчанию artifacts/stage1/downloads)",
    )
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = [manifest["official_image"], manifest["build_host_image"]]
    b2sum = manifest["official_image"].get("b2sum")
    if not isinstance(b2sum, str) or not re.fullmatch(r"[0-9a-f]{128}", b2sum):
        print("для официального образа нужен BLAKE2b-512", file=sys.stderr)
        return 1
    args.dest.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        if Path(entry["file"]).name != entry["file"] or entry["file"] in ("", ".."):
            print("некорректное имя файла в манифесте", file=sys.stderr)
            return 1
        path = args.dest / entry["file"]
        if path.exists():
            errors = check(path, entry)
            if not errors:
                print(f"OK: {entry['file']} ({entry['sha256']})")
                continue
            print("\n".join(errors), file=sys.stderr)
            print(f"повторно скачиваю {entry['file']}", file=sys.stderr)
        # До проверки новой копии оставляем существующий файл нетронутым.
        with tempfile.TemporaryDirectory(dir=args.dest) as tmp:
            part = Path(tmp) / entry["file"]
            print(f"скачиваю {entry['url']}", flush=True)
            try:
                subprocess.run(
                    ["curl", "-fL", "--proto", "=https", "--retry", "5",
                     "-o", str(part), "--", entry["url"]],
                    check=True,
                )
            except (OSError, subprocess.CalledProcessError) as exc:
                print(f"не удалось скачать {entry['file']}: {exc}", file=sys.stderr)
                return 1
            errors = check(part, entry)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            part.replace(path)
        print(f"OK: {entry['file']} ({entry['sha256']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
