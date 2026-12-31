#!/usr/bin/env python3
"""Patch the 130.026.001 CarPlay daemon for the 26er HU's older libnvomx ABI.

Two independent incompatibilities were found and fixed on 2026-12-30:

1. OMX_PARAM_PORTDEFINITIONTYPE size
   The 130.026.001 libnvomx (the same one GStreamer's gst-openmax 0.10.1
   nvidia-version 0.0004 uses) expects a 96-byte port definition
   (OMX_PARAM_PORTDEFINITIONTYPE, nVersion 0x00000101 in the gst-openmax
   header).  The daemon was built against a 176-byte layout.  Its
   GetParameter(OMX_IndexParamPortDefinition) with nSize=176 returns
   OMX_ErrorBadParameter (0x80001005); the daemon treats that as fatal
   and reports "video: backend unavailable (rc=-4)".
   Six `mov r3, #176` instructions are changed to `mov r3, #96`.

2. Input buffer count
   Port 0 (input) reports nBufferCountMin=10.  The daemon clamps
   nBufferCountActual to 8, allocates only 8 input buffers and never
   populates the port.  The Loaded->Idle transition then times out and
   the daemon again returns rc=-4.  The clamp is changed from 8 to 10.
   The 130 daemon's OMX app structure already has room for 10 input
   buffer pointers (array at +36, output array starts at +76).

The patch does not touch OMX_Init, OMX_GetHandle, the EGL/GLES2 render
path, the H.264 shaders, USB, iAP2, MFi, or AirPlay.  The resulting
daemon reaches "video: backend=1 ready (800x480)" and completes the
Idle/Executing transitions on the 26er.

Usage:
    python3 patch_130_daemon.py ORIGINAL_DAEMON OUTPUT_DAEMON

The original and patched SHA-256 values are checked.  The input file is
never modified.  If the input is already patched, it is copied to the
output after verifying the patched hash.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ORIGINAL_SHA256 = "43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe"
PATCHED_SHA256 = "0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695"

# (virtual address in the ELF, old 4 bytes, new 4 bytes, description)
# The daemon is an ET_EXEC with the first PT_LOAD at vaddr 0x10000 and
# file offset 0, so file_offset = vaddr - 0x10000.
PATCHES: list[tuple[int, bytes, bytes, str]] = [
    (0x1DBDC, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_submit: portdef nSize 176 -> 96"),
    (0x1FE3C, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_open: port 0 GetParameter nSize 176 -> 96"),
    (0x1FEDC, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_open: port 1 GetParameter nSize 176 -> 96"),
    (0x1FF78, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_open: second portdef query nSize 176 -> 96"),
    (0x20014, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_open: input portdef query nSize 176 -> 96"),
    (0x20090, bytes.fromhex("b030a0e3"), bytes.fromhex("6030a0e3"),
     "cp_hw_tegra_open: output portdef query nSize 176 -> 96"),
    (0x1FE90, bytes.fromhex("08005ae3"), bytes.fromhex("0a005ae3"),
     "cp_hw_tegra_open: cmp r10,#8 -> #10 (input buffer clamp)"),
    (0x1FE94, bytes.fromhex("08a0a0a3"), bytes.fromhex("0aa0a0a3"),
     "cp_hw_tegra_open: movge r10,#8 -> #10 (input buffer clamp)"),
]

VADDR_TO_FILE_DELTA = 0x10000


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_patches(data: bytes) -> bytes:
    patched = bytearray(data)
    for vaddr, old, new, desc in PATCHES:
        off = vaddr - VADDR_TO_FILE_DELTA
        cur = bytes(patched[off:off + 4])
        if cur != old:
            raise ValueError(
                f"unexpected bytes at {vaddr:#x} (file {off:#x}) for {desc}: "
                f"got {cur.hex()}, expected {old.hex()}"
            )
        patched[off:off + 4] = new
    return bytes(patched)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", type=Path, help="original entrynav_carplayd_entrynav")
    ap.add_argument("output", type=Path, help="path for the patched daemon")
    args = ap.parse_args()

    data = args.input.read_bytes()
    src_hash = sha256(data)
    if src_hash == PATCHED_SHA256:
        args.output.write_bytes(data)
        print(f"input is already patched ({src_hash}); copied to {args.output}")
        return 0
    if src_hash != ORIGINAL_SHA256:
        print(
            f"ERROR: unexpected input SHA-256 {src_hash}; expected {ORIGINAL_SHA256}",
            file=sys.stderr,
        )
        return 2

    try:
        patched = apply_patches(data)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3

    out_hash = sha256(patched)
    if out_hash != PATCHED_SHA256:
        print(
            f"ERROR: patched SHA-256 {out_hash} != expected {PATCHED_SHA256}",
            file=sys.stderr,
        )
        return 4

    args.output.write_bytes(patched)
    args.output.chmod(0o755)
    print(f"wrote {args.output} ({len(patched)} bytes)")
    print(f"patched SHA-256 {out_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
