#!/usr/bin/env python3
"""Read a narrow set of raphael properties. Never print raw tool output."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PARTITIONS = ("boot", "dtbo", "vbmeta", "recovery", "system", "vendor", "userdata")
SIZES = {"boot": 134217728, "dtbo": 33554432, "vbmeta": 131072, "recovery": 67108864}
NODES = {"boot": "sde49", "dtbo": "sde45", "vbmeta": "sde10", "recovery": "sda28"}
PROPERTIES = {
    "ro.product.device": r"raphael",
    "ro.product.model": r"(?:Xiaomi )?(?:Mi 9T Pro|Redmi K20 Pro)",
    "ro.boot.hwc": r"[A-Z]{2,10}",
    "ro.boot.hwversion": r"\d{1,2}(?:\.\d{1,2}){1,3}",
    "ro.boot.verifiedbootstate": r"orange|yellow|red|green",
    "ro.boot.vbmeta.device_state": r"unlocked|locked",
    "ro.boot.flash.locked": r"[01]",
    "ro.boot.slot_suffix": r"_[ab]",
    "ro.bootloader": r"[a-zA-Z0-9._-]{1,32}",
    "ro.build.version.release": r"\d{1,2}(?:\.\d{1,2}){0,2}",
    "ro.build.version.incremental": r"(?:V|OS)\d+(?:\.\d+){2,4}\.[A-Z]{7}",
    "ro.miui.ui.version.name": r"V\d{1,2}(?:\.\d{1,2})?",
    "ro.orangefox.version": r"R\d{1,2}(?:[._]\d{1,2}){1,3}",
    "ro.twrp.version": r"\d{1,2}(?:[.-]\d{1,2}){1,4}",
    "ro.boot.dtb_idx": r"\d{1,3}",
    "ro.boot.dtbo_idx": r"\d{1,3}",
}
DT = {
    "qcom,board-id": "0000002800000000",
    "qcom,msm-id": "0000015300020000",
    "memory/reg": "0000000080000000000000003cc0000000000000c00000000000000140000000",
    "reserved-memory/cont_splash_region/reg": "000000009c0000000000000002400000",
    "reserved-memory/xbl_aop_mem/reg": "0000000085e000000000000000140000",
}
CMDLINE = {
    "console": r"tty(?:MSM0|0)(?:,\d{4,7}n8)?",
    "androidboot.hardware": r"qcom",
    "msm_drm.dsi_display0": r"dsi_ss_fhd_ea8076_global_cmd_display:?",
}
FB = {"product": "raphael", "unlocked": "yes|no", "has-slot:boot": "yes|no",
      "version-bootloader": PROPERTIES["ro.bootloader"],
      "max-download-size": r"(?:0x)?[0-9a-fA-F]{1,12}"}
FB.update({"partition-size:" + p: FB["max-download-size"] for p in PARTITIONS})


def require(test, message):
    if not test:
        raise ValueError(message)


def run(args, *, optional=False, timeout=15):
    # Both adb and fastboot errors may carry serials. Drop their diagnostics.
    try:
        proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("tool unavailable or timed out") from None
    if proc.returncode:
        if optional:
            return ""
        raise ValueError("read failed; check USB, mode and access")
    data = proc.stdout
    if args[0] == "fastboot":
        data += b"\n" + proc.stderr
    return data.decode("utf-8", "replace").strip()


def clean(value, pattern):
    if (re.fullmatch(pattern, value, re.ASCII) and
            not re.search(r"[0-9]{12}|[0-9a-fA-F]{12}", value)):
        return value
    return None


def adb_transport():
    rows = [line.split() for line in run(["adb", "devices", "-l"]).splitlines()
            if " usb:" in line]
    require(len(rows) == 1 and rows[0][1] in ("device", "recovery"),
            "expected one authorized USB device in Android or recovery")
    ids = [f.split(":")[1] for f in rows[0] if re.fullmatch("transport_id:[0-9]+", f)]
    require(len(ids) == 1, "expected a unique USB transport")
    return ["adb", "-t", ids[0]], rows[0][1]


def fastboot_info():
    rows = [line.split() for line in run(["fastboot", "devices"]).splitlines() if line.strip()]
    require(len(rows) == 1 and len(rows[0]) == 2 and rows[0][1] == "fastboot",
            "expected one fastboot device")
    prefix = ["fastboot", "-s", rows[0][0]]
    out = {}
    for key, pattern in FB.items():
        raw = run([*prefix, "getvar", key], optional=True)
        matches = re.findall(r"^(?:\(bootloader\) *)?" + re.escape(key) + r":[ \t]*([^\s]+)[ \t]*$",
                             raw, re.MULTILINE)
        value = clean(matches[0], pattern) if len(matches) == 1 else None
        if key == "product":
            require(value == "raphael", "unexpected fastboot product")
        if value and (key.startswith("partition-size:") or key == "max-download-size"):
            value = int(value, 16 if value.startswith("0x") or re.search("[a-fA-F]", value) else 10)
        out[key] = value
    return {"mode": "fastboot", "getvar": out}


def adb_info(prefix, mode):
    def shell(command):
        return run([*prefix, "shell", "-T", command], optional=True)

    require(shell("getprop ro.product.device") == "raphael", "unexpected ADB product")
    keys = " ".join(PROPERTIES)
    raw = shell('for p in ' + keys + '; do echo "$p=$(getprop "$p")"; done')
    props = dict(line.split("=", 1) for line in raw.splitlines() if "=" in line)
    info = {k: clean(props.get(k, ""), pattern) for k, pattern in PROPERTIES.items()}
    require(info["ro.product.device"] == "raphael", "could not confirm raphael")
    raw = shell("cat /proc/cmdline")
    cmdline = {}
    for token in raw.split():
        name, _, value = token.partition("=")
        if name in CMDLINE:
            cmdline[name] = clean(value, CMDLINE[name])
    parts = {}
    for name in PARTITIONS:
        path = "/dev/block/by-name/" + name
        raw = shell(f"if test -b {path}; then readlink -f {path}; "
                    f"blockdev --getsize64 {path}; blockdev --getss {path}; fi")
        match = re.fullmatch(r"/dev/block/(sd[a-z]\d{1,3})\s+(\d{1,12})\s+(\d{3,5})", raw)
        parts[name] = ({"node": match[1], "bytes": int(match[2]), "sector": int(match[3])}
                       if match else None)
    slots = shell('test -d /dev/block/by-name || exit 1; '
                  'for p in boot_a boot_b dtbo_a dtbo_b super; do '
                  'if test -e /dev/block/by-name/$p || test -L /dev/block/by-name/$p; '
                  'then echo present; exit; fi; done; echo absent')
    tree = {}
    for name, expect in DT.items():
        value = shell("hexdump -v -e '1/1 \"%02x\"' /proc/device-tree/" + name)
        tree[name] = value == expect if re.fullmatch("[0-9a-f]+", value) else None
    return {"mode": mode, "properties_in_current_mode": info, "cmdline": cmdline,
            "kernel": clean(shell("uname -rm"), r"[0-9]+\.[0-9]+\.[0-9]+[a-zA-Z0-9._+-]{0,40} aarch64"),
            "partitions": parts, "slot_or_super_nodes": clean(slots, "present|absent"),
            "matches_reference_dt": tree}


def guard(info):
    props = info["properties_in_current_mode"]
    require(info["mode"] == "recovery" and props["ro.orangefox.version"] == "R11.1_4"
            and props["ro.boot.vbmeta.device_state"] == "unlocked"
            and props["ro.boot.verifiedbootstate"] == "orange"
            and props["ro.boot.hwc"] == "GLOBAL"
            and info["slot_or_super_nodes"] == "absent"
            and all(info["matches_reference_dt"].get(k) is True for k in DT),
            "recovery or board differs from reference")
    for name, size in SIZES.items():
        require(info["partitions"].get(name) == {"node": NODES[name], "bytes": size, "sector": 4096},
                "partition layout differs from reference")


def verify_backup(folder, prefix):
    manifest = json.loads((folder / "manifest.json").read_text())
    require(manifest["product"] == "raphael" and manifest["mode"] == "recovery",
            "backup product or mode mismatch")
    sums = (folder / "SHA256SUMS").read_text().splitlines()
    require(len(sums) == len(SIZES), "expected four SHA256 sums")
    for name, size in SIZES.items():
        entry = manifest["files"][name + ".img"]
        path = folder / (name + ".img")
        source = "/dev/block/by-name/" + name
        require(path.is_file() and not path.is_symlink() and path.stat().st_size == size
                and entry["size"] == size and entry["source"] == source, "backup layout mismatch")
        sha = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                sha.update(chunk)
        digest = sha.hexdigest()
        require(digest == entry["sha256"] and f"{digest}  {name}.img" in sums,
                f"local checksum mismatch: {name}")
        # The command reads a fixed allowlist, never a path from the manifest.
        actual = run([*prefix, "shell", "-T", "sha256sum " + source], timeout=120)
        require(actual.split() == [digest, source], f"live checksum mismatch: {name}")
    return list(SIZES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["adb", "fastboot"], nargs="?", default="adb")
    parser.add_argument("--verify-backup", type=Path, help="check an existing private backup and live partitions")
    args = parser.parse_args()
    if args.mode == "fastboot":
        require(not args.verify_backup, "backup check requires recovery")
        info = fastboot_info()
    else:
        prefix, mode = adb_transport()
        info = adb_info(prefix, mode)
        if args.verify_backup:
            guard(info)
            info["sha256_verified"] = verify_backup(args.verify_backup, prefix)
    print(json.dumps(info, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        # Keep raw values and local paths out of exported logs.
        print(str(exc) if type(exc) is ValueError else "invalid input or inaccessible file", file=sys.stderr)
        sys.exit(1)
