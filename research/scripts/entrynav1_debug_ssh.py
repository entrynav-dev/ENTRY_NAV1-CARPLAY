#!/usr/bin/env python3
"""EntryNav1 ENET Linux-debug / SSH unlock helper.

Verified against the TRACE2.pcapng coding session (BTLD 00001ABA):
  identify -> 10 03 -> 10 41 -> 27 01 FFFFFFFF -> 27 02 <L3 signature>
  -> 31 03 F0 28 (status) -> optional 31 01 F0 28 01 (enable)

Default action is status-only: the 31 03 F0 28 status read works in the default
session without SecurityAccess (status_linux_debug.pcapng) and changes nothing.
Use --enable explicitly to activate the Linux debug facilities. The L3 response
is computed offline from the key extracted from PSdZData; the private key stays
in the key file.

Transport: BMW HSFZ over TCP 6801 to the ENET gateway, tester 0xF4, HU 0x63.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import re
import socket
import struct
import sys
import time

TESTER = 0xF4
HU = 0x63
ADDR_FUNC = 0xDF
HSFZ_PORT = 6801
MAX_FRAME = 1 << 20
TESTER_ID = bytes.fromhex("FFFFFFFF")
SVK_TYPES = {
    0x01: "HWEL", 0x02: "HWAP", 0x03: "HWFR", 0x04: "GWTB", 0x05: "CAFD",
    0x06: "BTLD", 0x07: "FLSL", 0x08: "SWFL", 0x09: "SWFF", 0x0D: "SWFK",
}
NRC = {
    0x10: "general reject", 0x11: "service not supported", 0x12: "subfunction not supported",
    0x13: "incorrect length/format", 0x21: "busy", 0x22: "conditions not correct",
    0x24: "request sequence error", 0x31: "request out of range",
    0x33: "security access denied", 0x35: "invalid key", 0x36: "attempt limit exceeded",
    0x37: "required delay not expired", 0x7E: "subfunction not supported in session",
    0x7F: "service not supported in session",
}
HSFZ_ERRORS = {
    0x40: "incorrect tester address",
    0x41: "incorrect control word",
    0x42: "incorrect format",
    0x43: "incorrect destination address",
    0x44: "message too large",
    0x45: "diagnostic application not ready",
    0xFF: "out of memory",
}


class ProtocolError(Exception):
    pass


class UdsNegative(ProtocolError):
    def __init__(self, service, code):
        self.service, self.code = service, code
        super().__init__("NRC 0x%02X (%s)" % (code, NRC.get(code, "unknown")))


def load_l3_key(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    vals = {}
    for name in ("L3_N", "L3_D", "L3_E", "L3_MODLEN"):
        m = re.search(rf"^{name}\s*=\s*(0x[0-9a-fA-F]+|\d+)", text, re.M)
        if not m:
            raise ProtocolError("%s: missing %s" % (path, name))
        vals[name] = int(m.group(1), 0)
    return vals


def signature_words(sig):
    return b"".join(sig[i:i + 4][::-1] for i in range(0, len(sig), 4))


def security_response(seed, btld_hex, key, tester_id=TESTER_ID, auth=None, send_subfunction=0x02):
    """Return the full UDS 27 02/27 12 payload for the captured L3 scheme."""
    if len(seed) != 8:
        raise ProtocolError("seed must be 8 bytes")
    btld = bytes.fromhex(btld_hex)
    if len(btld) != 4:
        raise ProtocolError("BTLD id must be 4 bytes")
    auth = btld if auth is None else bytes.fromhex(auth)
    if len(tester_id) != 4 or len(auth) != 4:
        raise ProtocolError("tester id / extended auth must be 4 bytes")
    block = tester_id + auth + seed
    d = int.from_bytes(hashlib.md5(block).digest(), "little")
    s = pow(d, key["L3_D"], key["L3_N"])
    sig = s.to_bytes(key["L3_MODLEN"], "little")
    if pow(int.from_bytes(sig, "little"), key["L3_E"], key["L3_N"]) != d:
        raise ProtocolError("L3 signature self-check failed")
    words = key["L3_MODLEN"] // 4
    return bytes((0x27, send_subfunction)) + words.to_bytes(4, "big") + signature_words(sig)


def selftest():
    here = pathlib.Path(__file__).resolve().parent
    key = load_l3_key(here.parent / "l3keys" / "l3_00001ABA.py")
    seed = bytes.fromhex("e7a8f7d3328e3be5")
    resp = security_response(seed, "00001ABA", key)
    # Hash of the exact 128-byte key captured in TRACE2.pcapng, frame 103.
    captured_sha256 = "ae7fa79c8c5e2f6825ab3642011388999c4fc4b557d2bb21c99b63f9d9870766"
    got = hashlib.sha256(resp[6:]).hexdigest()
    print("BTLD 00001ABA L3 key / signature self-test:", "OK" if got == captured_sha256 else "FAILED")
    print("modulus bits:", key["L3_N"].bit_length(), "modlen:", key["L3_MODLEN"], "e:", key["L3_E"])
    return got == captured_sha256


class HsfzClient:
    def __init__(self, gateway, local_ip=None, timeout=10.0, pending_timeout=60.0):
        self.gateway = gateway
        self.local_ip = local_ip
        self.timeout = timeout
        self.pending_timeout = max(timeout, pending_timeout)
        self.sock = None
        self.usable = True

    def __enter__(self):
        return self.open()

    def open(self):
        if self.sock:
            self.close()
        source = (self.local_ip, 0) if self.local_ip else None
        self.sock = socket.create_connection((self.gateway, HSFZ_PORT), self.timeout, source)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.usable = True
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None
        self.usable = False

    def reopen(self):
        self.close()
        return self.open()

    def _send(self, target, uds):
        body = bytes((TESTER, target)) + bytes(uds)
        self.sock.sendall(struct.pack(">IH", len(body), 0x0001) + body)

    def send_tester_present(self):
        """Best-effort functional TesterPresent; responses are drained later."""
        if not self.sock:
            return
        try:
            self._send(ADDR_FUNC, bytes.fromhex("3E 80"))
        except OSError:
            pass

    def _recv_exact(self, n, deadline):
        buf = bytearray()
        while len(buf) < n:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("diagnostic response timeout")
            self.sock.settimeout(remaining)
            try:
                chunk = self.sock.recv(n - len(buf))
            except socket.timeout:
                raise TimeoutError("diagnostic response timeout") from None
            if not chunk:
                raise ProtocolError("gateway closed the connection")
            buf.extend(chunk)
        return bytes(buf)

    def request(self, target, uds, expected=None):
        if not self.usable:
            raise ProtocolError("connection is unusable after a failed request")
        uds = bytes(uds)
        try:
            self._send(target, uds)
            started = time.monotonic()
            deadline = started + self.timeout
            pending_deadline = started + self.pending_timeout
            while True:
                hdr = self._recv_exact(6, deadline)
                length, control = struct.unpack(">IH", hdr)
                if length > MAX_FRAME:
                    raise ProtocolError("oversized HSFZ frame")
                body = self._recv_exact(length, deadline)
                if control == 0x0002:
                    continue
                if control != 0x0001:
                    reason = HSFZ_ERRORS.get(control, "unexpected HSFZ control")
                    raise ProtocolError(
                        "gateway HSFZ error 0x%04X (%s), body %s" %
                        (control, reason, body.hex(" "))
                    )
                if len(body) < 3:
                    raise ProtocolError("truncated HSFZ frame")
                src, tgt, response = body[0], body[1], body[2:]
                if (src, tgt) != (target, TESTER):
                    continue
                if response[0] == 0x7F:
                    if len(response) < 3 or response[1] != uds[0]:
                        raise ProtocolError("malformed/mismatched negative response")
                    if response[2] == 0x78:
                        deadline = min(pending_deadline, time.monotonic() + self.pending_timeout)
                        continue
                    raise UdsNegative(response[1], response[2])
                if expected is not None and not response.startswith(expected):
                    raise ProtocolError("unexpected response %s (wanted prefix %s)" %
                                        (response.hex(" "), expected.hex(" ")))
                return response
        except UdsNegative:
            # A complete negative UDS answer leaves the HSFZ connection usable.
            raise
        except (ProtocolError, TimeoutError, OSError):
            self.usable = False
            raise


def local_ipv4s():
    out = set()
    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = item[4][0]
            if not ip.startswith("127."):
                out.add(ip)
    except OSError:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("203.0.113.1", 9))
        ip = s.getsockname()[0]
        s.close()
        if not ip.startswith("127."):
            out.add(ip)
    except OSError:
        pass
    return sorted(out)


def discover_gateways(local_ip=None, timeout=3.0):
    """UDP 6811 identification broadcast; returns [(gateway_ip, vin_or_None)]."""
    found = {}
    source_ips = [local_ip] if local_ip else local_ipv4s() or ["0.0.0.0"]
    for source in source_ips:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        try:
            s.bind((source, 0))
            s.sendto(bytes.fromhex("000000000011"), ("203.0.113.1", 6811))
            s.settimeout(timeout)
            while True:
                try:
                    data, peer = s.recvfrom(4096)
                except socket.timeout:
                    break
                if len(data) < 6:
                    continue
                length, control = struct.unpack(">IH", data[:6])
                if control != 0x0011 or length != len(data) - 6:
                    continue
                text = data[6:].decode("latin-1", "replace")
                vin = text.split("BMWVIN", 1)[1][:17] if "BMWVIN" in text else None
                found[peer[0]] = vin
        except OSError:
            pass
        finally:
            s.close()
    return sorted(found.items())


def parse_svk(response):
    if not response.startswith(bytes.fromhex("62 F1 01")):
        raise ProtocolError("F101 response header mismatch")
    body = response[3:]
    if len(body) < 7:
        raise ProtocolError("truncated SVK header")
    count = int.from_bytes(body[2:4], "big")
    if not (1 <= count <= 512) or len(body) < 7 + count * 8:
        raise ProtocolError("invalid SVK entry count/length")
    start = len(body) - count * 8
    if start - 7 > 64:
        raise ProtocolError("unrecognised SVK header/padding length")
    entries = []
    for off in range(start, len(body), 8):
        item = body[off:off + 8]
        entries.append((item[0], int.from_bytes(item[1:5], "big"), tuple(item[5:8])))
    return entries


def format_entry(entry):
    kind, number, version = entry
    return "%s_%08X_%03d_%03d_%03d" % (SVK_TYPES.get(kind, "TYPE_%02X" % kind), number, *version)


def parse_svk_fingerprint(response):
    """Return the 13-byte long SVK fingerprint from the F101 header, if present.

    The 2026-12-29 E-Sys trace reads this value from the F101 response and
    writes the same 13 bytes to DID F15A during authenticateECUforFlash.  All
    three 26-car F101 captures (gateway, head unit, cluster) carry
    20 01 08 8a 04 d2 01 00 00 10 00 00 00.
    """
    if not response.startswith(bytes.fromhex("62 F1 01")):
        raise ProtocolError("F101 response header mismatch")
    body = response[3:]
    if len(body) < 17:
        return None
    count = int.from_bytes(body[2:4], "big")
    if not (1 <= count <= 512):
        return None
    if len(body) - count * 8 != 17:
        return None
    return body[4:17]


def parse_hu_ip(response):
    if not response.startswith(bytes.fromhex("62 17 2A")) or len(response) < 8:
        return None
    if response[3] != 0:
        return None
    return ".".join(str(b) for b in response[4:8])


def read_status(client):
    resp = client.request(HU, bytes.fromhex("31 03 F0 28"), bytes.fromhex("71 03 F0 28"))
    state = resp[4] if len(resp) > 4 else None
    return state, resp.hex(" ")


def identify_and_key(client, key_path_for, expect_btld=None, log=print):
    ids = client.request(HU, bytes.fromhex("22 F1 01"), bytes.fromhex("62 F1 01"))
    entries = parse_svk(ids)
    for e in entries:
        log("  %s" % format_entry(e))
    btlds = [e for e in entries if e[0] == 0x06]
    if len(btlds) != 1:
        raise ProtocolError("expected exactly one BTLD record, got %d" % len(btlds))
    btld_num = btlds[0][1]
    btld_hex = "%08X" % btld_num
    log("  BTLD: %s (%s)" % (btld_hex, format_entry(btlds[0])))
    if expect_btld and int(str(expect_btld), 16) != btld_num:
        raise ProtocolError("BTLD does not match --expect-btld")
    key_path = key_path_for(btld_hex)
    if not key_path.exists():
        raise ProtocolError("no L3 key file for BTLD %s: %s" % (btld_hex, key_path))
    key = load_l3_key(key_path)
    log("  L3 key: %s (%d-bit)" % (key_path.name, key["L3_N"].bit_length()))
    return btld_hex, key


def security_access(client, btld_hex, key, mode="coding", log=print, tester_id=TESTER_ID):
    if mode == "coding":
        seed_request = bytes.fromhex("27 01") + tester_id
        seed_expected = bytes.fromhex("67 01")
        send_subfunction = 0x02
    elif mode == "programming":
        seed_request = bytes.fromhex("27 11") + tester_id
        seed_expected = bytes.fromhex("67 11")
        send_subfunction = 0x12
    else:
        raise ValueError("unknown SecurityAccess mode")
    log("request seed %s (%s)" % (seed_request.hex(" "), "27 01/02" if mode == "coding" else "27 11/12"))
    seed_resp = client.request(HU, seed_request, seed_expected)
    seed = seed_resp[2:]
    if len(seed) != 8:
        raise ProtocolError("unexpected seed length %d" % len(seed))
    log("  seed: %s" % seed.hex())
    resp = security_response(seed, btld_hex, key, tester_id=tester_id, send_subfunction=send_subfunction)
    log("send L3 security response 27 %02X (%d bytes)" % (send_subfunction, len(resp)))
    client.request(HU, resp, bytes((0x67, send_subfunction)))
    log("SecurityAccess accepted (67 %02X)" % send_subfunction)


def read_reset_wait(client, fallback=40.0, log=print):
    """Read 22 2504 and decode resetTime from the extended or 35up structure."""
    try:
        r = client.request(HU, bytes.fromhex("22 25 04"), bytes.fromhex("62 25 04"))
        data = r[3:]
        offset = 10 if len(data) >= 15 else 8
        if len(data) >= offset + 2:
            value = int.from_bytes(data[offset:offset + 2], "big")
            if 0 < value < 900:
                log("  flash timing: resetTime=%ds" % value)
                return float(value)
        log("  flash timing response %s; using fallback %.0fs" % (r.hex(" "), fallback))
    except Exception as exc:
        log("  flash timing read failed (%s); using fallback %.0fs" % (exc, fallback))
    return fallback


def enter_programming_session(client, wait=45.0, reset_wait=40.0, log=print):
    """Enter 10 02; tolerate the ECU resetting the TCP path and poll F186."""
    reset_wait = read_reset_wait(client, fallback=reset_wait, log=log)
    log("enter programming session 10 02")
    try:
        resp = client.request(HU, bytes.fromhex("10 02"), bytes.fromhex("50 02"))
        log("  response: %s" % resp.hex(" "))
    except UdsNegative:
        raise
    except (ProtocolError, TimeoutError, OSError) as exc:
        log("  10 02 closed the connection (%s); polling for programming session" % exc)
        client.close()
    else:
        log("  10 02 accepted; waiting %.0fs for the ECU reset while keeping the link alive" % reset_wait)
    if reset_wait > 0:
        end = time.monotonic() + reset_wait
        next_tp = time.monotonic()
        while time.monotonic() < end:
            if time.monotonic() >= next_tp:
                client.send_tester_present()
                next_tp += 1.0
            time.sleep(min(0.2, max(0.0, end - time.monotonic())))

    deadline = time.monotonic() + wait
    while True:
        try:
            if client.sock is None:
                client.open()
            client.send_tester_present()
            resp = client.request(HU, bytes.fromhex("22 F1 86"), bytes.fromhex("62 F1 86"))
            session = resp[3] if len(resp) > 3 else None
            log("  active session: %s" % (("%02X" % session) if session is not None else resp.hex(" ")))
            if session == 0x02:
                return
        except UdsNegative as exc:
            log("  session poll rejected: %s" % exc)
        except (ProtocolError, TimeoutError, OSError) as exc:
            log("  session poll: %s" % exc)
            client.close()
        if time.monotonic() >= deadline:
            raise ProtocolError("programming session not confirmed (F186 never showed 0x02)")
        time.sleep(1.0)


def prepare_flash_mode(client, log=print):
    """Mirror E-Sys MCD3_PrepareVehicleForFlash's per-ECU precondition order."""
    log("prepare flash preconditions (E-Sys PrepareVehicleForFlash order)")
    log("  enter extended session 10 03")
    client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
    r = client.request(HU, bytes.fromhex("31 01 0F 0C 03"), bytes.fromhex("71 01 0F 0C"))
    log("  activate flash mode: %s" % r.hex(" "))
    r = client.request(HU, bytes.fromhex("22 10 0A"), bytes.fromhex("62 10 0A"))
    log("  energy mode: %s" % r.hex(" "))
    r = client.request(HU, bytes.fromhex("85 02"))
    log("  DTC off: %s" % r.hex(" "))
    r = client.request(HU, bytes.fromhex("28 01 01"))
    log("  comm control (enableRxAndDisableTx): %s" % r.hex(" "))
    time.sleep(1.0)
    r = client.request(HU, bytes.fromhex("31 01 10 03 01"), bytes.fromhex("71 01 10 03"))
    log("  set extended mode: %s" % r.hex(" "))
    r = client.request(HU, bytes.fromhex("22 F1 86"), bytes.fromhex("62 F1 86"))
    log("  active session: %s" % r.hex(" "))
    client.request(HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
    log("  returned to default session")


def restore_flash_mode(client, log=print):
    """Best-effort reversal of prepare_flash_mode; never throws."""
    log("restore flash preconditions")
    try:
        if client.sock is None:
            client.open()
    except Exception as exc:
        log("  cannot reconnect for restore: %s" % exc)
        return
    # Get back to extended if currently in Programming session.
    try:
        client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
    except UdsNegative:
        for session in ("10 01", "10 03"):
            try:
                client.request(HU, bytes.fromhex(session), bytes.fromhex("50 " + session[-2:]))
            except Exception:
                pass
    except Exception as exc:
        log("  session switch for restore failed: %s" % exc)
    for uds, expected, label in (
        (bytes.fromhex("31 01 10 03 00"), bytes.fromhex("71 01 10 03"), "extended mode off"),
        (bytes.fromhex("31 01 0F 0C 00"), bytes.fromhex("71 01 0F 0C"), "flash mode off"),
        (bytes.fromhex("28 00 01"), None, "comm normal"),
        (bytes.fromhex("85 01"), None, "DTC on"),
    ):
        try:
            r = client.request(HU, uds, expected)
            log("  %s: %s" % (label, r.hex(" ")))
        except Exception as exc:
            log("  %s failed: %s" % (label, exc))
    for label, did in (("energy mode now", "10 0A"), ("operating mode now", "10 0E")):
        try:
            r = client.request(HU, bytes.fromhex("22 " + did), bytes.fromhex("62 " + did))
            log("  %s: %s" % (label, r.hex(" ")))
        except Exception as exc:
            log("  %s read failed: %s" % (label, exc))


def cleanup_residual_modes(client, log=print):
    """Clear a leftover operating mode after an earlier interrupted flash-prep run."""
    log("clear residual flash/operating modes")
    try:
        client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
    except UdsNegative:
        try:
            client.request(HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
        except UdsNegative:
            pass
        client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
    try:
        r = client.request(HU, bytes.fromhex("31 01 0F 0C 03"), bytes.fromhex("71 01 0F 0C"))
        log("  flash mode on: %s" % r.hex(" "))
    except Exception as exc:
        log("  flash mode on failed: %s" % exc)
    restore_flash_mode(client, log)


def enter_and_authenticate(client, key_for, args, prep_state, log=print,
                           assume_btld_hex=None):
    if assume_btld_hex:
        btld_hex = "%08X" % int(str(assume_btld_hex), 16)
        key_path = key_for(btld_hex)
        if not key_path.exists():
            raise ProtocolError("no L3 key file for assumed BTLD %s: %s" % (btld_hex, key_path))
        key = load_l3_key(key_path)
        log("  BTLD assumed for recovery: %s" % btld_hex)
        log("  L3 key: %s (%d-bit)" % (key_path.name, key["L3_N"].bit_length()))
    else:
        btld_hex, key = identify_and_key(client, key_for, args.expect_btld, log)
    tester_id = bytes.fromhex(args.tester_id)
    if len(tester_id) != 4:
        raise ProtocolError("--tester-id must be exactly 4 bytes")
    log("enter extended session 10 03")
    client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
    if args.programming:
        preauthed = False
        def try_ps():
            try:
                enter_programming_session(client, wait=args.wait, reset_wait=args.reset_wait, log=log)
                return True
            except UdsNegative as exc:
                if exc.code != 0x22:
                    raise
                log("  10 02 refused (0x22)")
                return False

        if not try_ps():
            log("10 02 refused (0x22); trying Coding session + L3 auth before retry")
            log("enter coding session 10 41")
            client.request(HU, bytes.fromhex("10 41"), bytes.fromhex("50 41"))
            security_access(client, btld_hex, key, mode="coding", log=log, tester_id=tester_id)
            preauthed = True
            if not try_ps():
                if not args.flash_prep:
                    raise ProtocolError("10 02 still refused (0x22); use --flash-prep")
                log("10 02 still refused; applying E-Sys PrepareVehicleForFlash preconditions")
                try:
                    client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
                except UdsNegative:
                    try:
                        client.request(HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
                    except UdsNegative:
                        pass
                    client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
                prep_state["prep"] = True
                prepare_flash_mode(client, log)
                preauthed = False
                client.request(HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
                if not try_ps():
                    raise ProtocolError("10 02 still refused after flash preconditions")
        try:
            security_access(client, btld_hex, key, mode="programming", log=log, tester_id=tester_id)
        except UdsNegative as exc:
            if preauthed:
                log("post-transition SecurityAccess not available (%s); continuing" % exc)
            else:
                raise
    else:
        log("enter coding session 10 41")
        client.request(HU, bytes.fromhex("10 41"), bytes.fromhex("50 41"))
        security_access(client, btld_hex, key, mode="coding", log=log, tester_id=tester_id)
    return btld_hex


def probe_ssh(client, args):
    ip_resp = client.request(HU, bytes.fromhex("22 17 2A"), bytes.fromhex("62 17 2A"))
    hu_ip = parse_hu_ip(ip_resp)
    print("HU IP:", hu_ip)
    if not hu_ip:
        return
    try:
        source = (args.local_ip, 0) if args.local_ip else None
        with socket.create_connection((hu_ip, 22), 3.0, source) as s:
            s.settimeout(2.0)
            banner = s.recv(256).split(b"\n")[0].decode("ascii", "replace")
        print("SSH banner:", banner)
    except OSError as exc:
        print("SSH probe failed:", exc)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--status", action="store_true", help="read debug status and exit (default)")
    g.add_argument("--enable", action="store_true", help="activate Linux debug facilities")
    g.add_argument("--disable", action="store_true", help="deactivate Linux debug facilities")
    g.add_argument("--cleanup-modes", action="store_true",
                   help="clear residual flash/operating-mode settings")
    g.add_argument("--selftest", action="store_true", help="offline key/capture self-test")
    ap.add_argument("--gateway", help="ENET/HSFZ gateway IPv4 (autodiscover if omitted)")
    ap.add_argument("--local-ip", help="bind local adapter IPv4 for discovery and TCP")
    ap.add_argument("--expect-btld", help="require this BTLD, e.g. 00001ABA")
    ap.add_argument("--tester-id", default="FFFFFFFF",
                    help="4-byte SecurityAccess tester ID / data record (default FFFFFFFF)")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--pending-timeout", type=float, default=60.0)
    ap.add_argument("--probe-ssh", action="store_true", help="after success, read HU IP and probe TCP/22")
    ap.add_argument("--reset", action="store_true", help="send hard reset 11 01 after success")
    ap.add_argument("--keep-session", action="store_true", help="do not return to default session")
    ap.add_argument("--programming", action="store_true",
                    help="use Programming session 10 02 instead of Coding 10 41 for F028")
    ap.add_argument("--flash-prep", action="store_true",
                    help="with --programming: apply E-Sys flash-mode preconditions if 10 02 is refused")
    ap.add_argument("--wait", type=float, default=45.0,
                    help="seconds to wait for Programming session after 10 02")
    ap.add_argument("--reset-wait", type=float, default=40.0,
                    help="fallback seconds to wait after 10 02 (22 2504 resetTime is used when readable)")
    args = ap.parse_args(argv)

    if args.selftest:
        return 0 if selftest() else 1

    action = "enable" if args.enable else "disable" if args.disable else "cleanup" if args.cleanup_modes else "status"
    if args.programming and action not in ("enable", "disable"):
        print("--programming is only used with --enable/--disable", file=sys.stderr)
        return 2
    if args.flash_prep and not args.programming:
        print("--flash-prep requires --programming", file=sys.stderr)
        return 2
    if not args.gateway:
        found = discover_gateways(args.local_ip)
        for ip, vin in found:
            print("gateway %s%s" % (ip, (" VIN " + vin) if vin else ""))
        if len(found) != 1:
            print("Expected one gateway, found %d; pass --gateway IPC/--local-ip." % len(found), file=sys.stderr)
            return 2
        args.gateway = found[0][0]

    here = pathlib.Path(__file__).resolve().parent
    def key_for(btld_hex):
        return here.parent / "l3keys" / ("l3_%s.py" % btld_hex)

    prep_state = {"prep": False}
    try:
        with HsfzClient(args.gateway, args.local_ip, args.timeout, args.pending_timeout) as client:
            if action == "cleanup":
                cleanup_residual_modes(client)
                try:
                    client.request(HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
                except Exception as exc:
                    print("session restore warning:", exc)
                return 0
            # Verified read-only: status works in the default session without
            # SecurityAccess (status_linux_debug.pcapng: 31 03 F0 28 -> 71 03 F0 28 00).
            state, raw = read_status(client)
            print("debug status:", raw)
            if state not in (0, 1):
                raise ProtocolError("unexpected debug status value")
            if action == "status":
                if args.probe_ssh:
                    probe_ssh(client, args)
                return 0
            if action == "enable" and state == 1:
                print("Debug facilities already enabled (status 01). Nothing written.")
                return 0
            if action == "disable" and state == 0:
                print("Debug facilities already disabled (status 00). Nothing written.")
                return 0

            completed = False
            try:
                enter_and_authenticate(client, key_for, args, prep_state)
                if action == "enable":
                    print("activating Linux debug facilities: 31 01 F0 28 01")
                    resp = client.request(HU, bytes.fromhex("31 01 F0 28 01"), bytes.fromhex("71 01 F0 28"))
                else:
                    print("deactivating Linux debug facilities: 31 01 F0 28 00")
                    resp = client.request(HU, bytes.fromhex("31 01 F0 28 00"), bytes.fromhex("71 01 F0 28"))
                print("  response:", resp.hex(" "))
                completed = True
                state, raw = read_status(client)
                print("debug status now:", raw)
                if args.probe_ssh:
                    probe_ssh(client, args)
            finally:
                if prep_state["prep"]:
                    try:
                        restore_flash_mode(client)
                    except Exception as exc:
                        print("flash-precondition restore warning:", exc)
                if not args.keep_session:
                    try:
                        if client.sock is None:
                            client.open()
                        if completed and args.reset:
                            client.request(HU, bytes.fromhex("11 01"), bytes.fromhex("51 01"))
                            print("sent 11 01 hard reset")
                        else:
                            client.request(HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
                    except Exception as exc:
                        print("session restore warning:", exc)
    except (ProtocolError, TimeoutError, OSError) as exc:
        print("STOP:", exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
