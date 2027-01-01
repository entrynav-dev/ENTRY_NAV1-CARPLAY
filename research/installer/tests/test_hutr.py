#!/usr/bin/env python3
"""Offline tests for the installer's NCD HUTR helper."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import hutr  # noqa: E402


def _rec(record_type: str, address: int, data: bytes, address_size: int) -> str:
    body = address.to_bytes(address_size, "big") + data
    count = len(body) + 1
    checksum = (~(count + sum(body))) & 0xFF
    return "S%s%02X%s%02X" % (record_type, count, body.hex().upper(), checksum)


def make_ncd(
    path: Path,
    *,
    cafd: str = "00000DED",
    version: tuple = (3, 15, 41),
    hutr_byte: int = 0,
    extra_groups: bool = False,
    bad_checksum: bool = False,
) -> bytes:
    groups = {0x3004: bytearray(150)}
    if extra_groups:
        groups = {
            0x3000: bytearray([0x11]) * 152,
            0x3003: bytearray([0x22]) * 150,
            0x3004: bytearray([0x33]) * 150,
            0x3005: bytearray([0x44]) * 150,
            0x3007: bytearray([0x55]) * 132,
        }
    groups[0x3004][0x0B] = hutr_byte
    lines = [_rec("0", 0, bytes.fromhex(cafd) + bytes(version), 2)]
    for group, data in groups.items():
        base = group << 8
        for offset in range(0, len(data), 32):
            line = _rec("2", base + offset, bytes(data[offset:offset + 32]), 3)
            if bad_checksum and group == 0x3004 and offset == 0:
                line = line[:-2] + ("00" if line[-2:] != "00" else "01")
            lines.append(line)
    raw = ("\n".join(lines) + "\n").encode("ascii")
    path.write_bytes(raw)
    return raw


class HutrTests(unittest.TestCase):
    def test_inspect_and_scan(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            ncd = Path(tmp) / "CAFD_00000DED_test.ncd"
            make_ncd(ncd, hutr_byte=0, extra_groups=True)
            info = hutr.inspect_ncd(ncd)
            self.assertEqual(info["cafd"], "00000DED")
            self.assertEqual(info["version"], "003_015_041")
            self.assertEqual(info["hutr"], 0)
            state = hutr.scan(str(ncd))
            self.assertEqual(state["status"], "found")
            self.assertEqual(state["path"], str(ncd))
            self.assertEqual(state["hutr"], 0)

    def test_prepare_changes_only_hutr_and_keeps_backup(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            root = Path(tmp)
            ncd = root / "CAFD_00000DED_test.ncd"
            original = make_ncd(ncd, hutr_byte=0, extra_groups=True)
            before = hutr.inspect_ncd(ncd)
            state = hutr.prepare(
                str(ncd), backup_dir=root / "backups"
            )
            self.assertEqual(state["status"], "edited")
            self.assertEqual(state["hutr"], 1)
            self.assertTrue(Path(state["backup"]).is_file())
            self.assertEqual(Path(state["backup"]).read_bytes(), original)
            after = hutr.inspect_ncd(ncd)
            self.assertEqual(after["hutr"], 1)
            self.assertEqual(after["cafd"], before["cafd"])
            self.assertEqual(after["version"], before["version"])
            self.assertEqual(before["hutr"], 0)
            # Neighbouring groups survive unchanged.
            lines = ncd.read_text(encoding="ascii").splitlines()
            self.assertTrue(any(line.startswith("S2") and "300400" in line for line in lines))
            self.assertTrue(any(line.startswith("S2") and "300700" in line for line in lines))

    def test_prepare_is_idempotent_for_hybrid(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            root = Path(tmp)
            ncd = root / "CAFD_00000DED_test.ncd"
            raw = make_ncd(ncd, hutr_byte=1)
            state = hutr.prepare(str(ncd), backup_dir=root / "backups")
            self.assertEqual(state["status"], "already_hybrid")
            self.assertEqual(ncd.read_bytes(), raw)
            self.assertFalse((root / "backups").exists() and any((root / "backups").iterdir()))

    def test_wrong_cafd_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            ncd = Path(tmp) / "wrong.ncd"
            make_ncd(ncd, cafd="00000DEE")
            state = hutr.scan(str(ncd))
            self.assertEqual(state["status"], "error")
            self.assertIn("No CAFD_00000DED NCD found", state["error"])

    def test_bad_checksum_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            ncd = Path(tmp) / "bad.ncd"
            make_ncd(ncd, bad_checksum=True)
            state = hutr.scan(str(ncd))
            self.assertEqual(state["status"], "error")
            self.assertIn("No CAFD_00000DED NCD found", state["error"])

    def test_unexpected_hutr_value_is_not_changed(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            root = Path(tmp)
            ncd = root / "CAFD_00000DED_test.ncd"
            raw = make_ncd(ncd, hutr_byte=5)
            state = hutr.prepare(str(ncd), backup_dir=root / "backups")
            self.assertEqual(state["status"], "error")
            self.assertIn("expected 00 or 01", state["error"])
            self.assertEqual(ncd.read_bytes(), raw)

    def test_newest_ncd_is_selected(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            caf = Path(tmp) / "CAF"
            caf.mkdir()
            old = caf / "old.ncd"
            new = caf / "new.ncd"
            make_ncd(old, hutr_byte=0)
            make_ncd(new, hutr_byte=1)
            now = 1_800_000_000
            os.utime(old, (now - 100, now - 100))
            os.utime(new, (now, now))
            state = hutr.scan(str(caf))
            self.assertEqual(state["status"], "found")
            self.assertEqual(state["path"], str(new))
            self.assertEqual(state["hutr"], 1)
            self.assertEqual(state["candidates"], 2)

    def test_restore_original(self):
        with tempfile.TemporaryDirectory(prefix="f31-hutr-") as tmp:
            root = Path(tmp)
            ncd = root / "CAFD_00000DED_test.ncd"
            original = make_ncd(ncd, hutr_byte=0, extra_groups=True)
            state = hutr.prepare(str(ncd), backup_dir=root / "backups")
            self.assertEqual(state["status"], "edited")
            restored = hutr.restore(state=state, backup_dir=root / "backups")
            self.assertEqual(restored["status"], "restored")
            self.assertEqual(restored["hutr"], 0)
            self.assertEqual(ncd.read_bytes(), original)
            backups = list((root / "backups").iterdir())
            self.assertGreaterEqual(len(backups), 2)

    def test_missing_path_is_an_error(self):
        state = hutr.scan("/definitely/not/a/cafd/00000DED.ncd")
        self.assertEqual(state["status"], "error")


if __name__ == "__main__":
    unittest.main(verbosity=2)
