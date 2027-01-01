#!/usr/bin/env python3
"""Standalone test of the swomx OMX shim + h264sb helper on the 26er HU.

Only writes below /tmp/carplay130-sw and runs a test process.  It does not
start or stop the CarPlay daemon, does not touch HMI/plugin/USB/firewall.

Run from the job directory after the user confirms the car is prepared.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime
from pathlib import Path

JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(JOB))
sys.path.insert(0, str(JOB / "pkg" / "scripts"))

import entrynav_remote as r  # noqa: E402
import test_130_phase1 as t1  # noqa: E402

SRC = Path("/tmp/carplay130-sw-src")
LOCAL = {
    "libnvomx.so": SRC / "libnvomx.so",
    "h264sb": SRC / "h264sb",
    "omx_test": SRC / "omx_test",
    "test.h264": Path("/tmp/gen_high.h264"),
}
REMOTE_DIR = "/tmp/carplay130-sw"
REMOTE_OUT = REMOTE_DIR + "/test-out"
EXPECT_FRAMES = 60

PRECHECK = r"""
echo "UP=$(cut -d' ' -f1 /proc/uptime)"
echo "TMP=$(df -h /tmp | tail -1)"
echo "HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)"
echo -n "PLUGIN="; if [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ]; then echo enabled; else echo absent; fi
echo "PROCS:"
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  case "$c" in
    entrynav_carplayd*|omx_test|h264sb|ffmpeg*)
      echo "  PID=${d#/proc/} COMM=$c";;
  esac
done
echo "OLD_DIRS:"
ls -ld /tmp/carplay130-sw /tmp/carplay130-patched 2>&1 || true
"""

POSTCHECK = r"""
echo "UP=$(cut -d' ' -f1 /proc/uptime)"
echo "TMP=$(df -h /tmp | tail -1)"
echo "HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)"
echo "PROCS:"
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  case "$c" in
    entrynav_carplayd*|omx_test|h264sb|ffmpeg*)
      echo "  PID=${d#/proc/} COMM=$c";;
  esac
done
"""


def digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    for name, path in LOCAL.items():
        if not path.is_file():
            print(f"MISSING local file {name}: {path}")
            return 2
    for name in ("libnvomx.so", "omx_test"):
        data = LOCAL[name].read_bytes()
        if data[:4] != b"\x7fELF":
            print(f"not an ELF: {LOCAL[name]}")
            return 2

    ip, local = t1.discover_hu()
    print(f"LOCAL {local} HU_IP {ip}")
    if not ip or ip == "0.0.0.0" or not local:
        print("NO_ENET: no HU, nothing uploaded")
        return 2

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    ev = JOB / "evidence" / f"2026-12-31-swomx-standalone-{stamp}"
    ev.mkdir(parents=True, exist_ok=False)
    log: list[str] = []

    def emit(text: str) -> None:
        print(text)
        log.append(text)

    payload, env = r.make_env(r.data_dir_default())
    ssh = r.make_ssh(ip, payload, env, r.data_dir_default(), log=lambda m: None)
    pw = r.root_password()

    code, out, err = r.run(ssh, PRECHECK, pw, 30)
    emit("=== PRECHECK ===\n" + out + (f"\n[stderr]\n{err}" if err.strip() else ""))
    (ev / "precheck.log").write_text(out + "\n=== STDERR ===\n" + err)

    # Only manage the files this test owns.
    code, out, err = r.run(
        ssh,
        f"rm -rf {REMOTE_OUT} && mkdir -p {REMOTE_DIR} {REMOTE_OUT} && echo MKDIR_RC=$?",
        pw, 20)
    emit("=== MKDIR ===\n" + out)

    sha_hashes: dict[str, str] = {}
    md5_hashes: dict[str, str] = {}
    for name, path in LOCAL.items():
        mode = 0o755 if name in ("libnvomx.so", "h264sb", "omx_test") else 0o644
        data = path.read_bytes()
        remote = f"{REMOTE_DIR}/{name}"
        r.upload(ssh, remote, data, pw, mode=mode)
        sha_hashes[name] = digest(path, "sha256")
        md5_hashes[name] = digest(path, "md5")
        emit(f"UPLOADED {remote} {len(data)} bytes")
    (ev / "upload.json").write_text(json.dumps({"sha256": sha_hashes, "md5": md5_hashes}, indent=2) + "\n")

    remote_sums = " ".join(f"{REMOTE_DIR}/{n}" for n in LOCAL)
    code, out, err = r.run(ssh, f"md5sum {remote_sums}", pw, 25)
    emit("=== REMOTE MD5 ===\n" + out)
    (ev / "remote-md5.log").write_text(out + "\n=== STDERR ===\n" + err)
    remote_md5: dict[str, str] = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            remote_md5[Path(parts[1]).name] = parts[0].lower()
    for name, local_md5 in md5_hashes.items():
        if remote_md5.get(name) != local_md5:
            print(f"MD5 MISMATCH {name}: local={local_md5} remote={remote_md5.get(name)}")
            (ev / "summary.txt").write_text("\n".join(log) + "\n")
            return 3

    run_cmd = (
        f"cd {REMOTE_DIR} && "
        "LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/media/lib:/usr/lib:/lib "
        "timeout -t 90 ./omx_test ./libnvomx.so ./test.h264 "
        f"{EXPECT_FRAMES} {REMOTE_OUT} "
        f"> {REMOTE_DIR}/omx_test.log 2>&1; rc=$?; "
        "echo TEST_RC=$rc; "
        "echo ===LOG===; cat "
        f"{REMOTE_DIR}/omx_test.log; "
        "echo ===HASHES===; cat "
        f"{REMOTE_OUT}/hashes.txt 2>/dev/null; "
        "echo ===FILES===; ls -l "
        f"{REMOTE_OUT} {REMOTE_DIR}/helper.log 2>&1; "
        "echo ===HELPER_LOG===; cat "
        f"{REMOTE_DIR}/helper.log 2>/dev/null"
    )
    t0 = time.time()
    code, out, err = r.run(ssh, run_cmd, pw, 120)
    elapsed = time.time() - t0
    emit(f"=== RUN (ssh_rc={code}, elapsed={elapsed:.1f}s) ===\n" + out +
         (f"\n[stderr]\n{err}" if err.strip() else ""))
    (ev / "run.log").write_text(out + "\n=== STDERR ===\n" + err)

    # Download the two dumped frames and the hash file.
    for name in ("hashes.txt", "frame-0000.yuv", "frame-0030.yuv"):
        try:
            data = r.download(ssh, f"{REMOTE_OUT}/{name}", pw, 60)
            (ev / name).write_bytes(data)
            emit(f"DOWNLOADED {name} {len(data)} bytes")
        except Exception as exc:  # noqa: BLE001
            emit(f"DOWNLOAD {name} failed: {type(exc).__name__}: {exc}")
    try:
        data = r.download(ssh, f"{REMOTE_DIR}/omx_test.log", pw, 60)
        (ev / "omx_test.log").write_bytes(data)
    except Exception as exc:  # noqa: BLE001
        emit(f"DOWNLOAD omx_test.log failed: {type(exc).__name__}: {exc}")

    code, out, err = r.run(ssh, POSTCHECK, pw, 30)
    emit("=== POSTCHECK ===\n" + out + (f"\n[stderr]\n{err}" if err.strip() else ""))
    (ev / "postcheck.log").write_text(out + "\n=== STDERR ===\n" + err)

    # Cheap local summary of the result.
    local_run = (ev / "run.log").read_text(errors="replace")
    test_rc = None
    for line in local_run.splitlines():
        if line.startswith("TEST_RC="):
            test_rc = int(line.split("=", 1)[1])
    hashes_file = ev / "hashes.txt"
    frame_count = 0
    if hashes_file.is_file():
        frame_count = sum(1 for line in hashes_file.read_text(errors="replace").splitlines() if line.strip())
    frame0_size = (ev / "frame-0000.yuv").stat().st_size if (ev / "frame-0000.yuv").is_file() else -1
    ok = (test_rc == 0 and frame_count >= EXPECT_FRAMES and frame0_size == 800 * 480 * 3 // 2)
    summary = {
        "time": stamp, "hu_ip": ip, "test_rc": test_rc, "frame_hashes": frame_count,
        "frame0_size": frame0_size, "ssh_elapsed_s": round(elapsed, 1),
        "ok": ok, "local_sha256": sha_hashes, "local_md5": md5_hashes,
        "remote_md5": remote_md5,
    }
    (ev / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    emit("=== SUMMARY ===\n" + json.dumps(summary, indent=2))
    (ev / "test.log").write_text("\n".join(log) + "\n")
    return 0 if ok else 4


if __name__ == "__main__":
    raise SystemExit(main())
