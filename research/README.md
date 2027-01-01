# CarPlay knowledge base (curated working archive)

This directory is the curated knowledge base taken from the active working
repository `carplay-f31-entrynav` on 2027-01-01. It mirrors that repository's
working tree as of 2026-12-31, including the then-uncommitted `README.md`
changes, but only the selected text and source material. The active
repository was read only; no file in it was changed.

The authoritative final code and the current summary remain at the repository
root: [README](../README.md), [docs/AUDIO.md](../docs/AUDIO.md),
[docs/TEST-STATUS.md](../docs/TEST-STATUS.md),
[docs/SOFTWARE-DECODER.md](../docs/SOFTWARE-DECODER.md),
[docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md),
[docs/REPRODUCE.md](../docs/REPRODUCE.md), [decoder/](../decoder/README.md),
[ssh-install/](../ssh-install/README.md) and [installer/](../installer/README.md).
The final framed decoder, maxFPS patch, explicit audio bridge and SSH
installer already live in those root directories.

## Start here

- [README-SOURCE.md](README-SOURCE.md) - working README of the source
  repository, with credentials redacted.
- [knowledge/FINDINGS-DB-2026-12-28.md](knowledge/FINDINGS-DB-2026-12-28.md)
  and [FINDINGS-DB-2026-12-28.json](knowledge/FINDINGS-DB-2026-12-28.json) -
  structured findings database (findings, sources, open questions, next steps).
- [knowledge/ALLES-2026-12-23.md](knowledge/ALLES-2026-12-23.md) - full
  knowledge snapshot from 2026-12-23 (ENET, root/SSH, F028, FLIC, hardware).
- [reports/](reports/) - complete report corpus, 61 reports through 2026-12-31.
  The latest 130.026.001 software-decoder work is documented in
  [CAR26-CARPLAY-130-SWDECODE-2026-12-31.md](reports/CAR26-CARPLAY-130-SWDECODE-2026-12-31.md),
  [CAR26-CARPLAY-130-PATCH-2026-12-30.md](reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md),
  [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](reports/CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md),
  [CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](reports/CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md),
  [CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md](reports/CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md)
  and [CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md](reports/CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md).
- [research/](research/) - historical research: Ghidra/decompile logs, small
  test logs, helper sources, patch scripts and notes.
- [evidence/automotive-job-2026-12-30_f31-car26-bootstrap/](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/)
  - selected evidence and reports from the 2026-12-30 bootstrap job. Start
  with the [offline-validation README](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/README.md),
  the [audio-quality report](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/audio-quality/REPORT.md)
  and the [artifact review](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/analysis/artifact-REPORT2.md).
- [references/](references/) - reference texts and the source catalogue
  [references/README.md](references/README.md) with upstream URLs, commits and
  licenses. External source trees, certificates and binaries are not vendored.

## Audio focus status

The final assessment is [docs/AUDIO.md](../docs/AUDIO.md). In short: as of
2026-12-31 there is no offline-proven, live-capable audio-focus trigger and no
focus helper was built. The identified path is the AudioProcess DSI interface
`AudioManagement.DMMAudioManagement`; the NavEntryController proxy method IDs
are 2 = RequestFocus, 4 = MakeAudible, 3 = ReleaseFocus with payload
`[source:i32][sink:i32]`. Candidate enum values `eSRC_A4A_ENT1=90 (0x5a)` and
`eSNK_SPEAKERS=3` are not live-validated. Transport, component/service IDs,
serialization, import parameters and the ConnectionIdTable entry remain open;
the HMI has no plugin audio API. The direct Evo bridge is a physical
diagnostic path and does not create volume binding. The volume solution is
not finished.

Supporting archive material:
[audio-route-REPORT3.md](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/analysis/audio-route-REPORT3.md),
[audio-route-REPORT2.md](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/analysis/audio-route-REPORT2.md),
[audio-quality/REPORT.md](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/audio-quality/REPORT.md)
and the final `docs/AUDIO.md` above.

## Archive layout

| Path | Contents |
|---|---|
| `docs/` | 120 historical working documents from `docs/` (the binary PDF duplicate of the dossier is not included). |
| `knowledge/` | 7 stored top-level files: findings DB (Markdown + JSON), full snapshot, CAFD/HUTR trace, sanitization script, README and the late-arriving 2026-12-31 audio-routing issue note. The eighth selected file (master prompt) is byte-identical to `docs/contact-deepseek-master-prompt-2026-12-23.md` and is mapped there. The older `knowledge/clean/` copies were omitted as superseded duplicates. |
| `reports/` | All 61 reports from `reports/`, including archive reports. |
| `research/` | 269 stored files from source `research/` (294 selected; 22 were already present identically at root and 3 are duplicates mapped to kept copies): notes, decompilation output, helper sources, tests, logs and patch scripts. |
| `scripts/` | 37 shell/Python/Markdown sources from source `scripts/`. |
| `installer/` | 14 stored installer-related text/source files (24 selected; 10 identical files already in the root `installer/` are not duplicated). |
| `exploit/` | 45 stored exploit/test/report text files (50 selected; 4 identical files already at root and 1 internal duplicate); vendored pyelftools and recovery key material are excluded. |
| `repro/` | 9 stored text files (12 selected; three identical copies already in the root tree are referenced from the manifest only). |
| `tools/` | 8 text/source files (Tool32 README, automation, LZMA helper); third-party executables, CHM/HTML/PRG and configs are excluded. |
| `references/` | 394 stored curated notes/docs/captures from source `references/` (395 selected; one duplicate mapped); matching text files only. |
| `evidence/` | 102 stored selected job reports, test summaries and small logs from `automotive/jobs/2026-12-30_f31-car26-bootstrap/` (113 selected; 11 duplicates mapped). |
| `README-SOURCE.md` | Snapshot of the source repository README (2026-12-31 working tree), sanitized. |
| `MANIFEST.tsv` | Per-file import manifest: source path, repo path or dedupe target, SHA-256 of the stored file, sizes, redaction counts. Source-side pre-redaction hashes are deliberately not published. |
| `EXCLUSIONS.md` | Coverage table and exclusion reasons for the whole source repository. |
| `SANITIZATION.md` | Redaction rules and the publication scan summary. |

## Counts and integrity

- Curated archive payload: **1,067 imported files, 12,837,097 bytes**
  (12.84 MB), plus this README, `SANITIZATION.md`, `EXCLUSIONS.md` and
  `MANIFEST.tsv` (1,071 files, 13.25 MB in total). The stored files are UTF-8
  text; no firmware, binaries, certificates, private keys or build artifacts
  were imported.
- Manifest rows: **1,123** = 1,067 imported + 39 already present identically
  in the org repository (mapped to their root paths) + 17 duplicates of
  another imported file (mapped to the kept copy). 1,010 selected source-repo
  files plus 113 selected automotive-job files.
- The paths under `research/` are mirrored from the source repository, so
  relative links between imported docs mostly keep working. A Markdown link
  check found 1,491 resolving links and 29 links in 12 files that needed
  rewriting to their new archive or root-code target. Of the remaining 97
  unresolved link targets, all point to material deliberately outside this
  archive (40 binary/image captures, 32 foreign-source/doc files, 17 foreign
  repo tool/test files, 3 excluded private/binary trees, 2 raw job evidence
  helpers, 1 recovery key, 1 raw JSON evidence, 1 external sibling repo);
  80 further links were already broken in the source snapshot. Some historical
  notes refer to the final code under root `installer/`, `exploit/` or
  `repro/` where an identical research copy was deduplicated; use the root
  paths.

## Publication notes

- The archive intentionally excludes `extract/` (firmware rootfs, 803 MB),
  `secrets/`, `dist/`, `images/`, `.local/`, all raw binary captures and the
  vendored/upstream source trees under `references/`.
- The root [SECURITY.md](../SECURITY.md) and [NOTICE.md](../NOTICE.md) were
  updated only to describe this curated archive; the final technical docs
  under `docs/` and the final source were not replaced by historical text.
- The source repository was not modified. The final state is reflected in
  this repository's root [README](../README.md) and [docs/AUDIO.md](../docs/AUDIO.md).
