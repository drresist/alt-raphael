#!/usr/bin/env python3
"""Минимальный парсер/упаковщик Android boot image v1 без SDK."""

from __future__ import annotations

import hashlib
import struct

MAGIC = b"ANDROID!"
PAGE = 4096
HEADER_V1_SIZE = 1648
# Адреса из проверенного raphael v1 (device-info.md, ADR-0005).
KERNEL_ADDR = 0x8000
RAMDISK_ADDR = 0x01000000
TAGS_ADDR = 0x100


def align(value: int, step: int = PAGE) -> int:
    return (value + step - 1) // step * step


def _chunk(data: bytes, offset: int, size: int) -> bytes:
    if offset < 0 or size < 0 or offset + size > len(data):
        raise ValueError("boot image truncated")
    return data[offset:offset + size]


def unpack_header(data: bytes) -> dict:
    if len(data) < HEADER_V1_SIZE or data[:8] != MAGIC:
        raise ValueError("not an Android boot image")
    fields = struct.unpack_from("<10I", data, 8)
    (ks, ka, rs, ra, ss, sa, tags, ps, ver, osver) = fields
    if (ver, ps) != (1, PAGE):
        raise ValueError("expected boot header v1 / 4096-byte pages")
    name = data[48:64].split(b"\0", 1)[0].decode("ascii", "replace")
    cmdline = data[64:576].split(b"\0", 1)[0].decode("ascii", "replace")
    extra = data[608:1632].split(b"\0", 1)[0].decode("ascii", "replace")
    rec_size, rec_offset, header_size = struct.unpack_from("<IQI", data, 1632)
    if header_size != HEADER_V1_SIZE:
        raise ValueError("unexpected v1 header_size")
    if (ka, tags) != (KERNEL_ADDR, TAGS_ADDR):
        raise ValueError("unexpected kernel/tags address")
    if ra != (RAMDISK_ADDR if rs else 0):
        raise ValueError("unexpected ramdisk address")
    if ss or sa or rec_size or rec_offset:
        raise ValueError("second/recovery_dtbo sections are not expected here")
    if data[HEADER_V1_SIZE:ps].strip(b"\0"):
        raise ValueError("nonzero padding after v1 header")
    kernel_offset = ps
    ramdisk_offset = kernel_offset + align(ks)
    used = ramdisk_offset + align(rs)
    if used > len(data) or data[used:].strip(b"\0"):
        raise ValueError(f"unexpected image size: {len(data)} != {used}")
    kernel = data[kernel_offset:kernel_offset + ks]
    ramdisk = data[ramdisk_offset:ramdisk_offset + rs]
    if not kernel:
        raise ValueError("kernel must be present")
    digest = hashlib.sha1()
    for payload in (kernel, ramdisk, b"", b""):
        digest.update(payload)
        digest.update(struct.pack("<I", len(payload)))
    if digest.digest() != data[576:596]:
        raise ValueError("Android v1 image ID mismatch")
    return {
        "header_version": ver, "header_size": header_size, "page_size": ps,
        "kernel_size": ks, "kernel_addr": ka, "ramdisk_size": rs,
        "ramdisk_addr": ra, "tags_addr": tags, "os_version": osver,
        "name": name, "cmdline": cmdline, "extra_cmdline": extra,
        "kernel_offset": kernel_offset, "ramdisk_offset": ramdisk_offset,
        "used": used, "id_sha1": data[576:596].hex(), "kernel": kernel,
        "ramdisk": ramdisk,
    }


def pack_bootimage(*, kernel: bytes, ramdisk: bytes, cmdline: str,
                   os_version: int = 0) -> bytes:
    """Собрать v1 образ с закреплёнными адресами raphael."""
    if not (0 < len(kernel) < (1 << 32)) or not (0 < len(ramdisk) < (1 << 32)):
        raise ValueError("payload too large or empty")
    cmd = cmdline.encode("ascii") + b"\0"
    if len(cmd) > 512:
        raise ValueError("cmdline does not fit in the v1 header")
    if not (0 < len(kernel) < (1 << 32)):
        raise ValueError("kernel size")
    header = bytearray(PAGE)
    header[:8] = MAGIC
    struct.pack_into("<10I", header, 8, len(kernel), KERNEL_ADDR, len(ramdisk),
                     RAMDISK_ADDR, 0, 0, TAGS_ADDR, PAGE, 1, os_version)
    header[64:64 + len(cmd)] = cmd
    digest = hashlib.sha1()
    for payload in (kernel, ramdisk, b"", b""):
        digest.update(payload)
        digest.update(struct.pack("<I", len(payload)))
    header[576:596] = digest.digest()
    struct.pack_into("<IQI", header, 1632, 0, 0, HEADER_V1_SIZE)
    out = bytearray()
    out += header
    out += kernel
    out += b"\0" * (align(len(kernel)) - len(kernel))
    out += ramdisk
    out += b"\0" * (align(len(ramdisk)) - len(ramdisk))
    return bytes(out)
