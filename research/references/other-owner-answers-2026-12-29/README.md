# Answers from Tony's 08 field car - private archive (2026-12-29)

Source: files supplied by the project owner from their Downloads folder on
2026-12-29. Both files here are byte-for-byte copies.

| File | SHA-256 |
| --- | --- |
| `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` (first 72-ID answers) | `f8eff76ec7b47d7bb658d47cbb49846bfcb38552228786f455ff4e2752635ff7` |
| `ANSWERS-REMAINING-TONY-2026-12-29.md` (follow-up, T-01..T-20 + manifest) | `db85773d2876c8916f464878b1645abce08b00d44e9f9e7c58e7504045ac6f0e` |

## Who answered

- **Owner:** Tony on Reddit owns the 130.008.003 ("08") field car. XanderSDK33
  owns the 110.x F31, not this car.
- **Answering party:** the 08 side's AI operator/assistant, working from
  Tony's logs/artifacts within Tony's workspace. It is not Tony, not Xander,
  not the 26 project and not the issue #1 comment-22 testing unit.
- Evidence cutoff of the follow-up: 2026-12-28 19:25 CST =
  2026-12-29 01:25 UTC.
- Scope: 08 field car only. `[X]`/`[BENCH]`/cemck items were redirected and
  remain open.

## Approval and transfer status

**APPROVAL REPORTED / TRANSFER NOT RECEIVED (2026-12-29 03:35 CET).** The
project lead reported at about 03:05 CET that Tony's approval for everything
has been obtained. No files, archive or transfer link arrived with that
statement; the manifest remains 213 files / 196,059,720 bytes with
`transfer=pending owner approval`, and the corrected 72-ID file is still
absent. The approval is recorded in
[TONY-BUNDLE-STATUS-2026-12-29.md](../../reports/TONY-BUNDLE-STATUS-2026-12-29.md).
Do not mark an individual file received until its bytes and hash are checked.

## Important corrections in the follow-up

1. **The first 72-ID answer file in this archive is the earlier defective
   copy** (HF-01 was truncated; SHA-256 `f8eff76e…`). The correct current
   72-ID file has SHA-256
   `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8` and has
   the fixed HF-01 plus an NCD addendum. The corrected 72-ID file has **not**
   been received or archived here yet.
2. **Installed 008 `hfsplus.ko` is NOT the `f5eab534…` reference.** The
   installed module is `file_00486.bin`, SHA-256
   `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`
   (build strings `TEGRA_J16064A-2016-02-10_17-37-20`). `f5eab534…` is the lab
   reference used by the offline validators (build strings
   `TEGRA_R19064A-2019-02-07_09-41-02`). Their `.text` is identical
   (`8efbea6f…e02b8f2`); only 22 bytes in two `.rodata.str1.4` source-path
   strings differ. The 26 module in our AFS is `f5eab534…`, so it matches the
   08 lab reference, not the installed 08 file byte-for-byte.

## Post-cutoff NCD note

A real E-Sys NCD read from the 08 car (2026-12-05, 2,590 bytes, SHA-256
`32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`, CAFD
`00000DED_003_015_028`) shows TRACE/HUTR = `0x00` (plain field). The raw NCD
and E-Sys logs contain vehicle identifiers and are not yet transferred;
transfer/redaction conditions still need to be confirmed.

## Privacy and handling

- The answer texts contain no VIN, serials, passwords/hashes, private keys,
  tokens or customer data; local pattern checks found none.
- They do contain sensitive 08 exploit material (ROP/kernel addresses, image
  and script hashes, build paths, field commands). This archive is private
  only; do not publish or redistribute.
- The manifest flags files needing sanitization: USB write logs contain a
  local username/USB serial; firewall/field logs contain local network data;
  raw NCD/E-Sys logs contain vehicle identifiers. Sanitized copies would have
  different SHA-256 values and a new manifest.
- Sharing terms (proposed; approval reported, transfer pending): private research/26-port
  reference only, no redistribution or commercial use, attribution, per-file
  owner approval, deletion on request, no credentials/private keys, no rights
  to proprietary BMW/Marelli firmware.
- No public post was made.

## Related private files

- [Follow-up answers analysis and HFS+ status](../../reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md)
- [First answers analysis and 26 HFS+ gap report](../../reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md)
- [Remaining asks for Tony](../../reports/REMAINING-ASKS-TONY-2026-12-29.md)
- [Questions file](../../reports/QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md)
- [Attack plan](../../reports/ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../../knowledge/FINDINGS-DB-2026-12-28.md)
- [Server handoff for the PSdZData comparison on the 26 car](../../docs/00_SERVER-UEBERGABE-2026-12-29.md)
- [Issue #1 comments 24-26 update (today's other new information)](../../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md)
- [Bundle status, script reproduction and root-helper/shell answer](../../reports/TONY-BUNDLE-STATUS-2026-12-29.md)
- [Reproduction/intake and field-monitor harness](../../repro/tony_hfsplus/README.md)
