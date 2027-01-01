#!/usr/bin/env python3
"""Kompatibilitaetstest gegen den echten EntryNav1-sshd (OpenSSH 5.2p1).

Nur fuer Entwickler mit dem Referenz-EVFS-Extrakt und qemu-arm-static.
Der Test kopiert das EVFS nach /tmp, setzt dort einen Test-Root-Hash und
einen x86-Helfer als Login-Shell (die ARM-Shell wuerde ohne binfmt nicht
starten), startet den echten ARM-sshd unter qemu und prueft den
SshClient: Hostkey-Pinning, Key-Login, Passwort-Login ueber SSH_ASKPASS
und ein Skript auf stdin. Es wird nichts am Referenz-Extrakt geaendert.

Aufruf (root):  python3 installer/tests/ssh_old_sshd_check.py
"""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import core  # noqa: E402

PAYLOAD = HERE / "payload"
EVFS = ROOT / "extract" / "evfs_root" / "1608752697" / "ev_fs"
PASSWORD = "[REDACTED-PASSWORD]"


def run(argv, **kw):
    return subprocess.run(argv, capture_output=True, text=True, **kw)


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main() -> int:
    if os.geteuid() != 0:
        print("Bitte als root ausfuehren (chroot fuer den Test-sshd).")
        return 2
    for name in ("qemu-arm-static", "chroot", "gcc"):
        if shutil.which(name) is None:
            print("Werkzeug fehlt: " + name)
            return 2
    if not (EVFS / "usr/sbin/sshd").is_file():
        print("EVFS-Extrakt fehlt: " + str(EVFS))
        return 2
    tmp = Path(tempfile.mkdtemp(prefix="f31-oldsshd-"))
    chroot = tmp / "root"
    client_dir = tmp / "client"
    proc = None
    try:
        subprocess.run(["cp", "-a", str(EVFS), str(chroot)], check=True)
        for p in ("usr/sbin/sshd", "bin/busybox", "lib/ld-2.15.so", "lib/libc-2.15.so"):
            fp = chroot / p
            if fp.exists():
                fp.chmod(fp.stat().st_mode | 0o111)
        shutil.copy2(shutil.which("qemu-arm-static"), chroot / "usr/bin/qemu-arm-static")
        (chroot / "usr/bin/qemu-arm-static").chmod(0o755)
        # x86-Shell fuer den Test; die ARM-Binaries brauchen sonst binfmt_misc.
        (chroot / "x86").mkdir(exist_ok=True)
        (chroot / "lib64").mkdir(exist_ok=True)
        (chroot / "lib/x86_64-linux-gnu").mkdir(parents=True, exist_ok=True)
        shutil.copy2("/bin/dash", chroot / "x86/dash")
        shutil.copy2("/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2", chroot / "lib64/ld-linux-x86-64.so.2")
        shutil.copy2("/lib/x86_64-linux-gnu/libc.so.6", chroot / "lib/x86_64-linux-gnu/libc.so.6")
        helper = tmp / "id.c"
        helper.write_text('#include <stdio.h>\nint main(void){puts("0");return 0;}\n')
        comp = run(["gcc", "-static", "-O2", "-o", str(chroot / "usr/local/bin/id"), str(helper)])
        if comp.returncode != 0:
            print("x86-Helfer id nicht baubar: " + comp.stderr)
            return 1
        (chroot / "x86/dash").chmod(0o755)
        (chroot / "usr/local/bin/id").chmod(0o755)
        (chroot / "usr/local/bin/sh").symlink_to("/x86/dash")
        (chroot / "run/sshd").mkdir(parents=True, exist_ok=True)
        (chroot / "home/root/.ssh").mkdir(parents=True, exist_ok=True)
        (chroot / "home/root/.ssh").chmod(0o700)
        for dev in ("null", "urandom", "random"):
            path = chroot / "dev" / dev
            if path.exists() or path.is_symlink():
                path.unlink()
        for dev, mode, major, minor in (("null", 0o666, 1, 3), ("urandom", 0o644, 1, 9), ("random", 0o644, 1, 8)):
            run(["mknod", "-m", "%o" % mode, str(chroot / "dev" / dev), "c", str(major), str(minor)])
        # Root-Shell auf die x86-Testshell, Home /home/root.
        passwd = (chroot / "etc/passwd").read_text()
        passwd = passwd.replace("root:x:0:0:root:/root:/bin/sh", "root:x:0:0:root:/root:/x86/dash")
        (chroot / "etc/passwd").write_text(passwd)
        # Bekannter DES-Hash fuer den Passworttest; nur in der Kopie.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import crypt
            hashed = crypt.crypt(PASSWORD, "/i")
        if not hashed or not hashed.startswith("/i"):
            print("DES-crypt nicht verfuegbar")
            return 1
        shadow = (chroot / "etc/shadow").read_text().splitlines()
        out = []
        for line in shadow:
            if line.startswith("root:"):
                fields = line.split(":")
                fields[1] = hashed
                line = ":".join(fields)
            out.append(line)
        (chroot / "etc/shadow").write_text("\n".join(out) + "\n")
        port = free_port()
        cfg = chroot / "etc/ssh/sshd_config.test"
        cfg.write_text("\n".join([
            "Port %d" % port,
            "ListenAddress 127.0.0.1",
            "HostKey /etc/ssh/ssh_host_rsa_key",
            "PidFile /tmp/sshd.pid",
            "AuthorizedKeysFile .ssh/authorized_keys",
            "PubkeyAuthentication yes",
            "PasswordAuthentication yes",
            "PermitRootLogin yes",
            "StrictModes no",
            "UsePAM no",
            "UsePrivilegeSeparation no",
            "ChallengeResponseAuthentication no",
            "LogLevel DEBUG3",
            "",
        ]))
        (chroot / "etc/ssh/ssh_host_rsa_key").chmod(0o600)
        hostkey = chroot / "etc/ssh/ssh_host_rsa_key.pub"
        payload_hostkey = (PAYLOAD / "ssh_host_rsa_key.pub").read_text().strip()
        if hostkey.read_text().strip() != payload_hostkey:
            print("WARNUNG: EVFS-Hostkey weicht vom Payload-Pin ab")
        client_dir.mkdir()
        env = core.detect_environment(core.Payload(PAYLOAD), client_dir)
        client = core.SshClient(env, client_dir, host="127.0.0.1", port=port, hostkey_path=hostkey)
        (chroot / "home/root/.ssh/authorized_keys").write_text(client.public_key + "\n")
        (chroot / "home/root/.ssh/authorized_keys").chmod(0o600)
        log = tmp / "sshd.log"
        with log.open("wb") as handle:
            proc = subprocess.Popen(
                ["chroot", str(chroot), "/usr/bin/qemu-arm-static", "/usr/sbin/sshd", "-D", "-e", "-f", "/etc/ssh/sshd_config.test"],
                stdout=handle, stderr=subprocess.STDOUT, start_new_session=True,
            )
            deadline = time.time() + 8
            while time.time() < deadline:
                try:
                    s = socket.create_connection(("127.0.0.1", port), timeout=0.3)
                    s.close()
                    break
                except OSError:
                    if proc.poll() is not None:
                        break
                    time.sleep(0.1)
            else:
                print("Test-sshd nicht erreichbar")
                return 1
            if proc.poll() is not None:
                print("Test-sshd beendet: " + log.read_text(errors="replace")[-1000:])
                return 1
            res = client.run("id -u", timeout=20)
            assert res.returncode == 0 and res.stdout.strip() == "0", ("key login", res.returncode, res.stdout, res.stderr[-500:])
            print("Hostkey-Pin + Key-Login gegen OpenSSH 5.2p1: OK")
            res = client.run("id -u", timeout=20, password=PASSWORD)
            assert res.returncode == 0 and res.stdout.strip() == "0", ("password login", res.returncode, res.stdout, res.stderr[-500:])
            print("Passwort-Login ueber SSH_ASKPASS: OK")
            res = client.run_script("x=7\necho script:$x\n", timeout=20, password=PASSWORD)
            assert res.returncode == 0 and "script:7" in res.stdout, ("stdin script", res.returncode, res.stdout, res.stderr[-500:])
            print("Skript auf stdin mit Passwort: OK")
            print("ALLE PRUEFUNGEN OK")
            return 0
    finally:
        if proc is not None and proc.poll() is None:
            try:
                os.killpg(proc.pid, 15)
            except OSError:
                pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, 9)
                except OSError:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
