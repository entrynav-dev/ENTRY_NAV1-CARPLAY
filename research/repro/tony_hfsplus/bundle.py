"""Intake checks for Tony's approved 213-file HFS+ bundle."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from . import versions as version_data
from .manifest import ManifestEntry, manifest_index


@dataclass(frozen=True)
class FileCheck:
    entry: ManifestEntry
    local_path: Path
    status: str  # OK, MISSING, SIZE_MISMATCH, HASH_MISMATCH
    actual_size: int | None = None
    actual_sha256: str | None = None

    @property
    def ok(self) -> bool:
        return self.status == "OK"


@dataclass(frozen=True)
class Layout:
    """Where the P, F and C:\\Data\\CAF roots are on this machine."""

    p_root: Path
    f_root: Path
    cafd_dir: Path


def layout_from(root: Path) -> Layout:
    """Default layout for an extraction that keeps P/ and F/ as subfolders."""
    root = root.expanduser().resolve()
    return Layout(
        p_root=root / "P",
        f_root=root / "F",
        cafd_dir=root / "CAF",
    )


def resolve_manifest_path(entry_path: str, layout: Layout) -> Path:
    """Map a manifest path to the local extracted path."""
    normalized = entry_path.replace("\\", "/")
    if normalized.startswith("P/"):
        return layout.p_root / normalized[2:]
    if normalized.startswith("F/"):
        return layout.f_root / normalized[2:]
    if normalized.startswith("C:/Data/CAF/"):
        return layout.cafd_dir / Path(normalized).name
    return layout.p_root / normalized


def _sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def verify_entry(entry: ManifestEntry, layout: Layout) -> FileCheck:
    """Check one file's presence, size and SHA-256."""
    path = resolve_manifest_path(entry.path, layout)
    if not path.is_file():
        return FileCheck(entry=entry, local_path=path, status="MISSING")
    size = path.stat().st_size
    if size != entry.size:
        return FileCheck(
            entry=entry,
            local_path=path,
            status="SIZE_MISMATCH",
            actual_size=size,
            actual_sha256=_sha256_file(path),
        )
    digest = _sha256_file(path)
    if digest != entry.sha256:
        return FileCheck(
            entry=entry,
            local_path=path,
            status="HASH_MISMATCH",
            actual_size=size,
            actual_sha256=digest,
        )
    return FileCheck(
        entry=entry,
        local_path=path,
        status="OK",
        actual_size=size,
        actual_sha256=digest,
    )


def verify_bundle(
    entries: list[ManifestEntry], layout: Layout
) -> list[FileCheck]:
    """Verify every entry in Appendix A against the local bundle layout."""
    return [verify_entry(entry, layout) for entry in entries]


def summarize_checks(checks: list[FileCheck]) -> dict[str, int]:
    counts: dict[str, int] = {
        "OK": 0,
        "MISSING": 0,
        "SIZE_MISMATCH": 0,
        "HASH_MISMATCH": 0,
    }
    for check in checks:
        counts[check.status] = counts.get(check.status, 0) + 1
    return counts


def version_requirements(spec: version_data.VersionSpec) -> tuple[str, ...]:
    """All files needed to reproduce and validate one image version."""
    return (
        spec.builder,
        spec.raw_image,
        spec.usb_image,
        *spec.validators,
        version_data.BASE_RAW,
        version_data.BASE_USB,
        version_data.KERNEL_ELF,
        version_data.KERNEL_CONFIG,
        version_data.MODULE_REFERENCE,
        version_data.ROP_REPORT,
        version_data.KERNEL_AUDIT_REPORT,
        version_data.MASTER_REPORT,
    )


def check_required(
    entries: list[ManifestEntry],
    checks: list[FileCheck],
    required_paths: tuple[str, ...],
) -> list[FileCheck]:
    """Return checks for required paths as OK/MISSING/... entries."""
    entry_index = manifest_index(entries)
    check_index = {check.entry.path: check for check in checks}
    results: list[FileCheck] = []
    for path in required_paths:
        if path in check_index:
            results.append(check_index[path])
        elif path in entry_index:
            # The caller only supplied a subset of checks; report it absent
            # from the verified set rather than treating it as approved.
            entry = entry_index[path]
            results.append(
                FileCheck(
                    entry=entry,
                    local_path=Path(entry.path),
                    status="MISSING",
                )
            )
        else:
            raise KeyError(f"required path not present in manifest: {path}")
    return results


def missing_required(
    entries: list[ManifestEntry],
    checks: list[FileCheck],
    spec: version_data.VersionSpec,
) -> list[FileCheck]:
    return [
        check
        for check in check_required(entries, checks, version_requirements(spec))
        if not check.ok
    ]


def optional_reference_artifacts() -> tuple[str, ...]:
    """Items useful for a full reconstruction but not required per version."""
    return (
        version_data.BASE_INPUT,
        version_data.MODULE_INSTALLED_08,
        version_data.PRE_ROP_REPORT,
        *version_data.FIELD_TOOLS,
    )
