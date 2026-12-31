"""OBD2/ENET-Zugriff auf das Gateway der Headunit.

Gate-freie Funktionen: Gateway-Discovery ueber UDP 6811, HSFZ auf TCP 6801,
F101 (Softwareidentitaet), F028-Status (feld/debug) und UDS-ECUReset 11 01
(Headunit-Neustart). Ein F028-Start, SecurityAccess oder Coding sind bewusst
nicht Teil dieses Moduls; dafuer gibt es keinen Schluessel.
"""
from __future__ import annotations

import socket
import struct
import time
from typing import Any, Dict, Iterable, List, Optional, Tuple


DISCOVERY_PORT = 6811
DISCOVERY_ADDRESS = "169.254.255.255"
DISCOVERY_PAYLOAD = bytes.fromhex("00 00 00 00 00 11")
DEFAULT_TCP_PORT = 6801
HU_ADDRESS = 0x63
TESTER_ADDRESS = 0xF4
CTRL_DIAG = 0x0001
CTRL_ACK = 0x0002

F101_READ = bytes.fromhex("22 F1 01")
F028_STATUS = bytes.fromhex("31 03 F0 28")
ECU_RESET = bytes.fromhex("11 01")

CLASS_NAMES = {
    0x01: "HWEL",
    0x05: "CAFD",
    0x06: "BTLD",
    0x07: "FLSL",
    0x08: "SWFL",
    0x0C: "IBAD",
    0xA1: "NAVD",
}

F028_MODES = {0: "field", 1: "debug", 0xFF: "undefined"}


class ObdError(Exception):
    """Discovery, Transport oder Antwort des Gateways fehlgeschlagen."""


def build_hsfz(source: int, target: int, payload: bytes, control: int = CTRL_DIAG) -> bytes:
    body = bytes([source & 0xFF, target & 0xFF]) + payload
    return struct.pack(">I", len(payload) + 2) + struct.pack(">H", control) + body


def _recv_exact(sock: socket.socket, count: int) -> bytes:
    buf = bytearray()
    while len(buf) < count:
        chunk = sock.recv(count - len(buf))
        if not chunk:
            raise ObdError("Connection to the gateway closed")
        buf.extend(chunk)
    return bytes(buf)


def read_hsfz(sock: socket.socket, timeout: float) -> Dict[str, Any]:
    sock.settimeout(timeout)
    head = _recv_exact(sock, 6)
    length, control = struct.unpack(">IH", head)
    if length < 2 or length > 65535:
        raise ObdError("Invalid HSFZ length %d" % length)
    body = _recv_exact(sock, length)
    return {
        "length": length,
        "control": control,
        "source": body[0],
        "target": body[1],
        "payload": body[2:],
    }


def _ipv4_values(info: Dict[str, Any]) -> List[str]:
    values: List[str] = []
    for item in info.get("ipv4", []) or []:
        if isinstance(item, dict):
            ip = str(item.get("ip") or "")
        else:
            ip = str(item)
        if ip and ip not in values:
            values.append(ip)
    return values


def _is_link_local(ip: str) -> bool:
    return ip.startswith("169.254.")


def discovery_candidates(interfaces: Iterable[Dict[str, Any]], exclude: Iterable[str] = ()) -> List[Dict[str, str]]:
    """Aktive Ethernet-Interfaces mit Link-Local-Adresse fuer OBD2/ENET.

    Die fuer die HU gewaehlte Schnittstelle wird nicht automatisch
    ausgeschlossen; Aufrufer koennen sie ueber ``exclude`` entfernen. Sie
    liegt normalerweise in 192.168.0.0/24 und faellt dann ohnehin heraus.
    """
    excluded = set(exclude)
    candidates: List[Dict[str, str]] = []
    for info in interfaces:
        name = str(info.get("name") or "")
        if not name or name in excluded:
            continue
        if not info.get("is_ethernet") or not info.get("active"):
            continue
        for ip in _ipv4_values(info):
            if _is_link_local(ip):
                candidates.append({
                    "name": name,
                    "local": ip,
                    "service": str(info.get("service") or ""),
                })
    return candidates


def discover_gateway(local_ip: str, timeout: float = 2.0, port: int = DISCOVERY_PORT) -> List[str]:
    """Discovery-Frame von einer Link-Local-Adresse senden und Antworten sammeln."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind((local_ip, 0))
        sock.settimeout(0.25)
        try:
            sock.sendto(DISCOVERY_PAYLOAD, (DISCOVERY_ADDRESS, port))
        except OSError as exc:
            raise ObdError("Discovery via %s failed: %s" % (local_ip, exc)) from exc
        found: List[str] = []
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                _data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            if addr[0] not in found:
                found.append(addr[0])
        return found
    finally:
        sock.close()


class HsfzClient:
    def __init__(self, sock: socket.socket, source: int = TESTER_ADDRESS, target: int = HU_ADDRESS, timeout: float = 2.0) -> None:
        self.sock = sock
        self.source = source
        self.target = target
        self.timeout = timeout

    def _answer(self, deadline: float) -> Dict[str, Any]:
        while time.monotonic() < deadline:
            frame = read_hsfz(self.sock, max(0.2, deadline - time.monotonic()))
            if frame["control"] == CTRL_ACK:
                continue
            if frame["control"] == CTRL_DIAG:
                return frame
        raise ObdError("No diagnostic response")

    def request(self, payload: bytes, attempts: int = 2) -> bytes:
        last = ""
        for attempt in range(max(1, attempts)):
            try:
                self.sock.sendall(build_hsfz(self.source, self.target, payload))
                frame = self._answer(time.monotonic() + self.timeout)
                if not frame["payload"]:
                    raise ObdError("Empty diagnostic response")
                return frame["payload"]
            except (OSError, ObdError) as exc:
                last = str(exc)
                if attempt + 1 < attempts:
                    time.sleep(0.3)
        raise ObdError(last or "UDS request failed")


def parse_f101(resp: bytes) -> Dict[str, Any]:
    if len(resp) < 3 or resp[:3] != b"\x62\xF1\x01":
        return {"ok": False, "error": "unexpected F101 response", "records": []}
    data = resp[3:]
    if len(data) < 17:
        return {"ok": False, "error": "F101 header too short", "records": []}
    records = []
    pos = 17
    while pos + 8 <= len(data):
        cls = data[pos]
        ident = int.from_bytes(data[pos + 1:pos + 5], "big")
        version = data[pos + 5:pos + 8]
        records.append({
            "class": cls,
            "class_name": CLASS_NAMES.get(cls, "0x%02X" % cls),
            "id": "%08X" % ident,
            "version": ".".join(str(b) for b in version),
        })
        pos += 8
    return {"ok": True, "records": records, "error": ""}


def parse_f028_mode(resp: bytes) -> Dict[str, Any]:
    if len(resp) >= 5 and resp[:4] == b"\x71\x03\xF0\x28":
        value = resp[4]
        return {"ok": True, "mode": F028_MODES.get(value, "unknown"), "value": value, "raw": resp.hex().upper()}
    if len(resp) >= 3 and resp[0] == 0x7F:
        return {"ok": False, "error": "NRC 0x%02X" % resp[2], "raw": resp.hex().upper()}
    return {"ok": False, "error": "unexpected F028 response", "raw": resp[:16].hex().upper()}


def parse_reset_response(resp: bytes) -> Dict[str, Any]:
    if resp[:2] == b"\x51\x01":
        return {"ok": True, "error": "", "raw": resp[:8].hex().upper()}
    if len(resp) >= 3 and resp[0] == 0x7F:
        return {"ok": False, "error": "NRC 0x%02X" % resp[2], "raw": resp[:8].hex().upper()}
    if not resp:
        return {"ok": False, "error": "Connection ended after ECU reset without a response", "raw": ""}
    return {"ok": False, "error": "unexpected reset response", "raw": resp[:8].hex().upper()}


def _send_reset_on_socket(sock: socket.socket, timeout: float = 2.0) -> Tuple[bool, bytes, str]:
    """ECUReset senden; getrennt melden, ob das Senden geklappt hat."""
    try:
        sock.sendall(build_hsfz(TESTER_ADDRESS, HU_ADDRESS, ECU_RESET))
    except OSError as exc:
        return False, b"", "Sending ECU reset failed: %s" % exc
    try:
        client = HsfzClient(sock, timeout=timeout)
        frame = client._answer(time.monotonic() + timeout)
        return True, bytes(frame["payload"]), ""
    except (OSError, ObdError) as exc:
        return True, b"", str(exc)


def reset_headunit(
    interfaces: Iterable[Dict[str, Any]],
    selected: str = "",
    timeout: float = 2.0,
    tcp_port: int = DEFAULT_TCP_PORT,
) -> Dict[str, Any]:
    """UDS 0x11 0x01 an die HU senden (Gate-frei, statisch belegt).

    Der Reset wird voraussichtlich positiv mit 51 01 quittiert und beendet
    die Verbindung. Wichtig ist ``sent``: Es kann sein, dass die HU sofort
    neu startet und keine Antwort mehr sendet; der Aufrufer darf dann
    trotzdem auf den DLT-Boot-Race-Neustart warten.
    """
    candidates = discovery_candidates(interfaces)
    if selected:
        candidates.sort(key=lambda item: 0 if item["name"] != selected else 1)
    result: Dict[str, Any] = {
        "ok": False, "sent": False, "gateway": "", "local": "", "interface": "",
        "response": "", "error": "",
    }
    if not candidates:
        result["error"] = "No OBD2/ENET interface with a link-local address found"
        return result
    errors: List[str] = []
    for candidate in candidates:
        try:
            gateways = discover_gateway(candidate["local"], timeout=timeout)
        except ObdError as exc:
            errors.append(str(exc))
            continue
        for gateway in gateways:
            try:
                sock = socket.create_connection(
                    (gateway, tcp_port),
                    timeout=1.5,
                    source_address=(candidate["local"], 0),
                )
            except OSError as exc:
                errors.append("TCP %s:%d: %s" % (gateway, tcp_port, exc))
                continue
            try:
                sent, response, error = _send_reset_on_socket(sock, timeout=timeout)
            finally:
                try:
                    sock.close()
                except OSError:
                    pass
            result.update({
                "sent": bool(sent),
                "gateway": gateway,
                "local": candidate["local"],
                "interface": candidate["name"],
                "response": response.hex().upper(),
                "error": error,
            })
            if not sent:
                errors.append(error)
                continue
            parsed = parse_reset_response(response)
            result["ok"] = bool(parsed["ok"])
            if not result["ok"]:
                result["error"] = parsed["error"]
            return result
    result["error"] = "; ".join(errors) or "OBD2/ENET gateway not found"
    return result


def probe(
    interfaces: Iterable[Dict[str, Any]],
    selected: str = "",
    timeout: float = 2.0,
    tcp_port: int = DEFAULT_TCP_PORT,
) -> Dict[str, Any]:
    """Gateway suchen, F101 lesen und F028-Status abfragen.

    Liefert immer ein Ergebnis-Dict; Netzwerkfehler stehen in ``error``.
    """
    candidates = discovery_candidates(interfaces)
    if selected:
        # Die fuer die HU gewaehlte Schnittstelle zuerst vermeiden, aber nicht
        # ausschliessen: Vor dem Konfigurieren kann auch sie eine APIPA-Adresse
        # tragen, und der OBD2-Adapter kann die einzige Ethernet-Schnittstelle sein.
        candidates.sort(key=lambda item: 0 if item["name"] != selected else 1)
    result: Dict[str, Any] = {
        "ok": False,
        "gateway": "",
        "local": "",
        "interface": "",
        "f101": {"ok": False, "records": [], "error": ""},
        "f028": {"ok": False, "mode": "", "error": ""},
        "error": "",
    }
    if not candidates:
        result["error"] = (
            "No active Ethernet interface with a link-local address (169.254.x.x) "
            "found for the OBD2/ENET adapter"
        )
        return result
    errors: List[str] = []
    for candidate in candidates:
        try:
            gateways = discover_gateway(candidate["local"], timeout=timeout)
        except ObdError as exc:
            errors.append(str(exc))
            continue
        for gateway in gateways:
            try:
                sock = socket.create_connection(
                    (gateway, tcp_port),
                    timeout=1.5,
                    source_address=(candidate["local"], 0),
                )
            except OSError as exc:
                errors.append("TCP %s:%d: %s" % (gateway, tcp_port, exc))
                continue
            try:
                client = HsfzClient(sock)
                f101_resp = client.request(F101_READ)
                f101 = parse_f101(f101_resp)
                f028_resp = client.request(F028_STATUS)
                f028 = parse_f028_mode(f028_resp)
            except ObdError as exc:
                errors.append("UDS %s: %s" % (gateway, exc))
                continue
            finally:
                try:
                    sock.close()
                except OSError:
                    pass
            if not f101["ok"] and not f028["ok"]:
                errors.append("Gateway %s: F101 and F028 returned no valid answer" % gateway)
                continue
            result.update({
                "ok": True,
                "gateway": gateway,
                "local": candidate["local"],
                "interface": candidate["name"],
                "f101": f101,
                "f028": f028,
            })
            return result
    result["error"] = "; ".join(errors) or "OBD2/ENET gateway not found"
    return result


def describe(result: Dict[str, Any]) -> str:
    """Kurze, ASCII-only Zusammenfassung fuer UI/Logs."""
    if not result.get("ok"):
        return "OBD2/ENET: " + str(result.get("error") or "not reachable")
    records = result.get("f101", {}).get("records", [])
    sw = sorted({rec["version"] for rec in records if rec.get("class_name") in ("BTLD", "FLSL", "SWFL")})
    mode = result.get("f028", {}).get("mode") or "unbekannt"
    fw = ", ".join(sw[:3]) if sw else "unbekannt"
    return "OBD2/ENET: Gateway %s ueber %s; F101-Software %s; F028 %s" % (
        result.get("gateway", "?"),
        result.get("interface", "?"),
        fw,
        mode,
    )
