#!/usr/bin/env python3
"""Rebuild the EntryNav 1 Gateway/FADO/Maincontroller image from PSdZData SWFL.

Reference build 130_026_001, components:
  SWFL 0000245C (Gateway)       4 NRV segments -> 0x40000-0xFFFFF
  SWFL 0000245D (Vehicle ctrl)  1 NRV segment  -> 0x100000-0x13FFFF
  SWFL 0000245E (Maincontroller) uncompressed  -> 0x140000-0x17FFFF

Output is a flat 1,310,720-byte image starting at VA 0x40000. Needs libucl
(`apt-get install libucl1`) for `ucl_nrv2b_decompress_safe_8`.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import sys
from pathlib import Path

BASE = 0x40000
SIZE = 0x140000
REF_SHA256 = "6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0"

# (source_start, source_end, target_start, target_end, compressed)
SEGMENTS = {
    "245c": [
        (0x00000, 0x0DB3C, 0x40000, 0x5FFFF, True),
        (0x0DB3D, 0x1E36D, 0x60000, 0x7FFFF, True),
        (0x1E36E, 0x3EE6B, 0x80000, 0xBFFFF, True),
        (0x3EE6C, 0x60970, 0xC0000, 0xFFFFF, True),
    ],
    "245d": [(0x000000, 0x01BB78, 0x100000, 0x13FFFF, True)],
    "245e": [(0x000000, 0x03FFFF, 0x140000, 0x17FFFF, False)],
}


def load_ucl() -> ctypes.CDLL:
    try:
        ucl = ctypes.CDLL("libucl.so.1")
    except OSError as exc:
        raise SystemExit("libucl.so.1 missing: apt-get install libucl1") from exc
    fn = ucl.ucl_nrv2b_decompress_safe_8
    fn.argtypes = [
        ctypes.c_char_p,
        ctypes.c_uint,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_uint),
        ctypes.c_void_p,
    ]
    fn.restype = ctypes.c_int
    return ucl


def nrv2b(ucl: ctypes.CDLL, comp: bytes, out_len: int) -> bytes:
    out = ctypes.create_string_buffer(out_len)
    olen = ctypes.c_uint(out_len)
    rc = ucl.ucl_nrv2b_decompress_safe_8(comp, len(comp), out, ctypes.byref(olen), None)
    if rc != 0:
        raise ValueError(f"nrv2b failed rc={rc} produced={olen.value}")
    if olen.value != out_len:
        raise ValueError(f"size mismatch: got {olen.value}, want {out_len}")
    return out.raw[:olen.value]


def build(swfl_dir: Path, out: Path) -> str:
    ucl = load_ucl()
    image = bytearray(SIZE)
    for comp_id, segs in SEGMENTS.items():
        src = swfl_dir / f"swfl_0000{comp_id}.bin.130_026_001"
        data = src.read_bytes()
        for s, e, ts, te, compressed in segs:
            chunk = data[s : e + 1]
            want = te - ts + 1
            raw = nrv2b(ucl, chunk, want) if compressed else chunk[:want]
            if len(raw) != want:
                raise ValueError(f"{comp_id} {ts:#x}: got {len(raw)}, want {want}")
            image[ts - BASE : te - BASE + 1] = raw
            print(f"{comp_id} {s:#x}-{e:#x} -> {ts:#x}-{te:#x} ok")
    out.write_bytes(image)
    return hashlib.sha256(image).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--swfl",
        type=Path,
        default=Path("/workspace/PSdZData/extracted/psdzdata/swe/swfl"),
    )
    parser.add_argument("--out", type=Path, default=Path("/tmp/entrynav_gateway_130_026.bin"))
    args = parser.parse_args()
    digest = build(args.swfl, args.out)
    print(f"wrote {args.out} sha256={digest}")
    if digest != REF_SHA256:
        print(f"WARNING: reference sha256 is {REF_SHA256}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
