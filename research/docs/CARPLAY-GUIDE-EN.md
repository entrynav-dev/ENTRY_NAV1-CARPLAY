# F31 CarPlay Guide - EntryNav 1 with HUTR=0

Status: 2026-12-26 (installer 0.7.0, experimental HUTR=0 / FLIC route)
Vehicle target: BMW F31 LCI 316d (2018), EntryNav 1 (`HU_ENTRYNAV`, ROUTE maps, software 130.026.001)

> Update 27.12.2026 (installer 0.9.0): the installer can now prepare a local
> E-Sys NCD (HUTR 00 -> 01) after E-Sys Read coding data; E-Sys still signs
> and writes it. The E-Sys-free automation is not implemented; options and
> the bench test plan are in
> [ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md).
> Correction to the session text below: normal NCD coding is gated by
> SecurityAccess level 0x01 and expected session 0x41; session 0x60 and level
> 0x15 apply to F028 and `2E 40 21`, not to normal NCD coding. See
> [NEW-FINDINGS-2026-12-27.md](NEW-FINDINGS-2026-12-27.md).

This guide is for a head unit that boots with HUTR=0 symptoms: a supported USB Ethernet adapter is not recognized even after the radio has booted with the adapter connected, so DLT 3490 and SSH 22 stay closed. Installer 0.7.0 adds an experimental HUTR=0 / FLIC fallback that prepares one media file and uses the media path to install the installer's SSH public key. This guide explains that route, what is verified, and what is still hardware-only.

## Result first

There is now an experimental installer route for a HUTR=0 EntryNav 1. It is implemented and covered by qemu bench tests, mocked root-stage tests and installer unit tests. It has not run on a real head unit and is not a verified end-to-end CarPlay result yet.

- The normal installer path still needs hybrid field mode (HUTR=1) and DLT 3490. Without that mode the installer has no DLT access.
- Installer 0.7.0 adds the HUTR=0 / FLIC fallback: the installer prepares one `p.mp4` with its own SSH public key, the owner plays it in the car's media browser, the FLIC root stage installs that key and starts `sshd`, and the owner swaps the stick for a DUB-E100/AX88772B adapter and runs the normal SSH install, backup, test and rollback flow.
- The fallback uses no BMW coding, no OBD2 reset and no DLT. The installer still cannot change HUTR. Coding is an alternative, not a prerequisite for the fallback.
- The exact HUTR byte in this car is still unread. The route is for a unit that boots with HUTR=0 symptoms; a hardware or adapter-variant problem has not been formally excluded. The definitive check remains the coding read in section 2.
- Even after access is obtained, CarPlay display, audio and touch on a real EntryNav 1 have not been tested. The HMI plugin is not part of the installer yet.

Route A (BMW coding specialist sets HUTR=1) remains the supported, non-experimental normal path. Route B (section 4) is the experimental installer fallback for a unit with HUTR=0 symptoms.

## Case record (2026-12-26)

- The owner used a supported USB Ethernet adapter (DUB-E100 / AX88772B class) on the F31.
- The adapter was connected to the laptop and the car, and the radio was booted through more than one ignition cycle with the adapter attached.
- Result: the adapter was not recognized and no link was established. DLT 3490 and SSH 22 could therefore not be used.
- The concrete HUTR value in this car has not been read. The result is consistent with HUTR=0, but a hardware or adapter-variant problem has not been formally excluded. The definitive check is the coding read in section 2; the experimental FLIC fallback in section 4 is the route for a unit with these symptoms.

## 1. What the normal installer needs

The normal installer path is the HUTR=1 path. It needs all of the following:

- A D-Link DUB-E100 (`2001:3c05`) or ASIX AX88772B (`0b95:772b`) USB Ethernet adapter in the head unit's USB data port (the center-console/armrest port).
- A head unit that boots in hybrid field mode.
- DLT 3490 open on `192.0.2.2` after that boot.
- An Ethernet link from the car-side adapter to the laptop.

How hybrid mode works:

- `debug_mode_manager` reads HUTR from coding group 4, `/coding/System_Adjustment`, offset `0x0B`. In CAFD 00000DED this byte is the function `TRACE` (group 3004 `SYSTEM_EINSTELLUNGEN`) with values `00=nicht_aktiv`, `01=ext_tracing`, `02=int_tracing`.
- `0x01` (ext_tracing) means hybrid field mode. In that mode the head unit loads the ASIX/Edimax USB Ethernet modules and starts `firewall-field-hyb.service`, which opens DLT 3490/3804/3806 on the USB network interface. SSH stays closed.
- `0x00` (nicht_aktiv) is the plain field profile. `0x02` (int_tracing) is treated as field by `debug_mode_manager` 3.9.0, not as debug or hybrid. There is no CAFD debug/SSH flag; debug mode is selected by the firewall switch or `debug_mode_manager start`.
- The static analysis says the USB Ethernet modules are loaded by the hybrid field mode, so a HUTR=0 unit is expected not to recognize the USB Ethernet adapter.
- The OBD2 ECU reset (`11 01`) only reboots the radio. It does not read or change HUTR.

The installer can also use debug SSH on port 22 if that port is already open and a valid root password or key is available. The root password for 130.026.001 is not known, and no public method to unlock HUTR was found. The experimental FLIC fallback in section 4 does not need HUTR=1, DLT 3490 or a root password.

The normal install flow for HUTR=1 is in [QUICKSTART-EN.md](QUICKSTART-EN.md). The rest of this guide is about the case where HUTR is not 1.

## 2. Before changing anything: establish the baseline

Do these checks first. They separate an adapter or port problem from a coding problem.

1. Connect the USB Ethernet adapter to a PC and confirm its USB ID. It must be `2001:3c05` (DUB-E100) or `0b95:772b` (AX88772B). Confirm that its Ethernet side links to the PC and can pass traffic.
2. Confirm that the adapter is in the F31's USB data port, not a charge-only port or the OBD2 port. A USB stick in the same port proves that data works; it does not prove that the port supplies enough power for every USB Ethernet adapter.
3. Plug the adapter into the car, connect the Ethernet cable to the laptop, and boot the radio by switching the ignition off and on. Leave the adapter connected during the whole boot.
4. Check the laptop's Ethernet link state. Then give the laptop a static address on `192.0.2.1/24` and check whether the head unit answers on `192.0.2.2` and whether TCP 3490 is open. The installer's **Adapters & Network** page can perform the port check.
5. If there is no physical Ethernet link at the laptop even when the adapter is powered from a known-good USB port, treat that as a hardware/power/cable problem first. If the link comes up but `192.0.2.2:3490` does not, the driver or hybrid coding is the likely issue.

Read-only facts you can collect with OBD2/ENET:

| Check | Shows HUTR? | Notes |
|---|---|---|
| F101 identification | No | Confirms software 130.026.001 and the head unit's IDs. |
| F028 status | No | Returns field or debug. Either state can occur with HUTR=0 or HUTR=1. |
| DLT 3490 open | Runtime evidence only | Indicates hybrid mode plus a working USB Ethernet link, but does not read the coding byte. |
| Coding group 4 / `System_Adjustment`, byte `0x0B` | Yes | This is the definitive read. It needs a tool with coding access to this separate group. |

Public BimmerCode/E-Sys FDL functions for HU_ENTRYNAV are not known to expose `System_Adjustment`; that is a separate coding group. A generic "code the head unit" job is not enough. The workshop must explicitly read this byte.

## 3. Route A: activate hybrid field mode

This is the preferred route for a confirmed HUTR=1 unit. It is the route the installer was originally designed for.

### 3.1 What the workshop must do

1. Back up the head unit coding first.
2. Read HU_ENTRYNAV coding group 4, `/coding/System_Adjustment`, byte `0x0B` (HUTR).
3. If the value is `0x00`, set it to `0x01` and code the head unit.
4. Code the vehicle as required by the tool after the change.
5. Reboot with a known DUB-E100 or AX88772B connected in the center-console USB data port.
6. Confirm whether TCP 3490 on `192.0.2.2` is open.

The write is protected: the project's static analysis found that coding writes and the alternative F028 path require UDS session `0x60` and SecurityAccess level `0x15`. A tool that cannot satisfy that security access cannot change HUTR. There is no public key or DIY UDS sequence for it.

A short request for the workshop:

> Vehicle: BMW F31, head unit HU_ENTRYNAV, software 130.026.001.
> Please read coding group 4 /coding/System_Adjustment, byte 0x0B (HUTR).
> If it is 0x00, set it to 0x01 and code the head unit; back up the coding first.
> Then reboot the radio with a supported DUB-E100 (2001:3c05) or AX88772B (0b95:772b) connected to the center-console USB port.
> Please confirm whether TCP 3490 opens on 192.0.2.2 after the reboot.

If the value is already `0x01` but the supported adapter still does not appear, do not change coding further. Look for an adapter-variant, power or USB-port problem and try a known-good DUB-E100. Record the adapter's exact USB ID.

### 3.2 If F028 debug activation is mentioned

There is a diagnostic job list for `entrynav.prg` with `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` and `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` (argument `0x00` = off, `0x01` = on). These are jobs for a BMW diagnostic tester, not an iDrive button sequence. The project maps the activation to routine F028.

This is not a practical CarPlay route today:

- The project's static analysis of 130.026.001 requires session `0x60` and SecurityAccess level `0x15`; public reports say the required Level 5 handshake is not shared and a plain PRG file is not enough.
- No public BMW service-manual procedure was found that exposes this job as a normal workshop function. The generic F30 iDrive hidden service menu and the instrument-cluster hidden menu do not control HUTR or this job.
- Debug mode opens SSH 22 and DLT 3490, but the root password for 130.026.001 is not known. The installer's SSH access asks for that password; the verified HUTR=1 path does not use SSH.
- Debug mode and hybrid field mode are not the same thing.

A BMW workshop with the right security access might be asked whether it can execute the job. Treat it as a research lead, not as an expected outcome.

### 3.3 Once HUTR=1 is confirmed

1. Connect the supported adapter to the center-console USB data port and to the laptop.
2. Start the F31 CarPlay installer 0.7.0, choose the single-port mode if the laptop has one Ethernet port, and follow [QUICKSTART-EN.md](QUICKSTART-EN.md).
3. In single-port mode, use the two-step flow: step 1 reads the vehicle via OBD2/ENET; step 2 moves the Ethernet cable to the USB adapter and starts the installation. When the installer asks, switch the ignition off and on so the radio boots with the adapter connected.
4. The installer waits for DLT 3490 and the fresh LayerManager start, then performs the DLT boot-race access, preflight, backup, upload, service setup and test.
5. Plug in the iPhone after installation. The `entry-carplay` service starts automatically when the phone is detected.

The HUTR path and its installer boot-race are validated in qemu and unit tests, but not yet on a real head unit. Use the built-in backup and rollback, and keep the log.

## 4. Route B: experimental HUTR=0 / FLIC fallback (installer 0.7.0)

Installer 0.7.0 includes the FLIC fallback as an experimental access route for a unit that boots with HUTR=0 symptoms. It does not need hybrid field mode, DLT 3490, an OBD2 reset, a root password or BMW coding.

### 4.1 What the installer does

- In the Installation page, under `HUTR=0 / FLIC fallback`, click `Prepare FLIC USB file`. The installer builds one single media file `p.mp4` with its existing SSH public key (`~/.f31-carplay-installer/ssh/id_rsa.pub`) and stores it in its data folder. The panel shows the file path, size and SHA-256.
- The default builder mode is the W1 `w1-cmd` single-file resolver chain: the FLIC payload arms `g_uri_unescape_string@got`, redirects `std::string::c_str@got` through the fixed-pointer gadget `0xb4d84` to the command at `0x197020`, and lets the dynamic resolver call `__libc_system`. It uses only fixed addresses of the non-PIE `vmostAuxInUSB`, with no frame, plugin or libc base.
- The generated command ends with an explicit `;#` guard. The final `w1-cmd` payload is 21,932 bytes with the test key (120-character command, bootstrap at offset 7132).
- The target fires on the second `playTrack`: after the file reaches EOS, the single-track playlist wraps to the same entry and calls `playTrack` again; if that does not happen, playing `p` a second time reaches the same call site.
- The root stage installs the installer public key into `/home/root/.ssh/authorized_keys`, starts `sshd`, loads the ASIX/Edimax USB Ethernet modules, permits TCP 22 from the laptop side and configures `usbDLink0` as `192.0.2.2/24` when the adapter appears (bounded background helper). It does not call `debug_mode_manager` and does not use DLT.
- `--exploit w1-url` (path injection, command carried in directory names under the CEConn mount `/media/<ID_FS_UUID>` or `/media/mass-storage<N>` plus a separate `x.sh`; see the [W9 path-injection report](../research/flic-pathinject-2026-12-26/REPORT.md)) is an explicit research fallback, not the default owner flow. `--exploit known-layout` remains an explicitly marked bench-only fallback that needs calibrated frame/plugin/libc bases.

### 4.2 Owner steps

1. Copy `p.mp4` to the root of a FAT32 USB stick and keep it the only media file on the stick.
2. Park the car, switch on the head unit and wait until it has fully booted. Insert the stick into the USB port.
3. Press `MEDIA`, select the USB source. If playback starts by itself, let it run. Otherwise open `Directory` / `Folder` or `Music` (not `Videos`) and select the entry shown as `p` (the media browser strips the `.mp4` suffix).
4. Keep the stick inserted and the unit powered for at least 60 seconds. The track may restart when the file ends; let it run. If playback stops, select `p` and play it again. Do not remove the stick before the wait is over.
5. After the wait, remove the stick and connect a DUB-E100 (`2001:3c05`) or AX88772B (`0b95:772b`) adapter plus the Ethernet cable to the laptop.
6. Connect the laptop and click `Install CarPlay`. The installer checks SSH 22 itself. If SSH 22 answers with the installer key, it continues with preflight, backup, upload, service setup, test and rollback. If neither SSH 22 nor DLT 3490 is open and a FLIC file is prepared, the installer sends no OBD2 reset and does not start the stock boot race; it stops and shows these steps.

### 4.3 Verification status and limits

- Verified under qemu only, end-to-end on the `gst-launch` / `decodebin2` bench with the stock binaries: `w1-cmd` FLIC decode, resolver chain and command execution, installer bootstrap as uid=0, installer key installed once, and mocked root stage DONE (plus the builder checks and the BusyBox ash run). The `w1-cmd` payload and its writes are statically verified against the real `vmostAuxInUSB` ELF; the actual `vmostAuxInUSB` runtime and hardware are not verified.
- Not verified on hardware: the real `/opt` remount and module loading (including disabled `no-asix.ko`/`no-edimax_asix.ko` names), the real `sshd` (OpenSSH 5.2p1) start and key login, the real iptables and udev rules, the PSM/D-Bus path, hotplug timing, the USB media trigger and indexing of `p.mp4`, the adapter swap and network bring-up, and CarPlay display/audio/touch.
- Known risk: only the armed PLT slot has a valid fake relocation. Every not-yet-resolved PLT slot used between the FLIC write and the target call can abort the process in `ld.so`. The `MMOnFinishedPlayingTrack -> reportNewTrackInfo` path can use such slots before the second `playTrack`. A pre-warm (for example a prior Next/Prev query or playing another track once) and the `w1-url` path-injection variant are documented research options; neither is part of the default owner flow. The `c_str` gadget also affects 176 call sites globally.
- The FLIC parser path is in the stock GStreamer 0.10.31 FLIC decoder (CVE-2016-9634/9635/9636). Both `vmostMMP` (`User=root`) and `vmostAuxInUSB` (`User=media`) exist in the reference unit; which service opens a USB file has not been measured on hardware. The chain is written for the `vmostAuxInUSB` path.

Treat this route as experimental and use it only on a parked car with a backup and a recovery plan; the first run belongs on a bench unit or with a recovery path. Status and evidence: [W1 core report](../research/flic-core-2026-12-26/REPORT.md), [W2 argument-site report](../research/flic-argsite-2026-12-26/REPORT.md), [W3 player/trigger report](../research/flic-player-2026-12-26/REPORT.md), [W4 root-stage evidence](../exploit/flic_stock/evidence/W4-REPORT.md), [completion plan](FLIC-COMPLETION-PLAN-2026-12-26.md).

## 5. Installing CarPlay after access is available

The current installer (0.7.0) installs a phase-1 payload:

- `en1_carplay`: EntryNav 1 HAL (ARM hard-float)
- supervisor and cleanup scripts
- `entry-carplay.service`
- installation under `/var/local/data/EntryCarPlay`, with a start copy in `/tmp/entry-carplay`

The service waits for an Apple USB device and starts the receiver. The payload does **not** include the HMI plugin (`EntryCarPlayDW`). There is no iDrive menu, no controlled show/hide of the CarPlay screen and no reverse-camera priority. CarPlay display, audio, touch and buttons on a real EntryNav 1 have not been tested. The installation target is marked "untested on hardware". Both the HUTR=1 route and the experimental FLIC route use this same SSH install flow once access exists.

Bench validation that still has to happen, in order:

1. Start the payload in debug or with root access and run the probe options (`--i2c-probe`, `--touch-probe`, `--input-probe`, `--vmost-watch`).
2. Test display with a test clip.
3. Test a session with `--no-audio`, then add audio.
4. Add HMI integration: focus, overlay or a compatible EntryNav 1 HMI plugin, so CarPlay can be shown and hidden cleanly from the stock iDrive UI.

Until those steps pass, treat the installer as an experimental research build, not a finished CarPlay product.

## 6. Dead ends and things not worth retrying

- **iDrive hidden service menu:** Older F30 guides show a hidden iDrive Service menu (hold the controller left for 10 seconds, then a rotation sequence). It is a service/information menu. No source shows that it enables HUTR, loads the ASIX driver or activates Linux debug facilities.
- **Instrument-cluster hidden menu:** The trip-reset or BC-button service menu is for the cluster. It is unrelated to the head unit.
- **OBD2 reset and OBD2 diagnostics:** `11 01` reboots the radio. F101/F028 status reads do not expose HUTR. F028 stop and other gate-free routines do not enable hybrid mode or debug mode.
- **BimmerCode / E-Sys public FDL:** Public HU_ENTRYNAV FDL functions do not expose the separate `System_Adjustment` group. A coding specialist with access to that group is needed.
- **`_STEUERN_CODING_MM_FACTORY`:** This job switches default/MMFactory coding. In the reference data `System_Adjustment` is identical in active, default and MMFactory coding; there is no public evidence that this job toggles HUTR or debug mode.
- **NBT / NBT EVO / EntryNav2 tools:** Feature Installer, BOLO-based SSH guides and the EntryNav2 SSH services are for different head units. They do not apply to EntryNav 1.
- **BOLO:** No documented EntryNav 1 procedure, mode or tool was found. A forum claim does not supply a reproducible method.

## 7. Decision tree

```text
Radio booted with a supported adapter attached?
|- No: fix the test (adapter at boot, USB data port, known-good adapter) and retry.
`- Yes
   |- No physical Ethernet link at the laptop?
   |  `- Yes: adapter, cable or power problem. Fix that first.
   `- Link is present
      |- TCP 3490 on 192.0.2.2 open?
      |  `- Yes: HUTR=1 with working USB Ethernet. Use the normal installer.
      `- No
         |- Can a workshop read System_Adjustment 0x0B?
         |  |- 0x01: coding says hybrid, but DLT is closed. Diagnose adapter/driver/boot; try a known DUB-E100.
         |  `- 0x00: HUTR=0. Route A (workshop sets 0x01) or Route B (experimental FLIC fallback in installer 0.7.0).
         `- Cannot read the coding: HUTR stays unknown. Ask a BMW coding specialist; Route B is the experimental route for a unit with HUTR=0 symptoms.
```

## 8. Sources and further reading

Project documents (mostly German):

- [English quick start](QUICKSTART-EN.md) - installer flow for HUTR=1 and the HUTR=0 / FLIC fallback
- [Installer 0.7.0 release notes](INSTALLER-0.7.0-RELEASE-NOTES-EN.md) - what changed, verification status, hardware gates
- [FLIC completion plan](FLIC-COMPLETION-PLAN-2026-12-26.md) - workstream results, evidence, what remains hardware-only
- [W1 core report](../research/flic-core-2026-12-26/REPORT.md) - `w1-cmd` resolver chain, qemu bench evidence, `w1-url` fallback
- [W3 player/trigger report](../research/flic-player-2026-12-26/REPORT.md) - `p.mp4` extension/size rules, media-browser steps, EOS/replay trigger
- [W9 path-injection report](../research/flic-pathinject-2026-12-26/REPORT.md) - explicit `w1-url` fallback, CEConn mount naming, directory-name command design
- [W4 root-stage evidence](../exploit/flic_stock/evidence/W4-REPORT.md) - installer key injection, sshd/iptables/ASIX setup, mocked/qemu tests
- [OBD2/ENET and stock access notes](obd2-enet-und-stock-2026-12-26.md) - F101/F028, hybrid mode, gates
- [Overall status](GESAMTSTAND-2026-12-25.md) - root chain, payload, open work packages
- [FLIC stock notes 25.12.2026](flic-stock-2026-12-25.md) - earlier exploit and bench background (pre-0.7.0)
- [Root and SSH analysis](root-ssh-exploit-2026-12-23.md) - F028, debug mode, root chain
- [Repository README](../README.md)

Public sources consulted:

- [entrynav SGBD job reference](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav) - job list and arguments
- [GitHub issue #90: EntryNav1 terminal access](https://github.com/JayJay3071/nbt-android-auto/issues/90) - third-party PRG jobs and failed SSH test
- [F30 hidden service menu thread](https://f30.bimmerpost.com/forums/showthread/677037/f30-hidden-menu) - example of the unrelated iDrive service-menu procedure

Status of this guide: the HUTR=0 diagnosis is an inference from the runtime test and the HUTR value is still unread. The workshop coding attempt has not been made. Installer 0.7.0 contains the FLIC fallback as an experimental route; it is verified under qemu end-to-end on the gst-launch/decodebin2 bench and statically against the real `vmostAuxInUSB`, with no run in the actual `vmostAuxInUSB` runtime or on a real head unit. The installer payload has no hardware run and no CarPlay HMI result.
