#!/usr/bin/env python3
"""Run the project's DLT boot-race against the 26 car over the ENET eth0 path."""
import os, sys, time, json
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
sys.path.insert(0, str(REPO / "installer"))
import core  # noqa: E402

HOST = os.environ.get("CAR26_HOST", "203.0.113.10")
DATA = WS / "re" / "car26-dlt-work"
DATA.mkdir(exist_ok=True)

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main() -> int:
    payload = core.Payload(REPO / "installer" / "payload")
    env = core.detect_environment(payload, DATA)
    log(f"payload_ok={env.get('payload_ok')} version={env.get('payload_version')} host={HOST}")
    try:
        cands = core.obdmod.discovery_candidates(core.scan_interfaces(env))
        log("OBD candidates: " + ", ".join(f"{c.get('name')}={c.get('local')}" for c in cands))
    except Exception as exc:
        log(f"OBD candidate scan: {type(exc).__name__}: {exc}")
    acc = core.AccessManager(env, DATA, payload, host=HOST, port=22, log=log)
    acc.dlt_open = True
    acc.ssh_open = False
    try:
        ok = acc._dlt_bootstrap(reset=True, one_port=False)
    except Exception as exc:
        log(f"DLT_BOOTSTRAP_ERROR: {type(exc).__name__}: {exc}")
        try:
            log("STATE: " + json.dumps({k: getattr(acc, k, None) for k in ("message", "_last_error", "ssh_open", "dlt_open", "method", "_key_ok", "_password_ok")}, default=str))
        except Exception:
            pass
        return 1
    log(f"DLT_BOOTSTRAP_RESULT ok={ok} ssh_open={acc.ssh_open} key_ok={acc._key_ok} method={acc.method} message={acc.message}")
    return 0 if ok else 2

if __name__ == "__main__":
    raise SystemExit(main())
