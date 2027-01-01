#!/usr/bin/env python3
"""Resolve ARM PC-relative literal pools and string references in a disassembly range.

Usage:
    python3 arm_refs.py <elf> <start> <stop> [--dis]

Prints every resolved PC-relative string reference in the range.  This is a
read-only helper used for the FLIC player/indexer analysis; it does not modify
the binary.
"""
from __future__ import annotations

import argparse
import re
import struct
import subprocess
import sys
from pathlib import Path

OBJDUMP = "arm-linux-gnueabi-objdump"
READELF = "readelf"


def load_sections(elf: Path) -> dict[str, tuple[int, int, int]]:
    out = subprocess.check_output([READELF, "-SW", str(elf)], text=True)
    sections: dict[str, tuple[int, int, int]] = {}
    for line in out.splitlines():
        m = re.match(
            r"\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)",
            line,
        )
        if m:
            sections[m.group(1)] = (
                int(m.group(2), 16),
                int(m.group(3), 16),
                int(m.group(4), 16),
            )
    return sections


def vaddr_to_offset(
    sections: dict[str, tuple[int, int, int]], addr: int
) -> tuple[int, str] | tuple[None, None]:
    for name, (va, off, size) in sections.items():
        if va <= addr < va + size:
            return off + (addr - va), name
    return None, None


def read_cstring(data: bytes, offset: int, limit: int = 300) -> bytes:
    end = data.find(b"\0", offset, offset + limit)
    if end < 0:
        end = min(len(data), offset + limit)
    return data[offset:end]


def resolve_range(elf: Path, start: int, stop: int, show_dis: bool) -> None:
    data = elf.read_bytes()
    sections = load_sections(elf)
    out = subprocess.check_output(
        [
            OBJDUMP,
            "-d",
            f"--start-address={start:#x}",
            f"--stop-address={stop:#x}",
            str(elf),
        ],
        text=True,
    )
    lines = out.splitlines()
    if show_dis:
        print("\n".join(lines))
    for i, line in enumerate(lines):
        m = re.match(
            r"\s*([0-9a-f]+):\s+[0-9a-f]+\s+(ldr\w*)\s+(r\d+|sl|ip|fp|lr|pc),"
            r" \[pc, #(\d+)\]\s+@ ([0-9a-f]+)",
            line,
        )
        if not m:
            continue
        ldr_addr = int(m.group(1), 16)
        reg = m.group(3)
        literal_addr = int(m.group(5), 16)
        lit_off, _ = vaddr_to_offset(sections, literal_addr)
        if lit_off is None:
            continue
        raw = struct.unpack_from("<I", data, lit_off)[0]
        # Direct string pointer:  ldr rX, [pc, #imm] where value points inside rodata
        str_off, sec_name = vaddr_to_offset(sections, raw)
        if str_off is not None and sec_name in (".rodata", ".data", ".dynstr"):
            s = read_cstring(data, str_off)
            if s and all(32 <= c < 127 or c in (9, 10, 13) for c in s):
                print(
                    f"{ldr_addr:#x}: {reg} <- [{literal_addr:#x}] = {raw:#x} "
                    f"({sec_name}) {s.decode('ascii', 'replace')!r}"
                )
                continue
        # Offset form: add reg, pc, reg  (target = add_addr + 8 + raw)
        for line2 in lines[i + 1 : i + 12]:
            m2 = re.match(
                rf"\s*([0-9a-f]+):\s+[0-9a-f]+\s+add\s+{reg}, pc, {reg}", line2
            )
            if not m2:
                continue
            add_addr = int(m2.group(1), 16)
            target = (add_addr + 8 + raw) & 0xFFFFFFFF
            off, sec_name = vaddr_to_offset(sections, target)
            if off is not None:
                s = read_cstring(data, off)
                if s and all(32 <= c < 127 or c in (9, 10, 13) for c in s):
                    print(
                        f"{ldr_addr:#x}: {reg} -> {target:#x} ({sec_name}) "
                        f"{s.decode('ascii', 'replace')!r}"
                    )
            break


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf", type=Path)
    p.add_argument("start", type=lambda x: int(x, 0))
    p.add_argument("stop", type=lambda x: int(x, 0))
    p.add_argument("--dis", action="store_true", help="also print disassembly")
    args = p.parse_args(argv)
    resolve_range(args.elf, args.start, args.stop, args.dis)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
