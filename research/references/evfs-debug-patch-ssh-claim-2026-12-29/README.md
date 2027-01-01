# EVFS debug_mode_manager patch + UDS flash + SSH root claim (2026-12-29)

Private evidence of a **community report** shown via screen share in a
WhatsApp group video call. Received in this session on 2026-12-29 at about
23:21-23:22 CET as three screenshots. The raw screenshots include personal
UI data (participant names, a phone number and, in the third image, a
desktop notification); they are private-repository evidence and must never
be published. No public post, contact or external action was made.

The project owner also supplied second-hand context on the operator's
toolchain at about 23:32 CET: an "NBT Evo reverse engineering" GitHub
project, E-Sys rejection, a direct connection by the operator's DeepSeek
assistant and use of PSdZData. This is preserved separately in
`USER-CONTEXT.md`; it is unverified and does not name an exact repository.

## Files

| File | Purpose |
| --- | --- |
| `screenshot-2026-12-29-2320-58.webp` | Raw screenshot 23:20:58; SHA-256 `2d14dfee2def8e1dc255e5b620c398b7dcf9d694560a239afbca59f76350524c`; contains chat/call UI identifiers |
| `screenshot-2026-12-29-2321-02.webp` | Raw screenshot 23:21:02; SHA-256 `a63602fd7cbfb72197cdab0e7ca94b7e365b2e29273148cca29fd8975c25d5da`; contains chat/call UI identifiers |
| `screenshot-2026-12-29-2322-01.webp` | Raw screenshot 23:22:01; SHA-256 `3017eec0219b084ce583008220ef54080d2f7d0f9ce2b667a925d5d3d2be8f6b`; full desktop, contains participant/chat identifiers, phone numbers and a notification |
| `visible-report-2320-58.png` | Technical-text-only crop of screenshot 23:20:58 (no chat/call identifiers) |
| `visible-report-2321-02.png` | Technical-text-only crop of screenshot 23:21:02 (no chat/call identifiers) |
| `visible-report-2322-01.png` | Technical-text-only crop of screenshot 23:22:01 (no chat/call identifiers; begins at "rebooted once after the patch...", ends at "Verified live:") |
| `USER-CONTEXT.md` | Project owner's 23:32 CET statement on the operator toolchain (NBT Evo GitHub, E-Sys rejection, DeepSeek direct connection, PSdZData), with normalized reading and caveats |
| `GITHUB-REPO-SEARCH-2026-12-29.md` | Quick repository-search check for the "NBT Evo reverse engineering" reference; no exact matching project identified |
| `TRANSCRIPT.md` | Verbatim visible report text and observations |
| `SHA256SUMS.txt` | SHA-256 checksums for this directory's files |

## Claim in one paragraph

The report states that an operator patched EVFS
`debug_mode_manager-3.9.0` at `0xAC20` (`f0 4f 2d e9 95 de 4d e2` ->
`00 00 a0 e3 1e ff 2f e1`, i.e. `mov r0,#0; bx lr`), forcing
`check_debug_mode()` to return debug; rebuilt the EVFS UBIFS node/CRC, UBI
image and LZMA SWFL; flashed it via a "captured EntryNav1 UDS flash
sequence" (about 1,238 s); and after reboot found SSH 22 and DLT 3490 open
and root login confirmed (`uid=0(root)`, kernel
`3.1.10-WR3.0.2ax_standard`). The report also shows a transient earlier
reset (IP 0.0.0.0, session 81 82, possible sshd crash/kernel issue during
the "legacy handshake" or bench sleep), and says the HU rebooted once after
the patch and SSH came back, so the debug selection persisted. It states
`CheckMemory` returned `71 01 02 02 01` because the stock SWE descriptor
was preserved. The third screenshot (23:22:01) makes the "HU also rebooted
once after the patch and SSH came back, confirming the debug selection
persisted" sentence and the "Success - SSH is open on the ENET interface and
root login works" line clearly visible; it adds no new technical artifact.

## Assessment

- **Patch mechanics are locally corroborated on our 26 EVFS:**
  `extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0`
  (SHA-256 `85d94a...09fc4`) contains the exact eight-byte old sequence at
  virtual address `0xAC20` (file offset `0x2C20`); that address is
  `DebugModeManager::check_debug_mode()`. The proposed new bytes disassemble
  to `mov r0,#0; bx lr`. In `main`'s `automatic` path (0xD190) a return
  value 0 takes the debug branch: it enables sshd and invokes the debug
  ASIX/Edimax/rules/debug-mode setup. The same old bytes exist in the
  130.016.001 copy. Details and disassembly excerpts:
  [`reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md`](../../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md).
- **The full chain is NOT independently verified.** The screenshots are a
  report text in a group-call screen share, not a terminal capture or signed
  log. No unit/branch, artifacts, hashes, commands, flash file, signature
  handling or recovery path are visible. The unit may be 110.x or 130.x;
  identity is not established. The report does not prove the flash was
  unsigned or that signing was bypassed; it only says the "stock SWE
  descriptor was preserved" and `CheckMemory` returned a positive-looking
  response. How the modified EVFS passed update/flash verification is the
  central open question.
- **Toolchain context (project owner, ~23:32 CET) is second-hand and
  unverified.** It says the operator based the work on an "NBT Evo reverse
  engineering" GitHub project, E-Sys rejected something, he then had his
  DeepSeek assistant connect directly to the unit, and he used PSdZData
  ("psdza data"). Exact repository/commit, E-Sys error/stage, transport,
  UDS session/security and PSdZData role are unspecified. This suggests how
  E-Sys's client-side checks were avoided, but does **not** explain or prove
  how ECU-side SWE/signature validation was satisfied or bypassed. See
  `USER-CONTEXT.md` and F-088.
- **Safety:** this is a **persistent, invasive firmware modification and
  UDS flash**, not a memory exploit. It reportedly bricked one community
  device in a related SWFL-mod chat earlier the same night (F-086), and this
  report itself notes a transient reset/possible sshd crash. No flash or
  SWFL modification on 26 or 08. Bench, full backup, and rehearsed recovery
  are mandatory first.

## Context

- Earlier same night, a private chat (F-086) reported someone got SSH open
  via a "swfl mod trick" using "the hash" and bricked his device. This new
  report is a **successful-looking EVFS/SWFL modification** with patch bytes
  that match our binary; the two may be related, but the evidence does not
  prove same person, same method or same unit.
- Night issue #1 comments (F-085) included unverified claims about SWE
  Creator/ESYS signing of SWFL/BTLD/SWFK and an unverified L5 signing key.
  This report does not mention a key or signature method.
- Our F-038: SWE XMLs are RSA-1024/MD5 signed, not encrypted; signed packages
  normally cannot simply be modified. A modified EVFS being flashed and
  booting with "stock SWE descriptor preserved" would need an explanation
  (verification bypass, an accepting flash path, or other). Unproven here.
- The third screenshot (23:22:01) shows the same report at a slightly
  different scroll position, including the persistence sentence and the
  "Success" line. Its top and the content after "Verified live:" are cut
  off. It is a full-desktop capture with call and notification UI; only the
  technical-text crop is suitable for quotation.
- Quick GitHub repository search (23:35-23:40 CET) found no exact "NBT Evo
  reverse engineering" repository describing this EVFS method. Xander's
  EntryNav1 repository is the closest technical content (`debug_mode_manager`,
  SWFL, PSdZData) but reports no code execution and is not NBT Evo; see
  `GITHUB-REPO-SEARCH-2026-12-29.md`.

## Handling

- Raw screenshots contain personal identifiers (chat/call UI): private only.
  Use `visible-report-*.png` or `TRANSCRIPT.md` for technical quotation.
- Do not contact participants or post publicly.
- Details to request privately: unit/branch/HW-SW, exact SWFL ID and hashes,
  EVFS before/after image, patch diff, UBIFS/UBI/LZMA/SWE rebuild steps, UDS
  flash sequence/services/security, how the SWE descriptor/signature was
  preserved, `CheckMemory` request/response, SSH/DLT logs, brick/reset
  history, backup/recovery state, FIS/DTC state. For the user-supplied
  context also ask for: exact GitHub repo/commit, E-Sys version and exact
  error/stage, how the direct DeepSeek/UDS connection was established,
  whether an E-Sys trace was replayed, and which PSdZData version/files were
  used.
