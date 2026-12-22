#!/bin/sh
# Сборка alt-mobile-phosh-def для p11 на подготовленном Linux aarch64-хосте.
# Запускать не из root: пользователю нужен hasher (см. docs/build-environment.md).
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
WORK=${STAGE1_WORKDIR:-"$HOME/altraphael-stage1"}
OUT=${STAGE1_IMAGEDIR:-"$HOME/out"}
MANIFEST="$ROOT/configs/stage1.json"
PYTHON=${PYTHON:-python3}

if [ "$(uname -s)" != Linux ] || [ "$(uname -m)" != aarch64 ]; then
	echo "error: сборка userspace требует нативного Linux aarch64 (ADR-0002)" >&2
	exit 1
fi
if [ "$(id -u)" = 0 ]; then
	echo "error: запускать от обычного пользователя с настроенным hasher" >&2
	exit 1
fi
if [ ! -d /usr/share/mkimage ] || ! command -v hsh >/dev/null 2>&1; then
	echo "error: не установлены mkimage/hasher; см. docs/build-environment.md" >&2
	exit 1
fi
if ! rpm -q kpartx apt-https >/dev/null; then
	echo "error: для tar2fs и HTTPS нужны kpartx и apt-https" >&2
	exit 1
fi
if ! grep -Eq '^allowed_mountpoints=.*/proc' /etc/hasher-priv/system; then
	echo "error: в /etc/hasher-priv/system нужен allowed_mountpoints=/proc" >&2
	exit 1
fi

"$PYTHON" "$ROOT/scripts/validate_stage1.py"
params=$("$PYTHON" - "$MANIFEST" <<'PY'
import json, shlex, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
print("M_REPO=" + shlex.quote(m["mkimage_profiles"]["url"]))
print("M_COMMIT=" + shlex.quote(m["mkimage_profiles"]["commit"]))
print("M_SNAPSHOT=" + shlex.quote(m["apt_snapshot"]["url"]))
print("M_TARGET=" + shlex.quote(m["target"]))
print("M_ARCH=" + shlex.quote(m["arch"]))
print("M_BRANCH=" + shlex.quote(m["branch"]))
PY
)
eval "$params"

mkdir -p "$WORK/apt" "$WORK/build" "$OUT"
cat > "$WORK/apt/sources.snapshot" <<EOF
rpm [p11] $M_SNAPSHOT aarch64 classic
rpm [p11] $M_SNAPSHOT noarch classic
EOF
cat > "$WORK/apt/apt.conf.snapshot" <<EOF
Dir::Etc::main "/dev/null";
Dir::Etc::parts "/var/empty";
Dir::Etc::SourceParts "/var/empty";
Dir::Etc::sourcelist "$WORK/apt/sources.snapshot";
EOF

SRC="$WORK/mkimage-profiles"
if [ ! -d "$SRC/.git" ]; then
	git clone "$M_REPO" "$SRC"
fi
changes=$(git -C "$SRC" status --porcelain)
if [ -n "$changes" ]; then
	echo "error: есть локальные изменения mkimage-profiles в $SRC" >&2
	exit 1
fi
if ! git -C "$SRC" cat-file -e "$M_COMMIT^{commit}" 2>/dev/null; then
	git -C "$SRC" fetch -q origin
fi
git -C "$SRC" checkout -q --detach "$M_COMMIT"
if [ "$(git -C "$SRC" rev-parse HEAD)" != "$M_COMMIT" ]; then
	echo "error: HEAD не совпадает с закреплённым commit" >&2
	exit 1
fi

cd "$SRC"
exec make "$M_TARGET" \
	ARCH="$M_ARCH" BRANCH="$M_BRANCH" \
	APTCONF="$WORK/apt/apt.conf.snapshot" \
	BUILDDIR="$WORK/build" IMAGEDIR="$OUT" \
	DEBUG=1 CLEAN=1 REPORT=1 SAVE_PROFILE=1
