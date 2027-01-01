#!/usr/bin/env python3
"""Second controlled DLT boot-race with longer leak timeout (hardware timing)."""
import os, sys, time, json
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
sys.path.insert(0, str(REPO / "installer"))
import core

HOST = os.environ.get("CAR26_HOST", "203.0.113.10")
DATA = WS / "re" / "car26-dlt-work"
DATA.mkdir(exist_ok=True)

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main() -> int:
    import dlt as dltmod
    orig_leak = dltmod.DltSession.leak
    orig_warmup = dltmod.DltSession.race_warmup
    def leak_long(self, timeout=8.0):
        log("DLT: leak with timeout=8.0s per candidate (patched)")
        return orig_leak(self, timeout=8.0)
    def warmup_long(self, timeout=10.0, retry_interval=0.35, settle=0.8):
        log("DLT: warmup timeout=10.0s settle=0.8s (patched)")
        return orig_warmup(self, timeout=10.0, retry_interval=retry_interval, settle=0.8)
    dltmod.DltSession.leak = leak_long
    dltmod.DltSession.race_warmup = warmup_long
    payload = core.Payload(REPO / "installer" / "payload")
    env = core.detect_environment(payload, DATA)
    log(f"payload_ok={env.get('payload_ok')} version={env.get('payload_version')} host={HOST}")
    acc = core.AccessManager(env, DATA, payload, host=HOST, port=22, log=log)
    acc.dlt_open = True
    acc.ssh_open = False
    try:
        ok = acc._dlt_bootstrap(reset=True, one_port=False)
    except Exception as exc:
        log(f"DLT_RETRY_ERROR: {type(exc).__name__}: {exc}")
        log("STATE: " + json.dumps({k: getattr(acc, k, None) for k in ("message", "_last_error", "ssh_open", "dlt_open", "method", "_key_ok", "_password_ok")}, default=str))
        return 1
    log(f"DLT_RETRY_RESULT ok={ok} ssh_open={acc.ssh_open} key_ok={acc._key_ok} method={acc.method} message={acc.message}")
    return 0 if ok else 2

if __name__ == "__main__":
    raise SystemExit(main())
