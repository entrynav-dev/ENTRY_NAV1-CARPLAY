#!/usr/bin/env python3
"""Build a FLIC-shaped test blob with the stock bootstrap and a mock root stage.

This is test material only: the first bytes are not a working FLIC exploit.
It mirrors the layout produced by exploit/flic_stock/build_usb_payload.py so the
x.sh launcher, the bootstrap extraction and the root-stage extraction can be
exercised end to end without a real FLIC payload or root commands.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]  # research/flic-pathinject-.../tests -> repo root
MOCK_ROOT_STAGE = b"""#!/bin/sh
# Mock root stage for the path-injection layout test.
{
  echo "FLIC_MOCK_ROOT_STAGE uid=$(id -u 2>/dev/null)"
  echo "argv=$*"
} >> /tmp/flic_pathinject_root.log 2>&1
: > /tmp/flic_stock_root_done
exit 0
"""


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bootstrap", type=Path,
                   default=REPO / "exploit" / "flic_stock" / "bootstrap.sh")
    p.add_argument("--boot-offset", type=int, default=8192)
    p.add_argument("--root-offset", type=int, default=12288)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()

    if args.boot_offset < 256 or args.root_offset <= args.boot_offset:
        raise SystemExit("invalid offsets")
    boot_src = args.bootstrap.read_text(encoding="utf-8")
    if "@ROOT_OFFSET@" not in boot_src:
        raise SystemExit("bootstrap template lacks @ROOT_OFFSET@")
    # Match the builder's :06d formatting so the extraction path is exercised
    # with the same leading-zero offsets the production bootstrap uses.
    boot = boot_src.replace("@ROOT_OFFSET@", f"{args.root_offset:06d}").encode()

    head = b"FLIC-PATHINJECT-MOCK-PAYLOAD"
    if len(head) > args.boot_offset:
        raise SystemExit("boot offset too small")
    blob = bytearray(head + b"\0" * (args.boot_offset - len(head)))
    blob += boot
    if len(blob) > args.root_offset:
        raise SystemExit(f"bootstrap ({len(boot)} bytes) overlaps root offset")
    blob += b"\0" * (args.root_offset - len(blob))
    blob += MOCK_ROOT_STAGE
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(blob)
    os.chmod(args.out, 0o644)
    print(f"wrote {args.out} ({len(blob)} bytes, boot={args.boot_offset}, "
          f"root={args.root_offset}, bootstrap={len(boot)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
