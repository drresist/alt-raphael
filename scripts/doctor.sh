#!/usr/bin/env sh
set -eu

printf 'host:    %s %s\n' "$(uname -s)" "$(uname -m)"
printf 'kernel:  %s\n' "$(uname -r)"

missing=0
for cmd in git python3 make; do
	if command -v "$cmd" >/dev/null 2>&1; then
		printf 'found:   %s\n' "$cmd"
	else
		printf 'missing: %s\n' "$cmd"
		missing=1
	fi
done

if [ "$(uname -s)" != Linux ]; then
	echo 'warning: сборка rootfs и образов ALT Mobile требует Linux; эта машина не подходит для этапа 1.'
fi
if [ "$(uname -m)" != aarch64 ]; then
	echo 'warning: для userspace нужен aarch64-хост (нативный или qemu-system-aarch64); кросс-компиляция образов не поддерживается.'
fi

echo 'Это только предварительная проверка; тулчейн и mkimage-profiles проверяются на этапе 1.'
exit "$missing"
