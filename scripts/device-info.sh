#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
# Read-only. No automatic reboot, transport switching, mount or fallback.
set -eu
exec python3 -B "$(dirname "$0")/device_info.py" "$@"
