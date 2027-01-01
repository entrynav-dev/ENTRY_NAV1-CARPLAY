# Xander issue #1 comments 46-49 - private evidence (2026-12-30 afternoon)

Source:
<https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1>

Captured 2026-12-30 15:00 CET (14:00 UTC); **49 comments** at capture.
Previous archive:
`references/github-xander-issue-1-2026-12-30-early.md` (45 comments).
Public GitHub content; mirrored privately. No public reply, comment or edit
was made by this project.

Analysis:
[`reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md`](../../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).
Full readable snapshot:
[`references/github-xander-issue-1-2026-12-30-afternoon.md`](../github-xander-issue-1-2026-12-30-afternoon.md).

## New comments since the 45-comment snapshot

- **46** `SirNumb`, 2026-12-30T12:57:29Z: ESP32 USB gadget probe on an
  EntryNav1 in field and hybrid mode. Of 27 spoofed profiles, only SMSC LAN9512
  (`0424:EC00`), Prolific PL2303 (`067B:2303`) and CDC-ACM (`303A:4004`)
  bound; ASIX AX88772B (`0B95:772B`) and D-Link DUB-E100 (`2001:3C05`) mounted
  but `asix.ko` never bound, with no vendor/MII/EEPROM requests, no RX frames
  and all scanned ports timing out. Asks whether ASIX requires full debug mode
  and whether the other bound drivers are useful.
- **47** `SirNumb`, 13:40:12Z: "Shoutout to u/ClassicLawReader they managed to
  get ssh working on a car"; links <https://github.com/BimmerSLO/entrynav1>.
- **48** `Eigirdas`, 13:40:34Z: says he found the promising
  `BimmerSLO/entrynav1` repository and is still updating his PSdZData; willing
  to try it.
- **49** `GoelBiju`, 13:55:49Z (edited 13:59:31Z): credits BimmerSLO and says
  he iterated with BimmerSLO and lerngaertenforchheim the past night. Says the
  current working method is **EVFS patching which requires flashing**, is
  specific at the moment to `130.026.001`, and the plan is to make it
  firmware-agnostic. Links <https://github.com/GoelBiju/entrynav-research>
  and asks Xander whether his proposed chain is different.

All comments 1-45 are unchanged (IDs, bodies, timestamps). Issue metadata:
49 comments, updated 2026-12-30T13:59:31Z. Xander's repository HEAD was still
`8aafe66c25a29d11a530e66db30fdc8050e59f75` at the 15:00 CET check.

## New external repositories archived

- `references/bimmerslo-entrynav1-2026-12-30/` - `BimmerSLO/entrynav1`,
  commit `caa2486a11f9ec775bca61a0a8cc1353c7fa0dbc13dc1699736e519076094716`,
  MIT license, 25 files. EntryNav1 EVFS patch/SSH tooling for three
  `SWFL_00002465` versions; only `130_026_001` bench-verified; public release
  `v1.0.0` binaries were not downloaded. Provenance and checksums in that
  directory.
- `references/goelbiju-entrynav-research-2026-12-30/` - `GoelBiju/entrynav-research`,
  commit `a098347164462dda05c4380d202d465feee60126`, no license, 34 files.
  Public research synthesis and offline tools; reports two developer units,
  coding/SVK side effects and open stock-restore/SVK questions. Provenance and
  checksums in that directory.

## Files

| File | Purpose |
| --- | --- |
| `issue1.json` | Raw GitHub API issue metadata (49 comments, updated 2026-12-30T13:59:31Z) |
| `issue1-comments.json` | Raw GitHub API array of all 49 comments |
| `README.md` | This provenance note |
| `SHA256SUMS.txt` | SHA-256 checksums for this directory's files |
