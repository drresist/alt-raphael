#!/usr/bin/env python3
"""OMR1-контейнер ramdisk для shim raphael: ядро + DTB + initramfs."""

from __future__ import annotations

import struct

OMR_MAGIC = 0x31524D4F  # "OMR1", little-endian
OMR_HEADER = 32


def pad8(blob: bytes) -> bytes:
    return blob + b"\0" * (-len(blob) % 8)


def pack_ramdisk(kernel: bytes, dtb: bytes, cpio: bytes) -> bytes:
    if not kernel or not dtb or not cpio:
        raise ValueError("OMR1 parts must not be empty")
    parts = [pad8(kernel), pad8(dtb), pad8(cpio)]
    offsets = []
    offset = OMR_HEADER
    for part in parts:
        offsets.append(offset)
        offset += len(part)
    if offset >= 1 << 32:
        raise ValueError("OMR1 payload is too large")
    header = struct.pack("<8I", OMR_MAGIC, len(kernel), len(dtb), len(cpio),
                         offsets[0], offsets[1], offsets[2], offset)
    return header + b"".join(parts)


def split_ramdisk(blob: bytes) -> tuple[bytes, bytes, bytes, dict]:
    if len(blob) < OMR_HEADER:
        raise ValueError("OMR1 too short")
    magic, ksz, dsz, csz, koff, doff, coff, total = struct.unpack_from("<8I", blob)
    if magic != OMR_MAGIC or total != len(blob):
        raise ValueError("OMR1 magic/size mismatch")
    if koff != OMR_HEADER or koff + ksz > doff or doff + dsz > coff or coff + csz > total:
        raise ValueError("OMR1 layout invalid")
    if (doff - koff) % 8 or (coff - doff) % 8 or (total - coff) % 8:
        raise ValueError("OMR1 parts are not 8-byte aligned")
    if blob[koff + ksz:doff].strip(b"\0") or blob[doff + dsz:coff].strip(b"\0") \
            or blob[coff + csz:total].strip(b"\0"):
        raise ValueError("OMR1 padding is not zero")
    meta = {"kernel_size": ksz, "dtb_size": dsz, "cpio_size": csz,
            "kernel_offset": koff, "dtb_offset": doff, "cpio_offset": coff,
            "total": total}
    return blob[koff:koff + ksz], blob[doff:doff + dsz], blob[coff:coff + csz], meta
