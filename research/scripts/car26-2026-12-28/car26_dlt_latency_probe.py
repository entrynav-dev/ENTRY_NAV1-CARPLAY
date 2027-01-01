#!/usr/bin/env python3
"""Measure live 0x1001 DLT injection delivery latency on the 26 car.

The client uses one TCP connection to dlt-daemon 3490, drains the initial
ring-buffer flush without per-frame parsing, then sends a single benign 0x1001
warmup and records when the LayerManager log acknowledgement first appears in
the raw DLT stream. No leak or overflow payload is ever sent.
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
from typing import BinaryIO, Optional, Tuple


def find_repo() -> Path:
    here = Path(__file__).resolve()
    candidates = []
    for parent in (here.parent, *here.parents):
        candidates.append(parent)
        candidates.append(parent / "re" / "carplay-origin")
    for candidate in candidates:
        if (candidate / "installer" / "dlt.py").is_file():
            return candidate
    raise SystemExit("repo with installer/dlt.py not found")


REPO = find_repo()
sys.path.insert(0, str(REPO / "installer"))
import dlt as dltmod  # noqa: E402


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def recv_available(sock: socket.socket) -> bytes:
    chunk = sock.recv(262144)
    return chunk


def drain_initial(sock: socket.socket, quiet: float, maximum: float) -> Tuple[int, bool, float]:
    """Drain until the stream has been quiet for ``quiet`` seconds."""
    start = time.monotonic()
    last_data = time.monotonic()
    total = 0
    quiet_reached = False
    while time.monotonic() - start < maximum:
        ready, _, _ = select.select([sock], [], [], 0.05)
        if ready:
            chunk = recv_available(sock)
            if not chunk:
                raise RuntimeError("DLT connection closed during initial drain")
            total += len(chunk)
            last_data = time.monotonic()
        elif total > 0 and time.monotonic() - last_data >= quiet:
            quiet_reached = True
            break
        elif total == 0 and time.monotonic() - start >= maximum:
            break
    return total, quiet_reached, time.monotonic() - start


def probe(
    host: str,
    port: int,
    token: str,
    timeout: float,
    drain_quiet: float,
    drain_max: float,
    post_ack_grace: float,
) -> Tuple[dict, bytes]:
    data = f"0 0 0 0 0 {token} ".encode("ascii")
    injection = dltmod.injection_frame(data)
    ack_prefix = b"Data Content :"
    ack_pattern = ack_prefix + data.strip()
    summary: dict = {
        "host": host,
        "port": port,
        "warmup_data": data.decode("ascii"),
        "warmup_data_len": len(data),
        "injection_bytes": len(injection),
        "ack_pattern": ack_pattern.decode("ascii", "replace"),
        "single_socket": True,
    }

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5.0)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
    except OSError:
        pass
    try:
        t_connect = time.monotonic_ns()
        sock.connect((host, port))
        summary["connected_utc"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        summary["connect_ms"] = round((time.monotonic_ns() - t_connect) / 1e6, 3)
        sock.settimeout(0.5)
        log(f"connected to {host}:{port}")

        drained, quiet_reached, drain_elapsed = drain_initial(sock, drain_quiet, drain_max)
        summary["drained_bytes"] = drained
        summary["drain_quiet_reached"] = quiet_reached
        summary["drain_elapsed_s"] = round(drain_elapsed, 3)
        summary["drained_before_send_utc"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        log(f"drained {drained} bytes in {drain_elapsed:.2f}s, quiet={quiet_reached}")

        raw = bytearray()
        t_send = time.monotonic_ns()
        summary["send_utc"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        sock.sendall(injection)
        log(f"sent 0x1001 warmup ({len(injection)} bytes, data={data!r})")

        ack_offset: Optional[int] = None
        t_ack: Optional[int] = None
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ready, _, _ = select.select([sock], [], [], 0.05)
            if not ready:
                continue
            chunk = recv_available(sock)
            if not chunk:
                summary["closed_before_ack"] = True
                break
            raw.extend(chunk)
            index = raw.find(ack_pattern)
            if index >= 0:
                ack_offset = index
                t_ack = time.monotonic_ns()
                break

        if t_ack is not None:
            summary["ack_found"] = True
            summary["ack_latency_ms"] = round((t_ack - t_send) / 1e6, 3)
            summary["ack_offset_in_post_send_stream"] = ack_offset
            summary["ack_utc"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            log(f"ACK seen after {summary['ack_latency_ms']} ms")
            grace_end = time.monotonic() + max(0.0, post_ack_grace)
            while time.monotonic() < grace_end:
                ready, _, _ = select.select([sock], [], [], 0.05)
                if ready:
                    chunk = recv_available(sock)
                    if not chunk:
                        break
                    raw.extend(chunk)
        else:
            summary["ack_found"] = False
            summary["ack_latency_ms"] = None
            prefix_index = raw.find(ack_prefix)
            summary["any_data_content_seen"] = prefix_index >= 0
            if prefix_index >= 0:
                summary["data_content_context"] = bytes(raw[max(0, prefix_index - 120):prefix_index + 260]).decode("utf-8", "replace")
            log(f"no ACK within {timeout:.1f}s (bytes after send={len(raw)})")
    finally:
        try:
            sock.close()
        except OSError:
            pass

    summary["raw_bytes_post_send"] = len(raw)
    return summary, bytes(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="203.0.113.10")
    parser.add_argument("--port", type=int, default=3490)
    parser.add_argument("--token", default="54321", help="unique decimal marker in the benign warmup")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--drain-quiet", type=float, default=0.6)
    parser.add_argument("--drain-max", type=float, default=20.0)
    parser.add_argument("--post-ack-grace", type=float, default=0.2)
    parser.add_argument("--out-dir", default="")
    args = parser.parse_args()

    out_dir = Path(args.out_dir) if args.out_dir else REPO.parent / "car26-2026-12-28-evidence"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    raw_path = out_dir / f"dlt-latency-{stamp}.raw.gz"
    summary_path = out_dir / f"dlt-latency-{stamp}.summary.json"

    summary, raw = probe(
        host=args.host,
        port=args.port,
        token=args.token,
        timeout=args.timeout,
        drain_quiet=args.drain_quiet,
        drain_max=args.drain_max,
        post_ack_grace=args.post_ack_grace,
    )
    with gzip.open(raw_path, "wb") as handle:
        handle.write(raw)
    summary["raw_file"] = str(raw_path)
    summary["summary_file"] = str(summary_path)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
