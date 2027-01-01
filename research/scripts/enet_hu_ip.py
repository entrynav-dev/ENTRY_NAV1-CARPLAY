#!/usr/bin/env python3
"""Read the EntryNav1 head unit's current IPv4 address over HSFZ/UDS and probe SSH.

Sends only UDS service 0x22 (ReadDataByIdentifier) for DID 0x172A to the
head unit (diagnostic address 0x63).  This is read-only.  The DID returns
12 bytes: IPv4 address, subnet mask and default gateway in network byte
order (PSdZData MUXIPv4 metadata).  The first four bytes are the address to
use for SSH after the EVFS debug-mode patch; the address can change per boot.

Usage:
    python3 scripts/enet_hu_ip.py --gateway 203.0.113.108 --local 203.0.113.253

The laptop interface must be on the vehicle ENET segment (169.254.x.x/16).
The gateway is the HSFZ endpoint (TCP 6801); the HU itself is 0x63.
"""
from __future__ import annotations

import argparse
import socket
import struct
import sys
import time
from ipaddress import IPv4Address

TESTER = 0xF4
HSFZ_PORT = 6801
DID_IP = "22172A"


def _recvn(sock: socket.socket, count: int, end: float) -> bytes:
    data = b""
    while len(data) < count:
        sock.settimeout(max(0.05, end - time.time()))
        chunk = sock.recv(count - len(data))
        if not chunk:
            raise ConnectionError("connection closed")
        data += chunk
    return data


def request(gateway: str, local: str | None, ecu: int, uds: bytes, timeout: float = 3.0) -> bytes:
    """One HSFZ/UDS request; returns the UDS response payload (SID included)."""
    source = (local, 0) if local else None
    with socket.create_connection((gateway, HSFZ_PORT), timeout=2.0, source_address=source) as sock:
        sock.sendall(struct.pack(">IHBB", len(uds) + 2, 0x0001, TESTER, ecu) + uds)
        end = time.time() + timeout
        while time.time() < end:
            length, control = struct.unpack(">IH", _recvn(sock, 6, end))
            if length > 8192:
                raise ValueError("oversized HSFZ frame")
            payload = _recvn(sock, length, end)
            if control == 0x0012:  # alive check
                sock.sendall(struct.pack(">IHBB", 2, 0x0013, 0, TESTER))
                continue
            if control == 0x0001 and len(payload) >= 3 and payload[0] == ecu and payload[1] == TESTER:
                return payload[2:]
    raise TimeoutError("no UDS response")


def parse_ip_ident(response: bytes) -> tuple[str, str, str, bytes]:
    """Parse 62 17 2A + 12 bytes into (ip, mask, gateway, trailing)."""
    if not response:
        raise ValueError("empty response")
    if response[0] == 0x7F:
        sid = response[1] if len(response) > 1 else 0
        nrc = response[2] if len(response) > 2 else 0
        raise ValueError(f"negative response: 7F {sid:02X} {nrc:02X}")
    if len(response) < 15 or response[0:3] != b"\x62\x17\x2a":
        raise ValueError("unexpected response: " + response.hex(" ").upper())
    data = response[3:]
    values = []
    for offset in (0, 4, 8):
        values.append(str(IPv4Address(bytes(data[offset:offset + 4]))))
    return values[0], values[1], values[2], data[12:]


def probe(host: str, port: int, timeout: float = 1.0) -> tuple[bool, str]:
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            banner = b""
            if port == 22:
                try:
                    banner = sock.recv(80)
                except OSError:
                    pass
            return True, banner.decode("ascii", "replace").strip()
    except OSError as exc:
        return False, str(exc)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gateway", required=True, help="HSFZ gateway address on the ENET segment")
    parser.add_argument("--local", help="laptop ENET address (source address for the HSFZ socket)")
    parser.add_argument("--ecu", type=lambda value: int(value, 0), default=0x63,
                        help="HU diagnostic address (default 0x63)")
    parser.add_argument("--timeout", type=float, default=3.0, help="UDS response timeout in seconds")
    parser.add_argument("--raw", action="store_true", help="print the raw UDS response")
    parser.add_argument("--no-probe", action="store_true", help="do not probe TCP ports after the read")
    parser.add_argument("--ports", default="22", help="comma-separated TCP ports to probe (default 22)")
    args = parser.parse_args(argv)

    try:
        response = request(args.gateway, args.local, args.ecu, bytes.fromhex(DID_IP), args.timeout)
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    if args.raw:
        print("raw: " + response.hex(" ").upper())
    try:
        ip, mask, gateway, trailing = parse_ip_ident(response)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"gateway: {args.gateway}")
    print(f"HU 0x{args.ecu:02X} DID 0x172A: ip={ip} mask={mask} gateway={gateway}")
    if trailing:
        print("extra bytes: " + trailing.hex(" ").upper())
    if ip == "0.0.0.0":
        print("the HU reports 0.0.0.0; no SSH address yet (boot or DHCP still running)")
        return 0
    if args.no_probe:
        return 0
    for text in args.ports.split(","):
        text = text.strip()
        if not text:
            continue
        port = int(text, 0)
        ok, detail = probe(ip, port)
        if ok:
            extra = f" ({detail})" if detail else ""
            print(f"TCP {port}/{ip}: open{extra}")
        else:
            print(f"TCP {port}/{ip}: closed or filtered ({detail})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
