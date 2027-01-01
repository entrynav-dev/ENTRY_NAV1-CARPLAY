# Questions for the other EntryNav1 owner - HFS+ and the CarPlay path

Date: 2026-12-29 01:05 CET
Prepared for: XanderSDK33 (owner of the 110.x F31) and Tony on Reddit (owner
of the 130.008.003 "08" field car) / the 08 bench operator, plus anyone who
can answer an item, including their AI assistant. The 08 field car is Tony's,
not Xander's.
Prepared by: owner F31 130.026.001 ("26") project.
Goal: collect every open answer from the other owner(s) needed to unblock the
HFS+ workqueue port and a real CarPlay installation on the 26 car.

This file contains **questions only**. The answers are to be produced as one
separate file by the other owner / their AI (see "How to answer" below).

**Answer status (2026-12-29 01:47 CET):** the 08 field-car operator returned
all 72 IDs in `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md`. See the
[answers analysis](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md) and the
[private archive](../references/other-owner-answers-2026-12-29/README.md).
`[X]`/`[BENCH]` items were redirected to Xander and the testing-unit owner
and remain open. A focused follow-up for Tony's 08 bundle and remaining
08-side items is in
[REMAINING-ASKS-TONY-2026-12-29.md](REMAINING-ASKS-TONY-2026-12-29.md);
Xander and testing-unit items remain open and are not in the Tony-only file.
Tony's operator/AI answered that follow-up in
[ANSWERS-REMAINING-TONY-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md)
(analysis:
[TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md));
owner approval and file transfer remain pending.

Reference thread:
<https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1>
(23 comments; comment 23 is the current entry-point / recovery / sharing
discussion with cemck). No public reply, issue, artifact or edit was posted
by us for this file.

## How to answer

Please have your AI create **one file** named:

`ANSWERS-FOR-OTHER-OWNER-2026-12-29.md`

Use the **same question IDs, section order and priority** as below. Answer
every ID. If an item is not yours, not tested, or not shareable, mark it
`Not my unit / redirect to ...`, `Not tested`, `Unknown`, or `Cannot share`
instead of guessing. You may answer only what we can use; "no/not tested" is
a valid, useful answer.

Use this per-question format:

```text
### HF-01 [P0][08]
Answer: ...
Evidence / files: (name, branch/commit, SHA-256, link, log excerpt)
Unit / firmware / date tested: ...
Test status: static only | bench tested | car tested | not tested | unknown
Confidence: high | medium | low
```

Rules:

- One answer file with all IDs is preferred over scattered messages.
- Label what was **static**, **emulator/bench-tested** or **car-tested**;
  never present a hypothesis as a result.
- Include exact artifact names, branch/commit, unit identity and SHA-256
  where available. If an artifact is only partially shareable, say what can
  be shared.
- Do **not** include VINs, serial numbers, passwords, hashes of secrets,
  private keys, tokens, personal data or raw customer data. Sanitize or hash
  as appropriate.
- Do **not** run destructive or unproven tests on a daily-driver car just to
  answer. Defer tests to a restorable bench; mark them "not tested".
- If you are not the right owner for a tagged item, mark it
  `Redirect: <person/unit>` rather than answering for them.
- Keep this material private until both sides agree to publish. No public
  post from our side is planned or authorized.

## Tags and priorities

**Recipient / unit tags:**

- `[X]` XanderSDK33 / owner of the 110.x F31 and holder of the 110.x/130.x
  disassembly and CAFD measurements.
- `[08]` Tony on Reddit / owner or bench operator of the 130.008.003 (08)
  field car with the HFS+ workqueue history.
- `[BENCH]` owner/operator of the "testing unit" from issue #1 comment 22 or
  another restorable EntryNav1 bench.
- `[ANY]` any of the above who can answer; if not you, mark redirect.

**Priority:**

- `[P0]` blocks our next offline or bench step.
- `[P1]` important for the 26 HFS+ port or CarPlay design.
- `[P2]` useful background or longer-term comparison.

## Context already known from issue #1 and our work

Use this to avoid repeating public facts. Corrections are welcome.

- We work on the owner F31 at 130.026.001 ("26"). Final goal: a verified
  CarPlay installation through the installer. Root/SSH/debug are enablers,
  not the finish line.
- On 26 we have written TRACE/HUTR=01 with readback. After a full reboot,
  `eth0` exposes only DLT TCP 3490; 3804/3806 and all 13 DSI high ports
  returned RST; SSH 22 stayed closed. `usbDLink0` was never tested because no
  supported adapter was available.
- F028 is closed for us: status/stop are gate-free on independent units, but
  start requires session 0x60 + SecurityAccess level 0x15; the L5 key is
  missing and no forge/downgrade is known. Online ISTA/AOS is untested.
  F028 start was not sent on 26 in our sessions.
- FLIC USB failed on 26: the audio-only player ignores the video pad and
  GStreamer returns not-linked before FLIC chunk decode; the GOT was never
  armed. This trigger is out for us.
- The DLT 3490 LayerManager boot race failed in two controlled 26 attempts
  and is structurally blocked by boot order (pre-marker marker vs eth0/DHCP
  timing). The dlt-system 0x1001 callback is a hardened logging stub; DLT
  daemon remote CVEs lack a reachable trigger.
- The external 130.008.003 HFS+ workqueue chain is hardware-proven to execute
  `/bin/sh` as root in v3/v5, but no usable root shell or SSH was obtained;
  v4-v7 delivery attempts failed; the v7 white screen is an HBMost/MSR
  service failure, not root; about 20 stick iterations produced no usable
  shell. The exact unit and recovery status are among our questions.
- 26 `hfsplus.ko` is confirmed vulnerable to the pre-fix `hfsplus_readdir`
  CVE-2012-2319, but there is no 26 exploit image, no 26 kernel symbols and
  no 26 vmlinux/System.map in our repo. The production APPKERN is
  ZV-compressed; a public 130.026.001 analysis reports a 5,807,812-byte
  unpacked image matching trailing CRC32 `0xe78c2bb0`, but we have no decoder.
- CarPlay: no verified end-to-end CarPlay installation exists on any real
  EntryNav1 in our project. Our installer contains a phase-1 payload but no
  HMI plugin (`EntryCarPlayDW`); display, audio, microphone, touch, iDrive
  controls and reverse-camera behavior are untested. The 0.10.0 field run on
  130.008.003 wrote HUTR=01 and did not install CarPlay.
- Public teardown facts: no Wi-Fi on the 2015 design; USB host-only; Apple
  MFi authentication chip optional over I2C; board harness debug UART goes
  to the secondary MCU (MPC5668 via MAX3221E), not the Tegra; no async UART
  on reachable baseboard test points; Tegra UART/USB0/JTAG at the VCM
  card-edge; W25Q32 SPI and eMMC/NAND are storage leads. The 130.008 coding
  read showed `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`, `REMOTE_HMI`, `A4A` and
  `ENABLE_SW_INFO_REQUEST` active; `ENABLE_VIRTUAL_DEVICES` and `MIRRORLINK`
  were absent. Xander's 110.x CAFD enumeration so far shows only
  `DEBUG_HCI_TRACE_EIN_AUS` among `DEBUG_` names.
- Comment 23 asks cemck the four questions: entry point (signed SWUP /
  unsigned `kisurecovery` / earlier parser bug), firmware scope
  (110.x/130.x/both), recovery story and sharing. Our static check confirms
  `kisurecovery` imports `system`/`popen`, contains
  `/usr/bin/timeout -t 120 /bin/sh `, `install_area`/`active_area` strings
  and root trigger units, but unsigned USB reachability and filename control
  are unproven.

## 1. Units, ownership, test bench and recovery

- **UNIT-01 [P0][ANY]** Which unit(s) and exact software are you answering
  for (110.x F31, 130.008.003 field/bench unit, 130.026.001 unit, another
  bench)? Give HWEL, BTLD, CAFD and EVFS/AppFS versions, whether the unit is
  a car or a bench, and how it relates to issue #1 and to the "testing
  unit" in comment 22.
- **UNIT-02 [P0][08]** Which exact unit ran the HFS+ v1-v7 work? Is it the
  same 130.008.003 field car as issue #1, or a separate contact/bench unit?
  What is its current state, and is it available as a validation bench?
- **UNIT-03 [P0][BENCH]** Is the "testing unit" from issue #1 comment 22 a
  separate, restorable unit, not the 26 car? Give exact HW/SW, ownership,
  the full NAND dump/reflash recovery path, and whether recovery has been
  rehearsed. (This is our Q-027.)
- **UNIT-04 [P1][BENCH]** Is there a second restorable or donor EntryNav1 for
  destructive validation of 26-specific payloads? What accessories are
  available: display/video, iDrive controller, 12 V supply/wake path, real
  iPhone/cable, supported DUB-E100/AX88772B adapter, UART/card-edge access,
  NAND/eMMC reader?
- **UNIT-05 [P1][08][BENCH]** Which recovery paths are actually confirmed for
  the 08/test unit(s): full NAND dump + reflash, card-edge interface, service
  connector, UART, or another method? Who performed it, and are backup files
  and hashes available?
- **UNIT-06 [P1][ANY]** Which tests may we ask you to perform, and under what
  conditions (bench only, restorable unit, car parked/charger connected, no
  daily-driver risk)? Are there any restrictions on car time, power cycles,
  USB sticks or data sharing?

## 2. HFS+ workqueue: artifacts, trigger, v1-v7 and recovery

- **HF-01 [P0][08]** Which HFS+ workqueue artifacts can you share for our
  130.026.001 port (reference-only or otherwise): the
  `build_workqueue_*.py`/build scripts, the HFS+ image generator, kernel
  audit/ROP reports (for example `INFORME_AUDITORIA_FS_KERNEL_2026-12-24`,
  `INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24`,
  `INFORME_VALIDACION_PREROP_COMPACTA_V5_2026-12-25`), the 08
  `vmlinux.elf`/`hfsplus.ko`/`main_kernel.config`, payload images, logs and
  test harness? For each: filename, version/commit, SHA-256 and any sharing
  restriction.
- **HF-02 [P0][08]** Confirm the exact 08 chain with version/unit detail:
  HFS+ CVE-2012-2319 trigger -> ROP pivot -> workqueue helper -> `/bin/sh` as
  root. Which kernel base/addresses/build were used, how were ASLR and base
  calibrated, and can you share the disassembly/address notes?
- **HF-03 [P1][08]** For v3/v5 root helper evidence: what exact command(s)
  ran as root, and how was that proven (SysRq marker, `/bin/sh`,
  `/bin/sleep`)? Can you share the sanitized v3 marker and v5 helper logs?
  Was v1 (16:43:09) a genuine root proof or not? The field text and final
  report disagree; please resolve what actually executed.
- **HF-04 [P1][08]** For v4-v7 delivery: what exact payload commands and
  failure modes were observed (background jobs needing `/dev/null`, PATH or
  `/sbin/sleep` behavior, foreground vs background listener, ports
  81/8888/65200/3490, Windows Public profile, stick re-trigger, the v7
  `echo b` loop, unknown v6)? Which ports were actually tried vs never
  reached? Any v8/R2 or later attempts and results?
- **HF-05 [P0][08]** Trigger mechanics needed to rebuild the HFS+ image:
  filesystem/container layout, image size, label, partition/offset, FAT32 or
  other wrapper, directory/file names, whether the unit auto-mounts the HFS+
  image or requires opening a file in the media browser, required stick
  removal/reboot/timing, and typical iteration count.
- **HF-06 [P1][08]** What is the exact state of the HFS+ test unit now
  (bootloop recovery, current SW, display/HUD, logs)? Was it opened or
  hardware-modified? What backups exist, and what was done after the v7
  white screen and the subsequent HUD reconnects?
- **HF-07 [P1][08]** What caused the v7 white screen and the HUD
  reconnections? Was it the HBMost watchdog/SIGABRT, USB reinsertion, camera,
  or another trigger? Was dmesg, a core, or MSR/HBMost telemetry captured?
- **HF-08 [P1][08]** Did any HFS+ run ever yield an interactive root shell,
  SSH, a working TCP listener, or persistent debug mode, or only the root
  helper / SysRq marker? What is the strongest evidence for the best result?
- **HF-09 [P1][08][BENCH]** Would you be willing to validate a 26-specific
  HFS+ image/ROP chain first on a restorable bench or donor unit before it
  touches the 26 car? What preconditions would you require (backup,
  recovery rehearsal, one controlled test, serial/DLT capture)?
- **HF-10 [P1][ANY]** Do you have any 130.026.001-specific HFS+ progress:
  symbols, kernel base, workqueue/helper addresses, a test image, or a QEMU
  setup? Any other HFS+ variants or triggers tested on 130.x units?
- **HF-11 [P1][08]** Can you provide a short safe-test card for a fresh
  130.008.003 unit: preconditions, exact files, expected output, success and
  stop criteria, and recovery steps?
- **HF-12 [P1][08]** Based on v1-v7, what must we specifically avoid repeating
  on 26: blind stick iterations, `echo b`/SysRq loops, leaving the stick
  inserted, firewall/port assumptions, or anything else?
- **HF-13 [P2][ANY]** Are there any additional raw v1-v7 reports, field
  clarifications, scripts or logs not yet mirrored, or 130.008.003
  EVFS/AppFS/kernel containers and NCD backups that can be shared privately
  with hashes?
- **HF-14 [P0][08]** Please share the **actual working USB-pendrive exploit
  script/package** that produced the hardware-proven root helper on
  130.008.003, not only the reports. We need everything needed to rebuild
  and run it: the HFS+ image generator, the `build_workqueue`/workqueue
  scripts, the USB-stick writer and final USB image, the overflow trigger
  and ROP-chain builder, the workqueue/helper payload, kernel address and
  gadget files, the root-stage scripts, configs, dependencies (for example
  Python version and tools) and the exact command line used. Include file
  names, versions, SHA-256 hashes and whether the files are the exact ones
  used from the pendrive. If the full script cannot be shared, share as much
  source, layout and algorithm as possible and state what is withheld and
  why.
- **HF-15 [P0][08]** Please separate the versions clearly: (a) the exact
  script/build that demonstrated root-helper execution in v3/v5, and (b) the
  versions that produced the white screen, loops or listener failures. Which
  one is "the working USB-pendrive exploit" that we should port? Were v3/v5
  built from the same script as v4-v7? What is still broken in the delivery
  channel (listener, SSH, firewall, `/dev/null`, stick re-trigger), so nobody
  mistakes a root-marker script for a working remote shell?

## 3. 26 kernel, ZV compression and symbols

- **KER-01 [P0][ANY]** Do you have, or can you obtain, any 130.026.001
  production-kernel artifacts: `vmlinux`, `System.map`, a kernel dump,
  production IKCONFIG, the ZV-unpacked image (reported 5,807,812 bytes), or
  the ZV decoder? If not yours, can you point us to the owner/source
  (including the source behind mahmoodali's public 5,807,812-byte result)?
- **KER-02 [P0][ANY]** Do you have documentation, scripts, or code for the
  ZV block format/decoder (`5a 56 01` blocks) or the acceptance SHA-256/CRC
  details? If sharing is restricted, can you share the algorithm/format and
  verify our decoded output?
- **KER-03 [P1][X]** Can you share 110.x and/or 130.x kernel configs,
  `vmlinux`, `hfsplus.ko` or module hashes for comparison, especially USB
  gadget/NCM, KALLSYMS, ASLR/mmap, and HFS+ build details?
- **KER-04 [P1][ANY]** Does any 130.026.001 kernel/emulator environment exist
  that can run the production kernel or a 26 HFS+ image (QEMU, extracted
  rootfs, test harness)? Can we get access or the setup notes?
- **KER-05 [P2][X]** Are the production config differences between 110.x and
  130.x known (USB gadget, KALLSYMS, ASLR, memory split)? Can you share the
  configs or a diff?

## 4. Debug mode, 110.x measurements, CAFD/coding and F028

- **DBG-01 [P0][X]** Please share the promised 110.x on-car measurements:
  CAFD version, actual TRACE/HUTR byte at group 3004 / 0x0B (`0x30040B`),
  NCD/coding read and backup hash. Is it 130.026.001 any different?
- **DBG-02 [P0][X]** For CAFD `00000DED_003_015_007`: enumerate/diff the
  named parameters and report whether any debug-mode or CarPlay parameter
  exists. Is `DEBUG_HCI_TRACE_EIN_AUS` really the only `DEBUG_` parameter?
  Any hidden/encrypted `System_Adjustment` logic that could act as a
  fw-debug flag? What did the full 110.x vs 130.x CAFD comparison show?
- **DBG-03 [P1][X]** Can you share the 110.x `debug_mode_manager` version,
  call graph and binary comparison against 130.026.001 3.9.0? Are
  `vmostcdcfb` and `fw-debug-mode.service` still the only callers? Is
  `fw-debug-mode.service` enabled via a symlink in your 110.x extract, or
  truly orphaned? We found the `multi-user.target.wants` symlink in
  130.026.001.
- **DBG-04 [P1][X]** Did any test in a Coding (`10 41`) or Programming
  (`10 02`) session return a SecurityAccess `27` seed? What did E-Sys
  Expert-mode/ISTA do? Even if a seed is offered, where would the L5 signing
  key come from? This is GoelBiju's question in comment 18.
- **DBG-05 [P1][X]** Has genuine online ISTA/AOS (or a workshop) been tried
  for the F028 L5 challenge or a debug-facilities activation? What did the
  backend allow/refuse, and is there any non-catalog routine path? Exact
  responses/logs if permitted.
- **DBG-06 [P1][X][ANY]** Can you share the 130.008 coding read from
  alpgucuk and the 130.011 U09 coding dump (TRACE/HUTR,
  `REMOTE_HMI`, `A4A`, `API_APPLE_AUTH_CHIP_ON_OFF`,
  `ENABLE_SW_INFO_REQUEST`, `ENABLE_VIRTUAL_DEVICES`, `MIRRORLINK`)? Exact
  values, version numbers, and whether any debug flag appears.
- **DBG-07 [P1][X]** Have you obtained any shell, SSH or debug access on the
  110.x F31 since the earlier no-shell reports? If yes: method, unit state,
  persistence and evidence. If no: what is now the best route and blocker?
- **DBG-08 [P2][X]** After TRACE=01 or debug attempts, what did port scans on
  the 110.x F31 show (at-rest full scan, TRACE=01/hybrid ports, high ports,
  `usbDLink0`)? Any differences from the 26/130.x results?
- **DBG-09 [P1][ANY]** Can you share 130.008.003 EVFS/AppFS/kernel
  containers, original NCD/coding backup, or F028 test logs, with hashes and
  branch/commit? We lack the exact 08 images for comparison.
- **DBG-10 [P1][X]** Do our F028 session-0x60 + SA-level-0x15 gate,
  TRACE=hybrid-not-SSH, and debug-manager permission conclusions hold on
  110.x? Any difference in switch values, callers, firewall or manager
  behavior?

## 5. KISU, SWUP, update and recovery paths

- **KISU-01 [P0][X]** Can you share the full disassembly of the 110.x/130.x
  update/recovery binaries and `debug_mode_manager`/`fw-*-mode-v4` firewall
  logic you offered to compare? Which versions/builds, hashes, and format
  (Ghidra/IDA exports, annotated functions, file names)? If only parts can
  be shared, name the functions/offsets.
- **KISU-02 [P0][X]** Please confirm or refute our static findings on
  `kisurecovery`: imports `system`/`popen`; literal
  `/usr/bin/timeout -t 120 /bin/sh `; `install_area`/`active_area`; root
  condition-log units `kisu-isteprestore.service` and
  `kisu-sessrollback.service`. How exactly are `<dir>` and `<name>`
  constructed, and can an attacker control the filename or directory entry?
- **KISU-03 [P1][X][ANY]** How does `kisurecovery` scan
  `install_area`/`active_area`? Which names/paths reach the `/bin/sh`
  invocation? Is there a filename, metachar, or directory-traversal
  injection? Any earlier parser bug in the update handler?
- **KISU-04 [P1][X][ANY]** For the signed SWUP flow (`kisuswagnt`): how do
  `SIGNVERIFYOPTION=1`/SHA-1 bypass, the internal "signature bypassed" branch,
  verification-vs-extraction order, and libarchive 2.8.4 XAR/symlink handling
  behave in your branch? Is there any reachable writer or bypass?
- **KISU-05 [P1][ANY]** Could an unsigned USB/SWUP path populate
  `install_area`/`active_area` or create `istep_update_requested.log` /
  `kisu_session.log`? Has any unsigned trigger or parser bug been tested?
  What differs between 110.x and 130.x (signing, layout, services)?
- **KISU-06 [P1][X]** Is there a known trigger for
  `earlystarter::Startusbrecovery`? Does it start `sshd`, and with which
  firewall/profile state? Tested on any branch?
- **KISU-07 [P2][ANY]** Since our earlier analysis, has anyone found a
  KeenLab-style firmware-update/code-signing root on EntryNav1 (not NBT), or
  a new SWUP/update parser PoC? What exactly is the entry surface?
- **KISU-08 [P1][X]** Can you review our KISU/SWUP static findings against
  your binaries and mark each as confirmed, refuted, or untested? If a
  function/offset differs between 110.x and 130.x, please note it.

## 6. USB-Ethernet, DSI high ports, Speech 48925 and network surface

- **NET-01 [P0][X]** Has the `usbDLink0` live test been done with TRACE=01
  and a supported DUB-E100/AX88772B? Reproduce the exact test: adapter
  model/firmware, date, port scan results for 3490, 3804/TCP+UDP, 3806 and
  the 13 DSI high ports (especially 48925), and the DLT stream. Did any
  listener actually bind?
- **NET-02 [P1][X]** If not yet done, when and how will you test it? Can you
  share raw DLT captures, scan output, adapter USB IDs and any adapter power
  or detection issues?
- **NET-03 [P1][X]** Does `96-ethDLink`/`startNET.sh`/asix behavior differ
  between 110.x and 130.x? Any findings on adapter timing or whether debug
  mode hardcodes asix/sshd/TCP 22? Your comment 20 says the correct adapter
  was arriving; please report the result.
- **NET-04 [P1][X][ANY]** Has anyone sent a live request to Speech 48925
  (`HBSpeech.service`, root `/opt/speech/Speech`, `CHBJobExecutor::execute`,
  `doExportTCPIP`) on 110.x/130.x? Any protocol capture or evidence whether
  a DSI request can reach `system()` or another command path?
- **NET-05 [P1][ANY]** Are the 13 DSI high-port numbers stable across boots
  and branches, or dynamic? Did any other service (conn-static/navigation
  inputs) appear in live scans or DLT? Any listener-bound-to-interface
  surprises?
- **NET-06 [P2][ANY]** Any new results on the running-HMI 0x1001 heap OOB /
  DLT 3490 residual lead, or is it still unsolved and low priority?

## 7. cemck, CarPlay HMI, Apple authentication and bench validation

- **CP-01 [P0][X]** Has cemck replied privately with the entry point,
  firmware branch, privilege level (root / hbcom / udsdiag / media / UI only),
  recovery path or any PoC/artifact? If yes, can you relay or share it with
  his consent? If no, please repeat the four comment-23 questions and record
  his answer.
- **CP-02 [P0][X]** Can you confirm whether cemck's three screenshots
  (Multimedia > AUX front > Apple CarPlay; Apple CarPlay menu with Pair demo
  iPhone / CarPlay settings / Check USB iPhone; color-bar timer pattern) are
  emulator/frontend or real-HU evidence? Does he share the emulator, frontend
  or UI hooks, and under what terms?
- **CP-03 [P0][X][ANY]** Do you have the HMI plugin `EntryCarPlayDW` (source,
  binary or interface docs), an equivalent EntryNav1 HMI integration, or a
  contact who does? What exactly is missing for an iDrive CarPlay menu,
  show/hide, focus/overlay, reverse-camera/PDC priority and stock-UI return?
- **CP-04 [P0][X][ANY]** On 110.x and other units: is the Apple MFi
  authentication chip populated and reachable over I2C? What are
  `HasAppleAuth` and `API_APPLE_AUTH_CHIP_ON_OFF=aktiv` in practice? Any
  photos, I2C probes, chip markings or `i2cdetect` results? Is it present on
  the 130.008/130.011 units?
- **CP-05 [P1][X][ANY]** What is the USB configuration in 110.x/130.x
  (host-only, gadget/NCM options, role switch)? Is any USB role/config
  switching or NCM path possible for CarPlay, or does the current evidence
  rule it out?
- **CP-06 [P0][X][ANY]** Is a real EntryNav1 CarPlay bench available (unit +
  display/video path + iDrive controller + 12 V/wake + real iPhone/cable)?
  Can we coordinate tests on it, or can you point us to a restorable bench?
- **CP-07 [P1][X][ANY]** What is the current state of the native/ported
  CarPlay stack (`en1_carplay`, supervisor/service, HMI plugin)? What has
  actually run on a real EntryNav1, and what are the exact blockers: Apple
  auth chip, USB/NCM, H.264 profile, display/LayerManager, ALSAAudio/mic,
  touch/iDrive, reverse camera/PDC?
- **CP-08 [P1][X][ANY]** Has any real EntryNav1 demonstrated CarPlay or
  AirPlay (even a UI frame or session) on 110.x or 130.x? What method and
  evidence? Was root required? Any hidden OEM CarPlay/Apple plugin beyond
  `HBCarPia`?
- **CP-09 [P1][ANY]** What CarPlay test evidence exists from laptop/QEMU
  setups or cemck's emulator (iPhone model/iOS, cable, display/audio/mic,
  focus tests)? What would you accept as "CarPlay working" on EntryNav1
  (acceptance criteria)?
- **CP-10 [P2][X]** Can you share 110.x (and 130.x if available) kernel/rootfs
  files or configs needed for USB, audio, video and input comparison, with
  hashes?
- **CP-11 [P1][X][BENCH]** Would you validate a 26-specific HFS+,
  installer-payload or CarPlay/HMI build on a restorable bench before the 26
  car? What are the prerequisites (backup/recovery, gated build hash,
  bench time, iPhone/display), and can you estimate availability?
- **CP-12 [P0][X]** If cemck shares his USB-stick exploit, please obtain the
  **full working package**: the USB-pendrive exploit script(s), overflow
  payload, HFS+/container image or on-disk layout, build/pack tools,
  helper/root-stage files, trigger and run instructions, and SHA-256 hashes.
  Clarify whether it uses the same HFS+ overflow, a different update/parser
  bug, or a signed/unsigned SWUP path, and whether it has been demonstrated
  on a real unit or only in an emulator.

## 8. Hardware, UART, card-edge, W25Q32 and RCM

- **HW-01 [P1][X]** Do you have Card-edge UART/JTAG/USB0 pinout details,
  connector/board photos, voltage/level measurements, or a test-point map for
  the VCM/Main Board? Are any of these shareable?
- **HW-02 [P1][X]** Confirm for 110.x: the board harness "Debug UART" goes to
  the secondary MCU (MPC5668 via MAX3221E), not the Tegra; no async UART on
  reachable baseboard test points; the Tegra UART/USB0/JTAG cross the VCM
  card-edge. Any exception or successful Tegra UART access?
- **HW-03 [P2][X]** What are the storage details for W25Q32 SPI/BCT, eMMC and
  NAND: chip access, read-only dump feasibility, any existing dumps/hashes,
  and how they map to the Linux filesystems/HMI?
- **HW-04 [P2][X]** What are the measured RCM/APX USB PID and the T20/T30
  finding on 110.x? Any RCM/Fusee Gelee attempt, and what did it show? Is
  classic Fusee Gelee applicable or not?
- **HW-05 [P2][X][08]** Do you have the VCM 900-60852 / Yamaichi AK 22 15366
  FF connector pinout, service manual pages, teardown photos or board
  revision information that can be shared? What was measured on the 307 kHz
  link?
- **HW-06 [P1][08][BENCH]** Has the 08/test unit been opened or modified
  (chip reader, card-edge access, UART)? What physical recovery options were
  actually tested, and is there any backup/dump with hashes?

## 9. Coordination, sharing and follow-up

- **CO-01 [P1][ANY]** Can you return **one answers file** named
  `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` with all IDs? What is your
  preferred private channel for file exchange, and is there any restriction
  on sharing these questions/answers with another owner's AI?
- **CO-02 [P1][ANY]** For every artifact you can share, please state
  license/embargo/attribution terms and whether it can be used for the 26
  port or only as reference. Which files need redaction (VIN, serials,
  personal data, credentials)?
- **CO-03 [P2][ANY]** Are you willing to answer follow-up questions after the
  first answers file, and what is your expected turnaround? Who is the right
  contact for the 08 unit if it is not you?
- **CO-04 [P1][ANY]** Do you agree that all of this stays private until both
  sides agree to publish? Can we coordinate with cemck and with the 08 owner
  through you, with their consent? No public post will be made by us without
  approval.

---

Count: 72 questions across 9 sections.

If you are answering for the 08 unit or a bench but not for Xander's 110.x
F31, answer the relevant tags and mark the rest
`Not my unit / redirect to ...`. If you are Xander, please answer `[X]` items
and forward `[08]`/`[BENCH]` items if you can. State clearly which answers are
static, bench-tested, car-tested, or not tested.
