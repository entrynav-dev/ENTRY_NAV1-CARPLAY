"""Tests for the Tony HFS+ reproduction harness (stdlib only)."""

from __future__ import annotations

import hashlib
import socket
import tempfile
import threading
import unittest
from pathlib import Path

from repro.tony_hfsplus import versions as version_data
from repro.tony_hfsplus.bundle import (
    layout_from,
    resolve_manifest_path,
    summarize_checks,
    version_requirements,
    verify_bundle,
)
from repro.tony_hfsplus.images import (
    HFS_VOLUME_HEADER_OFFSET,
    RAW_SIZE,
    USB_RAW_OFFSET,
    USB_SIZE,
    verify_image_pair,
)
from repro.tony_hfsplus.manifest import (
    EXPECTED_BYTES,
    EXPECTED_ENTRIES,
    ManifestEntry,
    load_manifest,
    manifest_index,
    parse_manifest_text,
    summarize,
)
from repro.tony_hfsplus.net_harness import (
    DIAGNOSTIC_COMMAND,
    _probe_shell,
    poll_forward,
)
from repro.tony_hfsplus.versions import (
    VERSIONS,
    get_version,
    render_payload,
)


class ManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.entries = load_manifest()
        self.index = manifest_index(self.entries)

    def test_counts_and_totals(self) -> None:
        self.assertEqual(len(self.entries), EXPECTED_ENTRIES)
        self.assertEqual(sum(entry.size for entry in self.entries), EXPECTED_BYTES)
        info = summarize(self.entries)
        self.assertEqual(info["entries"], 213)
        self.assertEqual(info["bytes"], 196_059_720)
        self.assertEqual(info["exists_yes"], 213)
        self.assertEqual(info["transfer_pending"], 213)

    def test_every_version_artifact_is_in_manifest(self) -> None:
        for spec in VERSIONS:
            for path in version_requirements(spec):
                self.assertIn(path, self.index, f"{spec.version}: {path}")
            self.assertIn(spec.builder, self.index)
            self.assertIn(spec.raw_image, self.index)
            self.assertIn(spec.usb_image, self.index)

    def test_core_inputs_exist(self) -> None:
        for path in (
            version_data.BASE_RAW,
            version_data.BASE_USB,
            version_data.KERNEL_ELF,
            version_data.KERNEL_CONFIG,
            version_data.MODULE_REFERENCE,
            version_data.ROP_REPORT,
            version_data.KERNEL_AUDIT_REPORT,
            version_data.MASTER_REPORT,
        ):
            self.assertIn(path, self.index)

    def test_manifest_v11_entries_are_present(self) -> None:
        for path in version_data.UNEXPLAINED_V11:
            self.assertIn(path, self.index)

    def test_parse_subset(self) -> None:
        text = (
            "## Appendix A\n"
            "- `P/x` \u2014 3 bytes \u2014 SHA-256 `"
            + "a" * 64
            + "` \u2014 exists=yes; transfer=pending owner approval\n"
            "## Appendix B\n"
        )
        entries = parse_manifest_text(text)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].size, 3)
        self.assertEqual(entries[0].transfer, "pending")


class VersionTests(unittest.TestCase):
    def test_order_and_status(self) -> None:
        self.assertEqual(
            [spec.version for spec in VERSIONS], [f"v{i}" for i in range(1, 10)]
        )
        self.assertTrue(all(not spec.shell_obtained for spec in VERSIONS))
        self.assertEqual(get_version("v3").root_helper, "proven")
        self.assertEqual(get_version("v5").root_helper, "proven")
        self.assertEqual(get_version("v6").root_helper, "inferred")
        self.assertEqual(get_version("v1").root_helper, "not_genuine")
        self.assertFalse(get_version("v9").field_tested)

    def test_exact_payloads(self) -> None:
        for version in ("v3", "v4", "v5", "v7", "v8"):
            self.assertIsNotNone(get_version(version).payload)
            self.assertNotIn("NOT AVAILABLE", render_payload(get_version(version)))
        for version in ("v1", "v2", "v6", "v9"):
            self.assertIsNone(get_version(version).payload)
            self.assertIn("NOT AVAILABLE", render_payload(get_version(version)))
        self.assertIn("-p3806", get_version("v8").payload or "")
        self.assertIn("-p65200", get_version("v5").payload or "")
        self.assertIn("81 8888", get_version("v7").payload or "")

    def test_unknown_version(self) -> None:
        with self.assertRaises(ValueError):
            get_version("v10")


class PathAndBundleTests(unittest.TestCase):
    def test_path_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            layout = layout_from(root)
            self.assertEqual(
                resolve_manifest_path("P/experiments/x.py", layout),
                root / "P" / "experiments" / "x.py",
            )
            self.assertEqual(
                resolve_manifest_path("F/analysis/y.bin", layout),
                root / "F" / "analysis" / "y.bin",
            )
            self.assertEqual(
                resolve_manifest_path(r"C:\Data\CAF\CAFD.ncd", layout),
                root / "CAF" / "CAFD.ncd",
            )

    def test_required_paths_are_unique(self) -> None:
        for spec in VERSIONS:
            required = version_requirements(spec)
            self.assertEqual(len(required), len(set(required)))

    def test_verify_bundle_statuses(self) -> None:
        exact = b"three"
        wrong_size = b"four"
        entries = [
            ManifestEntry(
                path="P/a.bin",
                size=len(exact),
                sha256=hashlib.sha256(exact).hexdigest(),
                note="exists=yes; transfer=pending owner approval",
                exists=True,
                transfer="pending",
            ),
            ManifestEntry(
                path="F/b.bin",
                size=99,
                sha256="0" * 64,
                note="exists=yes; transfer=pending owner approval",
                exists=True,
                transfer="pending",
            ),
            ManifestEntry(
                path="C:\\Data\\CAF\\missing.ncd",
                size=1,
                sha256="1" * 64,
                note="exists=yes; transfer=pending owner approval",
                exists=True,
                transfer="pending",
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            layout = layout_from(root)
            (root / "P").mkdir()
            (root / "F").mkdir()
            (root / "P" / "a.bin").write_bytes(exact)
            (root / "F" / "b.bin").write_bytes(wrong_size)
            checks = verify_bundle(entries, layout)
        self.assertEqual(
            [check.status for check in checks],
            ["OK", "SIZE_MISMATCH", "MISSING"],
        )
        counts = summarize_checks(checks)
        self.assertEqual(counts["OK"], 1)
        self.assertEqual(counts["SIZE_MISMATCH"], 1)
        self.assertEqual(counts["MISSING"], 1)


class ImageTests(unittest.TestCase):
    def _make_pair(self) -> tuple[bytes, bytes]:
        raw = bytearray(RAW_SIZE)
        raw[HFS_VOLUME_HEADER_OFFSET : HFS_VOLUME_HEADER_OFFSET + 2] = b"H+"
        usb = bytearray(USB_SIZE)
        usb[510:512] = b"\x55\xaa"
        base = 446
        usb[base + 4] = 0xAF
        usb[base + 8 : base + 12] = (2048).to_bytes(4, "little")
        usb[base + 12 : base + 16] = (16384).to_bytes(4, "little")
        usb[USB_RAW_OFFSET : USB_RAW_OFFSET + RAW_SIZE] = raw
        return bytes(raw), bytes(usb)

    def test_valid_structure(self) -> None:
        raw, usb = self._make_pair()
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "raw.img"
            usb_path = Path(tmp) / "usb.img"
            raw_path.write_bytes(raw)
            usb_path.write_bytes(usb)
            check = verify_image_pair(raw_path, usb_path)
        self.assertTrue(check.structural_ok, check.errors)
        self.assertTrue(check.ok, check.errors)
        self.assertTrue(check.partition_found)
        self.assertEqual(check.partition_type, 0xAF)
        self.assertEqual(check.partition_lba, 2048)
        self.assertEqual(check.partition_sectors, 16384)
        self.assertEqual(check.hfs_signature, "H+")

    def test_bad_mbr_detected(self) -> None:
        raw, usb = self._make_pair()
        broken = bytearray(usb)
        broken[446 + 4] = 0x83
        broken[510:512] = b"\x00\x00"
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "raw.img"
            usb_path = Path(tmp) / "usb.img"
            raw_path.write_bytes(raw)
            usb_path.write_bytes(bytes(broken))
            check = verify_image_pair(raw_path, usb_path)
        self.assertFalse(check.structural_ok)
        self.assertFalse(check.mbr_signature_ok)
        self.assertFalse(check.partition_found)


class NetworkHarnessTests(unittest.TestCase):
    def test_probe_captures_uid0_and_marker(self) -> None:
        client, server = socket.socketpair()
        received: list[bytes] = []

        def fake_shell() -> None:
            data = server.recv(4096)
            received.append(data)
            server.sendall(
                b"uid=0(root) gid=0(root) groups=0(root)\n"
                b"Linux entrynav 3.1.10 #1 SMP PREEMPT\n"
                b"__TONY_REPRO_DONE__\n"
            )

        thread = threading.Thread(target=fake_shell, daemon=True)
        thread.start()
        try:
            probe = _probe_shell(client, timeout=3.0)
        finally:
            thread.join(timeout=2.0)
            client.close()
            server.close()
        self.assertIn(DIAGNOSTIC_COMMAND.encode(), received[0])
        self.assertTrue(probe.marker_seen)
        self.assertTrue(probe.uid0)
        self.assertIn("uid=0(root)", probe.transcript)

    def test_poll_forward_connects(self) -> None:
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        port = listener.getsockname()[1]

        def serve() -> None:
            conn, _ = listener.accept()
            try:
                conn.recv(4096)
                conn.sendall(
                    b"uid=0(root) gid=0(root)\n__TONY_REPRO_DONE__\n"
                )
            finally:
                conn.close()

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            result = poll_forward(
                "127.0.0.1", [port], timeout=3.0, interval=0.05, version="test"
            )
        finally:
            thread.join(timeout=2.0)
            listener.close()
        self.assertIsNotNone(result)
        assert result is not None
        self.assertTrue(result.uid0)
        self.assertTrue(result.marker_seen)
        self.assertEqual(result.port, port)


if __name__ == "__main__":
    unittest.main()
