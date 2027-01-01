#!/usr/bin/env python3
"""Deterministic fake h264sb used to test the swomx framing/buffer logic.

Reads BridgeInHdr+payload records and writes BridgeOutHdr+576000-byte frames.
FAKE_OMX_DELAY=1 holds one frame and releases it on the next AU or FLUSH.
"""
import os
import struct
import sys
import time

IN_MAGIC = 0x31494E42
OUT_MAGIC = 0x314F5554
FRAME_MAGIC = 0x54455354
IN = struct.Struct("<6I")
OUT = struct.Struct("<IIIIQII")


def read_exact(n):
    chunks = []
    left = n
    while left:
        b = os.read(0, left)
        if not b:
            raise EOFError
        chunks.append(b)
        left -= len(b)
    return b"".join(chunks)


def write_all(data):
    v = memoryview(data)
    while v:
        n = os.write(1, v)
        if n <= 0:
            raise BrokenPipeError
        v = v[n:]


def main():
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 800
    h = int(sys.argv[2]) if len(sys.argv) > 2 else 480
    delay = os.environ.get("FAKE_OMX_DELAY") == "1"
    try:
        pause_ms = int(os.environ.get("FAKE_OMX_PAUSE_MS", "0"))
    except ValueError:
        pause_ms = 0
    ready_file = os.environ.get("FAKE_OMX_READY_FILE", "")
    frame_size = w * h * 3 // 2
    frame = bytearray(frame_size)
    pending = None
    sys.stderr.write("fake_helper: start pid=%d dims=%dx%d delay=%d\n" %
                     (os.getpid(), w, h, delay))
    sys.stderr.flush()

    def emit(gen, seq):
        struct.pack_into("<IIII", frame, 0, FRAME_MAGIC, gen, seq, 0)
        pts = ((gen & 0xFFFFFFFF) << 32) | (seq & 0xFFFFFFFF)
        hdr = OUT.pack(OUT_MAGIC, gen & 0xFFFFFFFF, frame_size, 0, pts,
                       seq & 0xFFFFFFFF, 0)
        write_all(hdr)
        if ready_file:
            with open(ready_file, "w", encoding="ascii") as f:
                f.write("%d %d\n" % (gen, seq))
        if pause_ms > 0:
            time.sleep(pause_ms / 1000.0)
        write_all(frame)
        sys.stderr.write("fake_helper: emit gen=%d seq=%d\n" % (gen, seq))
        sys.stderr.flush()

    try:
        while True:
            mac, typ, gen, flags, length, seq = IN.unpack(read_exact(IN.size))
            if mac != IN_MAGIC or length > 32 * 1024 * 1024:
                sys.stderr.write("fake_helper: bad record mac=%08x len=%d\n" %
                                 (mac, length))
                return 2
            if typ == 0:
                payload = read_exact(length) if length else b""
                sys.stderr.write(
                    "fake_helper: AU gen=%d seq=%d flags=%08x len=%d\n" %
                    (gen, seq, flags, len(payload)))
                sys.stderr.flush()
                if delay:
                    if pending is not None:
                        emit(*pending)
                    pending = (gen, seq)
                else:
                    emit(gen, seq)
            elif typ == 1:
                sys.stderr.write("fake_helper: FLUSH gen=%d\n" % gen)
                sys.stderr.flush()
                if pending is not None:
                    emit(*pending)
                    pending = None
            else:
                sys.stderr.write("fake_helper: unknown type %d\n" % typ)
                return 2
    except (EOFError, BrokenPipeError):
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
