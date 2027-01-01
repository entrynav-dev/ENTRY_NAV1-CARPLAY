#!/usr/bin/env python3
"""Minimal VMOST daemon client for the EntryNav 1 lab analysis.

The VMOST daemon (vmostd, TCP 1038, also a Unix socket) accepts
unauthenticated client connections.  This client implements just enough of
the "sockstream" framing to call the read-only ioctl commands that the
shipped vmostctl uses.  It is a protocol proof, not an exploit: the ioctl
commands exposed here only read daemon state.

Wire format (little endian, verified against libvmostclient 1.5.8):

  24-byte header:
    u32 type          request: 7 (ioctl); response: 0x0d
    u32 seq           client transaction id
    u32 client_id     0xffffffff in requests
    u32 reserved      libvmostclient leaves 8 here for an ioctl request
    u32 payload_len   length of the payload that follows the header
    u32 unused        client-side pointer; ignored by the daemon

  ioctl request payload:
    u32 cmd, u32 data_len, data_len bytes

  ioctl response payload:
    u32 result, u32 data_len, data_len bytes

No authentication token, credentials or handshake are present.  Verified against
a qemu-arm vmostd (dummy MOST/CMDI plugins) listening on 127.0.0.1:1038:
addr -> 00000000 02000000 ffff (result=0, len=2, own address=0xffff);
mpr -> 01; fblocks/shadows/counts -> 0 on the empty test instance.
"""

from __future__ import annotations

import argparse
import socket
import struct
import sys
from typing import Optional, Tuple

HEADER = struct.Struct("<IIIIII")
MSG_IOCTL = 0x07
MSG_RESPONSE = 0x0D
DEFAULT_HOST = "192.0.2.2"
DEFAULT_PORT = 1038
DEFAULT_UDS = "/run/vmost_sockstream"


class VmostError(RuntimeError):
    pass


class VmostClient:
    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT,
                 uds_path: Optional[str] = None) -> None:
        self.host = host
        self.port = port
        self.uds_path = uds_path
        self.sock: Optional[socket.socket] = None
        self.seq = 0x100

    def __enter__(self) -> "VmostClient":
        self.connect()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def connect(self) -> None:
        if self.uds_path:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.settimeout(3.0)
            sock.connect(self.uds_path)
        else:
            sock = socket.create_connection((self.host, self.port), timeout=3.0)
        self.sock = sock

    def close(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def _next_seq(self) -> int:
        self.seq = (self.seq + 1) & 0xFFFFFFFF
        return self.seq

    def _recv_exact(self, n: int) -> bytes:
        assert self.sock is not None
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise VmostError("connection closed while reading %d bytes" % n)
            data += chunk
        return data

    def _recv_message(self) -> Tuple[int, int, int, int, bytes]:
        hdr = self._recv_exact(HEADER.size)
        mtype, seq, ack, reserved, length, unused = HEADER.unpack(hdr)
        if length > 16 * 1024 * 1024:
            raise VmostError("unreasonable payload length %d" % length)
        payload = self._recv_exact(length) if length else b""
        return mtype, seq, ack, reserved, payload

    def request(self, mtype: int, payload: bytes = b"", reserved: int = 8) -> Tuple[int, int, bytes]:
        """Send one request and return (result, data) of the matching response."""
        assert self.sock is not None
        seq = self._next_seq()
        hdr = HEADER.pack(mtype, seq, 0xFFFFFFFF, reserved, len(payload), 0)
        self.sock.sendall(hdr + payload)
        # The daemon can emit asynchronous notifications before the reply; skip
        # anything that is not the response carrying our transaction id.
        for _ in range(64):
            rtype, rseq, rack, rres, rpayload = self._recv_message()
            if rtype != MSG_RESPONSE or rack != seq:
                continue
            if len(rpayload) < 8:
                raise VmostError("short ioctl response: %s" % rpayload.hex())
            result, dlen = struct.unpack_from("<II", rpayload, 0)
            if len(rpayload) < 8 + dlen:
                raise VmostError("truncated ioctl response: %s" % rpayload.hex())
            return result, rpayload[8:8 + dlen], rpayload
        raise VmostError("no matching response for seq %d" % seq)

    def ioctl(self, cmd: int, data: bytes = b"") -> Tuple[int, bytes]:
        payload = struct.pack("<II", cmd, len(data)) + data
        result, rdata, _raw = self.request(MSG_IOCTL, payload, reserved=8)
        return result, rdata


def _print_rows(data: bytes, width: int = 8) -> None:
    if len(data) % width:
        print("raw:", data.hex())
        return
    for i in range(0, len(data), width):
        row = data[i:i + width]
        print("  %04x: %s" % (i, row.hex(" ")))


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Unauthenticated VMOST daemon (vmostd) read-only client")
    p.add_argument("--host", default=DEFAULT_HOST, help="head unit address (default: %(default)s)")
    p.add_argument("--port", type=int, default=DEFAULT_PORT, help="TCP port (default: %(default)s)")
    p.add_argument("--uds", help="use a Unix socket path instead of TCP (e.g. %s)" % DEFAULT_UDS)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("addr", help="ioctl 0: own logical node address")
    sub.add_parser("mpr", help="ioctl 11: MOST MPR value")
    sub.add_parser("fblocks", help="ioctl 9: registered function blocks")
    sub.add_parser("shadows", help="ioctl 8: registered shadow function blocks")
    sub.add_parser("counts", help="ioctl 7/6: registered FBlock/shadow counts")
    io = sub.add_parser("ioctl", help="issue an arbitrary ioctl command (read-only use)")
    io.add_argument("cmd", type=lambda s: int(s, 0), help="ioctl command number")
    io.add_argument("--hex", default="", help="optional hex data for the command")
    args = p.parse_args(argv)

    with VmostClient(args.host, args.port, args.uds) as client:
        if args.action == "addr":
            r, d = client.ioctl(0)
            print("result=%d len=%d addr=%s" % (r, len(d), d.hex() or "-"))
        elif args.action == "mpr":
            r, d = client.ioctl(0x0B)
            print("result=%d len=%d mpr=%s" % (r, len(d), d.hex() or "-"))
        elif args.action == "fblocks":
            r, d = client.ioctl(9)
            print("result=%d len=%d entries=%d" % (r, len(d), len(d) // 8))
            _print_rows(d)
        elif args.action == "shadows":
            r, d = client.ioctl(8)
            print("result=%d len=%d entries=%d" % (r, len(d), len(d) // 8))
            _print_rows(d)
        elif args.action == "counts":
            for cmd, name in ((7, "fblocks"), (6, "shadows")):
                r, d = client.ioctl(cmd)
                value = struct.unpack_from("<I", d, 0)[0] if len(d) >= 4 else None
                print("%s result=%d count=%s raw=%s" % (name, r, value, d.hex() or "-"))
        elif args.action == "ioctl":
            try:
                data = bytes.fromhex(args.hex) if args.hex else b""
            except ValueError as exc:
                print("invalid --hex: %s" % exc, file=sys.stderr)
                return 2
            r, d = client.ioctl(args.cmd, data)
            print("result=%d len=%d data=%s" % (r, len(d), d.hex() or "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
