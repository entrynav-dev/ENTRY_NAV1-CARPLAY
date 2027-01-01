#!/usr/bin/env python3
"""Fast raw-DLT boot-race timing probe for the 26 car (warmup only).

After an optional OBD reset the probe waits for dlt-daemon 3490 to disappear
and reconnect, drains the new stream as raw bytes, and sends exactly one
benign 0x1001 warmup when the LayerManager startup marker is first seen in
the raw stream. It records raw byte offsets and monotonic timestamps for the
startup marker, HMI connect/commit and the warmup acknowledgement. It never
sends leak or overflow data.
"""
from __future__ import annotations

import argparse
import gzip
import json
import select
import socket
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def find_repo() -> Path:
    here = Path(__file__).resolve()
    candidates: List[Path] = []
    for parent in (here.parent, *here.parents):
        candidates.append(parent)
        candidates.append(parent / "re" / "carplay-origin")
    for candidate in candidates:
        if (candidate / "installer" / "dlt.py").is_file():
            return candidate
    raise SystemExit("repo with installer/dlt.py not found")


REPO = find_repo()
WS = REPO.parent
sys.path.insert(0, str(REPO / "installer"))
import core  # noqa: E402
import dlt as dltmod  # noqa: E402

DEFAULT_HOST = "203.0.113.10"
DEFAULT_PORT = 3490
DEFAULT_TRIGGER = b"Initialization complete success"


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def make_patterns(warmup_data: bytes) -> Dict[str, bytes]:
    return {
        "xserver_init_completed": b"XServer initialisation completed",
        "renderer_plugin_loaded": b"Loading Renderer plugin /usr/lib/layermanager/renderer/libTegra2Renderer.so",
        "startup_marker": b"Initialization complete success",
        "startup_mainloop": b"Startup complete. EnterMainloop",
        "hmi_connect": b"Connect from application HmiMain3D",
        "hmi_commit": b"CommitCommand() from HmiMain3D",
        "connection_notice": b"Connection: new client on fd:",
        "warmup_ack": b"Data Content :" + warmup_data.strip(),
    }


def open_monitor(host: str, port: int) -> Optional[socket.socket]:
    try:
        sock = socket.create_connection((host, port), timeout=1.0)
    except OSError:
        return None
    sock.setblocking(False)
    return sock


def wait_for_old_daemon_close(host: str, port: int, monitor: Optional[socket.socket], timeout: float) -> bool:
    """Wait until the pre-reset daemon disappears, using a held TCP connection."""
    deadline = time.monotonic() + timeout
    last_probe = 0.0
    while time.monotonic() < deadline:
        if monitor is not None:
            try:
                readable, _, _ = select.select([monitor], [], [], 0.05)
            except OSError:
                return True
            if readable:
                try:
                    data = monitor.recv(65536)
                except OSError:
                    return True
                if not data:
                    return True
        now = time.monotonic()
        if now - last_probe >= 0.5:
            last_probe = now
            probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            probe.settimeout(0.1)
            try:
                probe.connect((host, port))
            except OSError:
                return True
            finally:
                probe.close()
    return False


def connect_loop(host: str, port: int, timeout: float) -> Tuple[socket.socket, float, int]:
    """Connect as soon as the port accepts, with minimal delay."""
    start = time.monotonic()
    end = start + timeout
    attempts = 0
    last_error = ""
    while time.monotonic() < end:
        attempts += 1
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.2)
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
        except OSError:
            pass
        try:
            sock.connect((host, port))
            return sock, time.monotonic() - start, attempts
        except OSError as exc:
            last_error = str(exc)
            sock.close()
            time.sleep(0.002)
    raise RuntimeError(f"DLT {host}:{port} did not open within {timeout:.1f}s ({attempts} attempts, last={last_error})")


def reset_via_obd() -> dict:
    payload = core.Payload(REPO / "installer" / "payload")
    data_dir = WS / "re" / "car26-dlt-work"
    data_dir.mkdir(exist_ok=True)
    env = core.detect_environment(payload, data_dir)
    interfaces = core.scan_interfaces(env)
    return core.obdmod.reset_headunit(interfaces, timeout=1.5)


def scan_window(
    window: bytes,
    window_offset: int,
    patterns: Dict[str, bytes],
    events: Dict[str, dict],
    recv_ns: int,
) -> List[str]:
    """Record first occurrences of every pattern that fit in this window."""
    found: List[str] = []
    for name, pattern in patterns.items():
        if name in events:
            continue
        index = window.find(pattern)
        if index < 0:
            continue
        absolute = window_offset + index
        context_before = window[max(0, index - 100):index]
        context_after = window[index + len(pattern):index + len(pattern) + 180]
        events[name] = {
            "offset": absolute,
            "recv_ns": recv_ns,
            "utc": now_utc(),
            "context_before": context_before.decode("utf-8", "replace"),
            "context_after": context_after.decode("utf-8", "replace"),
        }
        found.append(name)
    return found


def run_probe(args: argparse.Namespace) -> dict:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = Path(args.out_dir) if args.out_dir else WS / "car26-2026-12-28-evidence"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / f"dlt-fast-race-{stamp}.raw"
    gz_path = out_dir / f"dlt-fast-race-{stamp}.raw.gz"
    summary_path = out_dir / f"dlt-fast-race-{stamp}.summary.json"

    warmup_data = f"0 0 0 0 0 {args.token} ".encode("ascii")
    patterns = make_patterns(warmup_data)
    if args.trigger_pattern:
        patterns["trigger"] = args.trigger_pattern
    else:
        patterns["trigger"] = DEFAULT_TRIGGER
    max_pattern = max(len(p) for p in patterns.values())

    summary: dict = {
        "host": args.host,
        "port": args.port,
        "reset_requested": bool(args.reset),
        "no_warmup": bool(args.no_warmup),
        "trigger_pattern": patterns["trigger"].decode("utf-8", "replace"),
        "warmup_data": warmup_data.decode("ascii"),
        "warmup_data_len": len(warmup_data),
        "single_socket": True,
        "events": {},
        "started_utc": now_utc(),
    }
    log(f"starting fast race probe; trigger={patterns['trigger']!r}, warmup={not args.no_warmup}")

    monitor: Optional[socket.socket] = None
    sock: Optional[socket.socket] = None
    raw_file = None
    events: Dict[str, dict] = summary["events"]
    t_connect = 0
    try:
        if args.reset:
            monitor = open_monitor(args.host, args.port)
            summary["monitor_connected"] = monitor is not None
            log("sending OBD reset (11 01)")
            try:
                reset_result = reset_via_obd()
            except Exception as exc:
                summary["reset_error"] = f"{type(exc).__name__}: {exc}"
                log(f"OBD reset failed: {summary['reset_error']}")
                raise
            summary["reset_result"] = reset_result
            summary["reset_utc"] = now_utc()
            log("OBD reset result: " + json.dumps(reset_result, ensure_ascii=False))

            t_close_start = time.monotonic()
            closed = wait_for_old_daemon_close(args.host, args.port, monitor, args.close_timeout)
            summary["old_port_closed"] = closed
            summary["close_observed_utc"] = now_utc()
            if not closed:
                raise RuntimeError(f"DLT 3490 did not close within {args.close_timeout:.1f}s after reset")
            log(f"old DLT port closed after {time.monotonic() - t_close_start:.2f}s; connecting loop")

        sock, connect_delay, attempts = connect_loop(args.host, args.port, args.connect_timeout)
        t_connect = time.monotonic_ns()
        summary["connect_utc"] = now_utc()
        summary["connect_attempts"] = attempts
        summary["connect_delay_after_close_s"] = round(connect_delay, 3)
        sock.settimeout(0.5)
        log(f"connected to {args.host}:{args.port} after {connect_delay:.3f}s and {attempts} attempts")
    except Exception:
        if monitor is not None:
            monitor.close()
        if sock is not None:
            sock.close()
        raise

    if monitor is not None:
        monitor.close()

    raw_file = raw_path.open("wb")
    total_bytes = 0
    tail = b""
    sent = False
    t_send_ns: Optional[int] = None
    trigger_detected = False
    hmi_commit_seen = False
    hmi_commit_seen_ns: Optional[int] = None
    ack_seen = False
    ack_seen_ns: Optional[int] = None
    stop_after_ack: Optional[float] = None
    trigger_deadline = time.monotonic() + args.trigger_timeout
    post_trigger_deadline: Optional[float] = None
    chunk_index = 0
    first_data_ns: Optional[int] = None
    try:
        while True:
            now = time.monotonic()
            if trigger_detected:
                assert post_trigger_deadline is not None
                if now >= post_trigger_deadline:
                    break
                if stop_after_ack is not None and now >= stop_after_ack:
                    break
            elif now >= trigger_deadline:
                log("trigger timeout before any warmup was sent")
                break
            wait = 0.05
            if trigger_detected and post_trigger_deadline is not None:
                wait = min(wait, max(0.0, post_trigger_deadline - now))
                if stop_after_ack is not None:
                    wait = min(wait, max(0.0, stop_after_ack - now))
            else:
                wait = min(wait, max(0.0, trigger_deadline - now))
            try:
                readable, _, _ = select.select([sock], [], [], max(0.0, wait))
            except OSError as exc:
                summary["read_error"] = f"{type(exc).__name__}: {exc}"
                break
            if not readable:
                continue
            try:
                chunk = sock.recv(args.chunk_size)
            except OSError as exc:
                summary["read_error"] = f"{type(exc).__name__}: {exc}"
                break
            if not chunk:
                summary["stream_closed"] = True
                log("DLT stream closed")
                break
            t_recv = time.monotonic_ns()
            if first_data_ns is None:
                first_data_ns = t_recv
                summary["first_data_after_connect_ms"] = round((t_recv - t_connect) / 1e6, 3)
            raw_file.write(chunk)
            chunk_index += 1

            window = tail + chunk
            window_offset = total_bytes - len(tail)
            newly = scan_window(window, window_offset, patterns, events, t_recv)
            if newly:
                for name in newly:
                    event = events[name]
                    event["recv_ms_after_connect"] = round((event["recv_ns"] - t_connect) / 1e6, 3)
                    log(f"event {name} at stream offset {event['offset']} (+{event['recv_ms_after_connect']} ms after connect)")
            total_bytes += len(chunk)
            tail = window[-(max_pattern - 1):] if max_pattern > 1 else b""

            if "trigger" in newly and not trigger_detected:
                trigger_detected = True
                post_trigger_deadline = time.monotonic() + args.post_trigger_duration
                if not args.no_warmup:
                    injection = dltmod.injection_frame(warmup_data)
                    t_send_ns = time.monotonic_ns()
                    sock.sendall(injection)
                    sent = True
                    events["warmup_send"] = {
                        "offset": total_bytes,
                        "recv_ns": t_send_ns,
                        "utc": now_utc(),
                        "recv_ms_after_connect": round((t_send_ns - t_connect) / 1e6, 3),
                        "bytes": len(injection),
                    }
                    log(f"sent benign 0x1001 warmup ({len(injection)} bytes) at +{events['warmup_send']['recv_ms_after_connect']} ms")

            if "hmi_commit" in newly and not hmi_commit_seen:
                hmi_commit_seen = True
                hmi_commit_seen_ns = events["hmi_commit"]["recv_ns"]

            if "warmup_ack" in newly and not ack_seen:
                ack_seen = True
                ack_seen_ns = events["warmup_ack"]["recv_ns"]
                if t_send_ns is not None:
                    summary["ack_latency_ms"] = round((ack_seen_ns - t_send_ns) / 1e6, 3)
                    log(f"warmup ACK seen: {summary['ack_latency_ms']} ms after send")
                stop_after_ack = time.monotonic() + args.post_ack_grace
            if sent and not ack_seen and t_send_ns is not None:
                if time.monotonic_ns() - t_send_ns > args.ack_timeout * 1e9:
                    summary["ack_timeout"] = True
                    log(f"no warmup ACK within {args.ack_timeout:.1f}s after send; ending")
                    break
    finally:
        if raw_file is not None:
            raw_file.close()
        if sock is not None:
            sock.close()

    # Compress the raw evidence stream.
    try:
        with raw_path.open("rb") as src, gzip.open(gz_path, "wb", compresslevel=6) as dst:
            while True:
                block = src.read(1 << 20)
                if not block:
                    break
                dst.write(block)
        raw_path.unlink()
    except OSError as exc:
        summary["gzip_error"] = f"{type(exc).__name__}: {exc}"

    summary["raw_file"] = str(gz_path) if gz_path.exists() else str(raw_path)
    summary["raw_bytes"] = total_bytes
    summary["chunks"] = chunk_index
    summary["trigger_seen"] = "trigger" in events
    summary["warmup_sent"] = sent
    summary["ack_seen"] = ack_seen
    summary["hmi_commit_seen"] = hmi_commit_seen

    trigger = events.get("trigger")
    send_event = events.get("warmup_send")
    ack = events.get("warmup_ack")
    commit = events.get("hmi_commit")
    if trigger and send_event:
        summary["trigger_to_send_ms"] = round((send_event["recv_ns"] - trigger["recv_ns"]) / 1e6, 3)
    if commit and send_event:
        summary["hmi_commit_before_send"] = commit["recv_ns"] < send_event["recv_ns"]
    if ack and send_event:
        summary["ack_before_hmi_commit_by_offset"] = bool(
            commit and ack["offset"] < commit["offset"]
        )
        summary["ack_before_hmi_commit_by_time"] = bool(
            commit and ack["recv_ns"] < commit["recv_ns"]
        )
        summary["hmi_commit_before_ack_by_offset"] = bool(commit and commit["offset"] < ack["offset"])
    if trigger and commit:
        summary["trigger_to_hmi_commit_ms"] = round((commit["recv_ns"] - trigger["recv_ns"]) / 1e6, 3)
    summary["event_order_by_offset"] = [
        {"name": name, "offset": event["offset"], "recv_ms_after_connect": event.get("recv_ms_after_connect")}
        for name, event in sorted(events.items(), key=lambda item: item[1]["offset"])
    ]
    summary["finished_utc"] = now_utc()
    summary["summary_file"] = str(summary_path)
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--reset", action="store_true", help="send OBD 11 01 and wait for the old DLT daemon to disappear")
    parser.add_argument("--no-warmup", action="store_true", help="observe only; never send an injection")
    parser.add_argument("--token", default="67890", help="unique decimal marker in the benign warmup")
    parser.add_argument("--trigger-pattern", default="", help="override the startup marker bytes (ASCII)")
    parser.add_argument("--trigger-timeout", type=float, default=60.0)
    parser.add_argument("--post-trigger-duration", type=float, default=10.0)
    parser.add_argument("--post-ack-grace", type=float, default=0.8)
    parser.add_argument("--ack-timeout", type=float, default=5.0)
    parser.add_argument("--chunk-size", type=int, default=4096)
    parser.add_argument("--close-timeout", type=float, default=120.0)
    parser.add_argument("--connect-timeout", type=float, default=180.0)
    parser.add_argument("--out-dir", default="")
    args = parser.parse_args()
    if args.trigger_pattern:
        args.trigger_pattern = args.trigger_pattern.encode("ascii")
    else:
        args.trigger_pattern = b""
    summary = run_probe(args)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
