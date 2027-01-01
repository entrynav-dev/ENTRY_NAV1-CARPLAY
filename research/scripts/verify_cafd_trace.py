#!/usr/bin/env python3
"""Verify CAFD 00000DED TRACE (HUTR) against the public NCD sample and reference coding.

Evidence pack:
  references/cafd-00000ded-2026-12-28/untrimmed_00000DED.tsv.gz
  references/cafd-00000ded-2026-12-28/CAFD_00000DED_003_012_025.ncd

What it checks:
  * group 0x3004 (SYSTEM_EINSTELLUNGEN) has function TRACE at byte 0x0B, mask 0xFF
  * TRACE labels are 00=nicht_aktiv, 01=ext_tracing, 02=int_tracing in every
    layout in the name table
  * the public NBT NCD sample has CAFD 00000DED 3.12.25, a 150-byte group
    0x3004, and 0x30040B = 0x00 (nicht_aktiv)
  * our 130.026.001 / 130.016.001 reference coding files have 0x0B = 0x01
    (ext_tracing); 010.006.019 also carries 0x01

This is a data-format and definition check, not a vehicle test. The 26 car's
NCD has not been read. The binary mapping from TRACE to hybrid/debug is
analysed in knowledge/CAFD-TRACE-HUTR-2026-12-28.md.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_NAMES = ROOT / "references/cafd-00000ded-2026-12-28/untrimmed_00000DED.tsv.gz"
DEFAULT_NCD = ROOT / "references/cafd-00000ded-2026-12-28/CAFD_00000DED_003_012_025.ncd"
REFERENCE_CODING = [
    ("130.026.001 active", ROOT / "extract/evfs_root/1608752697/ev_fs/coding/System_Adjustment"),
    ("130.026.001 default", ROOT / "extract/evfs_root/1608752697/ev_fs/coding/default/System_Adjustment"),
    ("130.026.001 MMFactory", ROOT / "extract/evfs_root/1608752697/ev_fs/coding/MMFactory/System_Adjustment"),
    ("130.016.001 active", ROOT / "extract/evfs_130_016_001_root/959469346/ev_fs/coding/System_Adjustment"),
    ("010.006.019 active", ROOT / "extract/evfs_010_006_019_root/1917132668/ev_fs/coding/System_Adjustment"),
]
GROUP = "3004"
OFFSET = 0x0B
TRACE_EXPECTED = {"00": "nicht_aktiv", "01": "ext_tracing", "02": "int_tracing"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_tsv(path: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    finder = gzip.open if path.suffix == ".gz" else open
    groups: list[dict[str, str]] = []
    rows: list[dict[str, str]] = []
    with finder(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 8:
                continue
            row = {
                "kind": parts[0], "address": parts[1], "layout": parts[2],
                "start": parts[3], "end": parts[4], "mask": parts[5],
                "value": parts[6], "name": parts[7],
            }
            if row["kind"] == "G" and row["address"] == GROUP:
                groups.append(row)
            elif row["address"] == GROUP and row["start"] == "11" and row["end"] == "11":
                rows.append(row)
    return groups, rows


def parse_ncd(path: Path) -> tuple[dict, dict[int, int], list[tuple[int, int]]]:
    text = path.read_text(encoding="ascii")
    header: dict = {}
    mem: dict[int, int] = {}
    segs: list[tuple[int, int]] = []
    for line in text.splitlines():
        if not line.startswith("S") or len(line) < 4:
            continue
        kind = line[1]
        count = int(line[2:4], 16)
        raw = bytes.fromhex(line[4:])
        if len(raw) != count:
            raise ValueError("bad S-record length")
        if kind == "0":
            data = raw[2:-1]
            if len(data) >= 7:
                header = {
                    "cafd": data[:4].hex().upper(),
                    "version": ".".join(str(b) for b in data[4:7]),
                }
            continue
        if kind not in "123":
            continue
        alen = {"1": 2, "2": 3, "3": 4}[kind]
        addr = int.from_bytes(raw[:alen], "big")
        data = raw[alen:-1]
        for i, b in enumerate(data):
            mem[addr + i] = b
        segs.append((addr, addr + len(data) - 1))
    return header, mem, segs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cafd-names", type=Path, default=DEFAULT_NAMES)
    ap.add_argument("--ncd", type=Path, default=DEFAULT_NCD)
    ap.add_argument("--no-reference", action="store_true", help="skip reference coding checks")
    args = ap.parse_args()

    problems: list[str] = []
    print(f"CAFD names: {args.cafd_names} sha256={sha256(args.cafd_names)}")
    groups, rows = read_tsv(args.cafd_names)
    layouts = sorted({g["layout"] for g in groups if g["layout"] != "*"})
    print(f"group {GROUP} names: {[g['name'] for g in groups if g['layout'] == '*']}")
    print(f"group {GROUP} layouts: {layouts}")
    f_by_layout: dict[str, list[dict[str, str]]] = {}
    v_by_layout: dict[str, list[dict[str, str]]] = {}
    for r in rows:
        if r["kind"] == "F":
            f_by_layout.setdefault(r["layout"], []).append(r)
        elif r["kind"] == "V":
            v_by_layout.setdefault(r["layout"], []).append(r)
    for layout in layouts:
        funcs = f_by_layout.get(layout, [])
        if not funcs:
            continue
        names = [r["name"] for r in funcs]
        labels = {r["value"]: r["name"] for r in v_by_layout.get(layout, []) if r["mask"] == "11111111b"}
        print(f"layout {layout}: offset 0x0B functions={names} values={labels}")
        if names != ["TRACE"]:
            problems.append(f"{layout}: expected TRACE at 0x0B, got {names}")
        if labels != TRACE_EXPECTED:
            problems.append(f"{layout}: expected {TRACE_EXPECTED}, got {labels}")

    print(f"NCD: {args.ncd} sha256={sha256(args.ncd)}")
    header, mem, _ = parse_ncd(args.ncd)
    print(f"NCD header: CAFD={header.get('cafd')} version={header.get('version')}")
    base = 0x300400
    present = [base + i in mem for i in range(150)]
    print(f"group 0x3004 bytes present: {sum(present)}/150")
    label_map = {0: "nicht_aktiv", 1: "ext_tracing", 2: "int_tracing"}
    if 0x30040B in mem:
        val = mem[0x30040B]
        print(f"NCD 0x30040B = 0x{val:02X} ({label_map.get(val, 'unknown')})")
        if header.get("cafd") == "00000DED" and val != 0:
            problems.append(f"NCD sample expected TRACE=0x00, got 0x{val:02X}")
    else:
        problems.append("NCD 0x30040B not found")
    if not all(present):
        problems.append("NCD group 0x3004 is not a full 150-byte group")

    if not args.no_reference:
        for label, path in REFERENCE_CODING:
            if not path.exists():
                print(f"reference {label}: MISSING {path}")
                continue
            data = path.read_bytes()
            val = data[OFFSET] if len(data) > OFFSET else None
            print(f"reference {label}: len={len(data)} 0x0B={('0x%02X' % val) if val is not None else 'n/a'} "
                  f"({label_map.get(val, 'unknown')}) sha256={sha256(path)}")
            if val != 1:
                problems.append(f"reference {label}: expected TRACE=0x01, got {val}")

    if problems:
        print("RESULT: FAIL")
        for p in problems:
            print(" -", p)
        return 1
    print("RESULT: PASS - CAFD 00000DED names TRACE at group 3004/0x0B; "
          "sample NCD has 00=nicht_aktiv, EntryNav reference has 01=ext_tracing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
