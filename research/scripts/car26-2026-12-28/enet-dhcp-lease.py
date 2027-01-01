#!/usr/bin/env python3
"""Tiny read-only-side DHCP lease helper for the EntryNav ENET segment.

Purpose: lease an address to the HU's NVIDIA-OUI eth0 (XX:XX:XX:XX:XX:XX)
on the laptop's OBD2/ENET interface so we can check whether the hybrid
firewall exposes TCP 3490 on eth0. It answers ONLY the configured HU MAC.

The script needs no root on macOS when UDP 67 is free. It binds the socket to
the selected interface with IP_BOUND_IF (macOS) and offers a link-local
address in the laptop's existing 169.254/16 subnet. No router/default route
is advertised.

Usage:
  python3 tools/enet-dhcp-lease.py --iface en11 --server 203.0.113.93 \
      --offer 203.0.113.10 --hu-mac XX:XX:XX:XX:XX:XX --duration 40
"""
from __future__ import annotations

import argparse
import socket
import struct
import sys
import time

MAGIC = b"\x63\x82\x53\x63"
BROADCAST_FLAG = 0x8000
DHCP_DISCOVER = 1
DHCP_OFFER = 2
DHCP_REQUEST = 3
DHCP_ACK = 5


def parse_options(data: bytes) -> dict[int, bytes]:
    opts: dict[int, bytes] = {}
    i = 240
    while i < len(data):
        code = data[i]
        i += 1
        if code == 0:
            continue
        if code == 255 or i >= len(data):
            break
        ln = data[i]
        i += 1
        opts[code] = data[i:i + ln]
        i += ln
    return opts


def build_reply(request: bytes, op: int, offer_ip: str, server_ip: str, lease: int) -> bytes:
    xid = request[4:8]
    flags = struct.unpack("!H", request[10:12])[0] | BROADCAST_FLAG
    chaddr = request[28:28 + 16]
    server = socket.inet_aton(server_ip)
    yiaddr = socket.inet_aton(offer_ip)
    # 236-byte fixed BOOTP header
    pkt = bytearray(236)
    pkt[0] = 2          # BOOTREPLY
    pkt[1] = 1          # Ethernet
    pkt[2] = 6          # hlen
    pkt[3] = 0          # hops
    pkt[4:8] = xid
    pkt[10:12] = struct.pack("!H", flags)
    pkt[12:16] = socket.inet_aton("0.0.0.0")       # ciaddr
    pkt[16:20] = yiaddr                             # yiaddr
    pkt[20:24] = server                             # siaddr
    pkt[24:28] = socket.inet_aton("0.0.0.0")       # giaddr
    pkt[28:44] = chaddr
    pkt += MAGIC
    opts = bytearray()
    opts += bytes([53, 1, op])
    opts += bytes([54, 4]) + server
    opts += bytes([51, 4]) + struct.pack("!I", lease)
    opts += bytes([1, 4]) + socket.inet_aton("255.255.0.0")
    opts += bytes([3, 4]) + server
    opts += bytes([6, 4]) + server
    opts += bytes([58, 4]) + struct.pack("!I", max(60, lease // 2))
    opts += bytes([59, 4]) + struct.pack("!I", max(120, lease * 7 // 8))
    opts += bytes([255])
    return bytes(pkt + opts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--iface", default="en11")
    ap.add_argument("--server", required=True, help="laptop link-local IP on the ENET interface")
    ap.add_argument("--offer", default="203.0.113.10")
    ap.add_argument("--hu-mac", default="XX:XX:XX:XX:XX:XX")
    ap.add_argument("--duration", type=float, default=40.0)
    ap.add_argument("--lease", type=int, default=600)
    args = ap.parse_args()

    hu = bytes.fromhex(args.hu_mac.replace(":", ""))
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        idx = socket.if_nametoindex(args.iface)
        sock.setsockopt(socket.IPPROTO_IP, 25, idx)  # IP_BOUND_IF on macOS
    except OSError as exc:
        print(f"WARN IP_BOUND_IF {args.iface}: {exc}", flush=True)
    sock.bind(("0.0.0.0", 67))
    sock.settimeout(0.4)
    print(f"DHCP helper on {args.iface}: offer {args.offer}, server {args.server}, HU {args.hu_mac}, {args.duration:.0f}s", flush=True)
    deadline = time.time() + args.duration
    acked = False
    while time.time() < deadline:
        try:
            data, addr = sock.recvfrom(2048)
        except socket.timeout:
            continue
        if len(data) < 240 or data[0] != 1:
            continue
        mac = data[28:34]
        if mac != hu:
            continue
        xid = struct.unpack("!I", data[4:8])[0]
        opts = parse_options(data)
        mtype = opts.get(53, b"\x00")[0]
        if mtype == DHCP_DISCOVER:
            reply = build_reply(data, DHCP_OFFER, args.offer, args.server, args.lease)
            sock.sendto(reply, ("255.255.255.255", 68))
            print(f"OFFER {args.offer} -> {args.hu_mac} xid={xid:08x}", flush=True)
        elif mtype == DHCP_REQUEST:
            req_ip = opts.get(50)
            if req_ip is not None and req_ip != socket.inet_aton(args.offer):
                print(f"REQUEST for other IP {socket.inet_ntoa(req_ip)}; ignoring", flush=True)
                continue
            reply = build_reply(data, DHCP_ACK, args.offer, args.server, args.lease)
            sock.sendto(reply, ("255.255.255.255", 68))
            print(f"ACK {args.offer} -> {args.hu_mac} xid={xid:08x}", flush=True)
            acked = True
            break
    sock.close()
    if acked:
        print("LEASE_ACKED", flush=True)
        return 0
    print("NO_ACK", flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
