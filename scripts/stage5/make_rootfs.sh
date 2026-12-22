#!/bin/bash
# Собрать rootfs.tar.zst и тестовый rootfs.img из hasher-каталога rootfs/prepare.sh.
# STAGE5_MODULES указывает на дерево с lib/modules (обычно full-modules-tree этапа 4).
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
WORK=${1:?"использование: $0 WORKDIR [OUTDIR]"}
OUT=${2:-"$ROOT/artifacts/stage5"}
MODULES=${STAGE5_MODULES:-}
IMAGE_SIZE=${STAGE5_IMAGE_SIZE:-1G}
export PATH="$PATH:/sbin:/usr/sbin"

[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = aarch64 ] || {
	echo "error: нужен Linux aarch64" >&2
	exit 1
}
[ "$(id -u)" != 0 ] || {
	echo "error: запускать от обычного пользователя" >&2
	exit 1
}
WORK=$(cd "$WORK" && pwd)
HASHER="$WORK/hasher"
[ -d "$HASHER/chroot" ] && [ -f "$WORK/packages.tsv" ] || {
	echo "error: $WORK не похож на каталог rootfs/prepare.sh" >&2
	exit 1
}
if [ -n "$MODULES" ]; then
	MODULES=$(cd "$MODULES" && pwd)
	[ -d "$MODULES/lib/modules" ] || {
		echo "error: в STAGE5_MODULES нет lib/modules" >&2
		exit 1
	}
fi

mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
TMP=$(mktemp -d "$OUT/.rootfs.XXXXXX")
trap 'rm -rf -- "$TMP"' EXIT

# В образ не должен попасть machine-id сборочного контейнера.
hsh-run --rooter -- "$HASHER" /bin/bash -ec \
	'chmod 0644 /etc/machine-id && : > /etc/machine-id && chmod 0444 /etc/machine-id'

hsh-run --rooter -- "$HASHER" tar -C / \
	--numeric-owner --xattrs --xattrs-include='*' --anchored \
	--exclude='./.fakedata' --exclude='./.host' --exclude='./.in' --exclude='./.out' \
	--exclude='./proc/*' --exclude='./sys/*' --exclude='./dev/*' \
	--exclude='./run/*' --exclude='./tmp/*' --exclude='./var/log/*' \
	--exclude='./var/cache/*' --exclude='./var/tmp/*' \
	-cpf - . >"$TMP/rootfs.tar"

export TMP MODULES IMAGE_SIZE
fakeroot bash -ec '
set -euo pipefail
stage="$TMP/stage"
mkdir -p "$stage"
tar -C "$stage" --same-owner --xattrs --xattrs-include="*" -xpf "$TMP/rootfs.tar"
if [ -n "$MODULES" ]; then
	mkdir -p "$stage/lib/modules"
	cp -a "$MODULES/lib/modules/." "$stage/lib/modules/"
	chown -R 0:0 "$stage/lib/modules"
	release=$(find "$stage/lib/modules" -mindepth 1 -maxdepth 1 -type d -printf "%f\n" | head -n 1)
	[ -n "$release" ] || { echo "нет каталога модулей" >&2; exit 1; }
	rm -f "$stage/lib/modules/$release/build" "$stage/lib/modules/$release/source"
	depmod -b "$stage" "$release"
fi
tar -C "$stage" --numeric-owner --xattrs --xattrs-include="*" -cf "$TMP/rootfs-final.tar" .
truncate -s "$IMAGE_SIZE" "$TMP/rootfs.img"
mkfs.ext4 -q -b 4096 -L ALT-RAPHAEL -F -d "$stage" "$TMP/rootfs.img"
'

zstd -q -T0 -3 -f "$TMP/rootfs-final.tar" -o "$TMP/rootfs.tar.zst"
mv -f "$TMP/rootfs.tar.zst" "$OUT/rootfs.tar.zst"
mv -f "$TMP/rootfs.img" "$OUT/rootfs.img"
cp "$WORK/packages.tsv" "$OUT/packages.tsv"
(cd "$OUT" && sha256sum rootfs.tar.zst rootfs.img packages.tsv >SHA256SUMS)

echo "OK: $OUT/rootfs.tar.zst, $OUT/rootfs.img"
