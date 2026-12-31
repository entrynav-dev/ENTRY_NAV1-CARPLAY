#!/usr/bin/env python3
"""EntryNav 1 CarPlay Installer - Kern.

Laeuft auf dem Laptop, der mit den zwei Adaptern an der Headunit haengt:
  Auto-Seite: DUB-E100 (2001:3c05) oder AX88772B (0b95:772b)
  Laptop-Seite: Ethernet-Adapter

Aufgaben: Umgebung und Adapter pruefen, 192.168.0.1/24 auf dem Laptop
einrichten, die Headunit auf 192.168.0.2 suchen, Zugang herstellen, Backup,
EntryNav1-CarPlay installieren, testen, zurueckrollen.

Nur Standardbibliothek; Python >= 3.9. Keine Passwoerter in Logs oder State.
"""

from __future__ import annotations

import copy
import errno
import glob
import hashlib
import ipaddress
import json
import os
import platform
import re
import secrets
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:  # Bundle: core.py und dlt.py liegen nebeneinander.
    import dlt as dltmod
except ImportError:  # Paketimport (installer.core)
    from . import dlt as dltmod
try:  # Bundle: core.py und obd.py liegen nebeneinander.
    import obd as obdmod
except ImportError:  # Paketimport (installer.core)
    from . import obd as obdmod
try:  # Bundle: core.py und flic.py liegen nebeneinander.
    import flic as flicmod
except ImportError:  # Paketimport (installer.core)
    from . import flic as flicmod
try:  # Bundle: core.py und hutr.py liegen nebeneinander.
    import hutr as hutrmod
except ImportError:  # Paketimport (installer.core)
    from . import hutr as hutrmod
try:  # Bundle: core.py und coding.py liegen nebeneinander.
    import coding as codingmod
except ImportError:  # Paketimport (installer.core)
    from . import coding as codingmod

HERE = Path(__file__).resolve().parent
APP_VERSION = "0.10.0"
BUILD_VARIANTS = {
    "with-esys": {"label": "with E-SYS", "esys": True},
    "without-esys": {"label": "without E-SYS", "esys": False},
}


def detect_build_variant(here: Optional[Path] = None) -> str:
    raw = str(os.environ.get("F31_BUILD_VARIANT") or "").strip().lower()
    if not raw:
        try:
            raw = ((Path(here) if here else HERE) / "variant.txt").read_text(
                encoding="utf-8"
            ).strip().lower()
        except OSError:
            raw = ""
    raw = raw.replace("_", "-").replace(" ", "-")
    if raw in ("without-esys", "no-esys", "automatic", "automatic-only"):
        return "without-esys"
    if raw in ("with-esys", "esys", "full"):
        return "with-esys"
    return "with-esys"


def build_variant_info(here: Optional[Path] = None) -> Dict[str, Any]:
    variant = detect_build_variant(here)
    info = BUILD_VARIANTS[variant]
    return {"variant": variant, "label": info["label"], "esys": bool(info["esys"])}

# Automatische Vorbereitung: grosszuegige Wartezeiten fuer Zuendung/Kabel,
# damit der Anwender waehrend des Tasks in Ruhe umstecken kann.
AUTO_OBD_TIMEOUT = 120.0
AUTO_NETWORK_TIMEOUT = 240.0
AUTO_POLL_INTERVAL = 1.0
AUTO_ONE_PORT_GRACE = 8.0
AUTO_TWO_PORT_WINDOW = 15.0
PAYLOAD_VERSION = "0.1.0"

HU_IP = "192.168.0.2"
LAPTOP_IP = "192.168.0.1"
NETMASK = "255.255.255.0"
PREFIX = 24
LINK_LOCAL_IP = "169.254.254.253"
LINK_LOCAL_PREFIX = 16
LINK_LOCAL_MASK = "255.255.0.0"
TARGET_PORTS = OrderedDict([(3490, "DLT/Hybrid"), (22, "SSH"), (3804, "Dienst 3804"), (3806, "Dienst 3806")])
INSTALL_ROOT = "/var/local/data/EntryCarPlay"
DATA_ROOT = "/var/local/data/EntryCarPlay"
STAGE_ROOT = INSTALL_ROOT + "/.f31-stage"
BACKUP_ROOT = "/var/local/data/EntryCarPlay-backup"
SERVICE_NAME = "entry-carplay.service"
SERVICE_PATH = "/etc/systemd/system/entry-carplay.service"
VERSION_MARKER = "/usr/bin/vmostcdcfb"
VERSION_MARKER_SHA256 = "24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964"
# Credentials are never stored in this repository. The installer prompts for
# the head-unit root password; for unattended runs the operator may supply it
# through ENTRYNAV_ROOT_PASSWORD. ENTRYNAV_ROOT_HASH is optional and only lets
# the read-only preflight report whether the unit's shadow hash matches.
KNOWN_ROOT_PASSWORD = os.environ.get("ENTRYNAV_ROOT_PASSWORD", "")
KNOWN_ROOT_HASH = os.environ.get("ENTRYNAV_ROOT_HASH", "")
FIRMWARE_PROFILES: Dict[str, Dict[str, Any]] = {
    VERSION_MARKER_SHA256: {
        "id": "entrynav1-130.026.001",
        "label": "130.026.001",
        "verified": True,
        "flic_supported": True,
        "normal_ssh_supported": True,
        "dlt_supported": True,
    },
    "fc4774c8b48388fe1a185485000e32ac8182c9c130d7600643bf29f4d7422e1f": {
        "id": "entrynav1-130.016.001",
        "label": "130.016.001",
        "verified": True,
        "flic_supported": True,
        "normal_ssh_supported": True,
        "dlt_supported": False,
    },
}
LEGACY_PATHS = [
    "/opt/entry-carplay",
    "/opt/hmi/data/ro/Plugins/EntryCarPlayDW",
]

# Bekannte Root-/Debug-/Installationsorte und ihre Bedeutung fuer die UI.
KNOWN_FACTS = {
    "hu": "EntryNav 1 (HU_ENTRYNAV), Karte ROUTE, fahrzeugunabhaengig",
    "sw": "130.026.001 and 130.016.001 (shared FLIC media layout; 130.026.001 DLT reference)",
    "canonical_car": "Laptop 192.168.0.1/24, Headunit 192.168.0.2",
    "debug_ports": "22 sshd (nur Debug), 3490 dlt-daemon, 3804/3806 Hybrid-Feld",
    "root_hash": "compared only when ENTRYNAV_ROOT_HASH is set; never stored here",
    "root_password": "not stored; enter it in the UI or set ENTRYNAV_ROOT_PASSWORD",
    "payload": "en1_carplay: ARM hard-float, EntryNav1-HAL (GStreamer 0.10, evdev, vMOST, ALSA)",
    "payload_target": INSTALL_ROOT + "/en1_carplay (Kopie in /tmp/entry-carplay)",
    "service": SERVICE_PATH,
}

HOSTKEY_SOURCE = "ssh_host_rsa_key.pub"

# Windows-Beigaben liegen im Quellrepo unter installer/windows und im ZIP
# unter windows/. Sie sind optional; ohne sie werden Systemwerkzeuge genutzt.
BUNDLED_WINDOWS_DIR = Path(__file__).resolve().parent / "windows"


def _is_windows() -> bool:
    return os.name == "nt"


def _ps_quote(value: str) -> str:
    """Ein PowerShell-Literal in einfachen Anfuehrungszeichen."""
    return "'" + str(value).replace("'", "''") + "'"


def _ssh_path(path: Path) -> str:
    # Win32-OpenSSH akzeptiert Slash-Pfade; das vermeidet Backslash-Escaping
    # in -o UserKnownHostsFile=... und funktioniert auch mit Leerzeichen.
    return path.as_posix() if _is_windows() else str(path)


def now_iso() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def clean_text(value: Any, limit: int = 2000) -> str:
    text = str(value).replace("\r", " ").replace("\n", " ")
    return "".join(ch if 32 <= ord(ch) < 127 else "?" for ch in text)[:limit]


def bytes_text(value: bytes) -> str:
    return clean_text(value.decode("utf-8", "replace"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def mask_secret(value: str) -> str:
    if not value:
        return ""
    return "*" * min(8, max(3, len(value)))


class InstallerError(Exception):
    """Erwarteter Fehler mit einer Meldung fuer die Oberflaeche."""


class CommandResult:
    def __init__(self, argv: List[str], returncode: int, stdout: str, stderr: str, timed_out: bool = False) -> None:
        self.argv = argv
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
        self.timed_out = timed_out


def run_cmd(
    argv: List[str],
    timeout: float = 20.0,
    input_bytes: Optional[bytes] = None,
    env: Optional[Dict[str, str]] = None,
    cwd: Optional[str] = None,
) -> CommandResult:
    try:
        creationflags = 0
        if _is_windows():
            # Keine kurz aufblitzenden Konsolenfenster fuer ssh, ssh-keygen,
            # powershell usw. Der Installer laeuft im eigenen Fenster.
            creationflags = int(getattr(subprocess, "CREATE_NO_WINDOW", 0))
        proc = subprocess.run(
            argv,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            env=env,
            cwd=cwd,
            creationflags=creationflags,
        )
        return CommandResult(argv, proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace"))
    except FileNotFoundError:
        return CommandResult(argv, 127, "", "Befehl nicht gefunden: " + argv[0])
    except subprocess.TimeoutExpired:
        return CommandResult(argv, 124, "", "Zeitueberschreitung", True)
    except OSError as exc:
        return CommandResult(argv, 126, "", str(exc))


# --------------------------------------------------------------------------- #
# Payload
# --------------------------------------------------------------------------- #
class Payload:
    def __init__(self, payload_dir: Path) -> None:
        self.dir = payload_dir
        self.manifest: Dict[str, Any] = {}
        self.error = ""
        self.checks: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        manifest_path = self.dir / "manifest.json"
        if not manifest_path.is_file():
            self.error = "payload/manifest.json fehlt"
            return
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            self.error = "payload/manifest.json nicht lesbar: " + clean_text(exc)
            return
        if not isinstance(data, dict) or not isinstance(data.get("files"), list):
            self.error = "payload/manifest.json hat kein files-Array"
            return
        self.manifest = data
        for entry in data["files"]:
            if not isinstance(entry, dict):
                self.error = "payload/manifest.json enthaelt einen ungueltigen Eintrag"
                return
            source = entry.get("source", "")
            target = entry.get("target", "")
            mode = entry.get("mode", "0644")
            expected = entry.get("sha256", "")
            path = self.dir / source
            check: Dict[str, Any] = {
                "source": source,
                "target": target,
                "mode": mode,
                "ok": False,
                "bytes": 0,
                "sha256": "",
                "error": "",
            }
            if not path.is_file():
                check["error"] = "Datei fehlt"
            else:
                raw = path.read_bytes()
                check["bytes"] = len(raw)
                check["sha256"] = sha256_bytes(raw)
                if expected and check["sha256"] != expected:
                    check["error"] = "SHA-256 passt nicht"
                else:
                    check["ok"] = True
            self.checks.append(check)
        for required in ("entry_carplay", "supervisor", "cleanup", "service"):
            if not any(item.get("id") == required for item in data["files"]):
                self.error = "payload/manifest.json: %s fehlt" % required
                return
        hostkey = data.get("hostkey")
        if isinstance(hostkey, dict):
            hk_path = self.dir / str(hostkey.get("source", ""))
            if not hk_path.is_file():
                self.error = "Hostschluessel fehlt: %s" % hk_path.name
            elif sha256_file(hk_path) != str(hostkey.get("sha256", "")):
                self.error = "Hostschluessel passt nicht zur Pruefsumme"
        elif HOSTKEY_SOURCE and not (self.dir / HOSTKEY_SOURCE).is_file():
            self.error = "Hostschluessel fehlt: " + HOSTKEY_SOURCE
        if not self.ok:
            self.error = "Payload unvollstaendig: " + ", ".join(
                item["source"] for item in self.checks if not item["ok"]
            )
        else:
            self.error = ""

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(item["ok"] for item in self.checks) and not self.error

    @property
    def version(self) -> str:
        return str(self.manifest.get("version", "unbekannt"))

    def path(self, name: str) -> Path:
        return self.dir / name

    def by_id(self, entry_id: str) -> Optional[Dict[str, Any]]:
        for entry in self.manifest.get("files", []):
            if entry.get("id") == entry_id:
                return entry
        return None

    def state(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "ok": self.ok,
            "error": self.error,
            "dir": str(self.dir),
            "files": [
                {
                    "id": entry.get("id", ""),
                    "source": entry.get("source", ""),
                    "target": entry.get("target", ""),
                    "mode": entry.get("mode", "0644"),
                    "bytes": entry.get("bytes", 0),
                    "sha256": entry.get("sha256", ""),
                }
                for entry in self.manifest.get("files", [])
            ],
            "checks": self.checks,
            "hostkey_present": (self.dir / HOSTKEY_SOURCE).is_file(),
        }


# --------------------------------------------------------------------------- #
# Betriebssystem, Interfaces und Netzwerk
# --------------------------------------------------------------------------- #
def _windows_is_admin() -> bool:
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def detect_environment(payload: Payload, data_dir: Path) -> Dict[str, Any]:
    system = platform.system()
    candidates: Dict[str, List[str]] = {
        "ssh": ["ssh"],
        "ssh-keygen": ["ssh-keygen"],
        "osascript": ["osascript"],
        "networksetup": ["networksetup"],
        "ifconfig": ["ifconfig", "/sbin/ifconfig"],
        "ip": ["ip", "/sbin/ip", "/usr/sbin/ip"],
        "ipconfig": ["ipconfig", "/usr/sbin/ipconfig"],
        "ipconfig_mac": ["/usr/sbin/ipconfig"],
        "sudo": ["sudo"],
        "pkexec": ["pkexec"],
        "powershell": ["powershell.exe", "powershell", "pwsh.exe", "pwsh"],
        "askpass": [],
    }
    if system == "Windows":
        # Beigepackte Werkzeuge gehen vor Systemwerkzeugen; so sind alte
        # SSH-Algorithmen und der Askpass-Helfer auch ohne Vorinstallation da.
        candidates["ssh"] = [str(BUNDLED_WINDOWS_DIR / "openssh" / "ssh.exe"), "ssh.exe", "ssh"]
        candidates["ssh-keygen"] = [str(BUNDLED_WINDOWS_DIR / "openssh" / "ssh-keygen.exe"), "ssh-keygen.exe", "ssh-keygen"]
        candidates["askpass"] = [str(BUNDLED_WINDOWS_DIR / "askpass.exe")]
    tools = {}
    for name, items in candidates.items():
        tools[name] = next(
            (item for item in items if shutil.which(item) or (Path(item).is_file() and os.access(item, os.X_OK))),
            None,
        )
    ssh_version = ""
    if tools.get("ssh"):
        res = run_cmd([tools["ssh"], "-V"], timeout=5)
        ssh_version = clean_text((res.stderr or res.stdout).strip(), 120)
    sw_version = ""
    if system == "Darwin":
        res = run_cmd(["sw_vers", "-productVersion"], timeout=5)
        if res.returncode == 0:
            sw_version = clean_text(res.stdout.strip(), 40)
    elif system == "Windows":
        sw_version = clean_text(platform.version(), 80)
    if system == "Windows":
        is_admin = _windows_is_admin()
    elif hasattr(os, "geteuid"):
        is_admin = os.geteuid() == 0
    else:
        is_admin = False
    return {
        "system": system,
        "release": clean_text(platform.release(), 80),
        "machine": clean_text(platform.machine(), 40),
        "sw_version": sw_version,
        "hostname": clean_text(socket.gethostname(), 80),
        "python": platform.python_version(),
        "euid": os.geteuid() if hasattr(os, "geteuid") else 0,
        "is_admin": is_admin,
        "tools": tools,
        "ssh_version": ssh_version,
        "data_dir": str(data_dir),
        "payload_ok": payload.ok,
        "payload_version": payload.version,
        "uid": os.getuid() if hasattr(os, "getuid") else 0,
    }


def _netmask_to_prefix(mask: str) -> int:
    mask = (mask or "").strip()
    if mask.startswith("0x"):
        try:
            value = int(mask, 16)
            mask = str(ipaddress.IPv4Address(value))
        except ValueError:
            return 24
    try:
        return ipaddress.IPv4Network("0.0.0.0/" + mask).prefixlen
    except ValueError:
        return 24


def parse_macos_hardwareports(text: str) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    current: Dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("Hardware Port:"):
            if current.get("device"):
                items.append(current)
            current = {"service": line.split(":", 1)[1].strip()}
        elif line.startswith("Device:"):
            current["device"] = line.split(":", 1)[1].strip()
        elif line.startswith("Ethernet Address:"):
            current["mac"] = line.split(":", 1)[1].strip()
    if current.get("device"):
        items.append(current)
    return items


def parse_ifconfig(text: str) -> Dict[str, Dict[str, Any]]:
    blocks: Dict[str, Dict[str, Any]] = {}
    current_name: Optional[str] = None
    for raw in text.splitlines():
        if raw and not raw[0].isspace() and ":" in raw:
            name = raw.split(":", 1)[0].strip()
            current_name = name
            blocks[name] = {"ipv4": [], "active": None, "media": "", "mac": "", "flags": raw}
            continue
        if current_name is None:
            continue
        line = raw.strip()
        block = blocks[current_name]
        if line.startswith("inet "):
            parts = line.split()
            if len(parts) >= 2:
                ip = parts[1]
                mask = ""
                if "netmask" in parts:
                    idx = parts.index("netmask")
                    if idx + 1 < len(parts):
                        mask = parts[idx + 1]
                block["ipv4"].append({"ip": ip, "mask": mask, "prefix": _netmask_to_prefix(mask)})
        elif line.startswith("status:"):
            block["active"] = line.split(":", 1)[1].strip().lower() == "active"
        elif line.startswith("media:"):
            block["media"] = line.split(":", 1)[1].strip()
        elif line.startswith("ether "):
            block["mac"] = line.split()[1] if len(line.split()) > 1 else ""
    return blocks


def _linux_ifaces_from_sysfs() -> List[str]:
    names = []
    for path in sorted(glob.glob("/sys/class/net/*")):
        names.append(Path(path).name)
    return names


def parse_ip_link(text: str) -> Dict[str, Dict[str, Any]]:
    result: Dict[str, Dict[str, Any]] = {}
    for line in text.splitlines():
        match = re.match(r"^\d+:\s+([^:@]+)(?:@[^:]+)?:\s+<([^>]*)>(.*)$", line.strip())
        if not match:
            continue
        name, _flags, rest = match.groups()
        state = ""
        m = re.search(r"\bstate\s+(\S+)", rest)
        if m:
            state = m.group(1)
        result[name] = {"active": state.upper() == "UP", "state": state}
    return result


def parse_ip_addr(text: str) -> Dict[str, List[Dict[str, Any]]]:
    result: Dict[str, List[Dict[str, Any]]] = {}
    for line in text.splitlines():
        match = re.match(r"^\d+:\s+([^:@\s]+)(?:@\S+)?\s+inet\s+(\d+\.\d+\.\d+\.\d+)/(\d+)", line.strip())
        if match:
            name, ip, prefix = match.groups()
            result.setdefault(name, []).append({"ip": ip, "prefix": int(prefix), "mask": str(ipaddress.IPv4Network("0.0.0.0/%s" % prefix).netmask)})
    return result


WINDOWS_NET_QUERY = r"""
$ErrorActionPreference = 'SilentlyContinue'
$ProgressPreference = 'SilentlyContinue'
$adapters = @(Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, MacAddress, ifIndex, MediaType, PhysicalMediaType, LinkSpeed)
$addresses = @(Get-NetIPAddress -AddressFamily IPv4 | Select-Object InterfaceAlias, IPAddress, PrefixLength, PrefixOrigin)
[pscustomobject]@{ adapters = $adapters; addresses = $addresses } | ConvertTo-Json -Depth 5 -Compress
"""


def _json_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def windows_is_ethernet(name: str, description: str, media: str, physical: str) -> bool:
    text = " ".join([name or "", description or "", media or "", physical or ""]).lower()
    blocked = (
        "wi-fi", "wifi", "wireless", "wlan", "802.11", "bluetooth", "loopback",
        "hyper-v", "vmware", "virtualbox", "vpn", "wan miniport", "npcap",
        "pseudo", "tunnel", "docker", "tailscale", "zerotier", "tap-", "tun",
    )
    if any(word in text for word in blocked):
        return False
    # Physische Ethernet-, USB- und ASIX-Adapter sind LAN. Alles andere ist
    # ebenfalls LAN, sofern es nicht oben als WLAN/VPN/Virtual ausgeschlossen
    # wurde; dadurch bleiben auch ungewoehnlich benannte USB-Dongles waehlbar.
    return True


def parse_windows_interfaces(text: str) -> List[Dict[str, Any]]:
    raw = (text or "").lstrip("\ufeff").strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    if not isinstance(data, dict):
        return []
    adapters = _json_list(data.get("adapters"))
    addresses = _json_list(data.get("addresses"))
    by_alias: Dict[str, List[Dict[str, Any]]] = {}
    for entry in addresses:
        if not isinstance(entry, dict):
            continue
        alias = str(entry.get("InterfaceAlias") or entry.get("Name") or "")
        ip = str(entry.get("IPAddress") or "")
        if not alias or not ip or ip.startswith("127."):
            continue
        try:
            prefix = int(entry.get("PrefixLength", 24))
        except (TypeError, ValueError):
            prefix = 24
        try:
            mask = str(ipaddress.IPv4Network("0.0.0.0/%d" % prefix).netmask)
        except ValueError:
            mask = NETMASK
        by_alias.setdefault(alias, []).append({
            "ip": ip,
            "prefix": prefix,
            "mask": mask,
            "origin": str(entry.get("PrefixOrigin") or ""),
        })
    interfaces: List[Dict[str, Any]] = []
    for entry in adapters:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("Name") or "")
        if not name:
            continue
        description = str(entry.get("InterfaceDescription") or "")
        status = str(entry.get("Status") or "")
        media = str(entry.get("MediaType") or "")
        physical = str(entry.get("PhysicalMediaType") or "")
        is_eth = windows_is_ethernet(name, description, media, physical)
        interfaces.append({
            "name": name,
            "service": description,
            "hardware": description,
            "mac": str(entry.get("MacAddress") or ""),
            "active": status.lower() == "up",
            "ipv4": by_alias.get(name, []),
            "media": media,
            "is_ethernet": is_eth,
            "state": status or "unknown",
            "link_speed": str(entry.get("LinkSpeed") or ""),
        })
    return interfaces


def windows_add_ip_script(
    iface: str,
    ip: str = LAPTOP_IP,
    prefix: int = PREFIX,
    alias_ip: str = "",
    alias_prefix: int = LINK_LOCAL_PREFIX,
) -> str:
    """PowerShell fuer eine zusaetzliche, nicht persistente IPv4-Adresse.

    Die bestehende Konfiguration des Adapters bleibt erhalten. Windows
    waehlt fuer 192.168.0.2 die 192.168.0.1 als Quelladresse; weitere
    Default-Routen werden nicht angelegt. ActiveStore ist zur Laufzeit
    fluechtig; falls das Cmdlet den Store nicht akzeptiert, wird persistent
    nachgelegt und beim Trennen aus beiden Stores entfernt. Optional wird
    im selben UAC-Lauf eine zweite Adresse (Ein-Port-Modus, 169.254.x.x)
    gesetzt.
    """
    lines = [
        "$iface = %s" % _ps_quote(iface),
        "$ip = %s" % _ps_quote(ip),
        "$prefix = %d" % prefix,
        "$existing = @(Get-NetIPAddress -InterfaceAlias $iface -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -eq $ip })",
        "if ($existing.Count -gt 0) {",
        "    Write-Output 'F31_NET_ADDED=no'",
        "} else {",
        "    try {",
        "        New-NetIPAddress -InterfaceAlias $iface -IPAddress $ip -PrefixLength $prefix -PolicyStore ActiveStore -ErrorAction Stop | Out-Null",
        "        Write-Output 'F31_NET_ADDED=yes'",
        "        Write-Output 'F31_NET_STORE=active'",
        "    } catch {",
        "        New-NetIPAddress -InterfaceAlias $iface -IPAddress $ip -PrefixLength $prefix -ErrorAction Stop | Out-Null",
        "        Write-Output 'F31_NET_ADDED=yes'",
        "        Write-Output 'F31_NET_STORE=persistent'",
        "    }",
        "}",
    ]
    if alias_ip:
        lines += [
            "$aliasIp = %s" % _ps_quote(alias_ip),
            "$aliasPrefix = %d" % alias_prefix,
            "$aliasExisting = @(Get-NetIPAddress -InterfaceAlias $iface -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -eq $aliasIp })",
            "if ($aliasExisting.Count -gt 0) {",
            "    Write-Output 'F31_ALIAS_ADDED=no'",
            "} else {",
            "    try {",
            "        New-NetIPAddress -InterfaceAlias $iface -IPAddress $aliasIp -PrefixLength $aliasPrefix -PolicyStore ActiveStore -ErrorAction Stop | Out-Null",
            "        Write-Output 'F31_ALIAS_ADDED=yes'",
            "        Write-Output 'F31_ALIAS_STORE=active'",
            "    } catch {",
            "        New-NetIPAddress -InterfaceAlias $iface -IPAddress $aliasIp -PrefixLength $aliasPrefix -ErrorAction Stop | Out-Null",
            "        Write-Output 'F31_ALIAS_ADDED=yes'",
            "        Write-Output 'F31_ALIAS_STORE=persistent'",
            "    }",
            "}",
        ]
    return "\n".join(lines)


def windows_remove_ip_script(iface: str, ip: str = LAPTOP_IP) -> str:
    return "\n".join([
        "$iface = %s" % _ps_quote(iface),
        "$ip = %s" % _ps_quote(ip),
        "try { Remove-NetIPAddress -InterfaceAlias $iface -IPAddress $ip -PolicyStore ActiveStore -Confirm:$false -ErrorAction SilentlyContinue } catch {}",
        "try { Remove-NetIPAddress -InterfaceAlias $iface -IPAddress $ip -PolicyStore PersistentStore -Confirm:$false -ErrorAction SilentlyContinue } catch {}",
        "try { Remove-NetIPAddress -InterfaceAlias $iface -IPAddress $ip -Confirm:$false -ErrorAction SilentlyContinue } catch {}",
        "Write-Output 'F31_NET_REMOVED=yes'",
    ])


def scan_interfaces(env: Dict[str, Any], only_ethernet: bool = False) -> List[Dict[str, Any]]:
    interfaces: List[Dict[str, Any]] = []
    tools = env.get("tools", {})
    if env.get("system") == "Darwin":
        ports: List[Dict[str, str]] = []
        if tools.get("networksetup"):
            res = run_cmd([tools["networksetup"], "-listallhardwareports"], timeout=10)
            if res.returncode == 0:
                ports = parse_macos_hardwareports(res.stdout)
        ifconfig = tools.get("ifconfig") or "/sbin/ifconfig"
        res = run_cmd([ifconfig], timeout=10)
        blocks = parse_ifconfig(res.stdout) if res.returncode == 0 else {}
        known = set()
        for item in ports:
            device = item.get("device", "")
            if not device:
                continue
            known.add(device)
            block = blocks.get(device, {})
            service = item.get("service", "")
            name_l = service.lower()
            blocked = ("wi-fi", "wifi", "iphone", "bluetooth", "bridge", "vpn")
            is_eth = (not any(word in name_l for word in blocked)
                      and (device.startswith("en") or any(word in name_l for word in ("ethernet", "lan", "usb"))))
            if only_ethernet and not is_eth:
                continue
            interfaces.append({
                "name": device,
                "service": service,
                "hardware": service,
                "mac": block.get("mac") or item.get("mac", ""),
                "active": bool(block.get("active")),
                "ipv4": block.get("ipv4", []),
                "media": block.get("media", ""),
                "is_ethernet": is_eth,
                "state": "active" if block.get("active") else "inactive",
            })
        for device, block in blocks.items():
            if device in known or device == "lo0":
                continue
            is_eth = device.startswith("en")
            if only_ethernet and not is_eth:
                continue
            interfaces.append({
                "name": device,
                "service": "",
                "hardware": "",
                "mac": block.get("mac", ""),
                "active": bool(block.get("active")),
                "ipv4": block.get("ipv4", []),
                "media": block.get("media", ""),
                "is_ethernet": is_eth,
                "state": "active" if block.get("active") else "inactive",
            })
    elif env.get("system") == "Linux":
        link_data = parse_ip_link("")
        addr_data: Dict[str, List[Dict[str, Any]]] = {}
        if tools.get("ip"):
            res = run_cmd([tools["ip"], "-o", "link", "show"], timeout=10)
            if res.returncode == 0:
                link_data = parse_ip_link(res.stdout)
            res = run_cmd([tools["ip"], "-o", "-4", "addr", "show"], timeout=10)
            if res.returncode == 0:
                addr_data = parse_ip_addr(res.stdout)
        names = list(link_data.keys()) or [name for name in _linux_ifaces_from_sysfs() if name != "lo"]
        for name in names:
            if name == "lo":
                continue
            is_eth = (not re.match(r"^(wl|wlan|wifi|ra|docker|veth|br-|virbr|tun|tap)", name)
                      and name != "lo")
            if only_ethernet and not is_eth:
                continue
            state = link_data.get(name, {}).get("state", "")
            active = bool(link_data.get(name, {}).get("active"))
            interfaces.append({
                "name": name,
                "service": "",
                "hardware": "",
                "mac": "",
                "active": active,
                "ipv4": addr_data.get(name, []),
                "media": "",
                "is_ethernet": is_eth,
                "state": state or "unknown",
            })
    elif env.get("system") == "Windows":
        powershell = tools.get("powershell")
        if powershell:
            res = run_cmd([powershell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", WINDOWS_NET_QUERY], timeout=20)
            if res.returncode == 0:
                interfaces = parse_windows_interfaces(res.stdout)
                if only_ethernet:
                    interfaces = [item for item in interfaces if item.get("is_ethernet")]
    else:
        pass
    # Aktive Ethernet-Interfaces zuerst.
    interfaces.sort(key=lambda item: (not item["is_ethernet"], not item["active"], item["name"]))
    return interfaces


def pick_default_interface(interfaces: List[Dict[str, Any]]) -> str:
    for item in interfaces:
        if item["is_ethernet"] and item["active"]:
            return item["name"]
    for item in interfaces:
        if item["is_ethernet"]:
            return item["name"]
    return ""


class ElevatedRunner:
    """Fuehrt Netz-Kommandos lokal mit Admin-Rechten aus (macOS: osascript)."""

    def __init__(self, env: Dict[str, Any], data_dir: Path, log) -> None:
        self.env = env
        self.data_dir = data_dir
        self.log = log
        self.tmp = data_dir / "tmp"
        self.tmp.mkdir(parents=True, exist_ok=True)

    def run(self, script: str, timeout: float = 120.0) -> CommandResult:
        if self.env.get("system") == "Windows":
            return self._run_windows(script, timeout)
        path = self.tmp / ("elevate-%s.sh" % secrets.token_hex(4))
        path.write_text("#!/bin/sh\nset -e\n" + script + "\n", encoding="utf-8")
        path.chmod(0o700)
        try:
            system = self.env.get("system")
            if system == "Darwin":
                if self.env.get("is_admin"):
                    return run_cmd(["/bin/sh", str(path)], timeout=timeout)
                osascript = self.env.get("tools", {}).get("osascript")
                if not osascript:
                    raise InstallerError("osascript is missing; network configuration needs administrator rights")
                # do shell script mit dem Skriptpfad; Pfad ist unter unserem Datenordner und gequotet.
                command = "sh " + shlex.quote(str(path))
                apple = '"' + command.replace("\\", "\\\\").replace('"', '\\"') + '"'
                res = run_cmd([osascript, "-e", "do shell script %s with administrator privileges" % apple], timeout=timeout)
                if res.returncode != 0:
                    msg = clean_text(res.stderr or res.stdout, 300)
                    raise InstallerError("Administrator execution cancelled or failed: " + msg)
                return res
            if system == "Linux":
                if self.env.get("is_admin"):
                    return run_cmd(["/bin/sh", str(path)], timeout=timeout)
                pkexec = self.env.get("tools", {}).get("pkexec")
                if pkexec:
                    res = run_cmd([pkexec, "/bin/sh", str(path)], timeout=timeout)
                    if res.returncode == 0:
                        return res
                    raise InstallerError("pkexec failed: " + clean_text(res.stderr or res.stdout, 300))
                sudo = self.env.get("tools", {}).get("sudo")
                if sudo:
                    res = run_cmd([sudo, "-n", "/bin/sh", str(path)], timeout=timeout)
                    if res.returncode == 0:
                        return res
                    raise InstallerError("sudo requires a password; start the program with sudo")
                raise InstallerError("No administrator rights and no pkexec/sudo available")
            raise InstallerError("Automatic network configuration is not supported on this system")
        finally:
            try:
                path.unlink()
            except OSError:
                pass

    def _run_windows(self, script: str, timeout: float) -> CommandResult:
        powershell = self.env.get("tools", {}).get("powershell")
        if not powershell:
            raise InstallerError("PowerShell is missing; Windows network configuration needs PowerShell")
        token = secrets.token_hex(4)
        script_path = self.tmp / ("elevate-%s.ps1" % token)
        result_path = self.tmp / ("elevate-%s.txt" % token)
        body = script.strip()
        wrapper = (
            "$ErrorActionPreference = 'Stop'\n"
            "$ProgressPreference = 'SilentlyContinue'\n"
            "try {\n"
            "    $out = (& {\n"
            + body + "\n"
            "    } 2>&1 | Out-String).Trim()\n"
            "    if ($out) { Write-Output $out }\n"
            "    Set-Content -LiteralPath " + _ps_quote(str(result_path)) + " -Value $out -Encoding UTF8\n"
            "    exit 0\n"
            "} catch {\n"
            "    $msg = 'F31_WIN_ERROR=' + $_.Exception.Message\n"
            "    Write-Output $msg\n"
            "    Set-Content -LiteralPath " + _ps_quote(str(result_path)) + " -Value $msg -Encoding UTF8\n"
            "    exit 1\n"
            "}\n"
        )
        script_path.write_text(wrapper, encoding="utf-8-sig")
        try:
            result_path.unlink()
        except OSError:
            pass
        argv = [powershell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script_path)]
        try:
            if self.env.get("is_admin"):
                res = run_cmd(argv, timeout=timeout)
                try:
                    if result_path.is_file():
                        log = result_path.read_text(encoding="utf-8-sig", errors="replace").strip()
                        if log and not res.stdout.strip():
                            res.stdout = log
                except OSError:
                    pass
                return res
            argument_string = '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + str(script_path) + '"'
            outer = (
                "$ErrorActionPreference = 'Stop'\n"
                "try {\n"
                "    $p = Start-Process -FilePath " + _ps_quote(powershell) + " -ArgumentList " + _ps_quote(argument_string)
                + " -Verb RunAs -Wait -PassThru -WindowStyle Hidden\n"
                "    exit $p.ExitCode\n"
                "} catch {\n"
                "    [Console]::Error.WriteLine($_.Exception.Message)\n"
                "    exit 1223\n"
                "}\n"
            )
            outer_res = run_cmd([powershell, "-NoProfile", "-NonInteractive", "-Command", outer], timeout=max(timeout, 30.0))
            log = ""
            try:
                if result_path.is_file():
                    log = result_path.read_text(encoding="utf-8-sig", errors="replace").strip()
            except OSError:
                pass
            if not log:
                log = outer_res.stdout.strip()
            stderr = outer_res.stderr.strip()
            return CommandResult(argv, outer_res.returncode, log, stderr, outer_res.timed_out)
        finally:
            for path in (script_path, result_path):
                try:
                    path.unlink()
                except OSError:
                    pass


class NetworkManager:
    def __init__(self, env: Dict[str, Any], data_dir: Path, payload: Payload, log) -> None:
        self.env = env
        self.data_dir = data_dir
        self.payload = payload
        self.log = log
        self.state_dir = data_dir / "network"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.state_dir / "state.json"
        self.settings_file = self.state_dir / "settings.json"
        self.elevated = ElevatedRunner(env, data_dir, log)
        self.interfaces: List[Dict[str, Any]] = []
        self.selected = ""
        self.configured = False
        self.armrest_ready = False
        self.saved: Optional[Dict[str, Any]] = None
        self.one_port = self._read_settings().get("one_port", False) is True

    def _read_settings(self) -> Dict[str, Any]:
        try:
            data = json.loads(self.settings_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write_settings(self) -> None:
        try:
            self.settings_file.write_text(
                json.dumps({"one_port": bool(self.one_port)}, indent=2, sort_keys=True),
                encoding="utf-8",
            )
        except OSError as exc:
            self.log("Einstellungen konnten nicht gespeichert werden: " + clean_text(exc, 200))

    def set_one_port(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if enabled == self.one_port:
            return
        self.one_port = enabled
        self.armrest_ready = False
        self._write_settings()
        self.log(
            "Single-port mode: "
            + ("on (OBD2 check, switch cable, manual radio restart)" if enabled else "off")
        )

    def refresh(self) -> None:
        self.interfaces = scan_interfaces(self.env)
        if self.selected and not any(item["name"] == self.selected for item in self.interfaces):
            self.selected = ""
            self.armrest_ready = False
        if not self.selected:
            self.selected = pick_default_interface(self.interfaces)
        saved = self._read_saved()
        if saved:
            self.saved = saved
            self.configured = True
            if any(item["name"] == saved.get("iface") for item in self.interfaces) and not self.selected:
                self.selected = saved["iface"]

    def _read_saved(self) -> Optional[Dict[str, Any]]:
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else None
        except (OSError, ValueError):
            return None

    def _write_saved(self, data: Dict[str, Any]) -> None:
        self.state_file.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
        self.saved = data
        self.configured = True

    def selected_info(self) -> Optional[Dict[str, Any]]:
        for item in self.interfaces:
            if item["name"] == self.selected:
                return item
        return None

    def state(self) -> Dict[str, Any]:
        info = self.selected_info()
        return {
            "selected": self.selected,
            "configured": self.configured,
            "laptop_ip": LAPTOP_IP,
            "hu_ip": HU_IP,
            "target_ports": list(TARGET_PORTS.keys()),
            "interfaces": self.interfaces,
            "selected_info": info,
            "saved": self.saved,
            "one_port": bool(self.one_port),
            "armrest_ready": bool(self.armrest_ready),
            "link_local": LINK_LOCAL_IP if self.one_port else "",
            "alias_added": bool((self.saved or {}).get("alias_added")),
            "admin_needed": not self.env.get("is_admin", False),
        }

    def can_configure(self) -> bool:
        if self.env.get("system") == "Darwin":
            return self.env.get("tools", {}).get("ifconfig") is not None
        if self.env.get("system") == "Linux":
            return self.env.get("tools", {}).get("ip") is not None
        if self.env.get("system") == "Windows":
            return self.env.get("tools", {}).get("powershell") is not None
        return False

    def set_selected(self, name: str) -> None:
        info = next((item for item in self.interfaces if item["name"] == name), None)
        if info is None:
            raise InstallerError("Interface not found: %s" % name)
        if name != self.selected:
            self.armrest_ready = False
        self.selected = name

    def _current_ipv4(self, iface: str) -> List[Dict[str, Any]]:
        info = next((item for item in self.interfaces if item["name"] == iface), None)
        return list(info.get("ipv4", [])) if info else []

    def _interface_has_ip(self, iface: str, ip: str) -> bool:
        info = next((item for item in self.interfaces if item["name"] == iface), None)
        if info is None:
            return False
        return any(str(item.get("ip") or "") == ip for item in info.get("ipv4", []))

    def up(self) -> None:
        if not self.selected:
            raise InstallerError("No Ethernet interface selected")
        if not self.can_configure():
            raise InstallerError("No ifconfig/network tool found")
        info = self.selected_info()
        if info is None:
            raise InstallerError("Interface not found: %s" % self.selected)
        if not info.get("is_ethernet"):
            raise InstallerError("Select an Ethernet/LAN interface (not Wi-Fi)")
        if not info.get("active"):
            self.log("WARNUNG: Interface %s hat keinen Link (Kabel/Adapter/Zuendung pruefen)" % self.selected)
        original = self._current_ipv4(self.selected)
        alias_wanted = bool(self.one_port)
        alias_preexisting = alias_wanted and any(
            str(item.get("ip") or "") == LINK_LOCAL_IP for item in original
        )
        add_alias = alias_wanted and not alias_preexisting
        system = self.env.get("system")
        if system == "Darwin":
            iface = self.selected
            script_parts = [
                "/sbin/ifconfig %s up" % shlex.quote(iface),
                "/sbin/ifconfig %s inet %s netmask %s" % (
                    shlex.quote(iface), LAPTOP_IP, NETMASK
                ),
            ]
            if add_alias:
                script_parts.append(
                    "/sbin/ifconfig %s inet %s netmask %s alias || exit 1" % (
                        shlex.quote(iface), LINK_LOCAL_IP, LINK_LOCAL_MASK
                    )
                )
            script_parts.append("/usr/sbin/arp -d %s 2>/dev/null || true" % HU_IP)
            script = "\n".join(script_parts)
        elif system == "Linux":
            ip_tool = self.env.get("tools", {}).get("ip")
            if not ip_tool:
                raise InstallerError("iproute2 (ip) is missing")
            script = "%s link set dev %s up\n%s addr replace %s/24 dev %s" % (
                shlex.quote(ip_tool), shlex.quote(self.selected), shlex.quote(ip_tool), LAPTOP_IP, shlex.quote(self.selected)
            )
            if add_alias:
                script += "\n%s addr replace %s/%d dev %s" % (
                    shlex.quote(ip_tool), LINK_LOCAL_IP, LINK_LOCAL_PREFIX, shlex.quote(self.selected)
                )
        elif system == "Windows":
            script = windows_add_ip_script(
                self.selected,
                alias_ip=LINK_LOCAL_IP if add_alias else "",
            )
        else:
            raise InstallerError("Network configuration is not supported on this system")
        res = self.elevated.run(script)
        if system == "Windows" and res.returncode != 0:
            detail = clean_text(res.stderr or res.stdout, 300)
            raise InstallerError("Windows network configuration failed: " + (detail or ("code %d" % res.returncode)))
        added = "F31_NET_ADDED=no" not in res.stdout if system == "Windows" else True
        store = ""
        if "F31_NET_STORE=persistent" in res.stdout:
            store = "persistent"
        elif "F31_NET_STORE=active" in res.stdout:
            store = "active"
        alias_added = False
        if add_alias:
            if system == "Windows":
                if "F31_ALIAS_ADDED=yes" in res.stdout:
                    alias_added = True
                elif "F31_ALIAS_ADDED=no" in res.stdout:
                    alias_preexisting = True
                else:
                    detail = clean_text(res.stderr or res.stdout, 300)
                    raise InstallerError(
                        "Link-local address %s could not be set: %s"
                        % (LINK_LOCAL_IP, detail or ("Code %d" % res.returncode))
                    )
            elif res.returncode == 0:
                alias_added = True
            else:
                detail = clean_text(res.stderr or res.stdout, 300)
                raise InstallerError(
                    "Link-local address %s could not be set: %s"
                    % (LINK_LOCAL_IP, detail or ("Code %d" % res.returncode))
                )
        extra = ""
        if alias_added:
            extra = " + %s/%d (OBD2/ENET)" % (LINK_LOCAL_IP, LINK_LOCAL_PREFIX)
        elif alias_preexisting:
            extra = " + %s/%d (bereits vorhanden)" % (LINK_LOCAL_IP, LINK_LOCAL_PREFIX)
        self.log("Netzwerk gesetzt: %s -> %s/24%s (Rueckgabe %d)" % (
            self.selected, LAPTOP_IP, extra, res.returncode
        ))
        self._write_saved({
            "iface": self.selected,
            "service": info.get("service", ""),
            "system": system,
            "original": original,
            "our_ip": LAPTOP_IP,
            "prefix": PREFIX,
            "added": added,
            "store": store,
            "one_port": bool(self.one_port),
            "link_local": LINK_LOCAL_IP if alias_wanted else "",
            "alias_added": alias_added,
            "created": now_iso(),
        })
        self.refresh()
        self.configured = True

    def down(self) -> None:
        saved = self.saved or self._read_saved()
        if not saved:
            self.configured = False
            return
        iface = saved.get("iface") or self.selected
        system = saved.get("system") or self.env.get("system")
        original = saved.get("original") or []
        alias_ip = saved.get("link_local") if saved.get("alias_added") else ""
        if system == "Darwin":
            script_parts = ["/sbin/ifconfig %s up" % shlex.quote(iface)]
            if alias_ip:
                script_parts.append(
                    "/sbin/ifconfig %s inet %s netmask %s -alias 2>/dev/null || "
                    "/sbin/ifconfig %s inet %s delete 2>/dev/null || true" % (
                        shlex.quote(iface), alias_ip, LINK_LOCAL_MASK,
                        shlex.quote(iface), alias_ip,
                    )
                )
            if original:
                first = original[0]
                script_parts.append("/sbin/ifconfig %s inet %s netmask %s" % (shlex.quote(iface), first.get("ip", LAPTOP_IP), first.get("mask", NETMASK)))
            else:
                # Direkte ifconfig-Aenderung zuruecknehmen: DHCP neu anstossen; ohne DHCP-Server
                # bleibt die Schnittstelle link-local, statt unsere 192.168.0.1 zu behalten.
                script_parts.append("/sbin/ifconfig %s inet %s netmask %s delete 2>/dev/null || true" % (shlex.quote(iface), LAPTOP_IP, NETMASK))
                script_parts.append("/usr/sbin/ipconfig set %s DHCP 2>/dev/null || true" % shlex.quote(iface))
            res = self.elevated.run("\n".join(script_parts))
        elif system == "Linux":
            ip_tool = self.env.get("tools", {}).get("ip") or "ip"
            parts = []
            if alias_ip:
                parts.append("%s addr del %s/%d dev %s 2>/dev/null || true" % (
                    shlex.quote(ip_tool), alias_ip, LINK_LOCAL_PREFIX, shlex.quote(iface)
                ))
            parts.append("%s addr del %s/24 dev %s 2>/dev/null || true" % (shlex.quote(ip_tool), LAPTOP_IP, shlex.quote(iface)))
            for item in original:
                parts.append("%s addr add %s/%s dev %s 2>/dev/null || true" % (
                    shlex.quote(ip_tool), item.get("ip", ""), item.get("prefix", PREFIX), shlex.quote(iface)
                ))
            res = self.elevated.run("\n".join(parts))
        elif system == "Windows":
            scripts: List[str] = []
            if alias_ip:
                scripts.append(windows_remove_ip_script(iface, str(alias_ip)))
            if saved.get("added") is False:
                self.log("Netzwerk: die IP %s war bereits vor dem Installer vorhanden; nichts zu entfernen" % LAPTOP_IP)
            else:
                scripts.append(windows_remove_ip_script(iface))
            if scripts:
                res = self.elevated.run("\n".join(scripts))
                if res.returncode != 0:
                    detail = clean_text(res.stderr or res.stdout, 300)
                    raise InstallerError("Windows network cleanup failed: " + (detail or ("code %d" % res.returncode)))
            else:
                res = CommandResult(["powershell"], 0, "", "")
        else:
            raise InstallerError("Network cleanup is not supported on this system")
        self.log("Netzwerk zurueckgesetzt: %s (Rueckgabe %d)" % (iface, res.returncode))
        try:
            self.state_file.unlink()
        except OSError:
            pass
        self.saved = None
        self.configured = False
        self.armrest_ready = False
        self.refresh()

    def ensure_link_local(self) -> None:
        """Die 169.254.x.x-Adresse fuer OBD2/ENET auf der HU-Schnittstelle ergaenzen.

        Wird gebraucht, wenn der Ein-Port-Modus erst aktiviert wurde, nachdem
        192.168.0.1/24 schon gesetzt war, oder wenn die Adresse sonst fehlt.
        """
        if not self.one_port:
            return
        self.refresh()
        if not self.selected:
            return
        if self._interface_has_ip(self.selected, LINK_LOCAL_IP):
            self._record_link_local(False)
            return
        system = self.env.get("system")
        if system == "Darwin":
            script = "/sbin/ifconfig %s inet %s netmask %s alias" % (
                shlex.quote(self.selected), LINK_LOCAL_IP, LINK_LOCAL_MASK
            )
        elif system == "Linux":
            ip_tool = self.env.get("tools", {}).get("ip")
            if not ip_tool:
                raise InstallerError("iproute2 (ip) is missing")
            script = "%s addr replace %s/%d dev %s" % (
                shlex.quote(ip_tool), LINK_LOCAL_IP, LINK_LOCAL_PREFIX, shlex.quote(self.selected)
            )
        elif system == "Windows":
            script = windows_add_ip_script(self.selected, LINK_LOCAL_IP, LINK_LOCAL_PREFIX)
        else:
            raise InstallerError("Link-local addresses are not supported on this system")
        res = self.elevated.run(script)
        if res.returncode != 0:
            detail = clean_text(res.stderr or res.stdout, 300)
            raise InstallerError(
                "Link-local address %s could not be set: %s"
                % (LINK_LOCAL_IP, detail or ("Code %d" % res.returncode))
            )
        added = True
        if system == "Windows":
            added = "F31_NET_ADDED=yes" in res.stdout
        self.refresh()
        if not self._interface_has_ip(self.selected, LINK_LOCAL_IP):
            raise InstallerError("Link-local address %s is not visible after setting it" % LINK_LOCAL_IP)
        self._record_link_local(added)
        self.log(
            "Netzwerk: %s hat zusaetzlich %s/%d (OBD2/ENET)"
            % (self.selected, LINK_LOCAL_IP, LINK_LOCAL_PREFIX)
        )

    def _record_link_local(self, alias_added: bool) -> None:
        saved = dict(self.saved or self._read_saved() or {})
        if not saved:
            info = self.selected_info() or {}
            saved = {
                "iface": self.selected,
                "service": info.get("service", ""),
                "system": self.env.get("system"),
                "original": [],
                "our_ip": LAPTOP_IP,
                "prefix": PREFIX,
                "added": False,
                "store": "",
                "created": now_iso(),
            }
        saved["one_port"] = True
        saved["link_local"] = LINK_LOCAL_IP
        saved["alias_added"] = bool(saved.get("alias_added")) or bool(alias_added)
        self._write_saved(saved)

    def probe_hu(self, timeout: float = 0.7) -> Dict[str, Any]:
        ports: Dict[str, Any] = {}
        for port, label in TARGET_PORTS.items():
            start = time.monotonic()
            ok = False
            error = ""
            try:
                sock = socket.create_connection((HU_IP, port), timeout=timeout)
                ok = True
                sock.close()
            except OSError as exc:
                error = clean_text(exc, 80)
            ports[str(port)] = {"open": ok, "label": label, "time_ms": int((time.monotonic() - start) * 1000), "error": error}
        info = self.selected_info() or {}
        return {
            "address": HU_IP,
            "ports": ports,
            "ssh_open": bool(ports.get("22", {}).get("open")),
            "dlt_open": bool(ports.get("3490", {}).get("open")),
            "logger_open": bool(ports.get("3804", {}).get("open")) or bool(ports.get("3806", {}).get("open")),
            "link": bool(info.get("active")),
            "interface": self.selected,
            "checked": now_iso(),
        }


# --------------------------------------------------------------------------- #
# SSH und Remote-Ausfuehrung
# --------------------------------------------------------------------------- #
def ssh_major_minor(version_text: str) -> Tuple[int, int]:
    match = re.search(r"OpenSSH[^\d]*(\d+)\.(\d+)", version_text or "")
    if match:
        return int(match.group(1)), int(match.group(2))
    return 0, 0


class SshClient:
    """System-ssh (OpenSSH) mit Legacy-Optionen fuer den alten EntryNav-sshd."""

    def __init__(
        self,
        env: Dict[str, Any],
        data_dir: Path,
        host: str = HU_IP,
        port: int = 22,
        user: str = "root",
        hostkey_path: Optional[Path] = None,
        log=None,
    ) -> None:
        self.env = env
        self.data_dir = data_dir
        self.host = host
        self.port = port
        self.user = user
        self.log = log or (lambda message: None)
        self.ssh = env.get("tools", {}).get("ssh") or "ssh"
        self.key_dir = data_dir / "ssh"
        self.key_dir.mkdir(parents=True, exist_ok=True)
        self.key_file = self.key_dir / "id_rsa"
        self.known_hosts = data_dir / "known_hosts"
        self.ssh_major, self.ssh_minor = ssh_major_minor(env.get("ssh_version", ""))
        self.ensure_key()
        self.strict = self.known_hosts.is_file() and bool(self.known_hosts.read_text(encoding="utf-8").strip())
        if hostkey_path is not None and hostkey_path.is_file():
            try:
                self.install_known_hosts(hostkey_path.read_text(encoding="utf-8").strip())
            except OSError as exc:
                self.log("Hostschluessel nicht lesbar: " + clean_text(exc))

    @property
    def public_key(self) -> str:
        pub = self.key_dir / "id_rsa.pub"
        try:
            return pub.read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def ensure_key(self) -> None:
        if self.key_file.is_file() and (self.key_dir / "id_rsa.pub").is_file():
            return
        ssh_keygen = self.env.get("tools", {}).get("ssh-keygen") or shutil.which("ssh-keygen")
        if not ssh_keygen:
            raise InstallerError("ssh-keygen fehlt; bitte OpenSSH-Client installieren")
        for path in (self.key_file, self.key_dir / "id_rsa.pub"):
            try:
                path.unlink()
            except OSError:
                pass
        res = run_cmd([
            ssh_keygen, "-q", "-t", "rsa", "-b", "2048", "-N", "", "-C", "f31-carplay-installer",
            "-f", str(self.key_file),
        ], timeout=30)
        if res.returncode != 0 or not self.key_file.is_file():
            raise InstallerError("SSH-Schluessel konnte nicht erzeugt werden: " + clean_text(res.stderr, 200))
        try:
            self.key_file.chmod(0o600)
        except OSError:
            pass

    def install_known_hosts(self, public_key: str) -> None:
        public_key = (public_key or "").strip()
        if not public_key:
            return
        (self.key_dir / "hu_host_rsa.pub").write_text(public_key + "\n", encoding="utf-8")
        self._write_known_hosts(public_key)
        self.strict = True

    def _write_known_hosts(self, public_key: str) -> None:
        # known_hosts: Host (ohne Port, da 22) + Schluesseltyp + Blob.
        fields = public_key.split()
        if len(fields) >= 2:
            host_token = self.host if self.port == 22 else "[%s]:%d" % (self.host, self.port)
            line = "%s %s %s\n" % (host_token, fields[0], fields[1])
            self.known_hosts.write_text(line, encoding="utf-8")

    def base_options(self, key_auth: bool = True, strict: bool = True) -> List[str]:
        options = [
            "-T",
            "-p", str(self.port),
            "-o", "ConnectTimeout=6",
            "-o", "ServerAliveInterval=10",
            "-o", "ServerAliveCountMax=2",
            "-o", "KexAlgorithms=+diffie-hellman-group14-sha1",
            "-o", "HostKeyAlgorithms=+ssh-rsa",
            "-o", "Ciphers=+aes128-cbc,aes256-cbc,3des-cbc",
            "-o", "MACs=+hmac-sha1",
            "-o", "StrictHostKeyChecking=" + ("yes" if strict else "accept-new"),
            "-o", "UserKnownHostsFile=" + _ssh_path(self.known_hosts),
            "-o", "IdentitiesOnly=yes",
            "-o", "LogLevel=ERROR",
        ]
        if key_auth:
            options += ["-i", _ssh_path(self.key_file), "-o", "PasswordAuthentication=no", "-o", "BatchMode=yes"]
            if self.ssh_major > 8 or (self.ssh_major == 8 and self.ssh_minor >= 5):
                options += ["-o", "PubkeyAcceptedAlgorithms=+ssh-rsa"]
            elif self.ssh_major == 0:
                options += ["-o", "PubkeyAcceptedAlgorithms=+ssh-rsa"]
        else:
            options += [
                "-o", "PasswordAuthentication=yes",
                "-o", "PubkeyAuthentication=no",
                "-o", "BatchMode=no",
                "-o", "NumberOfPasswordPrompts=1",
            ]
        return options

    def _host(self) -> str:
        return "%s@%s" % (self.user, self.host)

    def run(self, command: str, input_bytes: Optional[bytes] = None, timeout: float = 30.0, password: Optional[str] = None) -> CommandResult:
        if password is not None:
            return self._run_password(command, password, input_bytes, timeout)
        argv = [self.ssh] + self.base_options(key_auth=True, strict=self.strict) + [self._host(), command]
        return run_cmd(argv, timeout=timeout, input_bytes=input_bytes)

    def run_script(self, script: str, timeout: float = 60.0, password: Optional[str] = None) -> CommandResult:
        # "sh -s" liest das Skript von stdin; damit sind Anfuehrungszeichen im Skript unkritisch.
        return self.run("sh -s", input_bytes=script.encode("utf-8"), timeout=timeout, password=password)

    def _password_env(self, password: str) -> Dict[str, str]:
        # OpenSSH holt das Passwort ueber SSH_ASKPASS, wenn kein Terminal da ist.
        # Das Passwort steht nur in der Umgebung dieses Unterprozesses.
        if _is_windows():
            askpass = self.env.get("tools", {}).get("askpass")
            if not askpass:
                raise InstallerError("Windows-Askpass-Helfer fehlt (windows/askpass.exe)")
        else:
            askpass = self.key_dir / "askpass.sh"
            askpass.write_text("#!/bin/sh\nprintf '%s\\n' \"$F31_SSH_PASSWORD\"\n", encoding="utf-8")
            try:
                askpass.chmod(0o700)
            except OSError:
                pass
        env = dict(os.environ)
        env["F31_SSH_PASSWORD"] = password
        env["SSH_ASKPASS"] = str(askpass)
        env["SSH_ASKPASS_REQUIRE"] = "force"
        env["DISPLAY"] = env.get("DISPLAY") or "localhost:0"
        return env

    def _run_password(self, command: str, password: str, input_bytes: Optional[bytes], timeout: float) -> CommandResult:
        env = self._password_env(password)
        argv = [self.ssh] + self.base_options(key_auth=False, strict=self.strict) + [self._host(), command]
        return run_cmd(argv, timeout=timeout, input_bytes=input_bytes, env=env)

    def run_bytes(self, command: str, timeout: float = 120.0, password: Optional[str] = None) -> Tuple[int, bytes, str]:
        """Wie run(), liefert stdout aber binaer (fuer Backups und Dateivergleich)."""
        argv = [self.ssh] + self.base_options(key_auth=password is None, strict=self.strict) + [self._host(), command]
        env = self._password_env(password) if password is not None else None
        try:
            creationflags = int(getattr(subprocess, "CREATE_NO_WINDOW", 0)) if _is_windows() else 0
            proc = subprocess.run(
                argv,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout,
                env=env,
                creationflags=creationflags,
            )
            return proc.returncode, proc.stdout, proc.stderr.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            return 124, b"", "Zeitueberschreitung"
        except OSError as exc:
            return 126, b"", str(exc)

    def upload(self, remote_path: str, data: bytes, mode: int = 0o644, password: Optional[str] = None) -> None:
        # Direkt in die Datei schreiben, kein SCP/SFTP (alter sshd, BusyBox).
        command = "umask 077; cat > %s" % shlex.quote(remote_path)
        res = self.run(command, input_bytes=data, timeout=120.0, password=password)
        if res.returncode != 0:
            raise InstallerError("Upload fehlgeschlagen: %s: %s" % (remote_path, clean_text(res.stderr, 300)))
        res = self.run("chmod %o %s" % (mode, shlex.quote(remote_path)), timeout=15.0, password=password)
        if res.returncode != 0:
            raise InstallerError("chmod fehlgeschlagen: %s" % clean_text(res.stderr, 300))

    def test_key_login(self) -> bool:
        res = self.run("id -u", timeout=12.0)
        return res.returncode == 0 and res.stdout.strip() == "0"


class AccessManager:
    """Root-Zugang zur Headunit.

    Drei Wege: vorhandener Debug-SSH (Port 22) mit Schluessel, Root-Passwort
    oder - im Hybrid-Feldmodus nach einem Headunit-Neustart - die DLT-Injection
    in LayerManagerService. Der DLT-Weg wartet auf den frischen
    LayerManager-Start, oeffnet den Debug-SSH und installiert den
    Installer-Schluessel; das temporaere Root-Passwort wird danach aus einer
    Sicherung entfernt.
    """

    def __init__(
        self,
        env: Dict[str, Any],
        data_dir: Path,
        payload: Payload,
        host: str = HU_IP,
        port: int = 22,
        log=None,
    ) -> None:
        self.env = env
        self.data_dir = data_dir
        self.payload = payload
        self.host = host
        self.port = port
        self.log = log or (lambda message: None)
        self._ssh: Optional[SshClient] = None
        self._key_ok = False
        self._password: Optional[str] = None
        self._password_ok = False
        self.needs_password = False
        self.method = ""
        self.message = ""
        self.dlt_open = False
        self.ssh_open = False
        self._last_error = ""

    @property
    def has_root(self) -> bool:
        return self._key_ok or self._password_ok

    def set_probe(self, hu: Dict[str, Any]) -> None:
        self.dlt_open = bool(hu.get("dlt_open"))
        self.ssh_open = bool(hu.get("ssh_open"))

    def state(self) -> Dict[str, Any]:
        if self.has_root:
            state = "ready"
        elif self.needs_password:
            state = "needs_password"
        elif self.dlt_open and not self.ssh_open:
            state = "hybrid"
            if not self.message:
                self.message = (
                    "Hybrid field mode: DLT 3490 is open; restart the headunit after "
                    "starting the installation to get root access"
                )
        elif self.ssh_open:
            state = "needs_password"
        else:
            state = "unknown"
        return {
            "state": state,
            "method": self.method,
            "root": self.has_root,
            "message": self.message,
            "needs_password": self.needs_password,
            "dlt_supported": True,
            "dlt_open": self.dlt_open,
            "ssh_open": self.ssh_open,
            "error": self._last_error,
        }

    def ssh_client(self) -> SshClient:
        if self._ssh is None:
            hostkey = self.payload.dir / HOSTKEY_SOURCE
            self._ssh = SshClient(
                self.env,
                self.data_dir,
                host=self.host,
                port=self.port,
                hostkey_path=hostkey if hostkey.is_file() else None,
                log=self.log,
            )
        return self._ssh

    def _try_key(self) -> bool:
        if not self.ssh_open:
            return False
        try:
            client = self.ssh_client()
        except InstallerError as exc:
            self._last_error = clean_text(exc, 300)
            self.log("SSH-Schluessel nicht nutzbar: " + self._last_error)
            return False
        res = client.run("id -u", timeout=14.0)
        if res.returncode == 0 and res.stdout.strip() == "0":
            self._key_ok = True
            self._password_ok = False
            self._password = None
            self.needs_password = False
            self.method = "ssh-key"
            self.message = "Root via SSH key"
            self._last_error = ""
            self.log("Root access via SSH key confirmed")
            return True
        self._last_error = clean_text(res.stderr or res.stdout, 300)
        return False

    def _verify_password(self, password: str) -> bool:
        if not self.ssh_open:
            self._last_error = "SSH-Port 22 ist nicht offen"
            return False
        try:
            client = self.ssh_client()
        except InstallerError as exc:
            self._last_error = clean_text(exc, 300)
            return False
        res = client.run("id -u", timeout=20.0, password=password)
        if res.returncode == 0 and res.stdout.strip() == "0":
            return True
        self._last_error = clean_text(res.stderr or res.stdout, 400)
        return False

    def _accept_password(self, password: str, message: str) -> bool:
        """Use a verified root password and install the key when the unit allows it."""
        self._password = password
        self._password_ok = True
        self._key_ok = False
        self.needs_password = False
        self.log(message)
        if self._install_key():
            self._key_ok = True
            self._password = None
            self._password_ok = False
            self.method = "ssh-key"
            self.message = "Root via SSH key"
        else:
            self.method = "ssh-password"
            self.message = "Root via SSH password (key could not be installed permanently)"
        return True

    def _install_key(self) -> bool:
        pub = self.ssh_client().public_key
        if not pub:
            self._last_error = "oeffentlicher Schluessel fehlt"
            return False
        quoted = shlex.quote(pub)
        script = """set -e
export LC_ALL=C
LINE=$(grep '^root:' /etc/passwd)
REST=${LINE#root:}
REST=${REST#*:}
REST=${REST#*:}
REST=${REST#*:}
REST=${REST#*:}
HOMEDIR=${REST%%:*}
case "$HOMEDIR" in /*) ;; *) HOMEDIR=/root ;; esac
WASRO=0
if grep ' /home ' /proc/mounts | grep -q ' ro,'; then
    WASRO=1
    mount -o remount,rw /home 2>/dev/null || true
fi
mkdir -p "$HOMEDIR/.ssh"
chmod 700 "$HOMEDIR/.ssh"
AK="$HOMEDIR/.ssh/authorized_keys"
if [ -f "$AK" ] && grep -qxF __PUB__ "$AK"; then
    :
else
    echo __PUB__ >> "$AK"
fi
chmod 600 "$AK"
if [ "$WASRO" = 1 ]; then
    mount -o remount,ro /home 2>/dev/null || true
fi
echo KEY_INSTALLED=yes
"""
        script = script.replace("__PUB__", quoted)
        try:
            res = self.ssh_client().run_script(script, timeout=40.0, password=self._password)
        except InstallerError as exc:
            self._last_error = clean_text(exc, 300)
            return False
        if res.returncode != 0 or "KEY_INSTALLED=yes" not in res.stdout:
            self._last_error = clean_text(res.stderr or res.stdout, 400)
            self.log("SSH-Schluessel konnte nicht in authorized_keys geschrieben werden: " + self._last_error)
            return False
        # Der Key ist nur nutzbar, wenn der Login damit wirklich klappt.
        check = self.ssh_client().run("id -u", timeout=14.0)
        if check.returncode == 0 and check.stdout.strip() == "0":
            self.log("Installer-Schluessel in /root/.ssh/authorized_keys installiert")
            return True
        self._last_error = clean_text(check.stderr or check.stdout, 300)
        return False

    def _try_obd_reset(self) -> bool:
        """Headunit ueber das OBD2/ENET-Kabel neu starten, falls erreichbar."""
        try:
            result = obdmod.reset_headunit(scan_interfaces(self.env), timeout=1.5)
        except Exception as exc:
            self.log("OBD2/ENET: Reset nicht moeglich: " + clean_text(str(exc), 200))
            return False
        if result.get("ok"):
            self.log(
                "OBD2/ENET: ECUReset an die Headunit gesendet (%s -> HU 0x63, Antwort 51 01)"
                % (result.get("gateway") or "?")
            )
            return True
        if result.get("sent"):
            self.log(
                "OBD2/ENET: ECUReset gesendet, aber nicht positiv bestaetigt: "
                + clean_text(result.get("error") or "keine Antwort", 200)
            )
        else:
            self.log("OBD2/ENET: " + clean_text(result.get("error") or "nicht erreichbar", 200))
        return False

    def _obd_gateway_present(self, timeout: float = 0.8) -> bool:
        """Nur feststellen, ob das OBD2/ENET-Kabel noch am Laptop steckt.

        Sendet nur Discovery, keinen Reset. Im Ein-Port-Modus soll der
        Installer erst warten, wenn das Ethernet-Kabel am mittleren Adapter
        steckt; solange der OBD2-Gateway antwortet, ist das Kabel noch auf
        der falschen Seite.
        """
        try:
            candidates = obdmod.discovery_candidates(scan_interfaces(self.env))
        except Exception:
            return False
        for candidate in candidates:
            try:
                if obdmod.discover_gateway(candidate["local"], timeout=timeout):
                    return True
            except (obdmod.ObdError, OSError):
                continue
        return False

    def _dlt_bootstrap(self, reset: bool = True, one_port: bool = False) -> bool:
        """Hybrid-Feldmodus: Root ueber die DLT-Injection, Debug-SSH und Schluessel.

        Der 0x1001-Overflow ist nur sicher, solange das zweite Display noch
        nicht geoeffnet ist. Deshalb wartet der Installer auf einen
        Headunit-Neustart, verbindet sich vor dem LayerManager-Start, sendet
        erst nach den Startlogs einen benignen Warmup und erst nach dessen
        Bestaetigung den Leak.

        Danach wird ein temporaerer Root-Hash gesetzt und der Debug-Modus
        gestartet. Beide Kommandos sind ueber einen zufaelligen mkdir-Guard
        gegen parallele Wiederholungen durch normale Renderer-Wakes geschuetzt.
        Nach der Schluesselinstallation wird /etc/shadow aus /tmp/f
        wiederhergestellt und LayerManager.service neu gestartet, damit der
        ueberschriebene zweite Display-Block verworfen wird.

        ``reset=False`` ist der Zwei-Port-Stock-Versuch: Der OBD2-ECUReset
        wurde vom Aufrufer bereits gesendet, DLT 3490 war vorher nicht offen.
        Dann wird sofort auf den DLT-Port und den frischen LayerManager-Start
        gewartet. ``one_port=True`` ist der Ein-Port-Modus: kein OBD2-Reset;
        die Headunit wird nach dem Kabelwechsel manuell neu gestartet.
        """
        self.needs_password = False
        if not dltmod.TEMP_ROOT_PASSWORD or not dltmod.TEMP_ROOT_HASH:
            self.message = "DLT access needs operator-supplied temporary credentials"
            raise InstallerError(
                "DLT access requires ENTRYNAV_DLT_TEMP_PASSWORD and "
                "ENTRYNAV_DLT_TEMP_HASH; they are not stored in this repository"
            )
        if reset:
            if one_port:
                self.message = "Single-port mode: restart the radio now (ignition off/on) so the car detects the USB adapter"
                self.log(
                    "Single-port mode: restart the radio now (ignition off/on) so it detects "
                    "the USB Ethernet adapter. The installer is waiting for DLT 3490 and the "
                    "LayerManager start."
                )
            else:
                self.message = "Hybrid DLT: preparing the headunit restart"
                self.log(
                    "DLT 3490: hybrid field mode. Trying to reboot the headunit through the OBD2/ENET cable."
                )
                if self._try_obd_reset():
                    self.message = "Hybrid DLT: OBD2 reboot triggered, waiting for the LayerManager start"
                    self.log(
                        "DLT: ECU reset triggered. The headunit is restarting now. Do not turn it off "
                        "and do not unplug Ethernet during the restart."
                    )
                else:
                    self.message = "Hybrid DLT: restart the headunit now, waiting for the LayerManager start"
                    self.log(
                        "DLT: No confirmed OBD2 reset. Restart the headunit manually now; do not turn it "
                        "off and do not unplug Ethernet during the restart."
                    )
        else:
            self.message = "Stock boot race: OBD2 reset triggered, waiting for DLT and the LayerManager start"
            self.log(
                "DLT: OBD2 ECU reset triggered; waiting for the headunit restart and DLT 3490."
            )
        shadow_guard = dltmod.new_guard()
        debug_guard = dltmod.new_guard()
        while debug_guard == shadow_guard:
            debug_guard = dltmod.new_guard()
        try:
            shadow_command = dltmod.build_shadow_temp_command(shadow_guard)
            debug_command = dltmod.build_debug_start_command(debug_guard)
            restore_command = dltmod.build_restore_command(shadow_guard, debug_guard)
        except dltmod.DltError as exc:
            self._last_error = clean_text(str(exc), 400)
            self.message = "DLT access failed"
            raise InstallerError(self.message + ": " + self._last_error) from exc
        try:
            if reset:
                if (not one_port) or self.dlt_open:
                    if not dltmod.wait_for_tcp_closed(self.host, dltmod.DLT_PORT, timeout=15.0):
                        self.log(
                            "Note: DLT 3490 has not closed yet. Restart the headunit manually now; "
                            "the installer keeps waiting."
                        )
                        if not dltmod.wait_for_tcp_closed(self.host, dltmod.DLT_PORT, timeout=285.0):
                            self.message = "DLT: headunit restart not detected"
                            raise InstallerError(
                                self.message + " (port 3490 stayed open); start the installer again and "
                                "restart the headunit while it is waiting"
                            )
                    self.log("DLT: port 3490 closed; waiting for the headunit restart")
                else:
                    self.log("DLT: single-port mode: waiting for DLT 3490 after the manual restart")
            else:
                self.log("DLT: waiting for DLT 3490 after the OBD2 reset")
            session = dltmod.open_dlt_session(self.host, port=dltmod.DLT_PORT, log=self.log)
            with session:
                if not session.wait_for_startup(timeout=25.0):
                    self.message = "DLT: LayerManager start not seen"
                    raise InstallerError(
                        self.message + "; no overflow sent. Restart the headunit and run the installation again."
                    )
                self.log("DLT: LayerManager start detected; display is not open yet")
                if not session.race_warmup(timeout=8.0):
                    self.message = "DLT: warmup not confirmed"
                    raise InstallerError(
                        self.message + "; no overflow sent. Restart the headunit and run the installation again."
                    )
                self.log("DLT: Warmup bestaetigt; Display-Slot vom Installer geoeffnet")
                leak = session.leak()
                self.log(
                    "DLT: libc-Leak ueber %s (libc 0x%08x, system 0x%08x)"
                    % (leak.source, leak.libc_base, leak.system)
                )
                # Der Shadow-Hash muss vor dem Debug-Start sitzen. Der Debug-Start
                # kann die Firewall umstellen; danach ist keine weitere
                # DLT-Verbindung fuer den Ablauf noetig.
                session.run_system(leak.system, shadow_command)
                session.run_system(leak.system, debug_command)
                try:
                    session.quiet()
                except dltmod.DltError as exc:
                    self.log(
                        "DLT: Abschluss-Injection nach Debug-Start nicht bestaetigt: "
                        + clean_text(str(exc), 200)
                    )
                if not dltmod.wait_for_tcp(self.host, self.port, timeout=35.0):
                    raise InstallerError("DLT: debug SSH did not open (port 22 closed)")
                self.ssh_open = True
                self.log("DLT: debug mode active, SSH 22 open")
        except dltmod.DltError as exc:
            self._last_error = clean_text(str(exc), 400)
            self.message = "DLT access failed"
            raise InstallerError(self.message + ": " + self._last_error) from exc
        except InstallerError:
            raise
        except Exception as exc:
            self._last_error = clean_text(str(exc), 400)
            self.message = "DLT access failed"
            raise InstallerError(self.message + ": " + self._last_error) from exc

        client = self.ssh_client()
        verified = False
        last = ""
        end = time.monotonic() + 20.0
        while time.monotonic() < end:
            res = client.run("id -u", timeout=15.0, password=dltmod.TEMP_ROOT_PASSWORD)
            if res.returncode == 0 and res.stdout.strip() == "0":
                verified = True
                break
            last = clean_text(res.stderr or res.stdout or "Login fehlgeschlagen", 300)
            time.sleep(1.0)
        if not verified:
            self._last_error = last
            self.message = "DLT: temporary SSH login failed"
            raise InstallerError(self.message + ": " + self._last_error)
        self.log("DLT: SSH-Passwort-Login als root bestaetigt")
        self.needs_password = False
        self._password = dltmod.TEMP_ROOT_PASSWORD
        self._password_ok = True
        self._key_ok = False

        if not self._install_key():
            # Ein zweiter Versuch ist idempotent und faengt kurze SSH-Stoerungen ab.
            if not self._install_key():
                err = self._last_error
                self._password = None
                self._password_ok = False
                self.message = "DLT: key installation failed"
                raise InstallerError(self.message + (": " + err if err else ""))

        self._key_ok = True
        self._password = None
        self._password_ok = False
        self.needs_password = False
        self.ssh_open = True
        self.method = "ssh-key"
        self.message = "Root via DLT injection + SSH key"
        self.log("DLT: Installer-Schluessel installiert")

        restore = client.run(restore_command, timeout=20.0)
        if restore.returncode != 0:
            self.log(
                "WARNUNG: temporaerer Root-Hash konnte nicht zurueckgesetzt werden: "
                + clean_text(restore.stderr or restore.stdout, 300)
            )
            self.message = "Root via DLT + SSH key (root hash not restored)"
        else:
            self.log("DLT: urspruenglicher Root-Hash wiederhergestellt")
        check = client.run("id -u", timeout=12.0)
        if check.returncode != 0 or check.stdout.strip() != "0":
            self._last_error = clean_text(check.stderr or check.stdout, 300)
            raise InstallerError("SSH key login after DLT not confirmed: " + self._last_error)
        self._password = None
        self._password_ok = False
        self._key_ok = True

        # Der Voll-Overwrite hat den zweiten Display-Block des LayerManager
        # zerstoert. Ein Neustart der HMI-Unit verwirft diesen Zustand, ohne
        # SSH, Debug-Modus oder die Verbindung zu beeinflussen.
        try:
            self.log("DLT: LayerManager.service wird neu gestartet")
            restart = client.run("systemctl restart LayerManager.service", timeout=35.0)
            if restart.returncode != 0:
                self.log(
                    "Hinweis: LayerManager.service meldete beim Neustart einen Fehler: "
                    + clean_text(restart.stderr or restart.stdout, 300)
                )
                self.message = "Root via DLT + SSH key (HMI restart not confirmed)"
            else:
                self.log("DLT: LayerManager.service neu gestartet")
        except InstallerError as exc:
            self.log(
                "Hinweis: LayerManager.service Neustart nicht bestaetigt: "
                + clean_text(str(exc), 300)
            )
            self.message = "Root via DLT + SSH key (HMI restart not confirmed)"
        self.method = "ssh-key"
        return True

    def acquire(self, password: Optional[str] = None, one_port: bool = False) -> bool:
        self._last_error = ""
        if self._password_ok and self._password:
            return True
        if self.has_root and self._key_ok:
            if self._try_key():
                return True
        if self.ssh_open and self._try_key():
            return True
        if self.ssh_open and not password:
            if KNOWN_ROOT_PASSWORD and self._verify_password(KNOWN_ROOT_PASSWORD):
                return self._accept_password(
                    KNOWN_ROOT_PASSWORD, "Known headunit root password confirmed"
                )
            self.needs_password = True
            self.message = "SSH is open; the root password is needed for the first login"
            return False
        if self.ssh_open and password:
            self.log("Checking SSH password")
            if not self._verify_password(password):
                self.needs_password = True
                self.message = "SSH password not accepted"
                raise InstallerError("SSH password not accepted: " + (self._last_error or "login failed"))
            return self._accept_password(password, "Root access via SSH password confirmed")
        if self.dlt_open and not self.ssh_open:
            return self._dlt_bootstrap(one_port=one_port)
        if password and not self.ssh_open:
            raise InstallerError("SSH port 22 is not open; the root password cannot be used here")
        if self.ssh_open:
            self.needs_password = True
            self.message = "SSH is open; the root password is needed for the first login"
            return False
        raise InstallerError("Neither SSH (22) nor DLT (3490) is reachable")

    def acquire_stock_attempt(self, one_port: bool = False) -> bool:
        """Stock-Versuch ohne offene Ports: Neustart, dann DLT-Boot-Race.

        Der Aufrufer hat bereits geprueft, dass weder SSH 22 noch DLT 3490
        offen ist. Fuer diesen Fall wird die Headunit ueber OBD2/ENET neu
        gestartet. Falls sie im Hybrid-Feldmodus hochkommt (und der
        USB-Adapter dann erkannt wird), kann der Boot-Race greifen.
        Mit ``one_port=True`` wird kein OBD2-Reset gesendet. Das Ethernet-Kabel
        muss dann bereits am mittleren USB-Adapter stecken; der Installer wartet
        auf den manuellen Neustart der Headunit und den DLT-Boot-Race.
        """
        self._last_error = ""
        if self.has_root:
            return True
        if self.ssh_open or self.dlt_open:
            return self.acquire(None, one_port=one_port)
        self.needs_password = False
        if one_port:
            self.message = "Single-port mode: checking the Ethernet cable"
            self.log(
                "Single-port mode: neither SSH nor DLT is open. Checking whether the Ethernet cable "
                "is still in the OBD2 adapter."
            )
            if self._obd_gateway_present():
                self.message = "Single-port mode: Ethernet cable is still in the OBD2 adapter"
                raise InstallerError(
                    "Single-port mode: the Ethernet cable is still in the OBD2 adapter. "
                    "Move it to the center-console USB adapter and start again."
                )
            self.log(
                "Single-port mode: no OBD2 reset. The radio will be restarted manually while the "
                "installer waits for DLT 3490."
            )
            return self._dlt_bootstrap(reset=True, one_port=True)
        self.message = "Stock attempt: preparing the OBD2 ECU reset"
        self.log(
            "Stock attempt: neither SSH 22 nor DLT 3490 is open; trying to restart the headunit "
            "through the OBD2/ENET cable."
        )
        if not self._try_obd_reset():
            self.message = "Stock attempt: OBD2/ENET ECU reset not available or not confirmed"
            raise InstallerError(
                "Stock attempt not possible: OBD2/ENET reset not confirmed. Check the OBD2 cable, "
                "the link-local network (169.254.x.x) and the ignition."
            )
        return self._dlt_bootstrap(reset=False)

    def _password_arg(self) -> Optional[str]:
        if self._key_ok:
            return None
        return self._password

    def run_script(self, script: str, timeout: float = 60.0) -> CommandResult:
        if not self.has_root:
            raise InstallerError("Kein Root-Zugang")
        return self.ssh_client().run_script(script, timeout=timeout, password=self._password_arg())

    def download_bytes(self, remote_path: str, timeout: float = 120.0) -> bytes:
        if not self.has_root:
            raise InstallerError("Kein Root-Zugang")
        command = "cat " + shlex.quote(remote_path)
        rc, data, err = self.ssh_client().run_bytes(command, timeout=timeout, password=self._password_arg())
        if rc != 0:
            raise InstallerError("Datei konnte nicht gelesen werden: %s: %s" % (remote_path, clean_text(err, 300)))
        return data

    def upload_bytes(self, remote_path: str, data: bytes, mode: int = 0o600) -> None:
        if not self.has_root:
            raise InstallerError("Kein Root-Zugang")
        self.ssh_client().upload(remote_path, data, mode, password=self._password_arg())


def parse_kv(text: str) -> Dict[str, str]:
    values: Dict[str, str] = {}
    for line in text.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key and re.match(r"^[A-Z0-9_]+$", key):
            values[key] = value.strip()
    return values


def block_between(text: str, begin: str, end: str) -> str:
    if begin not in text:
        return ""
    rest = text.split(begin, 1)[1]
    if end in rest:
        rest = rest.split(end, 1)[0]
    return rest


def run_identity(text: str, marker: str = "F31_IDENTITY=ok") -> Dict[str, str]:
    values = parse_kv(text)
    if marker not in text:
        raise InstallerError("Unerwartete Antwort der Headunit")
    return values


class HuInstaller:
    """Preflight, Backup, Upload, Dienststeuerung, Test und Rollback."""

    def __init__(
        self,
        env: Dict[str, Any],
        data_dir: Path,
        payload: Payload,
        access: AccessManager,
        log=None,
    ) -> None:
        self.env = env
        self.data_dir = data_dir
        self.payload = payload
        self.access = access
        self.log = log or (lambda message: None)
        self.backup_root = BACKUP_ROOT
        self.last_backup: Optional[Dict[str, Any]] = None
        self._load_last_backup()

    def _meta_file(self) -> Path:
        return self.data_dir / "last_backup.json"

    def _load_last_backup(self) -> None:
        try:
            data = json.loads(self._meta_file().read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("id"):
                self.last_backup = data
        except (OSError, ValueError):
            self.last_backup = None

    def _save_last_backup(self, data: Dict[str, Any]) -> None:
        self.last_backup = data
        try:
            self._meta_file().write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
        except OSError as exc:
            self.log("Backup-Metadaten nicht speicherbar: " + clean_text(exc))

    def _script(self, body: str, timeout: float = 120.0) -> CommandResult:
        prefix = "export LC_ALL=C\n"
        res = self.access.run_script(prefix + body, timeout=timeout)
        return res

    def _checked(self, body: str, timeout: float = 120.0, what: str = "Remote-Befehl") -> str:
        res = self._script(body, timeout=timeout)
        if res.returncode != 0:
            detail = clean_text(res.stderr or res.stdout, 500)
            raise InstallerError("%s fehlgeschlagen (Exit %d): %s" % (what, res.returncode, detail))
        return res.stdout

    def hash_remote(self, remote_path: str) -> str:
        return sha256_bytes(self.access.download_bytes(remote_path, timeout=120.0))

    # ------------------------------------------------------------------ #
    # Preflight
    # ------------------------------------------------------------------ #
    def preflight(self) -> Dict[str, Any]:
        body = r"""
echo "KERNEL=$(uname -srm)"
echo "UID_NR=$(id -u)"
echo "ROOT_FS=$(grep ' / ' /proc/mounts 2>/dev/null)"
echo "HOME_MOUNT=$(grep ' /home ' /proc/mounts 2>/dev/null)"
echo "UPTIME=$(cat /proc/uptime 2>/dev/null)"
echo "GST_OK=$(test -x /opt/media/bin/gst-launch-0.10 && echo yes || echo no)"
echo "VMOST_SOCK=$(test -S /run/vmost_sockstream && echo yes || echo no)"
echo "ALSA_A4A=$(grep -q 'pcm.dev_a4a_multimedia' /etc/asound.conf 2>/dev/null && echo yes || echo no)"
echo "ALSA_A4A_ALT=$(grep -q 'pcm.dev_a4a' /etc/asound.conf 2>/dev/null && echo yes || echo no)"
echo "ALSA_MIC=$(grep -q 'pcm.dev_mic' /etc/asound.conf 2>/dev/null && echo yes || echo no)"
echo "SYSTEMCTL_OK=$(command -v systemctl >/dev/null 2>&1 && echo yes || echo no)"
echo "TAR_OK=$(command -v tar >/dev/null 2>&1 && echo yes || echo no)"
echo "GREP_OK=$(command -v grep >/dev/null 2>&1 && echo yes || echo no)"
echo "CP_OK=$(command -v cp >/dev/null 2>&1 && echo yes || echo no)"
echo "STAT_OK=$(command -v stat >/dev/null 2>&1 && echo yes || echo no)"
echo "PIDOF_OK=$(command -v pidof >/dev/null 2>&1 && echo yes || echo no)"
echo "FIND_OK=$(command -v find >/dev/null 2>&1 && echo yes || echo no)"
echo "LS_OK=$(command -v ls >/dev/null 2>&1 && echo yes || echo no)"
if touch /etc/.f31probe-$$ 2>/dev/null; then echo "WRITE_ETC=yes"; rm -f /etc/.f31probe-$$; else echo "WRITE_ETC=no"; fi
echo "VAR_DATA_DIR=$(test -d /var/local/data && echo yes || echo no)"
if touch /var/local/.f31probe-$$ 2>/dev/null; then echo "WRITE_VAR_LOCAL=yes"; rm -f /var/local/.f31probe-$$; else echo "WRITE_VAR_LOCAL=no"; fi
if [ -d /var/local/data ] && touch /var/local/data/.f31probe-$$ 2>/dev/null; then echo "WRITE_VAR_DATA=yes"; rm -f /var/local/data/.f31probe-$$; else echo "WRITE_VAR_DATA=no"; fi
echo "SYSTEMD_DIR=$(test -d /etc/systemd/system && echo yes || echo no)"
if printf '#!/bin/sh\nexit 0\n' > /tmp/.f31exec-$$ 2>/dev/null; then
    chmod 755 /tmp/.f31exec-$$ 2>/dev/null
    if /tmp/.f31exec-$$ >/dev/null 2>&1; then echo "TMP_EXEC=yes"; else echo "TMP_EXEC=no"; fi
    rm -f /tmp/.f31exec-$$
else
    echo "TMP_EXEC=no"
fi
echo "TMP_DF=$(df -k /tmp 2>/dev/null | grep /tmp)"
echo "VAR_DF=$(df -k /var 2>/dev/null | grep /var)"
echo "DATA_DIR=$(test -d /var/local/data/EntryCarPlay && echo yes || echo no)"
echo "PAYLOAD_PRESENT=$(test -f /var/local/data/EntryCarPlay/en1_carplay && echo yes || echo no)"
echo "SERVICE_UNIT=$(test -f /etc/systemd/system/entry-carplay.service && echo yes || echo no)"
echo "SERVICE_ACTIVE=$(systemctl is-active entry-carplay.service 2>/dev/null || true)"
echo "SERVICE_ENABLED=$(systemctl is-enabled entry-carplay.service 2>/dev/null || true)"
echo "CECONN=$(systemctl is-active ceconn 2>/dev/null || true)"
echo "X_PID=$(pidof X 2>/dev/null || true)"
echo "VERSION_MARKER=$(test -f /usr/bin/vmostcdcfb && echo yes || echo no)"
LINE=$(grep '^root:' /etc/shadow 2>/dev/null)
if [ -n "$LINE" ] && [ -n __KNOWN_ROOT_HASH__ ]; then
    REST=${LINE#root:}
    RHASH=${REST%%:*}
    if [ "$RHASH" = __KNOWN_ROOT_HASH__ ]; then echo "ROOT_HASH_KNOWN=yes"; else echo "ROOT_HASH_KNOWN=no"; fi
else
    echo "ROOT_HASH_KNOWN=unknown"
fi
echo "F31_IDENTITY=ok"
"""
        body = body.replace("__KNOWN_ROOT_HASH__", shlex.quote(KNOWN_ROOT_HASH))
        res = self._script(body + "\n", timeout=60.0)
        if "F31_IDENTITY=ok" not in res.stdout:
            raise InstallerError("Vorpruefung lieferte keine gueltige Antwort: " + clean_text(res.stderr or res.stdout, 400))
        kv = parse_kv(res.stdout)
        version_sha = ""
        version_error = ""
        if kv.get("VERSION_MARKER", "no") == "yes":
            try:
                version_sha = self.hash_remote(VERSION_MARKER)
            except InstallerError as exc:
                version_error = str(exc)
        profile = FIRMWARE_PROFILES.get(version_sha)
        version_ok = profile is not None
        version_label = str(profile.get("label", "unknown")) if profile else "unverified"
        tmp_free = self._df_available(kv.get("TMP_DF", ""))
        var_free = self._df_available(kv.get("VAR_DF", ""))
        tools_ok = all(kv.get(name) == "yes" for name in ("SYSTEMCTL_OK", "TAR_OK", "GREP_OK", "CP_OK", "STAT_OK"))
        alsa_a4a = kv.get("ALSA_A4A") == "yes" or kv.get("ALSA_A4A_ALT") == "yes"
        tmp_exec = kv.get("TMP_EXEC") == "yes"
        write_etc = kv.get("WRITE_ETC") == "yes"
        write_var = kv.get("WRITE_VAR_DATA") == "yes" or kv.get("WRITE_VAR_LOCAL") == "yes"
        gst_ok = kv.get("GST_OK") == "yes"
        checks: List[Dict[str, Any]] = []

        def add(cid: str, label: str, ok: bool, detail: str, required: bool = True) -> None:
            checks.append({
                "id": cid,
                "label": label,
                "ok": bool(ok),
                "detail": detail,
                "required": required,
            })

        add("root", "Root access", kv.get("UID_NR") == "0", "uid=" + kv.get("UID_NR", "?"))
        add("firmware", "EntryNav 1 software", version_ok,
            ("%s (vmostcdcfb %s)" % (version_label, version_sha[:16])) if version_ok else
            ("not in the tested list: " + (version_error or version_sha[:16] or "file missing") +
             "; installation is attempted with backup and rollback protection"),
            required=False)
        add("var", "/var writable", write_var, "WRITE_VAR_DATA=%s WRITE_VAR_LOCAL=%s VAR_DATA_DIR=%s" % (
            kv.get("WRITE_VAR_DATA", "?"), kv.get("WRITE_VAR_LOCAL", "?"), kv.get("VAR_DATA_DIR", "?")))
        add("etc", "/etc writable", write_etc, "WRITE_ETC=" + kv.get("WRITE_ETC", "?"))
        add("tools", "System tools", tools_ok, "systemctl=%s tar=%s grep=%s cp=%s stat=%s pidof=%s" % (
            kv.get("SYSTEMCTL_OK", "?"), kv.get("TAR_OK", "?"), kv.get("GREP_OK", "?"), kv.get("CP_OK", "?"),
            kv.get("STAT_OK", "?"), kv.get("PIDOF_OK", "?")))
        add("tmp_exec", "/tmp executable", tmp_exec, "TMP_EXEC=" + kv.get("TMP_EXEC", "?"))
        add("tmp_space", "/tmp free", tmp_free >= 12000, "%d KB free, 12000 KB required" % tmp_free)
        add("var_space", "/var free", var_free >= 30000, "%d KB free" % var_free, required=False)
        add("alsa_out", "ALSA output dev_a4a", alsa_a4a, "dev_a4a_multimedia=%s dev_a4a=%s" % (
            kv.get("ALSA_A4A", "?"), kv.get("ALSA_A4A_ALT", "?")))
        add("alsa_mic", "ALSA microphone dev_mic", kv.get("ALSA_MIC") == "yes", "dev_mic=" + kv.get("ALSA_MIC", "?"))
        add("display", "GStreamer/OMX", gst_ok, "gst-launch-0.10=" + kv.get("GST_OK", "?"))
        add("vmost", "vMOST socket", kv.get("VMOST_SOCK") == "yes", "/run/vmost_sockstream=" + kv.get("VMOST_SOCK", "?"), required=False)
        add("root_hash", "Root hash known", kv.get("ROOT_HASH_KNOWN") == "yes", "known=" + kv.get("ROOT_HASH_KNOWN", "?"), required=False)
        add("ceconn", "ceconn active", kv.get("CECONN") == "active", "CECONN=" + kv.get("CECONN", "?"), required=False)
        add("existing", "Existing installation", True, "Payload=%s Service=%s" % (
            kv.get("PAYLOAD_PRESENT", "?"), kv.get("SERVICE_ACTIVE", "?")), required=False)
        ok = all(item["ok"] for item in checks if item["required"])
        device = {
            "kernel": kv.get("KERNEL", ""),
            "uptime": kv.get("UPTIME", ""),
            "firmware": version_label,
            "version_sha256": version_sha,
            "firmware_profile": str(profile.get("id", "")) if profile else "",
            "firmware_verified": version_ok,
            "root_hash_known": kv.get("ROOT_HASH_KNOWN") == "yes",
            "gst": gst_ok,
            "alsa_out": alsa_a4a,
            "alsa_mic": kv.get("ALSA_MIC") == "yes",
            "vmost": kv.get("VMOST_SOCK") == "yes",
            "data_dir": kv.get("DATA_DIR", "?"),
            "payload_present": kv.get("PAYLOAD_PRESENT") == "yes",
            "service_active": kv.get("SERVICE_ACTIVE", ""),
            "service_enabled": kv.get("SERVICE_ENABLED", ""),
            "ceconn": kv.get("CECONN", ""),
            "tmp_free_kb": tmp_free,
            "var_free_kb": var_free,
            "raw": kv,
        }
        return {"ran": True, "ok": ok, "checks": checks, "device": device}

    @staticmethod
    def _df_available(line: str) -> int:
        parts = (line or "").split()
        if len(parts) >= 4:
            try:
                return int(parts[3])
            except ValueError:
                return 0
        return 0

    # ------------------------------------------------------------------ #
    # Backup
    # ------------------------------------------------------------------ #
    def backup(self) -> Dict[str, Any]:
        body = r"""
mkdir -p /var/local/data
ID=$(date +%Y%m%d-%H%M%S)-$$
B=/var/local/data/EntryCarPlay-backup/$ID
mkdir -p "$B"
if [ -d /var/local/data/EntryCarPlay ]; then echo "DATA_EXISTED=yes"; else echo "DATA_EXISTED=no"; fi
if [ -f /etc/systemd/system/entry-carplay.service ]; then echo "SERVICE_EXISTED=yes"; else echo "SERVICE_EXISTED=no"; fi
if [ -f /etc/systemd/system/multi-user.target.wants/entry-carplay.service ]; then echo "SERVICE_LINK_EXISTED=yes"; else echo "SERVICE_LINK_EXISTED=no"; fi
echo "SERVICE_ENABLED=$(systemctl is-enabled entry-carplay.service 2>/dev/null || true)"
echo "SERVICE_ACTIVE=$(systemctl is-active entry-carplay.service 2>/dev/null || true)"
FILES=""
for p in /var/local/data/EntryCarPlay /etc/systemd/system/entry-carplay.service /etc/systemd/system/multi-user.target.wants/entry-carplay.service /opt/entry-carplay /opt/hmi/data/ro/Plugins/EntryCarPlayDW; do
    if [ -e "$p" ] || [ -L "$p" ]; then FILES="$FILES ${p#/}"; fi
done
if [ -n "$FILES" ]; then
    (cd / && tar -cf "$B/files.tar" $FILES) || { echo "BACKUP_ERROR=tar"; exit 1; }
    echo "TAR_EXISTS=yes"
    echo "TAR_FILES=$FILES"
else
    echo "TAR_EXISTS=no"
    echo "TAR_FILES="
fi
echo "BACKUP_ID=$ID"
echo "BACKUP_DIR=$B"
echo "F31_BACKUP=ok"
"""
        res = self._script(body + "\n", timeout=120.0)
        if res.returncode != 0 or "F31_BACKUP=ok" not in res.stdout:
            raise InstallerError("Backup fehlgeschlagen: " + clean_text(res.stderr or res.stdout, 500))
        kv = parse_kv(res.stdout)
        backup_id = kv.get("BACKUP_ID", "")
        if not backup_id or not re.match(r"^[0-9A-Za-z._-]+$", backup_id):
            raise InstallerError("Backup-ID ungueltig")
        remote_dir = kv.get("BACKUP_DIR", "")
        local_dir = self.data_dir / "backups" / backup_id
        local_dir.mkdir(parents=True, exist_ok=True)
        try:
            local_dir.chmod(0o700)
        except OSError:
            pass
        tar_exists = kv.get("TAR_EXISTS") == "yes"
        local_tar = ""
        if tar_exists:
            data = self.access.download_bytes(remote_dir + "/files.tar", timeout=180.0)
            path = local_dir / "files.tar"
            path.write_bytes(data)
            local_tar = str(path)
        meta = {
            "id": backup_id,
            "remote_dir": remote_dir,
            "tar_exists": tar_exists,
            "local_tar": local_tar,
            "data_existed": kv.get("DATA_EXISTED") == "yes",
            "service_existed": kv.get("SERVICE_EXISTED") == "yes",
            "service_link_existed": kv.get("SERVICE_LINK_EXISTED") == "yes",
            "service_enabled": kv.get("SERVICE_ENABLED", ""),
            "service_active": kv.get("SERVICE_ACTIVE", ""),
            "created": now_iso(),
            "files": kv.get("TAR_FILES", "").split(),
        }
        (local_dir / "manifest.json").write_text(json.dumps(meta, indent=2, sort_keys=True), encoding="utf-8")
        self._save_last_backup(meta)
        self.log("Backup erstellt: %s (%s)" % (backup_id, "mit Archiv" if tar_exists else "keine alten Dateien"))
        return {"done": True, "id": backup_id, "remote_dir": remote_dir, "local_file": local_tar, "message": "Backup in %s" % remote_dir, "meta": meta}

    # ------------------------------------------------------------------ #
    # Installation
    # ------------------------------------------------------------------ #
    def upload_payload(self) -> List[str]:
        if not self.payload.ok:
            raise InstallerError("Payload unvollstaendig: " + self.payload.error)
        files = self.payload.manifest.get("files", [])
        self._checked("mkdir -p %s\nchmod 700 %s\necho STAGE_OK=yes\n" % (shlex.quote(STAGE_ROOT), shlex.quote(STAGE_ROOT)),
                      what="Staging-Verzeichnis")
        verified: List[str] = []
        for entry in files:
            source = str(entry.get("source", ""))
            if not source or "/" in source or source.startswith("."):
                raise InstallerError("Ungueltiger Payload-Dateiname: %s" % source)
            data = (self.payload.dir / source).read_bytes()
            expected = str(entry.get("sha256", ""))
            if sha256_bytes(data) != expected:
                raise InstallerError("Payload-Datei %s passt lokal nicht zur Pruefsumme" % source)
            remote_stage = STAGE_ROOT + "/" + source
            self.access.upload_bytes(remote_stage, data, mode=0o600)
            got = self.access.download_bytes(remote_stage, timeout=120.0)
            if sha256_bytes(got) != expected or len(got) != len(data):
                raise InstallerError("Upload von %s unvollstaendig (SHA-256 weicht ab)" % source)
            verified.append(source)
            self.log("Payload uebertragen und geprueft: %s (%d Bytes)" % (source, len(data)))
        lines = ["set -e", "export LC_ALL=C", "mkdir -p %s /etc/systemd/system" % shlex.quote(INSTALL_ROOT)]
        for entry in files:
            source = str(entry["source"])
            target = str(entry["target"])
            stage = STAGE_ROOT + "/" + source
            tmp = target + ".f31new"
            lines += [
                "rm -f %s" % shlex.quote(tmp),
                "cp %s %s" % (shlex.quote(stage), shlex.quote(tmp)),
                "chmod %s %s" % (str(entry.get("mode", "0644")), shlex.quote(tmp)),
                "mv -f %s %s" % (shlex.quote(tmp), shlex.quote(target)),
            ]
        lines += [
            "[ -f /var/local/data/EntryCarPlay/oem ] || echo bmw > /var/local/data/EntryCarPlay/oem",
            "rm -rf %s" % shlex.quote(STAGE_ROOT),
            "sync",
            "echo INSTALL_FILES=ok",
        ]
        out = self._checked("\n".join(lines) + "\n", what="Dateien installieren")
        if "INSTALL_FILES=ok" not in out:
            raise InstallerError("Installation der Dateien ohne Bestaetigung")
        for entry in files:
            target = str(entry["target"])
            expected = str(entry["sha256"])
            got = self.access.download_bytes(target, timeout=120.0)
            if sha256_bytes(got) != expected:
                raise InstallerError("Datei %s ist auf der Headunit nicht korrekt angekommen" % target)
        return verified

    def configure(self) -> None:
        body = r"""
set -e
export LC_ALL=C
[ -f /var/local/data/EntryCarPlay/oem ] || echo bmw > /var/local/data/EntryCarPlay/oem
systemctl daemon-reload
echo CONFIGURE_OK=yes
"""
        out = self._checked(body + "\n", timeout=40.0, what="Dienstkonfiguration")
        if "CONFIGURE_OK=yes" not in out:
            raise InstallerError("daemon-reload ohne Bestaetigung")

    def start_service(self) -> Dict[str, Any]:
        body = r"""
export LC_ALL=C
systemctl daemon-reload
systemctl enable entry-carplay.service
systemctl restart entry-carplay.service
sleep 2
echo "SERVICE_ACTIVE=$(systemctl is-active entry-carplay.service 2>/dev/null || true)"
echo "SERVICE_ENABLED=$(systemctl is-enabled entry-carplay.service 2>/dev/null || true)"
echo "START_DONE=yes"
"""
        res = self._script(body + "\n", timeout=60.0)
        kv = parse_kv(res.stdout)
        if res.returncode != 0 or "START_DONE=yes" not in res.stdout:
            raise InstallerError("Dienst konnte nicht gestartet werden: " + clean_text(res.stderr or res.stdout, 500))
        return {"active": kv.get("SERVICE_ACTIVE") == "active", "enabled": kv.get("SERVICE_ENABLED", ""), "raw": kv}

    def test(self, wait_seconds: int = 0) -> Dict[str, Any]:
        deadline = time.time() + max(0, wait_seconds)
        last: Dict[str, Any] = {}
        while True:
            info = self._status()
            last = info
            if not wait_seconds or info["service_active"]:
                break
            if time.time() >= deadline:
                break
            time.sleep(2.0)
        info = last
        if info["service_active"]:
            if info["session_active"]:
                info["message"] = "Service running; CarPlay session active"
            elif info["supervisor_started"]:
                info["message"] = "Service running; waiting for an iPhone"
            else:
                info["message"] = "Service active; supervisor still waiting for system start or iPhone"
        else:
            info["message"] = "Service not active"
        return info

    def _status(self) -> Dict[str, Any]:
        body = r"""
echo "SERVICE_ACTIVE=$(systemctl is-active entry-carplay.service 2>/dev/null || true)"
echo "SERVICE_ENABLED=$(systemctl is-enabled entry-carplay.service 2>/dev/null || true)"
echo "SERVICE_UNIT=$(test -f /etc/systemd/system/entry-carplay.service && echo yes || echo no)"
echo "CECONN=$(systemctl is-active ceconn 2>/dev/null || true)"
echo "EN1_PID=$(pidof en1_carplay 2>/dev/null || true)"
echo "GST_PID=$(pidof gst-launch-0.10 2>/dev/null || true)"
echo "SUP_LOG_BEGIN"
cat /tmp/entry-carplay/supervisor.log 2>/dev/null || true
echo "SUP_LOG_END"
echo "SESSION_LIST_BEGIN"
ls -l /tmp/entry-carplay/session-*.log 2>/dev/null || true
echo "SESSION_LIST_END"
echo "IPHONE_VENDORS_BEGIN"
for f in /sys/bus/usb/devices/*/idVendor; do
    if [ -r "$f" ]; then cat "$f"; echo; fi
done
echo "IPHONE_VENDORS_END"
echo "STATUS_DONE=yes"
"""
        res = self._script(body + "\n", timeout=40.0)
        if "STATUS_DONE=yes" not in res.stdout:
            raise InstallerError("Dienststatus nicht lesbar: " + clean_text(res.stderr or res.stdout, 300))
        kv = parse_kv(res.stdout)
        log = block_between(res.stdout, "SUP_LOG_BEGIN", "SUP_LOG_END")
        session_lines = block_between(res.stdout, "SESSION_LIST_BEGIN", "SESSION_LIST_END").strip().splitlines()
        vendors = [line.strip() for line in block_between(res.stdout, "IPHONE_VENDORS_BEGIN", "IPHONE_VENDORS_END").splitlines() if line.strip()]
        service_active = kv.get("SERVICE_ACTIVE") == "active"
        supervisor_started = "started" in log
        session_active = bool(kv.get("EN1_PID", "").strip())
        return {
            "service_active": service_active,
            "service_enabled": kv.get("SERVICE_ENABLED", ""),
            "service_unit": kv.get("SERVICE_UNIT") == "yes",
            "ceconn": kv.get("CECONN", ""),
            "en1_pid": kv.get("EN1_PID", ""),
            "gst_pid": kv.get("GST_PID", ""),
            "supervisor_log": log.strip(),
            "supervisor_started": supervisor_started,
            "session_active": session_active,
            "session_files": [line for line in session_lines if line.strip()],
            "iphone_present": "05ac" in vendors,
            "message": "",
            "checked": now_iso(),
        }

    # ------------------------------------------------------------------ #
    # Rollback
    # ------------------------------------------------------------------ #
    def rollback(self, meta: Dict[str, Any]) -> Dict[str, Any]:
        backup_id = str(meta.get("id", ""))
        if not backup_id or not re.match(r"^[0-9A-Za-z._-]+$", backup_id):
            raise InstallerError("Keine gueltige Backup-ID fuer Rollback")
        remote_dir = str(meta.get("remote_dir") or (BACKUP_ROOT + "/" + backup_id))
        if not remote_dir.startswith(BACKUP_ROOT + "/"):
            raise InstallerError("Ungueltiger Backup-Pfad")
        script = """set -e
export LC_ALL=C
systemctl stop entry-carplay.service >/dev/null 2>&1 || true
systemctl disable entry-carplay.service >/dev/null 2>&1 || true
rm -f /etc/systemd/system/entry-carplay.service
rm -f /etc/systemd/system/entry-carplay.service.f31new
rm -f /etc/systemd/system/multi-user.target.wants/entry-carplay.service
rm -rf /tmp/entry-carplay
rm -rf /var/local/data/EntryCarPlay/.f31-stage
rm -f /var/local/data/EntryCarPlay/en1_carplay
rm -f /var/local/data/EntryCarPlay/entry-carplay-supervisor
rm -f /var/local/data/EntryCarPlay/entry-carplay-cleanup
rm -rf /var/local/data/EntryCarPlay
systemctl daemon-reload
TAR=__TAR__
if [ -f "$TAR" ]; then
    (cd / && tar -xf "$TAR")
fi
systemctl daemon-reload
"""
        if meta.get("service_enabled") in ("enabled", "static") or meta.get("service_link_existed"):
            script += "systemctl enable entry-carplay.service >/dev/null 2>&1 || true\n"
        if meta.get("service_active") == "active" and meta.get("service_existed"):
            script += "systemctl start entry-carplay.service >/dev/null 2>&1 || true\n"
        script += "echo ROLLBACK_OK=yes\n"
        script = script.replace("__TAR__", shlex.quote(remote_dir + "/files.tar"))
        res = self._script(script, timeout=120.0)
        if res.returncode != 0:
            raise InstallerError("Rollback fehlgeschlagen: " + clean_text(res.stderr or res.stdout, 500))
        stat = self._status()
        self.log("Rollback ausgefuehrt (Backup %s)" % backup_id)
        return {"id": backup_id, "state": stat, "message": "Rollback abgeschlossen"}

# --------------------------------------------------------------------------- #
# Laufzeit-/Zustandshilfen
# --------------------------------------------------------------------------- #
def empty_steps() -> List[Dict[str, Any]]:
    return [
        {"id": "network", "label": "Adapter and network", "state": "pending", "detail": ""},
        {"id": "access", "label": "Headunit access", "state": "pending", "detail": ""},
        {"id": "preflight", "label": "Preflight", "state": "pending", "detail": ""},
        {"id": "backup", "label": "Backup", "state": "pending", "detail": ""},
        {"id": "upload", "label": "Upload files", "state": "pending", "detail": ""},
        {"id": "configure", "label": "Set up service", "state": "pending", "detail": ""},
        {"id": "start", "label": "Start service", "state": "pending", "detail": ""},
        {"id": "verify", "label": "Test", "state": "pending", "detail": ""},
    ]


def initial_state() -> Dict[str, Any]:
    build = build_variant_info()
    return {
        "ok": True,
        "version": APP_VERSION,
        "build": build,
        "features": {"esys": bool(build["esys"])},
        "demo": False,
        "time": now_iso(),
        "environment": {},
        "network": {},
        "hu": {"address": HU_IP, "ports": {}, "link": False, "checked": "", "ssh_open": False, "dlt_open": False, "logger_open": False},
        "access": {"state": "unknown", "method": "", "root": False, "message": "", "needs_password": False, "dlt_supported": True},
        "flic": flicmod.empty_state(),
        "hutr": hutrmod.empty_state(),
        "direct": codingmod.empty_state(),
        "auto": {
            "status": "idle", "stage": "", "message": "", "error": "", "started": "",
            "finished": "", "restart_requested": False, "restart_requested_at": "",
        },
        "obd": {
            "ran": False, "ok": False, "gateway": "", "local": "", "interface": "",
            "f101": {"ok": False, "records": [], "error": ""},
            "f028": {"ok": False, "mode": "", "error": ""},
            "error": "", "checked": "",
        },
        "payload": {},
        "knowledge": {"main": "", "docs": []},
        "preflight": {"ran": False, "ok": False, "checks": [], "device": {}},
        "test": {"done": False, "service_active": False, "supervisor_started": False, "session_active": False,
                 "iphone": False, "message": "", "log": "", "checked": "",
                 "passed": False, "attempts": 0, "history": []},
        "backup": {"done": False, "id": "", "remote_dir": "", "local_file": "", "message": ""},
        "install": {"state": "idle", "steps": empty_steps(), "service": SERVICE_NAME, "message": "", "started": "", "finished": ""},
        "rollback": {"available": False, "last": "", "state": "idle", "message": ""},
        "task": {"running": False, "name": "", "label": "", "progress": 0, "error": "", "needs_input": "", "started": ""},
        "steps": {},
        "logs": [],
        "host": {"hostname": "", "lan_ip": "", "port": 8765, "token_required": False},
        "config": {"oem": "bmw", "alsa_out": "dev_a4a_multimedia", "alsa_mic": "dev_mic"},
    }


class App:
    ACTION_LABELS = {
        "refresh": "Check environment",
        "network_up": "Connect network",
        "network_down": "Disconnect network",
        "probe": "Check headunit",
        "obd_probe": "Read vehicle (OBD2)",
        "access": "Test access",
        "flic_prepare": "Prepare FLIC USB file",
        "hutr_scan": "Find E-Sys coding file",
        "hutr_prepare": "Set HUTR to Hybrid",
        "hutr_restore": "Restore original NCD",
        "auto_prepare": "Automatic coding and network preparation",
        "install": "Install CarPlay",
        "test": "Test installation",
        "rollback": "Rollback",
        "restart": "Restart service",
    }

    def __init__(
        self,
        payload_dir: Optional[Path] = None,
        data_dir: Optional[Path] = None,
        knowledge_dir: Optional[Path] = None,
        host: str = HU_IP,
        port: int = 22,
        demo: bool = False,
    ) -> None:
        self.here = Path(__file__).resolve().parent
        self.payload_dir = Path(payload_dir) if payload_dir else self.here / "payload"
        if data_dir is None:
            data_dir = Path(os.environ.get("F31_INSTALLER_DATA", str(Path.home() / ".f31-carplay-installer")))
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        for sub in ("logs", "backups", "tmp", "ssh", "network"):
            try:
                (self.data_dir / sub).mkdir(parents=True, exist_ok=True)
            except OSError:
                pass
        self.host = host
        self.port = port
        self.demo = demo
        self.flic_builder: Optional[flicmod.FlicBuilder] = None
        self.lock = threading.RLock()
        self.logs: List[str] = []
        self.state = initial_state()
        self.state["demo"] = demo
        self.payload = Payload(self.payload_dir)
        self.env = detect_environment(self.payload, self.data_dir)
        self.env["payload_ok"] = self.payload.ok
        self.env["payload_version"] = self.payload.version
        self.network = NetworkManager(self.env, self.data_dir, self.payload, self.log)
        self.access = AccessManager(self.env, self.data_dir, self.payload, host=self.host, port=self.port, log=self.log)
        self.installer = HuInstaller(self.env, self.data_dir, self.payload, self.access, log=self.log)
        self.knowledge_dir = self._find_knowledge_dir(knowledge_dir)
        self._task_thread: Optional[threading.Thread] = None
        self._current_step = ""
        self._active_action = ""
        self.state["payload"] = self.payload.state()
        self.state["environment"] = self.env
        if demo:
            self._setup_demo()
        else:
            self.refresh()
            lock = self._load_direct_lock()
            if lock is not None:
                self.state["direct"] = lock
                self.state["auto"] = {
                    "status": "error",
                    "stage": "coding",
                    "message": "A previous coding restore was not confirmed. Automatic coding and "
                               "installation are locked.",
                    "error": str(lock.get("error") or "Coding restore was not confirmed"),
                    "started": "",
                    "finished": str(lock.get("updated") or now_iso()),
                }
                self.log(
                    "Coding safety lock loaded; automatic coding and installation are blocked",
                    "WARN",
                )

    def _find_knowledge_dir(self, given: Optional[Path]) -> Optional[Path]:
        candidates: List[Path] = []
        if given:
            candidates.append(Path(given))
        candidates += [self.here / "wissen", self.here.parent / "docs", self.here / "docs"]
        for path in candidates:
            if path.is_dir():
                return path
        return None

    # ------------------------------------------------------------------ #
    # Logging / State
    # ------------------------------------------------------------------ #
    def log(self, message: str, level: str = "INFO") -> None:
        line = "[%s] %s%s" % (time.strftime("%H:%M:%S"), (level + ": ") if level not in ("INFO", "") else "", clean_text(message, 600))
        with self.lock:
            self.logs.append(line)
            if len(self.logs) > 500:
                self.logs = self.logs[-500:]
            self.state["logs"] = self.logs[-500:]
        try:
            stamp = time.strftime("%Y-%m-%d %H:%M:%S")
            with (self.data_dir / "installer.log").open("a", encoding="utf-8") as handle:
                handle.write("%s %s\n" % (stamp, clean_text(message, 1000)))
        except OSError:
            pass

    def snapshot(self) -> Dict[str, Any]:
        self._sync_access()
        with self.lock:
            data = copy.deepcopy(self.state)
        data["steps"] = self._step_signals(data)
        return data

    def _step_signals(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Liefert nur Schritte, die ein echter Backend-Zustand belegt.

        Die Web-UI liest /api/state["steps"]. Fehlende Schluessel bleiben ihrer
        eigenen Live-Pruefung oder der manuellen Bestaetigung ueberlassen.
        Der automatische HUTR-Weg meldet "prepare.coding" erst nach dem
        erfolgreichen Schreiben und der CPS-Bestaetigung. Der E-SYS-Weg bleibt
        eine lokale NCD-Vorbereitung und wird nur nach ausdruecklicher
        Bestaetigung oder offenem SSH/DLT als erledigt betrachtet.
        """
        steps: Dict[str, Any] = {}
        obd = data.get("obd") or {}
        if obd.get("ran") and obd.get("ok"):
            detail = ("Gateway " + str(obd.get("gateway"))) if obd.get("gateway") else "OBD2 reachable"
            steps["prepare.obd"] = {"done": True, "detail": detail}
        direct = data.get("direct") or {}
        if direct.get("status") in ("done", "already_hybrid"):
            steps["prepare.coding"] = {
                "done": True,
                "detail": "Automatic coding complete" if direct.get("status") == "done" else "Hybrid mode already active",
            }
        flic = data.get("flic") or {}
        if flic.get("prepared"):
            steps["stick.prepare"] = {"done": True, "detail": str(flic.get("filename") or "Prepared")}
        network = data.get("network") or {}
        info = network.get("selected_info")
        if not info:
            selected = network.get("selected") or ""
            info = next(
                (item for item in network.get("interfaces") or [] if item.get("name") == selected),
                None,
            )
        if network.get("armrest_ready"):
            steps["plug.cable"] = {"done": True, "detail": "Network adapter active"}
        if network.get("configured"):
            steps["connect.network"] = {
                "done": True,
                "detail": "%s/24" % (network.get("laptop_ip") or LAPTOP_IP),
            }
        hu = data.get("hu") or {}
        access = data.get("access") or {}
        install = data.get("install") or {}
        test = data.get("test") or {}
        task = data.get("task") or {}
        if hu.get("ssh_open") or access.get("ssh_open"):
            steps["connect.radio"] = {"done": True, "detail": "SSH 22 open"}
        elif hu.get("dlt_open") or access.get("dlt_open"):
            steps["connect.radio"] = {"done": True, "detail": "DLT 3490 open"}
        elif hu.get("link"):
            steps["connect.radio"] = {"done": True, "detail": "Link active"}
        method = str(access.get("method") or "")
        method_text = {
            "ssh-key": "SSH key (root)",
            "ssh-password": "SSH password (root)",
        }.get(method, method or "root")
        if install.get("state") == "done":
            steps["install.start"] = {"done": True, "detail": "Installed"}
        elif task.get("running") and task.get("name") == "install":
            steps["install.start"] = {"done": True, "detail": "Installation running"}
        elif access.get("root"):
            steps["install.start"] = {"done": True, "detail": "Access is ready"}
        if access.get("root"):
            steps["install.access"] = {"done": True, "detail": method_text}
        if install.get("state") == "done":
            steps["install.copy"] = {"done": True, "detail": "Installed"}
        if test.get("done") and test.get("service_active"):
            steps["finish.service"] = {"done": True, "detail": str(test.get("message") or "Service is running")}
        return steps

    def _sync_access(self) -> None:
        with self.lock:
            self.state["access"] = self.access.state()

    def _sync_network(self) -> None:
        with self.lock:
            self.state["network"] = self.network.state()

    def _sync_env(self) -> None:
        self.env = detect_environment(self.payload, self.data_dir)
        self.env["payload_ok"] = self.payload.ok
        self.env["payload_version"] = self.payload.version
        self.network.env = self.env
        self.access.env = self.env
        self.installer.env = self.env
        with self.lock:
            self.state["environment"] = self.env
            self.state["payload"] = self.payload.state()

    def refresh(self) -> None:
        if self.demo:
            self._refresh_demo()
            return
        self._sync_env()
        self.network.refresh()
        self._sync_network()
        self._sync_access()
        self._load_knowledge()
        with self.lock:
            self.state["host"]["hostname"] = socket.gethostname()
            self.state["host"]["lan_ip"] = self._guess_lan_ip()
            if self.installer.last_backup:
                self.state["rollback"]["available"] = True
                self.state["rollback"]["last"] = self.installer.last_backup.get("id", "")
            if self.state["preflight"].get("ran"):
                pass

    def _guess_lan_ip(self) -> str:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.settimeout(0.2)
            sock.connect(("192.0.2.1", 9))
            return sock.getsockname()[0]
        except OSError:
            return ""
        finally:
            sock.close()

    def set_interface(self, name: str) -> None:
        with self.lock:
            if self.state["task"].get("running"):
                raise InstallerError("Cannot change the Ethernet interface while a task is running")
            if self.demo:
                for item in self.network.interfaces:
                    if item.get("name") == name:
                        self.network.selected = name
                        self._refresh_demo()
                        self.log("Adapter ausgewaehlt: %s" % name)
                        return
                raise InstallerError("Interface nicht gefunden: %s" % name)
            self.network.set_selected(name)
            self._sync_network()
            self.log("Adapter ausgewaehlt: %s" % name)

    def set_one_port(self, enabled: bool) -> None:
        with self.lock:
            if self.state["task"].get("running"):
                raise InstallerError("Cannot change the port mode while a task is running")
            self.network.set_one_port(enabled)
            self._sync_network()
            if self.demo:
                self._refresh_demo()
                return
            self.log(
                "Single-port mode enabled: connect the OBD2/ENET cable to the laptop first and "
                "optionally check it; then move the Ethernet cable to the center-console USB adapter. "
                "No OBD2 reset; the radio is restarted manually."
                if self.network.one_port
                else "Single-port mode disabled: two separate Ethernet interfaces."
            )

    # ------------------------------------------------------------------ #
    # Wissen
    # ------------------------------------------------------------------ #
    def _load_knowledge(self) -> None:
        docs: List[Dict[str, str]] = []
        main = "GESAMTSTAND-2026-12-25.md"
        if self.knowledge_dir and self.knowledge_dir.is_dir():
            files: List[Path] = []
            for path in sorted(self.knowledge_dir.glob("*.md")):
                if path.is_file():
                    files.append(path)
            files.sort(key=lambda p: (p.name != main, p.name.lower()))
            for path in files:
                title = path.stem
                try:
                    with path.open("r", encoding="utf-8", errors="replace") as handle:
                        for _ in range(40):
                            line = handle.readline()
                            if not line:
                                break
                            if line.startswith("#"):
                                title = clean_text(line.lstrip("#").strip(), 120)
                                break
                except OSError:
                    pass
                docs.append({"file": path.name, "title": title, "bytes": str(path.stat().st_size)})
        with self.lock:
            self.state["knowledge"] = {
                "main": main if any(doc["file"] == main for doc in docs) else (docs[0]["file"] if docs else ""),
                "docs": docs,
                "dir": str(self.knowledge_dir) if self.knowledge_dir else "",
            }

    def knowledge_list(self) -> Dict[str, Any]:
        with self.lock:
            return copy.deepcopy(self.state["knowledge"])

    def read_doc(self, name: str) -> Dict[str, str]:
        if not self.knowledge_dir or not self.knowledge_dir.is_dir():
            raise InstallerError("Wissensbasis nicht gefunden")
        if "/" in name or "\\" in name or name.startswith(".") or ".." in name:
            raise InstallerError("Ungueltiger Dokumentname")
        path = self.knowledge_dir / name
        if not path.is_file() or path.suffix.lower() != ".md":
            raise InstallerError("Dokument nicht gefunden: %s" % name)
        data = path.read_text(encoding="utf-8", errors="replace")
        if len(data) > 2000000:
            data = data[:2000000] + "\n\n[gekuerzt]"
        return {"file": name, "content": data}

    # ------------------------------------------------------------------ #
    # Task-Ausfuehrung
    # ------------------------------------------------------------------ #
    def start_action(self, name: str, params: Optional[Dict[str, Any]] = None) -> bool:
        if name not in self.ACTION_LABELS:
            raise InstallerError("Unbekannte Aktion: %s" % name)
        with self.lock:
            if self.state["task"].get("running"):
                return False
            self.state["task"] = {
                "running": True,
                "name": name,
                "label": self.ACTION_LABELS[name],
                "progress": 0,
                "error": "",
                "needs_input": "",
                "started": now_iso(),
            }
            self._active_action = name
            if name == "install":
                self._reset_install()
            if name == "install":
                self.state["install"]["state"] = "running"
                self.state["install"]["started"] = now_iso()
                self.state["install"]["finished"] = ""
                self.state["install"]["message"] = ""
                self._current_step = ""
            self.log("Start: %s" % self.ACTION_LABELS[name])
        params = dict(params or {})
        thread = threading.Thread(target=self._worker, args=(name, params), name="f31-%s" % name, daemon=True)
        self._task_thread = thread
        thread.start()
        return True

    def _worker(self, name: str, params: Dict[str, Any]) -> None:
        error = ""
        try:
            handler = getattr(self, "_act_" + name)
            handler(params)
        except InstallerError as exc:
            error = clean_text(exc, 800)
        except Exception as exc:
            error = "Interner Fehler: " + clean_text(exc, 300)
            self.log(traceback.format_exc(), "ERROR")
        if error:
            self._fail(error)
        with self.lock:
            self.state["task"]["running"] = False
            self.state["task"]["progress"] = 100
            if not self.state["task"].get("needs_input"):
                self.state["task"]["label"] = self.ACTION_LABELS.get(name, name)
        self._active_action = ""

    def _fail(self, message: str) -> None:
        message = clean_text(message, 800)
        with self.lock:
            self.state["task"]["error"] = message
            if self._current_step:
                for step in self.state["install"]["steps"]:
                    if step["id"] == self._current_step and step["state"] == "running":
                        step["state"] = "error"
                        step["detail"] = message
                self.state["install"]["state"] = "error"
                self.state["install"]["message"] = message
                self.state["install"]["finished"] = now_iso()
        self.log("FEHLER: " + message, "ERROR")
        self._sync_access()

    def _reset_install(self) -> None:
        with self.lock:
            self.state["install"] = {
                "state": "idle",
                "steps": empty_steps(),
                "service": SERVICE_NAME,
                "message": "",
                "started": "",
                "finished": "",
            }
            self.state["preflight"] = {"ran": False, "ok": False, "checks": [], "device": {}}
            self.state["test"] = {"done": False, "service_active": False, "supervisor_started": False,
                                  "session_active": False, "iphone": False, "message": "", "log": "", "checked": "",
                                  "passed": False, "attempts": 0, "history": []}
            self._current_step = ""

    def _step(self, step_id: str, state: str, detail: str = "") -> None:
        with self.lock:
            total = len(self.state["install"]["steps"])
            done = 0
            for step in self.state["install"]["steps"]:
                if step["id"] == step_id:
                    step["state"] = state
                    if detail:
                        step["detail"] = clean_text(detail, 400)
                if step["state"] == "done":
                    done += 1
            self._current_step = step_id if state == "running" else ""
            self.state["task"]["progress"] = int(100 * done / max(1, total))
        if state == "running":
            self.log("Step: " + next((s["label"] for s in self.state["install"]["steps"] if s["id"] == step_id), step_id))
        elif detail:
            self.log("%s: %s" % (next((s["label"] for s in self.state["install"]["steps"] if s["id"] == step_id), step_id), detail))

    def _update_preflight(self, data: Dict[str, Any]) -> None:
        with self.lock:
            self.state["preflight"] = {
                "ran": True,
                "ok": bool(data.get("ok")),
                "checks": data.get("checks", []),
                "device": data.get("device", {}),
            }

    @staticmethod
    def _test_record(data: Dict[str, Any], attempt: int) -> Dict[str, Any]:
        return {
            "attempt": int(attempt),
            "passed": bool(data.get("service_active")),
            "service_active": bool(data.get("service_active")),
            "supervisor_started": bool(data.get("supervisor_started")),
            "session_active": bool(data.get("session_active")),
            "message": clean_text(str(data.get("message") or ""), 300),
            "checked": str(data.get("checked") or ""),
        }

    def _update_test(
        self,
        data: Dict[str, Any],
        attempts: int = 1,
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        records = list(history) if history is not None else [self._test_record(data, attempts)]
        with self.lock:
            self.state["test"] = {
                "done": True,
                "service_active": bool(data.get("service_active")),
                "supervisor_started": bool(data.get("supervisor_started")),
                "session_active": bool(data.get("session_active")),
                "iphone": bool(data.get("iphone_present")),
                "message": data.get("message", ""),
                "log": clean_text(data.get("supervisor_log", ""), 4000),
                "checked": data.get("checked", now_iso()),
                "service_enabled": data.get("service_enabled", ""),
                "en1_pid": data.get("en1_pid", ""),
                "passed": bool(data.get("service_active")),
                "attempts": int(attempts),
                "history": records,
            }

    def _update_hu(self, hu: Dict[str, Any]) -> None:
        with self.lock:
            self.state["hu"] = hu
        self.access.set_probe(hu)
        self._sync_access()

    # ------------------------------------------------------------------ #
    # Netzwerk / Zugang
    # ------------------------------------------------------------------ #
    def _ensure_network(self, configure: bool = True) -> Dict[str, Any]:
        if self.demo:
            return dict(self.state["hu"])
        if not self.network.selected:
            raise InstallerError("No Ethernet interface found. Connect the adapter and click 'Detect'.")
        info = self.network.selected_info()
        has_ip = False
        if info:
            has_ip = any(item.get("ip") == LAPTOP_IP for item in info.get("ipv4", []))
        if not has_ip or (self.network.one_port and not self.network.configured):
            if not configure:
                raise InstallerError("Network is not configured")
            self.network.up()
        elif self.network.one_port:
            # Modus erst nach dem Verbinden eingeschaltet: Alias nachziehen.
            self.network.ensure_link_local()
        self._sync_network()
        hu = self.network.probe_hu()
        self._update_hu(hu)
        with self.lock:
            self.state["network"] = self.network.state()
        if hu.get("ssh_open"):
            self.log("Headunit: SSH 22 offen")
        if hu.get("dlt_open"):
            self.log("Headunit: DLT 3490 offen")
        if not hu.get("ssh_open") and not hu.get("dlt_open"):
            self.log("Headunit: keine offenen Ports auf %s" % HU_IP, "WARN")
        return hu

    def _act_refresh(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self._refresh_demo()
        else:
            self.refresh()
        self.log("Environment refreshed")

    # ------------------------------------------------------------------ #
    # FLIC fallback (HUTR=0)
    # ------------------------------------------------------------------ #
    def _flic_state(self) -> Dict[str, Any]:
        with self.lock:
            return dict(self.state.get("flic") or {})

    def _flic_prepared(self) -> bool:
        return bool(self._flic_state().get("prepared"))

    def _flic_waiting(self, hu: Optional[Dict[str, Any]] = None) -> bool:
        """True when a prepared FLIC file is the only path and the HU is not reachable."""
        if self.access.has_root or not self._flic_prepared():
            return False
        if hu is not None:
            ssh_open = bool(hu.get("ssh_open"))
            dlt_open = bool(hu.get("dlt_open"))
        else:
            ssh_open = bool(self.access.ssh_open)
            dlt_open = bool(self.access.dlt_open)
        return not ssh_open and not dlt_open

    def _flic_wait_message(self) -> str:
        state = self._flic_state()
        return flicmod.wait_message(str(state.get("path") or ""), str(state.get("filename") or ""))

    def _prepare_flic_demo(self) -> None:
        try:
            payload = flicmod.prepare_demo(self.data_dir)
        except flicmod.FlicError as exc:
            message = clean_text(exc, 600)
            with self.lock:
                self.state["flic"] = flicmod.error_state(message)
            self.log("FLIC demo: " + message, "ERROR")
            return
        with self.lock:
            self.state["flic"] = payload.state()
        self.log("FLIC file prepared (demo): %s (%d bytes)" % (payload.filename, payload.size))

    def _act_flic_prepare(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self._prepare_flic_demo()
            return
        try:
            client = self.access.ssh_client()
            public_key = client.public_key
        except InstallerError as exc:
            message = clean_text(exc, 600)
            with self.lock:
                self.state["flic"] = flicmod.error_state(message)
            self.log("FLIC: " + message, "ERROR")
            raise InstallerError("FLIC file could not be prepared: " + message)
        try:
            payload = flicmod.prepare(self.data_dir, public_key, builder=self.flic_builder)
        except flicmod.FlicError as exc:
            message = clean_text(exc, 600)
            with self.lock:
                self.state["flic"] = flicmod.error_state(message)
            self.log("FLIC: " + message, "ERROR")
            raise InstallerError("FLIC file could not be prepared: " + message)
        with self.lock:
            self.state["flic"] = payload.state()
        self.log(
            "FLIC file prepared: %s (%d bytes, SHA-256 %s)"
            % (payload.filename, payload.size, payload.sha256)
        )

    def _act_network_up(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.network.configured = True
            self.network.saved = {
                "iface": self.network.selected, "service": "USB 10/100 LAN",
                "system": "Darwin", "original": [],
            }
            self._sync_network()
            current = self.state.get("hu") or {}
            self._update_hu(self._demo_hu(
                ssh_open=bool(current.get("ssh_open")),
                dlt_open=bool(current.get("dlt_open")),
                link=True,
            ))
            self._refresh_demo()
            self.log("Demo: network connected")
            return
        self._ensure_network(True)

    def _act_network_down(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.network.configured = False
            self.network.armrest_ready = False
            self._update_hu(self._demo_hu(link=False))
            self._refresh_demo()
            self.log("Demo: network disconnected")
            return
        self.network.down()
        with self.lock:
            self.state["hu"] = {"address": HU_IP, "ports": {}, "link": False, "checked": "", "ssh_open": False, "dlt_open": False, "logger_open": False}
        self.access.set_probe({})
        self._sync_access()
        self._sync_network()

    def _act_probe(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self._update_hu(self._demo_hu(dlt_open=True, link=True))
            self._refresh_demo()
            self.log("Demo: head unit reachable via DLT 3490")
            return
        hu = self._ensure_network(True)
        if not hu.get("ssh_open") and not hu.get("dlt_open"):
            raise InstallerError("Headunit at %s is not reachable (neither SSH 22 nor DLT 3490 is open)" % HU_IP)

    def _act_obd_probe(self, params: Dict[str, Any]) -> None:
        if self.demo:
            result = {
                "ran": True, "ok": True, "gateway": "169.254.10.20", "local": "169.254.10.21",
                "interface": "OBD-ENET",
                "f101": {"ok": True, "error": "", "records": [
                    {"class": 6, "class_name": "BTLD", "id": "00001ABA", "version": "130.26.1"},
                    {"class": 5, "class_name": "CAFD", "id": "00000DED", "version": "3.15.41"},
                ]},
                "f028": {"ok": True, "mode": "field", "value": 0, "error": ""},
                "error": "", "checked": now_iso(),
            }
        else:
            if self.network.one_port:
                self._ensure_network(True)
            else:
                self.network.refresh()
                self._sync_network()
            result = obdmod.probe(self.network.interfaces, selected=self.network.selected, timeout=2.0)
            result["ran"] = True
            result["checked"] = now_iso()
        with self.lock:
            self.state["obd"] = result
        if not result.get("ok"):
            message = str(result.get("error") or "not reachable")
            self.log("OBD2/ENET: " + message, "WARN")
            raise InstallerError("OBD2/ENET: " + message)
        self.log(obdmod.describe(result))
        mode = (result.get("f028") or {}).get("mode")
        if mode == "debug":
            self.log("OBD2: F028 Debug-Modus aktiv; SSH 22 kann offen sein")
        elif mode == "field":
            self.log("OBD2: F028 Feldmodus; Debug/SSH aus")
        elif mode == "undefined":
            self.log("OBD2: F028-Status undefiniert", "WARN")

    def _act_access(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.access._key_ok = True
            self._sync_access()
            return
        hu = self._ensure_network(True)
        if self._flic_waiting(hu):
            raise InstallerError(self._flic_wait_message())
        password = params.get("password") or None
        ok = self.access.acquire(password, one_port=bool(self.network.one_port))
        self._sync_access()
        if not ok:
            with self.lock:
                self.state["task"]["needs_input"] = "password"
                self.state["task"]["label"] = "Enter root password"
                self.state["task"]["error"] = ""
            self.log("SSH is open; please enter the root password")
            return
        self.log("Access established: " + self.access.method)

    def _ensure_root(self, params: Dict[str, Any]) -> bool:
        if self.access.has_root:
            self._sync_access()
            return True
        if self._flic_waiting():
            raise InstallerError(self._flic_wait_message())
        password = params.get("password") or None
        ok = self.access.acquire(password, one_port=bool(self.network.one_port))
        self._sync_access()
        if not ok:
            with self.lock:
                self.state["task"]["needs_input"] = "password"
                self.state["task"]["label"] = "Enter root password"
                self.state["task"]["error"] = ""
            self.log("SSH is open; please enter the root password")
            return False
        return True

    # ------------------------------------------------------------------ #
    # HUTR: lokale E-Sys-NCD vorbereiten (kein Schreiben auf die HU)
    # ------------------------------------------------------------------ #
    HUTR_DEMO_PATH = "C:/Data/CAF/CAFD_00000DED_003_015_041.ncd"
    HUTR_DEMO_CAFD = "00000DED"
    HUTR_DEMO_VERSION = "003_015_041"
    HUTR_DEMO_ORIGINAL_SHA256 = hashlib.sha256(b"f31-demo-ncd-standard").hexdigest()
    HUTR_DEMO_EDITED_SHA256 = hashlib.sha256(b"f31-demo-ncd-hybrid").hexdigest()

    def _hutr_previous(self) -> Dict[str, Any]:
        with self.lock:
            return copy.deepcopy(self.state.get("hutr") or hutrmod.empty_state())

    def _store_hutr(self, state: Dict[str, Any]) -> None:
        with self.lock:
            self.state["hutr"] = state

    def _hutr_log(self, state: Dict[str, Any]) -> None:
        if state.get("status") == "error":
            message = str(state.get("error") or state.get("message") or "HUTR failed")
            self.log("HUTR: " + message, "ERROR")
            raise InstallerError(message)
        self.log("HUTR: " + str(state.get("message") or state.get("status") or "ok"))

    def _hutr_demo_base(self, previous: Dict[str, Any], hutr_value: int) -> Dict[str, Any]:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        state = hutrmod.empty_state()
        state.update({
            "status": "found",
            "path": self.HUTR_DEMO_PATH,
            "cafd": self.HUTR_DEMO_CAFD,
            "version": self.HUTR_DEMO_VERSION,
            "hutr": hutr_value,
            "hutr_text": "%02X" % hutr_value,
            "candidates": int(previous.get("candidates") or 1),
            "modified": str(previous.get("modified") or stamp),
            "scanned_at": str(previous.get("scanned_at") or stamp),
            "backup": str(previous.get("backup") or ""),
            "original_sha256": str(previous.get("original_sha256") or ""),
            "edited_sha256": str(previous.get("edited_sha256") or ""),
            "prepared_at": str(previous.get("prepared_at") or ""),
        })
        return state

    def _hutr_demo_scan(self) -> Dict[str, Any]:
        previous = self._hutr_previous()
        value = 1 if previous.get("hutr") == 1 else 0
        state = self._hutr_demo_base(previous, value)
        state.update({
            "status": "found",
            "error": "",
            "message": "Demo: selected %s (HUTR %s)." % (
                self.HUTR_DEMO_PATH, "Hybrid" if value == 1 else "Standard"),
        })
        return state

    def _hutr_demo_prepare(self) -> Dict[str, Any]:
        previous = self._hutr_previous()
        already = previous.get("hutr") == 1
        state = self._hutr_demo_base(previous, 1)
        backup = str(previous.get("backup") or "")
        if not backup:
            backup = str(self.data_dir / "backups" / (
                time.strftime("%Y%m%d-%H%M%S") + "_" + Path(self.HUTR_DEMO_PATH).name))
        state.update({
            "status": "already_hybrid" if already else "edited",
            "error": "",
            "backup": backup,
            "original_sha256": str(previous.get("original_sha256") or self.HUTR_DEMO_ORIGINAL_SHA256),
            "edited_sha256": str(previous.get("edited_sha256") or self.HUTR_DEMO_EDITED_SHA256),
            "prepared_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": (
                "Demo: HUTR is already 01 (Hybrid). No file change needed." if already else
                "Demo: HUTR is now 01 (Hybrid) in the local E-Sys NCD. "
                "In E-Sys: Edit NCD/Edit FDL -> Save -> Code NCD, then reboot."
            ),
        })
        return state

    def _hutr_demo_restore(self) -> Dict[str, Any]:
        previous = self._hutr_previous()
        state = self._hutr_demo_base(previous, 0)
        backup = str(previous.get("backup") or "")
        if not backup:
            backup = str(self.data_dir / "backups" / ("demo_" + Path(self.HUTR_DEMO_PATH).name))
        state.update({
            "status": "restored",
            "error": "",
            "backup": backup,
            "original_sha256": str(previous.get("original_sha256") or self.HUTR_DEMO_ORIGINAL_SHA256),
            "edited_sha256": str(previous.get("edited_sha256") or self.HUTR_DEMO_EDITED_SHA256),
            "prepared_at": str(previous.get("prepared_at") or ""),
            "message": "Demo: original NCD restored in the E-Sys CAF folder. "
                       "Re-open it in E-Sys and code it to revert.",
        })
        return state

    def _require_esys_manual(self) -> None:
        if not (self.state.get("features") or {}).get("esys"):
            raise InstallerError("E-SYS manual mode is not included in this build")

    def _act_hutr_scan(self, params: Dict[str, Any]) -> None:
        self._require_esys_manual()
        path = str(params.get("path") or "").strip() or None
        if self.demo:
            state = self._hutr_demo_scan()
        else:
            previous = self._hutr_previous()
            state = hutrmod.scan(path)
            if (state.get("status") == "found" and previous.get("backup")
                    and previous.get("path") == state.get("path")):
                # Restore braucht die gesicherte Datei; ein Scan nach dem
                # Speichern in E-Sys darf die Sicherung desselben NCD nicht verlieren.
                for key in ("backup", "original_sha256", "edited_sha256", "prepared_at"):
                    if previous.get(key):
                        state[key] = previous[key]
        self._store_hutr(state)
        self._hutr_log(state)

    def _act_hutr_prepare(self, params: Dict[str, Any]) -> None:
        self._require_esys_manual()
        path = str(params.get("path") or "").strip() or None
        if self.demo:
            state = self._hutr_demo_prepare()
        else:
            state = hutrmod.prepare(path, self._hutr_previous(), self.data_dir / "backups")
        self._store_hutr(state)
        self._hutr_log(state)

    def _act_hutr_restore(self, params: Dict[str, Any]) -> None:
        self._require_esys_manual()
        path = str(params.get("path") or "").strip() or None
        if self.demo:
            state = self._hutr_demo_restore()
        else:
            state = hutrmod.restore(path, self._hutr_previous(), self.data_dir / "backups")
        self._store_hutr(state)
        self._hutr_log(state)

    # ------------------------------------------------------------------ #
    # Automatische Vorbereitung (direktes Coding + Netzwerk)
    # ------------------------------------------------------------------ #
    @staticmethod
    def _auto_timeout(value: Any, default: float) -> float:
        try:
            number = float(value)
        except (TypeError, ValueError):
            return default
        if number != number:
            return default
        return max(0.0, min(1800.0, number))

    def _auto_update(self, **fields: Any) -> None:
        with self.lock:
            auto = self.state.setdefault("auto", {})
            auto.update(fields)

    def _auto_stage(self, stage: str, message: str) -> None:
        text = clean_text(message, 500)
        with self.lock:
            auto = self.state.setdefault("auto", {})
            auto["stage"] = stage
            auto["message"] = text
        self.log("Automatik: " + text)

    def _auto_progress(self, message: str) -> None:
        text = clean_text(message, 300)
        with self.lock:
            auto = self.state.get("auto") or {}
            if auto.get("status") == "running":
                auto["stage"] = "coding"
                auto["message"] = text

    def _auto_direct_error(self, message: str) -> None:
        state = codingmod.empty_state()
        state.update({
            "status": "error",
            "message": "",
            "error": clean_text(message, 800),
            "updated": now_iso(),
        })
        with self.lock:
            self.state["direct"] = state

    @staticmethod
    def _direct_restore_uncertain(direct: Dict[str, Any]) -> bool:
        if not isinstance(direct, dict) or direct.get("status") != "error" or direct.get("restored"):
            return False
        error = str(direct.get("error") or "")
        fallback = str(direct.get("fallback") or "").strip()
        return bool(
            re.match(r"^restore (?:failed|verification failed)", fallback, re.I)
            or "may not be back on the original coding" in error
        )

    def _direct_lock_path(self) -> Path:
        return self.data_dir / "coding_restore_uncertain.json"

    def _clear_direct_lock(self) -> None:
        if self.demo:
            return
        try:
            self._direct_lock_path().unlink()
        except FileNotFoundError:
            pass
        except OSError as exc:
            self.log("Could not clear coding safety lock: " + clean_text(exc, 200), "ERROR")

    def _persist_direct_lock(self, direct: Dict[str, Any]) -> None:
        if self.demo:
            return
        if not self._direct_restore_uncertain(direct):
            self._clear_direct_lock()
            return
        fields = (
            "status", "message", "error", "vin", "backup", "hutr", "signature_valid",
            "verified", "verification", "verification_attempts", "restored", "fallback",
            "updated",
        )
        payload = {key: direct.get(key) for key in fields}
        path = self._direct_lock_path()
        tmp = path.with_name(path.name + ".tmp")
        try:
            tmp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            try:
                tmp.chmod(0o600)
            except OSError:
                pass
            os.replace(tmp, path)
        except OSError as exc:
            self.log("Could not persist coding safety lock: " + clean_text(exc, 200), "ERROR")

    def _failed_lock_state(self, error: str) -> Dict[str, Any]:
        state = codingmod.empty_state()
        state.update({
            "status": "error",
            "error": clean_text(error, 800),
            "fallback": "restore verification failed: coding safety lock is unreadable",
            "verification": "coding safety lock is present but unreadable",
            "updated": now_iso(),
        })
        return state

    def _load_direct_lock(self) -> Optional[Dict[str, Any]]:
        if self.demo:
            return None
        path = self._direct_lock_path()
        try:
            raw_text = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except OSError as exc:
            self.log("Coding safety lock could not be read: " + clean_text(exc, 200), "ERROR")
            return self._failed_lock_state(
                "Coding safety lock file is unreadable; previous restore state unknown. "
                "Do not resend coding."
            )
        try:
            raw = json.loads(raw_text)
        except ValueError:
            return self._failed_lock_state(
                "Coding safety lock file is corrupt; previous restore state unknown. "
                "Do not resend coding."
            )
        if not isinstance(raw, dict):
            return self._failed_lock_state(
                "Coding safety lock file is invalid; previous restore state unknown. "
                "Do not resend coding."
            )
        state = codingmod.empty_state()
        for key in (
            "status", "message", "error", "vin", "backup", "hutr", "signature_valid",
            "verified", "verification", "verification_attempts", "restored", "fallback",
            "updated",
        ):
            if key in raw:
                state[key] = raw[key]
        state["available"] = bool(codingmod.key_status().get("available"))
        state["status"] = "error"
        state["restored"] = False
        if not self._direct_restore_uncertain(state):
            state["error"] = (
                "Coding safety lock is present but the restore was not confirmed. "
                "Do not resend coding."
            )
            state["fallback"] = "restore verification failed: safety lock present without confirmation"
            state["verification"] = "coding safety lock is present but incomplete"
        return state

    def _obd_gateway_present(self, timeout: float = 0.8) -> bool:
        """Delegiert an den Zugangsteil; nur Discovery, kein Reset."""
        return self.access._obd_gateway_present(timeout=timeout)

    def _f101_software_profile(self, records: List[Dict[str, Any]]) -> str:
        """Return the supported software label from F101, or refuse the car.

        The BTLD/CAFD presence check is not a software-version check: other
        EntryNav generations also carry BTLD 00001ABA and CAFD 00000DED.  Read
        the BTLD, FLSL and SWFL version fields before any coding write.
        """
        versions = set()
        for record in records or []:
            if str(record.get("class_name") or "").upper() not in ("BTLD", "FLSL", "SWFL"):
                continue
            version = str(record.get("version") or "").strip()
            if version:
                versions.add(version)
        supported = {
            (130, 26, 1): "130.026.001",
            (130, 16, 1): "130.016.001",
        }
        if not versions:
            raise InstallerError(
                "Unsupported head unit software profile: F101 has no BTLD/FLSL/SWFL "
                "version. Refusing to write coding; this installer supports only "
                "130.026.001 and 130.016.001."
            )
        labels = set()
        unsupported = []
        for version in sorted(versions):
            parts = version.split(".")
            key = tuple(int(part) for part in parts) if all(part.isdigit() for part in parts) else ()
            if key in supported:
                labels.add(supported[key])
            else:
                unsupported.append(version)
        if unsupported:
            raise InstallerError(
                "Unsupported head unit software profile: F101 reports %s; this installer "
                "supports only 130.026.001 and 130.016.001. Refusing to write coding."
                % ", ".join(unsupported)
            )
        return ", ".join(sorted(labels))

    def _auto_validate_vehicle(self, result: Dict[str, Any]) -> None:
        f101 = result.get("f101") or {}
        if not f101.get("ok"):
            raise InstallerError(
                "OBD2/ENET: F101 could not be read (%s). Refusing to write coding."
                % clean_text(f101.get("error") or "no valid answer", 200)
            )
        records = f101.get("records") or []

        def present(class_name: str, ident: str) -> bool:
            return any(
                str(record.get("class_name") or "").upper() == class_name
                and str(record.get("id") or "").upper() == ident
                for record in records
            )

        missing = []
        if not present("BTLD", "00001ABA"):
            missing.append("BTLD 00001ABA")
        if not present("CAFD", "00000DED"):
            missing.append("CAFD 00000DED")
        if missing:
            raise InstallerError(
                "Unsupported head unit software: %s not found in F101. "
                "Refusing to write coding; use the E-SYS manual path only after checking the car."
                % ", ".join(missing)
            )
        profile = self._f101_software_profile(records)
        self.log("Vehicle check passed: BTLD 00001ABA, CAFD 00000DED, software profile " + profile)

    def _auto_prepare_one_port_link(self) -> bool:
        info = self.network.selected_info()
        if info is None or not info.get("active") or not info.get("is_ethernet"):
            active = [
                item for item in self.network.interfaces
                if item.get("is_ethernet") and item.get("active")
            ]
            if not active:
                return False
            self.network.set_selected(str(active[0].get("name") or ""))
            info = active[0]
        addresses = [
            str(entry.get("ip") or "")
            for entry in info.get("ipv4") or []
        ]
        if any(address.startswith("169.254.") for address in addresses):
            return True
        self.log(
            "Single-port mode: adding the OBD2/ENET link-local address to %s"
            % self.network.selected
        )
        self._ensure_network(True)
        self.network.refresh()
        self._sync_network()
        info = self.network.selected_info()
        addresses = [
            str(entry.get("ip") or "")
            for entry in (info or {}).get("ipv4") or []
        ]
        if not any(address.startswith("169.254.") for address in addresses):
            raise InstallerError(
                "Single-port mode: the OBD2/ENET link-local address could not be confirmed on %s. "
                "Check the Ethernet interface, the cable and admin rights." % self.network.selected
            )
        return True

    def _auto_wait_obd(self, timeout: float) -> Dict[str, Any]:
        deadline = time.monotonic() + self._auto_timeout(timeout, AUTO_OBD_TIMEOUT)
        waiting_logged = False
        one_port_link = False
        while True:
            self.network.refresh()
            self._sync_network()
            if self.network.one_port and not one_port_link:
                one_port_link = self._auto_prepare_one_port_link()
            result = obdmod.probe(
                self.network.interfaces,
                selected=self.network.selected,
                timeout=1.5,
            )
            result["ran"] = True
            result["checked"] = now_iso()
            with self.lock:
                self.state["obd"] = result
            if result.get("ok"):
                self.log(obdmod.describe(result))
                return result
            if time.monotonic() >= deadline:
                detail = clean_text(result.get("error") or "not reachable", 300)
                raise InstallerError(
                    "OBD2/ENET gateway not found: %s. Switch the ignition on, check the "
                    "OBD2/ENET cable and its 169.254.x.x address, then continue automatic "
                    "preparation." % detail
                )
            if not waiting_logged:
                self.log("Waiting for the OBD2/ENET gateway ...")
                waiting_logged = True
            self._auto_update(
                stage="obd",
                message="Waiting for the OBD2/ENET gateway. Switch the ignition on and plug "
                        "the cable into the OBD2 socket and the laptop.",
            )
            time.sleep(min(AUTO_POLL_INTERVAL, max(0.05, deadline - time.monotonic())))

    def _auto_configure_network(self) -> Dict[str, Any]:
        self.network.refresh()
        if not self.network.selected:
            raise InstallerError("No Ethernet interface found for the armrest adapter")
        return self._ensure_network(True)

    def _auto_code(self, result: Dict[str, Any]) -> None:
        status = codingmod.key_status()
        if not status.get("available"):
            raise InstallerError(
                "Automatic coding is not available: "
                + clean_text(status.get("error") or "coding keys missing", 300)
            )
        gateway = str(result.get("gateway") or "").strip()
        local = str(result.get("local") or "").strip()
        if not gateway or not local:
            raise InstallerError("OBD2/ENET gateway or local address is missing")
        self._auto_update(
            stage="coding",
            message="Reading coding data, checking the signature and saving a backup",
        )
        try:
            direct = codingmod.code_hutr(
                gateway,
                local,
                self.data_dir / "backups" / "coding",
                timeout=8.0,
                progress=self._auto_progress,
            )
        except codingmod.CodingError as exc:
            message = clean_text(str(exc), 800)
            rich = getattr(exc, "state", None)
            if isinstance(rich, dict):
                rich_state = dict(rich)
                rich_state["error"] = clean_text(str(rich_state.get("error") or message), 800)
                with self.lock:
                    self.state["direct"] = rich_state
                self._persist_direct_lock(rich_state)
                if rich_state.get("restored"):
                    self.log(
                        "Automatic coding failed; the original coding was restored from backup and verified"
                    )
                else:
                    self.log(
                        "Automatic coding failed; restore not confirmed: "
                        + clean_text(rich_state.get("fallback") or "unknown vehicle state", 300),
                        "ERROR",
                    )
            else:
                self._auto_direct_error(message)
            raise InstallerError("Automatic coding failed: " + message)
        except Exception as exc:
            message = clean_text(str(exc), 800)
            self._auto_direct_error(message)
            raise InstallerError("Automatic coding failed: " + message)
        with self.lock:
            self.state["direct"] = direct
        self._clear_direct_lock()
        self.log("Automatic coding: " + clean_text(direct.get("message") or direct.get("status"), 400))

    def _auto_two_port_candidates(self, obd_iface: str, baseline: set) -> List[Dict[str, Any]]:
        items = [
            item for item in self.network.interfaces
            if item.get("name") != obd_iface
            and item.get("is_ethernet")
            and item.get("active")
        ]

        def score(item: Dict[str, Any]) -> int:
            name = str(item.get("name") or "")
            value = 0
            if name == self.network.selected:
                value += 10 if self.network.configured else 1
            if name not in baseline:
                value += 6
            addresses = [str(entry.get("ip") or "") for entry in item.get("ipv4") or []]
            if any(address.startswith("169.254.") for address in addresses):
                value += 4
            if not addresses:
                value += 3
            return value

        return sorted(items, key=lambda item: (-score(item), str(item.get("name") or "")))

    def _auto_probe_until(self, until: float) -> Dict[str, Any]:
        while True:
            hu = self.network.probe_hu(timeout=0.6)
            self._update_hu(hu)
            with self.lock:
                self.state["network"] = self.network.state()
            if hu.get("ssh_open") or hu.get("dlt_open"):
                return hu
            remaining = until - time.monotonic()
            if remaining <= 0:
                return hu
            time.sleep(min(0.5, max(0.05, remaining)))

    def _auto_restore_candidate(self) -> None:
        try:
            self.network.down()
        except InstallerError as exc:
            self.log(
                "Could not restore the previous network state: " + clean_text(str(exc), 300),
                "WARN",
            )
        with self.lock:
            self.network.armrest_ready = False
            self.state["network"] = self.network.state()
        self._sync_network()

    def _auto_two_port_failure(self, candidates: List[Dict[str, Any]], detail: str = "") -> str:
        names = ", ".join(str(item.get("name") or "") for item in candidates)
        if not names:
            message = (
                "No second active Ethernet interface found for the armrest adapter. Plug the "
                "DUB-E100/AX88772B into the armrest data port and connect it to a second "
                "Ethernet port; keep the OBD2/ENET cable connected."
            )
        else:
            message = (
                "The armrest adapter did not answer on the active Ethernet interface(s) %s: "
                "neither DLT 3490 nor SSH 22 answers on %s. Check the adapter, the cable, the "
                "ignition and that hybrid mode is active; then continue automatic preparation."
                % (names, HU_IP)
            )
        if detail:
            message += " Last configuration error: " + clean_text(detail, 300)
        return message

    def _auto_wait_network_two_port(
        self,
        obd_iface: str,
        timeout: float,
        baseline: Optional[set] = None,
    ) -> None:
        deadline = time.monotonic() + self._auto_timeout(timeout, AUTO_NETWORK_TIMEOUT)
        baseline = set(baseline or ())
        tried: set = set()
        last_config_error = ""
        waiting_logged = False
        while True:
            self.network.refresh()
            self._sync_network()
            candidates = self._auto_two_port_candidates(obd_iface, baseline)
            untried = [
                item for item in candidates
                if str(item.get("name") or "") not in tried
            ]
            if not candidates:
                if not waiting_logged:
                    self._auto_stage(
                        "network",
                        "Plug the USB Ethernet adapter into the armrest data port and connect it to "
                        "a second Ethernet port. Keep the OBD2/ENET cable connected.",
                    )
                    waiting_logged = True
                if time.monotonic() >= deadline:
                    raise InstallerError(self._auto_two_port_failure(candidates, last_config_error))
                time.sleep(min(AUTO_POLL_INTERVAL, max(0.05, deadline - time.monotonic())))
                continue
            if not untried:
                if self.network.configured:
                    self._auto_restore_candidate()
                tried.clear()
                if time.monotonic() >= deadline:
                    raise InstallerError(self._auto_two_port_failure(candidates, last_config_error))
                self._auto_update(
                    stage="network",
                    message="Checked %s; the head unit does not answer yet. Retrying the "
                            "Ethernet interfaces and waiting for DLT 3490 or SSH 22."
                            % ", ".join(str(item.get("name") or "") for item in candidates),
                )
                time.sleep(min(AUTO_POLL_INTERVAL, max(0.05, deadline - time.monotonic())))
                continue
            candidate = untried[0]
            name = str(candidate.get("name") or "")
            if self.network.configured and self.network.selected != name:
                self._auto_restore_candidate()
            if self.network.selected != name:
                self.network.set_selected(name)
            self._auto_update(
                stage="network",
                message="Testing Ethernet interface %s as the armrest adapter. Waiting for "
                        "DLT 3490 or SSH 22 on %s." % (name, HU_IP),
            )
            info = self.network.selected_info()
            has_fixed_ip = bool(
                info and any(
                    str(entry.get("ip") or "") == LAPTOP_IP
                    for entry in info.get("ipv4") or []
                )
            )
            if not self.network.configured or not has_fixed_ip:
                try:
                    self._auto_configure_network()
                except InstallerError as exc:
                    last_config_error = clean_text(str(exc), 300)
                    self.log(
                        "Armrest candidate %s could not be configured: %s" % (name, last_config_error),
                        "WARN",
                    )
                    tried.add(name)
                    if self.network.configured:
                        self._auto_restore_candidate()
                    if time.monotonic() >= deadline:
                        raise InstallerError(self._auto_two_port_failure(candidates, last_config_error))
                    continue
            self.log("Testing armrest candidate: " + name)
            window_end = min(deadline, time.monotonic() + AUTO_TWO_PORT_WINDOW)
            hu = self._auto_probe_until(window_end)
            if hu.get("ssh_open") or hu.get("dlt_open"):
                with self.lock:
                    self.network.armrest_ready = True
                    self.state["network"] = self.network.state()
                self._auto_update(
                    stage="network",
                    message="Armrest adapter %s is connected; the head unit answers on %s."
                            % (name, HU_IP),
                )
                self.log("Armrest adapter selected: " + name)
                return
            tried.add(name)
            self._auto_restore_candidate()
            if time.monotonic() >= deadline:
                raise InstallerError(self._auto_two_port_failure(candidates, last_config_error))

    def _auto_wait_network_one_port(self, obd_iface: str, timeout: float) -> None:
        deadline = time.monotonic() + self._auto_timeout(timeout, AUTO_NETWORK_TIMEOUT)
        if obd_iface:
            self.network.refresh()
            if any(item.get("name") == obd_iface for item in self.network.interfaces):
                self.network.set_selected(obd_iface)
        self._sync_network()
        if not self.network.selected:
            raise InstallerError("No Ethernet interface found for the cable switch")
        self._auto_configure_network()
        with self.lock:
            self.state["network"] = self.network.state()
        self._auto_update(
            stage="network",
            message="Unplug the OBD2/ENET cable and connect the armrest adapter to this Ethernet "
                    "port.",
        )
        info = self.network.selected_info() or {}
        self.log(
            "Single-port network wait on %s (%s); link=%s, speed=%s, waiting for the cable switch"
            % (
                self.network.selected,
                clean_text(str(info.get("service") or info.get("hardware") or "unknown"), 120),
                "up" if info.get("active") else "down",
                clean_text(str(info.get("link_speed") or "unknown"), 60),
            )
        )
        waiting_for_restart_logged = False
        waiting_for_adapter_logged = False
        restart_prompted = False
        obd_gone_since: Optional[float] = None
        while True:
            self.network.refresh()
            self._sync_network()
            info = self.network.selected_info()
            hu = self.network.probe_hu(timeout=0.6)
            self._update_hu(hu)
            with self.lock:
                self.state["network"] = self.network.state()
            link_active = bool(info and info.get("active"))
            obd_present = False
            if link_active:
                obd_present = self._obd_gateway_present(timeout=0.5)
            if link_active and not obd_present and (hu.get("ssh_open") or hu.get("dlt_open")):
                with self.lock:
                    self.network.armrest_ready = True
                    self.state["network"] = self.network.state()
                self._auto_update(
                    stage="network",
                    message="Armrest adapter is connected and the head unit answers on %s."
                            % HU_IP,
                )
                return
            now = time.monotonic()
            if not link_active:
                obd_gone_since = None
                waiting_for_adapter_logged = False
                self._auto_update(
                    stage="network",
                    message="Unplug the OBD2/ENET cable and connect the armrest adapter to this "
                            "Ethernet port.",
                )
            elif obd_present:
                obd_gone_since = None
                if not waiting_for_adapter_logged:
                    self._auto_update(
                        stage="network",
                        message="The OBD2/ENET gateway is still reachable on %s. Unplug the OBD2 "
                                "cable from the laptop and connect the armrest adapter to this "
                                "port." % self.network.selected,
                    )
                    waiting_for_adapter_logged = True
            else:
                if obd_gone_since is None:
                    obd_gone_since = now
                if not waiting_for_restart_logged:
                    self._auto_update(
                        stage="network",
                        message="The OBD2 cable is gone. Waiting for the display to restart and for "
                                "DLT 3490 or SSH 22 on %s." % HU_IP,
                    )
                    waiting_for_restart_logged = True
                if not restart_prompted and (now - obd_gone_since) >= AUTO_ONE_PORT_GRACE:
                    # The coding reset may not bring up the hybrid field profile. Give the
                    # tester one explicit chance to restart the headunit with the adapter
                    # attached, which is the documented condition for usbDLink0 and DLT 3490.
                    restart_prompted = True
                    with self.lock:
                        self.state["auto"].update({
                            "restart_requested": True,
                            "restart_requested_at": now_iso(),
                        })
                    message = (
                        "Restart the radio now: switch the ignition off and on once "
                        "(engine off) while the adapter stays in the armrest and the "
                        "laptop cable stays connected. The installer keeps waiting for "
                        "DLT 3490 or SSH 22 on %s." % HU_IP
                    )
                    self._auto_update(stage="network", message=message)
                    self.log(
                        "Single-port mode: no DLT/SSH after the cable switch; requested one "
                        "manual head-unit restart: " + message,
                        "WARN",
                    )
                    # One full network window after the explicit restart request. It is
                    # extended at most once, so a test without a user stays bounded.
                    deadline = max(
                        deadline,
                        time.monotonic() + self._auto_timeout(timeout, AUTO_NETWORK_TIMEOUT),
                    )
            if time.monotonic() >= deadline:
                if link_active and obd_present:
                    raise InstallerError(
                        "Single-port mode: the OBD2/ENET gateway is still reachable on %s. "
                        "Unplug the OBD2 cable from the laptop and connect the armrest adapter "
                        "to the same port; then continue automatic preparation."
                        % self.network.selected
                    )
                selected = self.network.selected or "unknown"
                raise InstallerError(
                    "Single-port mode: the armrest adapter did not answer on %s via interface %s "
                    "(link %s; manual restart requested: %s). Check the adapter and its USB ID, "
                    "the ignition and that DLT 3490 or SSH 22 opens; then continue automatic "
                    "preparation."
                    % (
                        HU_IP,
                        selected,
                        "up" if link_active else "down",
                        "yes" if restart_prompted else "no",
                    )
                )
            time.sleep(min(AUTO_POLL_INTERVAL, max(0.05, deadline - time.monotonic())))

    def _act_auto_prepare(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self._auto_prepare_demo()
            return
        self._require_payload()
        obd_timeout = self._auto_timeout(params.get("obd_timeout"), AUTO_OBD_TIMEOUT)
        network_timeout = self._auto_timeout(params.get("network_timeout"), AUTO_NETWORK_TIMEOUT)
        baseline_active: set = set()
        if not self.network.one_port:
            self.network.refresh()
            self._sync_network()
            baseline_active = {
                str(item.get("name") or "")
                for item in self.network.interfaces
                if item.get("is_ethernet") and item.get("active")
            }
        with self.lock:
            direct = dict(self.state.get("direct") or {})
            self.state["auto"] = {
                "status": "running",
                "stage": "obd",
                "message": "Starting automatic preparation",
                "error": "",
                "started": now_iso(),
                "finished": "",
                "restart_requested": False,
                "restart_requested_at": "",
            }
        self.log("Automatic preparation started")
        try:
            if self._direct_restore_uncertain(direct):
                raise InstallerError(
                    "Automatic coding is locked because the previous coding restore could not be "
                    "confirmed. Do not resend coding. Keep backup %s and review the log before any "
                    "manual recovery." % (direct.get("backup") or "unknown")
                )
            if direct.get("status") not in ("done", "already_hybrid"):
                self._auto_update(
                    stage="obd",
                    message="Waiting for the OBD2/ENET gateway. Switch the ignition on and plug "
                            "the cable into the OBD2 socket and the laptop.",
                )
                result = self._auto_wait_obd(obd_timeout)
                self._auto_update(
                    stage="coding",
                    message="Gateway %s found; checking the vehicle data" % result.get("gateway", ""),
                )
                self._auto_validate_vehicle(result)
                self._auto_code(result)
            else:
                self.log("Automatic coding already complete; skipping OBD2 and coding")
                self._auto_update(
                    stage="network",
                    message="Coding is already complete; preparing the armrest network.",
                )
            with self.lock:
                obd_state = dict(self.state.get("obd") or {})
            obd_iface = str(obd_state.get("interface") or "")
            if self.network.one_port:
                self._auto_wait_network_one_port(obd_iface, network_timeout)
            else:
                if not obd_iface:
                    raise InstallerError(
                        "OBD2/ENET interface is unknown. Check the OBD2 cable with the OBD2 probe "
                        "before automatic network preparation."
                    )
                self._auto_wait_network_two_port(obd_iface, network_timeout, baseline_active)
            with self.lock:
                self.state["auto"].update({
                    "status": "done",
                    "stage": "ready",
                    "message": "Automatic preparation complete. Continue with Install CarPlay.",
                    "error": "",
                    "finished": now_iso(),
                })
            self.log("Automatic preparation complete")
        except InstallerError as exc:
            message = clean_text(str(exc), 800)
            with self.lock:
                self.state["auto"].update({
                    "status": "error",
                    "error": message,
                    "message": message,
                    "finished": now_iso(),
                })
            self.log("Automatic preparation failed: " + message, "ERROR")
            raise
        except Exception as exc:
            message = clean_text(exc, 800)
            with self.lock:
                self.state["auto"].update({
                    "status": "error",
                    "error": message,
                    "message": message,
                    "finished": now_iso(),
                })
            self.log("Automatic preparation failed: " + message, "ERROR")
            raise

    def _auto_prepare_demo(self) -> None:
        with self.lock:
            self.state["auto"] = {
                "status": "running",
                "stage": "obd",
                "message": "Waiting for the OBD2/ENET gateway (demo)",
                "error": "",
                "started": now_iso(),
                "finished": "",
                "restart_requested": False,
                "restart_requested_at": "",
            }
        self.log("Demo: automatic preparation started")
        time.sleep(0.25)
        self._act_obd_probe({})
        self._auto_update(
            stage="coding",
            message="Reading coding data and writing hybrid mode (demo)",
        )
        time.sleep(0.25)
        direct = codingmod.empty_state()
        direct.update({
            "available": True,
            "status": "done",
            "message": "Demo: HUTR 01 written with a fresh signature; display restarted",
            "error": "",
            "vin": "WBA3B1C50DF123456",
            "backup": str(self.data_dir / "backups" / "coding" / "entrynav_original_demo.json"),
            "hutr": 1,
            "signature_valid": True,
            "verified": True,
            "verification": "demo: post-write verification passed on test 1",
            "verification_attempts": 1,
            "restored": False,
            "fallback": "",
            "updated": now_iso(),
        })
        with self.lock:
            self.state["direct"] = direct
        self.log("Demo: " + direct["message"])
        self._auto_update(
            stage="network",
            message="Armrest adapter connected; waiting for DLT 3490 or SSH 22 (demo)",
        )
        time.sleep(0.25)
        with self.lock:
            self.network.configured = True
            self.network.saved = {
                "iface": self.network.selected, "service": "USB 10/100 LAN",
                "system": "Darwin", "original": [],
            }
            self.network.armrest_ready = True
            self.state["network"] = self.network.state()
        self._update_hu(self._demo_hu(dlt_open=True, link=True))
        self._auto_update(
            stage="ready",
            message="Automatic preparation complete. Continue with Install CarPlay. (demo)",
        )
        with self.lock:
            self.state["auto"].update({
                "status": "done",
                "message": "Automatic preparation complete. Continue with Install CarPlay. (demo)",
                "error": "",
                "finished": now_iso(),
            })
        self.log("Demo: automatic preparation complete")

    # ------------------------------------------------------------------ #
    # Installation
    # ------------------------------------------------------------------ #
    def _require_payload(self) -> None:
        if not self.payload.ok:
            raise InstallerError("Payload is incomplete: " + (self.payload.error or "unknown"))

    def _run_install_test(self, attempt: int, wait_seconds: int) -> Dict[str, Any]:
        try:
            data = self.installer.test(wait_seconds=wait_seconds)
        except Exception as exc:
            message = "Service test error: " + clean_text(str(exc) or exc.__class__.__name__, 300)
            self.log("Service test %d could not be completed: %s" % (attempt, message), "WARN")
            return {
                "service_active": False,
                "supervisor_started": False,
                "session_active": False,
                "iphone_present": False,
                "message": message,
                "supervisor_log": "",
                "checked": now_iso(),
                "service_enabled": "",
                "en1_pid": "",
            }
        return dict(data or {})

    def _auto_prepare_done(self) -> bool:
        with self.lock:
            return (self.state.get("auto") or {}).get("status") == "done"

    def _act_install(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self._demo_install(params)
            return
        with self.lock:
            direct = dict(self.state.get("direct") or {})
        if self._direct_restore_uncertain(direct):
            raise InstallerError(
                "CarPlay installation is locked because the previous automatic coding restore "
                "could not be confirmed. Do not continue; review the coding backup and log."
            )
        with self.lock:
            obd_state = dict(self.state.get("obd") or {})
        obd_f101 = obd_state.get("f101") or {}
        if obd_state.get("ran") and obd_f101.get("ok"):
            try:
                self._f101_software_profile(list(obd_f101.get("records") or []))
            except InstallerError as exc:
                raise InstallerError("Installation is locked: " + str(exc)) from exc
        mode = str(params.get("mode") or "").strip().lower()
        if mode == "manual-esys":
            self._require_esys_manual()
        elif mode == "flic":
            if not self._flic_prepared():
                raise InstallerError(
                    "FLIC mode was requested but no setup file is prepared. Prepare the FLIC "
                    "setup file first or use the automatic network path."
                )
        elif self._flic_prepared():
            # The explicit experimental USB-stick fallback remains a separate,
            # already-prepared access path; it does not depend on auto_prepare.
            pass
        elif not self._auto_prepare_done():
            raise InstallerError(
                "Install CarPlay is locked: automatic preparation has not completed successfully. "
                "Review the error, resolve it and run automatic preparation again before installing. "
                "Do not force the install step."
            )
        self._require_payload()
        self.network.refresh()
        self.network.selected = self.network.selected or pick_default_interface(self.network.interfaces)
        info = self.network.selected_info()
        if info is not None and not info.get("active"):
            picked = pick_default_interface(self.network.interfaces)
            if picked:
                self.network.selected = picked
        self._sync_network()
        self.log("Installation started")
        self._step("network", "running")
        hu = self._ensure_network(True)
        self.access.set_probe(hu)
        stock_attempt = not hu.get("ssh_open") and not hu.get("dlt_open") and not self.access.has_root
        flic_wait = bool(stock_attempt and self._flic_prepared())
        detail = "%s up, SSH=%s, DLT=%s" % (
            self.network.selected, "open" if hu.get("ssh_open") else "closed", "open" if hu.get("dlt_open") else "closed")
        if stock_attempt:
            if flic_wait:
                detail += "; FLIC fallback prepared: waiting for FLIC playback and SSH"
                self.log(
                    "Neither SSH nor DLT is open; FLIC file is prepared: no OBD2 reset, no stock "
                    "attempt. Play the FLIC file, swap the stick for the adapter and retry."
                )
            elif self.network.one_port:
                detail += "; single-port mode: manual radio restart, no OBD2 reset"
                self.log(
                    "Neither SSH nor DLT is open; single-port mode: the radio will be restarted "
                    "manually after the cable switch."
                )
            else:
                detail += "; stock boot race via OBD2 ECU reset"
                self.log("Neither SSH nor DLT is open; trying the stock boot race via OBD2 ECU reset.")
        self._step("network", "done", detail)

        self._step("access", "running")
        if flic_wait:
            raise InstallerError(self._flic_wait_message())
        if stock_attempt:
            ok = self.access.acquire_stock_attempt(one_port=bool(self.network.one_port))
            self._sync_access()
            if not ok:
                self._step("access", "error", "Stock boot race ended without root access")
                raise InstallerError("Stock boot race ended without root access")
        else:
            if not self._ensure_root(params):
                self._step("access", "waiting", "Root password required")
                with self.lock:
                    self.state["install"]["state"] = "waiting"
                    self.state["install"]["message"] = "SSH is open; enter the root password"
                return
        method_text = {"ssh-key": "SSH key", "ssh-password": "SSH password"}.get(self.access.method, self.access.method or "Root")
        self._step("access", "done", method_text)

        self._step("preflight", "running")
        pre = self.installer.preflight()
        self._update_preflight(pre)
        if not pre.get("ok"):
            failed = [item["label"] for item in pre.get("checks", []) if item.get("required") and not item.get("ok")]
            raise InstallerError("Preflight failed: " + ", ".join(failed))
        self._step("preflight", "done", "all required checks passed")

        self._step("backup", "running")
        backup = self.installer.backup()
        with self.lock:
            self.state["backup"] = {
                "done": True,
                "id": backup.get("id", ""),
                "remote_dir": backup.get("remote_dir", ""),
                "local_file": backup.get("local_file", ""),
                "message": backup.get("message", ""),
            }
            self.state["rollback"]["available"] = True
            self.state["rollback"]["last"] = backup.get("id", "")
            self.state["rollback"]["state"] = "available"
        self._step("backup", "done", "Backup " + backup.get("id", ""))

        self._step("upload", "running")
        files = self.installer.upload_payload()
        self._step("upload", "done", "%d files verified" % len(files))

        self._step("configure", "running")
        self.installer.configure()
        self._step("configure", "done", "Service configured")

        self._step("start", "running")
        started = self.installer.start_service()
        if not started.get("active"):
            raise InstallerError("Service is not active after start")
        self._step("start", "done", "Service active")

        self._step("verify", "running")
        test_history: List[Dict[str, Any]] = []
        first_test = self._run_install_test(1, 15)
        test_history.append(self._test_record(first_test, 1))
        self._update_test(first_test, attempts=1, history=test_history)
        if first_test.get("service_active"):
            self._step("verify", "done", first_test.get("message") or "Service running")
            with self.lock:
                self.state["install"]["state"] = "done"
                self.state["install"]["message"] = "CarPlay installed"
                self.state["install"]["finished"] = now_iso()
            self.log("CarPlay installed; service running")
            return

        first_message = clean_text(str(first_test.get("message") or "not active"), 100)
        self.log(
            "Service test 1 of 2 failed: %s; running automatic second service test (up to 10 s)"
            % first_message,
            "WARN",
        )
        second_test = self._run_install_test(2, 10)
        test_history.append(self._test_record(second_test, 2))
        if second_test.get("service_active"):
            self._update_test(second_test, attempts=2, history=test_history)
            self._step("verify", "done", second_test.get("message") or "Service running")
            with self.lock:
                self.state["install"]["state"] = "done"
                self.state["install"]["message"] = "CarPlay installed"
                self.state["install"]["finished"] = now_iso()
            self.log("Service test 2 of 2 passed: %s" % (second_test.get("message") or "Service running"))
            self.log("CarPlay installed; service running (second service test passed after the first failed)")
            return

        second_message = clean_text(str(second_test.get("message") or "not active"), 100)
        self.log("Service test 2 of 2 failed: %s" % second_message, "WARN")
        self._update_test(second_test, attempts=2, history=test_history)
        tests_message = "both service tests failed: service test 1 failed (%s); service test 2 failed (%s)" % (
            first_message,
            second_message,
        )
        with self.lock:
            self.state["test"]["done"] = False
            self.state["test"]["passed"] = False
            self.state["test"]["message"] = "Service test failed on both attempts: " + tests_message

        backup_meta = dict(backup.get("meta") or {})
        if not backup_meta and self.installer.last_backup:
            backup_meta = dict(self.installer.last_backup)
        backup_id = str(backup_meta.get("id") or backup.get("id") or "")
        rollback_error = ""
        try:
            rollback_result = self.installer.rollback(backup_meta)
        except Exception as exc:
            rollback_error = clean_text(str(exc) or exc.__class__.__name__, 200)
            rollback_result = {}
        if rollback_error:
            final_message = (
                "CarPlay installation failed: %s; automatic safety rollback failed (%s). "
                "Backup %s remains available; car state is uncertain; CarPlay is not installed."
                % (tests_message, rollback_error, backup_id or "unknown")
            )
            self.log("Automatic safety rollback failed: " + rollback_error, "ERROR")
            self.log("Backup %s remains available; car state is uncertain" % (backup_id or "unknown"), "ERROR")
            with self.lock:
                self.state["rollback"].update({
                    "available": True,
                    "last": backup_id,
                    "state": "error",
                    "message": "Automatic safety rollback failed: %s; backup %s remains available"
                               % (rollback_error, backup_id or "unknown"),
                })
                self.state["install"].update({
                    "state": "error",
                    "message": final_message,
                    "finished": now_iso(),
                })
        else:
            rollback_message = str((rollback_result or {}).get("message") or "Rollback abgeschlossen")
            final_message = (
                "CarPlay installation failed: %s; automatic safety rollback completed using backup %s. "
                "CarPlay is not installed. Review the rollback log before continuing."
                % (tests_message, backup_id or "unknown")
            )
            self.log("Automatic safety rollback completed using backup %s: %s"
                     % (backup_id or "unknown", rollback_message))
            with self.lock:
                self.state["rollback"].update({
                    "available": False,
                    "last": backup_id,
                    "state": "done",
                    "message": "Automatic safety rollback completed using backup %s; "
                               "CarPlay is not installed; review the rollback log"
                               % (backup_id or "unknown"),
                })
                self.state["install"].update({
                    "state": "error",
                    "message": final_message,
                    "finished": now_iso(),
                })
        rollback_phrase = ("failed: " + clean_text(rollback_error, 120)) if rollback_error else "completed"
        verify_detail = "Test 1 failed (%s); test 2 failed (%s); automatic safety rollback %s" % (
            clean_text(first_message, 80),
            clean_text(second_message, 80),
            rollback_phrase,
        )
        self._step("verify", "error", verify_detail)
        raise InstallerError(final_message)

    def _act_test(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.log("Demo: test successful")
            return
        self._ensure_network(True)
        if not self.access.has_root:
            if not self._ensure_root(params):
                return
        tested = self.installer.test(wait_seconds=15)
        self._update_test(tested)
        self.log("Test: " + (tested.get("message") or "no result"))

    def _act_restart(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.log("Demo: Dienst neu gestartet")
            return
        self._ensure_network(True)
        if not self.access.has_root and not self._ensure_root(params):
            return
        started = self.installer.start_service()
        tested = self.installer.test(wait_seconds=8)
        self._update_test(tested)
        if not started.get("active"):
            raise InstallerError("Service is not active")
        self.log("Service restarted")

    def _act_rollback(self, params: Dict[str, Any]) -> None:
        if self.demo:
            self.state["rollback"]["state"] = "done"
            self.log("Demo: rollback completed")
            return
        self._ensure_network(True)
        if not self.access.has_root and not self._ensure_root(params):
            return
        meta = self.installer.last_backup
        if not meta:
            raise InstallerError("No backup available for rollback")
        result = self.installer.rollback(meta)
        with self.lock:
            self.state["rollback"]["state"] = "done"
            self.state["rollback"]["message"] = result.get("message", "")
            self.state["rollback"]["available"] = False
            self.state["install"]["state"] = "rolledback"
            self.state["install"]["message"] = "Rollback completed"
            self._reset_install()
            self.state["install"]["state"] = "rolledback"
            self.state["install"]["message"] = "Rollback completed; backup " + str(meta.get("id", ""))
            self.state["rollback"]["state"] = "done"
            self.state["rollback"]["last"] = str(meta.get("id", ""))
        self.log("Rollback completed")

    # ------------------------------------------------------------------ #
    # Demo
    # ------------------------------------------------------------------ #
    def _demo_hu(self, *, ssh_open: bool = False, dlt_open: bool = False, link: bool = True) -> Dict[str, Any]:
        return {
            "address": HU_IP, "checked": now_iso(), "link": bool(link), "interface": self.network.selected,
            "ssh_open": bool(ssh_open), "dlt_open": bool(dlt_open), "logger_open": False,
            "ports": {
                "3490": {"open": bool(dlt_open), "label": "DLT/Hybrid", "time_ms": 2, "error": ""},
                "22": {"open": bool(ssh_open), "label": "SSH", "time_ms": 2, "error": ""},
                "3804": {"open": False, "label": "Service 3804", "time_ms": 2, "error": ""},
                "3806": {"open": False, "label": "Service 3806", "time_ms": 2, "error": ""},
            },
        }

    def _setup_demo(self) -> None:
        self.state["demo"] = True
        self.state["environment"] = {
            "system": "Darwin", "release": "24.0.0", "machine": "arm64", "sw_version": "15.0",
            "hostname": "MacBook-Pro", "python": platform.python_version(), "euid": 501,
            "is_admin": False, "ssh_version": "OpenSSH_9.6p1", "uid": 501,
            "tools": {"ssh": "/usr/bin/ssh", "ssh-keygen": "/usr/bin/ssh-keygen",
                      "osascript": "/usr/bin/osascript", "networksetup": "/usr/sbin/networksetup",
                      "ifconfig": "/sbin/ifconfig", "ip": None, "ipconfig": "/usr/sbin/ipconfig"},
            "data_dir": str(self.data_dir), "payload_ok": self.payload.ok, "payload_version": self.payload.version,
        }
        fake = [{
            "name": "en7", "service": "USB 10/100 LAN", "hardware": "USB 10/100 LAN",
            "mac": "", "active": True,
            "ipv4": [{"ip": LAPTOP_IP, "mask": NETMASK, "prefix": 24}],
            "media": "autoselect (100baseTX <full-duplex>)", "is_ethernet": True, "state": "active",
        }]
        self.network.interfaces = fake
        self.network.selected = "en7"
        self.network.configured = False
        self.network.saved = None
        self.network.armrest_ready = False
        self.state["network"] = self.network.state()
        self.state["hu"] = self._demo_hu(link=False)
        self.access.set_probe(self.state["hu"])
        self.access._key_ok = False
        self.access._password_ok = False
        self.access.method = ""
        self.access.message = ""
        self.access.needs_password = False
        self._sync_access()
        self.state["direct"]["available"] = True
        self.state["payload"] = self.payload.state()
        self._load_knowledge()
        self._prepare_flic_demo()
        self.log("Demo mode: no changes are made to the car or laptop")

    def _refresh_demo(self) -> None:
        if not self.network.interfaces:
            self._setup_demo()
        self.state["network"] = self.network.state()
        self.state["environment"]["payload_ok"] = self.payload.ok
        self.state["payload"] = self.payload.state()
        self._sync_access()
        with self.lock:
            self.state["host"]["hostname"] = "MacBook-Pro"
            self.state["host"]["lan_ip"] = "192.0.2.50"
            if self.installer.last_backup:
                self.state["rollback"]["available"] = True
            self._load_knowledge()

    def _demo_install(self, params: Dict[str, Any]) -> None:
        self._reset_install()
        self.state["install"]["state"] = "running"
        self.state["task"]["label"] = "Install CarPlay"
        self.access._key_ok = True
        self.access._password_ok = False
        self.access.method = "ssh-key"
        self.access.message = "Root via SSH key (demo)"
        self._sync_access()
        for step_id, detail in (
            ("network", "en7 active, 192.168.0.1/24, SSH and DLT detected"),
            ("access", "Root via SSH key (demo)"),
        ):
            self._step(step_id, "running")
            time.sleep(0.35)
            self._step(step_id, "done", detail)
        self._step("preflight", "running")
        time.sleep(0.4)
        checks = [
            {"id": "root", "label": "Root access", "ok": True, "detail": "uid=0", "required": True},
            {"id": "firmware", "label": "EntryNav 1 software", "ok": True, "detail": "130.026.001 (vmostcdcfb 24432367dea6be03)", "required": False},
            {"id": "var", "label": "/var writable", "ok": True, "detail": "WRITE_VAR_DATA=yes", "required": True},
            {"id": "etc", "label": "/etc writable", "ok": True, "detail": "WRITE_ETC=yes", "required": True},
            {"id": "tools", "label": "System tools", "ok": True, "detail": "systemctl/tar/grep/cp/stat", "required": True},
            {"id": "tmp_exec", "label": "/tmp executable", "ok": True, "detail": "TMP_EXEC=yes", "required": True},
            {"id": "tmp_space", "label": "/tmp free", "ok": True, "detail": "28000 KB free", "required": True},
            {"id": "alsa_out", "label": "ALSA output dev_a4a", "ok": True, "detail": "dev_a4a_multimedia=yes", "required": True},
            {"id": "alsa_mic", "label": "ALSA microphone dev_mic", "ok": True, "detail": "dev_mic=yes", "required": True},
            {"id": "display", "label": "GStreamer/OMX", "ok": True, "detail": "gst-launch-0.10=yes", "required": True},
            {"id": "vmost", "label": "vMOST-Socket", "ok": True, "detail": "/run/vmost_sockstream=yes", "required": False},
        ]
        self._update_preflight({"ok": True, "checks": checks, "device": {"firmware": "130.026.001", "kernel": "Linux 3.1.10", "tmp_free_kb": 28000, "version_sha256": VERSION_MARKER_SHA256, "firmware_profile": "entrynav1-130.026.001", "firmware_verified": True}})
        self._step("preflight", "done", "all required checks passed")
        self._step("backup", "running")
        time.sleep(0.4)
        backup_id = time.strftime("%Y%m%d-%H%M%S") + "-demo"
        with self.lock:
            self.state["backup"] = {"done": True, "id": backup_id, "remote_dir": "/var/local/data/EntryCarPlay-backup/" + backup_id, "local_file": "", "message": "Demo backup"}
            self.state["rollback"] = {"available": True, "last": backup_id, "state": "available", "message": ""}
        self._step("backup", "done", "Backup " + backup_id)
        self._step("upload", "running")
        time.sleep(0.45)
        self._step("upload", "done", "%d files verified" % len(self.payload.manifest.get("files", [])))
        self._step("configure", "running")
        time.sleep(0.25)
        self._step("configure", "done", "Service configured")
        self._step("start", "running")
        time.sleep(0.35)
        self._step("start", "done", "Service active")
        self._step("verify", "running")
        time.sleep(0.4)
        self._update_test({"service_active": True, "supervisor_started": True, "session_active": False, "iphone_present": False,
                           "message": "Service running; waiting for an iPhone", "supervisor_log": "61.0 started (binary /tmp/entry-carplay/en1_carplay, data /var/local/data/EntryCarPlay)",
                           "checked": now_iso()})
        self._step("verify", "done", "Service running; waiting for an iPhone")
        with self.lock:
            self.state["install"]["state"] = "done"
            self.state["install"]["message"] = "CarPlay installed (Demo)"
            self.state["install"]["finished"] = now_iso()
        self.log("Demo: CarPlay installed and service active")
