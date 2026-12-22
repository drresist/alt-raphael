#!/bin/bash
# Собрать initramfs ALT из rootfs.tar.zst этапа 5 и initramfs/init.
# Требуются: zstd, tar, cpio, python3. Запускать от обычного пользователя.
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ROOTFS=${1:?"использование: $0 ROOTFS_TAR_ZST [OUT_CPIO_ZST]"}
OUT=${2:-"$ROOT/artifacts/stage6/initramfs.cpio.zst"}

[ -f "$ROOTFS" ] && [ -x "$ROOT/initramfs/init" ] || {
	echo "error: нет rootfs.tar.zst или initramfs/init" >&2
	exit 1
}
mkdir -p "$(dirname "$OUT")"
TMP=$(mktemp -d)
trap 'rm -rf -- "$TMP"' EXIT

mkdir -p "$TMP/root"
zstd -dc -- "$ROOTFS" | tar -C "$TMP/root" -xpf -
install -m 0755 "$ROOT/initramfs/init" "$TMP/root/init"
mkdir -p "$TMP/root/dev"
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
