#!/usr/bin/env python3
"""Compose a OnePlus 16 qmcs image without losing demura calibration.

The upstream qmcs-release.img is a generic 30 MiB FAT image.  On the
OnePlus 16 the qmcs partition is 128 MiB and also contains the panel's
demura calibration files.  Flashing the generic image can make those
files unreachable.

This helper starts from a stock/dumped qmcs image, adds only:

    EFI/Boot/BootMenu.efi
    efisp/MemPatchDrv.efi

and leaves every existing file (including demura_*) in place.

Requires mtools (mcopy, mmd, mdir) on Linux or WSL.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run(args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, capture_output=True, check=check)


def mtools(tool: str, image: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run([tool, "-i", str(image), *args], check=check)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock-qmcs", required=True, type=Path)
    p.add_argument("--bootmenu", required=True, type=Path)
    p.add_argument("--mempatch", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--allow-no-demura", action="store_true")
    p.add_argument("--force", action="store_true")
    args = p.parse_args()

    for f in (args.stock_qmcs, args.bootmenu, args.mempatch):
        if not f.is_file():
            print(f"missing input: {f}", file=sys.stderr)
            return 2
    if args.output.exists() and not args.force:
        print(f"output exists (use --force): {args.output}", file=sys.stderr)
        return 2
    for tool in ("mcopy", "mmd", "mdir"):
        if shutil.which(tool) is None:
            print(f"missing mtools command: {tool}", file=sys.stderr)
            return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.stock_qmcs, args.output)

    listing = mtools("mdir", args.output, "-/", "::/").stdout
    has_demura = "demura" in listing.lower()
    if not has_demura and not args.allow_no_demura:
        print("stock qmcs has no demura_* files; refusing (use --allow-no-demura to override)", file=sys.stderr)
        return 3

    # mmd returns non-zero when the directory already exists; ignore that.
    for d in ("::/EFI", "::/EFI/Boot", "::/efisp"):
        mtools("mmd", args.output, d, check=False)

    mtools("mcopy", args.output, "-o", str(args.bootmenu), "::/EFI/Boot/BootMenu.efi")
    mtools("mcopy", args.output, "-o", str(args.mempatch), "::/efisp/MemPatchDrv.efi")

    after = mtools("mdir", args.output, "-/", "::/").stdout
    upper = after.upper()
    for name in ("BOOTMENU", "MEMPAT", "DEMURA"):
        if name not in upper:
            print(f"verification failed: {name} not found", file=sys.stderr)
            return 4
    if not has_demura:
        print("warning: demura_* still absent; composed image is not OP16-safe", file=sys.stderr)

    print(f"composed: {args.output}")
    print(f"size:     {args.output.stat().st_size}")
    print(f"sha256:   {sha256(args.output)}")
    print("files:")
    print(after)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
