#!/usr/bin/env python3
"""Read-only TRACE/HUTR and NCD signature check for the 26 car over ENET."""
import os, sys, time
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
REPO = WS / "re" / "carplay-origin"
KEYS = WS / "re" / "keys-extract" / "EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe_extracted" / "coding_keys.json"
sys.path.insert(0, str(REPO / "installer"))
os.environ["F31_CODING_KEYS"] = str(KEYS)
import coding  # noqa: E402

GATEWAY = os.environ.get("ENET_GATEWAY", "203.0.113.108")
LOCAL = os.environ.get("ENET_LOCAL", "203.0.113.93")
LABELS = {0: "nicht_aktiv", 1: "ext_tracing", 2: "int_tracing"}

def main() -> int:
    l3_key, ncd_key = coding._load_keys_checked()
    client = coding._GatewayClient(GATEWAY, LOCAL, timeout=10.0)
    client.connect()
    try:
        print(f"connected gateway={GATEWAY} via {LOCAL}")
        client.start_session(0x03)
        coding._enter_coding_session(client, None)
        print("session 0x41 ready")
        seed = client.request_seed(0x01, coding.TESTER_ID)
        client.send_key(0x01, coding.sign_l3(seed, l3_key, coding.TESTER_ID))
        print("security access level 0x01 OK")
        groups, cps = coding._read_coding_state(client)
        content = b"".join(groups[d] for d in coding.CONTENT_DIDS)
        sig_ok = coding.verify_wire(groups[coding.SIG_DID], coding.ncd_digest(content), ncd_key)
        hutr = groups[coding.HUTR_DID][coding.HUTR_OFFSET]
        print(f"TRACE/HUTR 0x30040B = 0x{hutr:02X} ({LABELS.get(hutr, 'unknown')})")
        print(f"NCD signature valid = {sig_ok}")
        print(f"groups: " + ", ".join(f"{d:04X}:{len(groups[d])}" for d in coding.CONTENT_DIDS + (coding.SIG_DID,)) + f", 37FE:{len(cps)}")
        # Save read-only evidence privately (not printed) for a later backup/restore.
        out = WS / "re" / f"car26-read-{time.strftime('%Y%m%d-%H%M%S')}.json"
        import json
        data = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "gateway": GATEWAY, "local": LOCAL,
                "hutr": hutr, "trace": LABELS.get(hutr), "signature_valid": sig_ok,
                "groups": {f"{d:04X}": groups[d].hex() for d in coding.CONTENT_DIDS + (coding.SIG_DID,)},
                "cps": cps.hex()}
        out.write_text(json.dumps(data, indent=2))
        os.chmod(out, 0o600)
        print(f"saved private read snapshot: {out.name}")
    finally:
        client.close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
