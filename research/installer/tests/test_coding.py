#!/usr/bin/env python3
"""Tests for the direct EntryNav 1 HUTR coding backend (stdlib unittest).

With F31_CODING_KEYS set the suite uses those keys for the local mock vehicle.
Without it, throwaway 1024-bit test keys (marked test_key) are generated in a
temporary directory.  No key material is committed to the repository and the
real key file is never copied.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import secrets
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import coding  # noqa: E402

VIN = "WBA00000000000000"
CPS = bytes.fromhex("00112233445566")
SEED = bytes.fromhex("0011223344556677")
GATEWAY = "127.0.0.1"
LOCAL_IP = "127.0.0.1"
EXPECTED_STATE_FIELDS = {
    "available", "status", "message", "error", "vin", "backup",
    "hutr", "signature_valid", "verified", "verification",
    "verification_attempts", "restored", "fallback", "updated",
}
WRITE_ORDER = list(coding.CONTENT_DIDS) + [coding.SIG_DID]

_ORIGINAL_KEYS_ENV = os.environ.get(coding.KEY_ENV)
_TEST_TMP: Path | None = None
_TEST_KEYS_PATH: Path | None = None
_TEST_KEYS_RAW: dict | None = None
_DELETE_ENV_ON_TEARDOWN = False


# --------------------------------------------------------------------------- #
# Throwaway test keys (generated per run, never committed)
# --------------------------------------------------------------------------- #
_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)


def _is_probable_prime(number: int, rounds: int = 20) -> bool:
    if number < 2:
        return False
    for prime in _SMALL_PRIMES:
        if number == prime:
            return True
        if number % prime == 0:
            return False
    d = number - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        base = secrets.randbelow(number - 3) + 2
        value = pow(base, d, number)
        if value == 1 or value == number - 1:
            continue
        for _inner in range(s - 1):
            value = pow(value, 2, number)
            if value == number - 1:
                break
        else:
            return False
    return True


def _generate_prime(bits: int, exponent: int = 3) -> int:
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if (candidate - 1) % exponent == 0:
            continue
        if _is_probable_prime(candidate):
            return candidate


def _generate_rsa_pair() -> tuple[int, int, int]:
    exponent = 3
    while True:
        p = _generate_prime(512, exponent)
        q = _generate_prime(512, exponent)
        if p == q:
            continue
        modulus = p * q
        if modulus.bit_length() != 1024:
            continue
        phi = (p - 1) * (q - 1)
        if phi % exponent == 0:
            continue
        return modulus, exponent, pow(exponent, -1, phi)


def _make_test_keys_raw() -> dict:
    pairs = {"l3": _generate_rsa_pair(), "ncd": _generate_rsa_pair()}

    def record(pair: tuple[int, int, int], kind: str) -> dict:
        modulus, exponent, private = pair
        return {
            "btld": "TEST",
            "kind": kind,
            "use": "generated unit test key",
            "scheme": "BMWSigVerify",
            "digest": "md5",
            "test_key": True,
            "public_exponent": exponent,
            "modulus_hex": "%0256x" % modulus,
            "private_exponent_hex": "%0256x" % private,
        }

    return {"l3": record(pairs["l3"], "l3"), "ncd": record(pairs["ncd"], "ncd")}


def setUpModule() -> None:
    global _TEST_TMP, _TEST_KEYS_PATH, _TEST_KEYS_RAW, _DELETE_ENV_ON_TEARDOWN
    _TEST_TMP = Path(tempfile.mkdtemp(prefix="f31-coding-tests-"))
    _TEST_KEYS_RAW = _make_test_keys_raw()
    _TEST_KEYS_PATH = _TEST_TMP / "coding_keys.json"
    _TEST_KEYS_PATH.write_text(json.dumps(_TEST_KEYS_RAW, indent=2) + "\n", encoding="utf-8")
    os.chmod(_TEST_KEYS_PATH, 0o600)
    if os.environ.get(coding.KEY_ENV):
        status = coding.key_status()
        if not status["available"]:
            raise RuntimeError("F31_CODING_KEYS is set but cannot be used: " + status["error"])
    else:
        os.environ[coding.KEY_ENV] = str(_TEST_KEYS_PATH)
        _DELETE_ENV_ON_TEARDOWN = True


def tearDownModule() -> None:
    global _TEST_TMP, _TEST_KEYS_PATH, _TEST_KEYS_RAW
    if _DELETE_ENV_ON_TEARDOWN:
        os.environ.pop(coding.KEY_ENV, None)
    if _TEST_TMP is not None:
        shutil.rmtree(_TEST_TMP, ignore_errors=True)
    _TEST_TMP = None
    _TEST_KEYS_PATH = None
    _TEST_KEYS_RAW = None


def _key_numbers() -> dict[str, tuple[int, int, int]]:
    """Read the active key file into (modulus, e, d) tuples without printing it."""
    path = Path(os.environ[coding.KEY_ENV])
    raw = json.loads(path.read_text(encoding="utf-8"))
    result: dict[str, tuple[int, int, int]] = {}
    for name in ("l3", "ncd"):
        record = raw[name]
        result[name] = (
            int(record["modulus_hex"], 16),
            int(record.get("public_exponent", 3)),
            int(record["private_exponent_hex"], 16),
        )
    return result


def _active_private_hex() -> list[str]:
    raw = json.loads(Path(os.environ[coding.KEY_ENV]).read_text(encoding="utf-8"))
    return [str(raw[name]["private_exponent_hex"]) for name in ("l3", "ncd")]


def _write_temp_keys(raw: dict, name: str) -> Path:
    assert _TEST_TMP is not None
    path = _TEST_TMP / name
    path.write_text(json.dumps(raw), encoding="utf-8")
    os.chmod(path, 0o600)
    return path


# --------------------------------------------------------------------------- #
# Independent signature helpers for the mock vehicle (do not reuse coding.py)
# --------------------------------------------------------------------------- #
def _wordswap32(blob: bytes) -> bytes:
    return b"".join(blob[i - 4:i] for i in range(len(blob), 0, -4))


def _wire_encode(value: int) -> bytes:
    return (32).to_bytes(4, "big") + _wordswap32(value.to_bytes(128, "big"))


def _wire_decode(payload: bytes) -> int:
    value = 0
    for index in range(32):
        limb = int.from_bytes(payload[4 + 4 * index:8 + 4 * index], "big")
        value |= limb << (32 * index)
    return value


def _sign_md5_little(digest: bytes, modulus: int, private: int) -> bytes:
    message = int.from_bytes(digest, "little")
    return _wire_encode(pow(message, private, modulus))


def _verify_wire_independent(payload: bytes, digest: bytes, modulus: int, exponent: int = 3) -> bool:
    if len(payload) != coding.SIGNATURE_LEN:
        return False
    return pow(_wire_decode(payload), exponent, modulus) == int.from_bytes(digest, "little")


def _content(groups: dict[int, bytes]) -> bytes:
    return b"".join(groups[did] for did in coding.CONTENT_DIDS)


def _make_groups(hutr: int = 0, variant: int = 0) -> dict[int, bytes]:
    groups: dict[int, bytes] = {}
    for did in coding.CONTENT_DIDS:
        length = coding.DID_LENGTHS[did]
        groups[did] = bytes((index * 37 + did + variant * 11) & 0xFF for index in range(length))
    group = bytearray(groups[coding.HUTR_DID])
    group[coding.HUTR_OFFSET] = hutr
    groups[coding.HUTR_DID] = bytes(group)
    numbers = _key_numbers()
    modulus, _exponent, private = numbers["ncd"]
    digest = hashlib.md5(_content(groups)).digest()
    groups[coding.SIG_DID] = _sign_md5_little(digest, modulus, private)
    return groups


def _backup_document(groups: dict[int, bytes], cps: bytes = CPS, vin: str = VIN) -> dict:
    return {
        "format": coding.BACKUP_FORMAT,
        "created": "2026-12-27 00:00:00",
        "gateway": GATEWAY,
        "vin": vin,
        "groups": {("%04X" % did): data.hex() for did, data in groups.items()},
        "cps": cps.hex(),
        "signature_valid": True,
    }


def _write_json(path: Path, payload: object) -> Path:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------- #
# Local HSFZ/UDS mock vehicle
# --------------------------------------------------------------------------- #
class MockCar:
    def __init__(
        self,
        groups: dict[int, bytes],
        cps: bytes,
        *,
        vin: str = VIN,
        seed: bytes = SEED,
        reject_routine: bool = False,
        reject_cps: bool = False,
        reject_did: int | None = None,
        short_did: int | None = None,
        nrc22_remaining: int = 0,
        vin_available: bool = True,
        silent: bool = False,
        pending_sids: tuple[int, ...] = (),
        fail_sequence: int | None = None,
        fail_stage: str = "write",
        bad_cps_reads_when_hutr_one: int = 0,
        verify_alt_groups: dict[int, bytes] | None = None,
        verify_alt_when_hutr: int | None = None,
        verify_alt_remaining: int = 0,
        verify_alt_min_sequence: int = 0,
    ) -> None:
        numbers = _key_numbers()
        self.groups = {int(did): bytes(data) for did, data in groups.items()}
        self.cps = bytes(cps)
        self.vin = vin
        self.seed = bytes(seed)
        self.l3_n, self.l3_e, _l3_d = numbers["l3"]
        self.ncd_n, self.ncd_e, _ncd_d = numbers["ncd"]
        self.reject_routine = bool(reject_routine)
        self.reject_cps = bool(reject_cps)
        self.reject_did = reject_did
        self.short_did = short_did
        self.nrc22_remaining = int(nrc22_remaining)
        self.vin_available = bool(vin_available)
        self.silent = bool(silent)
        self.pending_sids = set(pending_sids)
        self.fail_sequence = None if fail_sequence is None else int(fail_sequence)
        self.fail_stage = str(fail_stage)
        self.bad_cps_reads_when_hutr_one = int(bad_cps_reads_when_hutr_one)
        self.verify_alt_groups = (
            {int(did): bytes(data) for did, data in verify_alt_groups.items()}
            if verify_alt_groups is not None
            else None
        )
        self.verify_alt_when_hutr = verify_alt_when_hutr
        self.verify_alt_remaining = int(verify_alt_remaining)
        self.verify_alt_min_sequence = int(verify_alt_min_sequence)
        self.lock = threading.RLock()
        self.session = 0x01
        self.level = 0
        self.state = 1
        self.tester_id = bytes(4)
        self.requests: list[bytes] = []
        self.read_dids: list[int] = []
        self.written_dids: list[int] = []
        self.cps_write_values: list[bytes] = []
        self.routine_checks = 0
        self.reset_seen = 0
        self.session_41_count = 0
        self.sequence_count = 0
        self.cps_write_sequences: list[int] = []
        self.committed = False

    @staticmethod
    def _nrc(req: bytes, code: int) -> bytes:
        return bytes((0x7F, req[0], code))

    def handle(self, req: bytes) -> bytes:
        if not req:
            raise RuntimeError("empty UDS request")
        self.requests.append(bytes(req))
        handlers = {
            0x10: self._session,
            0x11: self._reset,
            0x22: self._read,
            0x27: self._security,
            0x2E: self._write,
            0x31: self._routine,
        }
        handler = handlers.get(req[0])
        if handler is None:
            return self._nrc(req, 0x11)
        return handler(req)

    def _session(self, req: bytes) -> bytes:
        if len(req) != 2:
            return self._nrc(req, 0x13)
        subfunction = req[1]
        if subfunction == 0x03:
            self.session = 0x03
            return b"\x50\x03\x00\x32\x01\xF4"
        if subfunction == 0x41:
            self.session_41_count += 1
            if self.nrc22_remaining > 0:
                self.nrc22_remaining -= 1
                return self._nrc(req, 0x22)
            if self.session != 0x03 or self.state != 1:
                return self._nrc(req, 0x22)
            self.session = 0x41
            self.state = 2
            self.sequence_count += 1
            return b"\x50\x41"
        return self._nrc(req, 0x12)

    def _reset(self, req: bytes) -> bytes:
        if req != b"\x11\x01":
            return self._nrc(req, 0x13)
        self.reset_seen += 1
        self.session = 0x01
        self.level = 0
        self.state = 1
        return b"\x51\x01"

    def _read(self, req: bytes) -> bytes:
        if len(req) != 3:
            return self._nrc(req, 0x13)
        did = int.from_bytes(req[1:3], "big")
        if did == 0xF190:
            if not self.vin_available:
                return self._nrc(req, 0x31)
            return b"\x62\xF1\x90" + self.vin.encode("ascii")
        actual_hutr = self.groups[coding.HUTR_DID][coding.HUTR_OFFSET]
        alt_active = (
            self.verify_alt_groups is not None
            and self.verify_alt_remaining > 0
            and self.sequence_count >= self.verify_alt_min_sequence
            and (self.verify_alt_when_hutr is None or actual_hutr == self.verify_alt_when_hutr)
        )
        if did == coding.CPS_DID:
            data = self.cps
            if actual_hutr == 1 and self.bad_cps_reads_when_hutr_one > 0:
                self.bad_cps_reads_when_hutr_one -= 1
                if data:
                    data = bytes((data[0] ^ 0x5A,)) + data[1:]
            if alt_active:
                self.verify_alt_remaining -= 1
        elif did in self.groups:
            if alt_active and self.verify_alt_groups is not None and did in self.verify_alt_groups:
                data = self.verify_alt_groups[did]
            else:
                data = self.groups[did]
        else:
            return self._nrc(req, 0x31)
        if self.short_did == did and data:
            data = data[:-1]
        self.read_dids.append(did)
        return bytes((0x62, did >> 8, did & 0xFF)) + data

    def _security(self, req: bytes) -> bytes:
        if self.session != 0x41:
            return self._nrc(req, 0x7F)
        if len(req) < 2:
            return self._nrc(req, 0x13)
        level = req[1]
        if level == 0x01:
            if len(req) != 6:
                return self._nrc(req, 0x13)
            self.tester_id = bytes(req[2:6])
            return b"\x67\x01" + self.seed
        if level == 0x02:
            if len(req) != 2 + coding.SIGNATURE_LEN:
                return self._nrc(req, 0x13)
            digest = hashlib.md5(
                self.tester_id + coding.BTLD_ID.to_bytes(4, "big") + self.seed
            ).digest()
            if not _verify_wire_independent(req[2:], digest, self.l3_n, self.l3_e):
                return self._nrc(req, 0x35)
            self.level = 1
            return b"\x67\x02"
        return self._nrc(req, 0x12)

    def _write(self, req: bytes) -> bytes:
        if self.level != 1:
            return self._nrc(req, 0x33)
        if len(req) < 4:
            return self._nrc(req, 0x13)
        did = int.from_bytes(req[1:3], "big")
        data = bytes(req[3:])
        if did == coding.CPS_DID:
            if (
                self.reject_cps
                or (self.fail_sequence == self.sequence_count and self.fail_stage == "cps")
                or self.state != 5
            ):
                return self._nrc(req, 0x22)
            if len(data) != coding.DID_LENGTHS[coding.CPS_DID]:
                return self._nrc(req, 0x13)
            self.cps = data
            self.cps_write_values.append(data)
            self.cps_write_sequences.append(self.sequence_count)
            self.committed = True
            self.state = 0
            return b"\x6E\x37\xFE"
        if did not in coding.CONTENT_DIDS and did != coding.SIG_DID:
            return self._nrc(req, 0x31)
        if self.fail_sequence == self.sequence_count and self.fail_stage == "write":
            return self._nrc(req, 0x22)
        if self.reject_did == did:
            return self._nrc(req, 0x22)
        if self.state == 2:
            self.state = 3
        elif self.state != 3:
            return self._nrc(req, 0x22)
        if len(data) != coding.DID_LENGTHS[did]:
            return self._nrc(req, 0x13)
        self.groups[did] = data
        self.written_dids.append(did)
        return bytes((0x6E, did >> 8, did & 0xFF))

    def _routine(self, req: bytes) -> bytes:
        if self.level != 1:
            return self._nrc(req, 0x33)
        if req != b"\x31\x01\x0F\x01":
            return self._nrc(req, 0x31)
        if self.state != 3:
            return self._nrc(req, 0x22)
        self.routine_checks += 1
        if self.fail_sequence == self.sequence_count and self.fail_stage == "check":
            return b"\x71\x01\x0F\x01\x01"
        digest = hashlib.md5(_content(self.groups)).digest()
        valid = _verify_wire_independent(self.groups[coding.SIG_DID], digest, self.ncd_n, self.ncd_e)
        if not valid or self.reject_routine:
            return b"\x71\x01\x0F\x01\x01"
        self.state = 5
        return b"\x71\x01\x0F\x01\x00"


class MockHsfzServer:
    def __init__(self, car: MockCar) -> None:
        self.car = car
        self.errors: list[str] = []
        self.ack_sent = 0
        self.echo_sent = 0
        self.pending_sent = 0
        self._stop = threading.Event()
        self._listener_lock = threading.Lock()
        self._paused = False
        self._sock: socket.socket | None = self._make_listener(0)
        self.port = self._sock.getsockname()[1]
        self._conns: list[socket.socket] = []
        self._thread = threading.Thread(target=self._serve, name="mock-hsfz", daemon=True)

    @staticmethod
    def _make_listener(port: int) -> socket.socket:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", port))
        sock.listen(5)
        sock.settimeout(0.1)
        return sock

    def pause_listening(self) -> None:
        """Close the listening socket so clients get a real connection refusal."""
        with self._listener_lock:
            if self._paused:
                return
            self._paused = True
            sock, self._sock = self._sock, None
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass

    def resume_listening(self) -> None:
        with self._listener_lock:
            if not self._paused:
                return
        deadline = time.monotonic() + 2.0
        last_error: OSError | None = None
        while time.monotonic() < deadline:
            try:
                sock = self._make_listener(self.port)
            except OSError as exc:
                last_error = exc
                time.sleep(0.01)
                continue
            with self._listener_lock:
                if self._stop.is_set() or not self._paused:
                    try:
                        sock.close()
                    except OSError:
                        pass
                    return
                self._sock = sock
                self._paused = False
            return
        raise OSError("could not reopen mock listener on port %d: %s" % (self.port, last_error))

    def start(self) -> "MockHsfzServer":
        self._thread.start()
        return self

    def __enter__(self) -> "MockHsfzServer":
        return self.start()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()

    def stop(self) -> None:
        self._stop.set()
        with self._listener_lock:
            sock, self._sock = self._sock, None
            self._paused = False
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass
        for conn in list(self._conns):
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                conn.close()
            except OSError:
                pass
        self._thread.join(timeout=2.0)

    def _serve(self) -> None:
        try:
            while not self._stop.is_set():
                with self._listener_lock:
                    sock = self._sock
                if sock is None:
                    time.sleep(0.01)
                    continue
                try:
                    conn, _address = sock.accept()
                except socket.timeout:
                    continue
                except OSError:
                    time.sleep(0.01)
                    continue
                self._conns.append(conn)
                try:
                    self._handle_connection(conn)
                except (EOFError, ConnectionError):
                    pass
                except Exception as exc:  # pragma: no cover - only on client mistakes
                    self.errors.append("%s: %s" % (type(exc).__name__, exc))
                finally:
                    try:
                        conn.close()
                    except OSError:
                        pass
                    if conn in self._conns:
                        self._conns.remove(conn)
        except Exception as exc:  # pragma: no cover
            self.errors.append("serve: %s: %s" % (type(exc).__name__, exc))

    def _handle_connection(self, conn: socket.socket) -> None:
        conn.settimeout(0.1)
        try:
            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        buffer = bytearray()
        while not self._stop.is_set():
            try:
                chunk = conn.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                return
            if not chunk:
                return
            buffer.extend(chunk)
            while True:
                if len(buffer) < 6:
                    break
                length, control = struct.unpack(">IH", bytes(buffer[:6]))
                if length < 2 or length > 65535:
                    raise RuntimeError("invalid HSFZ length %d" % length)
                if len(buffer) < 6 + length:
                    break
                body = bytes(buffer[6:6 + length])
                del buffer[:6 + length]
                if self._handle_frame(conn, control, body):
                    return

    def _handle_frame(self, conn: socket.socket, control: int, body: bytes) -> bool:
        if control != coding.CTRL_DIAG:
            return False
        source, target = body[0], body[1]
        req = body[2:]
        if source != coding.TESTER_ADDRESS or target != coding.HU_ADDRESS:
            raise RuntimeError("unexpected HSFZ addressing 0x%02X -> 0x%02X" % (source, target))
        if not req:
            return False
        with self.car.lock:
            if self.car.silent:
                self.car.requests.append(bytes(req))
                return False
            response = self.car.handle(req)
            pending = req[0] in self.car.pending_sids
            if pending:
                self.car.pending_sids.discard(req[0])
        # A harmless ACK frame before the diagnostic answers tests the skip path.
        self._send_frame(conn, coding.CTRL_ACK, b"")
        self.ack_sent += 1
        echo_body = bytes((coding.TESTER_ADDRESS, coding.HU_ADDRESS)) + req
        self._send_frame(conn, coding.CTRL_DIAG, echo_body)
        self.echo_sent += 1
        if pending:
            pending_body = bytes((coding.HU_ADDRESS, coding.TESTER_ADDRESS, 0x7F, req[0], 0x78))
            self._send_frame(conn, coding.CTRL_DIAG, pending_body)
            self.pending_sent += 1
            time.sleep(0.01)
        response_body = bytes((coding.HU_ADDRESS, coding.TESTER_ADDRESS)) + response
        self._send_frame(conn, coding.CTRL_DIAG, response_body, fragment=True)
        return req == b"\x11\x01"

    @staticmethod
    def _send_frame(conn: socket.socket, control: int, body: bytes, *, fragment: bool = False) -> None:
        frame = struct.pack(">IH", len(body), control) + body
        if fragment and len(frame) > 96:
            for index in range(0, len(frame), 23):
                conn.sendall(frame[index:index + 23])
                time.sleep(0.001)
            return
        conn.sendall(frame)


@contextmanager
def _mock_server(car: MockCar):
    server = MockHsfzServer(car)
    server.start()
    try:
        with mock.patch.object(coding, "DEFAULT_TCP_PORT", server.port):
            yield server
    finally:
        server.stop()


# --------------------------------------------------------------------------- #
# Key handling and idle state
# --------------------------------------------------------------------------- #
class KeyStatusTests(unittest.TestCase):
    def test_empty_state_fields_and_availability(self) -> None:
        state = coding.empty_state()
        self.assertEqual(set(state), EXPECTED_STATE_FIELDS)
        self.assertEqual(state["status"], "idle")
        self.assertTrue(state["available"])
        self.assertEqual(state["error"], "")
        self.assertEqual(state["message"], "")
        self.assertEqual(state["vin"], "")
        self.assertEqual(state["backup"], "")
        self.assertIsNone(state["hutr"])
        self.assertFalse(state["signature_valid"])
        self.assertFalse(state["verified"])
        self.assertEqual(state["verification"], "")
        self.assertEqual(state["verification_attempts"], 0)
        self.assertFalse(state["restored"])
        self.assertEqual(state["fallback"], "")
        self.assertEqual(state["updated"], "")

        missing = str(Path(tempfile.gettempdir()) / "f31-no-such-coding-keys.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: missing}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("not found", status["error"])
            self.assertFalse(coding.empty_state()["available"])

    def test_import_does_not_raise_without_keys(self) -> None:
        missing = str(Path(tempfile.gettempdir()) / "f31-no-such-coding-keys.json")
        env = dict(os.environ)
        env[coding.KEY_ENV] = missing
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import json, coding; print(json.dumps(coding.empty_state()))"],
            cwd=str(HERE),
            env=env,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(payload["status"], "idle")
        self.assertFalse(payload["available"])

    def test_key_path_env_override_and_default(self) -> None:
        with mock.patch.dict(os.environ, {coding.KEY_ENV: "/tmp/f31-keys.json"}):
            self.assertEqual(coding._key_path(), Path("/tmp/f31-keys.json"))
        with tempfile.TemporaryDirectory(prefix="f31-here-") as tmp:
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop(coding.KEY_ENV, None)
                with mock.patch.object(coding, "HERE", Path(tmp)):
                    self.assertEqual(coding._key_path(), Path(tmp) / coding.KEY_FILENAME)
                    shutil.copy2(_TEST_KEYS_PATH, Path(tmp) / coding.KEY_FILENAME)
                    self.assertTrue(coding.key_status()["available"])
                with mock.patch.dict(os.environ, {coding.KEY_ENV: "/tmp/f31-missing-keys.json"}):
                    with mock.patch.object(coding, "HERE", Path(tmp)):
                        self.assertFalse(coding.key_status()["available"])

    def test_generated_test_keys_are_accepted(self) -> None:
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(_TEST_KEYS_PATH)}):
            self.assertEqual(coding.key_status(), {"available": True, "error": ""})
            l3, ncd = coding._load_keys()
            for key in (l3, ncd):
                self.assertEqual(key.bits, 1024)
                self.assertEqual(key.public_exponent, 3)
                self.assertIsNotNone(key.private_exponent)

    def test_minimal_generated_keys_without_metadata_are_accepted(self) -> None:
        raw = copy.deepcopy(_TEST_KEYS_RAW)
        for name in ("l3", "ncd"):
            raw[name].pop("btld", None)
            raw[name].pop("test_key", None)
        path = _write_temp_keys(raw, "coding_keys_minimal.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            self.assertEqual(coding.key_status(), {"available": True, "error": ""})

    def test_wrong_size_exponent_and_private_key_are_rejected(self) -> None:
        raw = copy.deepcopy(_TEST_KEYS_RAW)
        private_hex = raw["l3"]["private_exponent_hex"]
        cases: list[tuple[str, dict, str]] = []

        bad_exponent = copy.deepcopy(raw)
        bad_exponent["l3"]["public_exponent"] = 65537
        cases.append(("exponent", bad_exponent, "exponent 3"))

        short_key = copy.deepcopy(raw)
        short_key["l3"]["modulus_hex"] = "f" * 128
        cases.append(("size", short_key, "1024-bit"))

        missing_private = copy.deepcopy(raw)
        missing_private["l3"].pop("private_exponent_hex")
        cases.append(("private", missing_private, "private_exponent_hex"))

        wrong_private = copy.deepcopy(raw)
        wrong_private["l3"]["private_exponent_hex"] = "%0256x" % (int(private_hex, 16) ^ 1)
        cases.append(("mismatch", wrong_private, "private exponent does not match"))

        for label, variant, expected in cases:
            path = _write_temp_keys(variant, "coding_keys_bad_%s.json" % label)
            with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
                status = coding.key_status()
                self.assertFalse(status["available"], label)
                self.assertIn(expected, status["error"], label)
                self.assertFalse(private_hex in status["error"], "key error leaked private material")

    def test_invalid_json_and_shape_are_rejected(self) -> None:
        assert _TEST_TMP is not None
        bad_json = _TEST_TMP / "coding_keys_invalid.json"
        bad_json.write_text("{not json", encoding="utf-8")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(bad_json)}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("not valid JSON", status["error"])

        bad_utf8 = _TEST_TMP / "coding_keys_bad_utf8.json"
        bad_utf8.write_bytes(b"\xff\xfe not utf-8")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(bad_utf8)}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("cannot be read", status["error"])

        no_ncd = copy.deepcopy(_TEST_KEYS_RAW)
        no_ncd.pop("ncd")
        path = _write_temp_keys(no_ncd, "coding_keys_no_ncd.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("'ncd'", status["error"])

        path = _write_temp_keys([], "coding_keys_list.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            self.assertFalse(coding.key_status()["available"])

    def test_btld_modulus_pin_and_test_key_marker(self) -> None:
        claimed = copy.deepcopy(_TEST_KEYS_RAW)
        for name in ("l3", "ncd"):
            claimed[name]["test_key"] = False
            claimed[name]["btld"] = "00001ABA"
        path = _write_temp_keys(claimed, "coding_keys_bad_pin.json")
        private_hex = claimed["l3"]["private_exponent_hex"]
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("modulus does not match BTLD 00001ABA", status["error"])
            self.assertFalse(private_hex in status["error"], "key error leaked private material")

        marked_test = copy.deepcopy(_TEST_KEYS_RAW)
        for name in ("l3", "ncd"):
            marked_test[name]["test_key"] = True
            marked_test[name]["btld"] = "00001ABA"
        path = _write_temp_keys(marked_test, "coding_keys_marked_test.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            self.assertEqual(coding.key_status(), {"available": True, "error": ""})

        wrong_btld = copy.deepcopy(_TEST_KEYS_RAW)
        for name in ("l3", "ncd"):
            wrong_btld[name]["test_key"] = False
            wrong_btld[name]["btld"] = "00001ABC"
        path = _write_temp_keys(wrong_btld, "coding_keys_wrong_btld.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: str(path)}):
            status = coding.key_status()
            self.assertFalse(status["available"])
            self.assertIn("BTLD 00001ABC", status["error"])

    def test_real_btld_keys_pass_the_pin_when_configured(self) -> None:
        if not _ORIGINAL_KEYS_ENV:
            self.skipTest("F31_CODING_KEYS was not set; generated test keys are active")
        if not coding.key_status()["available"]:
            self.skipTest("F31_CODING_KEYS is not usable")
        raw = json.loads(Path(_ORIGINAL_KEYS_ENV).read_text(encoding="utf-8"))
        l3, ncd = coding._load_keys()
        if str(raw["l3"].get("btld", "")).strip().upper() == "00001ABA":
            self.assertEqual(l3.modulus, int(coding.EXPECTED_MODULUS_HEX[0], 16))
        if str(raw["ncd"].get("btld", "")).strip().upper() == "00001ABA":
            self.assertEqual(ncd.modulus, int(coding.EXPECTED_MODULUS_HEX[4], 16))

    def test_missing_keys_fail_before_connecting(self) -> None:
        missing = str(Path(tempfile.gettempdir()) / "f31-no-such-coding-keys.json")
        with mock.patch.dict(os.environ, {coding.KEY_ENV: missing}):
            with self.assertRaises(coding.CodingError) as raised:
                coding.code_hutr(GATEWAY, LOCAL_IP, Path(tempfile.gettempdir()) / "f31-unused", timeout=1.0)
            self.assertIn("not found", str(raised.exception))
            with self.assertRaises(coding.CodingError):
                coding.restore_backup(
                    Path(tempfile.gettempdir()) / "f31-unused-backup.json",
                    GATEWAY,
                    LOCAL_IP,
                    timeout=1.0,
                )


# --------------------------------------------------------------------------- #
# Signing math
# --------------------------------------------------------------------------- #
class SignatureMathTests(unittest.TestCase):
    def test_ncd_signature_wire_roundtrip(self) -> None:
        l3, ncd = coding._load_keys()
        content = bytes((index * 73 + 19) & 0xFF for index in range(coding.CONTENT_LEN))
        digest = hashlib.md5(content).digest()
        signature = coding.sign_ncd(content, ncd)
        self.assertEqual(len(signature), 132)
        self.assertEqual(int.from_bytes(signature[:4], "big"), 32)
        self.assertEqual(signature, _sign_md5_little(digest, ncd.modulus, ncd.private_exponent))
        value = coding.decode_signature(signature)
        self.assertEqual(pow(value, 3, ncd.modulus), int.from_bytes(digest, "little"))
        self.assertNotEqual(pow(value, 3, ncd.modulus), int.from_bytes(digest, "big"))
        self.assertTrue(coding.verify_wire(signature, digest, ncd))
        self.assertTrue(_verify_wire_independent(signature, digest, ncd.modulus, ncd.public_exponent))
        self.assertFalse(coding.verify_wire(signature, hashlib.md5(content[:-1] + b"\x00").digest(), ncd))
        self.assertFalse(coding.verify_wire(signature, digest, l3))

    def test_l3_signature_binds_tester_id_and_btld(self) -> None:
        l3, ncd = coding._load_keys()
        seed = bytes.fromhex("0011223344556677")
        digest = coding.l3_digest(seed, 0)
        signature = coding.sign_l3(seed, l3, 0)
        self.assertEqual(len(signature), 132)
        self.assertTrue(coding.verify_wire(signature, digest, l3))
        self.assertFalse(coding.verify_wire(signature, coding.l3_digest(seed, 1), l3))
        self.assertFalse(coding.verify_wire(signature, digest, ncd))
        with self.assertRaises(coding.CodingError):
            coding.l3_digest(b"short")

    def test_verify_rejects_malformed_signature_blocks(self) -> None:
        digest = hashlib.md5(b"x" * coding.CONTENT_LEN).digest()
        _l3, ncd = coding._load_keys()
        self.assertFalse(coding.verify_wire(b"", digest, ncd))
        self.assertFalse(coding.verify_wire(b"\x00" * 131, digest, ncd))
        bad_count = (31).to_bytes(4, "big") + b"\x00" * 128
        self.assertFalse(coding.verify_wire(bad_count, digest, ncd))
        with self.assertRaises(coding.CodingError):
            coding.decode_signature(b"\x00" * 132)
        with self.assertRaises(coding.CodingError):
            coding.ncd_digest(b"x" * (coding.CONTENT_LEN - 1))


# --------------------------------------------------------------------------- #
# Transport basics
# --------------------------------------------------------------------------- #
class TransportTests(unittest.TestCase):
    def test_source_address_and_timeout_are_passed(self) -> None:
        client = coding._GatewayClient("192.0.2.10", local_ip="203.0.113.253", timeout=1.25)
        with mock.patch.object(coding.socket, "create_connection", side_effect=OSError("denied")) as patched:
            with self.assertRaises(coding.CodingError):
                client.connect()
        args, kwargs = patched.call_args
        self.assertEqual(args, (("192.0.2.10", 6801),))
        self.assertEqual(kwargs["timeout"], 1.25)
        self.assertEqual(kwargs["source_address"], ("203.0.113.253", 0))

    def test_argument_validation(self) -> None:
        with self.assertRaises(coding.CodingError):
            coding._validate_connection_args("", "127.0.0.1", 8.0)
        with self.assertRaises(coding.CodingError):
            coding._validate_connection_args("127.0.0.1", "127.0.0.1", 0)
        with self.assertRaises(coding.CodingError):
            coding._validate_connection_args("127.0.0.1", None, 8.0)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- #
# Mock vehicle scenarios
# --------------------------------------------------------------------------- #
class MockCodingTests(unittest.TestCase):
    def _assert_finished_state(self, state: dict, expected_status: str) -> None:
        self.assertEqual(set(state), EXPECTED_STATE_FIELDS)
        self.assertEqual(state["status"], expected_status)
        self.assertTrue(state["available"])
        self.assertEqual(state["error"], "")
        self.assertTrue(state["message"])
        self.assertTrue(state["updated"])
        self.assertTrue(state["signature_valid"])
        self.assertIsInstance(state["verified"], bool)
        self.assertIsInstance(state["verification"], str)
        self.assertIsInstance(state["verification_attempts"], int)
        self.assertIsInstance(state["restored"], bool)
        self.assertIsInstance(state["fallback"], str)

    def test_read_backup_already_hybrid(self) -> None:
        original = _make_groups(hutr=1)
        car = MockCar(original, CPS)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            progress: list[str] = []
            with _mock_server(car) as server:
                state = coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=2.0, progress=progress.append)
            self._assert_finished_state(state, "already_hybrid")
            self.assertEqual(state["hutr"], 1)
            self.assertEqual(state["vin"], VIN)
            self.assertIn("already", state["message"])
            self.assertTrue(state["verified"])
            self.assertEqual(state["verification_attempts"], 0)
            self.assertFalse(state["restored"])
            self.assertEqual(state["fallback"], "")
            self.assertIn("existing coding verified", state["verification"])
            self.assertIn("HUTR=0x01", state["verification"])
            self.assertTrue(progress)
            backup_path = Path(state["backup"])
            self.assertTrue(backup_path.is_file())
            self.assertEqual(backup_path.parent, backup_dir)
            self.assertEqual(stat.S_IMODE(backup_path.stat().st_mode), 0o600)
            document = json.loads(backup_path.read_text(encoding="utf-8"))
            self.assertEqual(
                set(document),
                {"format", "created", "gateway", "vin", "groups", "cps", "signature_valid"},
            )
            self.assertEqual(document["format"], coding.BACKUP_FORMAT)
            self.assertEqual(document["gateway"], GATEWAY)
            self.assertEqual(document["vin"], VIN)
            self.assertEqual(document["cps"], CPS.hex())
            self.assertTrue(document["signature_valid"])
            self.assertTrue(document["created"])
            self.assertEqual(
                document["groups"],
                {("%04X" % did): data.hex() for did, data in original.items()},
            )
            self.assertEqual(bytes.fromhex(document["groups"]["3004"])[coding.HUTR_OFFSET], 1)
            self.assertEqual(car.written_dids, [])
            self.assertEqual(car.cps_write_values, [])
            self.assertEqual(car.reset_seen, 0)
            self.assertFalse(car.committed)
            self.assertEqual(
                car.read_dids,
                list(coding.CONTENT_DIDS) + [coding.SIG_DID, coding.CPS_DID],
            )
            self.assertGreater(server.ack_sent, 0)
            self.assertGreater(server.echo_sent, 0)
            self.assertEqual(server.errors, [])

    def test_read_vin_is_best_effort(self) -> None:
        original = _make_groups(hutr=1)
        car = MockCar(original, CPS, vin_available=False)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car):
                state = coding.code_hutr(GATEWAY, LOCAL_IP, Path(tmp) / "backups", timeout=2.0)
            self.assertEqual(state["status"], "already_hybrid")
            self.assertEqual(state["vin"], "")
            self.assertTrue(Path(state["backup"]).is_file())

    def test_full_coding_writes_hutr_signature_and_cps(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, nrc22_remaining=1, pending_sids=(0x2E,))
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            progress: list[str] = []
            with _mock_server(car) as server:
                with mock.patch.object(coding, "SESSION_RETRY_DELAY", 0.01):
                    state = coding.code_hutr(
                        GATEWAY, LOCAL_IP, backup_dir, timeout=2.0, progress=progress.append
                    )
            self._assert_finished_state(state, "done")
            self.assertEqual(state["hutr"], 1)
            self.assertEqual(state["vin"], VIN)
            self.assertIn("HUTR=1", state["message"])
            self.assertTrue(state["verified"])
            self.assertEqual(state["verification_attempts"], 1)
            self.assertFalse(state["restored"])
            self.assertEqual(state["fallback"], "")
            self.assertIn("passed on test 1", state["verification"])
            self.assertIn("full data matches", state["verification"])
            backup_path = Path(state["backup"])
            self.assertTrue(backup_path.is_file())
            self.assertEqual(stat.S_IMODE(backup_path.stat().st_mode), 0o600)
            backup_text = backup_path.read_text(encoding="utf-8")
            document = json.loads(backup_text)
            self.assertEqual(
                set(document),
                {"format", "created", "gateway", "vin", "groups", "cps", "signature_valid"},
            )
            self.assertEqual(document["format"], coding.BACKUP_FORMAT)
            self.assertEqual(document["gateway"], GATEWAY)
            self.assertEqual(document["vin"], VIN)
            self.assertEqual(document["cps"], CPS.hex())
            self.assertTrue(document["signature_valid"])
            self.assertEqual(
                document["groups"],
                {("%04X" % did): data.hex() for did, data in original.items()},
            )
            for private_hex in _active_private_hex():
                self.assertFalse(private_hex in backup_text, "backup must not contain private key material")

            # Vehicle state after coding.
            self.assertEqual(car.groups[coding.HUTR_DID][coding.HUTR_OFFSET], 1)
            for did in coding.CONTENT_DIDS:
                if did != coding.HUTR_DID:
                    self.assertEqual(car.groups[did], original[did])
            self.assertEqual(
                car.groups[coding.HUTR_DID][:coding.HUTR_OFFSET],
                original[coding.HUTR_DID][:coding.HUTR_OFFSET],
            )
            self.assertEqual(
                car.groups[coding.HUTR_DID][coding.HUTR_OFFSET + 1:],
                original[coding.HUTR_DID][coding.HUTR_OFFSET + 1:],
            )
            self.assertNotEqual(car.groups[coding.SIG_DID], original[coding.SIG_DID])
            digest = hashlib.md5(_content(car.groups)).digest()
            self.assertTrue(
                _verify_wire_independent(car.groups[coding.SIG_DID], digest, car.ncd_n, car.ncd_e)
            )
            self.assertEqual(car.written_dids, WRITE_ORDER)
            self.assertEqual(car.cps_write_values, [CPS])
            self.assertEqual(car.cps_write_sequences, [1])
            self.assertEqual(car.sequence_count, 1)
            self.assertTrue(car.committed)
            self.assertGreaterEqual(car.reset_seen, 1)
            self.assertEqual(car.session, 0x01)
            self.assertEqual(car.level, 0)
            self.assertEqual(car.tester_id, b"\x00\x00\x00\x00")
            self.assertEqual(car.routine_checks, 1)
            self.assertGreaterEqual(car.session_41_count, 2)
            self.assertEqual(server.pending_sent, 1)
            self.assertGreater(server.ack_sent, 0)
            self.assertGreater(server.echo_sent, 0)
            self.assertEqual(server.errors, [])
            self.assertTrue(any("CPS" in item for item in progress))
            self.assertTrue(any("HUTR" in item for item in progress))

            # Large write payload: 2E 30 00 + 152 data bytes = 155 bytes.
            writes_3000 = [
                payload for payload in car.requests
                if len(payload) >= 3 and payload[0] == 0x2E and payload[1:3] == b"\x30\x00"
            ]
            self.assertEqual(len(writes_3000), 1)
            self.assertEqual(len(writes_3000[0]), 155)
            # Default keeps the optional pre-CPS readback off; the only extra
            # reads are the post-write verification reads.
            for did in list(coding.CONTENT_DIDS) + [coding.SIG_DID]:
                self.assertEqual(car.read_dids.count(did), 2, "unexpected readback for 0x%04X" % did)
            self.assertEqual(car.read_dids.count(coding.CPS_DID), 2)

    def test_optional_readback(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car):
                state = coding.code_hutr(
                    GATEWAY, LOCAL_IP, Path(tmp) / "backups", timeout=2.0, verify_readback=True
                )
            self._assert_finished_state(state, "done")
            self.assertTrue(state["verified"])
            self.assertEqual(state["verification_attempts"], 1)
            self.assertFalse(state["restored"])
            self.assertEqual(car.written_dids, WRITE_ORDER)
            for did in list(coding.CONTENT_DIDS) + [coding.SIG_DID]:
                self.assertEqual(car.read_dids.count(did), 3)
            self.assertEqual(car.read_dids.count(coding.CPS_DID), 2)

    def test_invalid_existing_signature_aborts(self) -> None:
        original = _make_groups(hutr=0)
        signature = bytearray(original[coding.SIG_DID])
        signature[0] ^= 0xFF
        original[coding.SIG_DID] = bytes(signature)
        car = MockCar(original, CPS)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=2.0)
            self.assertIn("signature", str(raised.exception).lower())
            self.assertEqual(car.written_dids, [])
            self.assertEqual(car.cps_write_values, [])
            self.assertEqual(car.reset_seen, 0)
            self.assertFalse(car.committed)
            self.assertFalse(any(payload[:1] == b"\x2E" for payload in car.requests))
            self.assertFalse(backup_dir.exists() and any(backup_dir.iterdir()))
            self.assertEqual(server.errors, [])

    def test_unexpected_did_length_aborts(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, short_did=0x3001)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=2.0)
            self.assertIn("0x3001", str(raised.exception))
            self.assertEqual(car.written_dids, [])
            self.assertEqual(car.cps_write_values, [])
            self.assertEqual(car.reset_seen, 0)
            self.assertFalse(car.committed)
            self.assertFalse(any(payload[:1] == b"\x2E" for payload in car.requests))
            self.assertFalse(backup_dir.exists() and any(backup_dir.iterdir()))
            self.assertEqual(server.errors, [])

    def test_rejected_signature_check_prevents_cps_and_resets(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, reject_routine=True)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=2.0)
            text = str(raised.exception)
            self.assertIn("signature check", text.lower())
            self.assertIn("automatic restore", text.lower())
            self.assertIn("may not be back on the original coding", text)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_values, [])
            self.assertEqual(car.cps_write_sequences, [])
            self.assertFalse(car.committed)
            self.assertEqual(car.cps, CPS)
            self.assertGreaterEqual(car.reset_seen, 2)
            self.assertEqual(car.routine_checks, 2)
            self.assertEqual(car.session, 0x01)
            self.assertFalse(
                any(payload[:3] == b"\x2E\x37\xFE" for payload in car.requests),
                "CPS must not even be requested when the signature check fails",
            )
            self.assertTrue(any(backup_dir.iterdir()))
            state = getattr(raised.exception, "state", None)
            self.assertIsNotNone(state)
            self.assertEqual(set(state), EXPECTED_STATE_FIELDS)
            self.assertEqual(state["status"], "error")
            self.assertFalse(state["verified"])
            self.assertFalse(state["restored"])
            self.assertEqual(state["verification_attempts"], 0)
            self.assertTrue(state["fallback"].startswith("restore failed"))
            self.assertIsNone(state["hutr"])
            backup_path = Path(state["backup"])
            self.assertTrue(backup_path.is_file())
            self.assertIn(str(backup_path), text)
            self.assertEqual(server.errors, [])

    def test_rejected_cps_write_prevents_commit_and_resets(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, reject_cps=True)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(GATEWAY, LOCAL_IP, Path(tmp) / "backups", timeout=2.0)
            text = str(raised.exception)
            self.assertIn("NRC 0x22", text)
            self.assertIn("automatic restore", text.lower())
            self.assertIn("may not be back on the original coding", text)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_values, [])
            self.assertEqual(car.cps_write_sequences, [])
            self.assertFalse(car.committed)
            self.assertEqual(car.cps, CPS)
            self.assertGreaterEqual(car.reset_seen, 2)
            self.assertEqual(car.routine_checks, 2)
            state = getattr(raised.exception, "state", None)
            self.assertIsNotNone(state)
            self.assertFalse(state["restored"])
            self.assertEqual(state["verification_attempts"], 0)
            self.assertIsNone(state["hutr"])
            backup_path = Path(state["backup"])
            self.assertIn(str(backup_path), text)
            self.assertEqual(server.errors, [])

    def test_first_verification_full_data_mismatch_second_passes_without_rewrite(self) -> None:
        original = _make_groups(hutr=0)
        alternate = _make_groups(hutr=1, variant=1)
        car = MockCar(
            original,
            CPS,
            verify_alt_groups=alternate,
            verify_alt_when_hutr=1,
            verify_alt_remaining=1,
        )
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                state = coding.code_hutr(
                    GATEWAY,
                    LOCAL_IP,
                    Path(tmp) / "backups",
                    timeout=2.0,
                    verify_timeout=1.0,
                    verify_retry_delay=0.01,
                )
            self._assert_finished_state(state, "done")
            self.assertTrue(state["verified"])
            self.assertEqual(state["verification_attempts"], 2)
            self.assertFalse(state["restored"])
            self.assertEqual(state["fallback"], "")
            self.assertIn("passed on test 2", state["verification"])
            self.assertIn("DID 0x3000", state["verification"])
            self.assertEqual(car.written_dids, WRITE_ORDER)
            self.assertEqual(car.cps_write_values, [CPS])
            self.assertEqual(car.cps_write_sequences, [1])
            self.assertEqual(car.sequence_count, 1)
            self.assertEqual(car.reset_seen, 1)
            self.assertEqual(car.routine_checks, 1)
            self.assertEqual(car.groups[coding.HUTR_DID][coding.HUTR_OFFSET], 1)
            for did in list(coding.CONTENT_DIDS) + [coding.SIG_DID]:
                self.assertEqual(car.read_dids.count(did), 3)
            self.assertEqual(car.read_dids.count(coding.CPS_DID), 3)
            self.assertEqual(server.errors, [])

    def test_both_verification_fail_restores_backup_and_verifies(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, bad_cps_reads_when_hutr_one=2)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(
                        GATEWAY,
                        LOCAL_IP,
                        Path(tmp) / "backups",
                        timeout=2.0,
                        verify_timeout=1.0,
                        verify_retry_delay=0.01,
                    )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertIn("Post-write verification failed on both tests", text)
            self.assertIn("CPS differs from the expected value", text)
            self.assertIn("restored", text)
            self.assertIn("verified", text)
            self.assertIn("back on the original coding", text)
            self.assertIsNotNone(state)
            self.assertEqual(set(state), EXPECTED_STATE_FIELDS)
            self.assertEqual(state["status"], "error")
            self.assertFalse(state["verified"])
            self.assertEqual(state["verification_attempts"], 2)
            self.assertTrue(state["restored"])
            self.assertTrue(state["signature_valid"])
            self.assertEqual(state["hutr"], 0)
            self.assertIn("restore verified", state["verification"])
            self.assertIn("verified the restore", state["fallback"])
            backup_path = Path(state["backup"])
            self.assertTrue(backup_path.is_file())
            self.assertIn(str(backup_path), text)
            self.assertTrue(any(backup_path.parent.iterdir()))
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_values, [CPS, CPS])
            self.assertEqual(car.cps_write_sequences, [1, 2])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(car.reset_seen, 2)
            self.assertEqual(car.session_41_count, 2)
            self.assertEqual(car.routine_checks, 2)
            for did in list(coding.CONTENT_DIDS) + [coding.SIG_DID]:
                self.assertEqual(car.read_dids.count(did), 4)
            self.assertEqual(car.read_dids.count(coding.CPS_DID), 4)
            self.assertEqual(server.errors, [])

    def test_restore_failure_after_both_verification_fail_reports_uncertain(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(
            original,
            CPS,
            bad_cps_reads_when_hutr_one=2,
            fail_sequence=2,
            fail_stage="write",
        )
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(
                        GATEWAY,
                        LOCAL_IP,
                        Path(tmp) / "backups",
                        timeout=2.0,
                        verify_timeout=1.0,
                        verify_retry_delay=0.01,
                    )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertIn("Post-write verification failed on both tests", text)
            self.assertIn("Automatic restore from backup", text)
            self.assertIn("failed", text)
            self.assertIn("NRC 0x22", text)
            self.assertIn("may not be back on the original coding", text)
            self.assertIsNotNone(state)
            self.assertEqual(state["status"], "error")
            self.assertFalse(state["verified"])
            self.assertFalse(state["restored"])
            self.assertEqual(state["verification_attempts"], 2)
            self.assertIsNone(state["hutr"])
            self.assertFalse(state["signature_valid"])
            self.assertIn("restore failed", state["fallback"])
            backup_path = Path(state["backup"])
            self.assertTrue(backup_path.is_file())
            self.assertIn(str(backup_path), text)
            self.assertEqual(car.groups[coding.HUTR_DID][coding.HUTR_OFFSET], 1)
            self.assertEqual(car.written_dids, WRITE_ORDER)
            self.assertEqual(car.cps_write_values, [CPS])
            self.assertEqual(car.cps_write_sequences, [1])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(car.reset_seen, 2)
            self.assertEqual(car.routine_checks, 1)
            self.assertEqual(server.errors, [])

    def test_initial_write_failure_restores_backup_and_reports(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, fail_sequence=1, fail_stage="write")
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(
                        GATEWAY,
                        LOCAL_IP,
                        Path(tmp) / "backups",
                        timeout=2.0,
                        verify_timeout=1.0,
                        verify_retry_delay=0.01,
                    )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertIn("Coding write failed", text)
            self.assertIn("NRC 0x22", text)
            self.assertIn("restored", text)
            self.assertIn("verified", text)
            self.assertIn("back on the original coding", text)
            self.assertIsNotNone(state)
            self.assertFalse(state["verified"])
            self.assertTrue(state["restored"])
            self.assertEqual(state["verification_attempts"], 0)
            self.assertTrue(state["signature_valid"])
            self.assertEqual(state["hutr"], 0)
            self.assertIn("restore verified", state["verification"])
            self.assertTrue(state["fallback"].startswith("restored original"))
            backup_path = Path(state["backup"])
            self.assertIn(str(backup_path), text)
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.written_dids, WRITE_ORDER)
            self.assertEqual(car.cps_write_values, [CPS])
            self.assertEqual(car.cps_write_sequences, [2])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(car.routine_checks, 1)
            self.assertEqual(car.reset_seen, 2)
            for did in list(coding.CONTENT_DIDS) + [coding.SIG_DID]:
                self.assertEqual(car.read_dids.count(did), 2)
            self.assertEqual(car.read_dids.count(coding.CPS_DID), 2)
            self.assertEqual(server.errors, [])

    def test_failed_signature_check_does_not_write_cps_and_restores_backup(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, fail_sequence=1, fail_stage="check")
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(
                        GATEWAY,
                        LOCAL_IP,
                        Path(tmp) / "backups",
                        timeout=2.0,
                        verify_timeout=1.0,
                        verify_retry_delay=0.01,
                    )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertIn("signature check", text.lower())
            self.assertIn("restored", text)
            self.assertIn("verified", text)
            self.assertIsNotNone(state)
            self.assertFalse(state["verified"])
            self.assertTrue(state["restored"])
            self.assertEqual(state["verification_attempts"], 0)
            self.assertEqual(state["hutr"], 0)
            self.assertIn("restore verified", state["verification"])
            backup_path = Path(state["backup"])
            self.assertIn(str(backup_path), text)
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_values, [CPS])
            self.assertEqual(car.cps_write_sequences, [2])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(car.routine_checks, 2)
            self.assertGreaterEqual(car.reset_seen, 2)
            self.assertEqual(server.errors, [])

    def test_restore_verification_requires_full_backup_data(self) -> None:
        original = _make_groups(hutr=0)
        alternate_zero = _make_groups(hutr=0, variant=1)
        car = MockCar(
            original,
            CPS,
            bad_cps_reads_when_hutr_one=2,
            verify_alt_groups=alternate_zero,
            verify_alt_when_hutr=0,
            verify_alt_remaining=1,
            verify_alt_min_sequence=2,
        )
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(
                        GATEWAY,
                        LOCAL_IP,
                        Path(tmp) / "backups",
                        timeout=2.0,
                        verify_timeout=1.0,
                        verify_retry_delay=0.01,
                    )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertIn("restore verification failed", text.lower())
            self.assertIn("DID 0x3000 differs from the expected data", text)
            self.assertIn("may not be back on the original coding", text)
            self.assertIsNotNone(state)
            self.assertFalse(state["verified"])
            self.assertFalse(state["restored"])
            self.assertEqual(state["verification_attempts"], 2)
            self.assertIsNone(state["hutr"])
            self.assertIn("restore verification failed", state["fallback"])
            backup_path = Path(state["backup"])
            self.assertIn(str(backup_path), text)
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_sequences, [1, 2])
            self.assertEqual(server.errors, [])

    def test_restore_connection_retries_until_head_unit_reconnects(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, bad_cps_reads_when_hutr_one=2)
        waiting: list[str] = []
        paused = [False]
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            with _mock_server(car) as server:
                def progress(message: str) -> None:
                    if message.startswith("Post-write verification test 2 failed") and not paused[0]:
                        server.pause_listening()
                        paused[0] = True
                    if (
                        message.startswith("Restore connection:")
                        and "waiting for the head unit to reconnect" in message
                    ):
                        waiting.append(message)
                        if len(waiting) == 3:
                            server.resume_listening()

                with mock.patch.object(coding, "VERIFY_POLL_INTERVAL", 0.02):
                    with self.assertRaises(coding.CodingError) as raised:
                        coding.code_hutr(
                            GATEWAY,
                            LOCAL_IP,
                            Path(tmp) / "backups",
                            timeout=1.0,
                            progress=progress,
                            verify_timeout=2.0,
                            verify_retry_delay=0.01,
                        )
            text = str(raised.exception)
            state = getattr(raised.exception, "state", None)
            self.assertTrue(paused[0])
            self.assertEqual(len(waiting), 3)
            for message in waiting:
                self.assertIn("Restore connection", message)
                self.assertIn("waiting for the head unit to reconnect", message)
            self.assertIn("Post-write verification failed on both tests", text)
            self.assertIn("restored", text)
            self.assertIn("verified", text)
            self.assertIsNotNone(state)
            self.assertFalse(state["verified"])
            self.assertTrue(state["restored"])
            self.assertEqual(state["verification_attempts"], 2)
            self.assertEqual(state["hutr"], 0)
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertEqual(car.cps_write_values, [CPS, CPS])
            self.assertEqual(car.cps_write_sequences, [1, 2])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(server.errors, [])

    def test_silent_vehicle_times_out_without_writes(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS, silent=True)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            with _mock_server(car) as server:
                with self.assertRaises(coding.CodingError) as raised:
                    coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=0.15)
            self.assertIn("Timed out", str(raised.exception))
            self.assertEqual(car.written_dids, [])
            self.assertEqual(car.cps_write_values, [])
            self.assertFalse(car.committed)
            self.assertFalse(backup_dir.exists())
            self.assertEqual(server.errors, [])

    def test_restore_roundtrip(self) -> None:
        original = _make_groups(hutr=0)
        car = MockCar(original, CPS)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp:
            backup_dir = Path(tmp) / "backups"
            progress: list[str] = []
            with _mock_server(car) as server:
                coded = coding.code_hutr(GATEWAY, LOCAL_IP, backup_dir, timeout=2.0)
                self.assertEqual(coded["status"], "done")
                self.assertTrue(coded["verified"])
                self.assertEqual(coded["verification_attempts"], 1)
                self.assertFalse(coded["restored"])
                backup_path = Path(coded["backup"])
                self.assertEqual(car.groups[coding.HUTR_DID][coding.HUTR_OFFSET], 1)
                restored = coding.restore_backup(
                    backup_path, GATEWAY, LOCAL_IP, timeout=2.0, progress=progress.append
                )
            self._assert_finished_state(restored, "done")
            self.assertFalse(restored["verified"])
            self.assertTrue(restored["restored"])
            self.assertEqual(restored["verification_attempts"], 0)
            self.assertEqual(restored["fallback"], "")
            self.assertIn("not performed", restored["verification"])
            self.assertEqual(restored["backup"], str(backup_path))
            self.assertEqual(restored["hutr"], 0)
            self.assertEqual(restored["vin"], VIN)
            self.assertTrue(any("Loading backup" in item for item in progress))
            self.assertEqual(car.groups, original)
            self.assertEqual(car.cps, CPS)
            self.assertEqual(car.cps_write_values, [CPS, CPS])
            self.assertEqual(car.cps_write_sequences, [1, 2])
            self.assertEqual(car.sequence_count, 2)
            self.assertEqual(car.written_dids, WRITE_ORDER * 2)
            self.assertTrue(car.committed)
            self.assertEqual(car.reset_seen, 2)
            self.assertEqual(car.session_41_count, 2)
            self.assertEqual(car.routine_checks, 2)
            self.assertEqual(stat.S_IMODE(backup_path.stat().st_mode), 0o600)
            self.assertEqual(server.errors, [])

    def test_restore_rejects_invalid_backups_before_connecting(self) -> None:
        original = _make_groups(hutr=0)
        valid = _backup_document(original)
        car = MockCar(_make_groups(hutr=1), CPS)
        with tempfile.TemporaryDirectory(prefix="f31-coding-") as tmp, _mock_server(car) as server:
            base = Path(tmp)
            tampered = copy.deepcopy(valid)
            signature_hex = tampered["groups"]["3007"]
            tampered["groups"]["3007"] = ("0" if signature_hex[0] != "0" else "1") + signature_hex[1:]
            cases = [
                ("tampered", tampered, "signature is invalid"),
                ("cps", {**copy.deepcopy(valid), "cps": "001122"}, "CPS must be"),
                ("missing", copy.deepcopy(valid), "missing group 0x3000"),
                ("format", {**copy.deepcopy(valid), "format": "other"}, "Unsupported backup format"),
                ("hex", copy.deepcopy(valid), "not valid hexadecimal"),
            ]
            del cases[2][1]["groups"]["3000"]
            cases[4][1]["groups"]["3000"] = "zz" * 76
            for label, document, expected in cases:
                path = _write_json(base / ("backup_%s.json" % label), document)
                with self.assertRaises(coding.CodingError, msg=label) as raised:
                    coding.restore_backup(path, GATEWAY, LOCAL_IP, timeout=2.0)
                self.assertIn(expected, str(raised.exception), label)
            self.assertEqual(car.requests, [])
            self.assertEqual(server.errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
