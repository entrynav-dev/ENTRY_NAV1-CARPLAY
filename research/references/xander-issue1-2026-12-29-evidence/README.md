# Xander issue #1 comments 24-26 - private evidence (2026-12-29)

Source:
<https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1>

Captured 2026-12-29 02:55 CET (01:55 UTC); 26 comments at capture.
Previous mirror: `references/github-xander-issue-1-2026-12-28.md` (23
comments). Public GitHub content; mirrored privately for analysis. No new
public post, comment or edit was made by this project.

**Later snapshot:** comments 27-29 arrived after this capture; they are
archived in
[`references/xander-issue1-2026-12-29-evening-evidence`](../xander-issue1-2026-12-29-evening-evidence/README.md)
and analyzed in
[`reports/ISSUE1-UPDATE-2026-12-29-EVENING.md`](../../reports/ISSUE1-UPDATE-2026-12-29-EVENING.md).

Analysis:
[`reports/ISSUE1-COMMENTS-24-26-2026-12-29.md`](../../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md).
Readable full snapshot:
[`references/github-xander-issue-1-2026-12-29.md`](../github-xander-issue-1-2026-12-29.md).

## New comments since the 23-comment snapshot

- Comment 24, `8168664441`, TedWu716, 2026-12-29T00:06:44Z:
  compares his US F30 non-nav 19F8 (130.008.003) with the F20 non-nav 19F7
  record; 16 F20 SWFL IDs/revisions match, with extras 2467 and 2469 at
  130.008.003. His local 00001ABA sequence lists 21 IDs but the car reports
  18; absent are 225E, 2468 and 268D. He asks whether Xander's F31 has both
  225D and 225E, and which package supplies HmiMain3D on a non-nav 130.008
  unit (his has 225D and 245B). He reports a Windows synthetic session
  replay, no head-unit or live-iPhone test, and offers the 18-row version
  table and test sequence.
- Comment 25, `8168788717`, DjSpacies, 2026-12-29T00:12:02Z:
  live on-car read on a 130.026.001 F25 X3 HU_ENTRYNAV, CAFD
  `00000DED-003.015.041`, BimmerCode expert NCD coding. TRACE/HUTR byte at
  `0x30040B` read `0x00`; coded to `0x01` with clean readback and reboot,
  normal NCD, no security access. Other reported values: REMOTE_HMI=01,
  A4A=01, API_APPLE_AUTH_CHIP_ON_OFF=01, TERMINAL_UI=00,
  ENABLE_SW_INFO_REQUEST=01; ENABLE_VIRTUAL_DEVICES and MIRRORLINK absent.
  A DUB-E100 (2001:3c05) is ordered for a first live usbDLink0 bind test at
  192.0.2.2 (3490/3804/3806/48925). Asks GoelBiju about the root hash.
- Comment 26, `8169684020`, GoelBiju, 2026-12-29T00:52:19Z:
  agrees to share the root hash once an entry path exists, via a throwaway
  address/email. No hash, email or address is posted.

The new comments contain no attachments, binaries, keys or car-specific
identifiers beyond the public coding values above.

## Files

| File | Purpose |
| --- | --- |
| `issue1.json` | Raw GitHub API issue metadata at capture (26 comments; updated 2026-12-29T00:54:01Z) |
| `issue1-comments.json` | Raw GitHub API array of all 26 comments (bodies, authors, IDs, timestamps, URLs) |
| `SHA256SUMS.txt` | SHA-256 checksums for this directory's files |

The full readable 26-comment mirror is
`references/github-xander-issue-1-2026-12-29.md`; the earlier 23-comment
mirror and its evidence directory are unchanged.
