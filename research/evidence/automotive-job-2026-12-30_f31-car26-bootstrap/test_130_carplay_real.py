#!/usr/bin/env python3
"""Real-USB CarPlay session with the swomx software decoder on the 26er HU.

Stages the 130 daemon, the 130 HMI plugin, the OMX shim and h264sb under
/tmp/carplay130-sw.  Separate subcommands start the daemon (with temporary
usb0 IPv6 firewall rules), install the HMI plugin after the iPhone reached
CarPlayStartSession, inspect the live state, collect logs and restore the
stock HMI.  Nothing is flashed; the plugin directory is the only persistent
path touched and is moved out again by ``cleanup``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[2]
sys.path.insert(0, str(JOB))
sys.path.insert(0, str(JOB / "pkg" / "scripts"))

import entrynav_remote as r  # noqa: E402
import test_130_phase1 as t1  # noqa: E402

RES = ROOT / "carplay-f31-entrynav" / "research" / "car26-carplay-130-swdecode-2026-12-31"
BUNDLE = ROOT / "re" / "entrynav-carplay-130_026_001-armv7" / "entrynav-carplay-130_026_001-armv7"
REMOTE = "/tmp/carplay130-sw"
REMOTE_STATE = REMOTE + "/state"
REMOTE_PLUGIN = "/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay"
REMOTE_SOCK = "/tmp/entrynav-rhmi.sock"
DEFAULT_RUN = JOB / "evidence" / "2026-12-31-real-carplay-run1"

# The binaries are pinned so a build or copy mistake cannot silently put a
# different decoder into the car.  The framed decoder pair and the maxfps
# daemon passed the offline host/QEMU suites; the live F31 validation is next.
SHA256 = {
    "entrynav_carplayd_entrynav.alloc4m":
        "0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553",
    "libEntryNavCarPlay.so":
        "4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec",
    "libnvomx.so":
        "879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35",
    "h264sb":
        "651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7",
}

PRECHECK = r"""
echo "UP=$(cut -d' ' -f1 /proc/uptime)"
echo "HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)"
if [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ]; then echo "PLUGIN_DIR=present"; else echo "PLUGIN_DIR=absent"; fi
echo "IPHONE:"
for d in /sys/bus/usb/devices/*; do
  [ -f "$d/idVendor" ] || continue
  v=$(cat "$d/idVendor"); p=$(cat "$d/idProduct")
  case "$v:$p" in
    05ac:*) echo "  $(basename "$d") $v:$p cfg=$(cat "$d/bConfigurationValue" 2>/dev/null)";;
  esac
done
echo "PROCS:"
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  case "$c" in
    entrynav_carpla*|h264sb|omx_test|HmiMain3D)
      echo "  PID=${d#/proc/} COMM=$c";;
  esac
done
echo "USB0_FW:"
ip6tables -S INPUT 2>&1 | grep usb0 || true
ip6tables -S OUTPUT 2>&1 | grep usb0 || true
echo "TMP=$(df -h /tmp | tail -1)"
echo "MEM:"
grep -E 'MemTotal|MemFree' /proc/meminfo
"""

STATUS_SHELL = r"""
echo "UP=$(cut -d' ' -f1 /proc/uptime)"
echo "HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)"
echo "PLUGIN_DIR=$( [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ] && echo present || echo absent )"
DPID=""
[ -f /tmp/carplay130-sw/daemon.pid ] && DPID=$(cat /tmp/carplay130-sw/daemon.pid)
echo "DAEMON_PID=$DPID"
if [ -n "$DPID" ] && [ -d "/proc/$DPID" ]; then
  echo "DAEMON_COMM=$(cat /proc/$DPID/comm 2>/dev/null)"
  echo -n "DAEMON_CMD="; tr '\0' ' ' < "/proc/$DPID/cmdline" 2>/dev/null; echo
  if grep -q '/tmp/carplay130-sw/libnvomx.so' "/proc/$DPID/maps" 2>/dev/null; then
    echo "SHIM_MAPPED=yes"
  else
    echo "SHIM_MAPPED=no"
  fi
else
  echo "DAEMON_COMM=not-running"
fi
echo "HELPER_PROCS:"
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  if [ "$c" = h264sb ]; then
    echo "  PID=${d#/proc/} PPID=$(awk '/^PPid:/{print $2}' "$d/status" 2>/dev/null) STATE=$(awk '/^State:/{print $2}' "$d/status" 2>/dev/null)"
  fi
done
echo "HMI_PROCS:"
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  if [ "$c" = HmiMain3D ]; then
    echo "  PID=${d#/proc/}"
    if grep -q '/tmp/carplay130-sw/libEntryNavCarPlay.so' "$d/maps" 2>/dev/null; then
      echo "  PLUGIN_MAPPED=yes"
    else
      echo "  PLUGIN_MAPPED=no"
    fi
  fi
done
echo "IPHONE:"
for d in /sys/bus/usb/devices/*; do
  [ -f "$d/idVendor" ] || continue
  v=$(cat "$d/idVendor"); p=$(cat "$d/idProduct")
  case "$v:$p" in
    05ac:*) echo "  $(basename "$d") $v:$p cfg=$(cat "$d/bConfigurationValue" 2>/dev/null)";;
  esac
done
echo "USB0_FW:"
ip6tables -S INPUT 2>&1 | grep usb0 || true
ip6tables -S OUTPUT 2>&1 | grep usb0 || true
echo "DAEMON_LOG_MILESTONES:"
grep -a -E 'swomx: (GetHandle|helper started|frames |worker stopped|helper stdin|helper stdout)|mfi: hardware|backend=1|ready mode=|NCM ready|CarPlayStartSession|authentication succeeded|device session ended|rhmi:' /tmp/carplay130-sw/daemon.log 2>/dev/null | tail -40 || true
echo "DAEMON_LOG_TAIL:"
tail -n 30 /tmp/carplay130-sw/daemon.log 2>/dev/null || true
echo "HELPER_LOG_TAIL:"
tail -n 40 /tmp/carplay130-sw/helper.log 2>/dev/null || true
"""


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def read_bytes(path: Path) -> bytes:
    return path.read_bytes()


def manifest_bytes() -> bytes:
    text = (BUNDLE / "EntryNavCarPlay.manifest").read_text()
    old = "/aufs/kisu/entrynav_carplay/libEntryNavCarPlay.so"
    new = REMOTE + "/libEntryNavCarPlay.so"
    if old not in text:
        raise SystemExit("unexpected manifest template")
    return text.replace(old, new).encode()


def stage_files() -> dict[str, tuple[bytes, int]]:
    out: dict[str, tuple[bytes, int]] = {}
    mapping = {
        "entrynav_carplayd_entrynav.alloc4m":
            JOB / "pkg" / "carplay130-patched" / "entrynav_carplayd_entrynav.alloc4m.maxfps",
        "libEntryNavCarPlay.so": BUNDLE / "libEntryNavCarPlay.so",
        "CarPlay.xml": BUNDLE / "CarPlay.xml",
        "libnvomx.so": RES / "bin" / "libnvomx.so",
        "h264sb": RES / "bin" / "h264sb",
    }
    for name, path in mapping.items():
        if not path.is_file():
            raise SystemExit(f"missing local file: {path}")
        data = read_bytes(path)
        if name in SHA256 and sha256_bytes(data) != SHA256[name]:
            raise SystemExit(
                f"SHA-256 mismatch for local {name}: {sha256_bytes(data)} != {SHA256[name]}")
        out[name] = (data, 0o755 if name not in ("CarPlay.xml",) else 0o644)
    out["EntryNavCarPlay.manifest"] = (manifest_bytes(), 0o644)
    return out


def connect() -> tuple[str, object, str]:
    ip, local = t1.discover_hu()
    print(f"LOCAL {local} HU_IP {ip}")
    if not ip or ip == "0.0.0.0" or not local:
        raise SystemExit("NO_ENET: HU not reachable")
    payload, env = r.make_env(r.data_dir_default())
    ssh = r.make_ssh(ip, payload, env, r.data_dir_default(), log=lambda m: None)
    return ip, ssh, r.root_password()


def run(ssh, cmd: str, pw: str, timeout: float = 60.0) -> tuple[int, str, str]:
    code, out, err = r.run(ssh, cmd, pw, timeout)
    return code, out, err


def write_evidence(run_dir: Path, name: str, text: str) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / name).write_text(text)


def remote_daemon_state(ssh, pw: str) -> tuple[str, str, str]:
    code, out, err = run(
        ssh,
        "P=$(cat /tmp/carplay130-sw/daemon.pid 2>/dev/null); "
        "echo PID=$P; if [ -n \"$P\" ] && [ -d /proc/$P ]; then "
        "echo COMM=$(cat /proc/$P/comm 2>/dev/null); "
        "printf 'CMD='; tr '\\0' ' ' < /proc/$P/cmdline 2>/dev/null; echo; fi",
        pw, 15)
    pid = ""
    comm = ""
    cmd = ""
    for line in out.splitlines():
        if line.startswith("PID="):
            pid = line.split("=", 1)[1].strip()
        elif line.startswith("CMD="):
            cmd = line.split("=", 1)[1].strip()
        elif line.startswith("COMM="):
            comm = line.split("=", 1)[1].strip()
        elif line.strip():
            comm = line.strip()
    return pid, comm, cmd


def cmd_precheck(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    code, out, err = run(ssh, PRECHECK, pw, 30)
    text = f"TIME={now()}\nHU_IP={ip}\n" + out + ("\n=== STDERR ===\n" + err if err.strip() else "")
    write_evidence(rd, "precheck.log", text)
    print(text)
    return 0


def cmd_stage(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    files = stage_files()
    print(f"STAGE {len(files)} files to {REMOTE}")
    code, out, err = run(ssh, f"mkdir -p {REMOTE} && echo MKDIR_RC=$?", pw, 20)
    print(out.strip())
    if code != 0:
        print(err)
        return 3

    local_meta: dict[str, dict[str, object]] = {}
    for name, (data, mode) in files.items():
        r.upload(ssh, f"{REMOTE}/{name}", data, pw, mode=mode)
        local_meta[name] = {"size": len(data), "md5": md5_bytes(data), "sha256": sha256_bytes(data)}
        print(f"UPLOADED {name} {len(data)} bytes")

    names = " ".join(f"{REMOTE}/{n}" for n in files)
    code, out, err = run(ssh, f"md5sum {names}", pw, 30)
    remote_md5: dict[str, str] = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            remote_md5[Path(parts[1]).name] = parts[0].lower()
    for name, meta in local_meta.items():
        if remote_md5.get(name) != meta["md5"]:
            print(f"MD5 MISMATCH {name}: local={meta['md5']} remote={remote_md5.get(name)}")
            return 4
    code, out, err = run(ssh, PRECHECK, pw, 30)
    pre = f"TIME={now()}\nHU_IP={ip}\n" + out + ("\n=== STDERR ===\n" + err if err.strip() else "")
    write_evidence(rd, "stage-precheck.log", pre)
    write_evidence(rd, "stage.json", json.dumps(local_meta, indent=2) + "\n")
    (rd / "manifest.remote.xml").write_bytes(files["EntryNavCarPlay.manifest"][0])
    print(out)
    print("STAGE_OK")
    return 0


def cmd_start(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    if not (rd / "stage.json").is_file():
        print("Run 'stage' first (missing stage.json)")
        return 2
    pid, comm, cmd = remote_daemon_state(ssh, pw)
    if pid and "entrynav_carplayd" in cmd:
        print(f"daemon already running pid={pid} comm={comm}; refusing to start a second one")
        return 3

    # A plugin from an earlier run would put the HMI into the CarPlay app
    # before the software decoder is known to work.  Keep the pairing phase
    # with the stock iDrive visible.
    code, out, err = run(
        ssh,
        "if [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ]; then echo PLUGIN_PRESENT; else echo PLUGIN_ABSENT; fi",
        pw, 15)
    if "PLUGIN_PRESENT" in out and not args.allow_plugin:
        print("HMI plugin directory is present; run cleanup first")
        return 4

    # ip6tables 1.4.7 on the 26er does not implement -C; inspect -S instead.
    firewall_cmd = r"""
if ip6tables -S INPUT 2>/dev/null | grep -q -- '-A INPUT -i usb0 -j ACCEPT'; then
  echo "FW_INPUT=preexisting"
else
  ip6tables -I INPUT 1 -i usb0 -j ACCEPT && printf '1\n' > /tmp/carplay130-sw/fw_input_added && echo "FW_INPUT=added"
fi
if ip6tables -S OUTPUT 2>/dev/null | grep -q -- '-A OUTPUT -o usb0 -j ACCEPT'; then
  echo "FW_OUTPUT=preexisting"
else
  ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT && printf '1\n' > /tmp/carplay130-sw/fw_output_added && echo "FW_OUTPUT=added"
fi
"""
    code, out, err = run(ssh, firewall_cmd, pw, 20)
    print(out)
    if code != 0:
        print("firewall setup failed:", err)
        return 5

    audio_backend = getattr(args, "audio_backend", "null")
    vmost_mode = getattr(args, "vmost_mode", "none")
    audio_main = getattr(args, "audio_main", "dev_a4a")
    audio_alt = getattr(args, "audio_alt", "dev_a4a_mix")
    audio_mic = getattr(args, "audio_mic", "dev_mic")
    wav_out = getattr(args, "wav_out", "")
    alsa_config = getattr(args, "alsa_config", "")
    if audio_backend == "wav" and not wav_out:
        wav_out = REMOTE + "/audio.wav"
    if wav_out and not re.fullmatch(r"/tmp/[A-Za-z0-9_./-]+", wav_out):
        print(f"invalid wav-out: {wav_out!r}")
        return 5
    if audio_backend != "wav":
        wav_out = ""
    if alsa_config and not re.fullmatch(r"/tmp/[A-Za-z0-9_./-]+", alsa_config):
        print(f"invalid alsa-config: {alsa_config!r}")
        return 5
    trace = bool(getattr(args, "trace", False))
    max_fps = int(getattr(args, "max_fps", 30))
    decoder_threads = int(getattr(args, "decoder_threads", 2))
    if max_fps < 15 or max_fps > 60:
        print(f"invalid max-fps (15..60): {max_fps}")
        return 5
    if decoder_threads not in (1, 2):
        print(f"invalid decoder-threads (1 or 2): {decoder_threads}")
        return 5
    for label, value in (("audio-main", audio_main), ("audio-alt", audio_alt),
                         ("audio-mic", audio_mic)):
        if not re.fullmatch(r"[A-Za-z0-9_.:/,-]+", value):
            print(f"invalid {label}: {value!r}")
            return 5
    settings = {
        "audio_backend": audio_backend,
        "audio_main": audio_main,
        "audio_alt": audio_alt,
        "audio_mic": audio_mic,
        "vmost_mode": vmost_mode,
        "jack_env": True,
        "swomx_trace": trace,
        "wav_out": wav_out,
        "alsa_config": alsa_config,
        "max_fps": max_fps,
        "decoder_threads": decoder_threads,
    }
    write_evidence(rd, "start-settings.json", json.dumps(settings, indent=2) + "\n")
    print("START_SETTINGS " + json.dumps(settings))
    trace_env = "export SWOMX_TRACE=1\n" if trace else ""
    threads_env = f"export CARPLAY_SWDEC_THREADS={decoder_threads}\n"
    max_fps_arg = f"--max-fps {max_fps} "
    wav_arg = f"--wav-out {wav_out} " if wav_out else ""
    alsa_env = f"export ALSA_CONFIG_PATH={alsa_config}\n" if alsa_config else ""

    start_cmd = f"""
cd {REMOTE} || exit 1
rm -f {REMOTE_SOCK}
mkdir -p {REMOTE_STATE}
: > daemon.log
export JACK_NO_START_SERVER=1
export JACK_PROMISCUOUS_SERVER=1
export JACKS_USE_CMDLINE='jackd -v -p %p -d alsa -d %d -D -S -r44100 -p512 -n4'
export LD_LIBRARY_PATH={REMOTE}:/opt/system/lib:/opt/system/lib/jack:/opt/media/lib:/usr/lib:/lib
export DISPLAY=:0.0
{alsa_env}{trace_env}{threads_env}  nohup ./entrynav_carplayd_entrynav.alloc4m --mode usb \
  --state-dir {REMOTE_STATE} --rhmi-sock {REMOTE_SOCK} \
  --acp-i2c /dev/i2c-0 --width 800 --height 480 {max_fps_arg}--video-backend tegra \
  --audio-backend {audio_backend} --audio-main {audio_main} \
  --audio-alt {audio_alt} --audio-mic {audio_mic} {wav_arg}\
  --vmost-mode {vmost_mode} < /dev/null >> daemon.log 2>&1 &
echo $! > daemon.pid
sleep 5
P=$(cat daemon.pid)
echo "DAEMON_PID=$P"
if [ -d "/proc/$P" ]; then echo "DAEMON_ALIVE=1"; else echo "DAEMON_ALIVE=0"; fi
ls -l daemon.pid
echo '===LOG_HEAD==='
sed -n '1,80p' daemon.log
i=0
while [ $i -lt 10 ]; do
  grep -q 'ready mode=usb' daemon.log && break
  sleep 1
  i=$((i+1))
done
echo '===SHIM_MAP==='
grep -a '/tmp/carplay130-sw/libnvomx.so' "/proc/$P/maps" 2>/dev/null | head -3 || true
echo '===HELPERS==='
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  [ "$c" = h264sb ] && echo "  PID=${{d#/proc/}} COMM=$c"
done
"""
    code, out, err = run(ssh, start_cmd, pw, 40)
    print(out)
    if err.strip():
        print("STDERR:", err[-1000:])
    write_evidence(rd, "start.log", out + "\n=== STDERR ===\n" + err)
    if "DAEMON_ALIVE=1" not in out or "ready mode=usb" not in out:
        print("DAEMON_START_FAILED")
        return 6
    if "libnvomx.so" not in out.split("===SHIM_MAP===", 1)[-1]:
        print("SHIM_NOT_MAPPED: the stock decoder was loaded instead of swomx")
        return 7
    print("DAEMON_READY_WITH_SHIM")
    return 0


def cmd_install_plugin(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    pid, comm, cmd = remote_daemon_state(ssh, pw)
    if not pid or "entrynav_carplayd" not in cmd:
        print("daemon not running; start it first")
        return 2
    code, out, err = run(ssh, f"grep -a -c 'CarPlayStartSession' {REMOTE}/daemon.log 2>/dev/null || true", pw, 15)
    try:
        sessions = int(out.strip() or "0")
    except ValueError:
        sessions = 0
    if sessions < 1 and not args.force:
        print("CarPlayStartSession not yet in daemon log; wait for the iPhone pairing/auth first "
              "(use status). --force overrides.")
        return 3

    code, out, err = run(
        ssh,
        "if [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ]; then echo PRESENT; else echo ABSENT; fi",
        pw, 15)
    if "PRESENT" in out:
        print("plugin directory already exists; refusing to overwrite it")
        return 4

    files = stage_files()
    plugin_dir = Path("/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay").as_posix()
    code, out, err = run(ssh, f"mkdir -p {REMOTE_PLUGIN} && echo MKDIR_RC=$?", pw, 20)
    if code != 0:
        print(out, err)
        return 5
    for name in ("CarPlay.xml", "EntryNavCarPlay.manifest"):
        r.upload(ssh, f"{REMOTE_PLUGIN}/{name}", files[name][0], pw, mode=0o644)
    run(ssh, f"date +%s > {REMOTE}/plugin_installed", pw, 15)
    verify = f"ls -l {REMOTE_PLUGIN}; grep -n 'libEntryNavCarPlay.so' {REMOTE_PLUGIN}/EntryNavCarPlay.manifest; md5sum {REMOTE}/libEntryNavCarPlay.so"
    code, out, err = run(ssh, verify, pw, 20)
    print(out)
    write_evidence(rd, "plugin-install-before-hmi-restart.log", out + "\n=== STDERR ===\n" + err)

    restart = f"""
systemctl restart HMI.service
echo "HMI_RESTART_RC=$?"
i=0
while [ $i -lt 40 ]; do
  st=$(systemctl is-active HMI.service 2>&1)
  [ "$st" = active ] && break
  sleep 1
  i=$((i+1))
done
echo "HMI_STATE=$(systemctl is-active HMI.service 2>&1) WAIT=$i"
echo "HMI_PLUGIN_MAPS:"
sleep 2
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  if [ "$c" = HmiMain3D ]; then
    echo "  HMI_PID=${{d#/proc/}}"
    grep -a '/tmp/carplay130-sw/libEntryNavCarPlay.so' "$d/maps" 2>/dev/null | head -2 || true
  fi
done
echo "DAEMON_TAIL:"
tail -n 12 /tmp/carplay130-sw/daemon.log 2>/dev/null
"""
    code, out, err = run(ssh, restart, pw, 80)
    print(out)
    if err.strip():
        print("STDERR:", err[-800:])
    write_evidence(rd, "hmi-restart.log", out + "\n=== STDERR ===\n" + err)
    if "HMI_STATE=active" not in out:
        print("HMI_RESTART_FAILED")
        return 6
    if "libEntryNavCarPlay.so" not in out:
        print("PLUGIN_NOT_MAPPED_IN_HMI")
        return 7
    print("PLUGIN_INSTALLED_AND_HMI_RESTARTED")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    code, out, err = run(ssh, STATUS_SHELL, pw, 40)
    text = f"TIME={now()}\nHU_IP={ip}\n" + out + ("\n=== STDERR ===\n" + err if err.strip() else "")
    write_evidence(rd, "status-latest.log", text)
    print(text)
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    raw = rd / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for remote_name, local_name in (
        (f"{REMOTE}/daemon.log", "daemon.log"),
        (f"{REMOTE}/helper.log", "helper.log"),
    ):
        try:
            data = r.download(ssh, remote_name, pw, 90)
            (raw / local_name).write_bytes(data)
            print(f"DOWNLOADED {local_name} {len(data)} bytes")
        except Exception as exc:  # noqa: BLE001
            print(f"DOWNLOAD {remote_name} failed: {type(exc).__name__}: {exc}")
    code, out, err = run(ssh, STATUS_SHELL, pw, 40)
    write_evidence(rd, "status-at-collect.log", out + "\n=== STDERR ===\n" + err)
    print(out)
    return 0


def _current_log_line(ssh, pw: str) -> str:
    code, out, err = run(
        ssh,
        "tail -n 1 /tmp/carplay130-sw/daemon.log 2>/dev/null || true",
        pw, 15)
    return out.strip()


def cmd_wait_session(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    deadline = time.monotonic() + args.timeout
    last = None
    while time.monotonic() < deadline:
        code, out, err = run(
            ssh,
            "grep -a -c 'CarPlayStartSession' /tmp/carplay130-sw/daemon.log 2>/dev/null || true",
            pw, 15)
        try:
            count = int(out.strip() or "0")
        except ValueError:
            count = 0
        line = _current_log_line(ssh, pw)
        if line != last:
            print(f"WAIT_SESSION last_log: {line}")
            last = line
        if count > 0:
            text = f"SESSION_SEEN=1 count={count} time={now()}\nLAST_LOG={line}\n"
            write_evidence(rd, "wait-session.log", text)
            print(text, end="")
            return 0
        time.sleep(2)
    write_evidence(rd, "wait-session.log", f"SESSION_SEEN=0 time={now()} last={last}\n")
    print(f"SESSION_NOT_SEEN within {args.timeout}s; last_log={last}")
    return 4


def cmd_wait_frames(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    deadline = time.monotonic() + args.timeout
    last_frames = 0
    last = None
    while time.monotonic() < deadline:
        code, out, err = run(
            ssh,
            "grep -a -o 'swomx: frames [0-9]*' /tmp/carplay130-sw/daemon.log 2>/dev/null | tail -n 1 || true",
            pw, 15)
        m = re.search(r"swomx: frames (\d+)", out)
        frames = int(m.group(1)) if m else 0
        line = _current_log_line(ssh, pw)
        if frames != last_frames or line != last:
            print(f"WAIT_FRAMES frames={frames} last_log={line}")
            last_frames, last = frames, line
        if frames >= args.min_frames:
            text = f"FRAMES_SEEN={frames} time={now()}\n"
            write_evidence(rd, "wait-frames.log", text)
            print(text, end="")
            return 0
        time.sleep(2)
    write_evidence(rd, "wait-frames.log", f"FRAMES_SEEN={last_frames} timeout={args.timeout}\n")
    print(f"FRAMES_NOT_SEEN>={args.min_frames} within {args.timeout}s; last={last_frames}")
    return 5


def cmd_stop_daemon(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    log: list[str] = []
    stop_daemon(ssh, pw, log)
    write_evidence(rd, "stop-daemon.log", "\n".join(log) + "\n")
    print("DAEMON_ONLY_STOPPED (plugin and firewall left in place)")
    return 0


def stop_daemon(ssh, pw: str, log: list[str]) -> None:
    # Linux comm is truncated to 15 characters ("entrynav_carpla"), so identify
    # the daemon by the exact argv[0] prefix instead.  This also catches a
    # daemon whose pid file was already removed.
    kill_cmd = r"""
PIDS=""
for d in /proc/[0-9]*; do
  [ -r "$d/cmdline" ] || continue
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null)
  case "$c" in
    "./entrynav_carplayd_entrynav.alloc4m "*|"/tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m "*)
      P=${d#/proc/}; echo "STOP_PID=$P CMD=$c"; kill -TERM "$P" 2>/dev/null || true; PIDS="$PIDS $P";;
  esac
done
if [ -z "$PIDS" ]; then
  echo NO_DAEMON
else
  i=0
  while [ $i -lt 20 ]; do
    any=0
    for P in $PIDS; do [ -d "/proc/$P" ] && any=1; done
    [ $any -eq 0 ] && break
    sleep 0.5
    i=$((i+1))
  done
  for P in $PIDS; do
    if [ -d "/proc/$P" ]; then echo "KILL_PID=$P"; kill -KILL "$P" 2>/dev/null || true; fi
  done
  sleep 1
  echo DAEMON_STOPPED
fi
rm -f /tmp/carplay130-sw/daemon.pid
"""
    code, out, err = run(ssh, kill_cmd, pw, 30)
    log.append(out)
    print(out.strip())
    # The helper child should disappear with the daemon.  If a h264sb process
    # survived, terminate only a pid whose comm is h264sb.
    code, out, err = run(
        ssh,
        "for d in /proc/[0-9]*; do c=$(cat \"$d/comm\" 2>/dev/null) || continue; "
        "if [ \"$c\" = h264sb ]; then P=${d#/proc/}; kill -TERM $P 2>/dev/null || true; echo HELPER_LEFT=$P; fi; done",
        pw, 20)
    if out.strip():
        log.append(out)
        print(out.strip())
    run(ssh, f"rm -f {REMOTE}/daemon.pid", pw, 15)


def cmd_cleanup(args: argparse.Namespace) -> int:
    ip, ssh, pw = connect()
    rd = Path(args.run_dir)
    log: list[str] = []

    # 1. Stop the CarPlay daemon by exact PID.
    stop_daemon(ssh, pw, log)

    # 2. Move only a plugin directory that this test installed, then restart HMI.
    code, out, err = run(
        ssh,
        "if [ -d /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay ]; then "
        "  if [ -f /tmp/carplay130-sw/plugin_installed ] || "
        "     grep -q '/tmp/carplay130-sw/libEntryNavCarPlay.so' "
        "       /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/EntryNavCarPlay.manifest 2>/dev/null; then "
        "    D=/tmp/EntryNavCarPlay.disabled.$(date +%s); "
        "    if [ -e \"$D\" ]; then echo DEST_EXISTS=$D; exit 3; fi; "
        "    mv /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay \"$D\" && "
        "    echo \"PLUGIN_MOVED=$D\"; "
        "    rm -f /tmp/carplay130-sw/plugin_installed; "
        "  else echo 'PLUGIN_DIR_NOT_OURS'; exit 2; fi; "
        "else echo 'NO_PLUGIN_DIR'; fi",
        pw, 20)
    log.append(out)
    print(out.strip())
    if code not in (0,):
        print("cleanup plugin step failed:", err)
        write_evidence(rd, "cleanup.log", "\n".join(log))
        return 3
    if "PLUGIN_MOVED=" in out:
        code, out, err = run(
            ssh,
            "systemctl restart HMI.service; echo \"HMI_RESTART_RC=$?\"; "
            "i=0; while [ $i -lt 40 ]; do st=$(systemctl is-active HMI.service 2>&1); "
            "[ \"$st\" = active ] && break; sleep 1; i=$((i+1)); done; "
            "echo \"HMI_STATE=$(systemctl is-active HMI.service 2>&1) WAIT=$i\"; "
            "echo \"CECONN_STATE=$(systemctl is-active ceconn.service 2>&1)\"",
            pw, 70)
        log.append(out)
        print(out.strip())
        if "HMI_STATE=active" not in out:
            print("HMI restart after plugin removal failed")
            write_evidence(rd, "cleanup.log", "\n".join(log))
            return 4

    # 3. Remove exactly the IPv6 usb0 rules this script added.
    fw = r"""
if [ -f /tmp/carplay130-sw/fw_input_added ]; then
  ip6tables -D INPUT -i usb0 -j ACCEPT 2>/dev/null && { rm -f /tmp/carplay130-sw/fw_input_added; echo FW_INPUT_REMOVED; } || echo FW_INPUT_REMOVE_FAILED
else
  echo FW_INPUT_NOT_ADDED_BY_US
fi
if [ -f /tmp/carplay130-sw/fw_output_added ]; then
  ip6tables -D OUTPUT -o usb0 -j ACCEPT 2>/dev/null && { rm -f /tmp/carplay130-sw/fw_output_added; echo FW_OUTPUT_REMOVED; } || echo FW_OUTPUT_REMOVE_FAILED
else
  echo FW_OUTPUT_NOT_ADDED_BY_US
fi
"""
    code, out, err = run(ssh, fw, pw, 20)
    log.append(out)
    print(out.strip())

    code, out, err = run(ssh, PRECHECK, pw, 30)
    log.append("=== POSTCHECK ===\n" + out)
    write_evidence(rd, "cleanup.log", "\n".join(log) + "\n=== STDERR ===\n" + err)
    print("=== POSTCHECK ===\n" + out)
    print("CLEANUP_DONE")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-dir", default=str(DEFAULT_RUN), help="local evidence directory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("precheck")
    sub.add_parser("stage")
    p = sub.add_parser("start")
    p.add_argument("--allow-plugin", action="store_true",
                   help="restart the daemon although the HMI plugin is already installed")
    p.add_argument("--audio-backend", choices=["null", "alsa", "auto", "wav"],
                   default="null", help="daemon audio backend (default: null)")
    p.add_argument("--audio-main", default="dev_a4a")
    p.add_argument("--audio-alt", default="dev_a4a_mix")
    p.add_argument("--audio-mic", default="dev_mic")
    p.add_argument("--wav-out", default="",
                   help="WAV path (under /tmp) when --audio-backend wav")
    p.add_argument("--alsa-config", default="",
                   help="ALSA config file under /tmp for the daemon (ALSA_CONFIG_PATH)")
    p.add_argument("--vmost-mode", choices=["none", "auto", "libvmost", "sim"],
                   default="none", help="daemon vMOST mode (default: none)")
    p.add_argument("--trace", action="store_true",
                   help="set SWOMX_TRACE=1 for per-frame shim timing logs")
    p.add_argument("--max-fps", type=int, default=30,
                   choices=[15, 20, 25, 30, 60],
                   help="AirPlay maxFPS advertised to the iPhone (default: 30; "
                        "daemon accept range 15..60)")
    p.add_argument("--decoder-threads", type=int, default=2,
                   choices=[1, 2],
                   help="h264sb frame threads (default: 2; 1 enables LOW_DELAY)")
    p = sub.add_parser("install-plugin")
    p.add_argument("--force", action="store_true", help="install before CarPlayStartSession is logged")
    sub.add_parser("status")
    sub.add_parser("collect")
    sub.add_parser("cleanup")
    sub.add_parser("stop-daemon")
    p = sub.add_parser("wait-session")
    p.add_argument("--timeout", type=int, default=180)
    p = sub.add_parser("wait-frames")
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--min-frames", type=int, default=1)
    args = ap.parse_args()
    fn = {
        "precheck": cmd_precheck,
        "stage": cmd_stage,
        "start": cmd_start,
        "install-plugin": cmd_install_plugin,
        "status": cmd_status,
        "collect": cmd_collect,
        "cleanup": cmd_cleanup,
        "stop-daemon": cmd_stop_daemon,
        "wait-session": cmd_wait_session,
        "wait-frames": cmd_wait_frames,
    }[args.cmd]
    return fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
