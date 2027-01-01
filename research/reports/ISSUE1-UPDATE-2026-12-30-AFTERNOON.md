# Issue #1 comments 46-49 - ESP32 USB probe negative, public EVFS patch/SSH implementation and two developer units (2026-12-30 afternoon)

Captured: 2026-12-30 15:00 CET (14:00 UTC); follow-up capture 18:00 CET
(17:00 UTC) with the same 49 comments and comment 49 edited at
2026-12-30T14:24:47Z.
Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
49 comments at capture (previously 45); no comments added or removed between
the two captures.
Full snapshot:
[github-xander-issue-1-2026-12-30-afternoon.md](../references/github-xander-issue-1-2026-12-30-afternoon.md).
Raw data:
[xander-issue1-2026-12-30-afternoon-evidence](../references/xander-issue1-2026-12-30-afternoon-evidence/README.md).
Follow-up snapshot and raw data:
[github-xander-issue-1-2026-12-30-evening.md](../references/github-xander-issue-1-2026-12-30-evening.md),
[evening evidence](../references/xander-issue1-2026-12-30-evening-evidence/README.md).
New external repositories archived:
[BimmerSLO/entrynav1](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md) and
[GoelBiju/entrynav-research](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md).

No public reply, comment or edit was made by this project. Treat all
comments and public repositories as third-party reports; local checks are
marked. No third-party script was run and no car or bench write was made by
this issue-watch run.

## 1. Result in one paragraph

Four new comments (46-49) appeared. **SirNumb (46)** reports an ESP32 USB-gadget
probe of EntryNav1 in field and hybrid mode: ASIX AX88772B and D-Link DUB-E100
profiles mounted but `asix.ko` never bound; only SMSC LAN9512, Prolific PL2303
and CDC-ACM bound, all with zero RX frames. **SirNumb (47) and Eigirdas (48)**
link the new public repository **BimmerSLO/entrynav1**; **GoelBiju (49)**
credits BimmerSLO and says the current working method is **EVFS patching which
requires flashing**, specific at the moment to `130.026.001`, and links
**GoelBiju/entrynav-research**. The two public repositories now document a
bench-verified EVFS patch/UDS flow, a second successful F31 316d unit, raw-UDS
and L3-key requirements, the `04 86` debug switch, and serious side effects
(coding/SVK overwritten, residual flash modes can keep the display dark,
stock-EVFS recovery and F101 `TYPE_46` repair still open). GoelBiju later
edited comment 49 (14:24:47Z) to add that working versions for other
firmwares exist but are untested, and that PSdZData and the root password
are currently required. The user's 26 car
remains unflashed; the public second-car work is a separate developer unit.
No CarPlay installation is claimed by either repository.

## 2. Comment-by-comment

| # | Author | Time (UTC, 2026-12-30) | Content |
| --- | --- | --- | --- |
| 46 | SirNumb | 12:57:29 | ESP32 USB gadget probe in plain field and hybrid mode (CAFD `00000DED`, group `3004`, byte `0x30040B`). Of 27 VID:PID profiles, only SMSC LAN9512 `0424:EC00` (78 driver requests), PL2303 `067B:2303` (11 vendor requests) and CDC-ACM `303A:4004` (2 requests) bound. ASIX AX88772B `0B95:772B` and D-Link DUB-E100 `2001:3C05` mounted (`SET_CONFIGURATION cfg=1 ACK`) but showed 0 vendor/MII/EEPROM requests; `asix.ko` never bound in either mode; 0 RX frames, no ARP from `192.0.2.2`, all scanned ports (22, 23, 3490, 3804 tcp+udp, 3806, 48925 and other internal ports) timed out. Other profiles (`ipheth`, `kaweth`, `cx82310_eth`, `int51x1`, FTDI, CP2102, CH340/341) did not mount or had `reqs=0`. Asks whether ASIX requires full debug mode and whether SMSC/PL2303/CDC-ACM are useful. |
| 47 | SirNumb | 13:40:12 | "Shoutout to u/ClassicLawReader they managed to get ssh working on a car"; links `https://github.com/BimmerSLO/entrynav1`. |
| 48 | Eigirdas | 13:40:34 | Says he found the promising `BimmerSLO/entrynav1` repository, is still updating his PSdZData (slow internet) and is willing to try it. |
| 49 | GoelBiju | 13:55:49 (edited 13:59:31 and 14:24:47) | Credits BimmerSLO; says he iterated with BimmerSLO and lerngaertenforchheim the past night. Current working method: EVFS patching which requires flashing; specific at the moment for `130.026.001`; plan to make it firmware-agnostic, mainly requiring testing. Links `https://github.com/GoelBiju/entrynav-research`; asks Xander whether his proposed chain is different. 14:24 edit adds: "There are working versions for other firmwares, but these are untested" and "At present you will need PSdZData and the root password." |

Comment 49 is the only changed comment: 1-48 are unchanged from the 15:00
capture; no comments were added or removed. Issue metadata: 49 comments,
updated 2026-12-30T14:24:47Z. Xander's repository HEAD was still `8aafe66...`
at 15:00 and 18:00 CET; no new Xander reply or README change was captured.
The comments do not contain a root password, L3/L5 key or firmware.

## 3. Public repositories and what they claim

### 3.1 BimmerSLO/entrynav1 (MIT)

Archived mirror: [references/bimmerslo-entrynav1-2026-12-30](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md),
commit `caa2486a11f9ec775bca61a0a8cc1353c7fa0dbc13dc1699736e519076094716`
(2026-12-30 12:12:15 +0100), 25 files, MIT license. Public release `v1.0.0`
was published 2026-12-30T11:08:16Z; its EXE/ZIP assets (~121 MB total) were
not downloaded, only the source tree was archived.

- Tooling: EVFS SWFL builder for three `SWFL_00002465` versions
  (`010_006_019`, `130_016_001`, `130_026_001`), raw HSFZ/UDS client, Tkinter
  unlock GUI and PSdZData-driven SSH Exploiter GUI.
- Status: README says the `130_026_001` profile and full procedure were
  executed manually on their bench unit on 2026-12-29; the other two profiles
  are offline-built and hash-verified only; the new CLI/GUI wrapper had not
  been run end-to-end on a live HU at this commit.
- Prerequisite: update the HU to the latest matching I-Step/PSdZData first
  (for example with E-Sys/ISTA), then use the same PSdZData for the tool.
- Flash path: raw HSFZ/UDS, session 02 + L3 SecurityAccess (BTLD 00001ABA),
  car's own 13-byte F15A, EVFS erase, three download segments (8-byte size
  header, LZMA stream, 396-byte stock SWE descriptor), CheckMemory, reset.
  L3/L4 keys are derived from selected PSdZData at runtime; the root password
  is checked against the stock EVFS crypt hash. No key/password/firmware is
  in the repo.
- Finalization: after temporary root, write `/var/opt/firewall/switch` =
  `04 86`, restore the original `debug_mode_manager-3.9.0`, reboot; stock
  code then enables SSH. The EVFS container remains patched; the stock SWE
  descriptor is preserved; patched `CheckMemory` is `71 01 02 02 01` by
  design; stock restore returns `71 01 02 02 00`.
- Hashes: stock manager `85d94a...`; patched manager `0ed3d47b...`; stock
  EVFS SWFL `6ed24c...`; BimmerSLO bench image `a44b39...`.
- E-Sys role: `docs/TECHNICAL.md` says the first E-Sys run was a whole-HU
  update of the same 130.026.001 set and a PDU capture; E-Sys did not provide
  an authorisation key for the EVFS write, which used the L3 key and UDS
  sequence. E-Sys was used later for recovery/coding.
- FIS: the repo reports FIS triggered a reboot loop during earlier testing
  when the modified manager was active; the final procedure restores the
  original binary before reboot, avoiding FIS; FIS scan state 3 was recorded.

### 3.2 GoelBiju/entrynav-research (no license)

Archived mirror: [references/goelbiju-entrynav-research-2026-12-30](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md),
commit `a098347164462dda05c4380d202d465feee60126`
(2026-12-30 06:16:52 +0000), 34 files. No license file and GitHub API license
`null`; keep as private reference only, not for redistribution.

- The README reports two developer units: a bench unit and a second 2018 F31
  316d test car (130.026.001, BTLD `00001ABA`, CAFD `003.015.041`, 23 SVK).
  The project's own 2015 BMW 318d was not flashed; it performed no vehicle
  writes.
- The second car used its own F15A, 7,403 blocks in 1,546.8 s, got root SSH
  after about 61 s on the patched boot, wrote switch `04 86`, restored the
  stock manager and rebooted; SSH returned.
- Side effects: the raw EVFS flash overwrote vehicle-specific `/coding` and
  the SVK; NCD/CPS and six `/coding` files had to be restored from the car's
  own pre-flash backup. Residual flash/CommunicationControl state kept the
  display dark until cleanup. F101 still shows `SWFL_00002465` as a
  `TYPE_46` placeholder; stock-EVFS restore, cold-power persistence and the
  final CheckMemory value remain open. CarPlay was not installed.
- Evidence limits: the second handoff's archive/package manifests verified
  (77/77 and 69/69), but raw second-car flash/live logs were not included;
  the first pack's 12 manifest hashes matched. The public repo's builder
  reproduces the second-car image `2e575f98...` offline; BimmerSLO's builder
  produces the bench-tested `a44b39...`. The repo says its own car is still
  untested and stock recovery is not proven.
- Goel's README says E-Sys was not required for the raw EVFS write; it was
  used for the PDU capture and later CAFD/SVK repair. The L3 key was supplied
  privately and is not published.

## 4. Local checks and evidence separation

- **Archive integrity:** the 45-comment JSON became 49 at 15:00; comments
  1-45 were unchanged then. The 18:00 capture found the same 49 comments
  with only comment 49 edited at 14:24:47Z (added sentences above); no
  comments were added or removed. Issue metadata is 49 comments, updated
  `2026-12-30T14:24:47Z`. Both snapshots (49 sections each), raw JSON and
  checksums are archived under `references/`.
- **Patch hash locally reproduced:** our 26 EVFS binary
  `debug_mode_manager-3.9.0` (29,052 bytes, SHA-256 `85d94a...`) has the old
  bytes at `0xAC20`; replacing them with `0000a0e31eff2fe1` yields SHA-256
  `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0`,
  matching BimmerSLO and GoelBiju. This confirms the patch/manager hash, not
  the flash or boot.
- **ASIX driver is present locally:** our local AFS module tree contains
  `asix.ko`, `edimax_asix.ko`, `usbnet.ko`, `smsc95xx.ko`, `pl2303.ko`,
  `usbserial.ko`, `cdc-acm.ko`, `cdc_ncm.ko` and others; `base.conf` lists
  `usbnet` and `asix`; `96-ethDLink.rules` names DUB-E100 (`2001:3c05`) and
  `0b95:772b` as `usbDLink0` and calls `startNET.sh`, which only runs
  `ifconfig usbDLink0 192.0.2.2 up`. SirNumb's negative ASIX/D-Link result
  is therefore **not explained by an absent driver**, but remains a single
  unreplicated ESP32 experiment without logs; the reason it did not bind
  (emulation, mode, timing or unit) is unknown.
- **Third-party reports vs our checks:** the two developer-unit claims,
  coding/SVK overwrite, display cleanup and open restore items are reports
  from the public repos, not re-run by this project. We did not execute the
  public tools, flash any unit, or modify `extract/`.
- **Relation to our earlier context:** F-088's owner-supplied description
  (NBT Evo reverse-engineering GitHub, E-Sys rejected, DeepSeek direct
  connection, PSdZData) is partly consistent with the public record:
  BimmerSLO confirms PSdZData and raw UDS, and says E-Sys was used for PDU
  capture/initial update, not for the EVFS write. Neither public repo
  mentions "E-Sys rejected", DeepSeek or an NBT Evo repository; those details
  remain unverified. The "NBT Evo reverse engineering" phrase still does not
  resolve to a named repository in this evidence.
  GoelBiju's research notes separately assess
  `vandelayautollc/nbt-evo-reversing` at `e967503` as an NBT Evo 007.xxx
  project whose FSC-public-key replacement and `starter.cfg`/`OPT_DEBUG`
  flashing do not transfer to EntryNav1. That is a plausible referent for
  the earlier "NBT Evo reverse engineering GitHub" phrase, but it is not
  linked by BimmerSLO or GoelBiju to the working EVFS chain. It was not
  mirrored here because it is NBT-Evo-specific and its script contains
  inline NBT Evo payload/key material; only GoelBiju's assessment is
  archived.
- **Our 26 car:** the user's 26 car remains unflashed; our project's
  concurrent reference-unit flash reports (separate 130.026.001 unit, using
  the `2e575f98...` image) are not a flash of the owner's 26 car. The public
  second-car work and our reference-unit work overlap in method and image
  details but are not treated as independent proof for the owner's car.

## 5. Assessment and impact

- **EVFS patch/SSH is now the strongest documented route for 130.026.001.**
  Public code, two developer-unit reports and hash/offline checks support it.
  It is still a **destructive flash**, not a no-flash or remote exploit: it
  needs UDS programming access, L3 key/PSdZData, the car's own F15A, a
  coding/SVK backup and recovery planning. It overwrites `/coding` and the
  SVK, can leave the display dark until cleanup, leaves the EVFS container
  patched and the F101 `TYPE_46` placeholder open, and has no proven brick
  recovery.
- **Do not flash the 26 owner car yet.** First confirm the exact EVFS SWFL,
  HWEL/BTLD/CAFD/SVK/F15A and coding backup on a restorable bench; compare
  the `a44b39...` and `2e575f98...` images and the two builders; validate
  cleanup, stock restore and F101/SVK repair. The daily car is not the first
  test. The 08 car is 130.008.003 and must not receive these 130.026.001
  images or instructions.
- **ESP32 USB result (46) is a useful negative, not a dead-end proof.**
  ASIX/D-Link did not bind in field/hybrid, while the drivers are present
  locally; this deserves a controlled reproduction with logs and real
  dongles. The bound SMSC LAN9512/PL2303/CDC-ACM paths had zero RX frames
  and are not a shell route today; serial-console possibilities remain a
  bench-only research question. The EVFS ENET SSH route makes the dongle
  route less urgent.
- **No CarPlay result:** BimmerSLO and Goel both state CarPlay is not
  installed; the EVFS method only opens root/SSH. HMI/MFi/USB/bench remain.
- **Updated prerequisites (comment 49, 14:24 edit):** GoelBiju says working
  versions for other firmwares exist but are untested, and that PSdZData and
  the root password are currently required. BimmerSLO's README matches the
  narrower claim: 130_026_001 is bench-verified; 010_006_019 and 130_016_001
  are built offline only. The root password is a login prerequisite, not a
  replacement for the EVFS flash; no password/key value is repeated here.
- **Xander's reply is still outstanding:** comment 49 asks whether his
  proposed chain differs. No public reply was made by this project.

## 6. DB, plan and counts

- Added **F-092** (public EVFS patch/SSH implementation and two developer
  units; coding/SVK side effects and open restore), **F-093** (SirNumb ESP32
  USB probe), **S83** (49-comment snapshot), **S84** (BimmerSLO mirror),
  **S85** (GoelBiju mirror), **S86** (18:00 snapshot with edited comment 49),
  **U14** (BimmerSLO bench unit), **U15**
  (GoelBiju owner 2015 318d), **U16** (reported second F31 316d), **Q-044**
  and **N-045** (safe EVFS reproduction/restore), **Q-045** and **N-046**
  (ASIX/hybrid and serial-module probe).
- Updated **F-087** (public implementation/evidence), **F-088** (E-Sys role
  clarified; E-Sys-rejected/DeepSeek/NBT-Evo still unverified), **F-038**
  (stock SWE descriptor preserved; no re-signing), **F-066** (ESP32 ASIX
  negative), **F-080** (FIS reboot-loop report and stock-binary restore),
  and **F-086** (ClassicLawReader/BimmerSLO attribution link, brick claim
  still unverified).
- Counts: **93 findings, 86 sources, 16 units, 45 open questions and 46 next
  steps**.

## 7. Sources and artifacts

- [49-comment snapshot](../references/github-xander-issue-1-2026-12-30-afternoon.md)
- [Raw evidence and checksums](../references/xander-issue1-2026-12-30-afternoon-evidence/README.md)
- [18:00 snapshot with revised comment 49](../references/github-xander-issue-1-2026-12-30-evening.md)
- [18:00 raw evidence and checksums](../references/xander-issue1-2026-12-30-evening-evidence/README.md)
- [BimmerSLO/entrynav1 mirror and provenance](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md)
- [GoelBiju/entrynav-research mirror and provenance](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md)
- [BimmerSLO technical notes](../references/bimmerslo-entrynav1-2026-12-30/docs/TECHNICAL.md)
- [BimmerSLO results](../references/bimmerslo-entrynav1-2026-12-30/docs/RESULTS.md)
- [GoelBiju EVFS evidence assessment](../references/goelbiju-entrynav-research-2026-12-30/docs/evfs-evidence-assessment-2026-12-30.md)
- [GoelBiju second-car handoff assessment](../references/goelbiju-entrynav-research-2026-12-30/docs/evfs-second-car-handoff-2026-12-30.md)
- [Previous 45-comment analysis](ISSUE1-UPDATE-2026-12-30-EARLY.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)

No public post was made; no third-party tool was executed; no flash, write
or vehicle test was performed by this issue-watch run.
