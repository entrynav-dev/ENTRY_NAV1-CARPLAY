# Issue #1 comment intel audit - repo and attack-plan coverage (2026-12-29)

Audited: 2026-12-29 00:31 CET
Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
23 comments; last comment #23 (2026-12-28T21:57:13Z); no newer comment at
audit time.
Mirrors: [github-xander-issue-1-2026-12-28.md](../references/github-xander-issue-1-2026-12-28.md),
[raw comments JSON](../references/xander-issue1-2026-12-28-evidence/issue1-comments.json).
Plan audited: [ATTACK-PLAN-2026-12-29.md](ATTACK-PLAN-2026-12-29.md).

No public reply, comment, issue or artifact was posted. This audit and the
plan update are private-repo work only.

**Update 2026-12-29 02:55 CET:** issue #1 now has **26 comments**. Comments
24-26 arrived after this 23-comment audit and are archived in the full
[26-comment snapshot](../references/github-xander-issue-1-2026-12-29.md) and
[raw JSON](../references/xander-issue1-2026-12-29-evidence/issue1-comments.json).
They are analyzed separately in
[ISSUE1-COMMENTS-24-26-2026-12-29.md](ISSUE1-COMMENTS-24-26-2026-12-29.md)
(F-078, S68, Q-030/N-030). This audit remains the row-by-row mapping for
comments 1-23.

**Update 2026-12-29 18:31 CET:** issue #1 now has **29 comments**. Comments
27-29 and Xander's README commit `8aafe66` are archived in the
[evening snapshot](../references/github-xander-issue-1-2026-12-29-evening.md)
and analyzed in
[ISSUE1-UPDATE-2026-12-29-EVENING.md](ISSUE1-UPDATE-2026-12-29-EVENING.md).

**Update 2026-12-29 20:17 CET:** issue #1 now has **32 comments**. Comments
30-32 announce Mathis Verleye's MINI EntryNav1 CarPlay repository, archived
at
[mathis-mini-entrynav1-carplay-2026-12-29](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md)
and analyzed in
[MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md).

**Update 2026-12-29 22:57 CET:** issue #1 now has **44 comments**. Comments
33-44 (public root password, Xander's withheld 110.x progress, Casto/L5/SWE
claims, moreply hardware offer) are archived in the
[night snapshot](../references/github-xander-issue-1-2026-12-29-night.md)
and analyzed in
[ISSUE1-UPDATE-2026-12-29-NIGHT.md](ISSUE1-UPDATE-2026-12-29-NIGHT.md).

## 1. Result

All 23 comments are preserved in the issue mirror, and the substantive
technical claims are already present in the knowledge DB, reports,
references or build artifacts. No comment-based technical intel was found
completely missing from the repo.

The audit did find **plan coverage gaps** and two **structured-DB gaps**.
These were fixed:

- Plan: UART physical route was too optimistic. Comments 8/10 show the
  baseboard harness UART is the secondary MCU (MPC5668 via MAX3221E), not the
  Tegra; no async UART was found on reachable baseboard test points, and the
  Tegra UART/USB0/JTAG cross the NVIDIA VCM card-edge. R17/D2/D5 are now
  corrected.
- Plan: physical storage now names the W25Q32 SPI device (possible BCT
  source), eMMC/NAND and VCM card-edge access.
- Plan: CarPlay now records the public hardware/coding constraints: no
  Wi-Fi on the 2015 design, USB host-only, Apple MFi chip optional over I2C,
  130.008 coding read (`API_APPLE_AUTH_CHIP_ON_OFF=aktiv`, `REMOTE_HMI`, `A4A`,
  `ENABLE_SW_INFO_REQUEST`; `ENABLE_VIRTUAL_DEVICES`/`MIRRORLINK` absent), and
  the 110.x CAFD enumeration only showing `DEBUG_HCI_TRACE_EIN_AUS` among
  `DEBUG_` names. A real EntryNav1 bench and iPhone remain required.
- Plan: USB-Ethernet section now names `96-ethDLink.rules`, `startNET.sh`,
  asix gating, `HBSpeech.service` and `doExportTCPIP`.
- Plan: F1/F2 now include the 110.x CAFD check, the 130.011 coding dump and
  GoelBiju's coding/programming-session seed question.
- Plan: cemck intake now records the exact screenshots and that they may be
  emulator/UI evidence, not on-car proof.
- Plan: comment mapping now covers all comments, not only 17-23; Xander's
  disassembly offer and 110.x daily-driver/no-restore constraint are explicit.
- DB: added Xander's disassembly offer and bench-validation context to F-069;
  added Q-027/N-027 for the issue #1 testing-unit identity/recovery question;
  added S63 for this audit.

No public action was taken. The public issue still has 23 comments.

## 2. Row-by-row audit

Repository locations use finding IDs from
[FINDINGS-DB-2026-12-28.md](../knowledge/FINDINGS-DB-2026-12-28.md) and
files in this repo. "Repo: yes" means the claim is represented; "Plan:
background" means it is not an attack step but is reflected in scope,
references or variant separation.

| # | Author / date (UTC) | Key intel or ask from the comment | In repo? | In plan? | Gap / action |
| --- | --- | --- | --- | --- | --- |
| 1 | TedWu716, 2026-12-21 | 130.008.003 variant MED_US_10DF_12; 18 SWFL components incl. 00002466 AFS, 0000246D APPKERN, 0000225D EntryMedia; asks about readable appfs/Linux ABI | Yes: F-003, F-004; issue mirror; 08 data | Background/reference: Section 4 variant separation; W8 reference only | No attack-plan action; 08 data is not 26 data |
| 2 | mahmoodali-01, 2026-12-23 | 130.026.001 notes/code public; Carlinkit CPC200-CCPA receiver; simulation only, no installer | Yes: mahmoodali mirror; F-031, F-034, F-040 | CP-R5/CP-R7; W8 dev/reference; Section 4 | Repo+plan; treated as reference, not on-HU proof |
| 3 | GoelBiju, 2026-12-23 | Reddit lead about root/SSH DES password hash | Yes: F-029, F-033 | L1h (credential only after SSH/UART); D2 | Repo+plan |
| 4 | GoelBiju, 2026-12-24 | Asks whether shell root exists/passwordless | Yes: F-029; comment 6 reply | R16/L1h | Repo+plan |
| 5 | salihsavuran, 2026-12-25 | EntryNavLab QEMU F20 100.011.001; HMI components still missing; asks for sanitized file inventory | Yes: U06, F-034, F-045; reference notes | W8 CP1/CP5 dev/reference; Section 4 | Repo+background; no attack step |
| 6 | XanderSDK33, 2026-12-25 | No shell; full 1-65535 scan closed; 27 blocked; short RID probe invalid; root hash then uncracked; no async UART on reachable baseboard; debug UART/console/USB0/JTAG at card-edge; 307 kHz link; eMMC/I2S | Yes: F-025, F-029, F-033, F-036 | Section 2; R6/R7; R17/R18; D2/D5 | **Plan gap closed:** UART/card-edge caveat |
| 7 | salihsavuran, 2026-12-25 | EntryNav-Research invite; SVK/SWFL/hardware atlas; asks for sanitized teardown notes | Yes: issue mirror, F-036, entrynav references | Background; no attack action | Repo only |
| 8 | XanderSDK33, 2026-12-25 | 3-board VCM design; harness debug UART to MPC5668 via MAX3221E, not Tegra; no Wi-Fi; USB host-only; MFi chip optional over I2C; W25Q32 SPI/BCT; T20/T30; KeenLab NBT root was firmware-update/code-sign, no EntryNav PoC | Yes: F-033, F-036, F-042; hardware docs | Section 1.2 and 2; R17/R18; D2/D5; W8 CP1/CP2; W3 context | **Plan gap closed:** hardware and CarPlay constraints |
| 9 | salihsavuran, 2026-12-25 | USB host-only backup question; W25Q32 BCT/source; which storage holds Linux/HMI; read-only backup feasibility | Yes: F-036, hardware docs | R18; D5; W0.3 | **Plan gap closed:** W25Q32/storage named |
| 10 | GoelBiju, 2026-12-26 | Asks for `entrynav.prg`/seed derivation; Xander's quoted teardown: no async UART on reachable baseboard, only 307 kHz link/eMMC/I2S; console/USB0/JTAG at NVIDIA card-edge | Yes: F-033, F-036, F-042 | R17/R18; D2; F2 | **Plan gap closed:** UART route caveat |
| 11 | mahmoodali-01, 2026-12-27 | Variant/equipment differences; F48 130.026.001 sample; simulation only, no installer or credentials | Yes: F-034, F-040; mahmoodali mirror | Section 4; CP-R7 | Repo+plan |
| 12 | DjSpacies, 2026-12-28 | Live F25: F028 status works; activation gated; 10 02/41 conditions; 27 01 blocked; sessions 40/4F/04 absent | Yes: F-025, F-033 | R6/R7; F2 | Confirms current status; no gap |
| 13 | XanderSDK33, 2026-12-28 | F028 confirmed; fw-debug-mode+coding hypothesis; root hash attack matrix; alpgucuk 130.008 coding read; PSdZData 4.63.22; dongle path | Yes: F-025, F-026, F-033, F-034, F-065 | R6/R7; F1/F2; Section 1.2 | Repo+plan; hypothesis later refuted by CAFD/manager evidence |
| 14 | XanderSDK33, 2026-12-28 | Correction: HU CAFD is 00000DED, not 000009C8; 110.x CAFD_003_015_007; only DEBUG_ name seen is `DEBUG_HCI_TRACE_EIN_AUS` | Yes: F-026, F-046; CAFD-TRACE-HUTR doc | F1; Section 1.2; Section 2 | **Plan gap closed:** 110.x CAFD check explicit |
| 15 | GoelBiju, 2026-12-28 | DES hash crack successful (~USD 60); asks how field/hybrid was reached; links ulascansenturk/recon | Yes: F-029; F-045 | L1h; E1/E2; Section 2 community | Repo+plan; hash value not repeated |
| 16 | lerngaertenforchheim, 2026-12-28 | Our public cross-check (PR #3): TRACE=HUTR, F028 session 0x60 + L5, root hash solved, T20, SWFL signed not encrypted | Yes: PR #3 mirror, F-046, F-047, F-029 | Baseline; F1/F2; debug report | Repo+plan; no action |
| 17 | ulascansenturk, 2026-12-28 | 130.011.001 U09; HWEL/BTLD/CAFD; 21 SVK; 27 01 blocked; only F190/F18A/F18C/F150/F101 answer; offers coding dump of TRACE + REMOTE_HMI/A4A/API_APPLE_AUTH_CHIP_ON_OFF | Yes: F-064, U09; raw data | Section 2 community; F1; comment mapping | **Plan gap closed:** U09 detail/coding offer explicit |
| 18 | GoelBiju, 2026-12-28 | Asks whether coding/programming session yields 27 seed; whether coding enables debug; password test once shell exists | Yes: F-025, F-065 | F1/F2; L1h | **Plan gap closed:** seed question explicit in F2 |
| 19 | XanderSDK33, 2026-12-28 | Confirms TRACE/HUTR, F028, T20, SWFL; 110.x unit is only 110.x in hand; will measure NCD/RCM/debug-manager graph; online AOS only L5 signer; orphan-unit claim | Yes: F-065, F-067; update report | F2; R18; debug report; comments mapping | Repo+plan; orphan claim corrected in F-067 |
| 20 | XanderSDK33, 2026-12-28 | 96-ethDLink/startNET -> usbDLink0 192.0.2.2; asix only with TRACE=01; debug hardcodes asix/sshd/22; hybrid = 3490/3804/3806 + 13 DSI highs; no 22; Speech 48925 = HBSpeech.service root, `system`, CHBJobExecutor::execute/doExportTCPIP; asks for usbDLink0 test | Yes: F-066; 26-asset verification; debug report | Section 2; R14; E1-E4 | **Plan gap closed:** rules/startNET/asix/HBSpeech names explicit |
| 21 | cemck, 2026-12-28 | Experimental USB-stick exploit + emulator/frontend/UI hooks; asks for restorable donor unit; screenshots: Multimedia > AUX front > Apple CarPlay, Apple CarPlay menu (Pair demo iPhone/CarPlay settings/Check USB iPhone), color-bar pattern | Yes: F-068; comment21 attachments | C1-C3; CP1; CP-R6 | **Plan gap closed:** screenshot/emulator-vs-car distinction explicit |
| 22 | lerngaertenforchheim, 2026-12-28 | Public request to cemck; "We have a testing unit" | Yes: issue mirror; update report; **gap fixed:** Q-027/N-027 | W0.1; G0; inputs | **DB/plan gap closed:** testing-unit recovery question now structured |
| 23 | XanderSDK33, 2026-12-28 | Four questions (entry point: signed SWUP / unsigned kisurecovery / parser bug; branch scope; recovery story; sharing); offers full 110.x/130.x update/recovery/debug/firewall disassembly; 110.x daily driver has no restore path; calls our bench unit right first validator | Yes: F-069, S61; update report; **gap fixed:** disassembly offer added to F-069 | W3 S1-S6; C1; W0.1; Section 9 | **Plan/DB gap closed:** disassembly offer and validation context |

## 3. Superseded or corrected claims in the comments

These are already handled; do not treat the older statements as current:

- Comment 13's hypothesis that a CAFD coding flag activates full debug mode
  is not supported by our asset analysis: TRACE/HUTR only selects field vs
  hybrid; the debug switch and setuid manager remain separate. See F-026,
  F-046, F-067, F-070 and the debug-mode report.
- Comments 6 and 13 had the root hash uncracked; comment 15 reports a
  successful independent crack. Our 130.026.001 credential is verified in
  F-029. The credential is still not an entry vector by itself.
- Comment 19 called `fw-debug-mode.service` an orphan unit; our 130.026.001
  EVFS contains the `multi-user.target.wants` symlink (F-067), consistent
  with Xander's own caveat that his extractor dropped symlinks.
- Comment 12 described F028 as session-gated; our gateway analysis pins the
  start branch to session 0x60 plus SecurityAccess level 0x15 (F-025). Both
  agree the start is blocked without BMW signing access.
- Comment 23's `kisurecovery` finding is confirmed statically (imports,
  command string, root trigger units) but unsigned USB reachability and
  filename control remain unproven (F-069, S61).
- The 08 HFS+ chain proving root-helper execution must not be read as a 26
  result, and the v7 white screen is an HBMost service failure, not root
  (R1/R2; F-007, F-020).

## 4. Repo gaps fixed in this audit

1. **F-069 knowledge record:** added Xander's full 110.x/130.x
   update/recovery/debug/firewall disassembly offer, his daily-driver/no-restore
   constraint, the bench-unit validation context and PR #3 merge state. The
   update report already had this; the structured finding now matches it.
2. **Testing unit:** added Q-027 (is the issue #1 testing unit separate and
   restorable, what HW/SW and which full NAND dump/reflash path?) and N-027
   (confirm before any bench write test; otherwise restrict to offline and
   read-only work).
3. **Audit source:** added S63 pointing to this report.

No other structured-DB gap was found. In particular, the hardware/no-UART
findings (F-033/F-036), HBSpeech/doExportTCPIP (F-066), cemck screenshots
(F-068), 130.011 data point (F-064) and the 08 HFS+ root-helper versus
delivery failure (F-005-F-018, F-063) were already recorded.

## 5. Plan gaps fixed in this audit

- Section 1.2: CarPlay hardware/coding constraints and the "real bench +
  iPhone required" rule.
- Section 2: community cross-check bullet (comments 12, 13, 14, 15, 17, 19)
  and hardware-teardown bullet (comments 8-10).
- Section 3: R14 now names `HBSpeech.service` and `doExportTCPIP`; R17/R18
  carry the UART-to-MCU/card-edge and W25Q32/eMMC/NAND constraints.
- W1/W3/W4/W5/W6/W7/W8: explicit comment-derived details in E1/E2, F1/F2,
  C1, D2/D5, CP1/CP2; Xander's disassembly offer and the KeenLab NBT
  firmware-update context in W3.
- Section 6: comment mapping now covers all 23 comments, with grouped rows
  for comments 1-16 and detailed rows for 17-23.
- Section 9: added community data requests (110.x NCD/RCM/debug measurements,
  110.x/130.x disassembly comparison, 130.011 coding dump) and CarPlay
  hardware/coding verification.

## 6. What the comments do not settle

- Whether the testing unit is separate/restorable and has a working recovery
  path.
- Whether cemck's exploit is signed-SWUP, unsigned-recovery or parser-based,
  its branch scope, privilege level and recovery path.
- Whether a coding/programming session exposes a 27 seed and whether genuine
  online ISTA/AOS will sign F028 start.
- Whether `usbDLink0` exposes live listeners on the 13 DSI high ports,
  especially Speech 48925, and whether any DSI input reaches `system()`.
- Whether the 130.011 coding dump or Xander's 110.x measurements reveal any
  debug/CarPlay parameter; current evidence says no debug/SSH coding flag.
- Whether the Apple MFi chip is populated and usable on 26, and whether a
  real CarPlay session can be completed on a real EntryNav1.

## 7. Next steps after this audit

- Keep the plan and DB as the working sources; no public post was made.
- Ask the user only for the open inputs in Section 9 of the plan, especially
  the testing-unit/recovery answer and the 08 HFS+ artifact or 26 kernel
  symbol data.
- Continue offline chunks: CP1/CP2, K1/K2, S1/S2, E2 and F1.
- If a public update is later approved, use only public-safe facts; do not
  post credentials, keys, VINs, internal addresses, exploit payloads or the
  private plan text.
