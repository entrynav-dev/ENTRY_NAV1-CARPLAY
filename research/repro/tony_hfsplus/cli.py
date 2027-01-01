"""Command-line harness for Tony's 130.008.003 HFS+ workqueue artifacts.

Run from the repository root:

    python3 -m repro.tony_hfsplus.cli versions
    python3 -m repro.tony_hfsplus.cli testcard v8
    python3 -m repro.tony_hfsplus.cli preflight --bundle-root /path/to/bundle
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import versions as version_data
from .bundle import (
    Layout,
    check_required,
    layout_from,
    missing_required,
    optional_reference_artifacts,
    resolve_manifest_path,
    summarize_checks,
    verify_bundle,
    version_requirements,
)
from .images import verify_image_pair
from .manifest import (
    DEFAULT_ANSWERS,
    ManifestEntry,
    load_manifest,
    manifest_index,
    summarize,
)
from .net_harness import run_session
from .versions import VERSIONS, VersionSpec, get_version, render_payload

LOGGER = logging.getLogger("repro.tony_hfsplus")


def _load_entries(args: argparse.Namespace) -> list[ManifestEntry]:
    manifest_path = args.manifest or DEFAULT_ANSWERS
    return load_manifest(Path(manifest_path))


def _layout_from_args(args: argparse.Namespace) -> Layout:
    root = args.bundle_root.expanduser().resolve() if args.bundle_root else None
    if args.p_root:
        p_root = args.p_root.expanduser().resolve()
    elif root is not None:
        p_root = root / "P"
    else:
        raise SystemExit("provide --bundle-root or --p-root")
    if args.f_root:
        f_root = args.f_root.expanduser().resolve()
    elif root is not None:
        f_root = root / "F"
    else:
        raise SystemExit("provide --bundle-root or --f-root")
    if args.cafd_dir:
        cafd_dir = args.cafd_dir.expanduser().resolve()
    elif root is not None:
        cafd_dir = root / "CAF"
    else:
        cafd_dir = p_root / "CAF"
    return Layout(p_root=p_root, f_root=f_root, cafd_dir=cafd_dir)


def _require_entry(
    index: dict[str, ManifestEntry], path: str
) -> ManifestEntry:
    try:
        return index[path]
    except KeyError as exc:
        raise SystemExit(f"artifact missing from manifest: {path}") from exc


def _indent(text: str, prefix: str = "    ") -> str:
    return "\n".join(prefix + line for line in text.splitlines())


def cmd_versions(args: argparse.Namespace, entries: list[ManifestEntry]) -> int:
    index = manifest_index(entries)
    print("ver codename                   field      root-helper   shell  raw/USB SHA-256 (first 12)")
    for spec in VERSIONS:
        raw = _require_entry(index, spec.raw_image)
        usb = _require_entry(index, spec.usb_image)
        field = "tested" if spec.field_tested else "offline-only"
        print(
            f"{spec.version:3} {spec.codename:25} {field:10} "
            f"{spec.root_helper:13} {'no':5} "
            f"{raw.sha256[:12]} / {usb.sha256[:12]}"
        )
    print()
    print("No version ever produced a shell, listener, SSH session or uid=0 capture.")
    return 0


def _print_testcard(
    spec: VersionSpec, index: dict[str, ManifestEntry]
) -> None:
    builder = _require_entry(index, spec.builder)
    raw = _require_entry(index, spec.raw_image)
    usb = _require_entry(index, spec.usb_image)
    print("=" * 78)
    print(f"{spec.version} ({spec.codename})")
    print("=" * 78)
    print(f"Field tested: {spec.field_tested}; root helper: {spec.root_helper}; shell: no")
    print(f"Field outcome: {spec.field_outcome}")
    if spec.notes:
        print(f"Notes: {spec.notes}")
    print()
    print(f"Builder: {spec.builder}")
    print(f"  {builder.size} bytes, SHA-256 {builder.sha256}")
    print(f"Raw image: {spec.raw_image}")
    print(f"  {raw.size} bytes, SHA-256 {raw.sha256}")
    print(f"USB image: {spec.usb_image}")
    print(f"  {usb.size} bytes, SHA-256 {usb.sha256}")
    print()
    print("Payload:")
    print(_indent(render_payload(spec)))
    print()
    print(f"HU listener ports (laptop connects to HU): {spec.listener_ports or '-'}")
    print(f"Reverse ports (HU connects to laptop): {spec.reverse_ports or '-'}")
    print(f"Reboot/SysRq marker in payload: {spec.has_reboot_marker}")
    print("Validators in manifest:")
    for validator in spec.validators:
        entry = _require_entry(index, validator)
        print(f"  {validator} ({entry.size} bytes, {entry.sha256[:12]}...)")
    print()
    print("Suggested commands once the approved bundle is present:")
    print("  python3 -m repro.tony_hfsplus.cli verify-bundle --bundle-root <BUNDLE>")
    print("  python3 -m repro.tony_hfsplus.cli preflight --bundle-root <BUNDLE>")
    target = " --target <HU_IP>" if spec.listener_ports else ""
    print(
        f"  python3 -m repro.tony_hfsplus.cli monitor --version {spec.version}"
        f"{target} --timeout 600"
    )
    print()


def cmd_testcard(args: argparse.Namespace, entries: list[ManifestEntry]) -> int:
    index = manifest_index(entries)
    specs = [get_version(args.version)] if args.version else list(VERSIONS)
    for spec in specs:
        _print_testcard(spec, index)
    print("Success criterion is a connected shell showing uid=0(root), not a marker or reboot.")
    return 0


def cmd_manifest(args: argparse.Namespace, entries: list[ManifestEntry]) -> int:
    info = summarize(entries)
    if args.json:
        print(json.dumps(info, indent=2))
        return 0
    print(f"Manifest entries: {info['entries']}")
    print(f"Total bytes: {info['bytes']:,}")
    print(f"exists=yes: {info['exists_yes']}")
    print(f"transfer=pending owner approval: {info['transfer_pending']}")
    print(f"Path prefixes: {', '.join(info['prefixes'])}")
    try:
        index = manifest_index(entries)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    print()
    print("Manifest v11 discrepancy:")
    for path in version_data.UNEXPLAINED_V11:
        entry = index.get(path)
        state = "listed" if entry else "absent"
        print(f"  {state}: {path}")
    print(
        "  The manifest has v11 Unicorn validators/evidence but no v10/v11 "
        "builder or images and the answer text never mentions v11."
    )
    return 0


def cmd_verify_bundle(
    args: argparse.Namespace, entries: list[ManifestEntry]
) -> int:
    layout = _layout_from_args(args)
    checks = verify_bundle(entries, layout)
    counts = summarize_checks(checks)
    print(f"P root: {layout.p_root}")
    print(f"F root: {layout.f_root}")
    print(f"CAFD dir: {layout.cafd_dir}")
    print(
        "Results: "
        + " ".join(f"{status}={counts.get(status, 0)}" for status in ("OK", "MISSING", "SIZE_MISMATCH", "HASH_MISMATCH"))
    )
    non_ok = [check for check in checks if not check.ok]
    if not non_ok:
        print("ALL 213 FILES VERIFIED AGAINST THE ORIGINAL MANIFEST.")
        return 0
    print(f"{len(non_ok)} file(s) are not original-manifest matches:")
    to_show = non_ok if args.all else non_ok[: args.max_list]
    for check in to_show:
        detail = f" ({check.actual_size} bytes)" if check.actual_size is not None else ""
        print(f"  [{check.status}] {check.entry.path}{detail}")
    if len(non_ok) > len(to_show):
        print(f"  ... {len(non_ok) - len(to_show)} more; use --all to list every entry")
    print()
    print(
        "Only OK means original bytes matching Tony's manifest. A sanitized "
        "copy, a builder output or a repointed file will have a different hash."
    )
    return 1


def cmd_preflight(
    args: argparse.Namespace, entries: list[ManifestEntry]
) -> int:
    layout = _layout_from_args(args)
    checks = verify_bundle(entries, layout)
    counts = summarize_checks(checks)
    print(
        f"Verified {len(entries)} manifest entries: "
        + " ".join(f"{key}={counts.get(key, 0)}" for key in ("OK", "MISSING", "SIZE_MISMATCH", "HASH_MISMATCH"))
    )
    if counts.get("MISSING", 0) == 0 and counts.get("SIZE_MISMATCH", 0) == 0 and counts.get("HASH_MISMATCH", 0) == 0:
        print("All 213 original-manifest files verified.")
    else:
        print("Bundle is incomplete or does not match the original manifest.")
    specs = [get_version(args.version)] if args.version else list(VERSIONS)
    blocked = 0
    for spec in specs:
        missing = missing_required(entries, checks, spec)
        if not missing:
            print(f"{spec.version}: READY for offline reproduction (field test still needs bench/recovery approval)")
            continue
        blocked += 1
        print(f"{spec.version}: BLOCKED ({len(missing)} required artifact(s) missing/changed)")
        to_show = missing if args.all else missing[: args.max_list]
        for check in to_show:
            print(f"  [{check.status}] {check.entry.path}")
        if len(missing) > len(to_show):
            print(f"  ... {len(missing) - len(to_show)} more; use --all to list all")
    print()
    print("Unexplained v11 validator/evidence files:")
    for path in version_data.UNEXPLAINED_V11:
        check = next((item for item in checks if item.entry.path == path), None)
        status = check.status if check else "NOT IN MANIFEST"
        print(f"  [{status}] {path}")
    print(
        "  No v10/v11 builder or image is listed. If v11 exists, request its "
        "builder, raw/USB image, build metadata and any field result."
    )
    if args.optional:
        print()
        print("Optional reference artifacts:")
        for path in optional_reference_artifacts():
            check = next((item for item in checks if item.entry.path == path), None)
            print(f"  [{check.status if check else 'NOT IN MANIFEST'}] {path}")
    return 0 if blocked == 0 else 1


def cmd_verify_images(
    args: argparse.Namespace, entries: list[ManifestEntry]
) -> int:
    index = manifest_index(entries)
    expected_raw: str | None = None
    expected_usb: str | None = None
    if args.version:
        spec = get_version(args.version)
        expected_raw = _require_entry(index, spec.raw_image).sha256
        expected_usb = _require_entry(index, spec.usb_image).sha256
    raw_path = Path(args.raw).expanduser()
    usb_path = Path(args.usb).expanduser()
    if not raw_path.is_file() or not usb_path.is_file():
        print(f"ERROR: raw or USB image not found: {raw_path} / {usb_path}")
        return 2
    check = verify_image_pair(
        raw_path,
        usb_path,
        expected_raw_sha=expected_raw,
        expected_usb_sha=expected_usb,
    )
    print(f"raw: {check.raw_path}")
    print(f"     {check.raw_size} bytes, SHA-256 {check.raw_sha256}")
    print(f"usb: {check.usb_path}")
    print(f"     {check.usb_size} bytes, SHA-256 {check.usb_sha256}")
    print(f"MBR signature: {'ok' if check.mbr_signature_ok else 'BAD'}")
    print(
        "MBR partition: "
        f"type={check.partition_type} lba={check.partition_lba} "
        f"sectors={check.partition_sectors} found={check.partition_found}"
    )
    print(f"HFS+ header signature at 0x400: {check.hfs_signature!r} ({'ok' if check.hfs_signature_ok else 'BAD'})")
    print(f"raw embedded at USB 0x100000: {'ok' if check.raw_embedded_ok else 'BAD'}")
    if expected_raw is not None:
        print(f"expected raw SHA-256: {'OK' if check.expected_raw_ok else 'MISMATCH'}")
        print(f"expected usb SHA-256: {'OK' if check.expected_usb_ok else 'MISMATCH'}")
    for error in check.errors:
        print(f"  - {error}")
    print(f"RESULT: {'PASS' if check.ok else 'FAIL'}")
    return 0 if check.ok else 1


def _parse_ports(value: str | None) -> tuple[int, ...] | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return ()
    try:
        ports = tuple(int(part.strip()) for part in value.split(",") if part.strip())
    except ValueError as exc:
        raise SystemExit(f"invalid port list: {value!r}") from exc
    if any(port < 1 or port > 65535 for port in ports):
        raise SystemExit(f"ports must be 1..65535: {value!r}")
    return ports


def cmd_monitor(args: argparse.Namespace) -> int:
    spec = get_version(args.version)
    forward = _parse_ports(args.forward_ports)
    reverse = _parse_ports(args.reverse_ports)
    f_ports = spec.listener_ports if forward is None else forward
    r_ports = spec.reverse_ports if reverse is None else reverse
    if f_ports and not args.target:
        if r_ports:
            print(
                "WARNING: no --target supplied; skipping forward listener ports "
                f"{f_ports} and running reverse-only.",
                file=sys.stderr,
            )
            f_ports = ()
        else:
            print(
                f"ERROR: {spec.version} tests forward listener ports {f_ports}; "
                "supply --target <HU_IP>.",
                file=sys.stderr,
            )
            return 2
    if not f_ports and not r_ports:
        print("ERROR: no ports selected", file=sys.stderr)
        return 2
    print(
        f"Monitor {spec.version}: forward={f_ports or '-'} target={args.target or '-'} "
        f"reverse={r_ports or '-'} bind={args.bind} timeout={args.timeout}s"
    )
    print("Success requires a connected shell with uid=0(root); a reboot/SysRq is not success.")
    print(
        "Safety: HU already booted, normal UI, USB out before start; one controlled "
        "insertion; remove the stick on white screen/reboot/timeout.",
        file=sys.stderr,
    )
    try:
        result = run_session(
            spec,
            target=args.target,
            bind_host=args.bind,
            timeout=args.timeout,
            forward_ports=f_ports,
            reverse_ports=r_ports,
            interactive=args.interactive,
        )
    except Exception as exc:
        print(f"MONITOR ERROR: {exc}", file=sys.stderr)
        return 2
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if args.run_dir is None:
        run_dir = Path(__file__).resolve().parent / "runs"
    else:
        run_dir = Path(args.run_dir).expanduser().resolve()
    log_path: Path | None = None
    if not args.no_log:
        run_dir.mkdir(parents=True, exist_ok=True)
        log_path = run_dir / f"monitor-{spec.version}-{stamp}.log"
    lines: list[str] = [
        f"version={spec.version}",
        f"started_utc={stamp}",
        f"timeout_s={args.timeout}",
        f"forward_ports={f_ports}",
        f"reverse_ports={r_ports}",
        f"target={args.target}",
        f"bind={args.bind}",
    ]
    if result is None:
        lines.append("result=NO_CONNECTION")
        transcript = ""
        print(f"NO CONNECTION within {args.timeout}s.")
        exit_code = 1
    else:
        lines.extend(
            [
                f"result={'UID0_SHELL' if result.uid0 else 'CONNECTED_NOT_UID0'}",
                f"mode={result.mode}",
                f"port={result.port}",
                f"peer={result.peer}",
                f"elapsed_s={result.elapsed_s:.2f}",
                f"uid0={result.uid0}",
                f"marker_seen={result.marker_seen}",
            ]
        )
        transcript = result.transcript
        print(
            f"CONNECTED mode={result.mode} port={result.port} peer={result.peer} "
            f"elapsed={result.elapsed_s:.2f}s uid0={result.uid0} marker={result.marker_seen}"
        )
        print("--- transcript ---")
        print(transcript.rstrip())
        print("--- end transcript ---")
        if result.uid0:
            print("RESULT: uid=0 root shell captured.")
            exit_code = 0
        else:
            print("RESULT: connection captured, but no uid=0(root) shell proof.")
            exit_code = 1
    if log_path is not None:
        log_path.write_text("\n".join(lines) + "\n\n--- transcript ---\n" + transcript + "\n", encoding="utf-8")
        print(f"Log: {log_path}")
    return exit_code


def _add_bundle_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--bundle-root", type=Path, help="root containing P/, F/ and CAF/")
    parser.add_argument("--p-root", type=Path, help="local root replacing manifest P/")
    parser.add_argument("--f-root", type=Path, help="local root replacing manifest F/")
    parser.add_argument("--cafd-dir", type=Path, help="local directory holding CAFD_00000DED_003_015_028.ncd")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m repro.tony_hfsplus.cli",
        description=(
            "Catalog, intake verification and field-monitor harness for Tony's "
            "130.008.003 HFS+ workqueue artifacts. Does not contain the untransferred builders."
        ),
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="override the default answer/manifest markdown file",
    )
    parser.add_argument("--debug", action="store_true", help="verbose logging")
    sub = parser.add_subparsers(dest="command", required=True)

    p_versions = sub.add_parser("versions", help="ordered v1-v9 summary")
    p_versions.set_defaults(func=cmd_versions)

    p_card = sub.add_parser("testcard", help="full test card for one or all versions")
    p_card.add_argument("--version", choices=[spec.version for spec in VERSIONS])
    p_card.set_defaults(func=cmd_testcard)

    p_manifest = sub.add_parser("manifest", help="manifest totals and v11 discrepancy")
    p_manifest.add_argument("--json", action="store_true")
    p_manifest.set_defaults(func=cmd_manifest)

    p_verify = sub.add_parser("verify-bundle", help="verify a local bundle against Appendix A")
    _add_bundle_args(p_verify)
    p_verify.add_argument("--all", action="store_true", help="list every non-OK entry")
    p_verify.add_argument("--max-list", type=int, default=40)
    p_verify.set_defaults(func=cmd_verify_bundle)

    p_preflight = sub.add_parser("preflight", help="per-version readiness from a local bundle")
    _add_bundle_args(p_preflight)
    p_preflight.add_argument("--version", choices=[spec.version for spec in VERSIONS])
    p_preflight.add_argument("--all", action="store_true", help="list every missing required entry")
    p_preflight.add_argument("--max-list", type=int, default=12)
    p_preflight.add_argument("--optional", action="store_true", help="also list optional reference artifacts")
    p_preflight.set_defaults(func=cmd_preflight)

    p_images = sub.add_parser("verify-images", help="verify a raw/USB image pair")
    p_images.add_argument("--version", choices=[spec.version for spec in VERSIONS])
    p_images.add_argument("--raw", required=True, type=Path)
    p_images.add_argument("--usb", required=True, type=Path)
    p_images.set_defaults(func=cmd_verify_images)

    p_monitor = sub.add_parser("monitor", help="listen/poll for a reverse or forward root shell")
    p_monitor.add_argument("--version", required=True, choices=[spec.version for spec in VERSIONS])
    p_monitor.add_argument("--target", help="HU IP for forward listener tests")
    p_monitor.add_argument("--bind", default="0.0.0.0", help="bind address for reverse listeners")
    p_monitor.add_argument("--timeout", type=float, default=600.0, help="overall probe window in seconds")
    p_monitor.add_argument("--forward-ports", help="comma-separated override of HU listener ports")
    p_monitor.add_argument("--reverse-ports", help="comma-separated override of reverse-connect ports")
    p_monitor.add_argument("--interactive", action="store_true", help="bridge stdin/stdout after a shell connects")
    p_monitor.add_argument("--run-dir", type=Path, default=None)
    p_monitor.add_argument("--no-log", action="store_true")
    p_monitor.set_defaults(func=cmd_monitor)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if args.command == "monitor":
        return int(args.func(args))
    entries = _load_entries(args)
    return int(args.func(args, entries))


if __name__ == "__main__":
    raise SystemExit(main())
