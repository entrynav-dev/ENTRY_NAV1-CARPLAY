#!/usr/bin/env python3
"""One controlled HUTR/TRACE=01 write for the 26 car with backup/readback/restore."""
import json, os, sys, time
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
KEYS = WS / "re" / "keys-extract" / "EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe_extracted" / "coding_keys.json"
sys.path.insert(0, str(REPO / "installer"))
os.environ["F31_CODING_KEYS"] = str(KEYS)
import coding  # noqa: E402

GATEWAY = os.environ.get("ENET_GATEWAY", "203.0.113.108")
LOCAL = os.environ.get("ENET_LOCAL", "203.0.113.93")
BACKUP_DIR = WS / "re" / "car26-coding-backup-20261228"

def progress(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main() -> int:
    try:
        state = coding.code_hutr(
            GATEWAY, LOCAL, BACKUP_DIR, timeout=10.0, progress=progress,
            verify_readback=True,
        )
    except coding.CodingError as exc:
        print("CODING_ERROR:", exc, flush=True)
        st = getattr(exc, "state", None)
        if isinstance(st, dict):
            safe = {k: st.get(k) for k in ("status", "message", "hutr", "restored", "backup", "verification", "fallback", "error")}
            print("STATE:", json.dumps(safe, indent=2), flush=True)
        return 1
    safe = {k: state.get(k) for k in ("status", "message", "hutr", "restored", "backup", "verification", "fallback")}
    print("RESULT:", json.dumps(safe, indent=2), flush=True)
    return 0 if state.get("status") in ("done", "already_hybrid") else 2

if __name__ == "__main__":
    raise SystemExit(main())
