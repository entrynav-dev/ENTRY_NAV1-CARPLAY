#!/usr/bin/env python3
"""Phase-1 test of the 130.026.001 CarPlay bundle on the 26er, from /tmp only.

Runs, in order:
  1. HSFZ discovery of the HU IP (22 17 2A) and SSH banner check.
  2. Upload of the 130 bundle to /tmp/carplay130-test/bundle (no install).
  3. Read-only preflight-check.sh.
  4. install.sh --dry-run --enable-fdl-check (writes nothing).
  5. Native daemon from /tmp in tcp/mock mode with --video-backend tegra,
     no iPhone, no USB, no service installed. Falls back to a 5 s shm run
     to confirm the daemon itself starts when tegra fails.
  6. Before/after checks: HMI/ceconn state, iPhone USB config, ILM surfaces,
     uptime. Cleans /tmp test state afterwards.

Nothing is installed, flashed or written outside /tmp.
"""
from __future__ import annotations

import argparse
import re
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(JOB / "pkg" / "scripts"))
import entrynav1_debug_ssh as t  # noqa: E402
import entrynav_remote as r  # noqa: E402

BUNDLE_SRC = Path(
    "$WORKSPACE/re/"
    "entrynav-carplay-130_026_001-armv7/entrynav-carplay-130_026_001-armv7"
)
TAR_SRC = Path("$HOME/Downloads/entrynav-carplay-130_026_001-armv7.tar")
REMOTE_DIR = "/tmp/carplay130-test"
REMOTE_BUNDLE = REMOTE_DIR + "/bundle"
GATEWAY = "203.0.113.108"
EXEC_FILES = {
    "install.sh", "preflight-check.sh", "uninstall.sh", "carplay-start.sh",
    "entrynav_carplayd_entrynav", "cp_usb_switch_entrynav", "libEntryNavCarPlay.so",
}

BEFORE_AFTER_CMD = r"""
D=org.genivi.layermanagementservice; O=/org/genivi/layermanagementservice
echo "HMI=$(systemctl is-active HMI.service) CECONN=$(systemctl is-active ceconn.service) CARPLAY=$(systemctl is-active entry-carplay.service 2>&1)"
for d in /sys/bus/usb/devices/*; do
  [ -f "$d/idVendor" ] || continue
  v=$(cat "$d/idVendor"); p=$(cat "$d/idProduct")
  case "$v:$p" in 05ac:*) echo "IPHONE $d $v:$p cfg=$(cat "$d/bConfigurationValue" 2>/dev/null)";; esac
done
echo -n "SURFACES="; timeout -t 5 dbus-send --system --print-reply --dest=$D $O $D.ListAllSurfaceIDS 2>/dev/null | grep -o 'uint32 [0-9]*' | tr '\n' ' '; echo
echo "UPTIME=$(cut -d' ' -f1 /proc/uptime)"
ps w | grep -E 'entrynav_carplayd|carplay-start' | grep -v grep || true
"""

DAEMON_CMD = r"""
cd {bundle}
mkdir -p {rdir}/state
rm -f {rdir}/rhmi.sock {rdir}/daemon.log
LD_LIBRARY_PATH=/opt/system/lib:/opt/media/lib:/usr/lib:/lib DISPLAY=:0.0 \
  ./entrynav_carplayd_entrynav --mode tcp --bind 127.0.0.1 --port 0 --mock-mfi \
  --video-backend {backend} --audio-backend null --vmost-mode none \
  --width 800 --height 480 --max-fps 30 \
  --state-dir {rdir}/state --rhmi-sock {rdir}/rhmi.sock \
  > {rdir}/daemon.log 2>&1 &
pid=$!
sleep {seconds}
kill $pid 2>/dev/null || true
sleep 1
kill -9 $pid 2>/dev/null || true
wait $pid 2>/dev/null || true
echo "===DAEMON_LOG==="
cat {rdir}/daemon.log
echo "===DAEMON_FILES==="
ls -l {rdir}/rhmi.sock {rdir}/state 2>&1 | head -10
"""


def discover_hu() -> tuple[str | None, str | None]:
    out = subprocess.run(["ifconfig"], capture_output=True, text=True).stdout
    m = re.search(r"inet (169\.254\.\d+\.\d+)", out)
    local = m.group(1) if m else None
    if not local:
        return None, None
    try:
        with t.HsfzClient(GATEWAY, local, timeout=4.0) as c:
            ip = t.parse_hu_ip(c.request(t.HU, bytes.fromhex("22 17 2A"), bytes.fromhex("62 17 2A")))
    except Exception as exc:
        print(f"HSFZ-Fehler: {type(exc).__name__}: {exc}")
        return None, local
    return ip, local


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=int, default=8)
    ap.add_argument("--keep-bundle", action="store_true")
    ap.add_argument("--skip-upload", action="store_true")
    ap.add_argument("--phase", choices=["preflight", "mock", "all"], default="all")
    args = ap.parse_args()

    if not BUNDLE_SRC.is_dir():
        print(f"FEHLT: {BUNDLE_SRC}")
        return 2
    ip, local = discover_hu()
    print("LOCAL", local, "HU_IP", ip)
    if not ip or ip == "0.0.0.0" or not local:
        print("NO_ENET: Fahrzeug nicht erreichbar, nichts gesendet.")
        return 2
    try:
        with socket.create_connection((ip, 22), 2.5, source_address=(local, 0)) as s:
            s.settimeout(1.0)
            banner = s.recv(60)
        print("SSH", banner)
    except Exception as exc:
        print(f"SSH nicht erreichbar: {type(exc).__name__}: {exc}")
        return 2

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    log_path = JOB / "logs" / f"carplay130-phase1-{stamp}.log"
    lines: list[str] = []

    def emit(text: str) -> None:
        print(text)
        lines.append(text)

    payload, env = r.make_env(r.data_dir_default())
    ssh = r.make_ssh(ip, payload, env, r.data_dir_default(), log=lambda m: None)
    pw = r.root_password()

    code, out, err = r.run(ssh, BEFORE_AFTER_CMD, pw, 25)
    emit("===VORHER===\n" + out + ("\nSTDERR " + err if err.strip() else ""))

    if args.phase in ("preflight", "all"):
        if not args.skip_upload:
            code, out, err = r.run(ssh, f"rm -rf {REMOTE_DIR} && mkdir -p {REMOTE_BUNDLE}", pw, 20)
            if code != 0:
                emit(f"mkdir rc={code} {err}")
                return 3
            for f in sorted(BUNDLE_SRC.iterdir()):
                if not f.is_file():
                    continue
                mode = 0o755 if f.name in EXEC_FILES else 0o644
                r.upload(ssh, f"{REMOTE_BUNDLE}/{f.name}", f.read_bytes(), pw, mode=mode)
            emit(f"UPLOADED {len(list(BUNDLE_SRC.iterdir()))} files to {REMOTE_BUNDLE}")
        code, out, err = r.run(ssh, f"cd {REMOTE_BUNDLE} && sh preflight-check.sh; echo PREFLIGHT_RC=$?", pw, 60)
        emit("===PREFLIGHT===\n" + out + ("\nSTDERR " + err if err.strip() else ""))
        code, out, err = r.run(
            ssh, f"cd {REMOTE_BUNDLE} && sh install.sh --dry-run --enable-fdl-check; echo DRYRUN_RC=$?", pw, 40)
        emit("===DRY-RUN===\n" + out + ("\nSTDERR " + err if err.strip() else ""))

    if args.phase in ("mock", "all"):
        if args.skip_upload and args.phase == "mock":
            pass
        elif args.skip_upload:
            pass
        code, out, err = r.run(ssh, BEFORE_AFTER_CMD, pw, 25)
        emit("===VOR_MOCK===\n" + out)
        cmd = DAEMON_CMD.format(bundle=REMOTE_BUNDLE, rdir=REMOTE_DIR, backend="tegra", seconds=args.seconds)
        code, out, err = r.run(ssh, cmd, pw, args.seconds + 25)
        emit("===MOCK_TEGRA===\n" + out + ("\nSTDERR " + err if err.strip() else ""))
        if "unavailable" in out or "ready" not in out:
            cmd = DAEMON_CMD.format(bundle=REMOTE_BUNDLE, rdir=REMOTE_DIR, backend="shm", seconds=5)
            code, out, err = r.run(ssh, cmd, pw, 20)
            emit("===MOCK_SHM===\n" + out + ("\nSTDERR " + err if err.strip() else ""))
        time.sleep(1)
        code, out, err = r.run(ssh, BEFORE_AFTER_CMD, pw, 25)
        emit("===NACHHER===\n" + out + ("\nSTDERR " + err if err.strip() else ""))

    code, out, err = r.run(ssh, f"ls -l {REMOTE_DIR} 2>&1; cat {REMOTE_DIR}/daemon.log 2>/dev/null | head -120", pw, 20)
    emit("===REMOTE_LOG===\n" + out)

    if not args.keep_bundle:
        code, out, err = r.run(ssh, f"rm -rf {REMOTE_DIR}; echo CLEANED=$?; ls -d {REMOTE_DIR} 2>&1", pw, 20)
        emit("===CLEANUP===\n" + out)
    code, out, err = r.run(ssh, BEFORE_AFTER_CMD, pw, 25)
    emit("===ENDSTATUS===\n" + out)

    log_path.write_text("\n".join(lines) + "\n")
    print(f"LOG {log_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
