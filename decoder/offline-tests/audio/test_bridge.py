#!/usr/bin/env python3
"""Offline unit/integration tests for vmost_bridge's gated F4 audio path.

Builds the bridge against mock_vmostclient.c, runs it as a host process with
explicit CLI parameters, and checks exact outgoing frames and parsed replies.
No vmostd, JARVIS, car, or live HU is touched.
"""
from __future__ import annotations

import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f4_server_model as srv  # noqa: E402

BUILD = HERE / "build"
BRIDGE = BUILD / "vmost_bridge_host"
MOCK_LIB = BUILD / "libvmostclient.so.1"

passed = 0
failed = 0
details: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    global passed, failed
    if condition:
        passed += 1
        msg = f"PASS {name}"
    else:
        failed += 1
        msg = f"FAIL {name}: {detail}"
    print(msg)
    details.append(msg)


def build() -> None:
    subprocess.run([str(HERE / "build_host.sh")], check=True)


def parse_sent(path: Path) -> list[tuple[bytes, bytes]]:
    out: list[tuple[bytes, bytes]] = []
    if not path.exists():
        return out
    for line in path.read_text().splitlines():
        m = re.fullmatch(r"SEND hdr=([0-9a-f]+) payload=([0-9a-f]*)", line)
        if not m:
            continue
        out.append((bytes.fromhex(m.group(1)), bytes.fromhex(m.group(2))))
    return out


def run_bridge(extra_args: list[str], rx_frames: list[bytes] | None = None,
               timeout: float = 5.0) -> tuple[int, str, str, list[tuple[bytes, bytes]]]:
    sent = BUILD / "last-sent.log"
    rx = BUILD / "last-rx.txt"
    err = BUILD / "last-stderr.log"
    for p in (sent, rx, err):
        if p.exists():
            p.unlink()
    if rx_frames:
        rx.write_text("\n".join(f.hex() for f in rx_frames) + "\n")
    env = os.environ.copy()
    env["BRIDGE_MOCK_LOG"] = str(sent)
    env["BRIDGE_MOCK_RX"] = str(rx)
    if sys.platform == "darwin":
        env["DYLD_LIBRARY_PATH"] = str(BUILD)
    else:
        env["LD_LIBRARY_PATH"] = str(BUILD)
    cmd = [str(BRIDGE), "-", "-", *extra_args]
    with err.open("w") as errf:
        proc = subprocess.Popen(cmd, cwd=BUILD, env=env, stdout=errf, stderr=errf)
        want_f4 = any(a in extra_args for a in ("--audio-alloc", "--audio-dealloc"))
        deadline = time.time() + timeout
        ready = False
        while time.time() < deadline and proc.poll() is None:
            text = err.read_text(errors="replace") if err.exists() else ""
            ready = "READY" in text
            f4_sent = ("F4.01." in text and "-> sent" in text) if want_f4 else True
            replies_ok = True
            if rx_frames and want_f4:
                replies_ok = (text.count("reply op=") >= len(rx_frames))
            if ready and f4_sent and replies_ok:
                break
            time.sleep(0.02)
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    stderr_text = err.read_text(errors="replace") if err.exists() else ""
    return proc.returncode, stderr_text, sent.read_text() if sent.exists() else "", parse_sent(sent)


def f4_sends(sent: list[tuple[bytes, bytes]]) -> list[tuple[bytes, bytes]]:
    return [(h, p) for h, p in sent if len(h) == 24 and h[2] == 0xF4]


def model_tests() -> None:
    old = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE,
                         0, b"\x1e")
    r = srv.server_process(srv.decode_frame(old))
    check("model: legacy op0 len1 rejected", r.status == "rejected" and "op" in r.reason, repr(r))

    legacy_ok = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE,
                               srv.OP_START_RESULT_ACK, struct.pack("<HH", 0x1234, 0x1E))
    st = srv.ServerState()
    r = srv.server_process(srv.decode_frame(legacy_ok), st)
    check("model: op6 len4 fkt0x100 -> ErrorAck 0x02",
          r.status == "error_ack" and r.error_code == 0x02 and not st.active, repr(r))
    reply = srv.decode_frame(r.planned_replies[0])
    check("model: ErrorAck frame exact bytes",
          r.planned_replies[0][:16] == bytes.fromhex("0000f401000100000900000003000000")
          and r.planned_replies[0][16:20] == b"\x00\x00\x00\x00"
          and r.planned_replies[0][24:] == bytes.fromhex("341202"), r.planned_replies[0].hex())

    alloc = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                           srv.OP_START_RESULT_ACK, struct.pack("<HHB", 0x1234, 0x1E, 0x1A))
    r = srv.server_process(srv.decode_frame(alloc), st)
    check("model: A4A media Evo(30, 0x1a) accepted",
          r.status == "accepted" and st.active.get(0x1E) == 0x1234 and r.edsp_cmd == 0x1A, repr(r))
    check("model: Evo accepted plans ProcessingAck then ResultAck",
          len(r.planned_replies) == 2
          and r.planned_replies[0][:16] == bytes.fromhex("0000f401070100000a00000002000000")
          and r.planned_replies[1][:16] == bytes.fromhex("0000f401070100000d00000004000000")
          and r.planned_replies[0][24:] == bytes.fromhex("3412")
          and r.planned_replies[1][24:] == bytes.fromhex("34121e00"), repr(r.planned_replies))

    alloc31 = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                             srv.OP_START_RESULT_ACK, struct.pack("<HHB", 0x1234, 0x1F, 0x1C))
    r = srv.server_process(srv.decode_frame(alloc31), srv.ServerState())
    check("model: A4A mix Evo(31, 0x1c) accepted", r.status == "accepted", repr(r))

    bad_len = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                             srv.OP_START_RESULT_ACK, struct.pack("<HH", 0x1234, 0x1E))
    r = srv.server_process(srv.decode_frame(bad_len))
    check("model: Evo wrong length rejected", r.status == "rejected", repr(r))

    bad_cmd = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                             srv.OP_START_RESULT_ACK, struct.pack("<HHB", 0x1234, 0x1E, 0x84))
    r = srv.server_process(srv.decode_frame(bad_cmd))
    check("model: Evo edsp command 0x84 rejected", r.status == "rejected", repr(r))

    bad_src = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                             srv.OP_START_RESULT_ACK, struct.pack("<HHB", 0x1234, 0x20, 0x1A))
    r = srv.server_process(srv.decode_frame(bad_src))
    check("model: Evo unknown source -> ErrorAck 0x09",
          r.status == "error_ack" and r.error_code == 0x09, repr(r))

    dealloc = srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_DEALLOCATE,
                             srv.OP_START_RESULT_ACK, struct.pack("<HH", 0x1234, 0x1E))
    r = srv.server_process(srv.decode_frame(dealloc), st)
    check("model: Deallocate(30) accepted and clears active",
          r.status == "accepted" and 0x1E not in st.active, repr(r))
    r = srv.server_process(srv.decode_frame(dealloc), st)
    check("model: Deallocate not-allocated still accepted", r.status == "accepted", repr(r))

    r = srv.server_process(srv.decode_frame(srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE,
                                                           srv.FKT_PHYSICAL_ALLOCATE, 0, b"\x1e")))
    check("model: old short op0 frame never reaches handler", r.status == "rejected", repr(r))


def bridge_tests() -> None:
    # 1. No audio options: only the five E5 Get requests leave the bridge.
    rc, err, sent_text, sent = run_bridge([])
    check("bridge: no audio option sends no F4", len(f4_sends(sent)) == 0,
          f"F4 sends: {[h.hex() for h, _ in f4_sends(sent)]}")
    check("bridge: E5 mode preserved (5 Get requests, READY)", err.count("Get E5.") == 5 and "READY" in err,
          err[-400:])

    # 2. Legacy third argument must not trigger the old invalid message.
    rc, err, _, sent = run_bridge(["audio"])
    check("bridge: legacy 'audio' ignored, no F4", len(f4_sends(sent)) == 0 and "legacy 'audio' argument ignored" in err,
          err[-400:])

    # 3. Explicit Evo allocation for A4A media: exact wire bytes.
    rc, err, _, sent = run_bridge(["--audio-alloc", "30", "0x1a", "0x1234"])
    f4 = f4_sends(sent)
    ok = len(f4) == 1
    if ok:
        h, p = f4[0]
        ok = (h[:16] == bytes.fromhex("0000f401070100000600000005000000")
              and h[20:] == b"\x00\x00\x00\x00"
              and p == bytes.fromhex("34121e001a"))
    check("bridge: --audio-alloc 30 0x1a 0x1234 sends exact Evo frame",
          ok and "F4.01.107 PhysicalAllocateEvo op=6 source=0x001e edsp=0x1a handle=0x1234 -> sent" in err,
          f"F4={[(h.hex(), p.hex()) for h, p in f4]}\n{err[-500:]}")

    # 4. Explicit Evo allocation for A4A mix (31, 0x1c).
    rc, err, _, sent = run_bridge(["--audio-alloc", "31", "0x1c", "0xbeef"])
    f4 = f4_sends(sent)
    ok = len(f4) == 1 and f4[0][1] == bytes.fromhex("efbe1f001c") and f4[0][0][4:6] == b"\x07\x01"
    check("bridge: --audio-alloc 31 0x1c 0xbeef sends exact Evo frame", ok,
          f"F4={[(h.hex(), p.hex()) for h, p in f4]}")

    # 5. Explicit deallocation: exact wire bytes.
    rc, err, _, sent = run_bridge(["--audio-dealloc", "30", "0x1234"])
    f4 = f4_sends(sent)
    ok = len(f4) == 1
    if ok:
        h, p = f4[0]
        ok = (h[:16] == bytes.fromhex("0000f401010100000600000004000000")
              and h[20:] == b"\x00\x00\x00\x00"
              and p == bytes.fromhex("34121e00"))
    check("bridge: --audio-dealloc 30 0x1234 sends exact Deallocate frame",
          ok and "F4.01.101 PhysicalDeallocate op=6 source=0x001e handle=0x1234 -> sent" in err,
          f"F4={[(h.hex(), p.hex()) for h, p in f4]}\n{err[-500:]}")

    # 6. Invalid CLI values must fail before any vMOST connection.
    for args in (["--audio-alloc", "30", "0x84", "0x1234"],
                 ["--audio-alloc", "30", "0x1a"],
                 ["--audio-alloc", "0x10000", "0x1a", "0x1234"],
                 ["--audio-dealloc", "30"],
                 ["--audio-dealloc", "30", "0x10000"],
                 ["--audio-alloc", "30", "0x1a", "0x1234", "--audio-dealloc", "30", "0x1235"],
                 ["--bogus"]):
        proc = subprocess.run([str(BRIDGE), "-", "-", *args], cwd=BUILD, capture_output=True, text=True)
        check(f"bridge: invalid args {args} rejected rc=64",
              proc.returncode == 64 and ("invalid audio parameter" in proc.stderr
                                          or "unknown argument" in proc.stderr
                                          or "usage:" in proc.stderr),
              f"rc={proc.returncode} stderr={proc.stderr[-300:]}")

    # 7. Parse all F4 reply types delivered by the mock event callback.
    st = srv.ServerState()
    rx_frames = [
        srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE, srv.OP_ERROR_ACK,
                       struct.pack("<HB", 0x1234, 0x02)),
        srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                       srv.OP_PROCESSING_ACK, struct.pack("<H", 0x1234)),
        srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                       srv.OP_RESULT_ACK, struct.pack("<HH", 0x1234, 0x1E)),
        srv.pack_frame(srv.F4_FBLOCK, srv.F4_INSTANCE, srv.FKT_PHYSICAL_ALLOCATE_EVO,
                       srv.OP_ERROR_ACK, struct.pack("<HB", 0x1234, 0x09)),
    ]
    rc, err, _, sent = run_bridge(["--audio-alloc", "30", "0x1a", "0x1234"], rx_frames=rx_frames)
    expected = [
        "F4.01.100 reply op=0x09(ErrorAck) len=3 data=[34 12 02] handle=0x1234 error=0x02",
        "F4.01.107 reply op=0x0a(ProcessingAck) len=2 data=[34 12] handle=0x1234",
        "F4.01.107 reply op=0x0d(ResultAck) len=4 data=[34 12 1e 00] handle=0x1234 value=0x001e",
        "F4.01.107 reply op=0x09(ErrorAck) len=3 data=[34 12 09] handle=0x1234 error=0x09",
    ]
    check("bridge: parses ErrorAck/ProcessingAck/ResultAck F4 replies",
          all(line in err for line in expected) and "f4_replies=4" in err,
          f"stderr tail:\n{err[-1200:]}")


def main() -> int:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    build()
    model_tests()
    bridge_tests()
    print(f"\nSUMMARY passed={passed} failed={failed}")
    (BUILD / "test-results.txt").write_text("\n".join(details) + f"\n\nSUMMARY passed={passed} failed={failed}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
