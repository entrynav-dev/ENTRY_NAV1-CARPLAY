#!/usr/bin/env python3
"""Extract the decisive media/HMI event lines from a car26 raw DLT capture.

The media capture tool records raw TCP bytes from dlt-daemon on port 3490.
This script walks the DLT frames in that stream and prints only lines that
show the USB player's control flow, the GStreamer failure, cover-art work and
the FLIC/root-stage markers. It is a deterministic offline view of the raw
capture for the report and private evidence archive.

Usage:
    python3 tools/car26_media_capture_events.py \
        --raw re/car26-2026-12-28-evidence/dlt-media-capture-*.raw.gz \
        --out re/car26-2026-12-28-evidence/dlt-media-capture-events.txt
"""
from __future__ import annotations

import argparse
import gzip
import struct
from pathlib import Path
from typing import Iterable

KEY_TERMS = (
    "playTrack",
    "onPadAdded",
    "new pad",
    "video pad",
    "setSourceFile",
    "createPipeline",
    "buildCurrentPlayingDirectoryPath",
    "PC_SetCurrentTrack",
    "PC_Play",
    "GST error",
    "GST_STREAM_ERROR",
    "not-linked",
    "Could not decode",
    "MMStatusError",
    "ExtractAlbumCover",
    "CreateNewUser",
    "FLIC_CAR26",
    "flic_stock",
)


def read_capture(path: Path) -> bytes:
    if path.suffix == ".gz":
        with gzip.open(path, "rb") as handle:
            return handle.read()
    return path.read_bytes()


def iter_payloads(data: bytes) -> Iterable[tuple[int, bytes]]:
    """Yield (stream offset, payload) for each framed DLT message.

    The heuristic matches the raw stream layout used by the other car26
    capture tools: DLT storage headers precede standard headers; optional
    WEID/WSID/WTMS fields are skipped according to HTYP.
    """
    pos = 0
    size = len(data)
    while pos + 4 <= size:
        off = 4 if data[pos:pos + 4] == b"DLS\x01" else 0
        if pos + off + 4 > size:
            break
        htyp = data[pos + off]
        length = struct.unpack(">H", data[pos + off + 2:pos + off + 4])[0]
        if length < 4 or not (htyp & 1):
            pos += 1
            continue
        total = off + length
        if pos + total > size:
            break
        raw = data[pos + off:pos + total]
        extra = 4 + (4 if htyp & 4 else 0) + (4 if htyp & 8 else 0) + (4 if htyp & 0x10 else 0)
        if extra + 10 <= len(raw):
            # Standard header (4) + extended header (10) before the payload.
            yield pos, raw[extra + 10:]
        pos += total


def clean(text: str, limit: int = 700) -> str:
    return " ".join(text.replace("\x00", " ").split())[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True, help="raw or raw.gz DLT capture")
    parser.add_argument("--out", required=True, help="output event text file")
    args = parser.parse_args()

    data = read_capture(Path(args.raw))
    rows: list[tuple[int, str]] = []
    counts = {term: 0 for term in KEY_TERMS}
    armed_evidence: list[str] = []
    normal_path_evidence: list[str] = []
    for offset, payload in iter_payloads(data):
        text = payload.decode("utf-8", "replace")
        compact = clean(text)
        matched = [term for term in KEY_TERMS if term.encode() in payload]
        for term in matched:
            counts[term] += 1
        if "Build Current playing directory path from" in compact:
            if "f=$(find" in compact or "dd if=" in compact:
                armed_evidence.append(compact)
            elif "/media/" in compact:
                normal_path_evidence.append(compact)
        if matched:
            rows.append((offset, compact))

    # The same line can appear in overlapping frames; de-duplicate by text and
    # keep the first occurrence so the output stays readable.
    seen: set[tuple[str, str]] = set()
    unique: list[tuple[int, str]] = []
    for offset, compact in rows:
        signature = (compact[:120], compact[-120:])
        if signature in seen:
            continue
        seen.add(signature)
        unique.append((offset, compact))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"raw_capture: {Path(args.raw).name}",
        f"raw_bytes: {len(data)}",
        f"frames_scanned: {sum(1 for _ in iter_payloads(data))}",
        "keyword_counts:",
    ]
    lines.extend(f"  {term}: {count} (frames containing term)" for term, count in counts.items())
    lines.append(f"normal_media_path_logs: {len(normal_path_evidence)}")
    lines.append(f"armed_command_literal_logs: {len(armed_evidence)}")
    lines.append("")
    lines.append("=== decisive frames (stream offset | text) ===")
    for offset, compact in unique:
        lines.append(f"{offset:10d} | {compact}")
    if armed_evidence:
        lines.append("")
        lines.append("=== ARMED COMMAND LITERAL OBSERVED ===")
        lines.extend(armed_evidence)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(unique)} unique decisive frames)")
    print(f"normal_media_path_logs={len(normal_path_evidence)} armed_command_literal_logs={len(armed_evidence)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
