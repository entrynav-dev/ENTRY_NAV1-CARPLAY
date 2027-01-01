#!/usr/bin/env python3
"""Run the CarPlay test-route probes on an EntryNav1 (130.026.001) over SSH.

This is the pre-install test route: it uploads only en1_carplay and the
upstream test clip to /tmp/entry-carplay, then runs the read-only/mostly
read-only gates.  It does not install the service, does not write to /var
and does not enable anything at boot.

Gates (default: scan,i2c,acp,display):
  scan    --scan, list the Apple USB device/interfaces
  i2c     --i2c-probe, probe the Apple authentication chip
  acp     --stop-after acp, read chip version and certificate
  display --no-audio --show prova-schermo.h264, test the GStreamer/OMX/X
          display path WITHOUT an iPhone (visual check)
  video   --no-audio --display --stop-after video, first real iPhone video
          (needs the iPhone in the armrest USB port; optional)

The display gate is visual: the script asks whether the clip appeared.
Use --non-interactive to skip the question (record the screen yourself).

The HU must be in the final SSH state (stock debug manager + switch 04 86)
or at least have root SSH.  Stop any running entry-carplay.service before
manual probes; this script warns and refuses unless --allow-service is set.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from entrynav_remote import (
    REPO, data_dir_default, download, make_env, make_ssh, root_password, run, upload,
    wait_for_ssh,
)

DEFAULT_PAYLOAD = REPO / "installer" / "payload" / "en1_carplay"
DEFAULT_CLIP = REPO / "references" / "upstream-entry-carplay" / "assets" / "prova-schermo.h264"
PAYLOAD_SHA256 = "1a48c6c0df9a7a993648ae59ec374eaf3bab5de21330095e3a717eef833da953"

DISPLAY_FAILURE_MARKERS = (
    "pipeline doesn't want to preroll",
    "does not take pictures any more",
    "Output caps are unfixed",
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def display_pipeline_error(stderr: str) -> str | None:
    """Return the first GStreamer error that proves the display child failed.

    en1_carplay exits 0 even when gst-launch fails: the CarPlay session keeps
    running, but no picture is shown.  A probe that only checks the payload's
    exit code reports "all passed" for an empty screen.
    """
    for line in stderr.splitlines():
        if any(marker in line for marker in DISPLAY_FAILURE_MARKERS):
            return line.strip()
    return None


def probe(ssh, password: str, command: str, timeout: float, label: str,
          interactive: bool = False) -> tuple[int, str, str]:
    print("\n=== %s ===\n%s" % (label, command), flush=True)
    code, out, err = run(ssh, command, password, timeout)
    if out.strip():
        print(out.strip())
    if err.strip():
        print(err.strip(), file=sys.stderr)
    print("exit=%d" % code, flush=True)
    if label == "display":
        pipeline_error = display_pipeline_error(err)
        if pipeline_error:
            print("display pipeline error: %s" % pipeline_error)
            return code if code else 3, out, err
    if label == "display" and interactive:
        answer = input("Did the test clip appear on the head-unit screen? [y/N] ").strip().lower()
        if answer != "y":
            print("visual display gate not confirmed")
            return code if code else 3, out, err
    return code, out, err


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gateway", help="ENET/HSFZ gateway IPv4 (needed unless --hu-ip)")
    parser.add_argument("--local-ip", help="laptop ENET IPv4")
    parser.add_argument("--hu-ip", help="current HU IP; skip the boot/SSH wait")
    parser.add_argument("--password", help="root password (default: project credential / env)")
    parser.add_argument("--data-dir", type=Path, default=data_dir_default())
    parser.add_argument("--payload", type=Path, default=DEFAULT_PAYLOAD)
    parser.add_argument("--clip", type=Path, default=DEFAULT_CLIP)
    parser.add_argument("--gates", default="scan,i2c,acp,display",
                        help="comma-separated: scan,i2c,acp,display,video")
    parser.add_argument("--acp-bus", default="0", help="Apple chip I2C bus (default 0)")
    parser.add_argument("--acp-addr", default="0x10", help="Apple chip I2C address (default 0x10, try 0x11)")
    parser.add_argument("--timeout", type=float, default=300.0, help="SSH wait timeout")
    parser.add_argument("--continue-on-error", action="store_true")
    parser.add_argument("--allow-service", action="store_true",
                        help="run even if entry-carplay.service is active")
    parser.add_argument("--non-interactive", action="store_true")
    parser.add_argument("--evidence", type=Path, help="write a JSON evidence file here")
    args = parser.parse_args(argv)

    gates = [g.strip() for g in args.gates.split(",") if g.strip()]
    allowed = {"scan", "i2c", "acp", "display", "video"}
    bad = [g for g in gates if g not in allowed]
    if bad:
        raise SystemExit("unknown gates: %s" % ", ".join(bad))
    if not args.payload.is_file():
        raise SystemExit("payload not found: %s" % args.payload)
    if sha256_file(args.payload) != PAYLOAD_SHA256:
        raise SystemExit("payload SHA-256 differs from the release build: %s" % sha256_file(args.payload))
    if "display" in gates and not args.clip.is_file():
        raise SystemExit("test clip not found: %s" % args.clip)
    password = args.password or root_password()
    payload, env = make_env(args.data_dir)

    if args.hu_ip:
        ip = args.hu_ip
    else:
        if not args.gateway:
            raise SystemExit("--gateway is required unless --hu-ip is given")
        ip = wait_for_ssh(args.gateway, args.local_ip, args.timeout, log=print)
    print("HU:", ip)
    ssh = make_ssh(ip, payload, env, args.data_dir)

    code, out, err = run(ssh, "id -u", password, 15)
    if code != 0 or out.strip() != "0":
        raise SystemExit("root SSH check failed: rc=%d out=%r err=%r" % (code, out[:100], err[:200]))
    code, out, err = run(ssh, "systemctl is-active entry-carplay.service 2>/dev/null || true", password, 15)
    if out.strip() == "active" and not args.allow_service:
        raise SystemExit("entry-carplay.service is active; stop it before manual probes "
                         "(systemctl stop entry-carplay.service)")
    code, out, err = run(ssh, "mkdir -p /tmp/entry-carplay", password, 15)
    if code != 0:
        raise SystemExit("cannot create /tmp/entry-carplay: %s" % err[:200])
    upload(ssh, "/tmp/entry-carplay/en1_carplay", args.payload.read_bytes(), password, mode=0o755)
    if "display" in gates:
        upload(ssh, "/tmp/entry-carplay/prova-schermo.h264", args.clip.read_bytes(), password, mode=0o644)
    got = download(ssh, "/tmp/entry-carplay/en1_carplay", password)
    if hashlib.sha256(got).hexdigest() != PAYLOAD_SHA256:
        raise SystemExit("payload upload verification failed")
    if "display" in gates:
        got_clip = download(ssh, "/tmp/entry-carplay/prova-schermo.h264", password)
        if got_clip != args.clip.read_bytes():
            raise SystemExit("test clip upload verification failed")
    print("payload uploaded and verified; gates: %s" % ", ".join(gates))

    results = []
    for gate in gates:
        if gate == "scan":
            cmd = "/tmp/entry-carplay/en1_carplay --scan"
            timeout = 40.0
        elif gate == "i2c":
            cmd = ("/tmp/entry-carplay/en1_carplay --acp-bus %s --acp-addr %s --i2c-probe"
                   % (args.acp_bus, args.acp_addr))
            timeout = 40.0
        elif gate == "acp":
            cmd = ("/tmp/entry-carplay/en1_carplay --acp-bus %s --acp-addr %s "
                   "--stop-after acp --seconds 5" % (args.acp_bus, args.acp_addr))
            timeout = 60.0
        elif gate == "display":
            cmd = "/tmp/entry-carplay/en1_carplay --no-audio --show /tmp/entry-carplay/prova-schermo.h264 --seconds 10"
            timeout = 60.0
        else:  # video
            cmd = "/tmp/entry-carplay/en1_carplay --no-audio --display --stop-after video --seconds 20"
            timeout = 90.0
        code, out, err = probe(ssh, password, cmd, timeout, gate,
                               interactive=not args.non_interactive)
        results.append({
            "gate": gate,
            "command": cmd,
            "exit": code,
            "stdout": out[-8000:],
            "stderr": err[-4000:],
        })
        if code != 0 and not args.continue_on_error:
            print("gate %s failed; stopping" % gate)
            break

    if args.evidence:
        data = {
            "time": datetime.now(timezone.utc).isoformat(),
            "hu_ip": ip,
            "gates": results,
        }
        args.evidence.parent.mkdir(parents=True, exist_ok=True)
        args.evidence.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print("evidence:", args.evidence)
    failed = [r["gate"] for r in results if r["exit"] != 0]
    print("\nprobe summary: %s" % ("all passed" if not failed else "failed: " + ", ".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        print("error:", type(exc).__name__, exc, file=sys.stderr)
        raise SystemExit(1)
