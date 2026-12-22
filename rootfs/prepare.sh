#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Run as the hasher user in an isolated ALT p11 arm64 builder.
set -euo pipefail
export LC_ALL=C
repo=$(cd "$(dirname "$0")/.." && pwd)
[[ $(uname -sm) == 'Linux aarch64' && $EUID != 0 ]] || {
    echo 'Use a non-root hasher account on Linux aarch64' >&2
    exit 1
}
work=${1:?expected a new absolute work directory}
[[ $work == "$HOME/"* && $work != *[[:space:]]* && ! -e $work ]] || {
    echo 'Provide a new work directory under HOME' >&2
    exit 1
}
mkdir "$work"
mkdir "$work/hasher"
python3 - "$repo/configs/stage1.json" "$work" <<'PY'
from pathlib import Path
import json, sys
snap = json.loads(Path(sys.argv[1]).read_text())["apt_snapshot"]
directory = Path(sys.argv[2]).resolve()
url = snap["url"]
if url != "https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21":
    raise SystemExit("unexpected repository")
src = directory / "sources.list"
src.write_text("".join(f"rpm [p11] {url} {arch} classic\n" for arch in ["aarch64", "noarch"]))
(directory / "apt.conf").write_text(f'''Dir::Etc::main "/dev/null";
Dir::Etc::parts "/var/empty";
Dir::Etc::SourceParts "/var/empty";
Dir::Etc::sourcelist "{src}";
''')
PY
hsh --initroot-only --without-stuff --no-cache --save-fakeroot --excludedocs \
    --pkg-build-list='' --apt-config="$work/apt.conf" -- "$work/hasher"
hsh-install --excludedocs -- "$work/hasher" basesystem branding-alt-mobile-release
mapfile -t packages < <(grep -E '^[[:alnum:]][[:alnum:]+_.-]*$' "$repo/rootfs/console.list")
hsh-install --excludedocs --mountpoints=/proc -- "$work/hasher" "${packages[@]}"
hsh-run --rooter -- "$work/hasher" rpm -qa --qf '%{NAME}\t%{EVR}.%{ARCH}\n' | sort > "$work/packages.tsv"
hsh-run --rooter -- "$work/hasher" /bin/bash -ec \
    'test -x /sbin/init && exec /usr/lib/systemd/systemd --version'
