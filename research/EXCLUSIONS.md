# Coverage and exclusions

Source repository: active `carplay-f31-entrynav` working tree (read-only),
snapshot 2026-12-31; imported 2027-01-01. File counts exclude `.git/`.
"Selected" means imported, deduplicated to an identical file already in the
org repository, or deduplicated to another imported file; selected files are
represented in [MANIFEST.tsv](MANIFEST.tsv).

## Coverage by source folder

| Source folder | Files total | Selected | Imported | Dedup to org | Dedup internal | Excluded | Main exclusion reasons |
|---|---:|---:|---:|---:|---:|---:|---|
| `docs/` | 121 | 120 | 120 | 0 | 0 | 1 | binary PDF duplicate of the Markdown dossier |
| `knowledge/` | 50 | 7 | 6 | 0 | 1 | 43 | superseded `clean/` copies from 2026-12-24, no unique current knowledge |
| `reports/` | 61 | 61 | 61 | 0 | 0 | 0 | - |
| `research/` | 375 | 294 | 269 | 22 | 3 | 81 | 58 binary captures/builds/research artifacts; 15 raw files >400 kB; 3 pycache; 2 large raw disassembly dumps; 2 non-UTF-8 binaries; 1 runtime `.addr` |
| `scripts/` | 44 | 37 | 37 | 0 | 0 | 7 | 6 bytecode files; 1 personal PSdZData/torrent secret-stack restore helper |
| `tools/` | 19 | 8 | 8 | 0 | 0 | 11 | 5 third-party binaries/tool assets (EXE/CHM/PRG/HTML); 6 config/diagnostic files of third-party Tool32 |
| `installer/` | 44 | 24 | 14 | 10 | 0 | 20 | 9 payload binaries, keys, vendor runtimes or ZIPs; 9 pycache; 2 archives/executables/`.pub`/large generated web UI |
| `exploit/` | 157 | 50 | 45 | 4 | 1 | 107 | 57 vendored third-party pyelftools/typing_extensions files; 49 pycache; 1 recovery key-material directory |
| `repro/` | 12 | 12 | 9 | 3 | 0 | 0 | - |
| `references/` | 6,087 | 395 | 394 | 0 | 1 | 5,692 | 5,208 vendored upstream-entry-carplay files; 460 foreign-repo sources/captures/certs; 15 PSdZData files; 8 SSH host-key files; 1 raw capture >400 kB |
| root files (`README.md`, `AGENTS.md`, `.gitignore`, `.DS_Store`) | 4 | 1 | 1 | 0 | 0 | 3 | `AGENTS.md` internal instructions (contains credential/hash and internal priorities); `.gitignore`; macOS metadata |
| `extract/` | 10,822 | 0 | 0 | 0 | 0 | 10,822 | firmware / extracted root filesystems (803 MB on disk) - never published |
| `secrets/` | 31 | 0 | 0 | 0 | 0 | 31 | credentials, torrent stack, VPN config - never read into the archive |
| `images/` | 5 | 0 | 0 | 0 | 0 | 5 | binary screenshots/photos |
| `dist/` | 3 | 0 | 0 | 0 | 0 | 3 | release build artifacts (76.3 MB) |
| `carplay-en1/` | 13 | 0 | 0 | 0 | 0 | 13 | older source snapshot; current final `carplay-en1/` is already at repo root |
| `.local/` | 6 | 0 | 0 | 0 | 0 | 6 | local runtime/tool state |
| **Total** | **17,854** | **1,009** | **964** | **39** | **6** | **16,845** | |

In addition, the automotive job contributed a separate selected set:

| Source | Files total at snapshot | Selected | Imported | Deduplicated | Excluded |
|---|---:|---:|---:|---:|---:|
| `automotive/jobs/2026-12-30_f31-car26-bootstrap/` | 670 | 113 | 102 | 11 | 557 |

The job selection is intentionally an excerpt, not a full raw-evidence dump:
6 top-level reports/scripts, all 8 Markdown evidence reports, the complete
text of `2026-12-31-offline-validation/` (README, analysis reports,
h264sb-host and shim-host summaries/logs, maxFPS and QEMU summaries) and small
logs from the final 2026-12-31 runs (real-carplay-run1, audio-vmost-run1,
alsa-route-run2, wav-diag, flush-test, softdecode-bench, swomx standalone).
Large raw logs/captures, images, YUV/H.264, firmware, WAV, ZIPs and Python
bytecode were not imported. The job was being used by parallel live tests
while this snapshot was taken; the count 670 is the snapshot count.

## Why some categories are not present

- **Firmware and extracted root filesystems:** not redistributable here and
  intentionally outside the knowledge archive.
- **Credentials, keys and pairing data:** the root cleartext password, DES
  hash, DLT temporary password and derived secrets were redacted everywhere.
  `secrets/`, recovery key material, `.pub` files, SSH host keys and all
  certificate/key blobs were excluded. See [SANITIZATION.md](SANITIZATION.md).
- **Vehicle/phone identifiers:** VINs, MAC addresses, generated AirPlay
  identities, filesystem/device UUIDs, UDIDs and serial-like fields were
  redacted or excluded. Vehicle IDs in public reference pages were not
  treated as our identifiers.
- **Foreign projects:** only docs/notes/text captures are kept under
  `references/`. Full source trees, certificates and binaries remain at the
  upstream URLs listed in [references/README.md](references/README.md).
- **Generated/build artifacts:** EXE, ZIP, CHM, PRG, HTML app bundles,
  firmware, object libraries, `.so`, images, YUV/H.264 and bytecode were
  excluded. The source README and final root docs remain at the root.
- **Stale duplicates:** `knowledge/clean/` (43 files, anonymized copies from
  2026-12-24) was omitted because the current docs and reports are included
  and sanitized by this import. `knowledge/MASTER-PROMPT-DEEPSEEK-2026-12-23.txt`
  is byte-identical to `docs/contact-deepseek-master-prompt-2026-12-23.md`
  and is mapped to that file in the manifest.
- **Redundant log copies:** exact duplicates were kept once and mapped in the
  manifest (for example the job's `FINAL-REPORT-2026-12-30.md` equals
  `reports/CAR26-FLASH-RUN-2026-12-30.md`, and the offline-validation audio
  results equal `research/.../offline-tests/audio/test-results-final.txt`).

## Link caveat

Most relative Markdown links between imported working docs resolve because
`research/` mirrors the original source paths. Links to intentionally
excluded binaries, third-party source trees, `secrets/`, `extract/`, `dist/`,
`images/` or old absolute machine paths are expected not to resolve. Some
links to final files that were deduplicated point to root-level copies after
rewriting; see the manifest for the canonical mapping.
