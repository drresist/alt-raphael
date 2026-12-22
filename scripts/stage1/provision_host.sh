#!/bin/sh
# Подготовка свежего ALT p11 aarch64 cloud-хоста к сборке userspace.
# Запускать от root: sh scripts/stage1/provision_host.sh [builder]
# Скрипт повторяет действия, выполненные вручную на этапе 1; см.
# docs/build-environment.md (раздел «Хост сборки»).
set -eu

BUILDER=${1:-builder}

if [ "$(id -u)" -ne 0 ]; then
	echo "error: запускать от root" >&2
	exit 1
fi
if [ "$(uname -s)" != Linux ] || [ "$(uname -m)" != aarch64 ]; then
	echo "error: нужен Linux aarch64" >&2
	exit 1
fi

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get -y install \
	mkimage mkimage-preinstall hasher git-core make gcc gcc-c++ rpm-build \
	kpartx python3 apt-https ca-certificates

if ! id "$BUILDER" >/dev/null 2>&1; then
	useradd -m -s /bin/bash -G wheel "$BUILDER"
fi

if ! grep -Eq '^allowed_mountpoints=.*/proc' /etc/hasher-priv/system; then
	if grep -q '^allowed_mountpoints=' /etc/hasher-priv/system; then
		echo "error: allowed_mountpoints уже задан и не содержит /proc;" >&2
		echo "поправьте /etc/hasher-priv/system вручную" >&2
		exit 1
	fi
	printf '%s\n' 'allowed_mountpoints=/proc' >> /etc/hasher-priv/system
fi

/usr/sbin/hasher-useradd "$BUILDER"
systemctl restart hasher-privd

printf '%s\n' \
	"host готов для пользователя $BUILDER." \
	"Перелогиньтесь (группы hasher применяются к новому входу), затем:" \
	"  sh scripts/stage1/build_def.sh" \
	"Версии установленных пакетов зафиксированы в docs/build-environment.md."
