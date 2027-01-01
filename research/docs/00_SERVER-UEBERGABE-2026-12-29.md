# Server handoff - 2026-12-29 Tony answers and PSdZData comparison for the 26 car

Date: 2026-12-29 03:00 CET (02:00 UTC)
Target: owner F31 EntryNav 1, SW 130.026.001 ("26").
Reader: the server-side DeepSeek agent with access to the PSdZData tree for
the 26 car.
Privacy: this private repo contains credentials and controlled exploit
material. Do not publish, post or redistribute any part of it.

This file is the entry point for the server comparison. Everything from
2026-12-29 - both raw Tony answer files, today's analyses, the new issue
comments 24-26, the knowledge DB and the updated 26 gap list - is committed
and pushed to the private `main` branch.

## 0. Read order

1. This handoff.
2. [Tony follow-up answers analysis](../reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md) -
   corrections, 213-file manifest, approval status, v8/v9, delivery design
   and updated 26 HFS+ gaps.
3. [First 08 answers analysis](../reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md) -
   08 HFS+ chain, fixed 08 addresses and the original answer summary.
4. Raw answers in
   [references/other-owner-answers-2026-12-29](../references/other-owner-answers-2026-12-29/README.md).
5. [Attack plan](../reports/ATTACK-PLAN-2026-12-29.md) and
   [knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md).

## 1. Today's raw inputs and evidence

All files are in the private repo; the raw answer files are byte-for-byte
copies of the files supplied on 2026-12-29.

| File | Bytes | SHA-256 | Notes |
| --- | ---: | --- | --- |
| [ANSWERS-FOR-OTHER-OWNER-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md) | 63,873 | `f8eff76ec7b47d7bb658d47cbb49846bfcb38552228786f455ff4e2752635ff7` | First 72-ID answers from the 08 side. HF-01 is truncated in this copy. |
| [ANSWERS-REMAINING-TONY-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md) | 88,063 | `db85773d2876c8916f464878b1645abce08b00d44e9f9e7c58e7504045ac6f0e` | Follow-up T-01..T-20, corrected module facts, complete 213-file manifest and firmware container identities. |
| [INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md](../references/entrynav-v7-2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md) | 19,143 | `7075c0d8d237c31d62a6500f0d9ebea917d5cd7c5974ffe595ae7faef22d26eb` | Earlier 08 report (v1-v4); already archived, useful for the ROP stage2 layout and recorded payload commands. |
| [github-xander-issue-1-2026-12-29.md](../references/github-xander-issue-1-2026-12-29.md) | 55,633 | `0491632a9439128e3db9705041e982f8a56f8661e1bd90013e01f49000ad6f4f` | Full 26-comment issue #1 snapshot; new comments 24-26. |
| [issue1-comments.json](../references/xander-issue1-2026-12-29-evidence/issue1-comments.json) | 94,629 | `fb142fb76f97976234d947ea44694799bd7e9763f758f66c2e3b8cdce0b3f083` | Raw GitHub API array, all 26 comments. |
| [issue1.json](../references/xander-issue1-2026-12-29-evidence/issue1.json) | 4,152 | `1fddb550d0dd5d82f26b40085ed545ed5c593762981e6c4218ef1102b5bdb881` | Raw GitHub API issue metadata at capture. |

**Evening update (18:31 CET):** issue #1 now has 29 comments (new 27-29).
The new full snapshot is
[github-xander-issue-1-2026-12-29-evening.md](../references/github-xander-issue-1-2026-12-29-evening.md)
(60,805 bytes, SHA-256
`baefba02aec22c7ccd9a1a0ada64b1b0c5b4143d35ae2a0dc76212f7ad86fba9`);
raw JSON is under
[xander-issue1-2026-12-29-evening-evidence](../references/xander-issue1-2026-12-29-evening-evidence/README.md).
Xander's latest README (commit `8aafe66`) is mirrored at
[xander-sdk33-2026-12-29/README.md](../references/xander-sdk33-2026-12-29/README.md)
(42,227 bytes, SHA-256
`d138d3da7a35092784584ac54069fff67478f989d0a242384e31febb5d9ab647`).

**Late update (20:17 CET):** issue #1 now has 32 comments; comments 30-32
announce Mathis Verleye's `mathisverleye02-arch/MINI-EntryNav1-CarPlay` lab.
Thread snapshot:
[github-xander-issue-1-2026-12-29-late.md](../references/github-xander-issue-1-2026-12-29-late.md)
(63,867 bytes, SHA-256
`3115d994d7bfb234513e3ca7ec538cb96ccf40359e335c5d0dd6cf9a16b0b92f`);
repo snapshot (GPL-3.0, commit `bf2d173`, 78 files):
[mathis-mini-entrynav1-carplay-2026-12-29](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md).
Mac+iPhone CarKit/iAP2 reached `1D00->1D01->1D02` and `AA00` cert request, but
no MFi auth, projection or HU runtime. Analysis:
[MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](../reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md).

**Night update (22:57 CET):** issue #1 now has 44 comments (new 33-44).
Snapshot:
[github-xander-issue-1-2026-12-29-night.md](../references/github-xander-issue-1-2026-12-29-night.md)
(81,568 bytes, SHA-256
`d5d01642f56f97c333154d870707a340ca68aaa4286ab9675a1d0344da52c083`);
raw JSON:
[xander-issue1-2026-12-29-night-evidence](../references/xander-issue1-2026-12-29-night-evidence/README.md).
Root password is now public (comments 41-42; no access change); Xander holds
newer 110.x findings pending reciprocal exchange/shell; Casto/L5/SWE claims
are unverified and the public Casto site shows no EntryNav1/L5 claim (site
snapshot: [castoflasher-2026-12-29](../references/castoflasher-2026-12-29/README.md)).
Analysis:
[ISSUE1-UPDATE-2026-12-29-NIGHT.md](../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md).

**Private SWFL-mod lead (received ~23:02 CET):** a private-chat screenshot
(chat 22:53-22:57) relays that an unnamed third person got SSH open via a
"swfl mod trick", guessing SWFL files plus "the hash" were modified, then
corrects "half bricked the files" to "bricked his device". No branch,
SWFL ID, file, command, log, SSH proof or recovery; unverified F-086.
Screenshot/transcript:
[swfl-mod-lead-2026-12-29](../references/swfl-mod-lead-2026-12-29/README.md);
analysis:
[SWFL-MOD-SSH-LEAD-2026-12-29.md](../reports/SWFL-MOD-SSH-LEAD-2026-12-29.md).
Not actionable on 26; ask intermediary privately for detail (Q-040/N-040).

**Reported EVFS patch + UDS flash + SSH root (received ~23:21 CET):** a
group-call screen-shared report claims an operator patched EVFS
`debug_mode_manager-3.9.0` at `0xAC20` (`f0 4f 2d e9 95 de 4d e2` ->
`00 00 a0 e3 1e ff 2f e1`), rebuilt EVFS UBIFS/UBI/LZMA SWFL, flashed via a
"captured EntryNav1 UDS flash sequence" (~1,238 s), and got SSH 22 / DLT
3490 open and `uid=0(root)` on armv7l kernel `3.1.10-WR3.0.2ax_standard`;
`CheckMemory` reportedly returned `71 01 02 02 01` with the "stock SWE
descriptor preserved". Our 26 EVFS binary has the exact old bytes at
`check_debug_mode` (virtual `0xAC20`, file `0x2C20`) and the new bytes force
return 0 (debug), which selects sshd/debug-firewall setup in the boot
`automatic` path. The flash/signature acceptance, live SSH and unit/branch
are unverified; related but not proven identical to F-086. Evidence:
[evfs-debug-patch-ssh-claim-2026-12-29](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md);
analysis:
[EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md).
The third screenshot (23:22:01, SHA-256 `3017eec0...e8f6b`) confirms the
"HU also rebooted once after the patch and SSH came back..." persistence
line and the "Success - SSH is open on the ENET interface and root login
works." text. Project-owner context received ~23:32 CET (F-088/S78;
`USER-CONTEXT.md`) says the operator used an "NBT Evo reverse engineering"
GitHub project, E-Sys rejected an attempt, he then had his DeepSeek connect
directly to the unit, and PSdZData ("psdza data") was used. The exact
repository/commit, E-Sys error/stage, direct-connection transport/UDS
security, and PSdZData version/role are unverified; a quick GitHub repo
search found no exact matching project (closest is Xander's EntryNav1 repo,
which reports no code execution and is not NBT Evo). This context may
explain avoiding E-Sys client checks, not ECU-side SWE/signature acceptance.
Do not modify/flash EVFS on 26 or 08; need full dump/recovery and bench
(Q-041/N-041).

**Issue #1 comment 45 (captured 2026-12-30 03:00 CET):** one new comment
by `jackreddehase-collab` (2026-12-30T00:30:30Z) introduces a self-reported
US-spec BMW 320i F30 LCI (built February 2016), no navigation, original
6.5-inch screen, `MV-130.008.020`; offers hardware information,
configuration comparison and testing; has a Windows laptop, ENET cable and
USB-C iPhone; asks for Discord/contact. No logs, links, code or artifacts.
Comments 1-44 are unchanged and Xander's repo HEAD is still `8aafe66...`.
Locally `MV-130.008.020` is a documented target of official BMW UPD07044
("Software Update for External Devices - Multimedia and Telephone"), an
EntryNav multimedia/telephone application update, not OS/rootfs and not a
CarPlay stack. Possible read-only 130.008.x comparison point, not an access
or CarPlay result; no reply/contact, no writes on a daily driver. Evidence:
[45-comment snapshot](../references/github-xander-issue-1-2026-12-30-early.md);
raw:
[early evidence](../references/xander-issue1-2026-12-30-early-evidence/README.md);
analysis:
[ISSUE1-UPDATE-2026-12-30-EARLY.md](../reports/ISSUE1-UPDATE-2026-12-30-EARLY.md)
(F-089/S79/S80, U13, Q-042/N-042).

**Issue #1 comments 46-49 (captured 2026-12-30 15:00 CET):** SirNumb's
ESP32 USB-gadget probe reports ASIX/D-Link do not bind in field+hybrid,
while SMSC LAN9512, PL2303 and CDC-ACM do (all 0 RX). SirNumb and Eigirdas
link the new public BimmerSLO/entrynav1 repository; GoelBiju credits
BimmerSLO and says the current working method is EVFS patching requiring
flashing, specific to 130.026.001, and links GoelBiju/entrynav-research.
Both repos are archived: BimmerSLO (MIT, commit caa2486) has the EVFS
builder/UDS/GUI for three SWFL_00002465 versions, only 130_026_001
bench-verified; GoelBiju (commit a098347, no license) reports two developer
units, coding/SVK overwrite, residual flash-mode display issues and open
stock-restore/F101 TYPE_46. No CarPlay installation; no flash by this
project; user 26 car remains unflashed. At 18:00 CET the same 49 comments
were captured with only comment 49 edited (14:24:47Z): working versions for
other firmwares exist but are untested, and PSdZData plus the root password
are currently required. Evidence:
[49-comment snapshot](../references/github-xander-issue-1-2026-12-30-afternoon.md);
[18:00 snapshot](../references/github-xander-issue-1-2026-12-30-evening.md);
[BimmerSLO mirror](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md);
[GoelBiju mirror](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md);
analysis:
[ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md)
(F-092/F-093, S83-S86, U14-U16, Q-044/Q-045, N-045/N-046).

**Not in hand:** the corrected 72-ID answer file has SHA-256
`8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8` and
includes the fixed HF-01 plus an NCD addendum. It has not been received.
No file from Tony's 213-file manifest has been transferred.

**Tony v19 package (received 2026-12-30):** the 08 side additionally supplied a v19 HFS+
USB package (builder, original README, 9.4 MB USB image) - offline build
only, no field result; direct debug firewall via `iptables-restore` plus
root `nc` on 65200 and a 120 s SysRq marker if no client; all addresses
130.008.003-only; base pair, metadata, monitor and writer still missing.
Archive: [tony-hfsplus-v19-2026-12-29](../references/tony-hfsplus-v19-2026-12-29/README.md);
review: [TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md](../reports/TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md).
Not testable on 26 or 08.

**Owner approval / bundle status (03:30 CET):** the project lead reports that
Tony approved everything at about 03:05 CET, but no bundle bytes, archive or
transfer link arrived. The manifest entries are still
`transfer=pending owner approval`; the original builders, base images, 08
`vmlinux.elf` and reports remain absent. Do not claim the scripts have been
obtained. The private intake/verification and field-monitor harness is in
[`repro/tony_hfsplus`](../repro/tony_hfsplus/README.md); status and the
root-helper/shell answer are in
[TONY-BUNDLE-STATUS-2026-12-29.md](../reports/TONY-BUNDLE-STATUS-2026-12-29.md).
Appendix A also lists four **v11** Unicorn validator/evidence files but no
v10/v11 builder or image; treat that as an open question to Tony.

Today's derived documents:

- [TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](../reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md)
- [OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md](../reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md)
- [ISSUE1-COMMENTS-24-26-2026-12-29.md](../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md)
- [ISSUE1-UPDATE-2026-12-29-EVENING.md](../reports/ISSUE1-UPDATE-2026-12-29-EVENING.md) -
  comments 27-29 plus Xander README: FIS detector, hybrid/Speech, KISU second
  extraction path, AA coding ruled out, new 010.x unit, DUB-E100 revision question.
- [MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](../reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md) -
  comments 30-32 and Mathis MINI CarPlay repo: real iPhone CarKit/iAP2 to AA00,
  MFi/projection/HU blockers, USB/NCM and lab results.
- [ISSUE1-UPDATE-2026-12-29-NIGHT.md](../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md) -
  comments 33-44: public root password, Xander withheld 110.x work, L5/Casto
  claims and site check, moreply hardware offer.
- [SWFL-MOD-SSH-LEAD-2026-12-29.md](../reports/SWFL-MOD-SSH-LEAD-2026-12-29.md) -
  private-chat SWFL-mod SSH claim and bricked device: unverified lead,
  transcript, context and safety/plan impact.
- [EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md) -
  reported EVFS debug_mode_manager patch + UDS flash + SSH root claim;
  patch mechanics locally confirmed on 26 binary, flash/signing/SSH unverified.
- [ISSUE1-UPDATE-2026-12-30-EARLY.md](../reports/ISSUE1-UPDATE-2026-12-30-EARLY.md) -
  issue #1 comment 45: US-spec 2016 F30 LCI non-nav volunteer offers
  read-only data/tests, reports MV-130.008.020 (known UPD07044 target);
  no artifacts/access/CarPlay result; possible 130.008.x comparison lead.
- [ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md) -
  comments 46-49: public BimmerSLO/GoelBiju EVFS patch/SSH repos, two
  developer units, coding/SVK side effects and ESP32 USB ASIX/D-Link
  negative; no CarPlay, no own flash.
- [REMAINING-ASKS-TONY-2026-12-29.md](../reports/REMAINING-ASKS-TONY-2026-12-29.md)
- [QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md](../reports/QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md)
- [ATTACK-PLAN-2026-12-29.md](../reports/ATTACK-PLAN-2026-12-29.md)
- [ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md](../reports/ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md)
  (comments 1-23; comments 24-26 are covered by the new report above)
- [TONY-BUNDLE-STATUS-2026-12-29.md](../reports/TONY-BUNDLE-STATUS-2026-12-29.md) -
  approval reported, bundle not received, v11 anomaly, root-helper/shell answer.
- [repro/tony_hfsplus](../repro/tony_hfsplus/README.md) - ordered v1-v9 catalog,
  213-file bundle verifier/preflight, raw/USB image checks and shell monitor.
- [FINDINGS-DB-2026-12-28.json](../knowledge/FINDINGS-DB-2026-12-28.json) /
  [.md](../knowledge/FINDINGS-DB-2026-12-28.md) - now 93 findings, 86
  sources, 16 units, 45 open questions and 46 next steps.

## 2. Ownership and scope

- **Tony on Reddit** owns the 130.008.003 ("08") field car. The answers were
  produced by the 08 side's AI operator/assistant, not by Tony and not by
  XanderSDK33.
- **XanderSDK33** owns the 110.x F31 and did not answer these files.
- **Our target** is the owner F31 with SW 130.026.001 ("26"), CAFD
  `00000DED 003.015.041`, 17 SWFL 130.026.001 entries.
- The issue #1 comment-22 "testing unit" is a separate, unresolved unit; it
  is not Tony's 08 car.
- Today's new issue comments: TedWu716 (US F30, 130.008.003), DjSpacies
  (live F25 X3, 130.026.001) and GoelBiju (root-hash offer).
- No public post, comment or edit was made from this project.

## 3. What Tony's answers established (08 side)

- **08 HFS+ chain:** root-directory catalog record `a.mp3` with
  `entrylength=1008` overflows `hfsplus_readdir`; fixed 130.008.003 ROP
  pivots and copies a 256-byte blob to `M=0x8056e574`; `schedule_work` runs
  `__call_usermodehelper`; a kworker executes root `/bin/sh -c <payload>`.
  v3/v5 prove root-helper execution by foreground SysRq markers. v1 is not
  a genuine proof; v4-v8 delivery failed; v7 white screen is an HBMost
  SIGABRT; v8 is negative; v9 was written to USB on 2026-12-28 but has no
  validated field result. **No shell, SSH, listener or `uid=0` capture was
  obtained.**
- **Module correction:** the installed 08 `hfsplus.ko` is
  `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`
  (`file_00486.bin`, 94,904 bytes, build path `TEGRA_J16064A-2016-02-10`).
  `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`
  is the lab reference used by the offline validators (build path
  `TEGRA_R19064A-2019-02-07_09-41-02`) and **matches our 26 AFS module**.
  Both have identical `.text` SHA-256
  `8efbea6f0bd670f7cccee3b0598b99a8318b4ecbebc178bffa54f2c74e02b8f2`;
  only 22 bytes in two `.rodata.str1.4` source-path strings differ.
  Identical module program code does not prove kernel-core equivalence.
- **Manifest:** 213 existing files, 196,059,720 bytes, with live sizes and
  SHA-256; all entries are `transfer=pending owner approval`. No transfer
  channel is established. The manifest includes the HFS+ builders, v1-v9
  workqueue builders, validators, base and v1-v9 raw/USB images, 08
  `vmlinux.elf` (6,943,127 bytes, SHA-256
  `55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08`),
  08 `main_kernel.config` (76,343 bytes,
  `1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1`),
  reports and logs.
- **08 car:** street car, no bench, no NAND/eMMC dump, no UART/card-edge/
  service recovery, no backup, no supported adapter, no CarPlay bench.
- **08 NCD:** E-Sys read 2026-12-05, CAFD `003.015.028`, 2,590 bytes,
  SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`;
  TRACE/HUTR at `0x30040B` is `0x00`. Raw NCD withheld pending owner
  approval/identifier review.
- **Build environment:** Windows Python 3.12.6 stdlib for image builders;
  offline validation used WSL2 Python 3.12.3, vendored Unicorn 2.1.4,
  pyelftools, qemu-arm-static 8.2.2 and the 08 BusyBox; USB writing used
  elevated PowerShell 5.1. Builders take no CLI args and contain
  hard-coded local paths.

The 08 fixed kernel addresses must **not** be reused for 26. The 08 side
has no 26 `vmlinux`, `System.map`, kernel dump, production IKCONFIG or ZV
decoder.

## 4. PSdZData comparison tasks for the server

The Mac repo has **no PSdZData payloads**. It has the 4.63.11 torrent,
download/extract/verify records, CAFD research and extracted firmware
trees. The server PSdZData tree is needed for the items below.

### 4.1 26 kernel and module lineage

Known inputs already in this repo:

- Production APPKERN is SWFL **0000246D** at **130_026_001**. Local extracted
  files:
  - `extract/kernel_130_026_001.img` (4,370,828 bytes, SHA-256
    `5e6a9d5265728aec00740b0ef51d6fb8612ebd6b61551869988d05d599ed14a2`)
  - `extract/kernel_extract/zImage` (4,367,598 bytes, SHA-256
    `57f5bbcb39dc87b0c7c34ceb1d9419d747dfc5340e5c5ac51cc2e47e56fd980c`)
- The 26 kernel strings are `3.1.10-WR3.0.2ax_standard`, build path
  `TEGRA_R19064A-2019-02-07`; the production APPKERN payload starts with
  `5a 56 01` (ZV compression), carries 2,825 `ZV\x01` markers and ends with
  CRC32 `0xe78c2bb0`. The claimed unpacked size is 5,807,812 bytes; no
  independent reproduction or ZV decoder exists yet. Details:
  [ATTACK-PLAN-2026-12-29.md section 10](../reports/ATTACK-PLAN-2026-12-29.md).
- The maintenance kernel in FLSL **0000246E** has an IKCONFIG (Tegra 2x,
  no SECURITY, no stack protector, VMSPLIT_2G), but that is **not** the
  production APPKERN configuration.
- 26 AFS `hfsplus.ko`:
  `extract/afs_root/1410191851/app_fs/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko`,
  94,904 bytes, SHA-256 `f5eab534...ad71`, matching the 08 lab reference.

Please do the following against the server PSdZData:

1. Locate and hash the server's SWFL 0000246D / APPKERN 130_026_001, SWFL
   00002465 (EVFS), SWFL 00002466 (AFS) and compare with the local hashes
   above. Search the full PSdZData tree (including XML/KIS/other categories)
   for any 26 `vmlinux`, `System.map`, symbols, debug package or
   uncompressed APPKERN copy; report exact paths and hashes if found.
2. Reconstruct or decode the 26 production kernel. Target: 5,807,812-byte
   output with CRC32 `0xe78c2bb0` and an intact banner/IKCONFIG. A partial
   decode does not count.
3. From the decoded 26 kernel and the 26 AFS module, verify the production
   configuration (SMP, PREEMPT, NR_CPUS, VMSPLIT, KASLR, stack protector,
   LSM, module loading/relocations, compiler/ABI) and derive the 26 load
   base plus the ROP/workqueue/helper/`msleep` addresses and gadget ISA.
   Do not copy 08 addresses.
4. Compare the 26 `hfsplus.ko` (`f5eab534...`) with the 08 lab reference
   and, if the server has 130.008.003 PSdZData, with Tony's installed 08
   `file_00486.bin` (`0d74d67f...`). Record full differences and whether
   the kernel-side stack frame/offsets are compatible.

### 4.2 CAFD, TRACE/HUTR and coding comparison

- The 26 car reports CAFD `00000DED 003.015.041`; the 08 car has
  `003.015.028`; Xander's 110.x is `003.015.007`.
- The old 4.63.11 verify list already showed
  `cafd_00000ded.caf.003_015_041` present. Compare the server CAFD
  container/name map with the 08 answer values:
  group 3004 `SYSTEM_EINSTELLUNGEN`, byte `0x30040B` = TRACE
  (`00=nicht_aktiv`, `01=ext_tracing`, `02=int_tracing`), which is our
  HUTR byte.
- Comment 25 reports an independent live 130.026.001 F25 with CAFD
  `003.015.041` reading HUTR `0x00` and cleanly coding it to `0x01`
  through normal NCD, no security access. Our 26 car has HUTR/TRACE=01
  written and verified. Verify whether CAFD 003.015.041 defines the same
  byte/values; do not infer debug/SSH from TRACE=01.
- Check the other coding values comment 25 reports for 130.026.001
  (REMOTE_HMI=01, A4A=01, API_APPLE_AUTH_CHIP_ON_OFF=01, TERMINAL_UI=00,
  ENABLE_SW_INFO_REQUEST=01; ENABLE_VIRTUAL_DEVICES/MIRRORLINK absent)
  against the server's 26 CAFD definitions and, if present, the raw NCD.

### 4.3 SWFL/package map and HmiMain3D

- The 26 installed list has 17 SWFLs at 130.026.001:
  245C, 245D, 245E, 245B, 245F, 2460, 2461, 2462, 2250, 2251, 246D,
  2465, 2466, 225E, 225F, 22C4, 268D.
- 08/130.008.003 has 18 SWFL sets; its manifest Appendix B lists versions
  and SHA-256. TedWu716 reports an 18-SWFL US F30 130.008.003 set with
  extras 2467 and 2469, missing 225E, 2468 and 268D, and having 225D/245B.
- Open question Q-030: which SWFL supplies `HmiMain3D` on 26 and on
  130.008.003? The 26 extracted appdirs contain
  `extract/appdirs/hmi/bin/HmiMain3D`, but its source SWFL is not mapped in
  this repo. Check the 26 packages (especially 225E, 225F and 2466) and,
  if available, 08 225D/225E/245B. This is relevant to the CarPlay HMI
  plugin, not to root access.

### 4.4 Availability of 130.008.003 in PSdZData

- The old v4.63.11 tree had **no** 130_008_003 SWFLs; SWFL 2465/2466
  existed only at 010_006_019, 130_016_001 and 130_026_001. Tony's
  130.008.003 data comes from PSdZData **4.02.13** on his side and is not
  transferred.
- If the server has a separate 4.02.13 tree, verify Tony's Appendix B
  hashes (18 SWFL sets, EVFS 1,821 files / 81,244,202 bytes, AppFS 2,058
  files / 245,144,345 bytes, CAFD container 130,681 bytes SHA-256
  `20b0f3f9...bd98`) and report which 08 files are independently verified.
  If it does not, state that plainly; the 08 binaries remain
  owner-approval pending.

### 4.5 Deliverables requested from the server

1. Exact 26 kernel/APPKERN inventory and SHA-256; decoded kernel image and
   production IKCONFIG if possible.
2. 26-specific symbol/gadget addresses needed for the HFS+ workqueue port,
   with the evidence path and offsets.
3. Verified 26 CAFD 003_015_041 comparison and TRACE/HUTR semantics.
4. SWFL-to-component map, including HmiMain3D and the AFS/EVFS/APPKERN
   packages; availability check for 130_008_003.
5. Any PSdZData evidence that closes or changes F-074/F-077/AP-2.1 gaps.

## 5. Current blockers (do not skip)

- 26: no decoded production kernel, no 26 `vmlinux`/`System.map`, no
  re-derived ROP/workqueue addresses, no approved 08 bundle, no restorable
  bench/recovery plan, no working delivery channel (root-helper only), and
  no real CarPlay bench/installer path.
- 08: no shell/SSH; v8 negative with trigger-vs-helper cause unresolved;
  v9 unconfirmed; R2-pure never attempted.
- Owner approval for Tony's bundle is still pending. Do not treat any
  manifest entry as received.
- No 26 car HFS+ write test before a restorable bench and rehearsed
  recovery exist. No public disclosure.

## 6. PSdZData location note

The Mac has only metadata under
`references/psdzdata-2026-12-24/` and extracted trees under `extract/`. The
4.63.11 tree previously lived outside the repo at `/workspace/PSdZData`
(329.9 GB unpacked, pruned to 113 GB); `/workspace` does not exist on this
Mac. Use the PSdZData path on the server and record the exact build/version
and file hashes in the comparison result.
