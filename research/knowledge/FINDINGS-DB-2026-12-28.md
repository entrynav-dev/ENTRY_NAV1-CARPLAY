# Findings database - F31 EntryNav 1 (2026-12-28)

Generated from `FINDINGS-DB-2026-12-28.json`. This is a compact index; the JSON is the data basis.

Scope: EntryNav 1 root/SSH research, field firmware 130.008.003, supported installer target 130.026.001, the public Xander issue #1, and the separation of 08/26 into two cars and two variants.

No passwords, keys or tokens are stored here.

## Two cars, two variants

| | 08 field car | 26 owner car |
| --- | --- | --- |
| Software | 130.008.003 | 130.026.001 |
| Role | field/test car | owner car, installer target |
| Root path | HFS+ workqueue on this kernel | HUTR 01 + DLT 3490 + SSH (gated installer) |
| Installer 0.10.0 | outside supported profile | supported profile, not hardware-accepted |
| CarPlay | native/ported stack needed | installer path |
| Plan | 08 HFS+ / native work | docs/26-LOW-RISK-TESTPLAN-2026-12-28.md |

The two cars are not interchangeable. Do not cross-use sticks, images, installers or addresses. The project priority remains 08 first; the 26 plan is preparation only.

## Project decisions

- An MMI box and a head-unit swap are absolutely excluded from consideration.
- Two different cars and two different variants (2026-12-28): 08 is the 130.008.003 field car with the HFS+ workqueue root route and a native/ported CarPlay path; 26 is the 130.026.001 owner car and installer target with HUTR 01, DLT 3490 and SSH. Never cross-use sticks, images, installers or addresses. The verification priority remains 08 first; the 26 low-risk plan is preparation only.
- Current priority (2026-12-28): first bring access (root/SSH) and CarPlay to the 130.008.003 field car; the 130.026.001 F31 comes afterwards. The installer remains the long-term product; 130.008.003 needs a native or ported CarPlay path because no OEM activation exists.
- Do not post internal exploit or credential details in public issues.

## Public GitHub audit (Xander, 2026-12-28)

- Full audit: [XANDER-GITHUB-ABGLEICH-2026-12-28.md](../reports/XANDER-GITHUB-ABGLEICH-2026-12-28.md).
- Xander's README is a 110.x report last changed 2026-12-25; issue #1 now has 23 comments (seven new comments after our reply, and comment 15 was edited again at 17:45 UTC), issue #2 has 2. Our 26 car is a different image (130.026.001).
- Hard corrections: T20/Tegra 2 evidence contradicted the 2026-12-25 README's Tegra 3/T30 RCM route; the 2026-12-29 README now calls T20 likely but unresolved and requires an RCM PID read (F-042); F028 is gated by session 0x60 + level 0x15, not Programming/Coding, while normal coding uses 10 41 + level 0x01 (F-025); get_coding_flags reads the CAFD function TRACE (our HUTR byte), which selects hybrid/DLT, not a debug/SSH flag (F-026/F-046); the 130.x root hash is solved, while Xander's 110.x live-NAND hash remains unknown (F-029/F-033); SWFL is signed but not encrypted (F-038).
- The newest GoelBiju comment (15:13 UTC, edited 15:32 UTC: successful DES crack, field-mode question and a link to ulascansenturk/entrynav1-recon, F-045) is now in the snapshot; the 14-comment wording and "root hash uncracked" status are corrected.
- Project lead reports 26 testing active at 16:16 CET, while this repo still records 08 first / 26 preparation only and no 26 hardware result (F-044).
- Public action (28.12.2026): PR #3 was opened on Xander's repo with a public-safe `findings/` set; issue #1 and #2 each received a concise reply (F-047). The public text omits credentials, VINs, keys, internal exploit chains and private chat.
- Issue #1 refreshed at 22:00 UTC with 23 comments. New comments 17-23 add a 130.011 unit data point (F-064/U09), Xander's independent confirmations and 110.x plan (F-065), the USB-Ethernet/debug-mode map and Speech/DSI 48925 lead (F-066), the `fw-debug-mode.service` symlink correction (F-067), cemck's unverified USB-stick/emulator offer (F-068), and Xander's kisurecovery root-execution lead (F-069). PR #3 is merged; comment 22 was already posted under the project account and this update made no new public post. See `reports/XANDER-ISSUE1-UPDATE-2026-12-28.md`.

## Issue #1 comments 24-26 (2026-12-29)

- Full 26-comment snapshot:
  [github-xander-issue-1-2026-12-29.md](../references/github-xander-issue-1-2026-12-29.md);
  raw API data:
  [issue1-comments.json](../references/xander-issue1-2026-12-29-evidence/issue1-comments.json).
  No public post from this project.
- F-078 adds: TedWu716's 130.008.003 variant/HMI mapping question (F20
  comparison, extras 2467/2469, absent 225E/2468/268D); DjSpacies' live
  130.026.001 F25 read where CAFD `003.015.041` HUTR at `0x30040B` was `0x00`
  and was coded to `0x01` via normal NCD with no security access; a DUB-E100
  ordered for the first live usbDLink0 bind test; GoelBiju's conditional
  root-hash offer (no hash posted).
- Q-030/N-030: use server PSdZData to map HmiMain3D and the
  26 AFS/EVFS/APPKERN SWFLs, verify CAFD `003.015.041` TRACE/HUTR semantics
  and check whether 130.008.003 data exists there.
- Detail:
  [ISSUE1-COMMENTS-24-26-2026-12-29.md](../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md).
  Server handoff:
  [00_SERVER-UEBERGABE-2026-12-29.md](../docs/00_SERVER-UEBERGABE-2026-12-29.md).

## Tony approval, missing bundle and v11 anomaly (2026-12-29)

- F-079 records the project lead's 03:05 CET statement that Tony approved
  everything, and the verified fact that **no bundle bytes arrived** on this
  Mac. Downloads contains only Markdown; no artifact-sized files or builders
  exist locally. Original scripts/images/08 kernel remain un-transferred.
- Appendix A lists four **v11** Unicorn validator/evidence files but no v10/v11
  builder, image, metadata or field result; the answers never mention v11.
  Q-031/N-031 request the actual bundle, corrected 72-ID file and v11 details.
- New tested reproduction/intake and field-monitor harness:
  [repro/tony_hfsplus](../repro/tony_hfsplus/README.md); status:
  [TONY-BUNDLE-STATUS-2026-12-29.md](../reports/TONY-BUNDLE-STATUS-2026-12-29.md).
  It does not contain the untransferred original builders.

## Issue #1 comments 27-29 and Xander README update (2026-12-29 evening)

- Evening snapshot (29 comments, 18:31 CET):
  [github-xander-issue-1-2026-12-29-evening.md](../references/github-xander-issue-1-2026-12-29-evening.md);
  raw JSON/evidence in
  [xander-issue1-2026-12-29-evening-evidence](../references/xander-issue1-2026-12-29-evening-evidence/README.md);
  analysis:
  [ISSUE1-UPDATE-2026-12-29-EVENING.md](../reports/ISSUE1-UPDATE-2026-12-29-EVENING.md).
- Comment 27: DUB-E100 revision question (B1 vs D1, AX88772B/2001:3c05);
  unresolved. Q-032/N-032; F-066/U08 updated.
- Comment 28: new 010.x F30 320i unit reports as HU_NBT (HWEL 000019F7, BTLD
  00001ABA 010.011.013, MV 010.012.001); kdrcoding USB SSH method failed;
  identity unresolved. F-081/U10/Q-033/N-033.
- Comment 29 + README commit `8aafe66`:
  [Xander README 2026-12-29](../references/xander-sdk33-2026-12-29/README.md)
  adds F-080: FIS detector not enforcer; hybrid opens read path + root
  Speech candidate, no SSH; KISU second control-command extraction path
  with possible unsafe libarchive/path handling; Android Auto coding ruled
  out. Still no code execution. Q-034/N-034; F-042/F-069 updated.

## Issue #1 comments 30-32 and Mathis MINI CarPlay lab (2026-12-29 late)

- Late snapshot (32 comments, 20:17 CET):
  [github-xander-issue-1-2026-12-29-late.md](../references/github-xander-issue-1-2026-12-29-late.md);
  raw evidence:
  [xander-issue1-2026-12-29-late-evidence](../references/xander-issue1-2026-12-29-late-evidence/README.md);
  analysis:
  [MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](../reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md).
- Comments 30-32 announce Mathis Verleye's paused MINI F55 research repo
  (`mathisverleye02-arch/MINI-EntryNav1-CarPlay`, GPL-3.0, commit `bf2d173`),
  archived at
  [references/mathis-mini-entrynav1-carplay-2026-12-29](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md).
- F-082/U11: real Mac+iPhone CarKit/iAP2 reached `1D00 -> 1D01 -> 1D02` and
  `AA00` cert request; no MFi provider/cert, no auth success or projection;
  no HU runtime/installer. Stock MINI USB audio/artwork/rotary worked but
  moving artwork is not a video path; NCM candidates in iPhone configs 5/6;
  synthetic ARM/video/RTSP lab only. Q-035/Q-036 and N-035/N-036 added;
  F-031/F-034 updated.

## Issue #1 comments 33-44, public password and L5/Casto claims (2026-12-29 night)

- Night snapshot (44 comments, 22:57 CET):
  [github-xander-issue-1-2026-12-29-night.md](../references/github-xander-issue-1-2026-12-29-night.md);
  raw evidence:
  [xander-issue1-2026-12-29-night-evidence](../references/xander-issue1-2026-12-29-night-evidence/README.md);
  analysis:
  [ISSUE1-UPDATE-2026-12-29-NIGHT.md](../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md).
- F-083: the root password was posted publicly in comments 41-42 (moreply,
  concurred by GoelBiju); matches our verified 130.x credential, with hashcat
  detail in 44 (8x RTX 5090s, ~2h15m, ~7% trialing). Secrecy lost only; no
  shell/SSH gained, 26 port 22 closed, F028 still gated. Old 010.006.019 has
  a different MD5-crypt hash, so cross-version consistency is not universal.
- F-084: Xander (comment 33) says newer 110.x work is withheld pending a
  reciprocal exchange or demonstrated shell; repo still 8aafe66. moreply
  offers cemck hardware: 3 units in comment 43 body vs 10 quoted in 44,
  D-Link, eMMC reader (F30/F10 new/old bootloader). Potential Q-027 bench
  input; unverified and addressed to cemck. Q-037/Q-039, N-037/N-039.
- F-085: comments 36/40 relay an L5 private-key claim about Casto Flasher;
  moreply (38) says SWE Creator/ESYS signs SWFL/BTLD/SWFK, Goel (39) says
  ESYS key is L3/L4 coding-only not L5 debug. Public castoflasher pages
  fetched 22:58 CET show a consumer feature store (Remote Start, Top Speed
  Limiter, CarLink for NBT EUR159, CarLink for CIC coming soon) with no
  EntryNav1/CarPlay/L5/SWE Creator claim. Unverified lead; Q-038/N-038.
  Casto snapshot: [references/castoflasher-2026-12-29](../references/castoflasher-2026-12-29/README.md).

## Private SWFL-mod SSH lead (2026-12-29 23:02 CET)

- F-086: private-chat screenshot (references/swfl-mod-lead-2026-12-29,
  SHA-256 `0e240eb7...7f4d69`) relays that an unnamed third person got
  "ssh open a swfl mod trick"; the contact is not sure and guesses he
  modified SWFL files and handled "the hash", then corrects "half bricked
  the files" to "bricked his device". No branch/SWFL ID/file/command/log/
  SSH proof/recovery. Unverified, low confidence; not actionable on 26.
- Context: SWE XMLs are RSA-1024/MD5 signed, not encrypted (F-038), and
  modified SWFL normally needs valid signing or a verification bypass plus
  a flash/recovery path (F-085 SWE Creator/ESYS discussion; L3/L4 vs L5
  unresolved). A real SWFL-mod route would be significant but unproven.
- Analysis: [SWFL-MOD-SSH-LEAD-2026-12-29.md](../reports/SWFL-MOD-SSH-LEAD-2026-12-29.md);
  transcript: [TRANSCRIPT.md](../references/swfl-mod-lead-2026-12-29/TRANSCRIPT.md).
  Q-040/N-040: ask intermediary privately for exact details; no SWFL
  modification/flash without a restorable bench and full recovery.

## Reported EVFS debug_mode_manager patch + UDS flash + SSH root (2026-12-29 23:21-23:22 CET; owner context 23:32 CET)

- F-087: three group-call screen-share screenshots (references/
  evfs-debug-patch-ssh-claim-2026-12-29) show a report claiming an operator
  patched EVFS `debug_mode_manager-3.9.0` at `0xAC20` (`f0 4f 2d e9 95 de 4d
  e2` -> `00 00 a0 e3 1e ff 2f e1` = `mov r0,#0; bx lr`), rebuilt EVFS
  UBIFS/UBI/LZMA SWFL, flashed via a "captured EntryNav1 UDS flash sequence"
  (~1,238 s), and got SSH 22 + DLT 3490 open and `uid=0(root)` on armv7l
  kernel 3.1.10-WR3.0.2ax_standard. `CheckMemory` reportedly returned
  `71 01 02 02 01` with the "stock SWE descriptor preserved". The third
  screenshot (23:22:01, SHA-256 `3017eec0...e8f6b`) shows the
  "HU also rebooted once after the patch and SSH came back, confirming the
  debug selection persisted" sentence and the "Success - SSH is open on the
  ENET interface and root login works" line; no new log/artifact.
- F-088: project-owner context received ~23:32 CET (USER-CONTEXT.md; S78):
  the operator used an "NBT Evo reverse engineering" GitHub project, E-Sys
  rejected an attempt, he told his DeepSeek to connect directly to the unit,
  and he used PSdZData ("psdza data"). No repo URL/commit, E-Sys
  error/stage, direct-connection transport/UDS/security or PSdZData
  version/files. Second-hand and partly corroborated: BimmerSLO/entrynav1
  and GoelBiju/entrynav-research confirm PSdZData + raw UDS and say E-Sys
  was used for initial update/PDU capture and later recovery, not for the
  EVFS write. Neither mentions E-Sys rejecting, DeepSeek or an NBT Evo repo;
  Goel's notes assess vandelayautollc/nbt-evo-reversing as NBT-Evo-specific
  and not directly transferable.
- **Locally verified:** our 26 EVFS binary SHA-256 `85d94a16...09fc4` has the
  exact old bytes at virtual `0xAC20` (file `0x2C20`),
  `DebugModeManager::check_debug_mode`; new bytes disassemble to
  `mov r0,#0; bx lr`; return 0 selects the debug branch in main's automatic
  path and calls `check_and_set_sshd(true)` plus the debug
  ASIX/Edimax/rules/debug-mode setup. Same old bytes in the 130.016.001 copy.
- **Public follow-up (2026-12-30 afternoon; F-092/S83/S84/S85):**
  BimmerSLO/entrynav1 (MIT) and GoelBiju/entrynav-research publish the
  EVFS patch/UDS method for 130.026.001: raw HSFZ/UDS + L3/PSdZData, stock
  396-byte SWE descriptor preserved, stock manager restored and `/var`
  switch `04 86`, patched CheckMemory `71 01 02 02 01` by design. BimmerSLO
  reports its 130_026_001 profile bench-executed 2026-12-29; Goel reports a
  second F31 316d. Coding/SVK are overwritten by the raw flash, residual
  flash/CommunicationControl state can keep the display dark, F101
  `TYPE_46` remains, and stock restore/brick recovery/cold-power
  persistence are open. Patched manager hash `0ed3d47b...` matches our
  local byte-patch check.
- **Not verified:** our own 26 car remains unflashed; no independent run by
  this project and second-car raw flash/live logs are not included in the
  public handoff. Related to F-086 (ClassicLawReader/BimmerSLO attribution
  link; old brick claim still unverified) and F-085/F-038 (SWE signing/L5
  claims). Owner toolchain context (F-088) is only partly corroborated.
- Impact: public evidence makes EVFS patch + UDS flash a working root/SSH
  route on developer 130.026.001 units, bypassing F028/L5 without SWE
  re-signing; it still would not provide CarPlay (HMI/MFi/USB/bench remain).
  Do not modify/flash EVFS on our 26 car or 08 without a restorable bench,
  full NAND/eMMC backup, coding/SVK backup and rehearsed recovery. Analysis:
  [EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md);
  evidence: [evfs-debug-patch-ssh-claim-2026-12-29](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md).
  Q-041/N-041; repo check:
  [GITHUB-REPO-SEARCH-2026-12-29.md](../references/evfs-debug-patch-ssh-claim-2026-12-29/GITHUB-REPO-SEARCH-2026-12-29.md).
  Afternoon report: [ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).

## Issue #1 comment 45 - US-spec 2016 F30 LCI owner, MV-130.008.020 (2026-12-30 early)

- F-089: comment 45 on Xander issue #1 by `jackreddehase-collab`
  (2026-12-30T00:30:30Z, association NONE) introduces a self-reported
  US-spec BMW 320i F30 LCI (built February 2016), no navigation, original
  6.5-inch screen, MV-130.008.020. He offers hardware info, configuration
  comparison and testing; has a Windows laptop, ENET cable and USB-C
  iPhone; asks for Discord/contact. No logs, artifacts, links, code, access
  or CarPlay claim.
- Local check: MV-130.008.020 is a documented target of official BMW
  UPD07044 ("Software Update for External Devices - Multimedia and
  Telephone"; TV 130.025.041 & MV 130.008.020 & HV 130.025.041). The
  archived UPD07044.bin (11,100,160 bytes, SHA-256
  `15e2d466...75468a`) is an EntryNav application/middleware update, not
  OS/kernel/rootfs and not a CarPlay stack. MV is a multimedia version, not
  full unit identity; no HWEL/BTLD/CAFD/I-Step/SWFL are given.
- Comparison: TedWu716's issue body reports a 2017 F30 320i (built August
  2016), non-nav 130.008.003 with HWEL/BTLD/CAFD/I-Step. The new car is a
  possible second 130.008.x non-nav data point, not proof of identical
  hardware or transferability; "almost exact car" is his comparison to
  Xander's 110.x F31.
- Assessment: possible read-only baseline/contact after owner approval.
  No bench, dump, recovery or prior technical artifacts; likely daily
  driver. No writes/flashing/exploit payloads/remote access; no public
  reply or private contact made; do not share private repo/credentials.
  UPD07044 is already archived offline. Evidence:
  [45-comment snapshot](../references/github-xander-issue-1-2026-12-30-early.md),
  [early raw evidence](../references/xander-issue1-2026-12-30-early-evidence/README.md);
  report:
  [ISSUE1-UPDATE-2026-12-30-EARLY.md](../reports/ISSUE1-UPDATE-2026-12-30-EARLY.md);
  Q-042/N-042.

## Issue #1 comments 46-49 - public EVFS patch/SSH, ESP32 USB probe (2026-12-30 afternoon)

- F-092: public BimmerSLO/entrynav1 (MIT, commit `caa2486`) and
  GoelBiju/entrynav-research (commit `a098347`) document the EVFS
  patch/UDS/SSH method for 130.026.001: raw HSFZ/UDS + L3/PSdZData, stock
  396-byte SWE descriptor preserved, patched manager restored, switch
  `04 86`, CheckMemory `71 01 02 02 01` expected. BimmerSLO reports its
  130_026_001 profile bench-executed on 2026-12-29; Goel reports two
  developer units (bench + second 2018 F31 316d). Coding/SVK overwrite,
  dark-display residual-mode cleanup, open stock-EVFS restore and F101
  `TYPE_46` placeholder remain. No CarPlay installation. Our 26 car remains
  unflashed. GoelBiju's 14:24 edit to comment 49 adds that working versions
  for other firmwares exist but are untested, and that PSdZData and the root
  password are currently required; BimmerSLO's 130_026_001 profile is the
  only bench-verified one.
- F-093: comment 46 (SirNumb) ESP32 USB-gadget probe in field+hybrid:
  ASIX AX88772B and D-Link DUB-E100 mounted but `asix.ko` never bound; only
  SMSC LAN9512, PL2303 and CDC-ACM bound (all 0 RX). Local AFS contains
  asix/edimax_asix/usbnet/smsc95xx/pl2303/usbserial/cdc-acm/cdc_ncm modules
  and base.conf loads usbnet+asix, so driver absence is not the explanation;
  single unreplicated experiment without logs.
- Attribution/E-Sys: comments 47/49 credit u/ClassicLawReader/BimmerSLO and
  say the working method is EVFS patching requiring flashing, specific to
  130.026.001. BimmerSLO says E-Sys was used for initial update/PDU capture
  and later recovery, not for the EVFS write; PSdZData + raw UDS confirmed.
  "E-Sys rejected"/DeepSeek/NBT-Evo repo remain unverified; Goel assessed
  vandelayautollc/nbt-evo-reversing as NBT-Evo-specific.
- Evidence: [49-comment snapshot](../references/github-xander-issue-1-2026-12-30-afternoon.md),
  [raw evidence](../references/xander-issue1-2026-12-30-afternoon-evidence/README.md),
  [BimmerSLO mirror](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md),
  [GoelBiju mirror](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md);
  report: [ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md);
  Q-044/Q-045, N-045/N-046.

## Tony HFS+ USB v19 package (received 2026-12-30, build 2026-12-29)

- F-090/S81: the 08 side supplied a v19 builder
  (`3cfdfce2...bd879`), the original Spanish README (`84836917...fef79`)
  and the 9,437,184-byte USB image (`b6410350...d95e3a`). Archive:
  `references/tony-hfsplus-v19-2026-12-29/`; report:
  `reports/TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md`.
- The image is a valid MBR/HFS+ container with the raw image at 0x100000:
  raw SHA-256 `67d8c0e7...43fde`; HFS+ label `EN1X0009`; finder
  `e73a9c5b12f04d86`. Workqueue payload at raw 0xC30B2/0xC30D2, M =
  `0x8056E574`, 256-byte fake subprocess_info, `__call_usermodehelper`
  `0x8005A86C`, 22-word stage-2 chain matching the builder; all fixed
  130.008.003 addresses.
- Helper script (160 chars) loads `fw-debug-mode-v4` with `iptables-restore`,
  runs `/usr/bin/timeout -t 120 /usr/bin/nc -ll -p65200 -e/bin/sh` root
  listener, and writes a SysRq reboot marker only if `/tmp/x` is absent.
  Replaces the failed v17/v18 systemd/sshd path. No systemd/sshd/PAM edits.
- Status: offline build only; not written to USB yet; no v19 monitor,
  `root_proof_v19` or field result; v8/v9 and v17/v18 gave no connection.
  Marker proves helper execution only; a stick left across reboot can loop.
- Missing for rebuild/field use: base raw/USB pair `6c4d99dd...efb9` /
  `6178b241...18b7`, v19 metadata `87c2c314...fa58c`, raw v19 image
  `67d8c0e7...`, `v19_nc_monitor.py` and `write_usb_v19_clear_raw.ps1`.
  The builder was not run (base absent); no execution, USB write or car test.
- For 26: not usable as-is; 26 kernel symbols/ZV and a 26-specific chain are
  still missing; never reuse the 08 addresses. 26 field firewall/65200
  behavior is unmeasured.

## Tony requested-files delivery ENTREGA_USB_08_2026-12-29 (received 2026-12-30)

- F-091/S82: the zip (3,264,195 bytes, SHA-256 `d2edcc90...b0a9`) contains
  22 files: shared base raw/USB pair; v19 raw, metadata, monitor and USB
  writer; nine sanitized v1-v9 builders; corrected 72-ID answers; 08
  `vmlinux.elf`, config, ROP report and raw CAFD NCD. All 21 manifest rows
  verify; report:
  `reports/TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md`.
- Reproduced locally: v19 builder + delivered base -> raw `67d8c0e7...` and
  USB `b6410350...` match (metadata identical except CRLF). All nine v1-v9
  builders with base + repointed SRC/HERE -> all nine raw and USB hashes
  match. No payload run, no USB or car write.
- 08 kernel checks: ELF32 ARM base `0x80008000`, 3.1.10-WR3.0.2ax_standard,
  SMP/PREEMPT/VMSPLIT_2G, no stack protector/security; symbols
  __call_usermodehelper `0x8005a86c`, schedule_work `0x8005c470`, msleep
  `0x80052c34`, do_exit `0x80049d54`, orderly_poweroff `0x80057eb8`,
  kernel_execve `0x80010e48`; poweroff_cmd at `0x8056e574`. NCD
  0x30040B=`0x00` (read 2026-12-05).
- Coverage: 6 exact-hash 213-manifest entries + 9 sanitized builder name
  matches delivered; 198 manifest originals still missing (P/experiments 185,
  P/logs 11, F/analysis 2), including installed 08 hfsplus.ko `0d74...`,
  original v1-v9 images (reproducible locally), validators, logs and v11
  artifacts. v19 remains offline build only; no field result.
- 26 HFS+ port still lacks 26 kernel/ZV/symbols and a 26-specific chain; do
  not reuse the 08 addresses. No car test.

## Debug-mode switching (2026-12-28)

Full report: [DEBUG-MODE-SWITCHING-2026-12-28.md](../reports/DEBUG-MODE-SWITCHING-2026-12-28.md); raw checks: [debug-mode-verification.txt](../references/car26-2026-12-28-evidence/debug-mode-verification.txt).

- Debug is not a CAFD/menu option. It requires root, code execution as `udsdiag` or `hbcom` (the debug manager is setuid root, mode 04750 root:udsdiag, and `hbcom` is in group `udsdiag`), a valid L5-signed F028 start, or physical UART.
- Switch file `/var/opt/firewall/switch` is root-only; debug iff `v != 541 && v % 617 == 541` (e.g. `0x0486`); `0x021D` is field. `debug_mode_manager start` writes a random valid value and applies sshd plus the debug firewall immediately.
- `media`, `nav`, `hmi`, `speech` and `logging` cannot execute the debug manager. F028 start (`31 01 F0 28 01`) remains gated by session `0x60` and L5; TRACE/HUTR hybrid opens no TCP 22.
- Debug mode adds TCP 22 on `eth0` and `usbDLink0` and exposes debug services (vmostd 1038, HifiTuner 20000/20002, HBTraceServer 65200). `usbDLink0` remains untested; car offline at 23:47 CET.

## Findings

| ID | Category | Title | Status | Confidence |
| --- | --- | --- | --- | --- |
| F-001 | target | Field test unit profile | reported | high |
| F-002 | target | Owner F31 is the supported installer target | repo | high |
| F-003 | community | Second 130.008.003 unit (TedWu716) | reported | medium |
| F-004 | firmware | 130.008.003 firmware bytes are still missing | unresolved | high |
| F-005 | exploit | HFS+ CVE-2012-2319 and ROP chain are hardware-validated | reported | high |
| F-006 | exploit | Direct kernel_thread route failed; workqueue route works | reported | high |
| F-007 | exploit | v3 proves root helper execution on hardware | confirmed | high |
| F-008 | conflict | v1 root-proof conflict resolved: v1 was not a genuine root proof | confirmed | high |
| F-009 | probe | v2 used two background listeners and removed sleep/exec/auto-reboot | reported | high |
| F-010 | probe | v4 used foreground netcat on ports 65200 and 3490 | reported | high |
| F-011 | probe | v5 helper ran, timed out at 60 seconds and issued SysRq b | reported | high |
| F-012 | probe | v6 unknown and v7 trigger unclear | unresolved | medium |
| F-013 | exploit | Background shell jobs need /dev/null in the helper namespace | reported | high |
| F-014 | exploit | Chroot and closed-FD tests validate the script | reported | high |
| F-015 | exploit | Initramfs/switch_root hypothesis is ruled out | reported | high |
| F-016 | exploit | Sleep/PATH hypothesis is unresolved | unresolved | medium |
| F-017 | exploit | usermodehelper_bset and helper capabilities are unresolved | unresolved | medium |
| F-018 | reliability | Trigger timing is variable; about 20 stick iterations | reported | medium |
| F-019 | exploit | Exact binary inventory used for the marker | reported | high |
| F-020 | white-screen | White screen is an HBMost service failure, not root proof | confirmed | high |
| F-021 | white-screen | MSR reset timing and LC time | reported | medium |
| F-022 | white-screen | HU reconnection cycles after the white screen | unresolved | medium |
| F-023 | network | Windows Public profile silently blocked ports 81 and 8888 | reported | medium |
| F-024 | network | Field firewall rules are known | reported | high |
| F-025 | network | F028 UDS activation is gated by session 0x60 + SA level 0x15 | confirmed | high |
| F-026 | network | get_coding_flags reads TRACE/HUTR, not the SSH switch | repo | high |
| F-027 | network | Debug mode and SSH require the switch file or start command | repo | high |
| F-028 | network | Reverse connection over port 81 is the allowed egress path | reported | medium |
| F-029 | credential | Root credential verified internally and publicly posted in issue #1 comments 41-42 | confirmed | high |
| F-030 | firmware | HBS/HBSHARE SWFL 225D contains harmanmost and likely CarPia | reported | medium |
| F-031 | carplay | No OEM CarPlay activation; MMI and head-unit swap are excluded | repo | high |
| F-032 | installer | Installer 0.10.0 field test was outside its supported profile | repo | high |
| F-033 | community | Xander issue #1: F028 confirmation, PSdZData, root hash, teardown (16 comments) | reported | medium |
| F-034 | community | Other community projects are not direct EntryNav1 installers | reported | medium |
| F-035 | open | Missing evidence and conflicts | unresolved | high |
| F-036 | community | Xander repo hardware map, teardown and RCM route update | reported | medium |
| F-037 | community | Issue #2: Tesla MCU1 VCM pinout lead and HasAppleAuth question | unresolved | medium |
| F-038 | firmware | SWFL/SWE signing is already answered on our side | repo | high |
| F-039 | installer | 08 installer failure does not invalidate the 26 path | repo | medium |
| F-040 | target | Two different cars, two different installation variants | repo | high |
| F-041 | installer | 26 car low-risk, information-first test plan | repo | high |
| F-042 | firmware | Public README now calls Tegra 2/T20 likely but unresolved; RCM PID read still required | reported | high |
| F-043 | firmware | README branch map and SWFL count are incomplete or inconsistent | repo | high |
| F-044 | open | 26-car testing reported active while repo records 08-first preparation only | reported | medium |
| F-045 | community | ulascansenturk/entrynav1-recon: read-only ENET fingerprint from a 2017 F30 | reported | medium |
| F-046 | firmware | HUTR is CAFD function TRACE; flipping it selects hybrid, not debug/SSH | confirmed | high |
| F-047 | community | Public PR #3 and issue replies posted for the 130.026.001 cross-check | repo | high |
| F-048 | network | No-adapter root/SSH options for the 26 car: ENET eth0 DLT lead, HFS+ not ported | unresolved | medium |
| F-049 | network | 26 car no-adapter ENET route confirmed: TRACE=01 opens DLT 3490 on eth0; DLT boot-race leak failed | confirmed | high |
| F-050 | community | Tool32 4.0.3 staged and running from workspace via Parallels Windows 11; CUA access granted | repo | high |
| F-051 | exploit | Second DLT boot-race with 8 s leak timeout fails again; no root/SSH, HU eth0 drops | confirmed | high |
| F-052 | exploit | Hardware boot timing: HMI connects +44 ms and commits +54 ms after LayerManager marker; warmup ACK takes 3-5 s | confirmed | high |
| F-053 | network | Hybrid mode extra surface: only DLT 3490 listens; dlt-system 0x1001 is a logging stub, screenapp 0x2001 screenshot; unauthenticated DLT logs expose root-process telemetry | confirmed | high |
| F-054 | exploit | Warmup-only test: single 0x1001 warmup ACK +1.36 s after marker while HMI already commits; connection too late for true pre-marker test | confirmed | high |
| F-055 | exploit | Live SYS/CMD 0x1001 probe confirms dlt-system shell callback is a hardened logging stub | confirmed | high |
| F-056 | exploit | DLT daemon 2.9.0 audit: known remote overflows lack a reachable trigger; issue #829 buffer bug present but no >10 KB block source | confirmed | medium |
| F-057 | exploit | DLT daemon FD_SETSIZE overflow is not reachable: soft RLIMIT_NOFILE=1024 and boot-time fds 61-75 cap descriptors below 1024 | confirmed | high |
| F-058 | exploit | ISC dhclient 4.2.1-P1 audit: CVE-2018-5732 IPv4 trigger unreachable behind 4095-byte receive buffer; hostname injection fixed; eval inputs typed | confirmed | high |
| F-059 | exploit | Raw single-socket DLT client measures 4.665 ms 0x1001 ACK latency on running HMI; earlier 1.3-5 s timings were client/ringbuffer artifacts | confirmed | high |
| F-060 | exploit | DLT boot-race structurally blocked by boot order: LayerManager marker at 5.65 s uptime, eth0 at 11.78 s, DHCP ~18.5 s; marker/HMI commit were in the pre-connect ringbuffer | confirmed | high |
| F-061 | exploit | car26 FLIC W1 payload and custom root stage built and statically verified; debug_mode_manager start opens TCP 22 on eth0 via fw-debug-mode-v4 | repo | high |
| F-062 | exploit | FLIC USB route blocked on hardware: audio-only player ignores video pad and GStreamer allocates output before FLIC chunk decode | confirmed | high |
| F-063 | exploit | 26 hfsplus.ko contains vulnerable pre-fix hfsplus_readdir; 26 HFS+ workqueue port needs external exploit material and 26 kernel symbols | confirmed | high |
| F-064 | target | 130.011.001 F30 on-car read-only data point: new 130.x sub-revision and unchanged UDS SecurityAccess picture | reported | medium |
| F-065 | community | Xander independently confirms TRACE/F028/T20/SWFL conclusions; 110.x measurements pending; online ISTA/AOS is the only possible L5 signer | reported | medium |
| F-066 | network | USB-Ethernet/debug-mode map corroborated: asix gating, usbDLink0 port policy and root Speech/DSI 48925 target; eth0 high ports RST, usbDLink0 untested; DUB-E100 revision question open | confirmed | high |
| F-067 | firmware | fw-debug-mode.service is enabled in 130.026.001 EVFS via multi-user.target.wants; correction to orphan-unit claim | confirmed | high |
| F-068 | community | cemck offers an experimental USB-stick exploit and emulator/UI hooks; asks for restorable donor unit (unverified) | reported | low |
| F-069 | exploit | Xander comment 23 kisurecovery root script-execution lead; second KISU control-command extraction path reported; USB reachability unproven | unresolved | medium |
| F-070 | firmware | Debug mode requires root or udsdiag/hbcom execution, L5-signed F028, or physical UART; CAFD and field network are not triggers | confirmed | high |
| F-071 | target | 08 operator answers confirm 130.008.003 identity of Tony on Reddit's field car; all v1-v8 on that car; no bench or recovery; testing unit separate | confirmed | high |
| F-072 | exploit | 08 HFS+ chain documented: a.mp3 entrylength=1008 overflow, fixed 130.008.003 ROP/workqueue addresses, raw HFS+ MBR trigger | confirmed | high |
| F-073 | exploit | 08 HFS+ field outcome: v3/v5 root-helper proof, v1 not genuine, v4-v8 delivery failed, v7 HBMost white screen, v9 offline only | confirmed | high |
| F-074 | open | 26 HFS+ port still lacks 26 kernel symbols/ZV decoder, approved 08 bundle, restorable bench and a validated delivery channel | unresolved | high |
| F-075 | firmware | Correction: installed 08 hfsplus.ko is 0d74d67f..., not f5eab reference; .text identical, SHA differs; 26 matches reference | confirmed | high |
| F-076 | firmware | 08 follow-up provides complete 213-file HFS+ manifest; requested-files delivery 2026-12-30 covered 6 exact originals + 9 sanitized builders; 198 originals pending | confirmed | high |
| F-077 | exploit | Follow-up clarifies v8/v9, 08 NCD HUTR=0, non-rebooting delivery design and extra 26-port risks; no remote shell exists | confirmed | high |
| F-078 | community | Issue #1 comments 24-26: live 130.026.001 HUTR 00->01 coding, variant/HMI mapping question and conditional root-hash offer | reported | medium |
| F-079 | community | Tony approval reported; first delivery received 2026-12-30 (F-091); 198 manifest originals and v11 artifacts still missing | reported | medium |
| F-080 | community | Xander late-December README: FIS detector, hybrid read path/root Speech candidate, KISU second extraction path, AA coding ruled out | reported | medium |
| F-081 | community | New 010.x F30 320i reports HU_NBT; kdrcoding USB SSH failed; EntryNav1 vs Intel identity unresolved | reported | low |
| F-082 | community | Mathis MINI EntryNav1 CarPlay lab: real iPhone CarKit/iAP2 reaches AA00; MFi auth, projection and HU runtime still blocked | reported | medium |
| F-083 | community | Root password publicly posted in issue #1 comments 41-42; hashcat detail; no access change | confirmed | high |
| F-084 | community | Xander says newer 110.x work is withheld pending reciprocal sharing/shell; moreply offers hardware to cemck | reported | medium |
| F-085 | community | Casto/L5 and SWE Creator signing claims unverified; public site shows no EntryNav1 or L5 claim | reported | low |
| F-086 | community | Private chat: 'classic law reader' SWFL-mod/SSH lead; brick unverified; later linked to public EVFS work | reported | low |
| F-087 | firmware | EVFS debug_mode_manager patch + UDS flash yields debug/SSH root; public BimmerSLO/Goel implementation, 130.026.001 bench evidence | reported | high |
| F-088 | community | Owner context: NBT Evo repo/E-Sys rejected/DeepSeek/PSdZData; PSdZData+raw UDS partly corroborated, specifics unverified | reported | low |
| F-089 | community | Issue comment 45: US-spec 2016 F30 LCI non-nav owner offers data/tests; reports MV-130.008.020 | reported | medium |
| F-090 | exploit | Tony HFS+ USB v19 package received; v19 base/meta/monitor/writer delivered 2026-12-30; builder reproduces raw/USB; offline only | confirmed | high |
| F-091 | exploit | Tony requested-files delivery received: v19 inputs, 08 kernel/ROP, corrected 72-ID answers and sanitized v1-v9 builders verified | confirmed | high |
| F-092 | exploit | Public EVFS patch/SSH implementation and two developer units; coding/SVK side effects and open restore | reported | high |
| F-093 | network | SirNumb ESP32 USB-gadget probe: ASIX/D-Link do not bind in field/hybrid; only SMSC LAN9512, PL2303, CDC-ACM | reported | low |

## Open questions

- **Q-001** (high): Was v1 (16:43:09, IP 203.0.113.177) a genuine SysRq/root proof or not? The field text and final report disagree.
- **Q-002** (high): Which exact version and script were used for the 8 s, 45 s and v5 60 s timing results, and are the clocks/timezone known?
- **Q-003** (high): What is the exact v7 payload, including echo b, and did the helper run or try port 81/8888 while Windows was Public?
- **Q-004** (high): What is the root cause of the harmanmost SIGABRT in timerServer, and is it related to the USB stick, media state or repeated reboots?
- **Q-005** (high): Who owns ports 81/8888, and what is the exact Windows firewall rule and helper reverse-connection command?
- **Q-006** (medium): Does /sbin/sleep resolve to BusyBox and could it explain immediate marker timing?
- **Q-007** (medium): What are the helper's capabilities and usermodehelper_bset state?
- **Q-008** (high): Are the 130.008.003 SWFL 00002465/00002466 containers available, and can their hashes be shared?
- **Q-009** (medium): What was v6, and what exactly does v7 mean by 'did not trigger'?
- **Q-010** (medium): What exact SoC (T20 vs T30) and debug_mode_manager call graph does Xander's 110.x F31 have, and does the 130.008.003 binary match 3.9.0?
- **Q-011** (medium): What is Text 5, and what is the full timeline with timezone?
- **Q-012** (medium): Does the public HBS/HBSHARE CarPia or HasAppleAuth component contain any actual CarPlay path, or only PIA/iPod authentication?
- **Q-013** (medium): Which variant/TAIS is selected on the 26 car and what are HasAppleAuth and API_APPLE_AUTH_CHIP_ON_OFF there; is the physical Apple chip populated?
- **Q-014** (high): Does the next installer build, with the software-profile gate, pass the supported-profile acceptance run on 130.026.001 (or 130.016.001)?
- **Q-015** (high): What is the 26 car's baseline TRACE/HUTR byte (0x30040B), coding/NCD hash and current network state, and is a verified NCD restore file available?
- **Q-016** (high): What RCM USB PID (0955:7820 T20 or 0955:70xx/73xx T30) or chip marking does Xander's 110.x VCM show?
- **Q-017** (high, answered): Answered live 2026-12-28: TRACE=01 makes HU eth0 reachable and TCP 3490 open; SSH remains closed. A second boot-race failed at the leak; passive capture shows HMI commits +54 ms after marker vs 3-5 s warmup ACK. Hybrid mode otherwise exposes no listener. Root/SSH still not obtained.
- **Q-018** (high, answered): Answered 2026-12-28 19:33: tested with a raw fast client. The LayerManager marker occurs near 5.65 s kernel uptime while eth0 appears at 11.78 s, links at 14.89 s and DHCP completes at ~18.5 s; the marker/HMI commit seen by the client were pre-connect ringbuffer entries (daemon 0x1001 OK at stream offset 4,529,026, after HMI commit at 284,257). No pre-marker warmup via eth0 can win; closed. See F-059/F-060.
- **Q-019** (high, answered): Answered 2026-12-28 20:16-20:44: the FLIC W1 payload does not trigger. The media service opens p.mp4, but CMassStorageBackend::onPadAdded ignores the video/x-raw-rgb pad; GStreamer returns not-linked from gst_pad_alloc_buffer_and_set_caps before flx_decode_chunks, so the GOT is never armed (confirmed by normal c_str path logs on four subsequent buildCurrentPlayingDirectoryPath calls). A payload-first rebuild failed identically; no FLIC_CAR26 marker and TCP 22 stayed closed. See F-062.
- **Q-020** (high): If the FLIC media trigger fails, what is the next viable shell route: a modified media/container/file-browser trigger, a runtime heap exploit of the running-HMI 0x1001 OOB, or a hardware/USB-Ethernet path?
- **Q-021** (high): Can the external 130.008.003 HFS+ workqueue exploit generator/build scripts, kernel audit/ROP reports and reference vmlinux/hfsplus.ko be obtained for a 26 port, or can the 26 kernel image be decompressed to recover 26 vmlinux/System.map and workqueue addresses?
- **Q-022** (high): On 26 with TRACE=01 and a supported DUB-E100/AX88772B adapter, does usbDLink0 expose any listener on 3490/3804/3806 or the 13 MoCCA-DSI high ports (especially 48925 Speech) and servicebroker 3746, and if so can an unauthenticated DSI request reach the root HBSpeech process (CAP_DAC_OVERRIDE/CAP_SYS_PTRACE) or its system() cp -f sink / CHBJobExecutor/doExportTCPIP paths?
- **Q-023** (high): Can genuine online ISTA/AOS sign the F028 L5 challenge for a non-catalog routine, providing an F028 activation path without the unavailable L5 private key?
- **Q-024** (medium): What exploit/artifacts does cemck have, for which EntryNav branch and unit, does it provide root or only a CarPlay UI/emulator frontend, and are binaries/source and a donor recovery plan available for private review?
- **Q-025** (high): Can an unsigned USB/SWUP path populate /aufs/kisu/install_area or create the istep_update_requested/kisu_session condition logs so that kisurecovery runs /usr/bin/timeout -t 120 /bin/sh <dir>/<name> as root with an attacker-controlled filename/script, without a valid SWUP signature?
- **Q-026** (high): Can code execution be reached in an enabled hbcom service (HBTraceServer 65200, HBEngineeringServerApp/Wrapper, HBCarPia, HBMediadetectorAdapter, HBMost, HBConnectivity) or in a udsdiag service (vmostcdcfb, demdbusserver, logistics-manager, svkmanager) from a field or hybrid interface, so /bin/debug_mode_manager start can be invoked without root or an L5 signature? Specifically, do any of the 13 DSI high ports on usbDLink0 expose such an input?
- **Q-027** (high): Is the issue #1 comment 22 'testing unit' a separate unit from the 26 car, what are its exact HW/SW versions, and which full NAND dump/reflash recovery path exists and has been rehearsed?
- **Q-028** (high): What delivery design turns the 26 HFS+ root-helper execution into a usable, recoverable root/SSH/debug channel without background jobs needing /dev/null, blocked eth0 ports (3490/65200/8888), Windows Public-profile failures or reboot-only success markers, and how is it validated on a restorable bench before the 26 car?
- **Q-029** (high): ANSWERED 2026-12-30: owner delivery ENTREGA_USB_08_2026-12-29 arrived (F-091/S82): base pair, v19 raw/meta/monitor/writer, nine sanitized v1-v9 builders, corrected 72-ID answers 8ca8d376..., 08 vmlinux/config/ROP/NCD. 198 of 213 manifest originals remain outstanding.
- **Q-030** (medium): Which SWFL package supplies HmiMain3D on the 26 F31 (and on 130.008.003 non-nav units), and how do the 225D/225E, 2467/2469 and 268D package differences map across 110.x, 130.026.001 and 130.008.003?
- **Q-031** (high): PARTIAL 2026-12-30: corrected 72-ID file and 6 exact originals + 9 sanitized builders received (F-091); 198 exact manifest originals and any v10/v11 builder/image/result still missing.
- **Q-032** (high): Which DUB-E100 hardware revision and USB descriptor is DjSpacies' ordered NOS unit (Rev B1 vs D1; product DUB-E100 + 2001:3c05, or 0b95:772b), and does it enumerate as usbDLink0 on a 130.026.001 car?
- **Q-033** (medium): What is the identity of the new 010.x F30 320i unit reported as HU_NBT (HWEL 000019F7, BTLD 00001ABA 010.011.013, MV 010.012.001): EntryNav1/Tegra early branch or genuine Intel/Jacinto HU_NBT, and will the reporter share the offered sanitized ENET/HSFZ and SVK/coding read?
- **Q-034** (high): Can the second KISU control-command extraction path (/tmp/kisu/control_command_chk/, libarchive archive_write_disk_set_options(0xE7), raw tar entry path) be reached from an update/USB medium on 26/08, and does its missing verify call and path handling permit unsigned extraction or path traversal?
- **Q-035** (high): Which authorized MFi provider or populated Apple authentication chip can complete the certificate/challenge-response path after AA00 for an EntryNav1 CarPlay receiver, and is that chip/interface present and usable on our 26 F31 (19FA) or 19F7 units?
- **Q-036** (medium): Which iPhone USB configuration/NCM interface carries the live CarKit network session (candidates in configs 5 and 6), can simultaneous bidirectional traffic be confirmed beyond the 14 ms window, and can our current find_carplay highest-config heuristic (selects config 6, while Mathis's fixture leaves 5 and 6 live candidates) be validated on a real iPhone and adapted to our 19FA/19F7 units?
- **Q-037** (medium): What exactly are Xander's newer unpublished 110.x findings, will he publish a write-up or a shell now that the root password is public, and could any part transfer to 130.x/26?
- **Q-038** (medium): Are the claim of an L5 private signing key sold via Casto Flasher and the SWE Creator/ESYS SWFL-signing account independently verifiable, and would any capability address F028 L5 SecurityAccess (SA 0x15) rather than only L3/L4 coding?
- **Q-039** (high): Are moreply's offered units (3 or 10; F30/F10, D-Link, eMMC reader) real, restorable EntryNav1 benches with a rehearsed recovery path, and can they be made available under owner-approved terms?
- **Q-040** (high): Who/what exact unit and SWFL was involved in the private-chat SWFL-mod SSH claim; what does 'the hash' mean (SWE signing, SWE Creator/ESYS key, L3/L4 vs L5, bypass); was SSH really logged into; and at what step did the device brick and can it be recovered?
- **Q-041** (high): What exactly is the reported EVFS debug_mode_manager patch + UDS flash method: unit/branch, SWFL/EVFS IDs and hashes, patch/image and SWE handling, PSdZData version/role, full UDS flash sequence and access prerequisites, exact GitHub repo/commit and E-Sys rejection (version, operation, error, stage), how the DeepSeek-driven direct connection worked, SSH/DLT proof, reboot/stability and recovery/FIS/DTC state, and is it reproducible on a restorable bench or our 26 F31?
- **Q-042** (medium): What sanitized read-only identity can commenter 45 provide for the reported US-spec February-2016 F30 LCI non-nav unit (HWEL, BTLD, CAFD, I-Step, SWFL/EVFS/AppFS inventory, FA/SVT, TV/MV/HV), is MV-130.008.020 from UPD07044, how does it compare with TedWu716's 130.008.003 and our 130.026.001, and is there an owner-approved, safe read-only role without daily-driver writes?
- **Q-043** (high): ANSWERED 2026-12-30: v19 base pair, metadata, raw image, v19_nc_monitor.py and write_usb_v19_clear_raw.ps1 received (F-091/S82); builder reproduces raw/USB. Still no v19 field/monitor result.
- **Q-044** (high): Can the public EVFS patch/SSH method (BimmerSLO/entrynav1 and GoelBiju/entrynav-research) be reproduced safely on our 26 car, and what are the exact requirements for PSdZData + root password, coding/SVK backup, F15A, L3 key, residual flash-mode cleanup, stock-EVFS restore, F101 TYPE_46 repair and brick recovery? Which 130.026.001 image/tool variant applies to our unit, and are the other-firmware builds untested?
- **Q-045** (medium): Do ASIX/D-Link USB-Ethernet adapters bind on EntryNav1 in full debug mode or with real hardware, why did SirNumb's ESP32 ASIX/D-Link profiles not bind while SMSC LAN9512, PL2303 and CDC-ACM did, and are those bound drivers useful for a serial console or network path?

## Next steps

- **N-001** (immediate): Pin the Windows Ethernet connection to Private, verify inbound rules for ports 81 and 8888, enable drop logging, and confirm the profile does not revert after reboot.
- **N-002** (immediate): Retrieve the exact v7 script, echo b details and execution count; do not run another automatic-reboot test until the loop is controlled.
- **N-003** (high): Collect HBMost dmesg, journal, CrashID and any core; verify vmostd/HBSrvBroker dependency.
- **N-004** (high): Resolve the v1 proof conflict and find Text 5; archive the v5 image/logs.
- **N-005** (high): Build one controlled test on an allowed field-mode channel (3806 inbound or 81 outbound) with a clear observable; no blind stick cycles.
- **N-006** (medium): Keep the HFS+ work for the supported 130.026.001 kernel as a separate bench task; port only after field issues are contained.
- **N-007** (medium): Request the exact 130.008.003 containers or hashes from the field team or public collaborators without sharing internal exploit or credential details.
- **N-008** (medium): PR #3 and issue #1/#2 replies are posted (public-safe). After Xander review, update README/issue text for accepted corrections; keep answering F028/HUTR/T20/root-hash/SWFL points with branch/BTLD/CAFD scope. No credentials or exploit details.
- **N-009** (high): Capture 26 read-only Stage 0-3 data (F101, TRACE at 0x30040B/HUTR, variant/HasAppleAuth, API_APPLE_AUTH_CHIP_ON_OFF, NCD backup hash, DTCs, voltage, ports); do not write coding or start CarPlay before the gated build.
- **N-010** (high): Build the gated installer with software-profile gate, backup, readback, rollback and restore lock; run Stages 4-6 on 26 only after the 08 milestone, one gate per session.
- **N-011** (medium): Have Xander verify the 110.x VCM chip/RCM PID and debug_mode_manager call graph; compare only static findings, no internal exploit data.
- **N-012** (medium): Share the CAFD TRACE result and the HUTR/TRACE values with Goel/Xander after approval; ask for the 110.x NCD/CAFD version to compare TRACE values. No secret or exploit data.
- **N-013** (high): Completed: second controlled attempt (8 s leak timeout) failed; passive boot capture (F-052) shows HMI connects +44 ms/commits +54 ms after marker while warmup ACK takes 3-5 s. Do not repeat the post-marker boot-race unchanged.
- **N-014** (high): Warmup-only run F-054 showed a single warmup ACK 1.356 s after the marker while HMI commits in 10-54 ms; the connection was too late for a true pre-marker test. Do not repeat marker-time warmup; only pursue DLT root if a way is found to connect/inject before LayerManager start or delay HMI. Otherwise move to the HFS+ workqueue port or RCM hardware route.
- **N-015** (high): Update installer/dlt.py to fail fast when the warmup ACK arrives after the HMI has already committed (or when hardware timing makes the race unwinnable); do not auto-send the leak payload after a delayed warmup ACK.
- **N-016** (high): FLIC hardware diagnosis: capture the exact HMI message, keep p.mp4 at the FAT32 root with no other media files, try Directory/Folder and Music, play p and replay if playback stops, while running a detailed DLT media/HMI/vmostAuxInUSB capture and watching for FLIC_CAR26 markers and TCP 22.
- **N-017** (high): Retire the DLT boot-race via eth0: do not rerun marker-time warmup or leak attempts. Only revisit DLT if a network path is available before the ~5.65 s LayerManager marker or LayerManager can be restarted while the network stays up.
- **N-018** (high): Completed: live vmostAuxInUSB/media captures identified the blocker (audio-only pad handler, unlinked video src pad, GStreamer alloc-before-decode). Do not adapt FLIC filename/container or repeat USB tests; move to the HFS+ workqueue route. See F-062.
- **N-019** (high): After SSH 22 opens: verify uid=0 and uname, capture id, root-stage log and key/password login proof, archive in the private repo, then decide whether to keep or revert the debug_mode_manager switch.
- **N-020** (high): Retire FLIC USB tests: do not build or play further FLIC payload variants. The audio-only player ignores the video pad and GStreamer fails output allocation before FLIC chunk decode; keep the captures and payload-first build as failure evidence.
- **N-021** (high): Obtain the external HFS+ workqueue exploit generator/build scripts, kernel audit/ROP reports and reference 08 vmlinux/hfsplus.ko; recover 26 kernel symbols and build/bench-validate a 26-specific HFS+ image before any 26 car test.
- **N-022** (high): Next car session with a supported DUB-E100/AX88772B adapter: verify TRACE=01, plug the adapter into the HU USB port, configure the laptop for 192.0.2.1/24, confirm usbDLink0=192.0.2.2 via startNET/kernel/DLT logs, and scan TCP 3490/3804/3806/48925 plus all 13 reference DSI ports and UDP 3804; compare with our eth0 RST results.
- **N-023** (high): If usbDLink0 (or eth0) exposes any DSI listener, prioritize HBSpeech 48925 and servicebroker 3746: capture the DSI handshake and actual bound ports from DLT/process behavior and test reachability of CHBJobExecutor/doExportTCPIP/system() cp -f paths; do not publish details without approval.
- **N-024** (medium): If the owner approves, privately request and review cemck's artifacts, target branch/software, root-vs-UI claim and donor recovery plan on a bench; do not test an unknown USB payload on the 26 car and do not post publicly without approval.
- **N-025** (high): Disassemble kisurecovery around the timeout//bin/sh command construction; map how /aufs/kisu is mounted/populated and whether filenames or condition logs are attacker-controlled; determine whether an unsigned USB update/recovery can reach it past SIGNVERIFYOPTION=1. Validate only on a bench/donor before any 26-car test.
- **N-026** (high): Before any 26-car write test, test usbDLink0 with a supported DUB-E100/AX88772B (192.0.2.2 from 192.0.2.1) and scan 3490/3804/3806 plus the 13 DSI high ports; audit enabled hbcom/udsdiag services for reachable input that can execute debug_mode_manager. Treat debug mode as a post-root step (HFS+ gives root directly), and verify UART pinout/login only if physical access is approved.
- **N-027** (high): Before any bench write test, confirm the testing unit's identity and recovery path and record it in the bench-readiness note; if it is the 26 car or cannot be restored, restrict work to offline analysis and read-only 26-car tests. W0.1 and Gate G0 in the attack plan depend on this answer.
- **N-028** (high): Request the owner-approved sanitized 08 HFS+ bundle and complete manifest (verify hashes), use it only as reference for the 26 port, continue the 26 ZV decoder/vmlinux/System.map and 26-specific chain, and design/bench-test a non-rebooting delivery channel. Resolve Q-027 bench/recovery before any 26 HFS+ write test.
- **N-029** (high): Obtain Tony's explicit owner approval, private transfer channel, corrected 72-ID answers file and sanitized bundle; verify files against a new sanitized manifest and re-scan redactions. In parallel continue 26 ZV/symbol recovery, resolve Q-027 bench/recovery, and design/bench-test the non-rebooting delivery/marker (T-13); no 26 HFS+ car test before bench validation.
- **N-030** (medium): Use the server PSdZData for 26 to map HmiMain3D and the AFS/EVFS/APPKERN SWFLs, verify CAFD 003.015.041 TRACE/HUTR semantics, and record whether the server has 130.008.003 PSdZData; feed the results into the server handoff and CarPlay HMI plugin work.
- **N-031** (high): Obtain the approved 213-file bundle and corrected 72-ID file via a local path or transfer link; run repro.tony_hfsplus verify-bundle and preflight until all originals verify; ask Tony for v10/v11 artifacts if they exist; then review/commit privately and run the supplied offline validators. Do not fabricate builder scripts or claim root-helper/shell replication before the artifacts exist.
- **N-032** (high): Have DjSpacies record the actual DUB-E100 USB product string and VID:PID before the usbDLink0 test; confirm it matches product DUB-E100+2001:3c05 or AX88772B 0b95:772b. Treat comment 27's B1/AX88772B claim as unverified and do not draw conclusions from a dongle that does not match the udev rule.
- **N-033** (medium): Contact comment-28 reporter for the offered sanitized ENET/HSFZ recon and SVK/coding read; identify the 010.x unit against F101/SVT and the entrynav-ccap memo target (010.012.001/010.011.013) rather than relying on the esysmax HU_NBT label; record read-only results.
- **N-034** (high): Audit local 26 kisuswagnt for the control-command caller and trigger, confirm absence/presence of signature verification and the archive_write_disk_set_options value, map output path handling and whether an update/USB medium can reach it. Only after a concrete offline demo, design a benign bench test; no 26 car test.
- **N-035** (high): Review and compare Mathis's iap2-link/auth/session, mini-identify, iphone-trust/Mac-test, linux/cp_usb.c and ARM/NCM/media tests with carplay-en1 and entrynav-ccap; preserve GPL-3.0/NOTICE attribution. Compare our find_carplay highest-config-6 choice with Mathis's configs 5/6 candidates and validate the live interface on a real iPhone. Add suitable offline fixtures/tests and, with the owner's iPhone and explicit trust, optionally reproduce the Mac CarKit probe to AA00. No MFi fallback/synthetic success and no car write.
- **N-036** (high): Update CP1/CP2/CP4 acceptance criteria with the Mathis lab results: treat 1D02/AA00 as a pre-auth milestone only; require real Apple authentication success (certificate/challenge-response to peer acceptance), visible projection, audio/mic/input and rollback for CarPlay; rule out stock album-art refresh as a moving-video path; keep HMI/runtime and root/bench gates separate.
- **N-037** (medium): Watch issue #1 for Xander's promised 110.x write-up/shell after the public password posting; archive and assess cross-branch applicability if it appears. Do not wait on it as critical path, do not post a public reply, and keep 26 work moving on own routes.
- **N-038** (medium): Treat Casto/L5 and SWE/ESYS claims as unverified leads: no purchase, contact, trial or payment without explicit owner approval. If evidence appears, determine whether any signing capability is L3/L4 coding-only or L5 SecurityAccess and demand a real signature test against F028 on a bench (F-025/F-070). Do not treat it as a shell or code-exec route.
- **N-039** (high): If the owner approves, pursue moreply's hardware offer through a private channel; verify the count discrepancy (3 vs 10), exact models (EntryNav1 vs F10/NBT), identity, eMMC-reader usability and recovery/rollback rehearsal before using any unit as a bench. Input to Q-027/W0.
- **N-040** (high): Privately ask the chat intermediary for sanitized SWFL-mod details/evidence (unit/branch, SWFL ID, modified files, hash/signing method, flash route, SSH proof, brick/recovery); no public post, no purchase/contact with third-party sellers. Evaluate offline; no SWFL modification/flash on 26 or 08 without a restorable bench, full backup and rehearsed recovery (Q-027/W0).
- **N-041** (high): Privately ask the operator/intermediary for sanitized artifacts and details of the reported EVFS debug_mode_manager patch + UDS flash (Q-041), including exact GitHub repo/commit, E-Sys version/operation/exact error, how the DeepSeek-driven direct connection worked, and which PSdZData version/files were used. Compare against our 26 binary/hashes and offline patch analysis, verify the SWE/signature question, and only then consider a bench test with full NAND/eMMC backup and rehearsed recovery. No EVFS/SWFL modification or UDS flash on 26 or 08 now.
- **N-042** (medium): If the project owner approves, contact commenter 45 only via GitHub or an owner-approved private channel (no public reply/Discord sharing unless approved) and request sanitized read-only identity and UPD07044/version-screen evidence; compare with 130.008.003, 130.026.001 and the archived UPD07044 package. No writes, flashing, exploit payloads or remote access on the daily driver; bench with recovery only if ever testing. Otherwise record the lead without contact.
- **N-043** (high): Completed 2026-12-30: v19 package archived/reviewed; base pair, metadata/raw image, monitor and writer received in F-091; v19 builder reproduces raw/USB. Do not run v19 on 26 or 08; 26-specific chain/bench still missing.
- **N-044** (high): Request the remaining 198 exact 213-manifest originals (reports, HFS+/fallback scripts, validators, logs/evidence, installed 08 hfsplus.ko 0d74..., USB/ethernet logs) and the v10/v11 artifacts; when complete run repro.tony_hfsplus verify-bundle/preflight. Use the delivered v19/base/v1-v9/08-kernel material as verified reference only; no car test.
- **N-045** (high): Review BimmerSLO/entrynav1 and GoelBiju/entrynav-research offline and compare the a44b39... and 2e575f98... images/builders, coding/SVK backup/restore, residual-mode cleanup, stock-EVFS restore and F101 TYPE_46 repair. Only with owner approval validate on a restorable 130.026.001 bench; do not flash the owner 26 car or 08.
- **N-046** (medium): If useful, reproduce SirNumb's ESP32 USB probe with logs and real DUB-E100/AX88772B hardware, compare field/hybrid/full debug mode, and inspect SMSC LAN9512/PL2303/CDC-ACM bindings for console/network potential. Keep read-only and no 26/08 writes.

## Sources

| ID | Type | Title | Path/URL |
| --- | --- | --- | --- |
| S01 | field-report | CarPlay plan for EntryNav1 (Spanish) | references/entrynav-v7-2026-12-27/PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md |
| S02 | field-report | Workqueue probe v1-v4 report (Spanish) | references/entrynav-v7-2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md |
| S03 | field-answer | White screen, HBMost and HU status field answer | references/entrynav-v7-2026-12-27/FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md |
| S04 | field-answer-bundle | 16 text updates and white-screen photo | references/entrynav-v7-2026-12-28-field-answers/ |
| S05 | github-issue-snapshot | XanderSDK33 EntryNav issue #1 with 16 comments (incl. our reply) | references/github-xander-issue-1-2026-12-28.md |
| S06 | binary-analysis | Reference debug_mode_manager 3.9.0 (130.026.001/130.016.001) | extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0 |
| S07 | repo-report | EntryNav SSH attack surfaces | reports/ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md |
| S08 | repo-doc | New findings 2026-12-27 (BTLD keys, F028, NCD) | docs/NEW-FINDINGS-2026-12-27.md |
| S09 | repo-doc | Root credential verification | docs/ROOT-CREDENTIAL-2026-12-26.md |
| S10 | repo-report | Analysis of the 2026-12-28 field-answer bundle | reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md |
| S11 | repo-report | EntryNav v7 root/SSH and CarPlay analysis | reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md |
| S12 | repo-report | Feldtest 0.10.0 review | reports/FELDTEST-0.10.0-2026-12-27.md |
| S13 | repo-artifact | HFS+ module in the supported 130.026.001 AFS | extract/afs_root/1410191851/app_fs/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko |
| S14 | repo-doc | SSH release comparison (switch-file rules) | docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md |
| S15 | repo-doc | OBD2/ENET and stock notes (HUTR, coding) | docs/obd2-enet-und-stock-2026-12-26.md |
| S16 | github-issue-snapshot | XanderSDK33 EntryNav issue #2 with 2 comments (incl. our reply) | references/github-xander-issue-2-2026-12-28.md |
| S17 | github-repo | XanderSDK33 EntryNav repo README (accessed 2026-12-28) | references/xander-sdk33-2026-12-28/README.md |
| S18 | repo-doc | Software and access notes (SWFL/SWE signing) | docs/software-und-zugang.md |
| S19 | project-plan | 26 car low-risk test plan (130.026.001 only) | docs/26-LOW-RISK-TESTPLAN-2026-12-28.md |
| S20 | repo-doc | Gateway gate and SecurityAccess (F028 session 0x60 / level 0x15) | docs/gateway-gate-und-securityaccess-2026-12-24.md |
| S21 | repo-report | F028 SecurityAccess: RSA verifier, padding and forgeability | research/f028-crypto/README.md |
| S22 | repo-report | Manual SoC/Tegra deep-dive: T20 evidence | reports/MANUAL-SOC-TEGRA-2026-12-26.md |
| S23 | repo-artifact | AFS 130.026.001 variants.xml (HasAppleAuth per variant) | extract/afs_root/1410191851/app_fs/system/etc/variants.xml |
| S24 | github-repo | ulascansenturk/entrynav1-recon - read-only ENET tool and 2017 F30 capture | https://github.com/ulascansenturk/entrynav1-recon |
| S25 | repo-artifact | OpenCAFDMap untrimmed CAFD 00000DED name table (TRACE at group 3004/0x0B) | references/cafd-00000ded-2026-12-28/untrimmed_00000DED.tsv.gz |
| S26 | repo-artifact | Public NCD sample CAFD_00000DED_003_012_025 (NBT, layout evidence) | references/cafd-00000ded-2026-12-28/CAFD_00000DED_003_012_025.ncd |
| S27 | private-message | Goel chat 2026-12-28 XX:XX:XX:XX:XX:XX (quoted by project lead) | knowledge/CAFD-TRACE-HUTR-2026-12-28.md |
| S28 | github-pull-request | Public PR #3 - 130.026.001 cross-check findings (Xander repo) | references/xander-public-pr-3-2026-12-28/ |
| S29 | github-issue-comment | Public issue #1 reply - CAFD TRACE, F028 gate, root hash, T20, SWFL | https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8155801828 |
| S30 | github-issue-comment | Public issue #2 reply - HasAppleAuth and API_APPLE_AUTH_CHIP_ON_OFF | https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/2#issuecomment-8155804896 |
| S31 | repo-artifact | Hybrid field firewall with TCP 3490 on eth0 (and usbDLink0) | extract/afs_root/1410191851/app_fs/system/etc/fw/fw-field-hyb-mode-v4 |
| S32 | repo-artifact | 26 car live evidence 2026-12-28 (HUTR read/write, ENET DHCP, DLT boot-race) | references/car26-2026-12-28-evidence/ |
| S33 | repo-report | 26 car live OBD2/ENET + DLT test report (2026-12-28) | reports/CAR26-ENET-DLT-2026-12-28.md |
| S34 | repo-report | Tool32 4.0.3 workspace bundle and Parallels Windows 11 run (2026-12-28) | reports/TOOL32-WINDOWS-VM-2026-12-28.md |
| S35 | repo-artifact | Archived 26-car scripts (DHCP helper, TRACE read/write, DLT bootstrap) | scripts/car26-2026-12-28/ |
| S36 | repo-artifact | Tool32 4.0.3 workspace bundle (Tool32.exe, entrynav.prg, EDIABAS configs, launcher) | tools/bmw-tool32/ |
| S37 | repo-report | 26 car hybrid mode - additional surface, DLT handlers and boot timing (2026-12-28) | reports/CAR26-HYBRID-SURFACE-2026-12-28.md |
| S38 | repo-artifact | 26 car raw DLT boot capture, summary and marker/HMI timeline (18:24) | references/car26-2026-12-28-evidence/dlt-boot-observe-1818.timeline.md |
| S39 | repo-artifact | Second DLT boot-race retry log and persistent DHCP logs | references/car26-2026-12-28-evidence/dlt-retry.log |
| S40 | repo-artifact | Archived DLT retry, boot observer, timeline analyzer and persistent DHCP helper | scripts/car26-2026-12-28/ |
| S41 | repo-artifact | 26 car warmup-only pre-marker test (18:35): capture, summary, timeline and script | references/car26-2026-12-28-evidence/dlt-early-warmup-20261228-183515.timeline.md |
| S42 | repo-report | 26 car DLT boot-race final analysis, service audits and FLIC handoff (2026-12-28) | reports/CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md |
| S43 | repo-artifact | Fast boot-race and live 0x1001 latency raw captures and summaries | references/car26-2026-12-28-evidence/dlt-fast-race-20261228-193233.summary.json |
| S44 | repo-artifact | Archived 26-car probes, media capture/event scripts, FLIC watcher, build and SSH helpers | scripts/car26-2026-12-28/ |
| S45 | repo-artifact | car26 FLIC W1 payload, custom root stage and static verifier transcript | references/car26-2026-12-28-evidence/flic-car26-build-verify.txt |
| S46 | repo-artifact | Debug firewall IPv4 profile: TCP 22 on eth0 via debug-input-hsfz | extract/afs_root/1410191851/app_fs/system/etc/fw/fw-debug-mode-v4 |
| S47 | binary-analysis | dlt-daemon 2.9.0 binary and ringbuffer/control audit | extract/evfs_root/1608752697/ev_fs/usr/bin/dlt-daemon |
| S48 | binary-analysis | ISC DHCP client 4.2.1-P1, dhclient-script and config | extract/afs_root/1410191851/app_fs/system/sbin/dhclient |
| S49 | repo-artifact | Live dlt-system SYS/CMD 0x1001 shell-probe log and capture | references/car26-2026-12-28-evidence/dlt-shell-probe-20261228-185421.log |
| S50 | repo-report | 26 car FLIC hardware blocker and HFS+ route assessment (2026-12-28) | reports/CAR26-FLIC-BLOCKER-2026-12-28.md |
| S51 | repo-artifact | 26 car media DLT captures, event extracts and payload-first W1 build | references/car26-2026-12-28-evidence/dlt-media-capture-20261228-204022-events.txt |
| S52 | upstream-source | GStreamer 0.10.36 core source (gstpad.c gst_pad_alloc_buffer_full no-peer path) | https://gstreamer.freedesktop.org/src/gstreamer/gstreamer-0.10.36.tar.xz |
| S53 | upstream-source | gst-plugins-good 0.10.31 FLIC decoder source (gstflxdec.c gst_flxdec_chain) | https://gstreamer.freedesktop.org/src/gst-plugins-good/gst-plugins-good-0.10.31.tar.gz |
| S54 | upstream-source | Linux 3.1 hfsplus_readdir source and CVE-2012-2319 fix commit 6f24f892 | https://github.com/torvalds/linux/commit/6f24f892871acc47b40dd594c63606a17c714f77 |
| S55 | repo-artifact | Ghidra decompilation/refs for libauxin-player pad/video handling and GStreamer source excerpts | references/car26-2026-12-28-evidence/libauxin-player-ghidra-pad-video-decompile.txt |
| S56 | github-issue-snapshot | GitHub issue #1 refreshed mirror with comments 1-23 (2026-12-28 22:00 UTC) | references/github-xander-issue-1-2026-12-28.md |
| S57 | github-issue-snapshot | Raw GitHub issue #1 metadata/comments JSON and pre-refresh snapshot | references/xander-issue1-2026-12-28-evidence/issue1-comments.json |
| S58 | repo-report | Xander issue #1 update: new comments 17-20 and 26-car validation (2026-12-28) | reports/XANDER-ISSUE1-UPDATE-2026-12-28.md |
| S59 | repo-artifact | 26 asset verification log for Xander issue #1 new claims | references/xander-issue1-2026-12-28-evidence/26-asset-verification.txt |
| S60 | repo-artifact | Comment 21 attachments from cemck: CarPlay UI/emulator screenshots | references/xander-issue1-2026-12-28-evidence/comment21-attachments/ |
| S61 | repo-artifact | kisurecovery binary, root trigger units and KISU config verification (comment 23) | references/xander-issue1-2026-12-28-evidence/comment23-kisurecovery-verification.txt |
| S62 | repo-artifact | Debug-mode switching static verification: FIS mode, groups, service users, switch, firewall and UART | references/car26-2026-12-28-evidence/debug-mode-verification.txt |
| S63 | repo-report | Issue #1 23-comment intel audit and repo/plan coverage (2026-12-29) | reports/ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md |
| S64 | field-answer | Answers from the 08 field-car operator to 72 HFS+/CarPlay questions (2026-12-29) | references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md |
| S65 | repo-report | Analysis of 08-owner answers and 26 HFS+ port gaps (2026-12-29) | reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md |
| S66 | field-answer | Tony follow-up answers T-01..T-20 with 213-file manifest and firmware identities (2026-12-29) | references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md |
| S67 | repo-report | Tony follow-up answers analysis and updated 26 HFS+ status (2026-12-29) | reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md |
| S68 | github-issue-snapshot | GitHub issue #1 refreshed snapshot with comments 1-26 and live 130.026 HUTR report (2026-12-29 02:55 CET) | references/github-xander-issue-1-2026-12-29.md |
| S69 | private-message | Project lead approval and bundle-transfer statement (2026-12-29 ~03:05 CET) | reports/TONY-BUNDLE-STATUS-2026-12-29.md |
| S70 | github-issue-snapshot | GitHub issue #1 evening snapshot with comments 27-29 (2026-12-29 18:31 CET) | references/github-xander-issue-1-2026-12-29-evening.md |
| S71 | github-repo | Xander README late-December 2026 progress update (commit 8aafe66, 2026-12-29) | references/xander-sdk33-2026-12-29/README.md |
| S72 | github-issue-snapshot | GitHub issue #1 late snapshot with comments 30-32 and MINI CarPlay repo announcement (2026-12-29 20:17 CET) | references/github-xander-issue-1-2026-12-29-late.md |
| S73 | github-repo | Mathis Verleye MINI EntryNav1 CarPlay research repository (GPL-3.0, commit bf2d173, 2026-12-29) | references/mathis-mini-entrynav1-carplay-2026-12-29/README.md |
| S74 | github-issue-snapshot | GitHub issue #1 night snapshot with comments 33-44 (2026-12-29 22:57 CET) | references/github-xander-issue-1-2026-12-29-night.md |
| S75 | web-snapshot | Casto Flasher public pages (homepage, compatibility, sitemap, robots), fetched 2026-12-29 | references/castoflasher-2026-12-29/README.md |
| S76 | user-screenshot | Private chat screenshot: alleged SWFL-mod SSH open, device bricked (2026-12-29) | references/swfl-mod-lead-2026-12-29/chat-screenshot-2026-12-29-2257.webp |
| S77 | user-screenshot | Group-call screen share: reported EVFS debug_mode_manager patch + UDS flash + SSH root login (2026-12-29) | references/evfs-debug-patch-ssh-claim-2026-12-29/README.md |
| S78 | user-statement | Project owner: operator used NBT Evo RE GitHub, E-Sys rejected, DeepSeek direct connection, PSdZData (2026-12-29) | references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md |
| S79 | github-issue-snapshot | GitHub issue #1 early snapshot with comments 1-45 (2026-12-30 03:00 CET) | references/github-xander-issue-1-2026-12-30-early.md |
| S80 | repo-artifact | Archived official BMW UPD07044 update: EntryNav multimedia/telephone payload; target MV 130.008.020 | references/bmw-official-updates/README.md |
| S81 | repo-artifact | Tony HFS+ USB v19 package: builder, original README and USB image (2026-12-29 build) | references/tony-hfsplus-v19-2026-12-29/README.md |
| S82 | repo-artifact | Tony requested-files delivery ENTREGA_USB_08_2026-12-29: base pair, v19 raw/meta/monitor/writer, nine sanitized builders, corrected 72-ID answers, 08 vmlinux/config/ROP/NCD | references/entrega-usb-08-2026-12-29/README.md |
| S83 | github-issue-snapshot | GitHub issue #1 afternoon snapshot with comments 1-49 (2026-12-30 15:00 CET) | references/github-xander-issue-1-2026-12-30-afternoon.md |
| S84 | github-repo | BimmerSLO/entrynav1: public EntryNav1 EVFS patch/SSH tools (MIT, commit caa2486, 2026-12-30) | references/bimmerslo-entrynav1-2026-12-30/QUELLE.md |
| S85 | github-repo | GoelBiju/entrynav-research: public EVFS patch/SSH research synthesis (commit a098347, no license, 2026-12-30) | references/goelbiju-entrynav-research-2026-12-30/QUELLE.md |
| S86 | github-issue-snapshot | GitHub issue #1 evening snapshot with 49 comments and revised comment 49 (2026-12-30 18:00 CET) | references/github-xander-issue-1-2026-12-30-evening.md |

## Units

| ID | Unit | Software | Hardware / BTLD / CAFD | Status |
| --- | --- | --- | --- | --- |
| U01 | Field F31 EntryNav1 (v7 test unit) | EVFS/AppFS 130.008.003 | HWEL 000019F8 v4.2.1; HW 004.002.001; 00001ABA 130.8.1; 00000DED 003.015.028 | Field unit; exact identity versus the 0.10.0 field-test car or a contact/bench unit is unconfirmed. |
| U02 | TedWu716 F30 320i (non-navigation) | 130.008.003 | HWEL 000019F8 004.003.003; 00001ABA 130.008.001; 00000DED 003.015.028 | Public issue #1; PSdZData Lite; variant MED_US_10DF_12; 18 SWFL. |
| U03 | Owner F31 (installer target) | 130.026.001 | HWEL 000019FA 004.003.003; 00001ABA 130.026.001; 00000DED 003.015.041 | Project's supported target; AFS contains hfsplus.ko for 3.1.10. |
| U04 | XanderSDK33 F31 | 110.x branch | 00001ABA 110.x; 00000DED 003.015.007 | Public research; no shell at rest; PSdZData 4.63.22; README 2026-12-29 now calls Tegra 2/T20 likely but unresolved (was Tegra 3) and requires on-car RCM PID (0955:7820 T20 vs 0955:70xx/73xx T30); 110.x live-NAND root hash still unknown; 110.x not inspected. Comment 33 (2026-12-29): has moved further on 110.x, may use a root password soon, holds newer findings pending reciprocal exchange/shell; no details or artifacts yet. |
| U05 | mahmoodali-01 F48 X1 (navigation) | 130.026.001 |  | Public research; Carlinkit CPC200-CCPA dongle simulation only; no installer. |
| U06 | Salih F20 (EntryNavLab) |  | HWEL 00002747 004.001.007; 00001ABA 100.011.001 | Public QEMU synthetic lab; original HMI missing. |
| U07 | alpgucuk F20 EntryNav1 | 130.008.001 | 00000DED 003.015.028 | Real-car coding read reported in issue #1. |
| U08 | DjSpacies F25 EntryNav1 | 130.026.001 (comment 25, 2026-12-29; CAFD 00000DED 003.015.041) | CAFD 00000DED 003.015.041 | Live F25 X3 130.026.001; comment 25 reports HUTR/TRACE 0x30040B read 0x00 and coded 00->01 via normal NCD with clean readback and reboot, no security access; REMOTE_HMI/A4A/API_APPLE_AUTH_CHIP_ON_OFF/ENABLE_SW_INFO_REQUEST=01, TERMINAL_UI=00, ENABLE_VIRTUAL_DEVICES/MIRRORLINK absent; DUB-E100 (2001:3c05) ordered, live usbDLink0 test pending. Comment 27 asks whether it is Rev B1 vs D1; actual USB descriptor must match 2001:3c05/product DUB-E100 or 0b95:772b. Earlier: live F028 verification on ENET; diagnostic address 0x63; Tool32 entrynav.prg. |
| U09 | ulascansenturk F30 318i (2017) | 130.x branch, BTLD 130.011.001 | HWEL 000019F7 004.003.003; 00001ABA 130.011.001; 00000DED 003.015.037 | Public on-car read-only ENET recon (issue #1 comment 17); 21-record SVK; exact relation to the earlier 2017 F30 318i capture in F-045 (19 SVK) not confirmed; no writes or SecurityAccess key attempts. |
| U10 | rooxfuriouz-maker F30 320i 010.x unit | esysmax reports HU_NBT; MV 010.012.001; BTLD 00001ABA 010.011.013 | HWEL 000019F7; 00001ABA 010.011.013 | Community-reported read-only unit (issue #1 comment 28, 2026-12-29); public esysmax/kdrcoding USB-stick SSH method failed (same as kdrcoding#76); offers sanitized ENET/HSFZ + SVK/coding; identity unresolved (EntryNav1 010.x vs tool mislabel/genuine HU_NBT); no VIN/credentials. |
| U11 | Mathis Verleye MINI Cooper F55 (2017) | not stated in repo; first-generation EntryNav, CarPlay lab target | HWEL 000019F7 004.003.003; 6.5-inch display; rotary controller | Public third-party research (issue #1 comments 30-32; GPL-3.0 commit bf2d173). Real Mac+iPhone CarKit/iAP2 reached 1D00->1D01->1D02 and AA00 cert request ~1 ms later, but no MFi provider/cert, no auth success, no projection; receiver not run on HU. Stock USB audio/metadata/artwork/rotary worked; moving artwork too slow. NCM candidates configs 5/6; synthetic QEMU video/RTSP/ARM lab only. Branch/BTLD/SW unstated; results not established for other units. |
| U12 | moreply multi-unit collection (F30/F10, new/old bootloader) | not stated; F30 and F10 units mentioned |  | Public commenter (issue #1 comments 35, 38, 41, 43, 44); says he has the root password, F30 and F10 units with new and old bootloader, D-Link adapter and eMMC reader; offers cemck hardware ('3 units' in comment 43 body, quoted as '10 units' in comment 44). Identity, count, EntryNav1 status, recovery path and ownership unverified; no contact made. |
| U13 | jackreddehase-collab US-spec F30 320i LCI (non-navigation) | MV-130.008.020 reported; full SWFL/BTLD/I-Step not stated | not stated; 6.5-inch screen, no navigation, built February 2016 (self-reported) | Public issue #1 comment 45 (2026-12-30T00:30:30Z); offers read-only hardware info/config comparison/testing with Windows laptop, ENET cable and USB-C iPhone; no HWEL/BTLD/CAFD/I-Step/logs/artifacts, no bench/recovery, likely daily driver; no reply/contact made. |
| U14 | BimmerSLO EntryNav1 bench unit (130.026.001) | 130.026.001; EVFS SWFL_00002465_130_026_001; BTLD 00001ABA 130.026.001; 18 SWFL | HWEL 00001703 004.002.001; CAFD 00000DED 003.015.041 | First bench-verified EVFS patch/SSH unit per BimmerSLO/entrynav1 and GoelBiju research; manual procedure 2026-12-29; patched image a44b39...; stock manager restored and switch 04 86; new wrapper not end-to-end live-tested; coding/SVK side effects reported. |
| U15 | GoelBiju owner 2015 BMW 318d (EntryNav1) | 130.026.001; EVFS/AFS/APPKERN 130.026.001; BTLD 00001ABA 130.026.001; 24 SVK | HWEL 00001703 004.002.001; CAFD 00000DED 003.015.041; nav 00001DDF 255.003.002 | Read-only baseline in GoelBiju/entrynav-research; same relevant HWEL/BTLD/CAFD/EVFS/AFS/APPKERN as successful unit, nav metadata differs; own car not flashed; no proven brick recovery. |
| U16 | Second developer 2018 F31 316d (reported EVFS unit) | 130.026.001; BTLD 00001ABA; CAFD 00000DED 003.015.041; 23 SVK | not fully stated | Reported successful EVFS flash/root SSH/finalize/coding restore in GoelBiju/entrynav-research; own F15A, 7,403 blocks in 1,546.8 s; residual flash-mode display issue cleaned; F101 TYPE_46 placeholder open; raw second-car logs not included; identity/owner unstated. |
