#!/usr/bin/env python3
"""Add the 4 MB output-buffer allocation to a v2-patched 130 daemon.

The v2 daemon (patch_130_daemon.py) still uses the OMX output port's
nBufferSize of 38,016 bytes for its first output buffer.  That is too small
for an 800x480 I420 frame (576,000 bytes), so the old libnvomx rejects the
buffer with an insufficient-buffer-size error.  Raising nBufferSize through
SetParameter returns success but is ignored by this library
(GetParameter still reports 38,016).  OMX_AllocateBuffer accepts 4 MB.

This layer replaces the `ldr r3,[sp,#0x50]` at VA 0x200cc with a branch to
a 12-byte code cave at VA 0x4a598.  The cave loads r3=0x00400000 and
branches back to 0x200d0.  It overwrites the 12 bytes of the `--video-shm`
option/help string at 0x4a598, so that option no longer works in this
binary; the tegra video backend does not use it.

The patch only removes the buffer-size failure.  It does not add H.264
High Profile support: the stock TVMR decoder still emits black frames for
the CarPlay stream (High Profile 3.1, CABAC, 8x8).  See
reports/CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md.

Usage:
    python3 patch_130_daemon_alloc4m.py V2_DAEMON OUTPUT_DAEMON

The input must be the v2 output of patch_130_daemon.py.  Its SHA-256 and the
patched SHA-256 are verified; the input is never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

V2_SHA256 = "0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695"
ALLOC4M_SHA256 = "d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26"

# (virtual address, old bytes, new bytes, description)
# The daemon is ET_EXEC with p_vaddr 0x10000 mapping to file offset 0.
PATCHES: list[tuple[int, bytes, bytes, str]] = [
    (0x200CC, bytes.fromhex("50309de5"), bytes.fromhex("31a900ea"),
     "branch from the first output-buffer size load to the code cave"),
    (0x4A598,
     bytes.fromhex("202d2d766964656f2d73686d"),
     bytes.fromhex("003000e3403040e3ca56ffea"),
     "code cave: movw r3,#0; movt r3,#0x40; b 0x200d0"),
]

VADDR_TO_FILE_DELTA = 0x10000


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_patches(data: bytes) -> bytes:
    patched = bytearray(data)
    for vaddr, old, new, desc in PATCHES:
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
    ap.add_argument("input", type=Path, help="v2-patched entrynav_carplayd_entrynav")
    ap.add_argument("output", type=Path, help="path for the alloc4m daemon")
    args = ap.parse_args()

    data = args.input.read_bytes()
    src_hash = sha256(data)
    if src_hash == ALLOC4M_SHA256:
        args.output.write_bytes(data)
        print(f"input is already alloc4m ({src_hash}); copied to {args.output}")
        return 0
    if src_hash != V2_SHA256:
        print(
            f"ERROR: unexpected input SHA-256 {src_hash}; expected v2 {V2_SHA256}. "
            "Run patch_130_daemon.py first.",
            file=sys.stderr,
        )
        return 2

    try:
        patched = apply_patches(data)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3

    out_hash = sha256(patched)
    if out_hash != ALLOC4M_SHA256:
        print(
            f"ERROR: patched SHA-256 {out_hash} != expected {ALLOC4M_SHA256}",
            file=sys.stderr,
        )
        return 4

    args.output.write_bytes(patched)
    args.output.chmod(0o755)
    print(f"wrote {args.output} ({len(patched)} bytes)")
    print(f"alloc4m SHA-256 {out_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
