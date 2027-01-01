"""Structural and SHA-256 checks for the 08 raw/USB HFS+ image pair."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from pathlib import Path

RAW_SIZE = 8_388_608
USB_SIZE = 9_437_184
USB_RAW_OFFSET = 0x100000
MBR_PARTITION_TABLE_OFFSET = 446
MBR_PARTITION_ENTRIES = 4
MBR_ENTRY_SIZE = 16
MBR_TYPE_OFFSET = 4
MBR_LBA_OFFSET = 8
MBR_SECTORS_OFFSET = 12
EXPECTED_PARTITION_TYPE = 0xAF
EXPECTED_PARTITION_LBA = 2048
EXPECTED_PARTITION_SECTORS = 16384
HFS_VOLUME_HEADER_OFFSET = 1024


@dataclass(frozen=True)
class ImageCheck:
    raw_path: str
    usb_path: str
    raw_size: int
    usb_size: int
    raw_sha256: str
    usb_sha256: str
    mbr_signature_ok: bool
    partition_found: bool
    partition_type: int | None
    partition_lba: int | None
    partition_sectors: int | None
    hfs_signature: str
    hfs_signature_ok: bool
    raw_embedded_ok: bool
    expected_raw_ok: bool | None
    expected_usb_ok: bool | None
    errors: tuple[str, ...]

    @property
    def structural_ok(self) -> bool:
        return (
            self.raw_size == RAW_SIZE
            and self.usb_size == USB_SIZE
            and self.mbr_signature_ok
            and self.partition_found
            and self.hfs_signature_ok
            and self.raw_embedded_ok
        )

    @property
    def ok(self) -> bool:
        return (
            self.structural_ok
            and self.expected_raw_ok is not False
            and self.expected_usb_ok is not False
            and not self.errors
        )

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["structural_ok"] = self.structural_ok
        data["ok"] = self.ok
        return data


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def parse_mbr_partition(usb: bytes) -> dict[str, object]:
    """Return the partition table entry matching the documented 0xaf layout."""
    if len(usb) < 512:
        return {
            "signature_ok": False,
            "partition_found": False,
            "type": None,
            "lba": None,
            "sectors": None,
        }
    signature_ok = usb[510:512] == b"\x55\xaa"
    first_candidate: tuple[int, int, int] | None = None
    match: tuple[int, int, int] | None = None
    for index in range(MBR_PARTITION_ENTRIES):
        base = MBR_PARTITION_TABLE_OFFSET + index * MBR_ENTRY_SIZE
        entry = usb[base : base + MBR_ENTRY_SIZE]
        if len(entry) < MBR_ENTRY_SIZE:
            break
        ptype = entry[MBR_TYPE_OFFSET]
        lba = int.from_bytes(entry[MBR_LBA_OFFSET : MBR_LBA_OFFSET + 4], "little")
        sectors = int.from_bytes(
            entry[MBR_SECTORS_OFFSET : MBR_SECTORS_OFFSET + 4], "little"
        )
        if ptype != 0 and first_candidate is None:
            first_candidate = (ptype, lba, sectors)
        if (
            ptype == EXPECTED_PARTITION_TYPE
            and lba == EXPECTED_PARTITION_LBA
            and sectors == EXPECTED_PARTITION_SECTORS
        ):
            match = (ptype, lba, sectors)
            break
    chosen = match or first_candidate
    return {
        "signature_ok": signature_ok,
        "partition_found": match is not None,
        "type": chosen[0] if chosen else None,
        "lba": chosen[1] if chosen else None,
        "sectors": chosen[2] if chosen else None,
    }


def verify_image_pair(
    raw_path: Path,
    usb_path: Path,
    expected_raw_sha: str | None = None,
    expected_usb_sha: str | None = None,
) -> ImageCheck:
    """Validate size, MBR layout, HFS+ signature and raw embedding."""
    errors: list[str] = []
    raw = raw_path.read_bytes()
    usb = usb_path.read_bytes()
    raw_sha = hashlib.sha256(raw).hexdigest()
    usb_sha = hashlib.sha256(usb).hexdigest()
    if len(raw) != RAW_SIZE:
        errors.append(f"raw size {len(raw)} != {RAW_SIZE}")
    if len(usb) != USB_SIZE:
        errors.append(f"usb size {len(usb)} != {USB_SIZE}")
    mbr = parse_mbr_partition(usb)
    if not mbr["signature_ok"]:
        errors.append("MBR boot signature 0x55aa missing")
    if not mbr["partition_found"]:
        errors.append(
            "no MBR entry with type 0xaf, LBA 2048, 16384 sectors "
            f"(saw type={mbr['type']} lba={mbr['lba']} sectors={mbr['sectors']})"
        )
    hfs_signature = raw[
        HFS_VOLUME_HEADER_OFFSET : HFS_VOLUME_HEADER_OFFSET + 2
    ].decode("ascii", "replace")
    hfs_ok = hfs_signature in ("H+", "HX")
    if not hfs_ok:
        errors.append(
            f"unexpected HFS volume header signature {hfs_signature!r} at 0x400"
        )
    expected_end = USB_RAW_OFFSET + len(raw)
    embedded_ok = (
        len(usb) >= expected_end
        and usb[USB_RAW_OFFSET:expected_end] == raw
    )
    if not embedded_ok:
        errors.append(f"USB bytes at 0x{USB_RAW_OFFSET:x} do not equal the raw image")
    expected_raw_ok: bool | None = None
    if expected_raw_sha is not None:
        expected_raw_ok = raw_sha == expected_raw_sha.lower()
        if not expected_raw_ok:
            errors.append(f"raw SHA-256 {raw_sha} != expected {expected_raw_sha}")
    expected_usb_ok: bool | None = None
    if expected_usb_sha is not None:
        expected_usb_ok = usb_sha == expected_usb_sha.lower()
        if not expected_usb_ok:
            errors.append(f"usb SHA-256 {usb_sha} != expected {expected_usb_sha}")
    return ImageCheck(
        raw_path=str(raw_path),
        usb_path=str(usb_path),
        raw_size=len(raw),
        usb_size=len(usb),
        raw_sha256=raw_sha,
        usb_sha256=usb_sha,
        mbr_signature_ok=bool(mbr["signature_ok"]),
        partition_found=bool(mbr["partition_found"]),
        partition_type=mbr["type"],  # type: ignore[arg-type]
        partition_lba=mbr["lba"],  # type: ignore[arg-type]
        partition_sectors=mbr["sectors"],  # type: ignore[arg-type]
        hfs_signature=hfs_signature,
        hfs_signature_ok=hfs_ok,
        raw_embedded_ok=embedded_ok,
        expected_raw_ok=expected_raw_ok,
        expected_usb_ok=expected_usb_ok,
        errors=tuple(errors),
    )
