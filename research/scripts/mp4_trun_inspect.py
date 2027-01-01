#!/usr/bin/env python3
"""Dump the box tree and trun fields of an ISO-BMFF/MP4 file (read-only).

Used for docs/poc-frag-mp4-2026-12-23.md. It never decodes media payloads.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path

CONTAINERS = {
    b"moov", b"trak", b"mdia", b"minf", b"stbl", b"dinf", b"mvex", b"moof",
    b"traf", b"edts", b"udta", b"mfra",
}


def parse_boxes(data: bytes, start: int, end: int, out: list[str], depth: int = 0) -> None:
    off = start
    while off + 8 <= end:
        size = struct.unpack_from(">I", data, off)[0]
        typ = data[off + 4:off + 8]
        header = 8
        if size == 1:
            size = struct.unpack_from(">Q", data, off + 8)[0]
            header = 16
        elif size == 0:
            size = end - off
        if size < header or off + size > end:
            out.append(f"{'  ' * depth}! invalid box at {off:#x}: size={size} type={typ!r}")
            return
        extra = ""
        if typ == b"trun" and off + 16 <= off + size:
            version_flags = struct.unpack_from(">I", data, off + 8)[0]
            count = struct.unpack_from(">I", data, off + 12)[0]
            flags = version_flags & 0xFFFFFF
            extra = f"  version={version_flags >> 24} flags=0x{flags:06x} sample_count={count} (0x{count:08X})"
            if flags & 1 and off + 20 <= off + size:
                extra += f" data_offset={struct.unpack_from('>i', data, off + 16)[0]}"
        out.append(f"{'  ' * depth}{off:#06x}-{off + size:#06x} {size:5d}  {typ.decode('latin1')}{extra}")
        if typ in CONTAINERS:
            parse_boxes(data, off + header, off + size, out, depth + 1)
        off += size
    if off != end and start != end:
        out.append(f"{'  ' * depth}! {end - off} trailing bytes at {off:#x}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mp4", type=Path)
    args = parser.parse_args()
    data = args.mp4.read_bytes()
    out: list[str] = []
    parse_boxes(data, 0, len(data), out)
    print(f"file: {args.mp4}")
    print(f"size: {len(data)} bytes")
    print("\n".join(out))
    truns = [line for line in out if " trun" in line]
    if len(truns) >= 2:
        counts = [int(line.split("sample_count=")[1].split()[0]) for line in truns]
        total = sum(counts) & 0xFFFFFFFF
        print(f"trun sample counts: {counts}; 32-bit sum: {total} (0x{total:08X})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
