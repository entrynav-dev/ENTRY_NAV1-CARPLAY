#!/usr/bin/env python3
"""Stage and run the EntryNav1 130.026.001 CarPlay software-decoder route over SSH.

This automates the sequence that produced visible CarPlay video on the test
car (F31 LCI 2018, HU_ENTRYNAV, SW 130.026.001, 800x480) with the
third-party 130 native CarPlay bundle, the patched daemon and the software
decoder from this repository.

What it needs from you:
  * root SSH access to the head unit (password or an SSH key);
  * the third-party 130.026.001 native CarPlay bundle directory containing
    entrynav_carplayd_entrynav, libEntryNavCarPlay.so,
    EntryNavCarPlay.manifest and CarPlay.xml;
  * libnvomx.so and h264sb built from decoder/ (or the validated binaries).

What it changes on the head unit:
  * files under /tmp/carplay130-sw (volatile);
  * the HMI plugin directory /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay
    when you run install-plugin;
  * temporary IPv6 usb0 ACCEPT rules while a session runs;
  * HMI.service is restarted when the plugin is installed or removed.

It does not flash firmware or change vehicle coding. See
docs/REPRODUCE.md for the manual sequence and README.md for the known issues.

The script is POSIX/Linux/macOS oriented: it uses the system ssh client.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DEFAULT_REMOTE = "/tmp/carplay130-sw"
REMOTE_SOCK = "/tmp/entrynav-rhmi.sock"
PLUGIN_DIR = "/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay"
REMOTE_DAEMON = "entrynav_carplayd_entrynav.alloc4m"

EXPECTED = {
    "daemon_original": "43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe",
    "daemon_v2": "0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695",
    "daemon_alloc4m": "d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26",
    "daemon_maxfps": "0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553",
    "plugin": "4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec",
    "libnvomx": "879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35",
    "h264sb": "651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7",
}

BUNDLE_FILES = (
    "entrynav_carplayd_entrynav",
    "libEntryNavCarPlay.so",
    "EntryNavCarPlay.manifest",
    "CarPlay.xml",
)


class InstallerError(Exception):
    """A step failed; the message says what to check."""


@dataclass
class Result:
    returncode: int
    out: str
    err: str


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def say(message: str) -> None:
    print(message, flush=True)


def ssh_version(ssh_bin: str) -> tuple[int, int]:
    try:
        result = subprocess.run([ssh_bin, "-V"], stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return (0, 0)
    text = (result.stderr or result.stdout).decode("utf-8", "replace")
    match = re.search(r"OpenSSH[^\d]*(\d+)\.(\d+)", text)
    if match:
        return int(match.group(1)), int(match.group(2))
    return (0, 0)


class Ssh:
    """Small wrapper around the system OpenSSH client for the old head unit."""

    def __init__(self, host: str, port: int, user: str, password: Optional[str],
                 data_dir: Path, host_key_file: Optional[Path] = None) -> None:
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.data_dir = data_dir
        self.ssh_bin = os.environ.get("ENTRYNAV_SSH_BIN", "ssh")
        self.ssh_major, self.ssh_minor = ssh_version(self.ssh_bin)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.known_hosts = self.data_dir / "known_hosts"
        self.askpass: Optional[Path] = None
        self.strict_host_key = False
        if host_key_file is not None:
            fields = host_key_file.read_text(encoding="utf-8").strip().split()
            if len(fields) < 2:
                raise InstallerError("host key file must contain an OpenSSH public key")
            token = host if port == 22 else "[%s]:%d" % (host, port)
            self.known_hosts.write_text(
                "%s %s %s\n" % (token, fields[0], fields[1]), encoding="utf-8")
            self.strict_host_key = True
        if password is not None:
            self.askpass = self.data_dir / "askpass.sh"
            self.askpass.write_text(
                "#!/bin/sh\nprintf '%s\\n' \"$ENTRYNAV_SSH_PASSWORD\"\n",
                encoding="utf-8")
            self.askpass.chmod(0o700)

    def _options(self, key_auth: bool) -> list[str]:
        options = [
            "-T",
            "-p", str(self.port),
            "-o", "ConnectTimeout=10",
            "-o", "ServerAliveInterval=10",
            "-o", "ServerAliveCountMax=2",
            "-o", "KexAlgorithms=+diffie-hellman-group14-sha1",
            "-o", "HostKeyAlgorithms=+ssh-rsa",
            "-o", "Ciphers=+aes128-cbc,aes256-cbc,3des-cbc",
            "-o", "MACs=+hmac-sha1",
            "-o", "StrictHostKeyChecking=" + ("yes" if self.strict_host_key else "accept-new"),
            "-o", "UserKnownHostsFile=" + str(self.known_hosts),
            "-o", "LogLevel=ERROR",
        ]
        if key_auth:
            options += ["-o", "BatchMode=yes"]
            if self.ssh_major > 8 or (self.ssh_major == 8 and self.ssh_minor >= 5) or self.ssh_major == 0:
                options += ["-o", "PubkeyAcceptedAlgorithms=+ssh-rsa"]
        else:
            options += [
                "-o", "PasswordAuthentication=yes",
                "-o", "PubkeyAuthentication=no",
                "-o", "BatchMode=no",
                "-o", "NumberOfPasswordPrompts=1",
            ]
        return options

    def _env(self) -> Optional[dict[str, str]]:
        if self.password is None:
            return None
        env = dict(os.environ)
        env["ENTRYNAV_SSH_PASSWORD"] = self.password
        env["SSH_ASKPASS"] = str(self.askpass)
        env["SSH_ASKPASS_REQUIRE"] = "force"
        env["DISPLAY"] = env.get("DISPLAY") or "localhost:0"
        return env

    def run(self, command: str, input_bytes: Optional[bytes] = None,
            timeout: float = 60.0) -> Result:
        argv = [self.ssh_bin] + self._options(key_auth=self.password is None)
        argv += ["%s@%s" % (self.user, self.host), command]
        try:
            proc = subprocess.run(argv, input=input_bytes, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, timeout=timeout,
                                  env=self._env())
        except subprocess.TimeoutExpired:
            return Result(124, "", "timeout after %.0f s" % timeout)
        except OSError as exc:
            return Result(126, "", str(exc))
        return Result(proc.returncode,
                      proc.stdout.decode("utf-8", "replace"),
                      proc.stderr.decode("utf-8", "replace"))

    def must(self, command: str, what: str, input_bytes: Optional[bytes] = None,
             timeout: float = 60.0) -> Result:
        result = self.run(command, input_bytes, timeout)
        if result.returncode != 0:
            raise InstallerError("%s failed (exit %d): %s" % (
                what, result.returncode, (result.err or result.out).strip()[:500]))
        return result

    def upload(self, remote_path: str, data: bytes, mode: int) -> None:
        quoted = shlex.quote(remote_path)
        self.must("umask 077; cat > " + quoted, "upload " + remote_path,
                  input_bytes=data, timeout=180)
        self.must("chmod %o %s" % (mode, quoted), "chmod " + remote_path, timeout=20)

    def remote_hash(self, remote_path: str) -> tuple[str, str]:
        quoted = shlex.quote(remote_path)
        result = self.run("sha256sum %s 2>/dev/null || true" % quoted, timeout=30)
        fields = result.out.split()
        if fields and re.fullmatch(r"[0-9a-f]{64}", fields[0]):
            return "sha256", fields[0]
        result = self.run("md5sum %s 2>/dev/null || true" % quoted, timeout=30)
        fields = result.out.split()
        if fields and re.fullmatch(r"[0-9a-f]{32}", fields[0]):
            return "md5", fields[0]
        raise InstallerError("cannot read a checksum for " + remote_path)


# --------------------------------------------------------------------------- #
# Local preparation
# --------------------------------------------------------------------------- #
def load_bundle(bundle_dir: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name in BUNDLE_FILES:
        path = bundle_dir / name
        if not path.is_file():
            raise InstallerError("bundle file missing: %s" % path)
        files[name] = path.read_bytes()
    plugin_hash = sha256_bytes(files["libEntryNavCarPlay.so"])
    if plugin_hash != EXPECTED["plugin"]:
        raise InstallerError(
            "libEntryNavCarPlay.so hash %s does not match the tested 130.026.001 plugin %s"
            % (plugin_hash, EXPECTED["plugin"]))
    return files


def rewrite_manifest(manifest: str, remote_dir: str) -> bytes:
    target = "%s/libEntryNavCarPlay.so" % remote_dir
    new_text, count = re.subn(
        r"<file>\s*[^<]*libEntryNavCarPlay\.so\s*</file>",
        "<file>%s</file>" % target, manifest, count=1)
    if count != 1:
        raise InstallerError("EntryNavCarPlay.manifest has no <file>...libEntryNavCarPlay.so</file> element")
    return new_text.encode("utf-8")


def _run_patch(script: str, source: Path, target: Path, label: str) -> None:
    result = subprocess.run(
        [sys.executable, str(REPO / "daemon-patch" / script),
         str(source), str(target)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if result.returncode != 0:
        raise InstallerError("%s failed: %s" % (
            label,
            (result.stderr or result.stdout).decode("utf-8", "replace").strip()[:400]))


def prepare_daemon(bundle_daemon: Path, out_dir: Path) -> Path:
    """Apply the daemon patch chain (v2, alloc4m, maxfps) in a temp dir."""
    data = bundle_daemon.read_bytes()
    digest = sha256_bytes(data)
    stages = [EXPECTED["daemon_original"], EXPECTED["daemon_v2"],
              EXPECTED["daemon_alloc4m"], EXPECTED["daemon_maxfps"]]
    if digest not in stages:
        raise InstallerError(
            "unexpected daemon SHA-256 %s; expected the 130.026.001 bundle daemon %s"
            % (digest, EXPECTED["daemon_original"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    current = out_dir / "daemon.input"
    current.write_bytes(data)
    index = stages.index(digest)
    steps = [
        ("patch_130_daemon.py", EXPECTED["daemon_v2"], "daemon patch 1"),
        ("patch_130_daemon_alloc4m.py", EXPECTED["daemon_alloc4m"], "daemon patch 2"),
        ("patch_130_daemon_maxfps.py", EXPECTED["daemon_maxfps"], "daemon patch 3 (maxfps)"),
    ]
    for step in steps[index:]:
        script, expected, label = step
        target = out_dir / ("stage-" + expected[:8])
        _run_patch(script, current, target, label)
        if sha256_file(target) != expected:
            raise InstallerError("%s output hash does not match %s" % (label, expected))
        current = target
    final = out_dir / REMOTE_DAEMON
    final.write_bytes(current.read_bytes())
    final.chmod(0o755)
    if sha256_file(final) != EXPECTED["daemon_maxfps"]:
        raise InstallerError("patched daemon hash does not match the tested maxfps daemon")
    return final

def load_decoder(paths: list[Path], names: list[str], allow_unverified: bool) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name, path in zip(names, paths):
        if not path.is_file():
            raise InstallerError("decoder file missing: %s" % path)
        data = path.read_bytes()
        digest = sha256_bytes(data)
        if digest != EXPECTED[name]:
            message = ("%s hash %s differs from the tested build %s"
                       % (path, digest, EXPECTED[name]))
            if not allow_unverified:
                raise InstallerError(message + "; rebuild with decoder/src or pass "
                                     "--allow-unverified-decoder to use it anyway")
            say("WARNING: " + message)
        files[name] = data
    return files


def gather(args: argparse.Namespace) -> dict[str, object]:
    bundle_dir = Path(args.bundle).expanduser().resolve()
    files = load_bundle(bundle_dir)
    if args.libnvomx:
        libnvomx = Path(args.libnvomx).expanduser().resolve()
    else:
        libnvomx = Path(args.decoder_dir).expanduser().resolve() / "libnvomx.so"
    if args.h264sb:
        h264sb = Path(args.h264sb).expanduser().resolve()
    else:
        h264sb = Path(args.decoder_dir).expanduser().resolve() / "h264sb"
    decoder = load_decoder([libnvomx, h264sb], ["libnvomx", "h264sb"],
                           args.allow_unverified_decoder)
    data_dir = Path(args.data_dir).expanduser().resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="prepare-", dir=str(data_dir)) as tmp:
        daemon_path = prepare_daemon(bundle_dir / "entrynav_carplayd_entrynav", Path(tmp))
        files["entrynav_carplayd_entrynav.alloc4m"] = daemon_path.read_bytes()
    files["libnvomx.so"] = decoder["libnvomx"]
    files["h264sb"] = decoder["h264sb"]
    files["EntryNavCarPlay.manifest"] = rewrite_manifest(
        files["EntryNavCarPlay.manifest"].decode("utf-8"), args.remote_dir)
    return {"files": files}


# --------------------------------------------------------------------------- #
# Remote scripts
# --------------------------------------------------------------------------- #
PRECHECK = r"""
for d in /proc/[0-9]*; do
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null) || continue
  case "$c" in
    *entrynav_carplayd*) echo "DAEMON_PROC=${d#/proc/} $c";;
  esac
done
if [ -d %PLUGIN% ]; then echo PLUGIN_DIR=present; else echo PLUGIN_DIR=absent; fi
echo HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)
"""

FIREWALL = r"""
if ip6tables -S INPUT 2>/dev/null | grep -q -- '-A INPUT -i usb0 -j ACCEPT'; then
  echo FW_INPUT=preexisting
else
  ip6tables -I INPUT 1 -i usb0 -j ACCEPT && printf '1\n' > %REMOTE%/fw_input_added && echo FW_INPUT=added || echo FW_INPUT=failed
fi
if ip6tables -S OUTPUT 2>/dev/null | grep -q -- '-A OUTPUT -o usb0 -j ACCEPT'; then
  echo FW_OUTPUT=preexisting
else
  ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT && printf '1\n' > %REMOTE%/fw_output_added && echo FW_OUTPUT=added || echo FW_OUTPUT=failed
fi
"""

START = r"""
cd %REMOTE% || exit 1
rm -f %SOCK%
mkdir -p %REMOTE%/state
: > daemon.log
export JACK_NO_START_SERVER=1
export JACK_PROMISCUOUS_SERVER=1
export JACKS_USE_CMDLINE='jackd -v -p %p -d alsa -d %d -D -S -r44100 -p512 -n4'
export LD_LIBRARY_PATH=%REMOTE%:/opt/system/lib:/opt/system/lib/jack:/opt/media/lib:/usr/lib:/lib
export DISPLAY=:0.0
nohup ./%DAEMON% --mode usb \
  --state-dir %REMOTE%/state --rhmi-sock %SOCK% \
  --acp-i2c /dev/i2c-0 --width 800 --height 480 --video-backend tegra \
  --audio-backend null --audio-main dev_a4a --audio-alt dev_a4a_mix \
  --audio-mic dev_mic --vmost-mode none --max-fps %MAXFPS% < /dev/null >> daemon.log 2>&1 &
echo $! > daemon.pid
sleep 3
P=$(cat daemon.pid 2>/dev/null)
echo "DAEMON_PID=$P"
if [ -n "$P" ] && [ -d "/proc/$P" ]; then echo DAEMON_ALIVE=1; else echo DAEMON_ALIVE=0; fi
i=0
while [ $i -lt 20 ]; do
  grep -q 'ready mode=usb' daemon.log && break
  sleep 1
  i=$((i+1))
done
if grep -q 'ready mode=usb' daemon.log; then echo READY=1; else echo READY=0; fi
if [ -n "$P" ] && grep -a -q '%REMOTE%/libnvomx.so' "/proc/$P/maps" 2>/dev/null; then
  echo SHIM_MAPPED=1
else
  echo SHIM_MAPPED=0
fi
grep -a -E 'swomx: (GetHandle|helper started)|video: backend=1 ready|ready mode=usb' daemon.log | tail -8 || true
"""

STATUS = r"""
echo "UPTIME=$(cut -d' ' -f1 /proc/uptime)"
echo "HMI=$(systemctl is-active HMI.service 2>&1) CECONN=$(systemctl is-active ceconn.service 2>&1)"
if [ -d %PLUGIN% ]; then echo PLUGIN_DIR=present; else echo PLUGIN_DIR=absent; fi
P=$(cat %REMOTE%/daemon.pid 2>/dev/null)
echo "DAEMON_PID=$P"
if [ -n "$P" ] && [ -d "/proc/$P" ]; then
  echo "DAEMON_COMM=$(cat /proc/$P/comm 2>/dev/null)"
  if grep -a -q '%REMOTE%/libnvomx.so' "/proc/$P/maps" 2>/dev/null; then echo SHIM_MAPPED=1; else echo SHIM_MAPPED=0; fi
  tr '\0' ' ' < "/proc/$P/cmdline" 2>/dev/null; echo
else
  echo DAEMON_COMM=not-running
fi
echo HELPERS:
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  [ "$c" = h264sb ] && echo "  PID=${d#/proc/} PPID=$(awk '/^PPid:/{print $2}' "$d/status" 2>/dev/null)"
done
echo IPHONE_USB:
for d in /sys/bus/usb/devices/*; do
  [ -r "$d/idVendor" ] || continue
  [ "$(cat "$d/idVendor" 2>/dev/null)" = 05ac ] && echo "  $(basename "$d") cfg=$(cat "$d/bConfigurationValue" 2>/dev/null)"
done
echo IP6TABLES_USB0:
ip6tables -S INPUT 2>&1 | grep usb0 || true
ip6tables -S OUTPUT 2>&1 | grep usb0 || true
echo LOG_MILESTONES:
grep -a -E 'swomx: (GetHandle|helper started|frames )|mfi: hardware|video: backend=1|ready mode=|NCM ready|CarPlayStartSession|rhmi:' %REMOTE%/daemon.log 2>/dev/null | tail -25 || true
"""

STOP = r"""
P=$(cat %REMOTE%/daemon.pid 2>/dev/null)
if [ -n "$P" ] && [ -d "/proc/$P" ]; then
  C=$(tr '\0' ' ' < "/proc/$P/cmdline" 2>/dev/null)
  case "$C" in
    *entrynav_carplayd*) kill "$P" 2>/dev/null; echo "STOP_SENT=$P";;
    *) echo "PID_NOT_DAEMON=$P";;
  esac
  i=0
  while [ $i -lt 12 ] && [ -d "/proc/$P" ]; do sleep 1; i=$((i+1)); done
  if [ -d "/proc/$P" ]; then kill -9 "$P" 2>/dev/null; echo "KILLED=$P"; fi
else
  echo "NO_DAEMON_PID"
fi
for d in /proc/[0-9]*; do
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null) || continue
  case "$c" in
    %REMOTE%/h264sb*) kill "${d#/proc/}" 2>/dev/null && echo "HELPER_STOP=${d#/proc/}";;
  esac
done
rm -f %REMOTE%/daemon.pid %REMOTE%/exit-request
echo STOP_DONE
"""

INSTALL_PLUGIN_RESTART = r"""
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
sleep 2
for d in /proc/[0-9]*; do
  c=$(cat "$d/comm" 2>/dev/null) || continue
  if [ "$c" = HmiMain3D ]; then
    echo "HMI_PID=${d#/proc/}"
    grep -a '%REMOTE%/libEntryNavCarPlay.so' "$d/maps" 2>/dev/null | head -1 || true
  fi
done
"""

CLEANUP_PLUGIN = r"""
if [ -d %PLUGIN% ]; then
  if [ -f %REMOTE%/plugin_installed ] || grep -q '%REMOTE%/libEntryNavCarPlay.so' %PLUGIN%/EntryNavCarPlay.manifest 2>/dev/null; then
    D=/tmp/EntryNavCarPlay.disabled.$(date +%s)
    if [ -e "$D" ]; then echo "DEST_EXISTS=$D"; exit 3; fi
    mv %PLUGIN% "$D" && echo "PLUGIN_MOVED=$D" && rm -f %REMOTE%/plugin_installed
  else
    echo PLUGIN_DIR_NOT_OURS
    exit 2
  fi
else
  echo NO_PLUGIN_DIR
fi
"""

CLEANUP_FIREWALL = r"""
if [ -f %REMOTE%/fw_input_added ]; then
  ip6tables -D INPUT -i usb0 -j ACCEPT 2>/dev/null && { rm -f %REMOTE%/fw_input_added; echo FW_INPUT_REMOVED; } || echo FW_INPUT_REMOVE_FAILED
else
  echo FW_INPUT_NOT_ADDED_BY_US
fi
if [ -f %REMOTE%/fw_output_added ]; then
  ip6tables -D OUTPUT -o usb0 -j ACCEPT 2>/dev/null && { rm -f %REMOTE%/fw_output_added; echo FW_OUTPUT_REMOVED; } || echo FW_OUTPUT_REMOVE_FAILED
else
  echo FW_OUTPUT_NOT_ADDED_BY_US
fi
"""


def remote_script(template: str, remote_dir: str, plugin_dir: str = PLUGIN_DIR,
                  sock: str = REMOTE_SOCK, daemon: str = REMOTE_DAEMON,
                  maxfps: int = 30) -> str:
    return (template.replace("%REMOTE%", remote_dir)
            .replace("%PLUGIN%", plugin_dir)
            .replace("%SOCK%", sock)
            .replace("%DAEMON%", daemon)
            .replace("%MAXFPS%", str(maxfps)))


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def confirm(args: argparse.Namespace, what: str) -> None:
    if args.yes:
        return
    if not sys.stdin.isatty():
        raise InstallerError("refusing to continue without --yes in a non-interactive shell")
    say(what)
    answer = input("Continue? [y/N] ").strip().lower()
    if answer not in ("y", "yes"):
        raise InstallerError("cancelled")


def make_ssh(args: argparse.Namespace) -> Ssh:
    password = args.password
    if password is None:
        password = os.environ.get("ENTRYNAV_ROOT_PASSWORD") or None
    if password is None and args.password_stdin:
        password = sys.stdin.readline().rstrip("\r\n")
    if password == "":
        password = None
    return Ssh(args.host, args.port, args.user, password,
               Path(args.data_dir).expanduser().resolve(),
               Path(args.host_key_file).expanduser().resolve() if args.host_key_file else None)


def action_check(args: argparse.Namespace, state: dict[str, object]) -> int:
    files = state["files"]
    say("bundle + decoder validated; patched daemon is %s" % EXPECTED["daemon_maxfps"])
    for name in ("entrynav_carplayd_entrynav.alloc4m", "libEntryNavCarPlay.so",
                 "libnvomx.so", "h264sb", "EntryNavCarPlay.manifest", "CarPlay.xml"):
        say("  %-38s %s" % (name, sha256_bytes(files[name])))
    manifest = files["EntryNavCarPlay.manifest"].decode("utf-8")
    match = re.search(r"<file>([^<]+)</file>", manifest)
    say("  manifest plugin path: %s" % (match.group(1) if match else "?"))
    say("local check only; no SSH connection was made.")
    return 0


def action_stage(args: argparse.Namespace, state: dict[str, object]) -> None:
    ssh = make_ssh(args)
    files = state["files"]
    remote = args.remote_dir
    uid = ssh.must("id -u", "SSH login", timeout=20).out.strip()
    if uid != "0":
        raise InstallerError("SSH login is not root (uid %s); this tool needs root" % uid)
    ssh.must("mkdir -p %s %s/state" % (shlex.quote(remote), shlex.quote(remote)),
             "create remote stage directory", timeout=20)
    modes = {
        "entrynav_carplayd_entrynav.alloc4m": 0o755,
        "libEntryNavCarPlay.so": 0o755,
        "libnvomx.so": 0o755,
        "h264sb": 0o755,
        "EntryNavCarPlay.manifest": 0o644,
        "CarPlay.xml": 0o644,
    }
    for name, mode in modes.items():
        data = files[name]
        ssh.upload("%s/%s" % (remote, name), data, mode)
        kind, remote_digest = ssh.remote_hash("%s/%s" % (remote, name))
        local_digest = sha256_bytes(data) if kind == "sha256" else hashlib.md5(data).hexdigest()
        if remote_digest != local_digest:
            raise InstallerError("checksum mismatch after upload for %s" % name)
        say("stage: %-38s %s" % (name, local_digest[:16] + "..."))
    say("stage: complete under %s" % remote)


def action_start(args: argparse.Namespace, state: dict[str, object]) -> None:
    ssh = make_ssh(args)
    remote = args.remote_dir
    pre = remote_script(PRECHECK, remote)
    result = ssh.must("sh -s", "precheck", input_bytes=pre.encode("utf-8"), timeout=30)
    if "DAEMON_PROC=" in result.out:
        raise InstallerError("a CarPlay daemon is already running:\n" + result.out.strip())
    if "PLUGIN_DIR=present" in result.out:
        raise InstallerError("HMI plugin directory already exists; run cleanup first")
    if ssh.run("test -f %s/entrynav_carplayd_entrynav.alloc4m" % shlex.quote(remote)).returncode != 0:
        raise InstallerError("stage files are missing; run stage first")
    fw = ssh.must("sh -s", "firewall setup",
                  input_bytes=remote_script(FIREWALL, remote).encode("utf-8"), timeout=30)
    say(fw.out.strip())
    if "FAILED" in fw.out or "failed" in fw.out:
        raise InstallerError("could not add the temporary IPv6 usb0 firewall rules")
    result = ssh.must("sh -s", "daemon start",
                      input_bytes=remote_script(START, remote, maxfps=args.maxfps).encode("utf-8"),
                      timeout=60)
    say(result.out.strip())
    if "DAEMON_ALIVE=1" not in result.out or "READY=1" not in result.out:
        raise InstallerError("daemon did not become ready; inspect %s/daemon.log" % remote)
    if "SHIM_MAPPED=1" not in result.out:
        raise InstallerError("the shim libnvomx.so is not mapped in the daemon; "
                             "check LD_LIBRARY_PATH and daemon.log")
    say("start: daemon ready with the software-decoder shim")


def action_wait_session(args: argparse.Namespace, state: Optional[dict[str, object]]) -> None:
    ssh = make_ssh(args)
    deadline = time.monotonic() + args.session_timeout
    say("Connect and unlock the iPhone (wired CarPlay). Waiting for CarPlayStartSession ...")
    while True:
        result = ssh.run("grep -a -c 'CarPlayStartSession' %s/daemon.log 2>/dev/null || true"
                         % shlex.quote(args.remote_dir), timeout=20)
        text = result.out.strip().splitlines()
        count = text[-1].strip() if text else "0"
        if count.isdigit() and int(count) > 0:
            say("wait-session: CarPlayStartSession seen (%s)" % count)
            return
        if time.monotonic() >= deadline:
            raise InstallerError(
                "no CarPlayStartSession after %d s; check iPhone, USB and %s/daemon.log"
                % (args.session_timeout, args.remote_dir))
        time.sleep(3)


def action_install_plugin(args: argparse.Namespace, state: dict[str, object]) -> None:
    ssh = make_ssh(args)
    files = state["files"]
    remote = args.remote_dir
    result = ssh.must("sh -s", "precheck",
                      input_bytes=remote_script(PRECHECK, remote).encode("utf-8"), timeout=30)
    if "DAEMON_PROC=" not in result.out:
        raise InstallerError("daemon is not running; run start first")
    if "PLUGIN_DIR=present" in result.out:
        raise InstallerError("HMI plugin directory already exists; refusing to overwrite it")
    if not args.force:
        session = ssh.run("grep -a -c 'CarPlayStartSession' %s/daemon.log 2>/dev/null || true"
                          % shlex.quote(remote), timeout=20)
        count = session.out.strip().splitlines()[-1:] or ["0"]
        if not (count[0].isdigit() and int(count[0]) > 0):
            raise InstallerError("CarPlayStartSession is not in daemon.log yet; "
                                 "wait for pairing or pass --force")
    ssh.must("mkdir -p %s" % shlex.quote(PLUGIN_DIR), "create plugin directory", timeout=20)
    ssh.upload("%s/EntryNavCarPlay.manifest" % PLUGIN_DIR,
               files["EntryNavCarPlay.manifest"], 0o644)
    ssh.upload("%s/CarPlay.xml" % PLUGIN_DIR, files["CarPlay.xml"], 0o644)
    ssh.must("printf '1\\n' > %s/plugin_installed" % shlex.quote(remote),
             "mark installed plugin", timeout=20)
    verify = ssh.must("ls -l %s && grep -n 'libEntryNavCarPlay.so' %s/EntryNavCarPlay.manifest"
                      % (shlex.quote(PLUGIN_DIR), shlex.quote(PLUGIN_DIR)),
                      "verify plugin files", timeout=20)
    say(verify.out.strip())
    restart = ssh.must("sh -s", "HMI restart",
                       input_bytes=remote_script(INSTALL_PLUGIN_RESTART, remote).encode("utf-8"),
                       timeout=90)
    say(restart.out.strip())
    if "HMI_STATE=active" not in restart.out:
        raise InstallerError("HMI did not return to active after restart")
    if "%s/libEntryNavCarPlay.so" % remote not in restart.out:
        raise InstallerError("HMI did not map the CarPlay plugin; check HMI.service logs")
    say("install-plugin: HMI restarted and the plugin is mapped. Open CarPlay in iDrive.")


def action_status(args: argparse.Namespace, state: Optional[dict[str, object]]) -> None:
    ssh = make_ssh(args)
    result = ssh.must("sh -s", "status",
                      input_bytes=remote_script(STATUS, args.remote_dir).encode("utf-8"),
                      timeout=45)
    say(result.out.strip())


def action_stop(args: argparse.Namespace, state: Optional[dict[str, object]]) -> None:
    ssh = make_ssh(args)
    result = ssh.must("sh -s", "stop daemon",
                      input_bytes=remote_script(STOP, args.remote_dir).encode("utf-8"),
                      timeout=40)
    say(result.out.strip())


def action_cleanup(args: argparse.Namespace, state: Optional[dict[str, object]]) -> None:
    ssh = make_ssh(args)
    remote = args.remote_dir
    action_stop(args, state)
    result = ssh.run("sh -s", remote_script(CLEANUP_PLUGIN, remote).encode("utf-8"), timeout=30)
    say(result.out.strip() or result.err.strip())
    if result.returncode not in (0,):
        if result.returncode == 2:
            raise InstallerError("plugin directory is not ours; refusing to remove it")
        raise InstallerError("cleanup of plugin directory failed")
    if "PLUGIN_MOVED=" in result.out:
        restart = ssh.must(
            "systemctl restart HMI.service; echo HMI_RESTART_RC=$?; "
            "i=0; while [ $i -lt 40 ]; do st=$(systemctl is-active HMI.service 2>&1); "
            "[ \"$st\" = active ] && break; sleep 1; i=$((i+1)); done; "
            "echo HMI_STATE=$(systemctl is-active HMI.service 2>&1)",
            "HMI restart after plugin removal", timeout=80)
        say(restart.out.strip())
        if "HMI_STATE=active" not in restart.out:
            raise InstallerError("HMI did not return to active after plugin removal")
    fw = ssh.must("sh -s", "firewall cleanup",
                  input_bytes=remote_script(CLEANUP_FIREWALL, remote).encode("utf-8"),
                  timeout=30)
    say(fw.out.strip())
    if "REMOVE_FAILED" in fw.out:
        raise InstallerError("could not remove one of the firewall rules; remove it manually")
    if args.purge:
        ssh.run("rm -rf %s %s" % (shlex.quote(remote), shlex.quote(REMOTE_SOCK)), timeout=30)
        say("cleanup: removed %s and %s" % (remote, REMOTE_SOCK))
    else:
        say("cleanup: staged files and logs remain under %s (volatile)" % remote)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="SSH installer/stager for the EntryNav1 130.026.001 CarPlay "
                    "software-decoder route.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=[
        "check", "stage", "start", "wait-session", "install-plugin", "status",
        "stop", "cleanup", "all"])
    parser.add_argument("--host", help="head-unit IP/hostname for SSH")
    parser.add_argument("--port", type=int, default=22, help="SSH port (default 22)")
    parser.add_argument("--user", default="root", help="SSH user (default root)")
    parser.add_argument("--password", help="root password (prefer ENTRYNAV_ROOT_PASSWORD "
                                           "or --password-stdin; may appear in shell history)")
    parser.add_argument("--password-stdin", action="store_true",
                        help="read the root password from the first stdin line")
    parser.add_argument("--host-key-file", help="optional OpenSSH public key of the head unit "
                                                "to pin its host key")
    parser.add_argument("--data-dir", default=str(Path.home() / ".entrynav-carplay-ssh"),
                        help="local state (known_hosts, askpass, temp patches)")
    parser.add_argument("--bundle",
                        help="directory with the 130.026.001 native CarPlay bundle files "
                             "(required for check/stage/start/install-plugin/all)")
    parser.add_argument("--decoder-dir", default=str(REPO / "decoder" / "build"),
                        help="directory containing libnvomx.so and h264sb")
    parser.add_argument("--libnvomx", help="explicit libnvomx.so path")
    parser.add_argument("--h264sb", help="explicit h264sb path")
    parser.add_argument("--allow-unverified-decoder", action="store_true",
                        help="allow decoder binaries whose hashes differ from the tested builds")
    parser.add_argument("--remote-dir", default=DEFAULT_REMOTE,
                        help="staging directory on the head unit (default /tmp/carplay130-sw)")
    parser.add_argument("--session-timeout", type=int, default=300,
                        help="seconds to wait for CarPlayStartSession (default 300)")
    parser.add_argument("--maxfps", type=int, default=30,
                        help="AirPlay maxFPS advertised to the phone, 15..60 (default 30)")
    parser.add_argument("--force", action="store_true",
                        help="install the plugin even if CarPlayStartSession is not in the log")
    parser.add_argument("--purge", action="store_true",
                        help="cleanup: also remove the remote staging directory")
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.action not in ("check",):
        if not args.host:
            parser.error("--host is required for %s" % args.action)
    if not re.fullmatch(r"/tmp/[A-Za-z0-9_./-]+", args.remote_dir):
        parser.error("--remote-dir must be an absolute path under /tmp")
    if args.password is None and args.password_stdin:
        args.password = sys.stdin.readline().rstrip("\r\n")
    if not 15 <= args.maxfps <= 60:
        parser.error("--maxfps must be between 15 and 60")
    need_local = args.action in ("check", "stage", "start", "install-plugin", "all")
    if need_local and not args.bundle:
        parser.error("--bundle is required for %s" % args.action)
    try:
        state = gather(args) if need_local else None
        if args.action == "check":
            return action_check(args, state)
        if args.action in ("stage", "start", "install-plugin", "all"):
            confirm(args, "This will use root SSH to %s and change temporary files, "
                          "firewall rules and/or the HMI plugin directory on the head unit."
                          % args.host)
        if args.action == "stage":
            action_stage(args, state)
        elif args.action == "start":
            action_start(args, state)
        elif args.action == "wait-session":
            action_wait_session(args, None)
        elif args.action == "install-plugin":
            action_install_plugin(args, state)
        elif args.action == "status":
            action_status(args, None)
        elif args.action == "stop":
            action_stop(args, None)
        elif args.action == "cleanup":
            action_cleanup(args, None)
        elif args.action == "all":
            action_stage(args, state)
            action_start(args, state)
            action_wait_session(args, None)
            action_install_plugin(args, state)
            say("")
            say("Done. The daemon is running with the software-decoder shim; "
                "open CarPlay in iDrive.")
            say("The newest decoder generation is offline-tested only; its live "
                "F31 head-unit test is still pending.")
            say("Known issues: no working audio/volume, helper auto-restart missing, "
                "vMOST auto reboot risk. Earlier live runs showed H.264 artifacts, "
                "high latency and session resets (often with the Blitzer app).")
            say("Run 'cleanup' when finished. Staged files live in %s." % args.remote_dir)
        return 0
    except InstallerError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    raise SystemExit(main())
