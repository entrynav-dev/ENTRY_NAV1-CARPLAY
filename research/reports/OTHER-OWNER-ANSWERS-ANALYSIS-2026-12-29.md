# Other-owner answers analysis and 26 HFS+ gap report (2026-12-29)

Source: [archived answers](../references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md)
(SHA-256 `f8eff76ec7b47d7bb658d47cbb49846bfcb38552228786f455ff4e2752635ff7`).
Answering party: **operator of Tony on Reddit's 130.008.003 ("08") field
car**, AI-assisted. The 08 car belongs to **Tony on Reddit**, not
XanderSDK33; Xander owns the 110.x F31. Not the 26 project and not the
comment-22 testing unit.
Evidence cutoff: 2026-12-28 18:18 CST = 2026-12-29 01:18 CET.
Questions answered: all 72 IDs in the
[questions file](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md), with `[X]` and
`[BENCH]` items generally redirected.
No public post was made.

> **Follow-up update (2026-12-29, later):** Tony's operator answered the
> remaining asks in
> [ANSWERS-REMAINING-TONY-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md).
> That follow-up supersedes several points below: the installed 08
> `hfsplus.ko` is `0d74d67f...`, not `f5eab534...` (which is the lab
> reference and matches our 26 module; `.text` identical, 22 `.rodata` bytes
> differ); the complete 213-file manifest/hashes are supplied but all files
> remain pending Tony's owner approval; the corrected 72-ID answer file has
> SHA-256 `8ca8d376...` and is not yet in hand; v9 was written to USB but has
> no validated field result; the 08 NCD read shows HUTR=0x00. Use
> [TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md)
> for current status.

## 1. Bottom line

1. **The 08 HFS+ chain is real, but it is a root-helper endpoint, not a
   remote shell.** v3 and v5 prove `/bin/sh -c <script>` ran as root via a
   foreground SysRq marker. No HFS+ run ever produced an interactive shell,
   SSH, a listener, or a captured `uid=0`.
2. **The 08 HFS+ artifacts and trigger are now described in enough detail to
   rebuild the 08 chain,** including the exact image layout, stack offsets,
   fixed 130.008.003 addresses, image/builder hashes and field commands.
3. **Those addresses are 130.008.003-specific and must not be reused on 26.**
   The 08 operator has no 130.026.001 `vmlinux`, `System.map`, kernel dump,
   ZV decoder, production IKCONFIG, 26-specific HFS+ chain or 26 QEMU setup.
4. **There is no complete "working USB-pendrive remote-shell" package.**
   v3/v5 proved helper execution only; v4-v8 delivery attempts failed; v9 is
   offline-validated only. R2-pure (debug switch `04 86`, authorized_keys,
   sshd) was never attempted because root was never obtained.
5. **The 08 car is not a restorable bench.** It has no NAND/eMMC dump, no
   reflash path, no UART/card-edge/service-connector recovery and no
   backup; only USB removal and power cycling were used. The issue #1
   comment-22 "testing unit" is **not** the 08 car; its ownership/recovery
   remains unresolved with the user/Xander.
6. **Our 26 HFS+ exploit is still missing three hard prerequisites:** 26
   kernel symbols/ZV decoding, an approved 08 artifact bundle (plus a
   restorable bench), and a delivery design that turns root-helper execution
   into a usable, recoverable channel without the known port/background-job
   failures.
7. The 08 operator could not answer Xander's 110.x measurement/CAFD/coding,
   KISU/SWUP disassembly, usbDLink0/DSI/Speech, cemck, hardware/card-edge or
   CarPlay-bench questions. Those remain open on Xander's side. On 08 there
   is no CarPlay HMI plugin (`EntryCarPlayDW`), no verified Apple MFi chip
   probe, no CarPlay bench/iPhone and no CarPlay session.

## 2. 08 unit identity and constraints

- Unit: owner's **2015 US-label EntryNav1** (Magneti Marelli EN1, model
  **MED** per the 2026-12-05 A19 label correction; earlier NED reading was
  wrong). Owner: **Tony on Reddit**. It is a running field car, not a bench.
  Not TedWu716's 2016 F30 130.008.003 and not the comment-22 testing unit.
- Identity: HWEL `000019F8` / `004.002.001`; BTLD `00001ABA` / `130.008.001`;
  FLSL `0000246E` / `130.008.003`; EVFS `00002465` / `130.008.003`; AppFS
  `00002466` / `130.008.003`; APPKERN `0000246D` / `130.008.003` (Linux
  `3.1.10-WR3.0.2ax_standard`); IBAD `0000246A` / `130.008.003`; CAFD
  `00000DED` / `003.015.028`. 23 F101 entries, 18 SWFLs. Label SW ID
  `F020-15-07-501`; no post-work live I-Step read.
- All HFS+ v1-v8 field runs were on this same car. At cutoff it was
  operational, answered DID at `203.0.113.188`, stick removed, no root,
  SSH, debug mode or persistent modification.
- No restorable bench/donor, no NAND/eMMC dump, no hardware recovery, no
  chip reader, no UART/card-edge wiring, no supported USB-Ethernet adapter,
  no iPhone/CarPlay test set. Only USB removal and power cycling recovered
  the HBMost white screen; that is not a validated recovery for a bricked
  unit.
- Sharing: private research/port-reference only, owner approval required,
  attribution, as-is, proprietary BMW/Marelli firmware restrictions, no
  redistribution; VIN/serials/credentials removed; passwords and private
  keys not shareable at all.
- The 08 operator can answer follow-ups privately and may consider
  non-destructive tests on the 08 car with owner approval; cannot accept
  26-specific destructive payloads and has no bench.

## 3. HFS+ exploit chain and trigger (130.008.003)

### 3.1 Chain

```text
raw HFS+ USB volume (MBR type 0xaf)
  -> hfsplus_readdir reads root-directory catalog record a.mp3 with
     entrylength=1008 into the 520-byte stack struct hfsplus_cat_entry
  -> saved r4..fp overwritten at E+820..851; saved PC at E+852
  -> saved PC = GCAP 0x80058f3c; pivot table at T = E+0x20
  -> ROP copies a 256-byte blob to M = 0x8056e574, sets
     work.func = __call_usermodehelper (0x8005a86c) and calls
     schedule_work (0x8005c470)
  -> root kworker runs __call_usermodehelper -> kernel_execve
     /bin/sh -c <script> as root; ROP parks in msleep (0x80052c34)
```

- 08 kernel: `3.1.10-WR3.0.2ax_standard`, built 2016-02-10, ARM, base
  `0x80008000`, SMP/PREEMPT, VMSPLIT_2G, **no KASLR, no stack canary, no
  LSM**. Addresses are fixed; no ASLR/base calibration was needed. They were
  resolved against the exact 08 `vmlinux.elf`.
- Additional 08 addresses from the answer: `POP_R0_PC 0x803d9670`,
  `POP_R3_PC 0x80008930`, `POP_R4_PC 0x8000b498`,
  `CALL_R3_POP 0x80012bf4`, `COPY_GADGET 0x80067d34`,
  `MSLEEP 0x80052c34`, `SPIN 0x8000eb5c`.
- Boundary: no direct `uid=0` capture and no live `ps`/`dmesg`; root proof
  is the foreground SysRq marker in v3/v5.
- **26 relevance:** 26 `hfsplus.ko` has SHA-256 `f5eab534...ad71`, which
  matches the 08 **lab reference**, not the installed 08 module
  (`0d74d67f...`). Their `.text` is identical (only 22 bytes in
  `.rodata.str1.4` differ). The **kernel core build and addresses differ**
  and are not 08 addresses; kernel equivalence is not established. The 26
  production kernel is ZV-compressed and has not been decoded; production
  config/no-KASLR/canary/LSM parity is unverified. See the follow-up/F-075.

### 3.2 USB image and trigger

- Raw HFS+ volume inside an MBR USB image; **no FAT32 wrapper**.
  - Raw image: 8,388,608 bytes, SHA-256
    `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9`
    (`poc/hfsplus_cve2012_2319_rop_nc_shell_compact.img`).
  - USB image: 9,437,184 bytes, SHA-256
    `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7`
    (`poc/usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img`), MBR
    partition type `0xaf` at LBA 2048, raw HFS+ at USB offset `0x100000`.
  - Volume label `ENTRYNAV`; root-directory normal FILE record `a.mp3` with
    `entrylength=1008`; compact build root folder valence=1 / i_size=3
    layout. The malformed catalog data is arranged so mount/reads work.
- Trigger: insert with the HU already booted and normal. `ceconn` mounts
  the volume read-only (flags `0x40b`, without `nodev`) and `bullet` reads the
  directory. **No manual opening of `a.mp3` in the media browser is
  required.** "leyendo" is necessary but not sufficient (v8 showed it for
  ~10 min without a connection). Timing is nondeterministic; ~20 insert/
  remove cycles were used across v1-v8. Never boot with the stick in place;
  remove on white screen/reboot or timeout. Repeated reboots with the stick
  inserted can re-trigger the HFS+ read and loop.
- Builder lineage: `build_hfsplus_poc.py`, `build_hfsplus_rop*.py`,
  `build_fallback.py` (`057b52d9...`), `wrap_fallback.py` (`05be9ba6...`),
  `write_usb_fallback.ps1` (`bd0857fe...`); workqueue builders v1-v9 listed
  in HF-14/HF-15. v8 and v9 image hashes: v8 USB `03af5960...aed37e`, v9 USB
  `2cbd7da4...c167`. Full raw/USB pair table is in HF-15.

## 4. Field results v1-v9

| Version | What it was | Field result | Evidence grade |
| --- | --- | --- | --- |
| v1 | Background listeners 3806; background `(sleep 20; echo b > /proc/sysrq-trigger)&` marker | Restart 16:43:09, but **not a genuine root proof**; background marker needs `/dev/null`, foreground listener never observed; restart unattributed | Not root proof (conflict resolved) |
| v2 | Background listeners 3806/3807; no marker | No listener; HU stayed on "reading" | Reported; no root |
| v3 | Background 65200/3490 listeners; foreground 90 s sleep + SysRq marker | Restart 17:24:30.803; `/bin/sleep 90` and root-only SysRq write executed; **root helper proven**; listeners never observed | Hardware root-helper proof |
| v4 | Foreground `nc -ll -p65200` then fallback 3490; no marker | No connection, no marker; ~5 min "leyendo"; manual restart | No root proof; firewall/port failure |
| v5 | Foreground `timeout -t 60 nc -ll -p65200` + SysRq marker | Marker/restart 18:04:17; **root helper proven**; no listener | Hardware root-helper proof |
| v6 | Foreground reverse to port 81 + marker | Zero reverse connections; restart 18:23:14; likely marker but no direct marker log; Windows Ethernet was Public until 18:26:43 | Inferred, not primary proof |
| v7 | Foreground reverse loop to 81/8888 + `echo b` | No connection, no restart for ~7 min; white screen at 18:42:15 was a separate HBMost SIGABRT, not the marker | Delivery failed; white screen not root |
| v8 | Reverse to 81 + listener fallback 3806; no marker/no reboot | ~10 min "leyendo"; no 81 or 3806 connection; trigger/helper unresolved | Negative for shell; trigger not confirmed |
| v9 | BusyBox-explicit reverse to 81 then 8888, sentinel + persistent reverse + SysRq marker | **Offline build/Unicorn/chroot PASS; no field result** | Not field-certified |

The operator's summary: **there is no version that yields a remote shell.**
The "working USB-pendrive exploit" is the HFS+ → ROP → workqueue →
root-helper chain, with v3/v5 as its hardware proof. R2-pure (debug switch
`04 86`, authorized_keys, sshd) was never attempted because root was never
obtained.

## 5. Why delivery failed

- **Background jobs / `/dev/null`:** BusyBox ash redirects background stdin
  to `/dev/null`, absent in the helper context; chroot without `/dev/null`
  reproduced failures for `&` and subshell background jobs. v1/v2/v3 relied
  on them.
- **Ports/firewall:** 08 field firewall (`fw-field-mode-v4`) permits inbound
  TCP 3804/3806 and UDP 3804 on eth0, and outbound TCP 80/81. TCP 3490 is
  explicitly DROP; 65200/8888 are not permitted on eth0 in field; 8888 is
  only in the debug/usbDLink0 allow-list and usbDLink0 was never tested.
  v4 (65200/3490), v5 (65200) and the v3 listeners could not be reached.
- **Windows profile:** Ethernet was in Public until 18:26:43 on 2026-12-27;
  Public blocks the reverse path (inbound allow rules ignored). This is a
  strong inference for v6, not a packet capture.
- **Other v8 uncertainty:** `/usr/bin/nc` and `/usr/bin/timeout` are symlinks
  in the 008 EVFS, so "missing binary" is not established; the helper's
  actual root namespace and whether the getdents path ran in v8 are
  unproven. v7 stayed "no conectado"; no incoming SYN was logged.
- **Trigger uncertainty:** auto-mount/readdir timing is intermittent; v8's
  trigger/helper state remains unknown. Do not treat "leyendo" or a reboot
  as success.

## 6. HFS+ artifacts, hashes and sharing

The answers list the artifact families; HF-01 in the archived first copy is
incomplete (starts mid-sentence and refers to "files and SHA-256 listed
above" that are not present). The follow-up supplies a complete 213-file
manifest and hashes; all files remain pending owner approval. Concrete
hashes from HF-14/HF-15:

- HFS+ builders/wrappers: `build_fallback.py` `057b52d9...1165e`;
  `wrap_fallback.py` `05be9ba6...6edf`; `write_usb_fallback.ps1`
  `bd0857fe...ef91e`.
- Workqueue builders: v3 `build_workqueue_sentinel_probe.py`
  `4d2c8864...d8fc4`; v5 `build_workqueue_timeout_probe.py`
  `c0de9dd8...535014`; v6 `f1372d0d...f9956`; v7 `98384ddd...17a5`;
  v8 `58904371...9d7f`; v9 `94b3f8a7...53f6`.
- Base images: raw `6c4d99dd...efb9`; USB MBR `6178b241...18b7`.
- Kernel files: `vmlinux.elf` `55a6c52a...9e08`; `hfsplus.ko`
  `f5eab534...ad71`; `main_kernel.config` `1d31e324...9de1`.
- Validators: `unicorn_workqueue_v9_fullpath.py` `55b71c3b...7d3f`;
  `unicorn_workqueue_v9_helper_unit.py` `11648ae2...b62d`;
  `test_v9_nodevnull.sh` `0355e239...eda2`; v8 writer launcher
  `6460e4d4...cda9`.
- Full v1-v9 raw/USB hash table is in HF-15 of the answers file.
- Availability: listed files exist on the 08 operator's side, but are **not
  yet transferred**. Private, owner-approved, sanitized bundle only; no
  public redistribution; no git commit/branch; underlying firmware is
  proprietary.

## 7. What is still missing for our 26 HFS+ exploit

This is the direct answer to "what is missing for our HFS+ exploit".

### 7.1 Hard blockers (in order)

1. **26 production kernel symbols and image.** We still have no
   130.026.001 `vmlinux`, `System.map`, kernel dump, production IKCONFIG or
   decoded ZV image. The 08 operator has none and cannot supply them.
   Without 26 kernel base/symbols and fixed gadget/helper addresses, the
   08 chain cannot be mapped to 26. The 26 production kernel is still
   ZV-compressed; our repo has no decoder. The public mahmoodali claim of a
   5,807,812-byte unpacked image with CRC32 `0xe78c2bb0` is not yet
   independently reproduced.
2. **A 26-specific HFS+ → ROP → workqueue chain.** The 08 **lab reference**
   matches 26 (`f5eab534...ad71`); the installed 08 module is
   `0d74d67f...`. `.text` is identical, which helps with the module
   side, but all kernel-core addresses are 130.008.003-specific. We must
   rebuild the stack layout/ROP/workqueue payload against the 26 kernel,
   verify no-KASLR/no-canary/no-LSM parity, and produce a new 26 image.
3. **An approved, sanitized 08 artifact bundle.** The follow-up supplies the
   complete 213-file manifest/hashes, but the scripts, builders,
   HFS+ images, 08 `vmlinux.elf`/`hfsplus.ko`/`main_kernel.config`, raw
   v1-v9 logs and master/ROP reports are only listed, not transferred.
   all files remain pending Tony's owner approval, and the corrected
   72-ID answer file (`8ca8d376...`) is not yet in hand. We need owner
   approval and a private
   sanitized bundle; verify every hash and rebuild the 08 images before
   treating them as a reference.
4. **A restorable bench and a recovery path.** The 08 car is a street car
   with no NAND/eMMC dump, no reflash/card-edge/UART recovery and no backup;
   the 08 operator has no bench/donor and will not run destructive 26
   payloads. The comment-22 testing unit is still unidentified/unconfirmed.
   No 26 HFS+ write test should happen without a restorable bench, a
   rehearsed restore and the 26 low-risk gates.
5. **A working delivery channel.** Root-helper execution is proven, but no
   HFS+ run ever yielded a shell, SSH, listener or persistent debug mode;
   v4-v8 delivery failed, v8 was negative and v9 was written to USB but has
   no validated field result. We need a
   delivery design that avoids the known failures: no background jobs
   needing `/dev/null`, no blocked 3490/65200/8888 ports on eth0, no Public
   network profile, explicit timeouts, never boot with the stick, and a
   non-rebooting test marker. R2-pure (root helper writes debug switch
   `04 86`, authorized_keys, starts sshd) was never attempted and remains a
   design/bench task.
6. **Trigger reliability and success instrumentation.** Auto-mount/readdir is
   intermittent (~20 insert/remove cycles across v1-v8); v8's trigger/helper
   state is unresolved. On 26 we need a controlled, non-looping trigger and
   clear success evidence without relying only on a reboot; no direct
   `uid=0` capture exists even on 08. Do not repeat the ~20 blind iterations
   or the v7 reboot/white-screen risks.
7. **26 production-config parity and an offline 26 test environment.**
   The 08 kernel was a 2016-02-10 build with no KASLR/canary/LSM and fixed
   addresses. The 26 production kernel build/config and these protections
   are unverified until ZV decoding; no 26 QEMU production-kernel
   environment exists on either side.

### 7.2 CarPlay prerequisites after root

Even once the HFS+ root chain works on 26, CarPlay is not yet achievable
with what 08 can provide:

- No HMI plugin `EntryCarPlayDW` or equivalent exists on 08; the whole HMI
  integration (iDrive menu, show/hide/focus/overlay, reverse-camera/PDC
  priority, stock-UI return) is still missing.
- No verified Apple MFi authentication chip probe on 08 or 26; `HasAppleAuth`
  and coding `API_APPLE_AUTH_CHIP_ON_OFF=aktiv` are not proof of a populated
  CarPlay-capable MFi chip.
- USB is host-only and no gadget/NCM path is demonstrated; no CarPlay
  display/audio/input/audio-in routing; no CarPlay bench, real iPhone/cable
  or Android/iPhone session on any EntryNav1 in this project.
- The 08 car has no CarPlay stack, no root shell and no CarPlay session;
  the 26 installer's phase-1 payload still lacks the HMI plugin. A real
  CarPlay installation and acceptance remain unproven.

### 7.3 What the 08 answers do not provide

Xander's 110.x measurements, CAFD parameter diff, coding/programming-session
`27` seed tests, online ISTA/AOS F028 results, KISU/SWUP disassembly,
usbDLink0/DSI/Speech 48925 tests, cemck's exploit package, card-edge UART/
RCM/W25Q32 data and a real CarPlay bench are **not answered** by the 08
operator; all are marked "not my unit / redirect". They remain open with
Xander or the comment-22 testing-unit owner.

## 8. Immediate follow-up

The Tony-only follow-up for owner approval, the complete manifest, actual
08 files and remaining HFS+ clarifications is
[REMAINING-ASKS-TONY-2026-12-29.md](REMAINING-ASKS-TONY-2026-12-29.md).

1. **Ask Tony/owner for approval for the sanitized bundle** (the complete
   213-file manifest/hashes are in the follow-up) and the corrected 72-ID
   answer file (`8ca8d376...`). Do not treat
   the listed files as received until hashes match and the format matches
   HF-14/HF-15.
2. **Confirm the issue #1 testing unit** (Q-027): separate/restorable, exact
   HW/SW, NAND/reflash route/rehearsal. Without it, no 26 HFS+ write test.
3. **Continue the 26 ZV decoder and symbol recovery**; the 08 `vmlinux` is
   reference-only and cannot substitute for the 26 kernel.
4. **Design a safe delivery and non-rebooting marker** (no background
   `/dev/null` jobs, no blocked ports, explicit timeouts, never boot with
   stick, remove on anomaly); include the root-helper R2 option only after
   root is confirmed on a bench.
5. **Keep CarPlay work separate:** HMI plugin, Apple MFi chip probe, USB/NCM
   verification, installer gate and real bench/iPhone acceptance are still
   required; do not confuse root-helper results with CarPlay.

## 9. Evidence

- [Archived answers and provenance](../references/other-owner-answers-2026-12-29/README.md)
- [Raw answers file](../references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md)
  (SHA-256 `f8eff76e...35ff7`)
- [Questions file](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md)
- [Tony follow-up answers analysis](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md)
- [Server handoff and PSdZData comparison tasks](../docs/00_SERVER-UEBERGABE-2026-12-29.md)
- [Issue #1 comments 24-26](ISSUE1-COMMENTS-24-26-2026-12-29.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)
