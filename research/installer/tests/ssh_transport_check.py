#!/usr/bin/env python3
"""Transporttest gegen einen lokalen OpenSSH-Server (nur als root).

Prueft Schluessel- und Passwort-Login ueber den SSH_ASKPASS-Weg, stdin-Skripte
und binaeren Upload. Legt temporaer den Benutzer f31test und einen sshd auf
127.0.0.1:2222 an und raeumt beides wieder auf. Nicht Teil der Unit-Tests.

Aufruf: sudo python3 installer/tests/ssh_transport_check.py
"""
from __future__ import annotations

import os
import pwd
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer"))
import core  # noqa: E402

PAYLOAD = ROOT / "installer" / "payload"
USER = "f31test"
PASSWORD = "[REDACTED-PASSWORD]"
PORT = 2223
TMP = Path("/tmp/f31-ssh-transport-test")


def run(argv, **kw):
    return subprocess.run(argv, capture_output=True, text=True, **kw)


def main() -> int:
    if os.geteuid() != 0:
        print("Bitte als root ausfuehren")
        return 2
    if shutil.which("sshd") is None:
        print("sshd fehlt")
        return 2
    try:
        pwd.getpwnam(USER)
        run(["userdel", "-r", USER])
    except KeyError:
        pass
    res = run(["useradd", "-m", "-s", "/bin/sh", USER])
    if res.returncode != 0:
        print("useradd: " + res.stderr)
        return 1
    run(["chpasswd"], input=USER + ":" + PASSWORD + "\n")
    shutil.rmtree(TMP, ignore_errors=True)
    TMP.mkdir(parents=True, mode=0o755)
    TMP.chmod(0o755)
    Path("/run/sshd").mkdir(parents=True, exist_ok=True)
    if not Path("/etc/ssh/ssh_host_rsa_key").is_file():
        run(["ssh-keygen", "-A"])
    pub = Path("/etc/ssh/ssh_host_rsa_key.pub").read_text()
    cfg = TMP / "sshd_config"
    cfg.write_text("\n".join([
        f"Port {PORT}",
        "ListenAddress 127.0.0.1",
        "HostKey /etc/ssh/ssh_host_rsa_key",
        f"PidFile {TMP}/sshd.pid",
        f"AuthorizedKeysFile {TMP}/authorized_keys",
        "PubkeyAuthentication yes",
        "PasswordAuthentication yes",
        "KbdInteractiveAuthentication no",
        "UsePAM yes",
        "PermitRootLogin no",
        f"AllowUsers {USER}",
        "PubkeyAcceptedAlgorithms +ssh-rsa",
        "HostKeyAlgorithms +ssh-rsa",
        "StrictModes no",
        "LogLevel VERBOSE",
        "",
    ]), encoding="utf-8")
    sshd_path = shutil.which("sshd") or "/usr/sbin/sshd"
    test = run([sshd_path, "-t", "-f", str(cfg)])
    if test.returncode != 0:
        print("sshd -t: " + test.stderr)
        cleanup()
        return 1
    proc = subprocess.Popen([sshd_path, "-D", "-e", "-f", str(cfg)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                s = socket.create_connection(("127.0.0.1", PORT), timeout=0.3)
                s.close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            print("sshd luftet nicht")
            if proc.poll() is not None:
                print("sshd exit", proc.returncode)
            err = proc.stderr.read() if proc.stderr else ""
            print(err[-2000:])
            return 1
        data_dir = TMP / "client"
        data_dir.mkdir(mode=0o700)
        env = core.detect_environment(core.Payload(PAYLOAD), data_dir)
        client = core.SshClient(env, data_dir, host="127.0.0.1", port=PORT, user=USER,
                                hostkey_path=Path("/etc/ssh/ssh_host_rsa_key.pub"))
        (TMP / "authorized_keys").write_text(client.public_key + "\n", encoding="utf-8")
        uid = str(pwd.getpwnam(USER).pw_uid)
        res = client.run("id -u", timeout=15)
        assert res.returncode == 0 and res.stdout.strip() == uid, ("key login", res.returncode, res.stdout, res.stderr)
        print("key login ok")
        res = client.run("id -u", timeout=20, password=PASSWORD)
        assert res.returncode == 0 and res.stdout.strip() == uid, ("password login", res.returncode, res.stdout, res.stderr)
        print("password login ok")
        res = client.run_script("x=7\necho script:$x\n", timeout=20)
        assert res.returncode == 0 and "script:7" in res.stdout, ("stdin script", res.returncode, res.stdout, res.stderr)
        print("stdin script ok")
        payload = bytes(range(256)) * 4096 + b"\x00\xffF31"
        remote = "/tmp/f31-upload-transport.bin"
        client.upload(remote, payload, mode=0o600)
        rc, got, err = client.run_bytes("cat " + remote, timeout=20)
        assert rc == 0 and got == payload, ("binary upload", rc, len(got), err)
        print("binary upload/download ok")
        res = client.run_bytes("cat " + remote, timeout=20, password=PASSWORD)
        assert res[0] == 0 and res[1] == payload
        print("binary password mode ok")
        print("ALL OK")
        return 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        stderr = proc.stderr.read() if proc.stderr else ""
        if "error" in stderr.lower() and "all" not in stderr.lower():
            pass
        cleanup()


def cleanup() -> None:
    run(["pkill", "-f", "sshd -D -e -f " + str(TMP / "sshd_config")])
    shutil.rmtree(TMP, ignore_errors=True)
    try:
        pwd.getpwnam(USER)
        run(["userdel", "-r", USER])
    except KeyError:
        pass


if __name__ == "__main__":
    raise SystemExit(main())
