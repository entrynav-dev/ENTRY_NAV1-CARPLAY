"""Parser for the Appendix A artifact manifest in Tony's follow-up answers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ANSWERS = (
    REPO_ROOT
    / "references"
    / "other-owner-answers-2026-12-29"
    / "ANSWERS-REMAINING-TONY-2026-12-29.md"
)
EXPECTED_ENTRIES = 213
EXPECTED_BYTES = 196_059_720

# The source uses an em dash between fields. Keep the pattern ASCII-only so
# this module remains readable in plain terminals.
ENTRY_RE = re.compile(
    r"^- `(?P<path>[^`]+)` \u2014 (?P<size>[\d,]+) bytes \u2014 "
    r"SHA-256 `(?P<sha256>[0-9a-f]{64})` \u2014 (?P<note>.*)$"
)


@dataclass(frozen=True)
class ManifestEntry:
    """One file from Appendix A."""

    path: str
    size: int
    sha256: str
    note: str
    exists: bool
    transfer: str

    @property
    def filename(self) -> str:
        return Path(self.path.replace("\\", "/")).name


def parse_manifest_text(text: str) -> list[ManifestEntry]:
    """Parse the Appendix A bullet list from the raw answers document."""
    start = text.find("## Appendix A")
    end = text.find("## Appendix B", start)
    if start < 0 or end < 0:
        raise ValueError("Appendix A/B markers not found in manifest source")
    section = text[start:end]
    entries: list[ManifestEntry] = []
    for line in section.splitlines():
        match = ENTRY_RE.match(line)
        if not match:
            continue
        note = match.group("note")
        entries.append(
            ManifestEntry(
                path=match.group("path"),
                size=int(match.group("size").replace(",", "")),
                sha256=match.group("sha256"),
                note=note,
                exists="exists=yes" in note,
                transfer=(
                    "pending"
                    if "transfer=pending owner approval" in note
                    else "unknown"
                ),
            )
        )
    return entries


def load_manifest(path: Path = DEFAULT_ANSWERS) -> list[ManifestEntry]:
    """Load and validate the complete 213-file manifest."""
    entries = parse_manifest_text(path.read_text(encoding="utf-8"))
    if len(entries) != EXPECTED_ENTRIES:
        raise ValueError(
            f"expected {EXPECTED_ENTRIES} manifest entries, got {len(entries)}"
        )
    total = sum(entry.size for entry in entries)
    if total != EXPECTED_BYTES:
        raise ValueError(f"expected {EXPECTED_BYTES} total bytes, got {total}")
    return entries


def manifest_index(entries: list[ManifestEntry]) -> dict[str, ManifestEntry]:
    """Return a path -> entry mapping and reject duplicate paths."""
    index: dict[str, ManifestEntry] = {}
    for entry in entries:
        if entry.path in index:
            raise ValueError(f"duplicate manifest path: {entry.path}")
        index[entry.path] = entry
    return index


def summarize(entries: list[ManifestEntry]) -> dict[str, int | list[str]]:
    """Small summary used by the CLI and tests."""
    prefixes: dict[str, int] = {}
    for entry in entries:
        prefix = entry.path.split("/", 1)[0]
        prefixes[prefix] = prefixes.get(prefix, 0) + 1
    return {
        "entries": len(entries),
        "bytes": sum(entry.size for entry in entries),
        "exists_yes": sum(1 for entry in entries if entry.exists),
        "transfer_pending": sum(
            1 for entry in entries if entry.transfer == "pending"
        ),
        "prefixes": sorted(prefixes),
    }
