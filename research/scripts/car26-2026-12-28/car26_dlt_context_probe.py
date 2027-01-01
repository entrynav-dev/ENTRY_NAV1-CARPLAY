#!/usr/bin/env python3
"""Send one DLT injection to a chosen APID/CTID context and print matching logs.

Used for the 26-car SYS/CMD shell-callback probe.  The injection service ID,
target APID/CTID, payload and observation window are configurable.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
sys.path.insert(0, str(REPO / "installer"))
import dlt as dltmod  # noqa: E402

DEFAULT_HOST = "203.0.113.10"
INTEREST = re.compile(
    r"shell|inject|disabled|abnormal|unknown command|executed|data content|diagnostic|"
    r"kernel panic|segfault|SIGSEGV|assert",
    re.I,
)


def id4(text: str) -> bytes:
    raw = text.encode("ascii")
    if len(raw) > 4:
        raise SystemExit("APID/CTID must be at most 4 ASCII characters")
    return raw.ljust(4, b"\x00")


def frame_for(service_id: int, data: bytes, apid: bytes, ctid: bytes) -> bytes:
    payload = struct.pack("<II", service_id, len(data)) + data
    return dltmod._frame(payload, apid=apid, ctid=ctid, msin=0x16)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--apid", default="SYS")
    ap.add_argument("--ctid", default="CMD")
    ap.add_argument("--service", type=lambda s: int(s, 0), default=0x1001)
    ap.add_argument("--data", default="echo DLT_SHELL_PROBE")
    ap.add_argument("--nul", action="store_true", help="append a NUL byte to the data")
    ap.add_argument("--wait", type=float, default=4.0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    data = args.data.encode("ascii") + (b"\x00" if args.nul else b"")
    apid = id4(args.apid)
    ctid = id4(args.ctid)
    injection = frame_for(args.service, data, apid, ctid)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = Path(args.out) if args.out else WS / "re" / "car26-2026-12-28-evidence" / f"dlt-context-probe-{stamp}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)

    print(f"[{time.strftime('%H:%M:%S')}] connecting to {args.host}:3490", flush=True)
    session = dltmod.open_dlt_session(args.host, timeout=15.0)
    t0 = time.monotonic()
    events = []
    print(
        f"[{time.strftime('%H:%M:%S')}] sending service=0x{args.service:x} "
        f"apid={apid!r} ctid={ctid!r} data={data!r}",
        flush=True,
    )
    with session:
        session._send(session._control, injection)
        end = time.monotonic() + args.wait
        while time.monotonic() < end:
            try:
                frames = session._read_once(0.2)
            except Exception as exc:
                print(f"read error: {type(exc).__name__}: {exc}", flush=True)
                break
            for frame in frames:
                ts = time.monotonic() - t0
                apid_s = frame.apid.decode("ascii", "replace").rstrip("\x00")
                ctid_s = frame.ctid.decode("ascii", "replace").rstrip("\x00")
                text = frame.payload.decode("utf-8", "replace").replace("\x00", "")
                rec = {
                    "t": round(ts, 4),
                    "msin": frame.msin,
                    "apid": apid_s,
                    "ctid": ctid_s,
                    "payload_hex": frame.payload.hex(),
                    "text": text,
                }
                events.append(rec)
                if INTEREST.search(text) or (apid_s == args.apid.rstrip("\x00") and ctid_s == args.ctid.rstrip("\x00")):
                    print(f"+{ts:6.3f}s {apid_s}/{ctid_s} msin=0x{frame.msin:02x} {text[:300]!r}", flush=True)

    with out.open("w", encoding="utf-8") as fh:
        for rec in events:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    hits = [e for e in events if INTEREST.search(e["text"])]
    print(f"[{time.strftime('%H:%M:%S')}] captured {len(events)} frames, {len(hits)} interesting; saved {out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
