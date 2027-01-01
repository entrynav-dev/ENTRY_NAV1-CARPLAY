#!/usr/bin/env python3
"""Reset the 26 car head unit and capture the raw DLT 3490 boot stream.

Read-only: connects both DLT sockets, records every received frame with a
monotonic timestamp, and never sends an injection or control frame.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
sys.path.insert(0, str(REPO / "installer"))
import core  # noqa: E402
import dlt as dltmod  # noqa: E402

HOST = "203.0.113.10"
OUT = WS / "re" / "car26-2026-12-28-evidence" / "dlt-boot-observe-1818.jsonl"


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--duration", type=float, default=45.0)
    ap.add_argument("--reset", action="store_true", help="send OBD 11 01 before waiting")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = core.Payload(REPO / "installer" / "payload")
    data_dir = WS / "re" / "car26-dlt-work"
    data_dir.mkdir(exist_ok=True)
    env = core.detect_environment(payload, data_dir)

    if args.reset:
        try:
            interfaces = core.scan_interfaces(env)
            result = core.obdmod.reset_headunit(interfaces, timeout=1.5)
            log("OBD reset: " + json.dumps(result, ensure_ascii=False))
        except Exception as exc:
            log(f"OBD reset failed: {type(exc).__name__}: {exc}")
            return 1
        log("Waiting for DLT 3490 to be closed before connecting")
        if not dltmod.wait_for_tcp_closed(args.host, dltmod.DLT_PORT, timeout=12.0):
            log("WARN: DLT 3490 did not close within 12 s; not connecting to a stale process")
            return 2

    log(f"Connecting to DLT 3490 on {args.host}")
    t_connect = time.monotonic()
    session = dltmod.open_dlt_session(args.host, timeout=120.0, log=log)
    connected_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    log(f"DLT 3490 connected after {time.monotonic() - t_connect:.2f} s")
    t0 = time.monotonic()
    events = []
    counts: dict[str, int] = {}
    markers = []
    with session:
        deadline = t0 + args.duration
        while time.monotonic() < deadline:
            try:
                frames = session._read_once(0.2)
            except Exception as exc:
                log(f"read error: {type(exc).__name__}: {exc}")
                break
            for frame in frames:
                ts = time.monotonic() - t0
                apid = frame.apid.decode("ascii", "replace").rstrip("\x00")
                ctid = frame.ctid.decode("ascii", "replace").rstrip("\x00")
                text = frame.payload.decode("utf-8", "replace").replace("\x00", "")
                rec = {
                    "t": round(ts, 3),
                    "msin": frame.msin,
                    "apid": apid,
                    "ctid": ctid,
                    "payload_hex": frame.payload.hex(),
                    "text": text,
                }
                events.append(rec)
                counts[apid] = counts.get(apid, 0) + 1
                interesting = (
                    apid in ("LMSA", "HMI ", "HMI", "X11W", "X11 ", "SCRN", "SYSM", "msr", "MSR")
                    or "Initialization complete success" in text
                    or "Data Content" in text
                    or "diagnostic trap" in text.lower()
                    or "LMSA" in text
                    or "LayerManager" in text
                )
                if interesting:
                    markers.append(rec)
                    log(f"+{ts:7.3f}s {apid}/{ctid} msin=0x{frame.msin:02x} {text[:220]!r}")
            if time.monotonic() >= deadline:
                break
    dur = time.monotonic() - t0
    with out.open("w", encoding="utf-8") as fh:
        for rec in events:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    summary = {
        "host": args.host,
        "connected_at": connected_at,
        "capture_started_at": connected_at,
        "capture_finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "duration_s": round(dur, 3),
        "total_frames": len(events),
        "apid_counts": dict(sorted(counts.items(), key=lambda kv: -kv[1])),
        "marker_count": len(markers),
        "first_markers": markers[:40],
        "jsonl": str(out),
    }
    sum_path = out.with_suffix(".summary.json")
    sum_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"Captured {len(events)} frames in {dur:.1f}s: {dict(sorted(counts.items(), key=lambda kv: -kv[1])[:12])}")
    log(f"Saved {out} and {sum_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
