#!/bin/bash
# Перепаковать root-search initramfs этапа 6, добавив Goodix cfg+fw этапа 8.
# Требуются: zstd, cpio, python3. Запускать от обычного пользователя.
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
BASE=${1:-"$ROOT/artifacts/stage6/root-search-initramfs.cpio.zst"}
OUT=${2:-"$ROOT/artifacts/stage9/rootsearch-cfg-fw.cpio.zst"}
CFG="$ROOT/artifacts/stage8/firmware/goodix_gt9886_cfg_f11.bin"
FW="$ROOT/artifacts/stage8/firmware/goodix_gt9886_fw_f11.stock.bin"

for f in "$BASE" "$CFG" "$FW"; do
	[ -f "$f" ] || { echo "error: нет $f" >&2; exit 1; }
done
mkdir -p "$(dirname "$OUT")"
TMP=$(mktemp -d)
trap 'rm -rf -- "$TMP"' EXIT
mkdir -p "$TMP/root"

# dev/console и dev/null — char-узлы newc; на хосте их не создать, заменяем
# пустыми файлами и патчим fix_cpio_devices.py при упаковке.
zstd -dc -- "$BASE" | (cd "$TMP/root" && cpio -id --quiet) 2>/dev/null || true
[ -x "$TMP/root/init" ] && [ -x "$TMP/root/bin/busybox" ] || {
	echo "error: распаковка $BASE не дала init/busybox" >&2
	exit 1
}

install -d -m 0755 "$TMP/root/usr/lib/firmware"
install -m 0644 "$CFG" "$TMP/root/usr/lib/firmware/goodix_gt9886_cfg_f11.bin"
install -m 0644 "$FW" "$TMP/root/usr/lib/firmware/goodix_gt9886_fw_f11.bin"

mkdir -p "$TMP/root/dev"
: >"$TMP/root/dev/console"
: >"$TMP/root/dev/null"
chmod 0600 "$TMP/root/dev/console"
chmod 0666 "$TMP/root/dev/null"

(cd "$TMP/root" && find . -print0 | sort -z |
	cpio --null -o -H newc --owner=0:0 --quiet >"$TMP/root.cpio")
python3 "$ROOT/scripts/stage6/fix_cpio_devices.py" \
	"$TMP/root.cpio" "$TMP/root-fixed.cpio"
zstd -q -T0 -19 -f -o "$TMP/root.cpio.zst" "$TMP/root-fixed.cpio"
mv -f "$TMP/root.cpio.zst" "$OUT"
echo "OK: $OUT"
