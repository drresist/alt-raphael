#!/usr/bin/env python3
"""Проверяет обязательные файлы, локальные Markdown-ссылки и line-якоря."""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "ROADMAP.md",
    "LICENSE",
    "AGENTS.md",
    "CHANGELOG.md",
    "Makefile",
    ".gitignore",
    ".github/workflows/validate.yml",
    "scripts/doctor.sh",
    "scripts/validate_docs.py",
    "docs/plan-review.md",
    "docs/sources.md",
    "docs/architecture.md",
    "docs/research.md",
    "docs/hardware-support.md",
    "docs/risks.md",
    "docs/archive/ROADMAP-v1.md",
    "docs/build-environment.md",
    "docs/reports/stage-0.md",
    "docs/reports/stage-1.md",
    "docs/reports/stage-2.md",
    "docs/reports/stage-3.md",
    "docs/device-info.md",
    "docs/recovery.md",
    "docs/adr/0005-ram-probe.md",
    "scripts/device-info.sh",
    "scripts/device_info.py",
    "tests/test_device_info.py",
    "docs/nura-baseline.md",
    "configs/nura-baseline.json",
    "configs/stage1.json",
    "scripts/validate_stage1.py",
    "tests/test_stage1.py",
    "scripts/stage1/build_def.sh",
    "scripts/stage1/fetch_inputs.py",
    "scripts/stage1/provision_host.sh",
    "docs/adr/0001-downstream-kernel-baseline.md",
    "docs/adr/0002-aarch64-build-environment.md",
    "docs/adr/0003-boot-and-recovery.md",
    "docs/adr/0004-archived-nura-baseline.md",
    "docs/kernel.md",
    "docs/reports/stage-4.md",
    "configs/stage4.json",
    "scripts/validate_stage4.py",
    "scripts/stage4/fetch_source.py",
    "scripts/stage4/build_kernel.sh",
    "tests/test_stage4.py",
    "kernel/config/full.config",
    "kernel/config/ram.config",
    "kernel/config/qemu-test.config",
    "kernel/raphael-ram.dts",
    "kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch",
    "docs/rootfs.md",
    "docs/reports/stage-5.md",
    "configs/stage5.json",
    "scripts/validate_stage5.py",
    "scripts/stage5/make_rootfs.sh",
    "scripts/stage5/check_rootfs.py",
    "tests/test_stage5.py",
    "docs/boot-image.md",
    "docs/reports/stage-6.md",
    "configs/stage6.json",
    "scripts/validate_stage6.py",
    "scripts/stage6/build_boot.py",
    "scripts/stage6/build_initramfs.sh",
    "scripts/stage6/build_rootsearch_initramfs.sh",
    "scripts/stage6/fix_cpio_devices.py",
    "boot/shim.S",
    "boot/bootimg.py",
    "boot/ramdisk.py",
    "initramfs/init",
    "tests/test_stage6.py",
    "tests/shim_host.c",
    "docs/reports/stage-7.md",
    "configs/stage7.json",
    "scripts/validate_stage7.py",
    "tests/test_stage7.py",
    "docs/test-methods.md",
]
LINK_START_RE = re.compile(r"!?\[[^\]]*\]\(")
REF_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^>\s]+)>?")
HREF_RE = re.compile(r"""href=["']([^"']+)["']""")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
LINE_ANCHOR_RE = re.compile(r"^L(\d+)(?:-L(\d+))?$")


def check_required() -> list[str]:
    return [name for name in REQUIRED if not (ROOT / name).is_file()]


def iter_markdown() -> list[Path]:
    # Local build trees can include complete third-party repositories.
    files = []
    for path, dirs, names in os.walk(ROOT):
        skip = {".git", "node_modules", ".venv", "__pycache__"}
        if Path(path) == ROOT:
            skip.update({"artifacts", "build", "out", "linux"})
        dirs[:] = [d for d in dirs if d not in skip]
        files.extend(Path(path) / n for n in names if n.endswith(".md"))
    return sorted(files)


def iter_link_targets(line: str) -> Iterator[str]:
    """Возвращает цели inline Markdown-ссылок, включая URL с круглыми скобками."""
    pos = 0
    while True:
        match = LINK_START_RE.search(line, pos)
        if not match:
            return
        i = match.end()
        if i < len(line) and line[i] == "<":
            end = line.find(">", i + 1)
            if end < 0:
                return
            yield line[i + 1 : end]
            pos = end + 1
            continue
        chars: list[str] = []
        depth = 0
        j = i
        while j < len(line):
            char = line[j]
            if char == "\\" and j + 1 < len(line):
                chars.append(line[j + 1])
                j += 2
                continue
            if char == ")" and depth == 0:
                break
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            chars.append(char)
            j += 1
        yield "".join(chars).strip()
        pos = j + 1


def iter_reference_targets(line: str) -> Iterator[str]:
    match = REF_DEF_RE.match(line)
    if match:
        yield match.group(1)


def validate_target(
    raw: str,
    md: Path,
    line_no: int,
    errors: list[str],
    counter: dict[str, int],
) -> None:
    target = raw.strip()
    target = target.split()[0] if target.split() else ""
    if not target or target.startswith("#") or SCHEME_RE.match(target):
        return
    path_part, has_fragment, fragment = target.partition("#")
    path_part = unquote(path_part)
    if not path_part:
        return
    dest = (md.parent / path_part).resolve()
    try:
        dest.relative_to(ROOT)
    except ValueError:
        errors.append(f"{md.relative_to(ROOT)}:{line_no}: ссылка вне репозитория: {raw}")
        return
    if not dest.exists():
        errors.append(f"{md.relative_to(ROOT)}:{line_no}: нет цели ссылки: {raw}")
        return
    counter["checked"] += 1
    if has_fragment:
        anchor = LINE_ANCHOR_RE.match(fragment)
        if anchor and dest.is_file():
            lines = len(dest.read_text(encoding="utf-8", errors="replace").splitlines())
            start = int(anchor.group(1))
            end = int(anchor.group(2) or start)
            if start > end or end > lines:
                errors.append(
                    f"{md.relative_to(ROOT)}:{line_no}: line-якорь вне файла: {raw} "
                    f"(строк: {lines})"
                )


def check_links() -> tuple[list[str], int]:
    errors: list[str] = []
    counter = {"checked": 0}
    for md in iter_markdown():
        text = md.read_text(encoding="utf-8")
        in_fence = False
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            targets = list(iter_link_targets(line))
            targets.extend(iter_reference_targets(line))
            targets.extend(HREF_RE.findall(line))
            for raw in targets:
                validate_target(raw, md, line_no, errors, counter)
    return errors, counter["checked"]


def main() -> int:
    errors = []
    missing = check_required()
    if missing:
        errors.extend(f"нет обязательного файла: {name}" for name in missing)
    link_errors, checked = check_links()
    errors.extend(link_errors)
    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} ошибок")
        return 1
    print(
        f"OK: {len(iter_markdown())} Markdown-файлов, "
        f"{checked} локальных ссылок проверено"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
