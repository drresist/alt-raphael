#!/bin/bash
# Сборка двух вариантов ядра 6.16.9 из закреплённого источника.
# Запускать от обычного пользователя на Linux aarch64 (наш стенд — ALT p11).
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SRC=${STAGE4_SRC:?задайте STAGE4_SRC — распакованное дерево linux-downstream}
NURA_CONFIG=${STAGE4_NURA_CONFIG:?задайте STAGE4_NURA_CONFIG — config-xiaomi-raphael.aarch64}
OUT=${STAGE4_OUT:-"$ROOT/artifacts/stage4"}
JOBS=${JOBS:-$(nproc)}

[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = aarch64 ] || {
	echo "error: эта сборка проверена только на Linux aarch64" >&2
	exit 1
}
[ "$(id -u)" != 0 ] || {
	echo "error: не запускать от root" >&2
	exit 1
}
[ -f "$SRC/Makefile" ] && [ -f "$NURA_CONFIG" ] || {
	echo "error: нет STAGE4_SRC/Makefile или STAGE4_NURA_CONFIG" >&2
	exit 1
}
[ "$(make -s -C "$SRC" kernelversion)" = "6.16.9" ] || {
	echo "error: источник не 6.16.9" >&2
	exit 1
}

mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)

export KBUILD_BUILD_TIMESTAMP=${KBUILD_BUILD_TIMESTAMP:-"Tue Dec 22 00:00:00 UTC 2026"}
export KBUILD_BUILD_USER=${KBUILD_BUILD_USER:-altraphael}
export KBUILD_BUILD_HOST=${KBUILD_BUILD_HOST:-raphael-builder}
export KBUILD_BUILD_VERSION=${KBUILD_BUILD_VERSION:-1}
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-1797897600}
export LC_ALL=C TZ=UTC
export PATH="$PATH:/sbin:/usr/sbin"

# Наш DTS-оверлей живёт в репозитории; в дерево источника добавляется только
# копия файла и строка в Makefile qcom. Это единственная правка источника.
install -m 0644 "$ROOT/kernel/raphael-ram.dts" \
	"$SRC/arch/arm64/boot/dts/qcom/raphael-ram.dts"
if ! grep -Fq 'raphael-ram.dtb' "$SRC/arch/arm64/boot/dts/qcom/Makefile"; then
	patch -d "$SRC" -p1 --forward \
		< "$ROOT/kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch"
fi

mkdir -p "$OUT/full" "$OUT/ram"
cat "$NURA_CONFIG" "$ROOT/kernel/config/full.config" >"$OUT/full/.config"
cp "$ROOT/kernel/config/ram.config" "$OUT/ram/.config"
make -C "$SRC" ARCH=arm64 O="$OUT/full" olddefconfig
make -C "$SRC" ARCH=arm64 O="$OUT/ram" olddefconfig

make -C "$SRC" ARCH=arm64 O="$OUT/full" -j"$JOBS" \
	Image.gz modules \
	qcom/sm8150-xiaomi-raphael.dtb qcom/raphael-ram.dtb
rm -rf "$OUT/full-modules-tree"
make -C "$SRC" ARCH=arm64 O="$OUT/full" \
	modules_install INSTALL_MOD_PATH="$OUT/full-modules-tree"

make -C "$SRC" ARCH=arm64 O="$OUT/ram" -j"$JOBS" \
	Image.gz \
	qcom/sm8150-xiaomi-raphael.dtb qcom/raphael-ram.dtb

echo "OK: $OUT/full и $OUT/ram"
