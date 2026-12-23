#!/usr/bin/env python3
"""Собрать stage 8 P0 boot.img: full Image + shim-p0 + OMR1 + boot v1."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from boot import bootimg, ramdisk  # noqa: E402

SHIM_SRC = ROOT / "boot" / "shim-p0.S"
SOC_SHA = "2a1ec87b98bf1c63f6f0a0fc3c5755b5503a701fb3b69184613069bb06d58db4"
PREFIX = b"UNCOMPRESSED_IMG"
CMDLINE = ("console=tty0 consoleblank=0 fbcon=font:TER16x32 rdinit=/init panic=0 "
           "clk_ignore_unused pd_ignore_unused regulator_ignore_unused "
           "cpuidle.off=1 deferred_probe_timeout=8")
HEADER_V1_SIZE = 1648


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(cond: bool, what: str) -> None:
    if not cond:
        raise ValueError(what)


def align4(value: int) -> int:
    return (value + 3) & ~3


def root_props(blob: bytes) -> dict[str, tuple[int, bytes]]:
    """Вернуть properties корня FDT: имя -> (смещение значения, значение)."""
    magic, total, off_struct, off_strings = struct.unpack_from(">4I", blob)
    require(magic == 0xD00DFEED and total == len(blob), "FDT header")
    pos = off_struct
    token, = struct.unpack_from(">I", blob, pos)
    require(token == 1, "FDT root")
    pos = align4(blob.index(b"\0", pos + 4) + 1)
    props: dict[str, tuple[int, bytes]] = {}
    while pos + 4 <= len(blob):
        token, = struct.unpack_from(">I", blob, pos)
        pos += 4
        if token == 4:
            continue
        if token != 3:
            break
        length, nameoff = struct.unpack_from(">2I", blob, pos)
        pos += 8
        name = blob[off_strings + nameoff:].split(b"\0", 1)[0].decode("ascii")
        props[name] = (pos, blob[pos:pos + length])
        pos = align4(pos + length)
    return props


def soc_board_dtb(raw: bytes) -> bytes:
    """Проверить factory SM8150 v2 SoC DTB и выставить qcom,board-id 40,0."""
    require(sha(raw) == SOC_SHA, "factory SoC DTB SHA-256 mismatch")
    blob = bytearray(raw)
    props = root_props(blob)
    board_at, board = props["qcom,board-id"]
    msm_at, msm = props["qcom,msm-id"]
    require(board == struct.pack(">2I", 0, 0), "factory soc board-id is not 0,0")
    require(msm == struct.pack(">2I", 339, 131072), "factory soc msm-id")
    struct.pack_into(">2I", blob, board_at, 40, 0)
    require(struct.unpack_from(">2I", blob, board_at) == (40, 0), "board-id write")
    return bytes(blob)


def elf_text(blob: bytes) -> bytes:
    require(blob[:4] == b"\x7fELF" and blob[4] == 2 and blob[5] == 1, "shim ELF")
    e_shoff, = struct.unpack_from("<Q", blob, 40)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", blob, 58)
    require(e_shentsize == 64 and 0 < e_shnum < 64, "shim sections")

    def section(index: int):
        off = e_shoff + index * e_shentsize
        name, kind, _flags, _addr, offset, size = struct.unpack_from("<IIQQQQ", blob, off)
        return name, kind, offset, size

    _, _, str_off, str_size = section(e_shstrndx)
    names = blob[str_off:str_off + str_size]
    text = None
    for index in range(e_shnum):
        name_off, kind, offset, size = section(index)
        name = names[name_off:].split(b"\0", 1)[0]
        if name == b".text":
            text = blob[offset:offset + size]
        if name in (b".rel.text", b".rela.text") and size:
            raise ValueError("shim has relocations")
    require(text is not None, "shim has no .text")
    return bytes(text)


def assemble_shim() -> bytes:
    """Собрать shim-p0.S для full-ядра P0 этапа 8."""
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "shim.o"
        cc = shutil.which("cc") or shutil.which("clang")
        require(cc is not None, "no C compiler")
        cmd = [cc]
        native = platform.system() == "Linux" and platform.machine() == "aarch64"
        if not native:
            clang = shutil.which("clang")
            if clang:
                cmd = [clang, "-target", "aarch64-linux-gnu"]
            else:
                cmd = [shutil.which("aarch64-linux-gnu-gcc") or "aarch64-linux-gnu-gcc"]
        cmd += ["-DRAPHAEL_P0", "-x", "assembler-with-cpp", "-c",
                str(SHIM_SRC), "-o", str(obj)]
        subprocess.run(cmd, check=True)
        text = bytearray(elf_text(obj.read_bytes()))
    struct.pack_into("<Q", text, 16, len(text))
    word, = struct.unpack_from("<I", text)
    require(text[56:60] == b"ARM\x64" and word >> 26 == 0b000101, "shim Image header")
    return bytes(text)


def verify_layout(kernel: bytes, dtb: bytes, initramfs: bytes,
                  shim: bytes, soc: bytes, ramdisk_blob: bytes,
                  variant: str = "ram") -> dict:
    if variant == "p0":
        max_image, stub, dtb_off, window, max_kernel = (
            0x21F0000, 0x2200000, 0x2300000, 0x2500000, 0x2200000)
        staging_window = "0xa2000000..+0x2500000 (choose_base)"
    elif variant == "ram":
        max_image, stub, dtb_off, window, max_kernel = (
            0x7F0000, 0x800000, 0x900000, 0xA00000, 0x800000)
        staging_window = "0x81000000..+0xa00000 (choose_base)"
    else:
        raise ValueError("unknown layout variant")
    require(len(shim) > 32 and len(shim) <= 0x800000, "shim size")
    offset, footprint = struct.unpack_from("<QQ", kernel, 8)
    if variant == "ram":
        require(kernel[:4] == struct.pack("<I", 0xD503201F), "kernel entry is not NOP")
    else:
        # Full config has CONFIG_EFI_STUB: code0 is the "MZ" signature NOP,
        # followed by the branch to primary_entry that the shim's stub uses.
        require(kernel[:4] == bytes.fromhex("4d5a40fa"),
                "full kernel entry is not the EFI-stub signature")
    require(kernel[56:60] == b"ARM\x64", "kernel Image magic")
    require(offset == 0 and len(kernel) <= footprint <= max_image,
            "kernel footprint does not fit below stub")
    require(max_image < stub < dtb_off, "stub location")
    require(len(dtb) <= 0x40000 and dtb_off + len(dtb) <= window,
            "staged DTB does not fit the staging window")
    require(len(kernel) <= max_kernel, "kernel exceeds shim maximum")
    payload_len = len(PREFIX) + 4 + len(shim) + len(soc)
    if variant == "ram":
        require(0x8000 + max(bootimg.align(payload_len), footprint) <= bootimg.RAMDISK_ADDR,
                "kernel payload overlaps the ramdisk load address")
    require(len(ramdisk_blob) < 1 << 32, "ramdisk > 4 GiB")
    k, d, c, _ = ramdisk.split_ramdisk(ramdisk_blob)
    require(k == kernel and d == dtb and c == initramfs, "OMR1 roundtrip")
    return {"kernel_image_size": footprint, "kernel_file_size": len(kernel),
            "staging_window": staging_window,
            "stub_offset": stub, "dtb_offset": dtb_off,
            "layout_variant": variant,
            "kernel_payload_bytes": payload_len,
            "kernel_payload_end": 0x8000 + bootimg.align(payload_len)}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kernel", type=Path,
                   default=ROOT / "artifacts/stage4/full/Image")
    p.add_argument("--dtb", type=Path,
                   default=ROOT / "artifacts/stage8/raphael-p0.dtb")
    p.add_argument("--initramfs", type=Path,
                   default=ROOT / "artifacts/stage7/initramfs-slim3.cpio.zst")
    p.add_argument("--soc-dtb", type=Path, required=True)
    p.add_argument("--out", type=Path, default=ROOT / "artifacts/stage8")
    p.add_argument("--cmdline-append", default="",
                   help="дописать параметры в конец cmdline (например, root=LABEL=...)")
    args = p.parse_args()

    cmdline = CMDLINE
    append = args.cmdline_append.strip()
    if append:
        cmdline = f"{CMDLINE} {append}"

    kernel = args.kernel.read_bytes()
    dtb = args.dtb.read_bytes()
    initramfs = args.initramfs.read_bytes()
    shim = assemble_shim()
    soc = soc_board_dtb(args.soc_dtb.read_bytes())
    kernel_payload = PREFIX + struct.pack("<I", len(shim)) + shim + soc
    ramdisk_blob = ramdisk.pack_ramdisk(kernel, dtb, initramfs)
    layout = verify_layout(kernel, dtb, initramfs, shim, soc,
                           ramdisk_blob, "p0")
    boot = bootimg.pack_bootimage(kernel=kernel_payload, ramdisk=ramdisk_blob,
                                  cmdline=cmdline, os_version=0)
    parsed = bootimg.unpack_header(boot)
    require(parsed["cmdline"] == cmdline, "packed cmdline")
    require(parsed["kernel"] == kernel_payload and parsed["ramdisk"] == ramdisk_blob,
            "packed payload")
    require(len(boot) == parsed["used"], "unexpected trailing bytes")
    require(len(boot) <= 128 << 20, "boot.img does not fit boot partition")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "boot.img").write_bytes(boot)
    manifest = {
        "device": "raphael",
        "header": {k: (hex(v) if isinstance(v, int) else v)
                   for k, v in parsed.items()
                   if k in ("header_version", "header_size", "page_size", "kernel_size",
                            "kernel_addr", "ramdisk_size", "ramdisk_addr", "tags_addr",
                            "os_version", "cmdline", "used", "id_sha1")},
        "boot_sha256": sha(boot),
        "boot_bytes": len(boot),
        "kernel_sha256": sha(kernel),
        "dtb_sha256": sha(dtb),
        "initramfs_sha256": sha(initramfs),
        "shim_sha256": sha(shim),
        "soc_dtb_factory_sha256": SOC_SHA,
        "soc_dtb_board_sha256": sha(soc),
        "ramdisk_sha256": sha(ramdisk_blob),
        "layout": layout,
        "hardware_boot_tested": False,
    }
    (args.out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (args.out / "SHA256SUMS").write_text(
        f"{sha(boot)}  boot.img\n{sha(initramfs)}  {args.initramfs.name}\n")
    print(manifest["boot_sha256"], args.out / "boot.img", len(boot))
    return 0


if __name__ == "__main__":
    sys.exit(main())
