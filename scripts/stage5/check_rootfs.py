#!/usr/bin/env python3
"""Read-only проверки распакованного rootfs: ELF, аккаунты, ключи, machine-id."""

from __future__ import annotations

import argparse
import json
import os
import struct
import sys
from pathlib import Path

ELF_MAGIC = b"\x7fELF"
EM_AARCH64 = 183


def elf_info(path: Path) -> dict:
    data = path.read_bytes()
    if data[:4] != ELF_MAGIC:
        return {"elf": False}
    if len(data) < 64 or data[4] != 2 or data[5] != 1:
        return {"elf": True, "machine": None}
    machine = struct.unpack_from("<H", data, 18)[0]
    interp = None
    phoff = struct.unpack_from("<Q", data, 32)[0]
    phentsize = struct.unpack_from("<H", data, 54)[0]
    phnum = struct.unpack_from("<H", data, 56)[0]
    if phentsize >= 56 and phnum < 10000:
        for i in range(phnum):
            off = phoff + i * phentsize
            if off + 40 > len(data):
                break
            p_type = struct.unpack_from("<I", data, off)[0]
            if p_type == 3:  # PT_INTERP
                p_offset = struct.unpack_from("<Q", data, off + 8)[0]
                p_filesz = struct.unpack_from("<Q", data, off + 32)[0]
                interp = data[p_offset:p_offset + p_filesz].split(b"\0", 1)[0].decode(
                    "utf-8", "replace"
                )
                break
    return {"elf": True, "machine": machine, "interpreter": interp}


def check_elf(root: Path) -> dict:
    total = 0
    bad_arch = []
    bad_interp = []
    for path in root.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        try:
            info = elf_info(path)
        except OSError:
            continue
        if not info["elf"]:
            continue
        total += 1
        if info.get("machine") != EM_AARCH64:
            bad_arch.append(str(path.relative_to(root)))
        interp = info.get("interpreter")
        if interp and not (root / interp.lstrip("/")).exists():
            bad_interp.append(str(path.relative_to(root)))
        if len(bad_arch) + len(bad_interp) > 20:
            break
    return {
        "elf_files": total,
        "bad_architecture": bad_arch[:20],
        "missing_interpreter": bad_interp[:20],
    }


def check_accounts(root: Path) -> dict:
    shadow = root / "etc" / "shadow"
    active_hashes = []
    empty = []
    if shadow.is_file():
        for line in shadow.read_text(encoding="utf-8", errors="replace").splitlines():
            fields = line.split(":")
            if len(fields) < 2:
                continue
            user, password = fields[0], fields[1]
            if password == "":
                empty.append(user)
            elif password != "x" and not password.startswith(("*", "!")):
                active_hashes.append(user)
    keys = []
    for name in ("authorized_keys", "ssh_host_rsa_key", "ssh_host_ecdsa_key",
                 "ssh_host_ed25519_key", "id_rsa", "id_ed25519"):
        for found in root.rglob(name):
            try:
                content = found.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(line.strip() and not line.lstrip().startswith("#")
                   for line in content.splitlines()):
                keys.append(str(found.relative_to(root)))
    machine_id = root / "etc" / "machine-id"
    return {
        "empty_password_fields": empty,
        "password_hashes": active_hashes,
        "key_files": keys[:20],
        "machine_id_bytes": machine_id.stat().st_size if machine_id.is_file() else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--json", type=Path, help="записать отчёт сюда")
    args = parser.parse_args()
    root = args.root
    if not (root / "etc" / "os-release").is_file():
        print(f"{root}: нет etc/os-release", file=sys.stderr)
        return 1
    report = {
        "root": str(root),
        "source": (root / "etc" / "os-release").read_text(encoding="utf-8").strip().splitlines(),
        "elf": check_elf(root),
        "accounts": check_accounts(root),
    }
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    ok = (
        not report["elf"]["bad_architecture"]
        and not report["elf"]["missing_interpreter"]
        and not report["accounts"]["empty_password_fields"]
        and not report["accounts"]["password_hashes"]
        and not report["accounts"]["key_files"]
        and report["accounts"]["machine_id_bytes"] == 0
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
