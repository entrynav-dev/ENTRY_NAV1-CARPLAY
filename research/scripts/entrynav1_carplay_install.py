#!/usr/bin/env python3
"""Install or roll back the EntryNav1 CarPlay payload over ENET SSH.

Uses the project's existing HuInstaller (preflight, backup, upload,
configure, start, test, rollback) with a small direct-SSH access wrapper,
so the ENSET address from the patched EVFS is used instead of 192.0.2.2.

Run the test route (entrynav1_carplay_probe.py) and confirm the display
before using --install.  --preflight-only is read-only apart from the
installer's own temporary probe files; it is the safe first check.

Examples:
  python3 scripts/entrynav1_carplay_install.py --preflight-only --hu-ip 169.254.x.x
  python3 scripts/entrynav1_carplay_install.py --install --yes-install --hu-ip 169.254.x.x
  python3 scripts/entrynav1_carplay_install.py --rollback --yes-rollback --hu-ip 169.254.x.x
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from entrynav_remote import (
    REPO, core, data_dir_default, make_env, make_ssh, root_password,
    wait_for_ssh,
)


class DirectAccess:
    """Minimal access object for HuInstaller over the ENET SSH session."""

    def __init__(self, ssh, password: str, log=print):
        self.ssh = ssh
        self.password = password
        self.log = log
        self.method = "ssh-password"
        self.has_root = True

    def run_script(self, script: str, timeout: float = 60.0):
        return self.ssh.run_script(script, timeout=timeout, password=self.password)

    def upload_bytes(self, remote_path: str, data: bytes, mode: int = 0o600) -> None:
        self.ssh.upload(remote_path, data, mode=mode, password=self.password)

    def download_bytes(self, remote_path: str, timeout: float = 120.0) -> bytes:
        code, data, error = self.ssh.run_bytes("cat " + remote_path, timeout=timeout, password=self.password)
        if code != 0:
            raise core.InstallerError("download failed: %s: %s" % (remote_path, error[:300]))
        return data


def install(installer: core.HuInstaller, log=print) -> bool:
    log("preflight")
    pre = installer.preflight()
    for check in pre.get("checks", []):
        mark = "OK" if check.get("ok") else ("FAIL" if check.get("required") else "WARN")
        log("  %-4s %-20s %s" % (mark, check.get("label", ""), check.get("detail", "")))
    if not pre.get("ok"):
        failed = [c.get("label") for c in pre.get("checks", []) if c.get("required") and not c.get("ok")]
        raise core.InstallerError("preflight failed: " + ", ".join(failed))

    log("backup")
    backup = installer.backup()
    log("  backup %s at %s" % (backup.get("id", ""), backup.get("remote_dir", "")))

    log("upload payload")
    files = installer.upload_payload()
    log("  uploaded and verified: %s" % ", ".join(files))

    log("configure and start service")
    installer.configure()
    started = installer.start_service()
    if not started.get("active"):
        raise core.InstallerError("service is not active after start")

    log("service test 1 (up to 15 s)")
    first = installer.test(wait_seconds=15)
    log("  %s" % first.get("message", ""))
    if first.get("service_active"):
        log("CarPlay installed; service running")
        return True

    log("service test 2 (up to 10 s)")
    second = installer.test(wait_seconds=10)
    log("  %s" % second.get("message", ""))
    if second.get("service_active"):
        log("CarPlay installed; service running after second test")
        return True

    log("both service tests failed; rolling back")
    meta = backup.get("meta") or installer.last_backup
    if not meta:
        raise core.InstallerError("no backup metadata for rollback")
    result = installer.rollback(meta)
    log("  rollback: %s" % result.get("message", ""))
    raise core.InstallerError("both service tests failed; rollback executed")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gateway", help="ENET/HSFZ gateway IPv4 (needed unless --hu-ip)")
    parser.add_argument("--local-ip", help="laptop ENET IPv4")
    parser.add_argument("--hu-ip", help="current HU IP; skip the boot/SSH wait")
    parser.add_argument("--password", help="root password (default: project credential / env)")
    parser.add_argument("--data-dir", type=Path, default=data_dir_default())
    parser.add_argument("--wait", type=float, default=300.0, help="seconds to wait for SSH")
    parser.add_argument("--payload-dir", type=Path, default=REPO / "installer" / "payload")
    parser.add_argument("--preflight-only", action="store_true", help="run preflight and exit")
    parser.add_argument("--install", action="store_true", help="backup, upload, configure, start, test")
    parser.add_argument("--rollback", action="store_true", help="roll back the last backup")
    parser.add_argument("--yes-install", action="store_true")
    parser.add_argument("--yes-rollback", action="store_true")
    parser.add_argument("--evidence", type=Path, help="write a JSON evidence file here")
    args = parser.parse_args(argv)

    if args.install and not args.yes_install:
        raise SystemExit("refusing to install without --yes-install")
    if args.rollback and not args.yes_rollback:
        raise SystemExit("refusing to roll back without --yes-rollback")
    if sum(bool(x) for x in (args.preflight_only, args.install, args.rollback)) != 1:
        raise SystemExit("choose exactly one of --preflight-only, --install, --rollback")

    password = args.password or root_password()
    payload = core.Payload(args.payload_dir)
    if not payload.ok:
        raise SystemExit("payload is not complete: %s" % payload.error)
    env = core.detect_environment(payload, args.data_dir)
    ip = args.hu_ip or wait_for_ssh(args.gateway, args.local_ip, args.wait, log=print)
    print("HU:", ip)
    ssh = make_ssh(ip, payload, env, args.data_dir)
    result = ssh.run("id -u", timeout=15.0, password=password)
    if result.returncode != 0 or result.stdout.strip() != "0":
        raise SystemExit("root SSH check failed")

    access = DirectAccess(ssh, password)
    installer = core.HuInstaller(env, args.data_dir, payload, access, log=print)
    evidence = {
        "time": datetime.now(timezone.utc).isoformat(),
        "hu_ip": ip,
        "action": "preflight" if args.preflight_only else "install" if args.install else "rollback",
    }
    try:
        if args.preflight_only:
            pre = installer.preflight()
            for check in pre.get("checks", []):
                mark = "OK" if check.get("ok") else ("FAIL" if check.get("required") else "WARN")
                print("  %-4s %-20s %s" % (mark, check.get("label", ""), check.get("detail", "")))
            evidence["preflight"] = pre
            ok = bool(pre.get("ok"))
        elif args.install:
            ok = install(installer)
            evidence["installed"] = ok
        else:
            meta = installer.last_backup
            if not meta:
                raise core.InstallerError("no backup metadata found in %s" % args.data_dir)
            result = installer.rollback(meta)
            print(result.get("message", ""))
            evidence["rollback"] = result
            ok = True
    except Exception as exc:  # noqa: BLE001
        evidence["error"] = "%s: %s" % (type(exc).__name__, exc)
        if args.evidence:
            args.evidence.parent.mkdir(parents=True, exist_ok=True)
            args.evidence.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        print("error:", type(exc).__name__, exc, file=sys.stderr)
        return 1
    if args.evidence:
        args.evidence.parent.mkdir(parents=True, exist_ok=True)
        args.evidence.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        print("evidence:", args.evidence)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
