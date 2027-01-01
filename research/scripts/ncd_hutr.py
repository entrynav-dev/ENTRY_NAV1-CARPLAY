#!/usr/bin/env python3
"""Set HUTR to Hybrid in an E-Sys .ncd for HU_ENTRYNAV (CAFD 00000DED).

Edits only the Motorola S-record byte at address 0x30040B (coding group 4,
System_Adjustment, offset 0x0B), changes 00 -> 01, and fixes that record's
checksum. The rest of the file, including the NCD signature group, is left
untouched. Re-open and save the result in E-Sys FDL Editor so E-Sys re-signs it.
Tested only against synthetic S-record files; use a copy of a real NCD.
"""
from __future__ import annotations

import argparse
from pathlib import Path

TARGET_ADDRESS = 0x30040B
EXPECTED_CAFD = "00000DED"


class NcdError(Exception):
    pass


def _srec_checksum(body: bytes, count: int) -> int:
    return (~(count + sum(body))) & 0xFF


def _parse_record(line: str) -> dict:
    text = line.rstrip("\r\n")
    if len(text) < 4 or text[0] != "S" or text[1] not in "0123456789":
        raise NcdError("not an S-record")
    try:
        count = int(text[2:4], 16)
        raw = bytes.fromhex(text[4:])
    except ValueError as exc:
        raise NcdError("invalid S-record hex") from exc
    if len(raw) != count:
        raise NcdError("S-record length does not match its count")
    typ = text[1]
    if typ not in "0123":
        return {"type": typ, "raw": raw}
    if typ == "0":
        if len(raw) < 9:
            raise NcdError("S0 header is too short")
        return {"type": typ, "raw": raw, "address_size": 2}
    address_size = {"1": 2, "2": 3, "3": 4}[typ]
    if len(raw) < address_size + 1:
        raise NcdError("S-record is too short")
    body = raw[:-1]
    stored = raw[-1]
    expected = _srec_checksum(body, count)
    if stored != expected:
        raise NcdError(f"bad S-record checksum (stored {stored:02X}, expected {expected:02X})")
    address = int.from_bytes(raw[:address_size], "big")
    return {
        "type": typ,
        "raw": raw,
        "address_size": address_size,
        "address": address,
        "data": raw[address_size:-1],
    }


def _encode_record(record_type: str, address: int, address_size: int, data: bytes) -> str:
    address_bytes = address.to_bytes(address_size, "big")
    body = address_bytes + data
    count = len(body) + 1
    checksum = _srec_checksum(body, count)
    return f"S{record_type}{count:02X}{body.hex().upper()}{checksum:02X}"


def change_hutr(source: Path, destination: Path) -> None:
    original = source.read_bytes()
    try:
        text = original.decode("ascii")
    except UnicodeDecodeError as exc:
        raise NcdError("the .ncd file is not plain ASCII S-record text") from exc

    lines = text.splitlines(keepends=True)
    cafd: str | None = None
    hit_line: int | None = None
    hit_data: bytearray | None = None
    hit_record: dict | None = None

    for index, line in enumerate(lines):
        if not line.strip():
            continue
        if not line.startswith("S"):
            raise NcdError(f"line {index + 1} is not an S-record")
        record = _parse_record(line)
        if record["type"] not in "0123":
            continue
        if record["type"] == "0":
            header = record["raw"][2:-1]
            if len(header) >= 7:
                cafd = header[:4].hex().upper()
            continue
        address = record["address"]
        data = record["data"]
        if address <= TARGET_ADDRESS < address + len(data):
            hit_line = index
            hit_record = record
            hit_data = bytearray(data)
            break

    if cafd != EXPECTED_CAFD:
        raise NcdError(f"unexpected CAFD id {cafd!r}; expected {EXPECTED_CAFD}")
    if hit_line is None or hit_record is None or hit_data is None:
        raise NcdError("target address 0x30040B was not found in the .ncd file")

    offset = TARGET_ADDRESS - hit_record["address"]
    current = hit_data[offset]
    if current == 0x01:
        raise NcdError("HUTR is already 01; nothing to do")
    if current != 0x00:
        raise NcdError(f"HUTR is {current:02X}; expected 00 or 01")

    hit_data[offset] = 0x01
    newline = lines[hit_line][len(lines[hit_line].rstrip("\r\n")):]
    new_record = _encode_record(
        hit_record["type"], hit_record["address"], hit_record["address_size"], bytes(hit_data)
    )
    lines[hit_line] = new_record + newline
    new_text = "".join(lines)

    # Re-parse the generated record before writing anything.
    _parse_record(new_record)
    if source.resolve() == destination.resolve():
        raise NcdError("output path must differ from the input file")
    destination.write_bytes(new_text.encode("ascii"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="original E-Sys .ncd file")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="output file (default: <input>.hutr.ncd)",
    )
    args = parser.parse_args()
    output = args.output or args.input.with_name(args.input.stem + ".hutr.ncd")
    try:
        change_hutr(args.input, output)
    except (OSError, NcdError) as exc:
        parser.exit(1, f"error: {exc}\n")
    print(f"wrote {output} with HUTR=0x01 at 0x30040B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
