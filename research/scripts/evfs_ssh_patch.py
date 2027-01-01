#!/usr/bin/env python3
"""Verify or apply the EntryNav1 EVFS SSH debug-mode patch.

Target: /bin/debug_mode_manager-3.9.0 from the 130.026.001 or 130.016.001
EVFS, and the 3.5.0 build from 010.006.019 (SWFL 00002465).  The function
DebugModeManager::check_debug_mode() starts at VA 0xAC20, which is file
offset 0x2C20 in these ELFs.  The 3.5.0 function differs from 3.9.0 in a few
rodata address bytes after the entry (the 0xAE60 often quoted for 3.5.0
is an in-function instruction, not the function start); the 8-byte entry
stub is identical and returns before those bytes are used.

Stock first 8 bytes:
    f0 4f 2d e9 95 de 4d e2    push {r4,r5,r6,r7,r8,sb,sl,fp,lr}; sub sp,sp,#0x950
Patched bytes:
    00 00 a0 e3 1e ff 2f e1    mov r0,#0; bx lr

Return value semantics of the stock function:
    0 = debug   (switch value is 617*k+541, k >= 1)
    1 = field   (switch value 0x021D, or any value with remainder != 541)
    2 = undefined (switch file missing, unreadable, or not 2 bytes)

The patch makes `automatic` always choose the debug branch in main():
check_and_set_sshd(true), then the debug firewall profile
(fw-debug-mode-v4/v6, TCP 22 accepted on eth0), then a debug switch write
that is a no-op because check_debug_mode() now reports debug already.

Bootstrap only: once root is available, the stable final state is the
original 3.9.0 binary plus `/var/opt/firewall/switch = 04 86` (0x0486).
The stock binary reads that value, enters the same debug branch, and FIS
stays valid. Restore the original binary after writing the switch.

This script only patches the ELF.  Rebuilding the UBIFS node, the UBI image
and the LZMA SWFL, and flashing it over UDS, are separate steps and are not
performed here.

Usage:
    python3 scripts/evfs_ssh_patch.py check <debug_mode_manager-3.9.0>
    python3 scripts/evfs_ssh_patch.py apply <input ELF> <output ELF>
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

FILE_OFFSET = 0x2C20
STOCK_BYTES = bytes.fromhex("f04f2de995de4de2")
PATCH_BYTES = bytes.fromhex("0000a0e31eff2fe1")

# Stock SHA-256 -> (EVFS label, expected patched SHA-256)
BUILDS = {
    "85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4": (
        "130.026.001",
        "0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0",
    ),
    "b8a70cd18d61389da1b5873d3425a9d2aa85bd164055a6a472daf141a5be6f43": (
        "130.016.001",
        "aeeed917d1a3412e5275ce17c4503c36323f0c674517a39d3167cfe7cbaae966",
    ),
    "2d0d20b739b6c3ca407f8caa775bac323fd3e92db5d504fc15e7b27994cd798b": (
        "010.006.019 / 3.5.0",
        "908eaad6bcb6fdef904b8aaa5dee84ddf234fa1c1b564e357e7fb12b8bb90b1a",
    ),
}
STOCK_TO_LABEL = {sha: label for sha, (label, _patched) in BUILDS.items()}
PATCHED_TO_LABEL = {patched: label for _sha, (label, patched) in BUILDS.items()}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def classify(data: bytes) -> tuple[str, str, str]:
    """Return (state, build label, sha256) for one ELF image."""
    digest = sha256(data)
    if len(data) < FILE_OFFSET + 8:
        return "too-short", "-", digest
    here = data[FILE_OFFSET:FILE_OFFSET + 8]
    if here == STOCK_BYTES and digest in STOCK_TO_LABEL:
        return "stock", STOCK_TO_LABEL[digest], digest
    if here == PATCH_BYTES and digest in PATCHED_TO_LABEL:
        return "patched", PATCHED_TO_LABEL[digest], digest
    if here == PATCH_BYTES:
        return "patched-unknown-build", "-", digest
    if here == STOCK_BYTES:
        return "stock-unknown-build", "-", digest
    return "unknown", "-", digest


def cmd_check(path: Path) -> int:
    data = path.read_bytes()
    state, label, digest = classify(data)
    print(f"path:   {path}")
    print(f"bytes:  {len(data)}")
    print(f"sha256: {digest}")
    print(f"state:  {state}")
    if label != "-":
        print(f"build:  {label}")
    if state == "stock":
        _stock, patched = BUILDS[digest]
        print(f"patched sha256 would be: {patched}")
        print("result: stock target; apply the 8-byte patch and rebuild the EVFS image")
    elif state == "patched":
        print("result: known patched target; check_debug_mode() returns 0 unconditionally")
    elif state == "stock-unknown-build":
        print("result: the bytes at 0x2C20 look like the stock 3.9.0 function, but the")
        print("        SHA-256 is not one of the two validated builds; do not flash blindly")
    elif state == "patched-unknown-build":
        print("result: the 0x2C20 bytes are the patch, but the SHA-256 is not a validated build")
    else:
        print("result: neither a known stock nor a known patched 3.9.0 image")
    return 0 if state in ("stock", "patched") else 2


def cmd_apply(src: Path, dst: Path) -> int:
    if src.resolve() == dst.resolve():
        print("refusing to overwrite the input in place; use a new output path", file=sys.stderr)
        return 2
    data = src.read_bytes()
    state, label, digest = classify(data)
    if state == "patched":
        print(f"{src} is already patched ({label}); nothing to do", file=sys.stderr)
        return 1
    if state != "stock":
        print(f"refusing to patch: {src} is {state} ({digest})", file=sys.stderr)
        print("only the validated stock 130.026.001 or 130.016.001 3.9.0 binary is accepted", file=sys.stderr)
        return 2
    _stock, expected_patched = BUILDS[digest]
    patched = data[:FILE_OFFSET] + PATCH_BYTES + data[FILE_OFFSET + 8:]
    got = sha256(patched)
    if got != expected_patched:
        print(f"internal error: patched hash {got} != expected {expected_patched}", file=sys.stderr)
        return 3
    dst.write_bytes(patched)
    print(f"source:  {src} ({label}, {digest})")
    print(f"output:  {dst}")
    print(f"sha256:  {got}")
    print("next:    replace the file in the EVFS/UBIFS, rebuild the UBI and SWFL, then flash")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check_parser = sub.add_parser("check", help="classify one debug_mode_manager-3.9.0 ELF")
    check_parser.add_argument("path", type=Path)
    apply_parser = sub.add_parser("apply", help="write a patched copy of a known stock ELF")
    apply_parser.add_argument("input", type=Path)
    apply_parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    if args.command == "check":
        return cmd_check(args.path)
    return cmd_apply(args.input, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
