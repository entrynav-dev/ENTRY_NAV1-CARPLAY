#!/usr/bin/env python3
"""Resolve movw/movt-constructed absolute addresses to ASCII strings in ARM code.

The production EntryNav binaries were built without a literal pool for many
constant addresses; string and global references use movw/movt pairs.  This
helper scans a disassembly range, tracks movw/movt per register inside small
straight-line windows and prints addresses that point to NUL-terminated ASCII.

Usage:
    python3 arm_strings_movt.py <elf> <start> <stop> [--calls] [--dis]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

OBJDUMP = "arm-linux-gnueabi-objdump"
READELF = "readelf"

LINE_RE = re.compile(r"\s*([0-9a-f]+):\s+[0-9a-f]+\s+(.*)$")
MOVW_RE = re.compile(r"movw\s+(r\d+|sl|fp|ip|lr),\s*#(\d+)")
MOVT_RE = re.compile(r"movt\s+(r\d+|sl|fp|ip|lr),\s*#(\d+)")
BL_RE = re.compile(r"bl\s+([0-9a-f]+)\s+<([^>]+)>")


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


def locate(sections: dict[str, tuple[int, int, int]], addr: int):
    for name, (va, off, size) in sections.items():
        if va <= addr < va + size:
            return name, off + (addr - va)
    return None, None


def printable_cstring(data: bytes, off: int, limit: int = 240) -> str | None:
    end = data.find(b"\0", off, off + limit)
    if end <= off:
        return None
    raw = data[off:end]
    if all(32 <= c < 127 or c in (9, 10, 13) for c in raw):
        return raw.decode("ascii")
    return None


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("elf", type=Path)
    p.add_argument("start", type=lambda x: int(x, 0))
    p.add_argument("stop", type=lambda x: int(x, 0))
    p.add_argument("--calls", action="store_true", help="also print call/branch targets")
    p.add_argument("--dis", action="store_true")
    args = p.parse_args(argv)

    data = args.elf.read_bytes()
    sections = load_sections(args.elf)
    out = subprocess.check_output(
        [
            OBJDUMP,
            "-d",
            f"--start-address={args.start:#x}",
            f"--stop-address={args.stop:#x}",
            str(args.elf),
        ],
        text=True,
    )
    lines = out.splitlines()
    if args.dis:
        print("\n".join(lines))

    reg: dict[str, int] = {}
    for line in lines:
        m = LINE_RE.match(line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        # objdump appends " @ comment" after a tab; symbols use '@' too, so
        # only strip a comment introduced by whitespace + '@ '.
        insn = re.split(r"\s+@\s", m.group(2), maxsplit=1)[0]
        mw = MOVW_RE.search(insn)
        mt = MOVT_RE.search(insn)
        if mw:
            reg[mw.group(1)] = int(mw.group(2)) & 0xFFFF
            continue
        if mt:
            r = mt.group(1)
            val = (reg.get(r, 0) & 0xFFFF) | ((int(mt.group(2)) & 0xFFFF) << 16)
            sec, off = locate(sections, val)
            s = printable_cstring(data, off) if off is not None else None
            if s is not None:
                print(f"{addr:#x}: {r} = {val:#x} ({sec}) {s!r}")
            elif sec is not None and sec in (".rodata", ".data", ".bss"):
                print(f"{addr:#x}: {r} = {val:#x} ({sec})")
            reg.pop(r, None)
            continue
        if args.calls:
            bm = BL_RE.search(insn)
            if bm:
                target = int(bm.group(1), 16)
                print(f"{addr:#x}: call {target:#x} <{bm.group(2)}>")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
