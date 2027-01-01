#!/usr/bin/env python3
"""Create a FAT32 image from a USB tree with mtools (no mount needed).

Usage: build_fat_image.py --tree <usb-tree> --image <out.img> [--label F31FLIC]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"stdout: {proc.stdout}\nstderr: {proc.stderr}"
        )
    return proc


def mtools_path(rel: Path) -> str:
    return "::/" + rel.as_posix()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tree", type=Path, required=True)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--label", default="F31FLIC")
    p.add_argument("--size-mb", type=int, default=33)
    args = p.parse_args()

    if not args.tree.is_dir():
        raise SystemExit(f"tree missing: {args.tree}")
    args.image.parent.mkdir(parents=True, exist_ok=True)
    if args.image.exists():
        args.image.unlink()

    run(["dd", "if=/dev/zero", f"of={args.image}", "bs=1M",
         f"count={args.size_mb}", "status=none"])
    run(["mkfs.vfat", "-F", "32", "-n", args.label, str(args.image)])

    # Create directories first, shortest depth first.
    dirs = sorted((d for d in args.tree.rglob("*") if d.is_dir()),
                  key=lambda d: (len(d.relative_to(args.tree).parts),
                                 d.relative_to(args.tree).as_posix()))
    for d in dirs:
        rel = d.relative_to(args.tree)
        run(["mmd", "-i", str(args.image), mtools_path(rel)])

    for f in sorted(args.tree.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(args.tree)
        run(["mcopy", "-i", str(args.image), str(f), mtools_path(rel)])

    print(f"created {args.image} from {args.tree}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
