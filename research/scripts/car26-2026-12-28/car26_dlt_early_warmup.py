#!/usr/bin/env python3
"""Pre-marker warmup-only DLT test on the 26 car.

Sends exactly one benign 0x1001 warmup when the LayerManager log line
"XServer initialisation completed" is observed (about 21 ms before the
startup marker in the measured boot capture).  It never sends a leak or
overflow payload.  The run is recorded as JSONL with receive timestamps so
the warmup ACK can be ordered against HMI connect/commit log lines.
"""
from __future__ import annotations

import argparse
import json
import socket
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
sys.path.insert(0, str(REPO / "installer"))
import core  # noqa: E402
import dlt as dltmod  # noqa: E402

DEFAULT_HOST = "203.0.113.10"
TRIGGER = b"XServer initialisation completed"
MARKER = b"Initialization complete success"
ACK = b"Data Content :0 0 0 0 0 12345"
HMI_CONNECT = b"Connect from application HmiMain3D"
HMI_COMMIT = b"CommitCommand() from HmiMain3D"

INTERESTING_LMSA = (
    b"Loading Renderer plugin",
    b"XServer initialisation completed",
    b"GLESGraphicsystem     | Initialisation successfull",
    MARKER,
    b"Enter render loop",
    b"Startup complete. EnterMainloop",
    HMI_CONNECT,
    b"SurfaceCreateCommand",
    b"SurfaceSetNativeContentCommand",
    HMI_COMMIT,
    ACK,
    b"Disconnect from application",
)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--post-duration", type=float, default=12.0)
    ap.add_argument("--reset", action="store_true", help="send OBD 11 01 before waiting")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = Path(args.out) if args.out else WS / "re" / "car26-2026-12-28-evidence" / f"dlt-early-warmup-{stamp}.jsonl"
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
        log("Waiting for DLT 3490 to close before connecting")
        if not dltmod.wait_for_tcp_closed(args.host, dltmod.DLT_PORT, timeout=12.0):
            log("WARN: DLT 3490 did not close within 12 s; not connecting to a stale process")
            return 2

    log(f"Connecting to DLT 3490 on {args.host}")
    t_connect = time.monotonic()
    session = dltmod.open_dlt_session(args.host, timeout=120.0, log=log)
    connected_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    log(f"DLT 3490 connected after {time.monotonic() - t_connect:.2f} s")
    t0 = time.monotonic()

    events: List[Dict[str, Any]] = []
    key: Dict[str, Optional[Dict[str, Any]]] = {
        "trigger": None,
        "send": None,
        "marker": None,
        "ack": None,
        "hmi_connect": None,
        "hmi_commit": None,
    }
    marker_t: Optional[float] = None
    send_index: Optional[int] = None
    end_time = t0 + 40.0
    injection = dltmod.injection_frame(dltmod.RACE_WARMUP_DATA)

    with session:
        while time.monotonic() < end_time:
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
                rec: Dict[str, Any] = {
                    "t": round(ts, 4),
                    "msin": frame.msin,
                    "apid": apid,
                    "ctid": ctid,
                    "payload_hex": frame.payload.hex(),
                    "text": text,
                }
                events.append(rec)
                interesting = False
                if frame.apid == b"LMSA":
                    if any(marker in frame.payload for marker in INTERESTING_LMSA):
                        interesting = True
                if frame.payload.startswith(b"\x02") and any(
                    marker in frame.payload for marker in (ACK, MARKER, HMI_CONNECT, HMI_COMMIT)
                ):
                    interesting = True
                if interesting:
                    log(f"+{ts:7.3f}s {apid}/{ctid} msin=0x{frame.msin:02x} {text[:240]!r}")

                if key["trigger"] is None and frame.apid == b"LMSA" and TRIGGER in frame.payload:
                    key["trigger"] = rec
                    log(f"TRIGGER seen at +{ts:.4f}s: {text.strip()[:180]!r}")
                    try:
                        session._send(session._control, injection)
                    except Exception as exc:
                        log(f"EARLY_WARMUP_SEND_FAILED: {type(exc).__name__}: {exc}")
                        break
                    send_ts = time.monotonic() - t0
                    send_index = len(events)
                    key["send"] = {"t": round(send_ts, 4), "bytes": injection.hex(), "index": send_index}
                    log(f"EARLY_WARMUP_SENT at +{send_ts:.4f}s ({len(injection)} bytes, no leak/overflow)")
                if marker_t is None and MARKER in frame.payload:
                    marker_t = ts
                    key["marker"] = rec
                    end_time = t0 + ts + args.post_duration
                    log(f"STARTUP_MARKER at +{ts:.4f}s; capture will end at +{args.post_duration:.1f}s after marker")
                if key["ack"] is None and ACK in frame.payload:
                    key["ack"] = rec
                    log(f"WARMUP_ACK at +{ts:.4f}s")
                if key["hmi_connect"] is None and HMI_CONNECT in frame.payload:
                    key["hmi_connect"] = rec
                    log(f"HMI_CONNECT at +{ts:.4f}s")
                if key["hmi_commit"] is None and HMI_COMMIT in frame.payload:
                    key["hmi_commit"] = rec
                    log(f"HMI_COMMIT at +{ts:.4f}s")
            if marker_t is not None and time.monotonic() >= end_time:
                break

    dur = time.monotonic() - t0
    with out.open("w", encoding="utf-8") as fh:
        for rec in events:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    marker = key["marker"]["t"] if key["marker"] else None

    def delta(k: str) -> Optional[float]:
        if marker is None or key[k] is None:
            return None
        return round(key[k]["t"] - marker, 4)

    def index(k: str) -> Optional[int]:
        if key[k] is None:
            return None
        return events.index(key[k])

    summary = {
        "host": args.host,
        "connected_at": connected_at,
        "duration_s": round(dur, 3),
        "trigger": TRIGGER.decode(),
        "payload": dltmod.RACE_WARMUP_DATA.decode("ascii"),
        "marker_seen": key["marker"] is not None,
        "warmup_sent": key["send"] is not None,
        "warmup_ack_seen": key["ack"] is not None,
        "frames": len(events),
        "deltas_to_marker_s": {
            "trigger": delta("trigger"),
            "send": delta("send"),
            "ack": delta("ack"),
            "hmi_connect": delta("hmi_connect"),
            "hmi_commit": delta("hmi_commit"),
        },
        "frame_indices": {
            "trigger": index("trigger"),
            "send": send_index,
            "marker": index("marker"),
            "ack": index("ack"),
            "hmi_connect": index("hmi_connect"),
            "hmi_commit": index("hmi_commit"),
        },
        "ack_before_hmi_connect_by_frame_index": (
            key["ack"] is not None
            and key["hmi_connect"] is not None
            and events.index(key["ack"]) < events.index(key["hmi_connect"])
        ),
        "ack_before_hmi_commit_by_frame_index": (
            key["ack"] is not None
            and key["hmi_commit"] is not None
            and events.index(key["ack"]) < events.index(key["hmi_commit"])
        ),
        "jsonl": str(out),
    }
    sum_path = out.with_suffix(".summary.json")
    sum_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log("SUMMARY " + json.dumps(summary, ensure_ascii=False))
    log(f"Saved {out} and {sum_path}")

    # Post-run state: warmup-only, so 3490 should still be reachable and 22 closed.
    time.sleep(1.0)
    for port in (dltmod.DLT_PORT, 22):
        s = socket.socket()
        s.settimeout(2.0)
        try:
            s.connect((args.host, port))
            state = "OPEN"
        except Exception as exc:
            state = type(exc).__name__
        finally:
            s.close()
        log(f"post-run tcp {port}: {state}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
