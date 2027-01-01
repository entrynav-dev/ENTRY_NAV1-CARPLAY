#!/usr/bin/env python3
"""Watch for the FLIC root stage and SSH on the 26 car.

Runs a raw DLT listener in a background thread for FLIC_CAR26 kernel markers
and polls TCP 22 in the main thread. It exits 0 as soon as SSH 22 is reachable.
"""
from __future__ import annotations

import argparse
import select
import socket
import threading
import time
from pathlib import Path
from typing import List


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def dlt_watch(host: str, port: int, stop: threading.Event, markers: List[str]) -> None:
    patterns = [b"FLIC_CAR26", b"FLIC_STOCK_ROOT_STAGE", b"debug_mode_manager"]
    tail = b""
    while not stop.is_set():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2.0)
        try:
            sock.connect((host, port))
            sock.setblocking(False)
            log("DLT watcher connected")
            while not stop.is_set():
                readable, _, _ = select.select([sock], [], [], 0.5)
                if not readable:
                    continue
                try:
                    chunk = sock.recv(65536)
                except OSError:
                    break
                if not chunk:
                    break
                window = tail + chunk
                for pattern in patterns:
                    index = window.find(pattern)
                    if index >= 0:
                        start = max(0, index - 80)
                        end = min(len(window), index + 500)
                        text = window[start:end].decode("utf-8", "replace").replace("\x00", " ")
                        line = text.replace("\n", " ")
                        marker = pattern.decode("ascii")
                        if marker not in markers or marker == "debug_mode_manager":
                            if marker != "debug_mode_manager" or "FLIC_CAR26" in line:
                                log(f"DLT marker {marker}: {line[:520]}")
                        if marker not in markers:
                            markers.append(marker)
                tail = window[-(max(len(p) for p in patterns) - 1):]
        except OSError:
            pass
        finally:
            try:
                sock.close()
            except OSError:
                pass
        if not stop.is_set():
            time.sleep(0.5)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="203.0.113.10")
    parser.add_argument("--dlt-port", type=int, default=3490)
    parser.add_argument("--duration", type=float, default=1800.0)
    parser.add_argument("--interval", type=float, default=0.5)
    args = parser.parse_args()

    stop = threading.Event()
    markers: List[str] = []
    thread = threading.Thread(target=dlt_watch, args=(args.host, args.dlt_port, stop, markers), daemon=True)
    thread.start()
    deadline = time.monotonic() + args.duration
    log(f"watching SSH 22 on {args.host} and DLT markers for up to {args.duration:.0f}s")
    try:
        while time.monotonic() < deadline:
            probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            probe.settimeout(0.8)
            try:
                probe.connect((args.host, 22))
                log("SSH 22 is OPEN")
                Path("/tmp/car26_ssh_open").write_text(time.strftime("%Y-%m-%dT%H:%M:%S%z") + "\n")
                return 0
            except OSError:
                pass
            finally:
                probe.close()
            time.sleep(args.interval)
        log("watcher timeout")
        return 1
    finally:
        stop.set()
        thread.join(timeout=2.0)


if __name__ == "__main__":
    raise SystemExit(main())
