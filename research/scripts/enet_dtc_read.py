#!/usr/bin/env python3
"""Read-only HSFZ/UDS DTC reader over BMW ENET.

Sends ONLY UDS 0x19 0x02 0xFF (reportDTCByStatusMask) - no clear, no write.
HSFZ framing derived from OpenNBT hsfz_probe.py (MIT, JoeeDeveloper/OpenNBT).

Usage:
  python3 enet_dtc_read.py --gateway 203.0.113.108 --local 203.0.113.244 --ecu 63 10 12 --out ../.local/captures/dtc.json
"""
import argparse, json, socket, struct, time

TESTER = 0xF4

def _recvn(s, n, end):
    b = b""
    while len(b) < n:
        s.settimeout(max(0.05, end - time.time()))
        x = s.recv(n - len(b))
        if not x:
            raise ConnectionError("closed")
        b += x
    return b

def request(gateway, local, ecu, uds, timeout=3.0):
    with socket.create_connection((gateway, 6801), timeout=2, source_address=(local, 0) if local else None) as s:
        s.sendall(struct.pack(">IHBB", len(uds) + 2, 0x0001, TESTER, ecu) + uds)
        end = time.time() + timeout
        while time.time() < end:
            ln, ctrl = struct.unpack(">IH", _recvn(s, 6, end))
            if ln > 8192:
                raise ValueError("oversized frame")
            payload = _recvn(s, ln, end)
            if ctrl == 0x0012:  # alive check
                s.sendall(struct.pack(">IHBB", 2, 0x0013, 0, TESTER))
                continue
            if ctrl == 0x0001 and len(payload) >= 3 and payload[0] == ecu and payload[1] == TESTER:
                return payload[2:]
    raise TimeoutError("no reply")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", required=True)
    ap.add_argument("--local")
    ap.add_argument("--ecu", nargs="+", default=["63"], help="hex ECU addresses (63=HU, 10=gateway, 12=DME, 60=kombi)")
    ap.add_argument("--out")
    a = ap.parse_args()
    out = {"time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "gateway": a.gateway, "local": a.local, "ecus": {}}
    for e in a.ecu:
        ecu = int(e, 16)
        row = {"ecu": "%02X" % ecu}
        try:
            r = request(a.gateway, a.local, ecu, bytes.fromhex("1902FF"))
            row["reply"] = " ".join("%02X" % b for b in r)
            if len(r) >= 3 and r[0] == 0x59 and r[1] == 0x02:
                rest = r[3:]
                entries = [{"dtc": rest[i:i+3].hex().upper(), "status": "0x%02X" % rest[i+3]} for i in range(0, len(rest) - 3, 4)]
                row["statusAvailabilityMask"] = "0x%02X" % r[2]
                row["count"] = len(entries)
                hist = {}
                for x in entries: hist[x["status"]] = hist.get(x["status"], 0) + 1
                row["statusHistogram"] = hist
                row["entries"] = entries
            elif len(r) >= 3 and r[0] == 0x7F:
                row["nrc"] = "0x%02X" % r[2]
        except Exception as ex:
            row["error"] = "%s: %s" % (type(ex).__name__, ex)
        out["ecus"]["%02X" % ecu] = row
        print(json.dumps(row)[:400] + ("..." if len(json.dumps(row)) > 400 else ""))
        time.sleep(0.3)
    if a.out:
        with open(a.out, "w") as f:
            json.dump(out, f, indent=1)
        print("saved", a.out)

if __name__ == "__main__":
    main()
