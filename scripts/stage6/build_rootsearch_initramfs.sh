#!/bin/bash
# Небольшой initramfs с busybox для поиска и монтирования rootfs на блок-устройстве.
# Используется для QEMU-проверки ветки mount_root; основной путь A — build_initramfs.sh.
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
BUSYBOX=${1:?"использование: $0 BUSYBOX_BINARY [OUT_CPIO_ZST]"}
OUT=${2:-"$ROOT/artifacts/stage6/root-search-initramfs.cpio.zst"}

[ -x "$BUSYBOX" ] || { echo "error: нет busybox" >&2; exit 1; }
mkdir -p "$(dirname "$OUT")"
TMP=$(mktemp -d)
trap 'rm -rf -- "$TMP"' EXIT
mkdir -p "$TMP/root/bin" "$TMP/root/dev" "$TMP/root/proc" "$TMP/root/sys" \
	"$TMP/root/run" "$TMP/root/sysroot"
install -m 0755 "$BUSYBOX" "$TMP/root/bin/busybox"
install -m 0755 "$ROOT/initramfs/init" "$TMP/root/init"

for applet in sh mount umount blkid switch_root sleep head tr uname cat mkdir \
	ln ip setsid ls dmesg ps grep sed awk find xargs sync more vi; do
	ln -s busybox "$TMP/root/bin/$applet"
done
: >"$TMP/root/dev/console"
: >"$TMP/root/dev/null"
chmod 0600 "$TMP/root/dev/console"
chmod 0666 "$TMP/root/dev/null"

(cd "$TMP/root" && find . -print0 | sort -z |
	cpio --null -o -H newc --owner=0:0 --quiet >"$TMP/initramfs.cpio")
python3 "$ROOT/scripts/stage6/fix_cpio_devices.py" \
	"$TMP/initramfs.cpio" "$TMP/initramfs-fixed.cpio"
zstd -q -T0 -19 -f -o "$TMP/initramfs.cpio.zst" "$TMP/initramfs-fixed.cpio"
mv -f "$TMP/initramfs.cpio.zst" "$OUT"
echo "OK: $OUT"
