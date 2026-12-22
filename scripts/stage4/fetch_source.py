#!/usr/bin/env python3
"""Скачать и проверить закреплённый архив ядра этапа 4."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "configs" / "stage4.json"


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
    for field, algo in (("sha256", "sha256"), ("sha512", "sha512")):
        expected = entry.get(field)
        if not expected:
            continue
        actual = digest(path, algo)
        if actual != expected:
            errors.append(f"{path}: {algo.upper()} {actual}, ожидался {expected}")
    return errors


def download(url: str, dest: Path) -> None:
    """Скачивает во временный файл рядом, чтобы не портить прошлую копию."""
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        part = Path(tmp) / dest.name
        print(f"скачиваю {url}", flush=True)
        subprocess.run(
            ["curl", "-fL", "--proto", "=https", "--retry", "5", "-o", str(part), "--", url],
            check=True,
        )
        part.replace(dest)


def ensure(entry: dict, dest: Path, *, url: str | None, extract: bool = False) -> bool:
    if dest.is_file():
        errors = check(dest, entry)
        if not errors:
            print(f"OK: {dest.name} ({entry['sha256']})")
            if extract:
                extract_archive(dest, dest.parent / "src", entry)
            return True
        print("\n".join(errors), file=sys.stderr)
    download(url or entry["url"], dest)
    errors = check(dest, entry)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return False
    print(f"OK: {dest.name} ({entry['sha256']})")
    if extract:
        extract_archive(dest, dest.parent / "src", entry)
    return True


def extract_archive(archive: Path, target: Path, entry: dict) -> None:
    marker = target / "Makefile"
    if marker.is_file():
        head = marker.read_text(encoding="utf-8", errors="replace").splitlines()[:5]
        found = [line.split("=", 1)[1].strip() for line in head
                 if line.split("=", 1)[0].strip() in {"VERSION", "PATCHLEVEL", "SUBLEVEL"}]
        version = ".".join(found)
        if version == entry["version"]:
            print(f"OK: исходник уже распакован в {target}")
            return
    if target.exists():
        print(f"{target}: есть каталог без ожидаемого Makefile", file=sys.stderr)
        raise SystemExit(1)
    target.mkdir(parents=True)
    subprocess.run(
        ["tar", "-xzf", str(archive), "--strip-components=1", "-C", str(target)],
        check=True,
    )
    print(f"OK: распаковано {entry['version']} в {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest",
        type=Path,
        default=ROOT / "artifacts" / "stage4" / "source",
        help="каталог для архива и распакованного дерева",
    )
    parser.add_argument(
        "--url",
        help="URL архива (например, зеркало); SHA256/SHA512 всё равно проверяются",
    )
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    config = manifest["nura_config"]
    args.dest.mkdir(parents=True, exist_ok=True)

    if not ensure(source, args.dest / "linux.tar.gz", url=args.url, extract=True):
        return 1
    if not ensure(config, args.dest / "config-xiaomi-raphael.aarch64", url=None):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
