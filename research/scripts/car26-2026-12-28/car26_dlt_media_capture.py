#!/usr/bin/env python3
"""Capture raw DLT logs while the USB media attempt is repeated.

The capture is deliberately low-overhead: raw recv() into a .raw file plus a
rolling keyword scan that prints high-signal media/HMI lines live. The full
stream is gzipped at the end for offline frame-level analysis.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import select
import socket
import time
from pathlib import Path
from typing import Dict, List, Optional

KEYWORDS = [
    b"NotPlayable",
    b"not playable",
    b"No playable",
    b"no playable",
    b"playable files",
    b"p.mp4",
    b"trackURL",
    b"track URL",
    b"playTrack",
    b"SetCurrentTrack",
    b"vmostAuxInUSB",
    b"GST error",
    b"GST_STREAM_ERROR",
    b"gst_message",
    b"Missing plugin",
    b"decodebin",
    b"flxdec",
    b"flx_decode",
    b"unsupported",
    b"Unsupported",
    b"current playlist empty",
    b"MMStatus",
    b"error opening",
    b"Invalid",
    b"decode error",
    b"not be played",
]


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def clean_bytes(data: bytes, max_len: int = 360) -> str:
    text = data.decode("utf-8", "replace")
    text = text.replace("\x00", " ").replace("\r", " ").replace("\n", "\\n")
    text = re.sub(r"[^\x20-\x7e]", ".", text)
    return text[:max_len]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="203.0.113.10")
    parser.add_argument("--port", type=int, default=3490)
    parser.add_argument("--duration", type=float, default=180.0)
    parser.add_argument("--chunk-size", type=int, default=8192)
    parser.add_argument("--out-dir", default="")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else Path("$WORKSPACE/re/car26-2026-12-28-evidence")
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    raw_path = out_dir / f"dlt-media-capture-{stamp}.raw"
    gz_path = out_dir / f"dlt-media-capture-{stamp}.raw.gz"
    summary_path = out_dir / f"dlt-media-capture-{stamp}.summary.json"

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5.0)
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
    except OSError:
        pass
    t0 = time.monotonic()
    sock.connect((args.host, args.port))
    sock.setblocking(False)
    log(f"media capture connected to {args.host}:{args.port} for {args.duration:.0f}s")

    patterns = [re.compile(re.escape(k), re.IGNORECASE) for k in KEYWORDS]
    counts: Dict[str, int] = {k.decode("ascii", "replace"): 0 for k in KEYWORDS}
    max_pattern = max(len(k) for k in KEYWORDS)
    tail = b""
    total = 0
    deadline = t0 + args.duration
    printed = 0
    try:
        with raw_path.open("wb") as raw_file:
            while time.monotonic() < deadline:
                readable, _, _ = select.select([sock], [], [], 0.2)
                if not readable:
                    continue
                try:
                    chunk = sock.recv(args.chunk_size)
                except BlockingIOError:
                    continue
                except OSError as exc:
                    log(f"recv error: {type(exc).__name__}: {exc}")
                    break
                if not chunk:
                    log("DLT stream closed")
                    break
                raw_file.write(chunk)
                total += len(chunk)
                window = tail + chunk
                for keyword, regex in zip(KEYWORDS, patterns):
                    for match in regex.finditer(window):
                        counts[keyword.decode("ascii", "replace")] += 1
                        if printed < 160 and counts[keyword.decode("ascii", "replace")] <= 12:
                            start = max(0, match.start() - 100)
                            end = min(len(window), match.end() + 260)
                            elapsed = time.monotonic() - t0
                            log(f"+{elapsed:6.2f}s [{keyword.decode('ascii', 'replace')}] {clean_bytes(window[start:end])}")
                            printed += 1
                tail = window[-(max_pattern - 1):]
    finally:
        try:
            sock.close()
        except OSError:
            pass
        try:
            with raw_path.open("rb") as src, gzip.open(gz_path, "wb", compresslevel=6) as dst:
                while True:
                    block = src.read(1 << 20)
                    if not block:
                        break
                    dst.write(block)
            raw_path.unlink()
        except OSError as exc:
            log(f"gzip error: {exc}")

    elapsed = time.monotonic() - t0
    summary = {
        "host": args.host,
        "port": args.port,
        "duration_s": round(elapsed, 3),
        "bytes": total,
        "raw_gz": str(gz_path),
        "keyword_counts": counts,
    }
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    log(f"capture saved {gz_path} ({total} bytes, {elapsed:.1f}s)")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
