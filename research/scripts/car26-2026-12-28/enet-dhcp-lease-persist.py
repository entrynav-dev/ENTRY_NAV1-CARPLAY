#!/usr/bin/env python3
"""Persistent DHCP lease helper for repeated EntryNav ENET reboots.

Like enet-dhcp-lease.py, but keeps serving OFFER/ACK replies until the
configured duration expires instead of exiting after the first ACK. Needed
when the head unit is rebooted via OBD while the helper stays up.

Usage:
  python3 tools/enet-dhcp-lease-persist.py --iface en11 \
      --server 203.0.113.93 --offer 203.0.113.10 \
      --hu-mac XX:XX:XX:XX:XX:XX --duration 900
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
    pkt = bytearray(236)
    pkt[0] = 2
    pkt[1] = 1
    pkt[2] = 6
    pkt[3] = 0
    pkt[4:8] = xid
    pkt[10:12] = struct.pack("!H", flags)
    pkt[12:16] = socket.inet_aton("0.0.0.0")
    pkt[16:20] = yiaddr
    pkt[20:24] = server
    pkt[24:28] = socket.inet_aton("0.0.0.0")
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
    ap.add_argument("--duration", type=float, default=900.0)
    ap.add_argument("--lease", type=int, default=600)
    args = ap.parse_args()

    hu = bytes.fromhex(args.hu_mac.replace(":", ""))
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        idx = socket.if_nametoindex(args.iface)
        sock.setsockopt(socket.IPPROTO_IP, 25, idx)
    except OSError as exc:
        print(f"WARN IP_BOUND_IF {args.iface}: {exc}", flush=True)
    sock.bind(("0.0.0.0", 67))
    sock.settimeout(0.4)
    print(
        f"DHCP persistent helper on {args.iface}: offer {args.offer}, server {args.server}, "
        f"HU {args.hu_mac}, {args.duration:.0f}s",
        flush=True,
    )
    deadline = time.time() + args.duration
    acks = 0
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
            acks += 1
            print(f"ACK {args.offer} -> {args.hu_mac} xid={xid:08x} (ack #{acks})", flush=True)
    sock.close()
    print(f"HELPER_DONE acks={acks}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
