#!/usr/bin/env python3
"""Shared helpers for the EntryNav1 130.026.001 ENET bootstrap tools.

Uses the project's installer SSH client (installer/core.py) for the legacy
OpenSSH 5.2 algorithms and for a Windows-compatible askpass flow.  The raw
HSFZ/UDS client is entrynav1_debug_ssh.py.
"""
from __future__ import annotations

import os
import socket
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
INSTALLER = REPO / "installer"
if str(INSTALLER) not in sys.path:
    sys.path.insert(0, str(INSTALLER))
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import core  # noqa: E402  installer/core.py
import entrynav1_debug_ssh as t  # noqa: E402


def data_dir_default() -> Path:
    return Path(os.environ.get("ENTRYNAV_DATA", str(Path.home() / ".entrynav1-26")))


def make_env(data_dir: Path):
    payload = core.Payload(INSTALLER / "payload")
    if not payload.ok:
        raise SystemExit("installer payload is not complete: %s" % payload.error)
    env = core.detect_environment(payload, data_dir)
    return payload, env


def make_ssh(host: str, payload, env, data_dir: Path, log=print):
    hostkey = payload.dir / "ssh_host_rsa_key.pub"
    return core.SshClient(
        env, data_dir, host=host, port=22, user="root",
        hostkey_path=hostkey if hostkey.is_file() else None,
        log=log,
    )


def root_password() -> str:
    """Verified root credential for the 130.016/130.026 root hash."""
    value = os.environ.get("ENTRYNAV_ROOT_PASSWORD")
    if value:
        return value
    return core.KNOWN_ROOT_PASSWORD


def read_hu_ip(gateway: str, local_ip: str | None, timeout: float = 3.0) -> str | None:
    with t.HsfzClient(gateway, local_ip, timeout, 8.0) as client:
        response = client.request(t.HU, bytes.fromhex("22 17 2A"), bytes.fromhex("62 17 2A"))
    return t.parse_hu_ip(response)


def wait_for_ssh(gateway: str, local_ip: str | None, timeout: float = 300.0,
                 interval: float = 1.5, log=print) -> str:
    """Poll HSFZ 22 172A until the HU reports a link-local IP with TCP 22 open."""
    started = time.time()
    last = ""
    while time.time() - started < timeout:
        try:
            ip = read_hu_ip(gateway, local_ip, timeout=3.0)
            if ip and ip != "0.0.0.0":
                source = (local_ip, 0) if local_ip else None
                sock = socket.create_connection((ip, 22), timeout=1.5, source_address=source)
                sock.close()
                log("SSH window: %s after %.1f s" % (ip, time.time() - started))
                return ip
            last = "HU IP %s" % ip
        except Exception as exc:  # noqa: BLE001 - polling a booting ECU
            last = "%s: %s" % (type(exc).__name__, exc)
        if int(time.time() - started) % 10 < 2:
            log("waiting for SSH window: %s" % last)
        time.sleep(interval)
    raise SystemExit("SSH did not come up within %.0f s (%s)" % (timeout, last))


def run(ssh, command: str, password: str, timeout: float = 60.0):
    result = ssh.run(command, timeout=timeout, password=password)
    return result.returncode, result.stdout, result.stderr


def download(ssh, remote_path: str, password: str, timeout: float = 120.0) -> bytes:
    code, data, error = ssh.run_bytes("cat " + remote_path, timeout=timeout, password=password)
    if code != 0:
        raise RuntimeError("download %s failed (%d): %s" % (remote_path, code, error[:300]))
    return data


def upload(ssh, remote_path: str, data: bytes, password: str, mode: int = 0o644) -> None:
    ssh.upload(remote_path, data, mode=mode, password=password)
