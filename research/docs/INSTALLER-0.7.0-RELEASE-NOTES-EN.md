# F31 CarPlay Installer 0.7.0 - Release Notes (EN)

Date: 2026-12-26
Status: experimental research build. No real-head-unit run yet.

Installer 0.7.0 adds an experimental HUTR=0 / FLIC fallback for EntryNav 1
units that boot with HUTR=0 symptoms (a supported USB Ethernet adapter is not
recognized; DLT 3490 and SSH 22 stay closed). The normal HUTR=1 / DLT path
remains unchanged.

## Highlights

- New `HUTR=0 / FLIC fallback` panel in the installer UI with a
  `Prepare FLIC USB file` button, file path, size, SHA-256 and owner steps.
- The installer builds one single media file `p.mp4` with its own SSH public
  key (`~/.f31-carplay-installer/ssh/id_rsa.pub`) and stores it in its data
  folder.
- Default FLIC builder mode is the W1 `w1-cmd` single-file resolver chain:
  arm `g_uri_unescape_string@got`, redirect `std::string::c_str@got` through
  the fixed-pointer gadget `0xb4d84` to the command at `0x197020`, and let
  the dynamic resolver call `__libc_system`. It uses only fixed addresses of
  the non-PIE `vmostAuxInUSB`; no frame, plugin or libc base is needed. The
  generated command is terminated with an explicit `;#` guard. The target
  fires on the second `playTrack` (EOS auto-advance or manual replay).
- The root stage installs the installer key in
  `/home/root/.ssh/authorized_keys`, starts `sshd`, loads the ASIX/Edimax USB
  Ethernet modules, allows TCP 22 from the laptop side and configures
  `usbDLink0` as `192.0.2.2/24` through a bounded hotplug helper. It does
  not call `debug_mode_manager` and does not use DLT.
- When a FLIC file is prepared and neither SSH 22 nor DLT 3490 is open, the
  installer sends no OBD2 reset and starts no stock boot race; it stops and
  shows the FLIC steps.
- Once SSH 22 answers with the installer key, the existing flow runs:
  preflight, backup, upload with SHA-256, service setup, test and rollback.
- Installer version is 0.7.0 (payload 0.1.0 unchanged). The installer
  package includes the FLIC runtime assets so the normal HUTR=0 flow needs no
  environment variable: the builder scripts, the `vmostAuxInUSB` target ELF,
  the public recovery fallback key (no private key), and vendored
  `pyelftools`/`typing_extensions` for the bundled Python. The
  `F31_FLIC_BUILDER` variable remains an override for tests and bench work.

## Owner flow

1. In the installer, click `Prepare FLIC USB file` under
   `HUTR=0 / FLIC fallback`.
2. Copy `p.mp4` to the root of a FAT32 USB stick and keep it the only media
   file on the stick.
3. Park the car, switch on the head unit and wait until it has fully booted.
   Insert the stick into the USB port.
4. Press `MEDIA`, select the USB source, open `Directory` / `Folder` or
   `Music` (not `Videos`), and select the entry shown as `p` (the media
   browser strips the `.mp4` suffix). If playback starts by itself, let it
   run.
5. Keep the stick inserted and the unit powered for at least 60 seconds. The
   track may restart when the file ends; let it run. If playback stops,
   select `p` and play it again. Do not remove the stick before the wait is
   over.
6. After the wait, remove the stick and connect a DUB-E100 (`2001:3c05`) or
   AX88772B (`0b95:772b`) adapter plus the Ethernet cable to the laptop.
7. Connect the laptop and click `Install CarPlay`. The installer checks SSH 22
   itself. If SSH is not detected, it stops with these steps instead of
   trying another access path.

No BMW coding, no OBD2 reset and no DLT are needed for this fallback. The
installer still cannot change HUTR; coding is an alternative, not a
prerequisite for this route.

## Verification status (as of 2026-12-26)

- QEMU `gst-launch` / `decodebin2` bench with stock binaries: `w1-cmd` is
  qemu-verified end-to-end on the bench (FLIC decode, resolver chain, installer
  bootstrap as uid=0, installer key installed once, mocked root stage DONE;
  `exploit/flic_stock/evidence/W10-test-run-2026-12-26.txt` and `w1_*`).
  It is statically verified against the real `vmostAuxInUSB` ELF; the actual
  `vmostAuxInUSB` runtime and real hardware are not verified.
- Builder (W10): final `w1-cmd` payload 21,932 bytes with the test key,
  120-character command ending in the `;#` guard, `boot_off=7132`; installer
  public key injection, single `p.mp4` output (about 21.9 KB including
  bootstrap/root stage), one-line errors for missing/malformed keys, unsafe
  filenames and missing bases (`evidence/w1_builder_modes.txt`,
  `evidence/installer_key_injection.txt`, `evidence/builder_validation.txt`).
- Root stage: mocked root commands under qemu (UID 0, UID 65534 PSM branch
  with mocked `dbus-send`, BusyBox ash), key installed once, `sshd` start,
  firewall rules, interface config, hotplug READY/TIMEOUT and module
  rename/`insmod` fallback (`exploit/flic_stock/evidence/root_*.txt`,
  `W4-REPORT.md`). The recorded `./exploit/flic_stock/run_tests.sh` run exits
  0.
- Installer unit tests: the full suite (92 tests) and
  `installer/tests/test_flic_backend.py` (22 tests) pass on 2026-12-26.
- Static verification: `vmostAuxInUSB` target chain and payload writes; the
  `p.mp4` extension/indexer rules and media trigger paths.

## Known risks and hardware-only gates

- No real EntryNav 1 has run the FLIC chain. There is no CarPlay display,
  audio, touch or HMI result. The HMI plugin (`EntryCarPlayDW`) is not part
  of the payload and there is no iDrive menu.
- The `vmostAuxInUSB` target chain is statically verified only; it has not
  run in the real media daemon.
- Unresolved PLT-slot risk: only the armed PLT slot has a valid fake
  relocation. Any not-yet-resolved PLT slot used between the FLIC write and
  the target call can abort the process in `ld.so`; the
  `MMOnFinishedPlayingTrack -> reportNewTrackInfo` path can use such slots
  before the second `playTrack`. The `c_str` gadget also affects 176 call
  sites globally. Whether the process reaches the second `playTrack` on a
  real unit is the central open measurement.
- Documented research options outside the default flow: pre-warm (prior
  Next/Prev query or a benign track first), and `w1-url` path injection
  (explicit `--exploit w1-url`, command in directory names plus a separate
  `x.sh`; the stock CEConn mount is `/media/<ID_FS_UUID>` or
  `/media/mass-storage<N>`, see the W9 path-injection report).
  `--exploit known-layout` remains an explicitly marked bench fallback with
  calibrated frame/plugin/libc bases; it is not a HUTR=0 success.
- Real hardware gates: `/opt` remount/module loading (including possible
  `no-asix.ko`/`no-edimax_asix.ko` names), real udev rename, real OpenSSH
  5.2p1 `sshd` and key/PAM login, real iptables and field-firewall
  interaction, the real `psmd` D-Bus `CreateNewUser` path, which media
  service opens the USB file, USB media listing/indexing of `p.mp4`,
  playback to EOS, the adapter swap, `192.0.2.2` reachability and the
  install/test/rollback run on the head unit.
- The HUTR byte in the owner's car is still unread. This route is for a unit
  that boots with HUTR=0 symptoms.

Treat this build as experimental. Use it on a parked car with a backup and a
recovery plan; the first run belongs on a bench unit or with a recovery path.
No hardware success is claimed.

## Documentation

- [Project README](../README.md)
- [CarPlay guide](CARPLAY-GUIDE-EN.md)
- [Quick start](QUICKSTART-EN.md)
- [Installer README](../installer/README.md)
- [FLIC completion plan](FLIC-COMPLETION-PLAN-2026-12-26.md)
- [W1 core report](../research/flic-core-2026-12-26/REPORT.md)
- [W2 argument-site report](../research/flic-argsite-2026-12-26/REPORT.md)
- [W3 player/trigger report](../research/flic-player-2026-12-26/REPORT.md)
- [W9 path-injection report](../research/flic-pathinject-2026-12-26/REPORT.md)
- [W4 root-stage evidence](../exploit/flic_stock/evidence/W4-REPORT.md)
