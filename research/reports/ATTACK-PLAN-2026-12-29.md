# CarPlay access and exploit plan - all routes, car-test status, HFS+ and delivery

Updated: 2026-12-30 18:05 CET
Final target: owner F31 EntryNav 1, SW 130.026.001 ("26"), with a working
CarPlay installation delivered through the installer.
Possible validation bench: the issue #1 "testing unit", only if it is a
separate, restorable unit.
Related documents:
[CarPlay guide](../docs/CARPLAY-GUIDE-EN.md),
[CarPlay testing without a car](CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md),
[Issue #1 comment intel audit](ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md),
[issue #1 comments 24-26](ISSUE1-COMMENTS-24-26-2026-12-29.md),
[26-comment snapshot](../references/github-xander-issue-1-2026-12-29.md),
[issue #1 evening update 27-29](ISSUE1-UPDATE-2026-12-29-EVENING.md),
[29-comment snapshot](../references/github-xander-issue-1-2026-12-29-evening.md),
[Xander README 2026-12-29](../references/xander-sdk33-2026-12-29/README.md),
[issue #1 late update 30-32](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md),
[32-comment snapshot](../references/github-xander-issue-1-2026-12-29-late.md),
[Mathis MINI CarPlay repo](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md),
[issue #1 night update 33-44](ISSUE1-UPDATE-2026-12-29-NIGHT.md),
[44-comment snapshot](../references/github-xander-issue-1-2026-12-29-night.md),
[issue #1 early update 45](ISSUE1-UPDATE-2026-12-30-EARLY.md),
[45-comment snapshot](../references/github-xander-issue-1-2026-12-30-early.md),
[issue #1 afternoon update 46-49](ISSUE1-UPDATE-2026-12-30-AFTERNOON.md),
[49-comment snapshot](../references/github-xander-issue-1-2026-12-30-afternoon.md),
[18:00 snapshot](../references/github-xander-issue-1-2026-12-30-evening.md),
[BimmerSLO repository](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md),
[GoelBiju research repository](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md),
[Casto Flasher snapshot](../references/castoflasher-2026-12-29/README.md),
[SWFL-mod SSH lead](SWFL-MOD-SSH-LEAD-2026-12-29.md),
[chat screenshot lead](../references/swfl-mod-lead-2026-12-29/README.md),
[EVFS debug patch/SSH report](EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md),
[EVFS patch screenshots](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md),
[questions for the other owner](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md),
[08 owner answers analysis](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md),
[Tony follow-up answers analysis](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md),
[archived 08 answers](../references/other-owner-answers-2026-12-29/README.md),
[remaining asks for Tony](REMAINING-ASKS-TONY-2026-12-29.md),
[server handoff and PSdZData comparison tasks](../docs/00_SERVER-UEBERGABE-2026-12-29.md),
[bundle status and root-helper/shell answer](TONY-BUNDLE-STATUS-2026-12-29.md),
[reproduction harness](../repro/tony_hfsplus/README.md),
[debug-mode switching](DEBUG-MODE-SWITCHING-2026-12-28.md),
[issue #1 comments 17-23](XANDER-ISSUE1-UPDATE-2026-12-28.md),
[FLIC blocker and HFS+ assessment](CAR26-FLIC-BLOCKER-2026-12-28.md),
[08 root/SSH and CarPlay verdict](ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md),
[Tony HFS+ USB v19 package review](TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md),
[Tony ENTREGA USB 08 review](TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md),
[v19 archive](../references/tony-hfsplus-v19-2026-12-29/README.md).

Status note (2026-12-30 03:12 CET): this plan was last updated for
issue-comment intake. Concurrent remote reports dated 2026-12-30
01:04-03:04 CET document reference-unit 130.026.001 bootstrap/flash, root
SSH, coding restore and CarPlay probes
([FLASH-RUN](CAR26-FLASH-RUN-2026-12-30.md),
[CODING-RESTORE](CAR26-CODING-RESTORE-2026-12-30.md)); they are outside
this comment-45 update and are not re-analyzed here. No public post was
made.

**ENTREGA_USB_08 delivery (received 2026-12-30):** the requested files zip arrived: base pair, v19 raw/meta/monitor/writer, nine sanitized v1-v9 builders, corrected 72-ID answers and 08 vmlinux/config/ROP/NCD. All 21 MANIFEST rows verified; v19 and all nine builders reproduce documented raw/USB hashes. 198 of 213 manifest originals still missing; v19 remains offline. See [review](TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md).

**v19 package (received 2026-12-30):** the 08 side supplied a v19 HFS+
USB builder, original README and USB image. It is an offline build only
(direct debug firewall via iptables-restore plus root nc on TCP 65200,
120 s SysRq marker if no client). No field result; base pair, metadata,
monitor and writer are still missing; all addresses are 130.008.003-only.
See [v19 review](TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md). Do not test it
on 26 or 08.

**Issue #1 comments 46-49 (captured 15:00/18:00 CET):** public
BimmerSLO/entrynav1 (MIT) and GoelBiju/entrynav-research now document the
EVFS patch/UDS/SSH method for 130.026.001: raw HSFZ/UDS + L3/PSdZData,
stock SWE descriptor preserved, stock manager restored, switch `04 86`,
CheckMemory mismatch expected. BimmerSLO reports its 130_026_001 profile
bench-executed 2026-12-29; GoelBiju reports two developer units and warns
about coding/SVK overwrite, residual flash-mode dark display, open
stock restore and F101 TYPE_46. GoelBiju's 14:24 edit to comment 49 says
other-firmware builds are untested and PSdZData + root password are
currently required. SirNumb's ESP32 probe reports ASIX/D-Link do not bind in
field/hybrid while SMSC LAN9512, PL2303 and CDC-ACM do. Neither repo claims
CarPlay; this watch ran no tool or flash; the owner 26 car remains unflashed.
See [afternoon report](ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).

## 1. Goal: CarPlay, not root for its own sake

The deliverable is a **working CarPlay installation on the 26 car**, with a
reproducible installer flow and a verified rollback. Root/SSH, debug mode,
DLT and kernel exploits are access enablers, not the final product. A root
shell without a working CarPlay session is only a milestone.

### 1.1 Definition of done for CarPlay on 26

1. **Access milestone:** a repeatable root/SSH path (or installer access
   path) exists on the 26 car, with backup/readback/rollback.
2. **Installer handoff:** a gated installer build accepts the 130.026.001
   profile, backs up the prior state, installs the payload and can restore it.
3. **HMI integration:** CarPlay can be opened and left safely from the stock
   iDrive UI (menu entry, focus, overlay/show-hide, reverse-camera and PDC
   priority). The HMI plugin is currently missing from the installer payload.
4. **CarPlay session:** a real iPhone enters CarPlay and the 26 HU shows the
   CarPlay picture, accepts touch/iDrive input and plays audio; the microphone
   works.
5. **Vehicle safety:** no unarbitrated audio, camera/PDC failure, white
   screen, reboot loop or lost stock function during or after the test.
6. **Reversibility:** uninstall/rollback returns the unit to the documented
   prior state and the car still starts and drives normally.
7. **Evidence:** display, audio, microphone, input, fault/rollback behavior
   are recorded privately; the result is labelled tested or untested.

### 1.2 CarPlay status today (must be stated plainly)

- **No verified end-to-end CarPlay installation exists on any real
  EntryNav1 in this project yet.** Display, audio, microphone, touch, iDrive
  integration and reverse-camera behavior on a real HU are all untested.
- **26 car:** it is the installer target, but CarPlay has never been
  installed or tested on it. Gate 6 of the 26 low-risk plan was not reached;
  the car currently has no root/SSH and no CarPlay.
- **08/130.008.003 work:** no OEM CarPlay stack, unit, binary, coding or FSC
  exists. A native/ported research port is required; there is no installer
  for it today, and no CarPlay session has been demonstrated on that branch.
- **Installer 0.10.0 field run:** it ran on the 130.008.003 car (outside its
  supported 130.026.001 / 130.016.001 profile), wrote HUTR=01 and verified it,
  but **did not install CarPlay**. It left no install backup, service test,
  rollback or restore lock. It has never been run on the 26 car, and the
  released EXE does not contain the software-profile gate.
- **Phase-1 payload:** the installer contains a phase-1 payload (EntryNav 1
  HAL, supervisor/cleanup scripts, `entry-carplay.service`, installed under
  `/var/local/data/EntryCarPlay`). It waits for an Apple USB device and starts
  the receiver, but it **does not include the HMI plugin
  (`EntryCarPlayDW`)**, has no iDrive menu/show-hide integration and no
  reverse-camera priority. The payload has no real-HU run.
- **Hardware and coding constraints from issue #1:** the 2015 EntryNav1
  design has **no Wi-Fi** and **USB is host-only**; an Apple MFi
  authentication chip is **optional over I2C** and its population on the 26
  unit is unverified. The 130.008 coding read reported
  `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`, `REMOTE_HMI`, `A4A` and
  `ENABLE_SW_INFO_REQUEST` active while `ENABLE_VIRTUAL_DEVICES` and
  `MIRRORLINK` are absent. Xander's 110.x CAFD enumeration found only
  `DEBUG_HCI_TRACE_EIN_AUS` (BT HCI tracing) among the `DEBUG_` names; no
  debug-mode or CarPlay coding flag is identified. The offered 130.011
  coding dump is an input to F1 and CP1, not proof of CarPlay.
- **Test reality:** host tests and QEMU can verify logic and UI fragments,
  but they cannot validate the EntryNav1 receiver chain (Apple auth chip,
  USB role/config, NCM, display, audio, touch, input). A real EntryNav1
  bench or car with a real iPhone is required; laptop-side CarPlay and
  cemck's screenshots are development evidence only.
- **External emulator/simulator:** an external QEMU-HMI setup reports a
  laptop-side CarPlay session with the iPhone on the laptop; cemck's three
  screenshots show an iDrive/CarPlay-like emulator UI. Neither is proof of
  on-HU code execution or a real CarPlay installation on the 26 car.
- **External MINI EntryNav1 CarPlay lab (Mathis, issue #1 comments 30-32):**
  a paused GPL-3.0 MINI F55 (HWEL `000019F7 004.003.003`) project. Its real
  **Mac + iPhone** lab reached trusted Lockdown -> CarKit SSL -> iAP2 control
  channel 10/4096 -> `1D00 -> 1D01 -> 1D02` -> `AA00` certificate request,
  but no MFi provider/certificate was present: no Apple authentication
  success, no projection and no head-unit runtime. Stock MINI USB audio,
  metadata, artwork and rotary control worked; album-art refresh was far too
  slow for a moving-video path. USB/NCM candidates were found in iPhone
  configurations 5 and 6; QEMU ARM/video/RTSP tests are synthetic only. This
  is lab evidence for CP1/CP2a, not CP4/CP5 proof. See
  [MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md).
- **Ruled out:** OEM CarPlay activation via FSC/6CP/coding, MMI boxes and
  head-unit swaps are not routes in this project. The only CarPlay route in
  scope is the native/ported EntryNav1 stack plus installer.
- **Night update (comments 33-44, 2026-12-29 22:57 CET):**
  - the root password was posted publicly in comments 41-42 (moreply,
    concurred by GoelBiju) and matches our verified 130.x credential. This
    changes secrecy only: no shell/SSH is demonstrated, our 26 car still has
    port 22 closed, and F028 remains gated by session 0x60 + L5 SA 0x15.
    Hashcat detail in comment 44 (8x RTX 5090s, ~2h15m, ~7% trialing) is a
    self-report. Old 010.006.019 has a different MD5-crypt hash, so the same
    password is not universal across all branches.
  - Xander (comment 33) says he has moved substantially further on 110.x and
    may use a root password soon, but is withholding the newer findings until
    a reciprocal exchange or a demonstrated shell; his repo is still at
    `8aafe66`. No 110.x artifacts or shell have been delivered.
  - GoelBiju (36) relays an unverified claim that a private team has the L5
    private signing key behind Casto Flasher; moreply (38) describes SWE
    Creator/ESYS signing of SWFL/BTLD/SWFK, while Goel (39) says the ESYS key
    is L3/L4 coding-only, not L5 debug. The public Casto Flasher pages
    fetched 22:58 CET show a consumer feature store (Remote Start, Top Speed
    Limiter, CarLink for NBT EUR159, CarLink for CIC coming soon) with no
    EntryNav1, CarPlay, L5 or SWE Creator claim. Treat as an unverified lead;
    no key, signature or shell was obtained.
  - moreply (43/44) offers cemck hardware ("3 units" in the comment body vs
    "10 units" in comment 44's quote; F30/F10 new/old bootloader, D-Link,
    eMMC reader). Potential Q-027 bench input, but unverified and addressed
    to cemck; no contact by us.
- **Private SWFL-mod lead (screenshot received ~23:02 CET):** an unnamed
  private-chat contact relays that a third person ("the classic law reader
  guy") got SSH open via a "swfl mod trick"; the contact explicitly guesses
  he modified SWFL files and "mentioned about the hash", then corrects
  "half bricked the files" to "bricked his device". No unit, branch, SWFL
  ID, file, command, log, SSH proof or recovery is provided. This is an
  unverified secondhand lead (F-086), not evidence that SWFL can be
  modified/re-signed or that SSH works. It is thematically close to the
  night SWE Creator/ESYS signing claims (F-085) but resolves neither the
  L3/L4-vs-L5 question nor any signature bypass. The alleged brick is a
  warning: no SWFL modification/flash on 26 or 08 without a restorable
  bench, full dump and rehearsed recovery. Q-040/N-040: obtain details
  privately via the chat intermediary; details:
  [SWFL-MOD-SSH-LEAD-2026-12-29.md](SWFL-MOD-SSH-LEAD-2026-12-29.md).
- **Reported EVFS patch + UDS flash + SSH root (group-call screen share,
  ~23:21 CET):** a screen-shared report claims an operator patched EVFS
  `debug_mode_manager-3.9.0` at `0xAC20` (`f0 4f 2d e9 95 de 4d e2` ->
  `00 00 a0 e3 1e ff 2f e1` = `mov r0,#0; bx lr`), rebuilt the EVFS UBIFS
  node/CRC, UBI image and LZMA SWFL, flashed it via a "captured EntryNav1
  UDS flash sequence" (~1,238 s), and after reboot reportedly had SSH 22
  and DLT 3490 open plus `uid=0(root)` (armv7l, kernel
  3.1.10-WR3.0.2ax_standard; SSH-2.0-OpenSSH_5.2). `CheckMemory` reportedly
  returned `71 01 02 02 01` with the "stock SWE descriptor preserved".
  **Locally verified:** the exact old bytes are at `check_debug_mode`
  (virtual `0xAC20`, file offset `0x2C20`) in our 26 EVFS binary; the new
  bytes are the proposed return-0 stub; return 0 selects the debug branch
  in the boot `automatic` path and calls `check_and_set_sshd(true)` plus
  debug ASIX/Edimax/rules/debug-mode setup. **Not verified:** unit/branch,
  SWFL/EVFS IDs, image hashes, the UDS sequence and its access
  prerequisites, how the modified EVFS passed SWE/signature validation,
  terminal/logs beyond a pasted `SSH-2.0`/`uid=0` fragment, stability
  (report notes a reset/possible sshd or kernel issue during "legacy
  handshake") and recovery. A third screenshot (23:22:01) confirms the
  "rebooted once after the patch and SSH came back" persistence line and
  "Success - SSH is open..." text. Project-owner context (~23:32 CET;
  F-088/S78) says the operator used an "NBT Evo reverse engineering" GitHub
  project, E-Sys rejected an attempt, his DeepSeek then connected directly
  to the unit, and PSdZData ("psdza data") was used. Exact repo/commit,
  E-Sys error/stage, direct-connection transport/UDS security and PSdZData
  version/role are unverified; a quick repo search found no exact match.
  This may explain avoiding E-Sys client checks, not ECU-side SWE
  acceptance. Related to the SWFL-mod/bricked-device lead
  (F-086) and SWE/L5 claims (F-085), but not proven same method/unit.
  If reproducible on 26 it would be a direct persistent debug/SSH route
  bypassing F028/L5 and HFS+ delivery; CarPlay still needs HMI/MFi/bench.
  **No EVFS modification/flash on 26 or 08; need restorable bench, full
  dump and recovery rehearsal first.** Details:
  [EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md);
  Q-041/N-041.

## 2. Current access baseline (2026-12-29; 08 answers + Tony follow-up added 02:42 CET)

- **Debug mode:** not a menu or coding switch. It needs root, code execution
  as `udsdiag` or `hbcom` (setuid manager mode 04750 root:udsdiag; `hbcom` is
  in group `udsdiag`), an L5-signed F028 start, or physical UART.
  `TRACE/HUTR=01` opens hybrid DLT only. Details:
  [DEBUG-MODE-SWITCHING-2026-12-28.md](DEBUG-MODE-SWITCHING-2026-12-28.md).
- **26 car:** offline from the laptop at 00:22 CET (TCP 3490, 22, 65200 and
  1038 unreachable). No root or `hbcom`/`udsdiag` shell, no L5 signer, no UART
  access, no CarPlay.
- **26 car network baseline:** HUTR/TRACE=01 is written and verified. After
  the required reboot, `eth0` at 203.0.113.10 exposes only DLT TCP 3490;
  3804/3806 and all 13 DSI high ports return RST; 22/1038/20000/20002/65200
  are closed. `usbDLink0` was never tested because no supported adapter was
  available.
- **Community 26 update (comment 25, 2026-12-29):** DjSpacies reports a live
  130.026.001 F25 X3 with CAFD 003.015.041 that read HUTR `0x00` and coded
  it to `0x01` with normal NCD, clean readback and reboot, no security
  access; a DUB-E100 (2001:3c05) is ordered for a first live usbDLink0 bind
  test. This is a third-party F25 report, not a 26 F31 result. Our 26
  usbDLink0 remains untested.
- **Community evening update (comments 27-29, 2026-12-29 18:31 CET):**
  - comment 27 asks whether the ordered DUB-E100 is Rev B1 (AX88772B,
    2001:3c05) rather than D1; unresolved; the actual USB product string +
    VID/PID must match `96-ethDLink.rules` before a usbDLink0 test;
  - comment 28 reports a new 010.x F30 320i (HWEL 000019F7, BTLD
    00001ABA 010.011.013, MV 010.012.001) that the esysmax tool calls
    `HU_NBT`; kdrcoding USB-stick SSH failed; identity unresolved (U10);
  - comment 29 + Xander README commit `8aafe66` (static 130.x analysis,
    still no code exec): FIS is detection-only and does not monitor
    `/system/bin` or `/opt/system/etc`; hybrid opens DLT/UDS and a root
    Speech data port on eth0/usbDLink0 but no SSH; KISU's normal path
    verifies before extraction, while a second control-command path to
    `/tmp/kisu/control_command_chk/` has no visible verify call and unsafe
    libarchive/path handling; AA coding is ruled out. The KISU second path is
    a concrete new static lead, not an exercised exploit. Details:
    [ISSUE1-UPDATE-2026-12-29-EVENING.md](ISSUE1-UPDATE-2026-12-29-EVENING.md).
- **HFS+ 08/130.008.003:** the 08 operator (answers 2026-12-29) confirms all
  v1-v8 field runs were on **Tony on Reddit's** 2015 US EN1 field car
  (CAFD 003.015.028; not XanderSDK33's 110.x F31),
  which is not the comment-22 testing unit and not TedWu716's 2016 F30.
  The chain is a root-directory `a.mp3` catalog record with
  `entrylength=1008` -> `hfsplus_readdir` stack overflow -> fixed 08 ROP
  addresses -> `schedule_work` -> `__call_usermodehelper` -> root
  `/bin/sh -c <script>` from a kworker. v3/v5 foreground SysRq markers and
  v5 helper execution prove the root helper; v1 is **not** a genuine proof;
  v4-v8 delivery failed; the v7 white screen is an HBMost SIGABRT, not root;
  v8 was negative; v9 was written to USB on 28/12 but has no validated field
  result. No shell/SSH/listener/`uid=0` was ever obtained. The 08 car is a
  street car, not a restorable bench: no NAND/eMMC dump, UART/card-edge/
  service recovery, backup, supported adapter or iPhone/CarPlay bench.
  Follow-up (T-01..T-20) adds a **complete 213-file manifest** (196,059,720
  bytes) with hashes, but **all files are transfer=pending Tony's owner
  approval**, no channel is established and none are transferred; the
  corrected 72-ID answer file (`8ca8d376...`) is also not yet in hand. The
  original 08 NCD read (2026-12-05, CAFD 003.015.028, 2,590 bytes) shows
  TRACE/HUTR=`0x00`; raw NCD is withheld for identifiers/owner approval.
  Details:
  [OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md)
  and
  [TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md).
- **HFS+ 26/130.026.001:** the `hfsplus.ko` module has the pre-fix
  `hfsplus_readdir` overflow (SHA-256 `f5eab534...ad71`, at `0x4a64`,
  frame 860, `hfsplus_bnode_read` at `0x4bf8` and `0x4d3c` with
  attacker-controlled `fd.entrylength`). **Module correction:** installed 08
  `hfsplus.ko` is `0d74d67f...`, while our 26 AFS module `f5eab534...` matches
  the 08 **lab reference** used by validators. `.text` is identical
  (`8efbea6f...`); only 22 bytes in two `.rodata.str1.4` source-path strings
  differ. So program code matches, but the module SHA differs and kernel
  equivalence is **not** established. No 26 exploit image, 26 kernel
  symbols, 26 port or 26 test exists. The 08 side has no 26 `vmlinux`/
  System.map/ZV decoder and warns all 08 kernel addresses are 08-only.
- **26 kernel / ZV:** production APPKERN 246D is ZV-compressed (`5a 56 01`).
  A public 130.026.001 analysis reports an unpacked size of **5,807,812
  bytes** and CRC32 **`0xe78c2bb0`** matching the trailing CRC, plus a decoded
  IKCONFIG. Our repo has no ZV decoder and no 26 `vmlinux`/`System.map`.
  Preliminary scan: 2,825 `ZV\x01` headers and 13 `ZV\x00` markers; details
  in the appendix.
- **F028:** static gateway analysis and independent F31/F25 reports show
  status/stop gate-free; start (`31 01 F0 28 01`) requires session 0x60 and
  SecurityAccess level 0x15. The L5 key is missing, no forge or downgrade
  exists, and online ISTA/AOS is the only plausible signer and is untested.
  F028 start was not sent on the 26 car in our sessions.
- **Community cross-checks incorporated from issue #1:** F028 status and the
  session gate were independently measured on an F25 (comment 12) and a
  110.x F31 (comments 13, 19). U09/130.011.001 adds a 130.011 read-only data
  point with `27 01 -> 7F 27 7F` and offers a coding dump (comment 17).
  GoelBiju independently cracked the root DES hash (comment 15), matching
  our verified 130.026.001 credential. Xander's 110.x CAFD enumeration found
  only `DEBUG_HCI_TRACE_EIN_AUS` (comment 14). None of these opens a
  debug/SSH/CarPlay coding path so far.
- **Hardware teardown from comments 8-10 (Xander):** the board harness
  "Debug UART" goes to the secondary MCU (MPC5668 via MAX3221E), **not the
  Tegra**; there is no async UART on reachable baseboard test points and
  the Tegra UART/USB0/JTAG cross the NVIDIA VCM card-edge. The baseboard
  carries a W25Q32 SPI device (possible BCT source) and eMMC/NAND for the
  Linux filesystems. These findings tighten the physical routes in R17/R18
  and D2/D5; they are not yet verified on the 26 unit.
- **Issue #1:** 23 comments at 00:11 CET, comment 23 newest. Comment 22 is the
  project account's public request to cemck; comment 23 asks cemck the
  entry-point, firmware-scope, recovery and sharing questions. All 23
  comments were audited against the repo and this plan; see
  [ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md](ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md).

### 2.1 What is still missing for the 26 HFS+ exploit (after Tony's follow-up)

1. **26 kernel symbols and image.** No 130.026.001 `vmlinux`, `System.map`,
   kernel dump, production IKCONFIG or decoded ZV image; the 08 operator
   has none and cannot connect us to the source behind mahmoodali's public
   result. The 26 production kernel remains ZV-compressed and no decoder
   exists in this repo. The public mahmoodali 5,807,812-byte/CRC32
   `0xe78c2bb0` claim is not yet independently reproduced.
2. **26-specific chain and equivalence checks.** The module `.text` match
   removes one uncertainty only. Re-derive for 26: kernel load base and all
   ROP gadget/workqueue/helper/msleep addresses; KASLR/canary/LSM; build
   config (SMP/PREEMPT/VMSPLIT), compiler; struct offsets (`subprocess_info`,
   `work_struct`/workqueue, completion, task/cred/addr_limit) and
   `kernel_execve`/UMH code; gadget ISA; module load/relocations and
   `hfsplus_readdir` stack-frame offset; trigger/mount/readdir behavior;
   26 delivery ports/firewall/listeners. The fixed 08 addresses
   (`0x80008000` base, GCAP/ROP/__call_usermodehelper/schedule_work/msleep)
   must not be reused.
3. **Owner approval and actual 08 transfer.** The complete 213-file manifest
   (196,059,720 bytes) with sizes/SHA-256 is now supplied, but every entry is
   `transfer=pending owner approval`, no channel is established and no files
   have been sent. Raw NCD/logs/EVFS/AppFS need owner approval and
   sanitization; sanitized copies hash differently. The corrected 72-ID
   answers file (`8ca8d376...`) is also still held by Tony. The bundle is
   reference-only for the 26 port.
4. **Restorable bench and recovery.** The 08 car is not a bench and has no
   recovery path; the 08 operator has no bench/donor. The comment-22
   testing unit is unresolved (Q-027/N-027). No 26 HFS+ write test until a
   bench, a rehearsed restore and the 26 gates exist.
5. **Delivery channel.** Root-helper execution is proven, but there is no
   working shell/SSH package. v4-v8 failed from background `/dev/null` jobs,
   blocked eth0 ports (3490/65200/8888), Windows Public profile and
   intermittent trigger timing; v8's trigger-vs-helper cause is unresolved,
   and v9 was written to USB but has no validated field result. R2-pure
   (root helper writes switch `04 86`/authorized_keys/starts sshd) was
   never attempted. Follow-up T-13 recommends a non-rebooting,
   foreground-only, bounded probe (reverse to 81 for ~40 s and/or foreground
   listener on 3806 up to 300 s) after verifying 26's actual firewall in both
   directions; avoid 65200/3490 and 8888 on eth0; Windows Private profile;
   insert only after boot; one controlled attempt. A success criterion must
   capture `uid=0`/shell, not a marker.
6. **Trigger reliability and success evidence.** Auto-mount/readdir is
   intermittent (~20 insert/remove cycles across v1-v8); v8's trigger/helper
   state is unresolved and no direct `uid=0` capture exists. T-19 adds:
   verify exact installed module/kernel build per branch; record 26 NCD/coding
   baseline (incl. TRACE/HUTR 00/01/02); verify both-direction 26 firewall and
   listener binding; measure trigger-hit reliability with controlled attempts;
   full backup/rollback rehearsal for R2 state changes (debug switch,
   authorized_keys, host key, sshd) with bench owner present. Avoid blind
   retries, booting with the stick or reboot-loop markers.
7. **CarPlay prerequisites after root.** Still missing: HMI plugin
   `EntryCarPlayDW`/integration, verified Apple MFi chip/I2C, proven USB/
   NCM path, real CarPlay bench + iPhone/cable, audio/mic/touch/camera
   validation and a gated installer build. No real EntryNav1 in this
   project has shown a CarPlay/AirPlay session yet.
8. **Outstanding other-owner answers.** Xander's 110.x measurements/CAFD/
   coding-seed/online-AOS, KISU/SWUP disassembly, usbDLink0/DSI/Speech,
   cemck and card-edge/RCM/W25Q32 answers are still open; the 08 operator
   redirected those.

## 3. Exploit and route status: what worked, what is out, what is untested

Legend:

- **CAR-PARTIAL / CAR-PROVEN** - tested on real hardware, with the stated
  limit. "CAR-PROVEN" does not always mean root/SSH.
- **CAR-TESTED - WORKS (not root)** - the action worked, but it is not an
  access route.
- **CAR-TESTED - FAILED / OUT** - tested on a car and failed; do not repeat
  the same method.
- **CAR-TESTED - BLOCKED** - tested and structurally gated.
- **UNTESTED / OPEN** - plausible, no car test or no completed chain.
- **STATIC ONLY** - code/static analysis, no runtime test.
- **RULED OUT / EXCLUDED** - should not be pursued.

### 3.1 Root, SSH and debug access routes

| ID | Route | Car-test result | Status today | Next chunk |
| --- | --- | --- | --- | --- |
| R1 | HFS+ workqueue on 130.008.003 | v3/v5 foreground SysRq markers prove root-helper execution; v1 not genuine; v4-v8 delivery failed; v7 white screen = HBMost SIGABRT; v8 negative; v9 written to USB but no validated field result; v17/v18 no port; v19 offline direct-debug-firewall + nc65200 build (no field result, base/monitor/writer missing); no shell/SSH/listener/uid=0; complete 213-file manifest/hashes supplied; all files pending Tony's approval; no bench/recovery | **CAR-PARTIAL:** root helper proven, no usable shell/SSH; delivery unresolved; artifacts pending owner-approved transfer | H1/H2 (reference; do not repeat v1-v8 blindly) |
| R2 | HFS+ workqueue on 26 | Never tested; 26 module vulnerable and matches 08 lab reference (not installed 08 SHA); .text identical but kernel equivalence unproven; 08 side has no 26 vmlinux/System.map/ZV decoder; no 26 image/port/symbols; no bench | **UNTESTED / BLOCKED** | H1-H6, K1-K4 |
| R3 | DLT 3490 -> LayerManager boot race | Two controlled 26-car attempts and probes: libc leak failed before overflow; no root/SSH; boot order blocks the pre-marker race; `eth0` dropped and recovered after reset | **CAR-TESTED - FAILED / OUT for this method** | Closed; residual M3 only |
| R4 | DLT 3490 -> dlt-system 0x1001 shell callback | Live 26 injection probe: hardened logging stub, logs only, no `system`/`exec` imports; no command executed | **CAR-TESTED - FAILED / OUT** | Closed |
| R5 | DLT daemon remote CVEs | Static audit of 2.9.0: FD_SETSIZE cap, no >10 KB block source, ringbuffer CVE not reachable via TCP | **OUT - dead end** | Closed |
| R6 | F028 UDS start (`31 01 F0 28 01`) | Static gateway analysis plus independent F31 110.x and F25 reports: start is gated (session 0x60 + level 0x15); `27 01`/`10 02/41` unavailable; online AOS untested. Not sent on the 26 car in our sessions | **BLOCKED - OUT unless L5/online signer** | F2 |
| R7 | F028 status / stop (`31 03 F0 28`, option 00) | Gateway analysis and independent F31/F25 reports: status is gate-free and works; stop/status bypass does not reach start. Not sent on the 26 car in our sessions | **WORKS on other units/static; NOT an access route** | Closed for access |
| R8 | CAFD TRACE/HUTR=01 hybrid | 26 write + readback verified; after full reboot 3490 open on `eth0`; 22 closed; 13 high ports RST | **CAR-TESTED - WORKS as designed; NOT root/debug** | E1 for `usbDLink0` only |
| R9 | FLIC USB media exploit (GStreamer flxdec) | 26-car W1 payload and payload-first rebuild; three DLT captures; video pad ignored; GStreamer returns not-linked before chunk decode; GOT never armed; no marker; 22 closed | **CAR-TESTED - FAILED / OUT for this trigger; do not rerun** | Closed for USB; M1 for other parsers/CD |
| R10 | KISU `kisurecovery` unsigned recovery path | Static only: imports `system`/`popen`, command prefix `/usr/bin/timeout -t 120 /bin/sh `, `install_area`/`active_area`, root condition-log services; USB reachability unproven | **UNTESTED / OPEN** | S1, S3, S5 |
| R11 | KISU `kisuswagnt` SWUP / libarchive signature path | Static only: internal signature-bypass branch and unsafe extraction flags noted; no writer or valid update trigger found | **UNTESTED / OPEN - lower priority** | S2, S3 |
| R12 | `earlystarter::Startusbrecovery` | Static only: starts EHCI/sshd under some condition, no trigger found | **UNTESTED / UNPROVEN backlog** | S4 |
| R13 | cemck USB-stick exploit | Offer only; three UI/emulator screenshots; no binary, source, branch, root claim or recovery plan; no test | **UNVERIFIED / UNTESTED** | C1-C3 |
| R14 | `usbDLink0` / 13 DSI high ports / Speech 48925 | `eth0` high ports and 3804/3806 returned RST; only 3490 open; `usbDLink0` never tested; Speech 48925 (`HBSpeech.service`, root `/opt/speech/Speech`, imports `system`; Xander README adds CAP_DAC_OVERRIDE/CAP_SYS_PTRACE, DSI via servicebroker 3746 and a `system()` `cp -f` backup sink) reachability static only; a community DUB-E100 is ordered (comment 25), but comment 27 raises a Rev B1-vs-D1 descriptor question and no bind result exists yet | **CAR-PARTIAL (eth0) / `usbDLink0` UNTESTED** | E1, E2 |
| R15 | `hbcom`/`udsdiag` service RCE via network/DSI | 14 `hbcom` units and 4 `udsdiag` units mapped; a `hbcom` or `udsdiag` shell would execute the setuid debug manager; no reachable input proven | **UNTESTED / OPEN** | E2, E3, E4 |
| R16 | Debug mode via root, `udsdiag`/`hbcom` or UART | Mechanics verified; never activated on 26 because no qualifying access exists | **GATED POST-EXPLOIT** | D1, D2, D4 |
| R17 | UART console (`ttyS0`, 57600) | Console units present; root credential verified for 130.026.001; pinout and console login untested. Comment 8/10 teardown: harness debug UART goes to secondary MCU MPC5668 via MAX3221E, not Tegra; no async UART found on reachable baseboard pads; Tegra UART/USB0/JTAG leave at the VCM card-edge | **UNTESTED / PHYSICAL; accessibility harder than a simple board pad** | D2 |
| R18 | eMMC/NAND/SPI dump or Tegra RCM | Physical only; no backup on 26; W25Q32 SPI (possible BCT source), eMMC/NAND, VCM card-edge; T20/T30 and Fusee Gelee applicability unresolved; high risk | **UNTESTED / PHYSICAL** | D5, W0.3 |
| R19 | High-value service fuzzing: `ceconn`, HBEngineering, HBBrowser, `mm_tracker`, USB gadget/descriptor input | No known bug; mostly static/unexplored | **UNTESTED / HYPOTHESIS** | M2, M4 |
| R20 | SWFL-mod/re-sign "SSH open" trick (private-chat lead) | Unnamed contact relays (and guesses) a third person got SSH open via a "swfl mod trick", probably modifying SWFL files and handling "the hash", then corrected "half bricked the files" to "bricked his device"; no unit/branch/SWFL ID/file/command/log/SSH proof/recovery; no key or signing method (F-086) | **UNVERIFIED LEAD; alleged device bricked; NOT actionable on 26** | Q-040/N-040; F4, F-038/F-085 context |
| R21 | EVFS `debug_mode_manager` patch + UDS flash -> debug/SSH | Public BimmerSLO/entrynav1 (MIT, caa2486; builder/UDS/GUI, 130_026_001 bench-executed 2026-12-29) and GoelBiju/entrynav-research (a098347; two developer units, second F31 316d) document the method: patch at 0xAC20 to `mov r0,#0; bx lr`, raw HSFZ/UDS + L3/PSdZData, stock 396-byte SWE descriptor preserved, CheckMemory 71 01 02 02 01, stock manager restored + switch 04 86; other-firmware builds untested. Coding/SVK overwritten; residual flash/CommunicationControl state can keep display dark; F101 TYPE_46 + stock-EVFS/brick recovery open. E-Sys used for PDU capture/initial update, not EVFS write. Local patched-manager hash matches 0ed3d47b...; owner 26 unflashed; not run by us. | **PUBLIC CODE + BENCH/2ND-UNIT REPORTED; destructive; NOT flashed on owner 26/08** | F5/F6, Q-044/N-045; W0 gate |
| R22 | ESP32 USB-Ethernet/serial gadget probe (comment 46) | 27 VID:PID profiles in field+hybrid: ASIX AX88772B and D-Link DUB-E100 mounted but asix.ko never bound; only SMSC LAN9512, PL2303 and CDC-ACM bound (0 RX; no ARP/ports). Local AFS has asix/usbnet/smsc95xx/pl2303/cdc-acm modules and loads usbnet+asix; single unreplicated probe without logs; full debug mode untested. Not a shell/network route and not proof ASIX impossible. | **REPORTED NEGATIVE; unreplicated; bench-only** | F-093, Q-045/N-046; no 26/08 writes |

### 3.2 Local escalation candidates after any user-level shell

These do not open the first door. They become relevant after a media,
browser, `hbcom`, `udsdiag` or other service-user shell. A plain `media` shell
cannot execute the setuid debug manager; it needs one of these root paths.

| ID | Candidate | Status / requirement | Next |
| --- | --- | --- | --- |
| L1a | PSM `psmd` D-Bus `CreateNewUser` command injection | STATIC ONLY. Runs as root via `system("/bin/adduser -D %s")`; needs a local shell as an allowed user (`media`, `udsdiag`, `nav`, `hmi`, `hbcom`, `hifituner`, `msr`, etc.) | L1 |
| L1b | systemd1 D-Bus `StartUnit` / transient unit (systemd 44, no polkit) | STATIC ONLY. Policy permits `media`/`msr`/`lifecycl`/`udsdiag`; needs local shell | L1 |
| L1c | PwnKit, pkexec 0.97 | STATIC fingerprint; needs local shell; live setuid state unverified | L1 |
| L1d | DirtyCow / kernel LPE on Linux 3.1.10 | UNTESTED; version in range; Wind River backport unknown; needs local shell | L1 |
| L1e | setuid BusyBox / `su` (FIS mode 104755) | FIS metadata only; live mode unverified; needs local shell | L1 |
| L1f | `/dev/mem` / `/dev/kmem` group `kmem` via browser | UNVERIFIED permissions; needs browser shell | L1 |
| L1g | `debug_mode_manager` setuid root | Works only as root or group `udsdiag` (`hbcom` is in `udsdiag`); not a standalone entry | D1 |
| L1h | Root password / root hash | Credential verified for 130.026.001 (and reported for 130.008.003); only usable after SSH 22 or UART exists; not an entry vector | D1/D2 |
| L1i | OpenSSH 5.2p1 | No pre-auth RCE; login only after sshd + firewall gate; dead end as first access | Closed |

### 3.3 CarPlay-specific routes and status

| ID | Route | Car-test result / evidence | Status | Next chunk |
| --- | --- | --- | --- | --- |
| CP-R1 | OEM CarPlay activation via FSC, 6CP, coding or hidden menu | No CarPlay/AirPlay stack or activation in the exact firmware; `HBCarPia` is PIA over MOST; 130.011 coding dump offered but no debug/CarPlay flag known | **RULED OUT** | None; do not pursue |
| CP-R2 | MMI box or head-unit swap | Project decision 2026-12-28: absolutely excluded | **EXCLUDED** | None |
| CP-R3 | Native/ported EntryNav1 stack + installer | Phase-1 payload exists (HAL, supervisor, service); HMI plugin `EntryCarPlayDW` is missing; no real-HU display/audio/mic/touch test; 26 CarPlay Gate 6 not reached | **PRIMARY ROUTE; INCOMPLETE** | CP1-CP6 |
| CP-R4 | Installer 0.10.0 field run | Ran on 130.008.003 (outside support), wrote HUTR=01, did not install CarPlay, no backup/service/rollback; never run on 26; released EXE lacks profile gate | **CAR-TESTED - FAILED as CarPlay path; OUT as product build** | CP3 |
| CP-R5 | External QEMU-HMI simulator / laptop CarPlay receiver | External report: HMI emulator and laptop-side CarPlay work in emulation; iPhone on laptop; no EntryNav 1 HU proof | **DEV HARNESS ONLY; not car proof** | CP1, CP2 |
| CP-R6 | cemck emulator/frontend/UI hooks | Three screenshots only; no source/binary; UI/CarPlay menu appearance unverified on a real HU | **UNVERIFIED** | C1, CP1 |
| CP-R7 | Carlinkit/USB-dongle simulation receivers | Reference/bench only; external dongle provides CarPlay session on a PC; not an on-HU installation | **OUT OF SCOPE as on-HU route** | None |
| CP-R8 | iDrive hidden service menu, instrument-cluster menu, BimmerCode/E-SYS public FDL, MMFactory coding | No documented CarPlay or debug enablement for EntryNav1; service menu is diagnostic only | **OUT - dead ends** | None |
| CP-R9 | Apple CarPlay Simulator / Xcode / MFi ATS | Tests iPhone apps or certified accessories, not a third-party HU receiver; no MFi license/UDC on this bench | **NOT APPLICABLE** | None |
| CP-R10 | External MINI F55 EntryNav1 CarPlay lab (Mathis, issue #1 comments 30-32) | Real Mac+iPhone CarKit/iAP2: control channel 10/4096, `1D00 -> 1D01 -> 1D02`, `AA00` cert request; no MFi provider/cert, no auth success, no projection; receiver never run on HU; stock artwork refresh unusable as video; USB/NCM configs 5/6 candidates | **LAB-ONLY pre-auth milestone; confirms MFi + HU-runtime blockers** | CP1, CP2, CP2a, CP4 |

### 3.4 Short summary of worked vs out vs open

**Worked on real hardware (partial or enabler only):**

- HFS+ workqueue: root helper execution proven on the 08 branch (no usable
  shell/SSH).
- TRACE/HUTR=01: hybrid mode and DLT 3490 opened on 26 (no root/SSH).
- DLT 3490 observation: open in hybrid on `eth0` (no root).
- F028 status read: reported gate-free on independent F31/F25 units; does
  not start debug and was not used on 26.

**Out after car testing or static closure (do not repeat):**

- FLIC USB current trigger on 26 (audio-only player, no video pad, no chunk
  decode).
- DLT 3490 LayerManager boot race on 26 (twice; structurally blocked).
- DLT dlt-system 0x1001 shell injection (hardened stub).
- DLT daemon remote CVEs (no reachable trigger).
- F028 start without L5/online signer (session/SA gate).
- HFS+ v4-v7 delivery attempts on 08 (no usable listener/SSH); white screen
  is not root.
- Hybrid mode as an SSH/debug route (it only opens DLT).
- OEM CarPlay activation, MMI box/head-unit swap, OpenSSH as first entry.

**Still open or untested (prioritized):**

1. HFS+ workqueue port to 26 (H1-H6) and ZV kernel/symbol recovery (K1-K4).
2. CarPlay HMI plugin, gated installer and real bench validation (CP1-CP6).
3. KISU `kisurecovery` and SWUP/`kisuswagnt` paths (S1-S6).
4. `usbDLink0` DSI high ports, Speech 48925, `hbcom`/`udsdiag` services
   (E1-E4).
5. cemck artifacts (C1-C3).
6. UART/physical and local escalation after a shell (D2, D5, L1).
7. Other media parsers, high-value root services and remaining DLT OOB lead
   (M1-M4).
8. Online ISTA/AOS F028 (F2) and remaining coding cross-checks (F1).

**CarPlay result:** no route has yet delivered CarPlay on 26. Root work is
valuable only if it leads to the CarPlay installation and validation above.

## 4. Test discipline, variant separation and CarPlay limits

1. **One chunk = one hypothesis, one interface, one artifact.** Log date,
   unit, firmware, command, output, hash and result. Large outputs go to
   `references/`.
2. **Three environments:**
   - `offline`: laptop/emulator only.
   - `bench`: only a confirmed separate/restorable unit; backup and recovery
     verified before writes.
   - `26 car`: read-only first; writes only after bench validation and a
     confirmed return path.
3. **CarPlay validation cannot be done on the laptop alone.** Host tests and
   QEMU can prove logic and UI fragments, but a real EntryNav1 bench (or car)
   with a real iPhone is required for the receiver chain (Apple auth chip,
   USB role/config, NCM, display, audio, touch, input). Do not label emulator
   output as a CarPlay success.
4. **Variant separation:** no 08 stick, 08 image, 08 installer, 08 address or
   released 0.10.0 on 26. 08 HFS+ artifacts are reference only and must be
   ported and verified for 26. Do not run 26 artifacts on 08 unless explicitly
   labelled for that unit.
5. **No unknown payload on 26:** HFS+ images, KISU/SWUP layouts, cemck's USB
   exploit, fuzzed DSI traffic and malformed media go to bench/emulator until
   proven safe.
6. **No public action without approval.** Reading public GitHub content is
   fine; replies, issues, artifacts or vulnerability disclosures need the
   user's approval. Credentials stay under `secrets/`.
7. **Stop immediately** on boot loop, panic, white screen, unexpected
   UBI/NAND error, lost recovery, unarbitrated audio, camera/PDC failure or
   lost CarPlay/stock UI control. Recover first; do not try another variant.
8. **No guessing pins, pads or unknown USB IDs.** UART starts only with a
   verified pinout and explicit physical-access decision.

## 5. Workstreams and small test chunks

### W0. Bench readiness, recovery and baseline (gate for every write test)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| W0.1 | Test-unit identity and recovery story (Q-027/N-027) | The 08 operator says the comment-22 testing unit is not theirs and redirects to the user/Xander; 08 car is a non-restorable street car. moreply (comments 43-44) offers cemck hardware (3 vs 10 units claimed, F30/F10, D-Link, eMMC reader) - an unverified lead for a restorable bench, not ours; if owner approves pursue privately (N-039). Confirm testing-unit ownership, exact SW/HW and full NAND dump/reflash recovery. Pass: written yes/no plus steps. If it is the 26 car or cannot be restored, all bench/car write tests are blocked. | user/field team; 30 min | `reports/BENCH-READINESS-2026-12-29.md` |
| W0.2 | Baseline sheet for 26 and test unit | Record HWEL/BTLD/CAFD, EVFS/AppFS, adapter inventory, backup state, charger state, current CarPlay/installer state and network settings without credentials. | offline; 30-60 min | baseline text |
| W0.3 | Recovery rehearsal on bench | After W0.1: full backup readback and documented restore rehearsal. Pass: unit boots to the known state after restore; else block destructive chunks. | bench; one session | recovery transcript |
| W0.4 | 26 car read-only baseline | Bring 26 online with charger; capture current ports/DLT/coding state and CarPlay stock UI; no writes. Pass: baseline recorded. | 26 car, read-only; 30 min | DLT + port log |
| W0.5 | Checklist and rollback card | Pre-write checklists for HFS+, KISU, cemck, DSI, SWFL/EVFS modification/flash and CarPlay sessions: expected state, stop rules, recovery step. SWFL/EVFS mod/flash is prohibited on 26/08 without a restorable bench, full NAND/eMMC dump, coding/SVK backup and rehearsed recovery (F-086, F-087, F-092). | offline; 30 min | checklist |

### W1. HFS+ workqueue root port (primary access route)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| H1 | Artifact intake | Project lead reports Tony's approval (2026-12-29 03:05 CET), but no bundle bytes arrived. Obtain the actual 213-file transfer (builders/images/kernel/ROP/reports/logs) and corrected 72-ID answers file (`8ca8d376...`); verify all originals with `repro.tony_hfsplus verify-bundle/preflight`; ask Tony for the v10/v11 artifacts implied by the v11 validators and for the v19 base pair/metadata/monitor/writer (see v19 review). Raw NCD/logs/EVFS/AppFS need approval/redaction; rewritten hashes are not originals. 08 side has no 26 artifacts. | offline/field team; 30 min-1 h | verified artifact inventory |
| H2 | 26 design, including the 08 delivery lessons | Adapt the 08 chain to 26. Use the v3/v5 root-helper chain and fixed-address lessons; follow T-13: verify 26 actual firewall/ports in both directions first; non-rebooting foreground probe (reverse to 81 ~40 s and/or inbound 3806 up to 300 s); no `&`/subshell jobs, no `/dev/null`, no iptables inside helper; Windows Ethernet Private; insert after boot, one attempt per image; remove on anomaly. Avoid 65200/3490 and 8888 on eth0. R2-pure (switch `04 86`/authorized_keys/sshd) only after real `uid=0` and backup/rollback rehearsal. Pass: 26-specific design and delivery plan with no 08-only addresses. | offline; 2-6 h | design note |
| H3 | Build 26 HFS+ image and payload | Build malformed HFS+ image, helper, ROP/workqueue chain and new delivery/marker; reproducible commands, checksums, offsets and trigger design. 08 builders take no CLI args, use Windows Python 3.12 stdlib and contain hard-coded local paths; repoint/sanitize. 26 kernel symbols are required. | offline; 2-4 h | build scripts + image + verify log |
| H4 | Offline/emulator validation | Run 26 chain in QEMU/emulator; trigger image mount; verify controlled benign marker and that the delivery process survives. Pass before any hardware. | offline; one+ sessions | emulator log |
| H5 | Bench validation | On the restorable test unit (not the 08 street car; testing unit TBD): first a non-rebooting root-helper marker, then the chosen benign delivery, then clean recovery. Capture serial/DLT. Stop on panic, boot loop, white screen or failed recovery. | bench; controlled session | bench log + recovery proof |
| H6 | 26 car staged validation | Only after H5 and backup. First run: benign marker only; if clean, second step: root/SSH and debug mode. Do not perform 20 blind stick iterations. Stop on any fault. | 26 car, gated; controlled session | full log + rollback record |
| H7 | Post-root handoff | Verify `debug_mode_manager status`, TCP 22, key/auth and switch value; optionally hand off to W8 CarPlay install. Decide keep or return to field. | 26 car/bench; 15 min | verification log |

### W2. ZV kernel and symbol recovery (enabler for HFS+ 26 port)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| K1 | ZV decoder | Build or obtain a reviewed ZV decoder. Acceptance: unpacked image is exactly **5,807,812 bytes**, CRC32 matches **`0xe78c2bb0`**, banner and IKCONFIG markers intact. Keep decoder and test vector private. | offline; 2-6 h+ | decoder + acceptance log |
| K2 | Production IKCONFIG | Extract and decode IKCONFIG; compare USB gadget, KALLSYMS, ASLR, memory split and other relevant options with the maintenance kernel and public claims. | offline; 30 min | production config + diff |
| K3 | 26 vmlinux, System.map and base address | Recover base and kallsyms; locate commit_creds/prepare_kernel_cred-equivalent, workqueue/kernel_execve helpers and gadgets. Pass: address table with confidence. | offline; 1-3 h | symbol/gadget table |
| K4 | hfsplus module and chain cross-check | Cross-check 26 `hfsplus.ko` base and offsets against recovered addresses and 08 layout. Pass: complete 26 chain address map. | offline; 1-2 h | address-map memo |

### W3. KISU recovery, SWUP and update paths (Xander comment 23)

Comment 23's split (signed SWUP, unsigned `kisurecovery`, earlier parser bug)
is the working taxonomy. Xander offers his full 110.x/130.x disassembly of
the update/recovery binaries and `debug_mode_manager`/firewall logic to
confirm a mechanism; his only 110.x unit is a daily driver with no restore
path, so the project's bench unit is the right first validation target.
Comment 8 also notes that KeenLab's published BMW-HU root was on HU_NBT via
the firmware-update/code-signing surface, with no EntryNav PoC - useful
context, not evidence that EntryNav follows the same path.

**New lead from Xander's 2026-12-29 README:** KISU's normal install path
verifies hash+signature before extraction, but a second control-command path
extracts to `/tmp/kisu/control_command_chk/` with no signature-verify call
visible, `archive_write_disk_set_options(0xE7)` (missing secure flags) and
`prefix + "/" + raw tar entry name` with no `..` filtering. This is static
disassembly, not exercised. It raises both a path-traversal candidate and a
question about how the control-command path is triggered. S1/S2 below now
include it.

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| S1 | `kisurecovery` command path | Disassemble around `system`/`popen` and `/usr/bin/timeout -t 120 /bin/sh `; determine exactly how `<dir>`/`<name>` are built and what input is attacker-controlled. | offline; 2-4 h | disassembly memo |
| S2 | `kisuswagnt`/SWUP/libarchive path | Map normal verified path vs second control-command extraction to `/tmp/kisu/control_command_chk/`: no visible verify call, `archive_write_disk_set_options(0xE7)`, raw tar entry path, trigger/caller and whether an unsigned medium can reach it. Also `SIGNVERIFYOPTION=1`, internal bypass branch and XAR/Expat/libarchive inputs. Pass: rule out or demonstrate a file-write/exec primitive offline. Compare against Xander's README/disassembly. | offline; 2-4 h | dataflow memo |
| S3 | Condition logs, `install_area` and entry-point matrix | Map how `/aufs/kisu/install_area`, `active_area`, `istep_update_requested.log` and `kisu_session.log` are populated; classify signed SWUP, unsigned `kisurecovery` and parser bug by 110.x/130.x scope. Pass: fill the four comment-23 answers (entry point, branch, recovery, sharing). | offline; 2-4 h | matrix for comment 23 |
| S4 | `earlystarter::Startusbrecovery` | Static: inspect exported function and trigger (USB/recovery condition); determine if it can start sshd or a root command. Pass: trigger known or ruled out. | offline; 1-2 h | memo |
| S5 | Benign simulator/bench test | Only for a plausible route: simulate KISU files/logs in emulator, or run a benign marker on the bench; no 26 car until bench success. | offline/bench; controlled session | simulator/bench log |
| S6 | Sharing and coordination | Prepare a private note answering comment 23 (entry point, branch scope, recovery, sharing); compare with Xander's 110.x/130.x disassembly offer and cemck's reply. No public reply unless the user approves. | offline; 20 min | private note |

### W4. cemck USB exploit (comments 21-23)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| C1 | Artifact and detail intake | Ask for entry point, firmware branch (110.x/130.x/both), privilege level (root, `hbcom`/`udsdiag`, media, UI only), recovery/brick path and actual binary/mechanism. The three screenshots show Multimedia > AUX front > Apple CarPlay, an Apple CarPlay menu (Pair demo iPhone / CarPlay settings / Check USB iPhone) and a color-bar test pattern; establish whether these are emulator/UI or on-car evidence. Use a private channel if available; public post needs approval. | user/field team; 20-30 min | intake note |
| C2 | Isolated classification | Hash and inspect artifacts in an isolated VM only; classify signed SWUP / unsigned recovery / parser bug and resulting user context. No host execution, no car. | offline/VM; 1-3 h | analysis note |
| C3 | Bench validation | Only for credible artifacts and after W0.1/W0.3; run on the restorable test unit with recovery ready; never on 26 until bench success. | bench; controlled session | bench log |

### W5. USB-Ethernet, DSI high ports and `hbcom` services (Xander comment 20)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| E1 | `usbDLink0` field-hybrid test | First confirm the dongle's actual USB product string and VID:PID (DUB-E100 2001:3c05 or AX88772B 0b95:772b; comment 27 questions B1 vs D1). With TRACE=01, verify `96-ethDLink.rules` names `usbDLink0`, `startNET.sh` sets 192.0.2.2/24, and asix stays loaded. Scan 3490, 3804/TCP+UDP, 3806, 13 DSI high ports (48925 speech; 41984/39370/56366/38707/40440/46329/52668/38559 navigation; 59524/36682/47925/43100 conn-static) and servicebroker 3746. Hybrid has no TCP 22; debug mode hardcodes asix/sshd/22. Correlate with DLT. Read-only. Pass: full port map. | 26 car read-only; adapter session | scan + DLT log |
| E2 | Static audit of high-port and `hbcom`/`udsdiag` services | Map owners and inputs. Speech 48925 is `HBSpeech.service` (root `/opt/speech/Speech`; CAP_DAC_OVERRIDE + CAP_SYS_PTRACE; imports `system`, references `CHBJobExecutor::execute` and `doExportTCPIP`; Xander adds DSI via servicebroker 3746 and a single `system()` `cp -f` backup sink). Also audit HBMost, HBConnectivity, HBCarPia, HBTraceServer, HBEngineeringServerApp/Wrapper, HBMediadetectorAdapter, vmostcdcfb, demdbusserver, logistics-manager, svkmanager. Pass: candidate path with evidence or rule-out. | offline; 2-4 h | service-input memo |
| E3 | Targeted bench probe | Only for a confirmed listener with plausible input: benign probe on bench/emulator, not 26. Pass: controlled marker or rule-out; stop on crash risk. | bench/offline; controlled session | probe log |
| E4 | Debug manager via `hbcom`/`udsdiag` | If a bench probe yields code execution as `hbcom` or `udsdiag`, run `/bin/debug_mode_manager start`, verify status/TCP 22. This skips the root password requirement. | bench; 20 min | debug log |

### W6. F028, L5 and coding (comments 17-19)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| F1 | Coding-dump review | Review Xander's 110.x CAFD enumeration (only `DEBUG_HCI_TRACE_EIN_AUS` seen so far), alpgucuk's 130.008 read and ulascansenturk's offered 130.011 dump (TRACE/HUTR plus REMOTE_HMI, A4A, API_APPLE_AUTH_CHIP_ON_OFF); check for any debug/SSH/CarPlay parameter. Pass: negative confirmed with evidence or new parameter found. | offline; 30-60 min | coding cross-check |
| F2 | Online ISTA/AOS and session-seed feasibility | Determine whether genuine online ISTA/AOS or a workshop can sign F028 start, and whether a coding/programming session exposes a `27` seed (GoelBiju, comment 18). Even a seed still needs L5 signing; monitor Xander's ISTA/E-Sys tests. Pass: authorized start succeeds; otherwise park. Do not brute/forge L5. | user/diagnostic session only | memo |
| F3 | L5 crypto closure | Mark L5 verifier/roadmap unchanged: F028 still needs session 0x60 + L5 SA 0x15 (RSA-1024/e=3 selector 5). The 2026-12-29 night comments add only unverified claims (Casto Flasher L5 key; SWE Creator/ESYS SWFL signing; Goel says ESYS key is L3/L4 coding-only). Do not pay/contact sellers or treat claims as a route; only a concrete verifiable L5 signature test against F028 would reopen this. Otherwise redirect effort to HFS+/KISU/DSI/CarPlay. | offline; 15 min | decision note |
| F4 | SWFL-mod SSH lead (F-086) | Privately ask the chat intermediary for sanitized details (Q-040/N-040): unit/branch/SWFL ID, modified containers/files, meaning of "the hash", signing method/level, flash/write route, exact meaning of "SSH open" (service/port/interface/login/uid), brick cause and recovery. Evaluate offline only; no SWFL modification/flash on 26 or 08; if a concrete method appears, bench with full dump and recovery rehearsal first. Pass: concrete reproducible method+recovery or close as unverified. | offline via intermediary; no car | detail memo |
| F5 | Public EVFS patch/SSH implementation and evidence (F-092/F-087; BimmerSLO/GoelBiju) | Review the archived BimmerSLO/entrynav1 and GoelBiju/entrynav-research repos offline and compare the a44b39... and 2e575f98... images/builders, SWFL/F15A/coding-SVK backup and restore, residual flash-mode cleanup, stock-EVFS restore and F101 TYPE_46 repair. Keep the remaining F-088 questions (exact NBT Evo repo, E-Sys rejection, DeepSeek, PSdZData files). Pass: reviewed bench plan with recovery or explicit unresolved gaps; no owner 26 car/08 flash; only owner-approved restorable 130.026.001 bench. | offline; bench only with full recovery | review memo + bench plan |
| F6 | ESP32 USB/serial probe follow-up (F-093) | If useful, reproduce SirNumb's 27-profile probe with logs and real DUB-E100/AX88772B hardware, compare field/hybrid/full debug mode, and inspect SMSC LAN9512/PL2303/CDC-ACM bindings for console/network potential. Pass: reproducible binding result or close as unreplicated; no 26/08 writes. | offline/bench | probe note |

### W7. Post-shell escalation, debug mode, UART and physical paths

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| L1 | Local root escalation ladder from a user shell | Only after a bench user shell exists (media/nav/hmi/browser/etc.): test in order PSM D-Bus, systemd1 D-Bus, setuid BusyBox/su, PwnKit, DirtyCow, `/dev/mem` if applicable. Pass: root or clean rule-out. Include code/address checks and rollback. | bench/emulator; controlled session | LPE test log |
| D1 | Debug-mode bench test | With root or `hbcom`/`udsdiag` shell on bench: `/bin/debug_mode_manager start`, status, switch value, TCP 22/debug ports, reboot persistence and `rand()%105 == 0` edge. If a user shell is the first access, verify the root credential on that unit before relying on it. Pass: expected state or field restore. | bench; 30 min | debug verification log |
| D2 | UART physical route | Only with approved physical access and verified pinout: locate the Tegra `ttyS0` at the VCM card-edge (baseboard harness UART is the MPC5668 debug port, not Tegra; no async UART found on reachable baseboard test points), connect at 57600, verify root login, run debug manager. Do not guess pads. This is the only non-exploit access route if the card-edge is accessible. | bench or 26; physical session | UART log/photos |
| D3 | Post-debug lab ports | After debug mode on bench, verify TCP 1038 (vmostd), 20000/20002 (HifiTuner), 65200 (HBTraceServer, `hbcom`) and identify reachable interfaces. Not a prerequisite for CarPlay. | bench; 20 min | lab memo |
| D4 | 26 debug landing | After validated root or approved UART route on 26: enable debug mode, verify SSH and service state; do not use untested payloads in this step. | 26 car, gated; 20 min | verification log |
| D5 | Physical storage / RCM assessment | Bench-only: document W25Q32 SPI/BCT, eMMC/NAND and VCM card-edge read/recovery options, RCM/T20 caveat and whether a physical backup/restore is possible. No chip-off on 26. | bench; planning session | hardware memo |

### W8. CarPlay delivery (final objective)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| CP1 | CarPlay acceptance criteria and test matrix | Write concrete expected UI flows and pass/fail criteria: iDrive launch/hide, CarPlay screen, iPhone pairing, touch/iDrive controls, audio, microphone, reverse camera/PDC, stock fallback and reboot. Record public constraints: no Wi-Fi (2015 design), USB host-only, Apple MFi chip optional over I2C; verify chip population and coding (API_APPLE_AUTH_CHIP_ON_OFF) on 26. Identify iPhone/cable and bench display/control setup. Pass: signed-off checklist. | offline; 30-60 min | CarPlay acceptance checklist |
| CP2 | HMI plugin and runtime integration | Build/port `EntryCarPlayDW` or an accepted HMI integration for EntryNav1: iDrive menu, focus/show-hide, overlay and reverse-camera priority. Integrate with phase-1 HAL/supervisor; verify the hardware gates (Apple auth chip/I2C, USB host mode, no Wi-Fi, NCM/gadget options, Tegra video profile, display/audio/input). Pass: host/QEMU/emulator tests and code review; state what still needs real HU. | offline; multi-session | HMI plugin + tests |
| CP2a | CarPlay iAP2/CarKit lab parity and USB/NCM fixtures | Cross-check Mathis's `iap2-link.h`/`iap2-auth.h`/`mini-identify.h`/`iphone-trust.c`/`Mac-test.py`, `linux/cp_usb.c` and six-config iPhone NCM fixture (candidates in configs 5/6) with `carplay-en1` and `entrynav-ccap`; compare our `find_carplay()` highest-config-6 choice (test_usb_desc expects 6) against Mathis's two live candidates 5/6 and validate on a real iPhone. Preserve GPL-3.0/NOTICE attribution. Add offline replay/heartbeat tests; optionally run the Mac+iPhone CarKit probe with the owner's device and explicit trust. Treat `1D02`/`AA00` as pre-auth only; no MFi fallback/synthetic success. Pass: reproducible offline fixtures and documented lab run or explicit limit; no HU claim. | offline/Mac+iPhone; multi-hour | comparison memo + tests |
| CP3 | Gated installer build for 130.026.001 | Add supported-profile gate (26), backup/readback, rollback, restore-lock and HMI plugin to installer; include phase-1 payload. Do not use released 0.10.0 on 26. Pass: unit/mocked tests, hash, documented commands. | offline; multi-session | gated installer + test log |
| CP4 | Bench CarPlay payload tests | On a real EntryNav1 bench under root/debug: run probe options (`--i2c-probe`, `--touch-probe`, `--input-probe`, `--vmost-watch`), test a video clip, `--no-audio` then audio, microphone, HMI integration. Pass: each item individually; no 26 car. | bench + iPhone; multiple sessions | CarPlay bench log |
| CP5 | First CarPlay install on 26 | Only after: root/SSH, CP3 gated installer, W0 backup/recovery, low-risk plan Gate 6, and bench CP4 success. One controlled install; verify display, touch/iDrive, audio/mic, camera/PDC and stock fallback. Stop on any fault and roll back. | 26 car, gated; controlled session | install log + photos/video (private) |
| CP6 | Acceptance, rollback and repeatability | Reboot/repeat, uninstall/rollback, confirm stock UI and car functions; record evidence and open defects. Pass: repeatable end-to-end result or clear blockers. | 26 car/bench; one session | acceptance report |

**Mathis MINI lab impact (issue #1 comments 30-32, F-082):** the real-phone
CarKit/iAP2 run stops at the `AA00` certificate request. CP1/CP4 acceptance
must require a real Apple authentication success (certificate and
challenge-response to peer acceptance, e.g. `AA05`), visible projection,
audio/microphone, touch/iDrive and rollback; `1D02`/`AA00` and synthetic
`AA05` tests are pre-auth milestones only. The stock album-art refresh
experiment rules out treating the stock media artwork UI as a moving-video
channel. CP2a can borrow Mathis's iAP2/CarKit and USB/NCM test vectors under
GPL-3.0, but the Apple chip/I2C, HMI runtime, root/SSH and real-HU bench
remain separate hard gates. The MINI target is HWEL 000019F7 004.003.003
with an unstated software branch; support on 26 (19FA) or 08 (19F8) is not
established.

### W9. Extended open attack surface (hypotheses and backlog)

| ID | Chunk | Test / pass criterion | Where / effort | Artifact |
| --- | --- | --- | --- | --- |
| M1 | Other media/parser routes | Offline triage of qtdemux/matroska, TagLib, libpng/DevIL, Expat/libxml2 and the FLIC CD/`vmostMMP` path; bench-only crafted files. Pass: ranked candidate with reachability; no 26 car. | offline/bench; limited slots | parser triage memo |
| M2 | High-value service fuzzing | Static then bench-only audit of `ceconn` (root, USB/phone input), HBEngineering, HBBrowser, `mm_tracker`, and `vmostd`/HifiTuner/HBTrace behind debug. Pass: reachable parser/protocol path or rule-out. | offline/bench | service fuzz plan |
| M3 | DLT running-HMI 0x1001 heap OOB lead | Residual after boot-race closure: reproduce only on bench with closed display and DLT 3490; determine whether a usable root primitive exists. Do not run on 26. | bench only; low priority | heap-OOB analysis |
| M4 | USB gadget/descriptor fuzzing | Bench-only malicious USB device to fuzz Tegra 3.1.10 host stack and media scanner; no known exploit. Requires isolated bench and recovery. | bench; exploratory | USB fuzz notes |

## 6. Mapping to GitHub issue #1 comments

Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1).
All 23 comments in the mirrored snapshot were checked against the knowledge
DB and this plan. The full row-by-row audit is
[ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md](ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md).
Comments 1-16 supply context that is now reflected in the hardware,
credential, F028 and CarPlay sections; comments 17-23 supply the current
action items; comments 24-26 (2026-12-29) add the live 130.026 HUTR read,
the variant/HmiMain3D question and a conditional root-hash offer.

**Earlier comments 1-16 (grouped):**

| Comments | Intelligence / ask from the comments | Repo evidence | Where in plan |
| --- | --- | --- | --- |
| 1, 2, 5, 7, 9, 11 | 130.008.003 component/variant data; mahmoodali's 130.026.001 Carlinkit simulation; EntryNavLab F20 100.011.001; W25Q32/eMMC and storage questions; variant separation | F-003, F-004, F-031, F-034, F-040, F-045; references/mirrors | Section 4 variant separation; W8 CP1/CP5 dev/reference only; R18 storage |
| 3, 4, 15 | Reddit root DES hash lead; ask whether root is passwordless; GoelBiju's independent DES crack succeeded (~USD 60) | F-029; comment snapshot #15 | L1h (credential usable only after SSH/UART); D2 |
| 6, 8, 10 | Xander: no shell yet; full 1-65535 scan closed; F028/27 unavailable; hardware teardown (3-board VCM, no Wi-Fi, USB host-only, optional MFi over I2C, debug harness UART to MPC5668 not Tegra, no async UART on baseboard, W25Q32 SPI, T20/T30, KeenLab NBT root on firmware-update/code-sign surface) | F-025, F-033, F-036, F-042 | Section 1.2, Section 2, R17/R18, D2/D5, W8 CP1/CP2 |
| 12, 13, 14 | F028 independently confirmed on F25/110.x; status works, start gated; CAFD debug-flag hypothesis; 110.x CAFD enumeration shows only `DEBUG_HCI_TRACE_EIN_AUS`; alpgucuk 130.008 coding read; root hash uncracked at that point | F-025, F-026, F-033, F-065; knowledge/CAFD-TRACE-HUTR-2026-12-28.md | R6/R7, F1, F2; debug-mode report |
| 16 | Our cross-check comment/PR #3: TRACE=HUTR, F028 session 0x60 + level 0x15, root hash solved, T20 evidence, SWFL signed not encrypted | PR #3 mirror, F-046, F-047, F-029 | Baseline, F1/F2, debug-mode report |

**Comments 17-23 (current action items):**

| Comment | Author / time (UTC) | Contribution | Plan chunks |
| --- | --- | --- | --- |
| 17 | ulascansenturk, 2026-12-28 17:37 | 130.011.001 U09; F028/SA confirmation; only F190/F18A/F18C/F150/F101 answer, 0xF197/parts/0x1A negative; offers read-only TRACE/HUTR + REMOTE_HMI/A4A/API_APPLE_AUTH_CHIP_ON_OFF coding dump | Section 2 community, F1 |
| 18 | GoelBiju, 2026-12-28 17:43 | Asks whether a coding/programming session yields a 27 seed, whether any coding point enables debug mode, and notes the password can be tested once a shell exists | F1, F2, L1h |
| 19 | XanderSDK33, 2026-12-28 17:54 | Confirms TRACE/HUTR, F028 gate, T20, SWFL; will measure 110.x NCD/RCM/debug-manager graph; online ISTA/AOS only plausible L5 signer; orphan-unit claim corrected | F2, R18, debug report |
| 20 | XanderSDK33, 2026-12-28 21:08 | 96-ethDLink/startNET -> 192.0.2.2; asix only with TRACE=01; debug hardcodes asix/sshd/22; hybrid ports + 13 DSI highs; Speech 48925 (`HBSpeech`, root, `system`, `doExportTCPIP`); asks for `usbDLink0` live test | E1-E4 |
| 21 | cemck, 2026-12-28 21:43 | Offers USB-stick exploit + emulator/frontend/UI hooks; asks for restorable donor; screenshots show Multimedia > AUX front > Apple CarPlay, CarPlay menu (Pair demo iPhone/CarPlay settings/Check USB iPhone), color-bar test pattern; no artifacts | C1-C3, CP1, CP-R6 |
| 22 | lerngaertenforchheim, 2026-12-28 21:46 | Public request to cemck; "We have a testing unit" | W0.1, G0 (testing-unit identity/recovery) |
| 23 | XanderSDK33, 2026-12-28 21:57 | Asks entry point (signed SWUP/unsigned recovery/parser bug), firmware scope, recovery story, sharing; offers 110.x/130.x update/recovery + debug/firewall disassembly; his 110.x daily driver has no restore path, so our bench unit should validate first ([link](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8165589445)) | S1-S6, C1, W0.1 |

**Comments 24-26 (new 2026-12-29):**

| Comment | Author / time (UTC) | Contribution | Plan chunks |
| --- | --- | --- | --- |
| 24 | TedWu716, 2026-12-29 00:06 | US F30 130.008.003 vs F20 19F7: 16 SWFLs match, extras 2467/2469, 18 installed vs 21 programmed, absent 225E/2468/268D; asks 110.x 225D/225E and HmiMain3D source package; synthetic replay only | Section 4/CP-R, Q-030; server SWFL map |
| 25 | DjSpacies, 2026-12-29 00:12 | Live 130.026.001 F25 X3, CAFD 003.015.041: HUTR `0x00` -> `0x01` via normal NCD, clean readback/reboot, no security access; other coding values; DUB-E100 ordered, live bind test pending | R8 corroboration, R14/E1 (community), F-046/F-066 |
| 26 | GoelBiju, 2026-12-29 00:52 | Conditional root-hash sharing once an entry path exists; no hash posted | L1h community lead only; no access |

**Comments 27-29 and README update (2026-12-29 evening):**

| Comment | Author / time (UTC) | Contribution | Plan chunks |
| --- | --- | --- | --- |
| 27 | GoelBiju, 2026-12-29 03:29 | Asks whether the DUB-E100 is Rev B1 (AX88772B, 2001:3c05) rather than D1; unresolved question | E1, Q-032/N-032, F-066 |
| 28 | rooxfuriouz-maker, 2026-12-29 04:42 | F30 320i 010.x unit reported as HU_NBT: HWEL 000019F7, BTLD 00001ABA 010.011.013, MV 010.012.001; kdrcoding USB SSH failed; offers read-only recon/SVK | U10, Q-033/N-033, F-081 |
| 29 + README `8aafe66` | XanderSDK33, 2026-12-29 11:18 | FIS detector; hybrid read path/root Speech candidate; KISU second control-command extraction path; AA coding ruled out; T20 wording corrected | F-080, F-042, S1-S3, E1-E2, Q-034/N-034 |

**Comments 30-32 and MINI CarPlay lab (2026-12-29 late):**

| Comment | Author / time (UTC) | Contribution | Plan chunks |
| --- | --- | --- | --- |
| 30 | mathisverleye02-arch, 2026-12-29 18:25 | Announces 2017 MINI F55 EntryNav1 (HWEL 000019F7) CarPlay lab: real iPhone CarKit/iAP2 identification accepted and AA00 cert requested; stuck at Apple auth and HU runtime; publishes GPL-3.0 repo | CP1, CP2a, CP4, CP-R10, U11, F-082 |
| 31 | GoelBiju, 2026-12-29 18:43 | Praise; wants to study the work further; no new technical data | None |
| 32 | mathisverleye02-arch, 2026-12-29 19:16 | Invites questions/contact | Possible private Q via N-035; no public post |

**Comments 33-44 and Casto/L5 claims (2026-12-29 night):**

| Comment | Author / time (UTC) | Contribution | Plan chunks |
| --- | --- | --- | --- |
| 33 | XanderSDK33, 2026-12-29 21:01 | Asks for public root password; says newer 110.x findings withheld pending reciprocal exchange/shell; no details/artifacts | Q-037/N-037, F-084 |
| 34-35 | lerngaertenforchheim, moreply, 21:05-21:12 | Wants a shell; moreply says he has the password | F-083 |
| 36-37 | GoelBiju, 21:12-21:15 | Wants demonstrated shell; cost ~USD60 to crack; relayed L5-key/Casto claim; contact via X/Twitter; assumes same password across versions | F-083, F-085, Q-038/N-038 |
| 38-39 | moreply, GoelBiju, 21:21-21:30 | SWE Creator/ESYS SWFL/BTLD/SWFK signing claim vs Goel: ESYS key is L3/L4 coding-only, not L5 SecurityAccess | F-085, F-070, F3 |
| 40 | lerngaertenforchheim, 21:28 | Says CarPlay-activation seller speaks German and pays for L5 key | F-085 |
| 41-42 | moreply, GoelBiju, 21:31-21:33 | Plaintext root password posted publicly for F30/F10 new/old bootloader; Goel concurs with cracked hash; asks for shell proof | F-029, F-083 |
| 43-44 | moreply, GoelBiju, 21:37-21:46 | moreply offers cemck hardware (3 vs 10 units, D-Link, eMMC reader); Goel gives hashcat detail and says still proprietary / seek exploit chain | Q-039/N-039, F-084, F-083 |
| 45 | jackreddehase-collab, 2026-12-30 00:30 | Self-reported US-spec 2016 F30 LCI, no navigation, 6.5-inch screen, MV-130.008.020; offers hardware info/configuration comparison/testing with Windows laptop, ENET cable and USB-C iPhone; asks for contact; no logs/artifacts | F-089, U13, Q-042/N-042; read-only only, no public reply |
| 46 | SirNumb, 2026-12-30 12:57 | ESP32 USB-gadget probe in field+hybrid: ASIX/D-Link do not bind; only SMSC LAN9512, PL2303, CDC-ACM bind (0 RX); asks about full debug mode and other drivers | F-093, R22, F6, Q-045/N-046 |
| 47-48 | SirNumb, Eigirdas, 13:40 | Link BimmerSLO/entrynav1 as a promising working SSH repository; Eigirdas still updating PSdZData | F-092, S84/S85, F5 |
| 49 | GoelBiju, 13:55 (edited 14:24) | Credits BimmerSLO; EVFS patching requires flashing, specific to 130.026.001, other firmware builds untested; PSdZData + root password required; links GoelBiju/entrynav-research; asks Xander whether his chain differs | F-092, Q-044/N-045, R21 |

**Private chat lead (screenshot received ~23:02 CET, outside issue #1):**

| Source | Content | Plan chunks |
| --- | --- | --- |
| Unnamed contact via private chat, 22:53-22:57 | Relays "the classic law reader guy" got SSH open via "swfl mod trick"; guesses SWFL files + "the hash" were modified; corrects "half bricked the files" to "bricked his device"; no details/artifacts | F-086, R20, F4, Q-040/N-040; no SWFL flash on 26/08 |

**Private group-call screen share (received ~23:21-23:22 CET, outside issue #1) and owner context (~23:32 CET):**

| Source | Content | Plan chunks |
| --- | --- | --- |
| Group-call screen-shared operator report | EVFS debug_mode_manager-3.9.0 patch at 0xAC20 (`mov r0,#0; bx lr`), UBIFS/UBI/LZMA SWFL rebuild, UDS flash (~1,238 s), reboot; claimed SSH 22 + DLT 3490 open and `uid=0(root)`; CheckMemory 71 01 02 02 01, "stock SWE descriptor preserved"; patch bytes/semantics match our 26 binary; flash/signing/SSH unverified | F-087, R21, F5, Q-041/N-041; bench/recovery gate |
| Project owner, this session (~23:32 CET) | Second-hand operator context: NBT Evo reverse-engineering GitHub project as base; E-Sys rejected; operator had his DeepSeek connect directly to the unit; PSdZData ("psdza data") used. No repo URL/commit, E-Sys error/stage, direct-connection details or PSdZData files; may explain avoiding E-Sys client checks, not ECU validation | F-088, S78, F5, Q-041/N-041; no flash on 26/08 |

No public reply is made by this plan. Comment 22 already exists; any new
public response needs user approval.

## 7. Execution order and current sprint

**Now, offline and independent of the car:**

1. **CP1/CP2/CP2a:** update the CarPlay acceptance checklist with the
   Mathis MFi/projection/artwork gates; start the missing HMI plugin/runtime
   integration (`EntryCarPlayDW`); cross-check Mathis's iAP2/CarKit and
   USB/NCM lab tests with `carplay-en1`/`entrynav-ccap` under GPL-3.0.
2. **F-092/F-087/Q-044 (public EVFS method, now highest-priority review):**
   review archived BimmerSLO/entrynav1 and GoelBiju/entrynav-research offline;
   compare the a44b39... and 2e575f98... images/builders, coding/SVK
   backup/restore, residual flash-mode cleanup, stock-EVFS restore and F101
   TYPE_46. GoelBiju says other-firmware builds are untested and PSdZData +
   root password are required. Local patch hash already matches; owner 26
   remains unflashed and no EVFS/SWFL flash on 26 or 08 without restorable
   bench, full backup, coding/SVK backup and rehearsed recovery.
3. **K1/K2:** continue the ZV decoder toward the 5,807,812-byte / CRC32
   `0xe78c2bb0` acceptance oracle.
4. **S1/S2/S3 (now higher priority):** disassemble `kisurecovery`, confirm
   the second `kisuswagnt` control-command path and its libarchive/path
   handling, and map the SWUP/condition-log flow; prepare the comment 23
   matrix and the evening KISU memo.
5. **E2/F1/M1-M3:** static audit of Speech 48925/servicebroker 3746 and
   `hbcom`/`udsdiag` inputs; coding cross-check; parser/service backlog triage.
6. **W0.1/W0.2/H1:** bench-readiness, baseline sheet and artifact request.
   Check moreply's hardware offer privately if the owner approves (N-039) as
   a possible restorable bench for future EVFS/SWFL tests (Q-039/Q-041).
7. **Watch items (do not block):** if Xander publishes the promised 110.x
   write-up/shell, archive and assess cross-branch applicability (N-037); if
   owner approves, check moreply's hardware offer privately for a restorable
   bench/eMMC reader (N-039). Do not pay/contact Casto/L5 sellers (N-038).

**When car and supported adapter are available (read-only):**

- **W0.4:** baseline session; **E1:** `usbDLink0` field-hybrid port map.
  No writes.

**When a separate restorable bench and recovery are confirmed:**

- **W0.3:** recovery rehearsal.
- **CP4**, **L1**, **H4**, **S5**, **E3**, **D1** in dependency order; only
  after each offline prerequisite passes.
- **H5** benign HFS+ validation, then **H6** on 26.

**Only after all gates:**

- **CP5/CP6:** first CarPlay installation and acceptance on 26.
- **F2:** online ISTA/AOS F028, only with genuine access.

## 8. Gates and stop conditions

| Gate | Must be true before | If false |
| --- | --- | --- |
| G0 | Any bench or car write test | Test unit not separate/restorable, or no recovery: stay offline/read-only; no write tests |
| G1 | First bench or 26 write test of an exploit | Offline/emulator chain not validated, or 26-specific symbols missing: continue K/H2 |
| G2 | Any 26 write test | H5 bench benign test not clean, or recovery unverified: do not touch 26 with the payload |
| G3 | H6 on-car step 1 | No verified backup/return path or baseline: stop and recover |
| G4 | Any debug-mode activation on 26 | Root/UART route not validated, or user approval missing: no activation |
| G5 | Any public reply/artifact | No explicit user approval: keep private |
| G6 | First CarPlay install on 26 | Root/SSH not stable, gated installer not verified, backup/rollback missing, or HMI plugin not tested on bench: do not install |
| G7 | CarPlay acceptance claim | Display, audio, microphone, touch/iDrive, camera/PDC and rollback not all evidenced: report as partial/untested |

Hard stops:

- Panic, boot loop, white screen, failed reboot, UBI/NAND error, lost recovery,
  unarbitrated audio, camera/PDC failure or unresponsive CarPlay/stock UI.
- Any 08 stick/image/installer/address on 26, or 0.10.0 on 26.
- Any unknown USB/SWUP/KISU/HFS+/cemck/DSI payload on 26 before bench
  validation.
- Any EVFS/SWFL firmware modification or UDS flash on 26 or 08 without a
  restorable bench, full NAND/eMMC dump and rehearsed restore (F-086/F-087);
  never flash a daily driver as the first test.
- Any debug-manager invocation from a media/nav/hmi/speech/logging shell;
  that user context cannot execute the manager.

## 9. Inputs needed from the user / field team

The full questionnaire for the other owner/Xander is
[QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md)
(72 questions in 9 sections, tagged by owner/unit and priority). The **08
field-car operator** returned `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` on
2026-12-29; it is archived privately and analyzed in
[OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md).
The 08 operator answered the HFS+/08 items and redirected `[X]`/`[BENCH]`
items to Xander and the testing-unit owner. Xander's 110.x/CAFD/coding,
KISU/SWUP, usbDLink0/DSI, cemck and card-edge answers remain outstanding.
The 08 car belongs to **Tony on Reddit**, not Xander. A focused Tony-only
follow-up (owner approval, complete manifest, actual 08 scripts/images/
reports, delivery clarification and 26-port guidance) is
[REMAINING-ASKS-TONY-2026-12-29.md](REMAINING-ASKS-TONY-2026-12-29.md);
it deliberately excludes Xander, bench and cemck items. Tony's operator/AI
answered it in
[ANSWERS-REMAINING-TONY-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md);
it is archived and analyzed in
[TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md).
All owner decisions remain pending: no files are transferred yet.

1. **CarPlay scope:** confirm the final acceptance criteria (which iPhone
   model/cable, display, audio, microphone, touch/iDrive, reverse camera/PDC,
   stock UI fallback), who owns the HMI plugin (`EntryCarPlayDW`), and whether
   the Apple MFi chip/I2C bus is populated on 26 (`HasAppleAuth`,
   `API_APPLE_AUTH_CHIP_ON_OFF`). The 2015 design has no Wi-Fi and USB is
   host-only.
2. **Test unit (Q-027/N-027):** is the issue #1 testing unit a separate,
   restorable bench unit? What exact recovery method exists and has it been
   rehearsed?
3. **HFS+ artifacts and owner approval:** the complete 213-file manifest
   (196,059,720 bytes) with hashes is supplied, but **all files remain
   `transfer=pending Tony's owner approval`**; no transfer channel exists yet
   and none were sent. Raw NCD/E-Sys logs, USB write logs and EVFS/AppFS
   extracts need owner approval/redaction. Request the corrected 72-ID
   answers file (`8ca8d376...`) alongside the sanitized bundle. The 08 side
   has **no** 26 kernel dump/vmlinux/System.map/ZV decoder; those remain
   missing. Transfer is reference-only for the 26 port.
4. **Physical access:** is opening the unit / UART pinout work approved on
   the bench or on 26? Is there a known UART pad location?
5. **Online diagnostics:** is genuine online ISTA/AOS available for this
   130.026.001 unit, or is F028 parked?
6. **cemck:** has cemck replied privately with artifacts for a 130.x unit?
   Public replies need user approval.
7. **Community data:** can Xander share his 110.x NCD/RCM/debug-manager
   measurements and the 110.x/130.x update/recovery disassembly comparison,
   and can ulascansenturk provide the 130.011 coding dump? All are inputs to
   F1/F2; no public post from us. Xander now says (comment 33) that he has
   moved further on 110.x but withholds newer findings until a reciprocal
   exchange or a demonstrated shell. He may publish after the password went
   public; watch without blocking. moreply's hardware offer (comments 43-44;
   3 vs 10 units, D-Link, eMMC reader) is a potential Q-027 bench lead if the
   owner approves private follow-up (N-039). Casto/L5/SWE claims (36, 38-40)
   are unverified; no purchase or seller contact.
   Private chat SWFL-mod lead (F-086/Q-040): obtain sanitized details via
   the chat intermediary, including branch/SWFL ID, modification, hash/
   signing method, flash route, SSH proof and brick/recovery; no SWFL
   modification/flash on 26 or 08 and no seller contact.
   Reported EVFS debug_mode_manager patch + UDS flash + SSH root (F-087/
   Q-041, group-call screenshots ~23:21-23:22 CET): obtain unit/branch, EVFS/SWFL
   IDs and hashes, full patch/image rebuild steps, UDS flash sequence and
   access prerequisites, SWE/signature handling, CheckMemory request/
   response, SSH/DLT logs, reboot/stability and recovery history. No flash
   on 26/08; bench only with full NAND/eMMC backup and recovery rehearsal.
   Owner toolchain context (F-088/S78, ~23:32 CET): ask for the exact GitHub
   repo/commit, E-Sys version and exact error/stage, how the DeepSeek
   direct connection worked, and which PSdZData version/files were used.
   New volunteer comment 45 (F-089/U13, 2026-12-30 00:30 UTC): self-reported
   US-spec 2016 F30 LCI no-nav owner at MV-130.008.020 offers read-only
   hardware info/configuration comparison/testing. Only with owner approval,
   ask for sanitized identity (HWEL/BTLD/CAFD/I-Step/SWFL/FA-SVT/TV-MV-HV)
   and whether UPD07044 is installed; no public reply, no write tests on his
   daily driver, no private-repo/credential sharing.
   New public EVFS method (comments 46-49, F-092/F-087; BimmerSLO/GoelBiju):
   review the archived repos and compare a44b39.../2e575f98... images,
   coding/SVK backup/restore, residual-mode cleanup, stock restore and F101
   TYPE_46; GoelBiju says other-firmware builds are untested and PSdZData +
   root password are required. ESP32 probe (F-093/Q-045): ASIX/D-Link did
   not bind in field/hybrid; only SMSC LAN9512/PL2303/CDC-ACM bound, 0 RX;
   single unreplicated experiment. No owner 26/08 flash; bench only.
8. **Active target:** the plan assumes 26 remains the active CarPlay target
   with strict 08/26 separation; confirm if 26 pauses behind the 08 milestone.

Until these inputs arrive, CP1/CP2, K1/K2, S1/S2, E2 and F1 can progress
without touching a vehicle.

## 10. Appendix - ZV kernel starting point (2026-12-29)

Static checks on `extract/kernel_extract/zImage` (4,367,598 bytes; Android
boot image kernel payload, `kernel_size=0x42a4ee`, `kernel_addr=0x8000`):

- Payload starts with `5a 56 01` ("ZV"); 2,825 `ZV\x01` headers plus 13
  `ZV\x00` markers. Final four bytes `b0 2b 8c e7` = little-endian CRC32
  `0xe78c2bb0`. Public mahmoodali analysis reports unpacked size 5,807,812
  bytes matching this CRC; independent reproduction is still open.
- Prior tries in this repo: gzip, zlib, raw deflate, LZMA, bzip2, LZ4 and
  zstd failed; binwalk found only a CRC32 table. Embedded IKCONFIG header
  `1f 8b 08 60 ...` is not a directly valid gzip.
- Preliminary inspection: `ZV\x01` blocks have a candidate 8-byte header
  (`5a 56 01 <type> <u16> ff <flags>`) and variable payload; in normal blocks
  `u16 = payload_len + 1 + 256*(7-type)` with types 0-7. `ZV\x00` markers
  appear in regular runs spaced 0x804 (2052) bytes, including inside the
  IKCONFIG gzip region. Exact layout and decoder are not solved.
- K1 requires output 5,807,812 bytes and CRC32 `0xe78c2bb0` plus intact
  banner/IKCONFIG; no partial result counts as decoded.

## 11. Evidence links

- [CarPlay guide](../docs/CARPLAY-GUIDE-EN.md) and
  [CarPlay testing without a car](CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md)
- [Issue #1 comment intel audit and repo/plan coverage](ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md)
- [Issue #1 comments 24-26 update](ISSUE1-COMMENTS-24-26-2026-12-29.md)
- [Issue #1 comments 27-29 and Xander README update](ISSUE1-UPDATE-2026-12-29-EVENING.md)
- [Issue #1 comments 30-32 and Mathis MINI CarPlay lab](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md)
- [Issue #1 comments 33-44, public root password and L5/Casto claims](ISSUE1-UPDATE-2026-12-29-NIGHT.md)
- [Issue #1 comment 45, US-spec 2016 F30 LCI, MV-130.008.020](ISSUE1-UPDATE-2026-12-30-EARLY.md)
- [SWFL-mod SSH lead (private chat screenshot)](SWFL-MOD-SSH-LEAD-2026-12-29.md)
- [Reported EVFS debug_mode_manager patch + UDS flash + SSH root](EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md)
- [Questions for the other owner / Xander](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md)
- [08 owner answers analysis and 26 HFS+ gap report](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md)
- [Tony follow-up answers analysis and updated 26 HFS+ status](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md)
- [Server handoff and PSdZData comparison tasks](../docs/00_SERVER-UEBERGABE-2026-12-29.md)
- [Archived 08 answers and provenance](../references/other-owner-answers-2026-12-29/README.md)
- [Issue #1 23-comment snapshot](../references/github-xander-issue-1-2026-12-28.md)
- [Issue #1 26-comment snapshot](../references/github-xander-issue-1-2026-12-29.md)
- [Issue #1 29-comment snapshot](../references/github-xander-issue-1-2026-12-29-evening.md)
- [Xander README 2026-12-29](../references/xander-sdk33-2026-12-29/README.md)
- [Issue #1 32-comment snapshot](../references/github-xander-issue-1-2026-12-29-late.md)
- [Mathis MINI EntryNav1 CarPlay repo](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md)
- [Issue #1 44-comment snapshot](../references/github-xander-issue-1-2026-12-29-night.md)
- [Issue #1 45-comment snapshot](../references/github-xander-issue-1-2026-12-30-early.md)
- [Issue #1 afternoon update, comments 46-49](ISSUE1-UPDATE-2026-12-30-AFTERNOON.md)
- [Issue #1 49-comment snapshot](../references/github-xander-issue-1-2026-12-30-afternoon.md)
- [Issue #1 18:00 snapshot with revised comment 49](../references/github-xander-issue-1-2026-12-30-evening.md)
- [BimmerSLO/entrynav1 EVFS tool mirror](../references/bimmerslo-entrynav1-2026-12-30/QUELLE.md)
- [GoelBiju EVFS research mirror](../references/goelbiju-entrynav-research-2026-12-30/QUELLE.md)
- [Official BMW UPD07044 update archive (MV 130.008.020 target)](../references/bmw-official-updates/README.md)
- [Casto Flasher site snapshot (comment 36 link)](../references/castoflasher-2026-12-29/README.md)
- [SWFL-mod screenshot, transcript and checksums](../references/swfl-mod-lead-2026-12-29/README.md)
- [EVFS patch screenshots, transcript and checksums](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md)
- [EVFS project-owner toolchain context](../references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md)
- [EVFS GitHub repository check](../references/evfs-debug-patch-ssh-claim-2026-12-29/GITHUB-REPO-SEARCH-2026-12-29.md)
- [08 root/SSH and CarPlay verdict](ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md)
- [Attack surfaces and how to use them](ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md)
- [26 low-risk plan](../docs/26-LOW-RISK-TESTPLAN-2026-12-28.md)
- [Debug-mode switching](DEBUG-MODE-SWITCHING-2026-12-28.md) and
  [verification log](../references/car26-2026-12-28-evidence/debug-mode-verification.txt)
- [Issue #1 update, comments 17-23](XANDER-ISSUE1-UPDATE-2026-12-28.md)
- [FLIC blocker and HFS+ route assessment](CAR26-FLIC-BLOCKER-2026-12-28.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)
- [Issue #1 comment 23](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8165589445)
