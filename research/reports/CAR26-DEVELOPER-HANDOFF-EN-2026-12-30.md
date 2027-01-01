> Repo copy of the English developer handoff (2026-12-30). The private package layout
> (`pkg/`, `EXTRAS/`) referenced below exists in the private handoff archive; the
> reports are also available in this repository. Sources: see
> `CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md`.

# EntryNav1 130.026.001 - Developer Handoff

**EVFS bootstrap, finalize, coding restore and CarPlay testing on another vehicle**

Last updated: 2026-12-30 (CET)

> **Update 2026-12-30 afternoon:** The test clip was retested with the display on.
> OMX/GStreamer decodes it (304/608 frames), but it is not visible; with HMI
> stopped the panel is black with backlight on, X root is black. The decoder
> works; the visible EGL/X11/ILM path is the open blocker. See
> `CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md` and
> `CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md`. No CarPlay installation,
> no flash; the car was left stable.
> **Correction (night):** The decoder supports only Baseline and
> Main/CAVLC; High Profile 3.1 (CABAC/8x8) stays black. The display/layer
> path is not the cause. See the night update below.
>
> **Update 2026-12-30 evening:** The 130.026.001 build was tested from `/tmp`.
> Two OMX ABI fixes (96-byte `OMX_PARAM_PORTDEFINITIONTYPE`, input buffer clamp
> 10) make the video backend report `ready (800x480)`. USB/NCM, pairing,
> iAP2/MFi and `CarPlayStartSession` work. The 26er IPv6 firewall blocks
> inbound AirPlay on port 7000; with a temporary `usb0` rule the TCP
> connection is established, but the encrypted AirPlay/HAP handshake with an
> iPhone 15 Pro on iOS 27.2.1 does not complete. No install, no flash; the car
> was left stable. See `CAR26-CARPLAY-130-PATCH-2026-12-30.md` and
> `CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md`.

> **Update 2026-12-30 (night):** The AirPlay/HAP handshake, RTSP `/info`,
> `SETUP`, `RECORD`, display stream (type 110), screen-data TCP and the
> 130 HMI plugin work. The remaining blocker is H.264: CarPlay sends High
> Profile 3.1 (CABAC, 8x8). The 26er TVMR path decodes only Baseline and
> Main/CAVLC and returns black frames (Y=0, UV=127) for the CarPlay
> stream. After cleanup: HMI/ceconn active, daemon off, HMI plugin
> disabled, no usb0 firewall rules, 8 stock ILM layers. No flash, no
> installation. See
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).

Reference vehicle: BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, CAFD 00000DED_003_015_041, 23 SVK entries.
Initial state of the 26 car: stock EVFS, HUTR/TRACE 01, no root SSH.

> **PRIVATE / CONFIDENTIAL**
> This handoff package contains the private L3 key
> (`pkg/l3keys/l3_00001ABA.py`), the coding keys
> (`pkg/installer/coding_keys.json`) and the verified root credential in
> `pkg/installer/core.py`. It is stored with mode 600. Do not upload it,
> do not put it in a public repository, and do not share it unprotected.
> Mask the VIN in logs and screenshots.
>
> Source references and citations are kept separately in
> [SOURCES.md](CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md).

---

## 0. What is actually proven on the 26 car - and what is not

This document describes the path that was **actually executed and verified
on the 26 car**. It is not a general green light for other firmware states.

| Item | Status on the 26 car |
|---|---|
| EVFS bootstrap flash | Successful: F15A accepted, 7,403 blocks, 1,546.8 s, CheckMemory `71 01 02 02 01`, reset |
| Finalize | Successful: switch `04 86`, stock `debug_mode_manager-3.9.0` (`85d94a...`), reboot, root SSH OpenSSH 5.2, state `final` |
| Display/backlight | Back on after cleanup; confirmed by the user (02:20:34) |
| Original coding | NCD/CPS restored from backup; `/coding` reconstructed from NCD groups; CAFD `00000DED_003_015_041` and NCD signature valid again; HUTR 00 |
| iDrive menu | Complete: Multimedia, Radio, Telephone, Navigation, Contacts, ConnectedDrive, Vehicle information, Settings |
| CarPlay | **Not installed** (no service, no `/var/local/data/EntryCarPlay`); no persistent change from the tests |
| Apple auth chip / ACP | Verified: chip on `/dev/i2c-0` 0x10, version 0x03 (2.0B), protocol 2.0, certificate 908 bytes; NEON-free payload passes ACP |
| Test clip visibility | **Open, not disproven.** Every test clip run took place while the display/backlight was off (01:38-02:15); the display only returned at 02:20, and no clip was tested afterwards |
| CarPlay video / HMI integration | **Not reached.** There is no verified EntryNav1 HMI/layer plugin; upstream `EntryCarPlayDW` is EntryNav2 |
| F101 after restore | 23 entries including CAFD; `SWFL_00002465` still has the placeholder `TYPE_46_46464646_070_070_070`; open item, no reflash for it |

Details are in the reports listed in [SOURCES.md](CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md), especially
`EXTRAS/CAR26-FLASH-RUN-2026-12-30.md` and
`EXTRAS/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md`.

**In short:** flash + finalize + coding restore is reproducible and brought
the car into a stable root/SSH state with the full menu. CarPlay is not
finished yet; QEMU cannot replace the real display test.

---

## 1. Compatibility - what the target car must have

Only proceed if **all** of these points are true:

- HU_ENTRYNAV (Magneti Marelli / EntryNav1), not EntryNav2/EntryEvo.
- Software version **130.026.001** (F101 contains `FLSL_0000246E_130_026_001`).
- BTLD **00001ABA** (`BTLD_00001ABA_130_026_001`).
- EVFS SWFL exactly `SWFL_00002465_130_026_001`.
- CAFD `CAFD_00000DED_003_015_041`.
- Stock state: F101 must contain `SWFL_00002465_130_026_001` and the CAFD;
  no `TYPE_46` placeholder, no missing CAFD.
- The NCD signature must be valid. If it is invalid, repair it with E-Sys
  first - **do not** flash and do not work with defaults.
- F15A: the tool reads the car's 13-byte fingerprint from the F101 header
  automatically. The 26 car had
  `20 01 08 8a 04 d2 01 00 00 10 00 00 00`. Another car can have the same
  software level but a different SVK/F15A composition (reference car:
  24 SVK entries, 26 car: 23). Therefore **do not** blindly set the 26-car
  F15A value.
- Not a 130.008.003 car, not the already converted reference unit, not an
  EntryNav2. Do not use 08 images, 08 installers or 08 addresses on the 26
  car, or vice versa.
- The car must belong to the developer or be explicitly authorized. Only
  work on a parked car, never while driving.

The new preflight backup command checks BTLD, F15A, CAFD and SWFL 2465
automatically and refuses a backup on a modified F101 (unless
`--allow-modified-f101` is given, which is for diagnostics **only**). The
flash command aborts before erasing if F15A is not confirmed with
`6E F1 5A`. Do not bypass this abort.

**Vehicle-specific coding:** NCD/CPS and `/coding` are per vehicle. Never
write the 26 car's coding backup to another car. Every developer must make
their own backup on their own car before flashing.

---

## 2. What the other developer needs

### Hardware

- Target car with the matching firmware state (section 1), parked.
- ENET/OBD2 Ethernet cable (BMW ENET) at the OBD2 port.
- Laptop with an Ethernet adapter; static link-local IP in the ENET
  segment. 26-car example: laptop `203.0.113.109`, gateway
  `203.0.113.108`. The HU IP is dynamic (26 car: `203.0.113.172`,
  different after every reboot); the scripts read it via UDS `22 17 2A`.
- 12 V charger/power supply. The flasher refuses below 13.0 V. On the 26
  car: 14.96-14.98 V (engine running), flash took 1,546.8 s (about 26 min
  including start/finish). Do not let the laptop sleep during the flash, do
  not disconnect cables, do not interrupt.
- Optional but recommended: a second EntryNav1 with display as a bench, so
  the first run is not done on a daily driver.
- For a later real CarPlay test: iPhone with Lightning/compatible cable,
  unlocked, "Trust" accepted, USB port in the armrest.
- For the test clip: **no iPhone** required.

### Software / computer

- macOS or Linux with Python 3.10+ (tested with Python 3.13). The named
  scripts use the Python standard library only; no pip packages are
  required. `bash` for the shell commands.
- No QEMU, Windows VM or E-Sys is required for the flash (the flash is a
  reimplemented HSFZ/UDS sequence). E-Sys is only needed if an F15A
  fingerprint or an SVK repair must be handled separately.
- Root credential: the package contains the verified 130.026.001 root
  credential in `pkg/installer/core.py`. If the other car has a different
  password, set it via `--password` or `ENTRYNAV_ROOT_PASSWORD`. If root
  login fails: **do not flash again**.
- The coding keys (`pkg/installer/coding_keys.json`) and the L3 key
  (`pkg/l3keys/l3_00001ABA.py`) are included in the private package. Do not
  publish them separately.

### Files

The developer needs these files from this package:

- `pkg/firmware/swfl_00002465_patched.bin` - patched EVFS SWFL, SHA-256
  `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`
- `pkg/firmware/stock/swfl_00002465.bin.130_026_001` - stock recovery
  image, SHA-256
  `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`
- `pkg/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0` -
  stock binary for finalize, SHA-256
  `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- `pkg/l3keys/l3_00001ABA.py` - private L3 key for the flash
- `pkg/installer/coding_keys.json` - private L3/NCD coding keys for restore
- `pkg/scripts/entrynav1_flash_evfs_patch.py` - EVFS flash
- `pkg/scripts/entrynav1_finalize_ssh.py` - finalize (switch + stock binary)
- `pkg/scripts/entrynav1_debug_ssh.py` - status and `--cleanup-modes`
- `pkg/scripts/entrynav1_coding_backup_restore.py` - **new:** preflight
  backup and coding restore (NCD/CPS + `/coding`)
- `pkg/scripts/entrynav1_carplay_probe.py` - CarPlay gates without installation
- `pkg/installer/payload/en1_carplay` (SHA-256
  `1a48c6c0df9a7a993648ae59ec374eaf3bab5de21330095e3a717eef833da953`,
  manifest 0.1.1) and
  `pkg/references/upstream-entry-carplay/assets/prova-schermo.h264`
- `pkg/scripts/entrynav1_carplay_install.py` - exists, **do not install
  yet**; see section 5.3

**Do not use:**
`pkg/firmware/rejected/swfl_00002465_patched.bd7346cf.corrupt.bin`.
The old rebuild `bd7346cf...` had a corrupt LZMA stream and was never
flashed. The flasher rejects it.

All file hashes: `pkg/SHA256SUMS-VERIFIED.txt`.

### Network

- Laptop Ethernet on link-local, example:
  - macOS: `sudo ifconfig <eth> 203.0.113.109 netmask 255.255.0.0`
  - Linux: `sudo ip addr add 203.0.113.109/16 dev <eth>`
  - Adjust interface name and last octets; the gateway remains
    `203.0.113.108` (if the car reports a different gateway, use that).
- No DHCP, no Internet required. The gateway is reachable over HSFZ TCP
  6801; the HU IP is read via UDS.
- Run the commands in this document with `set -o pipefail`, so `tee` does
  not hide the exit code.

---

## 3. Verify the package and set up the environment

From the extracted handoff directory:

```bash
cd 26-CAR-DEVELOPER-HANDOFF-2026-12-30
shasum -a 256 -c MANIFEST.sha256
export PKG="$PWD/pkg"
export GW=203.0.113.108
export LOCAL=203.0.113.109
python3 --version
```

Before each run: no `entry-carplay.service` active, no old `/tmp` test
state required. The preflight backup command is read-only with respect to
coding (it only changes diagnostic sessions and authenticates on the HU; no
coding is written).

---

## 4. Step-by-step procedure

### Step 1 - Read-only identity check

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --gateway "$GW" --local-ip "$LOCAL" --key-dir "$PKG/l3keys" \
  --identify-only 2>&1 | tee 01-identify.log
```

Expected:

- `L3 key selftest: OK (... 1024-bit)`
- F15A fingerprint from F101 (26 car: `20 01 08 8a 04 d2 01 00 00 10 00 00 00`)
- BTLD `BTLD_00001ABA_130_026_001`
- `SWFL_00002465_130_026_001`, `SWFL_00002466_130_026_001`
- CAFD `CAFD_00000DED_003_015_041`
- F15A must answer `6E F1 5A`; otherwise the flasher aborts before erasing.

If BTLD, SWFL 2465 or CAFD are missing: **STOP**. Do not flash a modified
or wrong F101.

### Step 2 - Preflight backup of the car's own coding (before the flash!)

```bash
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  backup --backup-dir "$PWD/backups" 2>&1 | tee 02-backup.log
```

Expected:

- SVK list, F15A, VIN
- `NCD signature valid: True; HUTR: 0x00` (on the 26 car)
- `BACKUP OK: .../backups/<VIN>-<YYYYMMDD-HHMMSS>`
- `NCD/CPS JSON: entrynav_original_*.json`
- `/coding files: HMI, ExBox, Audio_System, Telefon_Telematik_Online, System_Adjustment, APIX_CID`

The backup is created with mode 600/700 and contains:

```text
backups/<VIN>-<timestamp>/
  entrynav_original_*.json     NCD groups 3000..3007, CPS 37FE, VIN, signature
  coding/                      HMI, ExBox, Audio_System, Telefon_Telematik_Online,
                               System_Adjustment, APIX_CID (from the NCD groups)
  F101.raw / F101.hex / F101-svk.txt
  metadata.json, SHA256SUMS.txt
```

Verify the backup and remember it for restore:

```bash
BK=$(ls -dt "$PWD"/backups/*/ | head -1)
export BK
(cd "$BK" && shasum -a 256 -c SHA256SUMS.txt)
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK" --dry-run
```

Expected: `VIN in backup` = `dry-run target VIN`, `DRY RUN OK`. Back up the
backup externally (e.g. encrypted drive); it is vehicle-specific.
**Do not flash without a valid backup.**

### Step 3 - Validate firmware offline

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --image "$PKG/firmware/swfl_00002465_patched.bin" \
  --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 \
  --key-dir "$PKG/l3keys" --dry-run 2>&1 | tee 03-dryrun.log
```

Expected: `image: ... (30223722 bytes)`, SHA-256 `2e575f98...`,
`DRY RUN OK: image and key are valid; no network traffic sent`.

### Step 4 - Flash the EVFS bootstrap (destructive, about 26 minutes)

Only with charger/power supply, parked car, stable laptop. `set -o pipefail`
active. Do not interrupt anything during the flash.

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --image "$PKG/firmware/swfl_00002465_patched.bin" \
  --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 \
  --key-dir "$PKG/l3keys" --yes-really-flash 2>&1 | tee 04-flash.log
```

Expected (26 car):

- Voltage measurement >= 13.0 V, gate OK
- F15A auto from F101; answer `6E F1 5A`
- `SWFL loaded: len=30223722 stream=30223318 desc=396`
- 7,403 blocks, `transferred 7403 blocks in 1546.8s`
- SWE descriptor: 1 block
- CheckMemory: `71 01 02 02 01`
- Reset `11 01`, followed by automatic post-flash cleanup
- End `FLASH DONE - wait for reboot`

If the flasher aborts before the erase (e.g. F15A, voltage, signature):
nothing was written; investigate the cause and do not retry by force.
For an abort in the middle of the flash: keep the charger connected and use
the recovery path (section 7).

### Step 5 - Finalize: switch 04 86 + stock binary + reboot

```bash
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" \
  --yes-really-finalize --reboot --evidence "$PWD/finalize.json" \
  2>&1 | tee 05-finalize.log
```

Expected:

- Wait for SSH window (26 car: 61 s after flash, 78 s after reboot)
- `writing debug switch 04 86`, `switch: 0486`
- Stock binary restored, `cmp_rc=0`
- `binary: 85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- `state: "final"`, `status: "debug"`
- Reboot and re-check

Without an SSH window after 5 minutes: **do not** flash the patch again.
Use the recovery path (section 7) or the stock image.

### Step 6 - Check display/backlight and clear residual modes if needed

The flasher now runs the post-flash cleanup (`flash mode off`, `28 00`,
`85 01`, default session) automatically. Check anyway:

- Display/backlight on?
- iDrive UI visible? (The menu may be reduced before the coding restore -
  that is the coding issue, not the backlight.)

If the display stays dark:

```bash
python3 "$PKG/scripts/entrynav1_debug_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" --cleanup-modes 2>&1 | tee 06-cleanup.log
```

On the 26 car exactly this brought the display back immediately (user
confirmation 02:20:34). Do not continue experimenting with HMI/PWM after
that. Proceed with the coding restore only once the display is on.

### Step 7 - Restore the car's own original coding (mandatory!)

The EVFS flash overwrites `/coding` and the SVK. Without this step, CAFD/NCD
remain damaged and the menu is reduced.

```bash
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  restore --backup "$BK" 2>&1 | tee 07-restore-coding.log
```

The command does:

1. Validate the backup locally (format, NCD signature, VIN against the
   target car; abort on VIN mismatch unless `--allow-vin-mismatch` is set
   deliberately).
2. Write NCD groups 3000..3007 + CPS 37FE, read back, check signature,
   commit CPS, reset the HU.
3. Wait for SSH; save the current `/coding` under
   `/var/backup-coding-<timestamp>-pre-restore/`.
4. Upload the six `/coding` files from the NCD groups, `chown
   coding:coding`, `chmod 0644`, `sync`, reboot.
5. After reboot verify: CAFD present, NCD signature valid, HUTR 00, NCD/CPS
   identical to the backup, `/coding` byte-identical, HMI active.

Expected at the end:

```text
RESTORE OK: CAFD, NCD/CPS and /coding verified; HMI active
```

and then **visual inspection** of the display: full iDrive menu with
Telephone, Navigation, Contacts, ConnectedDrive, Vehicle information,
Settings.

Notes:

- On the 26 car NCD/CPS were written first (the immediate verification
  phase timed out because of the reset; the write itself was OK), then
  `/coding` was written and the HU rebooted again. The wrapper handles this
  reset/timeout case; it verifies after waiting for SSH.
- The wrapper was tested on the 26 car in the backup path and in the
  restore **dry-run**; the full wrapper restore was not executed there a
  second time separately. The individual steps used inside it
  (`coding.restore_backup`, `/coding` upload, reboot, readback) were
  executed successfully on the 26 car manually.
- If the wrapper does not reach `RESTORE OK`: read the log, do not flash.
  Check: F101 contains CAFD; NCD signature valid; `/coding` sizes and
  hashes; HMI active. Details in section 7.
- **Do not use `SetMMFactoryCoding`** as a replacement: it only copies
  generic default/MMFactory sets and does not restore the vehicle-specific
  coding.

### Step 8 - Verify the stable final state

```bash
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" \
  --check-only 2>&1 | tee 08-final-check.log
```

Expected: `state: "final"`, `switch_hex: "0486"`, `binary_sha256:
85d94a...`, `status: "debug"`, HMI active. In addition:

- Visual check: full menu (see step 7).
- `entry-carplay.service` is **not** present (`unknown`); no
  `/var/local/data/EntryCarPlay`.
- F101: CAFD present; `SWFL_00002465` is the known placeholder
  `TYPE_46_46464646_070_070_070` (open item, see section 9).
- NCD signature valid; HUTR 00.
- No further flash required.

---

## 5. CarPlay test path (without installation)

**Prerequisite:** display/backlight is on, the full menu is back, no
`entry-carplay.service` active. QEMU cannot replace this test (section 6).

The probe uploads only `en1_carplay` and the test clip to
`/tmp/entry-carplay`; it does not install a service and does not write to
`/var`. A reboot removes the test state.

### 5.1 Without iPhone: chip, ACP and test clip

```bash
python3 "$PKG/scripts/entrynav1_carplay_probe.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --gates i2c,acp,display --evidence "$PWD/probe-display.json" \
  2>&1 | tee 09-probe-display.log
```

Expected (26 car):

- `i2c`: Apple chip on `/dev/i2c-0` 0x10 responds (version e.g. `03`);
  `/dev/i2c-0` 0x11 and other buses do not respond.
- `acp`: `version 0x03 (2.0B), protocol 2.0`, `certificate 908 bytes`,
  exit 0.
- `display`: 10-second test clip, ***visual confirmation required***.
  The script asks `Did the test clip appear on the head-unit screen? [y/N]`.

The probe now also evaluates GStreamer stderr for the display gate:
`Output caps are unfixed`, `pipeline doesn't want to preroll` or
`does not take pictures any more` make the gate fail, even if `en1_carplay`
returns exit 0. That was the case in the first run on the 26 car and has
been fixed.

**Important:** the test clip was never seen on the 26 car with the display
on because all runs happened during the dark phase. Whether it is visible
is open. A visible clip is the display gate; only then proceed to the
iPhone test. If no clip appears: inspect GStreamer stderr, X window list
and sink; stop the HMI in a controlled way and test other sinks. Do not
rush to blame an HMI plugin without evidence.

### 5.2 With iPhone: scan + video

Plug the iPhone with a Lightning/compatible cable into the armrest, unlock
it, and accept "Trust"/CarPlay. Then:

```bash
python3 "$PKG/scripts/entrynav1_carplay_probe.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --gates scan,i2c,acp,display,video --evidence "$PWD/probe-video.json" \
  2>&1 | tee 10-probe-video.log
```

- `scan`: iPhone/USB configurations; without an iPhone this gate fails
  (hence `i2c,acp,display` above).
- `acp`: chip certificate; `scan` and `acp` are possible without/with an
  iPhone.
- `display`: test clip (no iPhone required).
- `video`: real CarPlay projection from the iPhone. Only start if the test
  clip was visible and the display is stable.

The payload has **no** iDrive menu plugin. It is started via the probe
command; a permanent automatic installation is not configured.

### 5.3 No service installation for now

Use `entrynav1_carplay_install.py --install` only when:

1. the test clip is visible with the display on,
2. the iPhone video test (at least visibility) passes,
3. the HMI/layer and daily-use integration for EntryNav1 is resolved.

Upstream `EntryCarPlayDW` is an **EntryNav2** HMI plugin. The EntryNav1
plugin reviewed in this project from `entrynav-ccap` has an incompatible
ABI and must not be loaded. Copying `EntryCarPlayDW` is not an EntryNav1
fix.

---

## 6. QEMU: what works and what does not

| Environment | What was tested | Can it test CarPlay/display? |
|---|---|---|
| Windows 11 QEMU VM on the server | Installer CMD, demo/non-demo server, FLIC preparation | **No.** No EntryNav1, no Apple chip, no iDrive display, no USB/iAP2 chain |
| `qemu-arm-static` | Payload starts, reports `800x480 at 30 fps`; fails at missing `/dev/i2c-0` | **No.** No iPhone, no `/dev/nvhost-ctrl`, no X11/EGL/OMX |
| `research/carplay-display-2026-12-25/qemu` | LayerManager/Xvfb research | **No.** No CarPlay picture test |
| Mathis MINI QEMU harness | USB/NCM tests; endpoint `iAP2 identification and MFi absent` | **No.** No video |

There is no existing QEMU environment in which CarPlay runs or the test
clip visibility can be checked. The test clip needs the real EntryNav1
with display and root SSH; real CarPlay projection additionally needs an
iPhone. A Tegra/OMX/display emulator would be a separate large project.

### Later review (2026-12-30): ccap simulator and 010_006_019 bundle

- `entrynav-ccap` (in Downloads) is a **protocol simulator/offline stack**,
  not a QEMU image. It passed 150 unit tests and the protocol-only E2E
  (wire vectors, HID/pixel diff, audio/call/mic, HUD, RVC, RHMI menu)
  against its synthetic iPhone simulator. The full OEM HMI/video mode
  requires the separate `entrynav-vdev` repository, which is not present.
  It does not prove real iPhone, real HU display or our payload's test clip.
- `entrynav-carplay-010_006_019-armv7.tar` is a **native installation
  bundle for F18 010_006_019**, not an emulator. Its HMI plugin is the known
  010_006_019 plugin from `entrynav-ccap`, whose hard-coded ABI is
  incompatible with 130.026.001 HMI (304-byte object vs. constructor write
  at +324; `handleEventWithMap` slot 24 vs. 25). **Do not load it on the 26
  car.** The bundle is a possible reference for a later port or a
  010_006_019 bench, not a drop-in.

See `EXTRAS/CAR26-CCAP-EMULATOR-AND-010-BUNDLE-2026-12-30.md`.

---

## 7. Stop conditions and recovery

### F15A / SVK / firmware

- **Wrong firmware / BTLD / EVFS version:** STOP, do not flash. The image is
  only for SWFL 00002465 130.026.001.
- **F15A does not answer `6E F1 5A`:** the flasher aborts before the erase.
  The car has a different SVK/fingerprint. Determine F15A via an E-Sys
  trace and set it explicitly; do not guess and do not repeat with
  `--f15a` blindly. A different F15A can be legitimate (e.g. 24 instead of
  23 SVK entries).
- **Voltage gate below 13.0 V:** charge; do not bypass with
  `--skip-voltage-check` (bench supply only).
- **Flasher aborts before the erase:** nothing written; clarify cause.

### Abort during the flash / no SSH

- Keep the charger connected; do not panic-flash repeatedly.
- If the HU still answers F101/BTLD: flash the **stock SWFL** `6ed24c...`
  (not the patch) with the normal recovery flash or E-Sys. The stock
  recovery path is prepared but was not executed on the 26 car; check
  `--help` and the runbook first. If the HU does not boot far enough to
  answer F101/BTLD: `--assume-btld 00001ABA` with an **explicit**
  `--f15a "<13 bytes>"` and the stock image. Only with a saved F15A; never
  guess.
- No SSH window after the flash: wait up to 5 minutes. Boot loop or no SSH
  despite a passed F15A: stock recovery, do not flash the patch again.
- SSH window but root login fails: check the root credential
  (`ENTRYNAV_ROOT_PASSWORD`/`--password`); **do not** flash again.
- After finalize: check `state: final`, `switch: 0486`, stock binary hash
  and `status: debug`. On deviation: do not reboot blindly; upload/check the
  files again or use stock recovery.

### Display dark

- First `entrynav1_debug_ssh.py --cleanup-modes` (section 4, step 6).
- On the 26 car the cause was a residual flash/CommunicationControl state
  (`28 01 01`, flash mode), not CarPlay and not the backlight PWM.
- Do not continue with HMI-stop/PWM experiments while the display is off.
  Do not reflash because of a dark display.
- The flasher now performs the cleanup automatically.

### Reduced menu / missing CAFD / invalid NCD

- Cause: the EVFS flash overwrote `/coding` and SVK.
- The coding restore from the car's own preflight backup is the way
  (section 4, step 7). NCD/CPS alone restores CAFD and signature; the
  `/coding` files must additionally be written from NCD groups 3000..3005.
  Only both together restored the full menu on the 26 car.
- No `SetMMFactoryCoding` as a replacement.
- The F101 placeholder for `SWFL_00002465` remains even after a successful
  coding restore; CAFD/menu are then correct. Repair only via
  E-Sys/SVKManager, no reflash for it.

### Test clip not visible / CarPlay problems

- Display/backlight on? Run `--gates i2c,acp,display` with visual
  confirmation.
- Check GStreamer stderr (caps, preroll, `no picture`), X window list during
  playback, and stop the HMI in a controlled way if needed.
- ACP without NEON is verified; the old payload crashed with
  `Illegal instruction` (`vmov.i32 q8`). The NEON-free payload is in the
  package.
- `scan` without an iPhone fails as expected with `no Apple device`.
- Apple chip: `/dev/i2c-0` 0x10. If busy, check `ceconn`; do not guess other
  addresses at random.
- Do not install the service while the display gate is open.

---

## 8. What the 26-car test showed - and what it did not

**Confirmed:**

- Raw HSFZ/UDS EVFS flash with `2e575f98...` works on the 26 car.
- F15A auto from F101 works; 7,403 blocks; CheckMemory `71 01 02 02 01`;
  reset.
- Finalize to switch `04 86` + stock binary + root SSH works.
- Residual flash/CommControl state can switch off the backlight; cleanup
  brings it back.
- The EVFS flash destroys `/coding` + SVK; NCD/CPS restore + `/coding` from
  NCD groups restores CAFD, NCD signature and the full menu.
- ACP works with the NEON-free payload; the Apple chip responds.
- QEMU is no substitute for display/CarPlay testing.

**Not confirmed / open:**

- Test clip visibility with the display on (all tests were in the dark
  phase; the one documented 01:38 run failed due to old GStreamer caps, and
  payload exit code 0 was not proof of visibility).
- HMI/layer integration for CarPlay on EntryNav1.
- iPhone video, audio, microphone, touch, knob in CarPlay operation.
- Permanent service installation.
- F101 entry `SWFL_00002465` (placeholder `TYPE_46`).
- Reproducibility on a second vehicle (this handoff is the template; the
  second run is the actual test).

**Not part of this handoff:** the 26 car's coding backup. It is
vehicle-specific and must not be written to other cars. Each developer
creates their own backup with step 2.

---

## 9. Open points and next steps

1. **Re-run the test clip with the display on** (section 5.1). This is the
   smallest open gate and needs no iPhone.
2. Then the iPhone test `scan`/`acp`/`video` with the NEON-free payload.
3. Resolve HMI/layer integration for EntryNav1; `EntryCarPlayDW` is EntryNav2,
   the `entrynav-ccap` plugin is unverified/ABI-incompatible.
4. F101 SVK repair for `SWFL_00002465` separately via E-Sys/SVKManager.
5. Only then service installer/daily use; the installer has a rollback path
   (`entrynav1_carplay_install.py --rollback`), not needed in this run.

---

## 10. Quick command reference

```bash
set -o pipefail
cd 26-CAR-DEVELOPER-HANDOFF-2026-12-30
shasum -a 256 -c MANIFEST.sha256
export PKG="$PWD/pkg"
export GW=203.0.113.108       # your gateway
export LOCAL=203.0.113.109     # your laptop ENET IP

# 1 read-only identity
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --gateway "$GW" --local-ip "$LOCAL" --key-dir "$PKG/l3keys" --identify-only

# 2 own coding backup + validation
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" backup --backup-dir "$PWD/backups"
BK=$(ls -dt "$PWD"/backups/*/ | head -1)
(cd "$BK" && shasum -a 256 -c SHA256SUMS.txt)
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK" --dry-run

# 3 offline validation
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --image "$PKG/firmware/swfl_00002465_patched.bin" --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 --key-dir "$PKG/l3keys" --dry-run

# 4 flash (destructive, ~26 min, charger!)
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --gateway "$GW" --local-ip "$LOCAL" --image "$PKG/firmware/swfl_00002465_patched.bin" --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 --key-dir "$PKG/l3keys" --yes-really-flash

# 5 finalize
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" --yes-really-finalize --reboot --evidence "$PWD/finalize.json"

# 6 only if display stays dark
python3 "$PKG/scripts/entrynav1_debug_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --cleanup-modes

# 7 restore own coding
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK"

# 8 final check + visual full menu
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" --check-only

# 9 CarPlay no-iPhone display/ACP probe (display/backlight ON!)
python3 "$PKG/scripts/entrynav1_carplay_probe.py" --gateway "$GW" --local-ip "$LOCAL" --gates i2c,acp,display --evidence "$PWD/probe-display.json"

# 10 only after visible clip and with iPhone
# python3 "$PKG/scripts/entrynav1_carplay_probe.py" --gateway "$GW" --local-ip "$LOCAL" --gates scan,i2c,acp,display,video --evidence "$PWD/probe-video.json"
```

---

## 11. Sources

All references, evidence links, file hashes, commits and upstream/tool sources
are listed separately in [SOURCES.md](CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md). They are deliberately not
mixed into this procedure.

This document is a guide, not a guarantee. The second run on another vehicle
is a separate risk and must be done with its own backup, charger and
recovery readiness.
