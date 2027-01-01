#!/usr/bin/env python3
"""Allow lower AirPlay maxFPS values in the alloc4m-patched 130 daemon.

The stock 130 daemon accepts only ``--max-fps 30`` and ``--max-fps 60``.
The iPhone honours the ``maxFPS`` value from the AirPlay ``/info`` display
record, so lowering it can cap the source rate before the software decoder.
This patch accepts any integer from 15 to 60.  The value is stored unchanged
and is exported as before; the default stays 30.

The parser's two equality checks at VA 0x142b0/0x142b4 are replaced by
``sub r2, r3, #15`` followed by ``cmp r2, #45`` and the existing ``bhi`` to
the error block.  The CMP immediate must have Rd=0 (0xE352002D); a nonzero
Rd field is undefined and raises SIGILL on the target.  r2 is scratch (the
accepted path reloads it from r1 just afterwards); r3 keeps the original
value for the config store at 0x142c4.
The error text and the first help line are replaced with equal-length text.

Usage:
    python3 patch_130_daemon_maxfps.py ALLOC4M_DAEMON OUTPUT_DAEMON

The input is verified and never modified.  The patch chain is deterministic:
alloc4m SHA-256 d3a67768... -> maxfps SHA-256 c2d2ee8e... .
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ALLOC4M_SHA256 = "d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26"
MAXFPS_SHA256 = "0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553"

# (virtual address, old bytes, new bytes, description)
# The daemon is ET_EXEC with p_vaddr 0x10000 mapping to file offset 0.
PATCHES: list[tuple[int, bytes, bytes, str]] = [
    (0x142B0,
     bytes.fromhex("1e0053e33c0053131d00001a"),
     bytes.fromhex("0f2043e22d0052e31d00008a"),
     "accept --max-fps in the range 15..60 instead of exactly 30 or 60"),
    (0x4A128,
     b"invalid --max-fps (expected 30 or 60)\0",
     b"invalid --max-fps (expected 15 to 60)\0",
     "update the parser error text"),
    (0x4A749,
     b"  --max-fps 30|60             Max video FPS (default: 30)\n",
     b"  --max-fps 15-60             Max video FPS (default: 30)\n",
     "update the --help line"),
]

VADDR_TO_FILE_DELTA = 0x10000


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_patches(data: bytes) -> bytes:
    patched = bytearray(data)
    for vaddr, old, new, desc in PATCHES:
        if len(old) != len(new):
            raise ValueError(f"patch length mismatch for {desc}")
        off = vaddr - VADDR_TO_FILE_DELTA
        cur = bytes(patched[off:off + len(old)])
        if cur != old:
            raise ValueError(
                f"unexpected bytes at {vaddr:#x} (file {off:#x}) for {desc}: "
                f"got {cur.hex()}, expected {old.hex()}"
            )
        patched[off:off + len(new)] = new
    return bytes(patched)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", type=Path, help="alloc4m-patched entrynav_carplayd_entrynav")
    ap.add_argument("output", type=Path, help="path for the maxfps daemon")
    args = ap.parse_args()

    data = args.input.read_bytes()
    src_hash = sha256(data)
    if src_hash == MAXFPS_SHA256:
        args.output.write_bytes(data)
        args.output.chmod(0o755)
        print(f"input is already maxfps-patched ({src_hash}); copied to {args.output}")
        return 0
    if src_hash != ALLOC4M_SHA256:
        print(
            f"ERROR: unexpected input SHA-256 {src_hash}; expected alloc4m "
            f"{ALLOC4M_SHA256}. Run patch_130_daemon_alloc4m.py first.",
            file=sys.stderr,
        )
        return 2

    try:
        patched = apply_patches(data)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3

    out_hash = sha256(patched)
    if out_hash != MAXFPS_SHA256:
        print(
            f"ERROR: patched SHA-256 {out_hash} != expected {MAXFPS_SHA256}",
            file=sys.stderr,
        )
        return 4

    args.output.write_bytes(patched)
    args.output.chmod(0o755)
    print(f"wrote {args.output} ({len(patched)} bytes)")
    print(f"maxfps SHA-256 {out_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
