#!/usr/bin/env python3
"""Flash the patched EntryNav1 EVFS SWFL (bootstrap for the debug switch).

This is the captured raw HSFZ/UDS sequence from the 130.026.001 reference
car (2026-12-29).  It does NOT use E-Sys.

  session 02 / 10 41 + L3 auth (BTLD 00001ABA)
  E-Sys PrepareVehicleForFlash preconditions if 10 02 is refused
  F15A fingerprint
  erase EVFS @ SWEDescTableStartAddress (0x07FFFE00)
  three SWFL segments: 8-byte header, LZMA stream, 396-byte SWE descriptor
  optional CheckMemory (expected mismatch: stock descriptor kept)
  reset 11 01

The patched image is tied to SWFL 00002465 130_026_001 and
debug_mode_manager-3.9.0.  Do not use it on another EVFS version.

The L3 private key is not stored in the repository.  Put
l3_00001ABA.py (L3_N/L3_D/L3_E/L3_MODLEN) in the key directory, by default
<repo>/l3keys, or pass --key-dir.  The key must come from your own PSdZData
or the local key material.  The offline selftest (--dry-run / --selftest)
checks the response against the captured signature before any traffic.

F15A defaults to "auto": the car's own 13-byte long fingerprint is read from
the F101 header.  A charger gate refuses to flash below --min-voltage 13.0 V.

Recovery: if the unit does not boot far enough to answer F101/BTLD, the stock
image can still be flashed with --assume-btld 00001ABA and the saved car
fingerprint passed explicitly via --f15a.

Examples:
  # read-only: verify the car is BTLD 00001ABA / 130.026.001 and load the key
  python3 scripts/entrynav1_flash_evfs_patch.py --gateway 203.0.113.108 \
      --local-ip 203.0.113.253 --identify-only

  # offline validation of the image and key
  python3 scripts/entrynav1_flash_evfs_patch.py --image swfl_00002465_patched.bin \
      --expect-sha256 a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5 --dry-run

  # the actual flash (about 21 minutes)
  python3 scripts/entrynav1_flash_evfs_patch.py --gateway ... --local-ip ... \
      --image swfl_00002465_patched.bin \
      --expect-sha256 a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5 \
      --yes-really-flash
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import sys
import time
import types

import entrynav1_debug_ssh as t

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_KEY_DIR = HERE.parent / "l3keys"
EVFS_ERASE_LBN = 0x07FFFE00
EVFS_HEADER_ADDR = 0x03500000
EVFS_STREAM_ADDR = 0x03500020
EVFS_DESC_ADDR = 0x07FFFE00
EVFS_STREAM_LEN = 0x01CD2BD6
EVFS_DESC_LEN = 0x18C
EXPECTED_IMAGE_SIZE = 30223722
DEFAULT_F15A = "26 12 29 8F 04 D2 01 00 00 10 00 00 00"
STOCK_IMAGE_SHA256 = "6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7"
KNOWN_IMAGES = {
    "a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5":
        "reference known-good patched SWFL (2026-12-29)",
    "2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2":
        "valid local rebuild: UBI 4ca5737b... with valid known-size LZMA1 stream",
    STOCK_IMAGE_SHA256:
        "stock EVFS SWFL 130.026.001 (recovery image)",
}
REJECTED_IMAGES = {
    "bd7346cf55199c829eac0d487eb853e7722c04823121092babde3506abb6b750":
        "corrupt LZMA stream: the builder wrote an EOPM and then rewrote the "
        "header to a known size; use 2e575f98... instead",
}
CAPTURED_SIGNATURE_SHA256 = "ae7fa79c8c5e2f6825ab3642011388999c4fc4b557d2bb21c99b63f9d9870766"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def key_path(key_dir: pathlib.Path, btld_hex: str) -> pathlib.Path:
    return key_dir / ("l3_%s.py" % btld_hex)


def validate_key(key_dir: pathlib.Path, btld_hex: str = "00001ABA") -> pathlib.Path:
    path = key_path(key_dir, btld_hex)
    if not path.is_file():
        raise SystemExit("missing L3 key: %s" % path)
    key = t.load_l3_key(path)
    seed = bytes.fromhex("e7a8f7d3328e3be5")
    response = t.security_response(seed, btld_hex, key)
    got = digest(response[6:])
    if got != CAPTURED_SIGNATURE_SHA256:
        raise SystemExit("L3 key selftest FAILED: signature %s, expected %s" % (
            got, CAPTURED_SIGNATURE_SHA256))
    print("L3 key selftest: OK (%s, %d-bit)" % (path.name, key["L3_N"].bit_length()))
    return path


def validate_image(path: pathlib.Path, expect_sha256: str | None,
                   allow_unknown: bool) -> bytes:
    image = path.read_bytes()
    if len(image) != EXPECTED_IMAGE_SIZE:
        raise SystemExit("wrong SWFL size %d (want %d)" % (len(image), EXPECTED_IMAGE_SIZE))
    if image[:8] != b"48758784":
        raise SystemExit("wrong SWFL size header %r" % image[:8])
    stream = image[8:8 + EVFS_STREAM_LEN]
    desc = image[8 + EVFS_STREAM_LEN:]
    if len(stream) != EVFS_STREAM_LEN or len(desc) != EVFS_DESC_LEN:
        raise SystemExit("SWFL segment split is wrong")
    sha = digest(image)
    print("image: %s (%d bytes)" % (path, len(image)))
    print("sha256: %s" % sha)
    if sha in REJECTED_IMAGES:
        raise SystemExit("refusing rejected image %s: %s" % (sha, REJECTED_IMAGES[sha]))
    if expect_sha256 and sha.lower() != expect_sha256.lower():
        raise SystemExit("image SHA-256 does not match --expect-sha256")
    if sha in KNOWN_IMAGES:
        print("image recognized: %s" % KNOWN_IMAGES[sha])
    elif not allow_unknown:
        raise SystemExit("image SHA-256 is not a known patched SWFL; "
                         "pass --allow-unknown-image only after comparing the extracted ELF")
    else:
        print("warning: unknown image SHA-256; --allow-unknown-image set")
    return image


def read_battery_voltage(client):
    """Read DME PID 0x42 (battery voltage) over ENET without changing sessions."""
    response = client.request(0x12, bytes.fromhex("01 42"), bytes.fromhex("41 42"))
    if len(response) < 4:
        raise RuntimeError("short voltage response: %s" % response.hex(" "))
    return int.from_bytes(response[2:4], "big") / 1000.0, response


def require_charger_voltage(client, min_voltage: float, skip: bool) -> None:
    if skip:
        print("WARNING: charger voltage gate skipped (--skip-voltage-check)")
        return
    readings = []
    for attempt in range(2):
        try:
            voltage, raw = read_battery_voltage(client)
        except Exception as exc:  # noqa: BLE001 - preflight must fail closed
            raise SystemExit(
                "STOP: cannot read DME voltage (%s: %s); connect a charger and retry, "
                "or use --skip-voltage-check only on a bench supply" % (type(exc).__name__, exc)
            )
        readings.append(voltage)
        print("battery voltage: %.2f V (DME OBD 01 42 -> %s)" % (voltage, raw.hex(" ")))
        if attempt == 0:
            time.sleep(2.0)
    if min(readings) < min_voltage:
        raise SystemExit(
            "STOP: battery voltage %.2f V is below %.2f V; connect the charger and retry"
            % (min(readings), min_voltage)
        )
    print("voltage gate OK: %.2f V >= %.2f V" % (min(readings), min_voltage))


def read_car_fingerprint(client) -> bytes | None:
    response = client.request(t.HU, bytes.fromhex("22 F1 01"), bytes.fromhex("62 F1 01"))
    return t.parse_svk_fingerprint(response)


def post_flash_cleanup(gateway: str, local_ip: str | None, wait_seconds: float = 240.0) -> bool:
    """Clear residual flash/CommunicationControl state after the EVFS reset.

    Without this, the HMI can keep running with m_eStatusPowerMode=0 and no
    backlight: the head unit still answers UDS, but vehicle/ignition events do
    not reach the HMI.  The 26 car recovered immediately after 28 00/85 01 and
    flash-mode off were sent once the unit answered again.
    """
    print("post-flash cleanup: waiting for the head unit to answer again")
    deadline = time.time() + wait_seconds
    last_error = "no answer"
    while time.time() < deadline:
        try:
            with t.HsfzClient(gateway, local_ip, timeout=5.0, pending_timeout=30.0) as client:
                client.request(t.HU, bytes.fromhex("10 03"), bytes.fromhex("50 03"))
                t.cleanup_residual_modes(client, print)
                try:
                    client.request(t.HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
                except Exception:
                    pass
            print("POST-FLASH CLEANUP OK: flash mode off, communication normal, DTC on")
            return True
        except Exception as exc:  # noqa: BLE001 - the ECU is rebooting during the first attempts
            last_error = "%s: %s" % (type(exc).__name__, exc)
            time.sleep(3.0)
    print("WARNING: post-flash cleanup did not complete (%s)" % last_error)
    print("Run: python3 scripts/entrynav1_debug_ssh.py --gateway %s%s --cleanup-modes"
          % (gateway, (" --local-ip " + local_ip) if local_ip else ""))
    return False


def must(client, request: bytes, prefix: bytes, what: str) -> bytes:
    response = client.request(t.HU, request, prefix)
    print("  %-30s -> %s" % (what, response.hex(" ")))
    return response


def flash_segment(client, address: int, data: bytes, label: str) -> None:
    print("FLASH %s addr=0x%08X len=%d" % (label, address, len(data)))
    request = b"\x34\x00\x44" + address.to_bytes(4, "big") + len(data).to_bytes(4, "big")
    response = must(client, request, b"\x74", "RequestDownload")
    if len(response) < 6:
        raise RuntimeError("short RequestDownload response: %s" % response.hex(" "))
    max_block = int.from_bytes(response[-2:], "big")
    chunk_size = max_block - 2
    print("  max_block=%d chunk_data=%d" % (max_block, chunk_size))
    if chunk_size <= 0:
        raise RuntimeError("bad max_block")
    seq = 1
    offset = 0
    blocks = 0
    started = time.time()
    while offset < len(data):
        chunk = data[offset:offset + chunk_size]
        pdu = b"\x36" + bytes([seq]) + chunk
        client.request(t.HU, pdu, bytes([0x76, seq]))
        offset += len(chunk)
        blocks += 1
        if blocks % 32 == 0 or offset == len(data):
            print("  block %4d seq=%3d sent=%d/%d %.1fs" % (
                blocks, seq, offset, len(data), time.time() - started), flush=True)
        seq = (seq + 1) & 0xFF
    must(client, b"\x37", b"\x77", "RequestTransferExit")
    print("  transferred %d blocks in %.1fs" % (blocks, time.time() - started))


def identify(client, args, prep_key_dir: pathlib.Path) -> str:
    def key_for(btld_hex: str) -> pathlib.Path:
        return key_path(prep_key_dir, btld_hex)

    fingerprint = read_car_fingerprint(client)
    if fingerprint:
        print("  F15A long fingerprint: %s" % fingerprint.hex(" "))
    else:
        print("  F15A long fingerprint: not present in F101 header (pass --f15a explicitly)")
    btld_hex, key = t.identify_and_key(client, key_for, args.expect_btld, print)
    print("  L3 key: %s (%d-bit)" % (key_for(btld_hex).name, key["L3_N"].bit_length()))
    try:
        response = client.request(t.HU, bytes.fromhex("22 17 2A"), bytes.fromhex("62 17 2A"))
        print("  HU IP: %s" % t.parse_hu_ip(response))
    except Exception as exc:  # noqa: BLE001 - read-only diagnostic
        print("  HU IP read failed: %s" % exc)
    return btld_hex


def discover_gateway(local_ip: str | None) -> str:
    found = t.discover_gateways(local_ip)
    for ip, vin in found:
        print("gateway %s%s" % (ip, (" VIN " + vin) if vin else ""))
    if len(found) != 1:
        raise SystemExit("expected one gateway, found %d; pass --gateway" % len(found))
    return found[0][0]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gateway", help="ENET/HSFZ gateway IPv4 (autodiscover if omitted)")
    parser.add_argument("--local-ip", help="laptop ENET IPv4 (source address)")
    parser.add_argument("--image", type=pathlib.Path, help="patched SWFL file")
    parser.add_argument("--expect-sha256", help="require this patched SWFL SHA-256")
    parser.add_argument("--allow-unknown-image", action="store_true",
                        help="allow an image hash not in the known-good list")
    parser.add_argument("--key-dir", type=pathlib.Path, default=DEFAULT_KEY_DIR)
    parser.add_argument("--expect-btld", default="00001ABA")
    parser.add_argument("--identify-only", action="store_true",
                        help="read F101/BTLD/HU IP and load the key; no writes")
    parser.add_argument("--dry-run", action="store_true",
                        help="offline image/key validation; no network")
    parser.add_argument("--yes-really-flash", action="store_true",
                        help="required for the destructive EVFS flash")
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--pending-timeout", type=float, default=180.0)
    parser.add_argument("--wait", type=float, default=45.0)
    parser.add_argument("--reset-wait", type=float, default=40.0)
    parser.add_argument("--tester-id", default="FFFFFFFF")
    parser.add_argument("--f15a", default="auto",
                        help="13-byte F15A record, or 'auto' to use the car's own long "
                             "fingerprint from the F101 header (default: auto)")
    parser.add_argument("--assume-btld",
                        help="recovery only: skip F101 identify and assume this BTLD; "
                             "requires explicit --f15a and the stock recovery image")
    parser.add_argument("--min-voltage", type=float, default=13.0,
                        help="refuse to flash below this DME battery voltage (default 13.0 V)")
    parser.add_argument("--skip-voltage-check", action="store_true",
                        help="skip the charger voltage gate (bench supply only)")
    parser.add_argument("--no-post-cleanup", action="store_true",
                        help="do not clear residual flash/CommunicationControl state after the reset")
    parser.add_argument("--cleanup-wait", type=float, default=240.0,
                        help="seconds to wait for post-flash cleanup (default 240)")
    args = parser.parse_args(argv)

    if not args.dry_run:
        validate_key(args.key_dir, args.expect_btld)

    image = None
    if args.image:
        image = validate_image(args.image, args.expect_sha256, args.allow_unknown_image)
    elif not args.identify_only:
        raise SystemExit("--image is required unless --identify-only")
    if args.assume_btld:
        if image is None or digest(image) != STOCK_IMAGE_SHA256:
            raise SystemExit("--assume-btld is only allowed with the stock recovery image")
        if args.f15a.strip().lower() == "auto":
            raise SystemExit("--assume-btld requires an explicit --f15a value")

    if args.dry_run:
        print("DRY RUN OK: image and key are valid; no network traffic sent")
        return 0

    gateway = args.gateway or discover_gateway(args.local_ip)
    explicit_f15a = None
    if args.f15a.strip().lower() != "auto":
        explicit_f15a = bytes.fromhex(args.f15a)
        if len(explicit_f15a) != 13:
            raise SystemExit("--f15a must be exactly 13 bytes or 'auto'")
    print("gateway:", gateway)
    key_for = lambda btld_hex: key_path(args.key_dir, btld_hex)

    if args.identify_only:
        with t.HsfzClient(gateway, args.local_ip, args.timeout, args.pending_timeout) as client:
            print("read-only identification (no session change, no writes)")
            identify(client, args, args.key_dir)
        return 0

    if not args.yes_really_flash:
        raise SystemExit("refusing to flash without --yes-really-flash")
    if image is None:
        raise SystemExit("no image")

    header = image[:8]
    stream = image[8:8 + EVFS_STREAM_LEN]
    desc = image[8 + EVFS_STREAM_LEN:]
    print("SWFL loaded: len=%d stream=%d desc=%d" % (len(image), len(stream), len(desc)))

    args_for_auth = types.SimpleNamespace(
        programming=True,
        flash_prep=True,
        wait=args.wait,
        reset_wait=args.reset_wait,
        tester_id=args.tester_id,
        expect_btld=args.expect_btld,
    )
    prep_state = {"prep": False}
    flash_done = False
    with t.HsfzClient(gateway, args.local_ip, args.timeout, args.pending_timeout) as client:
        try:
            require_charger_voltage(client, args.min_voltage, args.skip_voltage_check)
            if explicit_f15a is None:
                f15a = read_car_fingerprint(client)
                if f15a is None:
                    raise SystemExit("F101 has no 13-byte long fingerprint; pass --f15a explicitly")
                print("F15A auto from F101 long fingerprint:", f15a.hex(" "))
            else:
                f15a = explicit_f15a
                print("F15A explicit:", f15a.hex(" "))
            t.enter_and_authenticate(client, key_for, args_for_auth, prep_state,
                                     assume_btld_hex=args.assume_btld)
            print("L3 programming auth OK")
            must(client, bytes.fromhex("22 2504"), bytes.fromhex("62 2504"), "read flash timing 1")
            must(client, bytes.fromhex("2E F15A") + f15a,
                 bytes.fromhex("6E F15A"), "F15A fingerprint")
            must(client, bytes.fromhex("22 2504"), bytes.fromhex("62 2504"), "read flash timing 2")
            must(client, bytes.fromhex("31 01 FF00 02 40 07 FF FE 00 06"),
                 bytes.fromhex("71 01 FF00"), "EraseMemory EVFS")
            flash_segment(client, EVFS_HEADER_ADDR, header, "header[8]")
            flash_segment(client, EVFS_STREAM_ADDR, stream, "LZMA UBI stream")
            flash_segment(client, EVFS_DESC_ADDR, desc, "SWE descriptor[396]")
            try:
                response = client.request(
                    t.HU,
                    bytes.fromhex("31 01 02 02 12 40 07 FF FE 00 00 00"),
                    bytes.fromhex("71 01 02 02"),
                )
                print("CheckMemory response:", response.hex(" "))
            except Exception as exc:  # noqa: BLE001 - expected mismatch
                print("CheckMemory result (expected mismatch):", repr(exc))
            print("sending reset 11 01")
            try:
                client.request(t.HU, bytes.fromhex("11 01"), bytes.fromhex("51 01"))
            except Exception as exc:  # noqa: BLE001 - link may close
                print("reset response exception (link may close):", repr(exc))
            print("FLASH DONE - wait for reboot")
            flash_done = True
        except Exception as exc:  # noqa: BLE001 - CLI boundary
            print("FLASH FAILED:", type(exc).__name__, repr(exc))
            try:
                client.request(t.HU, bytes.fromhex("10 01"), bytes.fromhex("50 01"))
            except Exception:
                pass
            raise
    if flash_done and not args.no_post_cleanup:
        post_flash_cleanup(gateway, args.local_ip, args.cleanup_wait)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        print("error:", type(exc).__name__, exc, file=sys.stderr)
        raise SystemExit(1)
