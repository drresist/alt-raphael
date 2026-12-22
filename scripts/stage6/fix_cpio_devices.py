#!/usr/bin/env python3
"""Превратить обычные файлы dev/console и dev/null в newc char-узлы."""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

NODES = {
    "dev/console": (0o600, 5, 1),
    "dev/null": (0o666, 1, 3),
}


def align4(value: int) -> int:
    return (value + 3) & ~3


def patch(data: bytes) -> bytes:
    out = bytearray(data)
    pos = 0
    found = set()
    while pos + 110 <= len(out):
        if out[pos:pos + 6] != b"070701":
            raise ValueError(f"bad newc magic at {pos}")
        fields = [int(out[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16)
                  for i in range(13)]
        size = fields[6]
        name_size = fields[11]
        name_start = pos + 110
        name = bytes(out[name_start:name_start + name_size - 1]).decode("ascii")
        key = name[2:] if name.startswith("./") else name
        if key in NODES:
            mode, major, minor = NODES[key]
            fields[1] = 0o020000 | mode
            fields[9], fields[10] = major, minor
            for i in (1, 9, 10):
                text = f"{fields[i]:08X}".encode("ascii")
                out[pos + 6 + i * 8:pos + 6 + (i + 1) * 8] = text
            found.add(key)
        pos = align4(align4(name_start + name_size) + size)
        if key == "TRAILER!!!":
            break
    missing = set(NODES) - found
    if missing:
        raise ValueError("missing cpio entries: " + ", ".join(sorted(missing)))
    return bytes(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes(patch(args.input.read_bytes()))
    print("patched dev/console (5:1) and dev/null (1:3)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
