# EntryNav 1 CarPlay Installer 0.10.0

Installer with a local web interface for CarPlay on a BMW/MINI EntryNav 1
(`HU_ENTRYNAV`, `ROUTE`), for example the F31. The vehicle model is
independent. The reference software profiles are 130.026.001 and 130.016.001;
direct coding additionally requires the read F101 records to contain BTLD
00001ABA and CAFD 00000DED.

Version 0.10.0 (27.12.2026) adds a Start page with a two-click flow: Start ->
automatic coding over OBD2/ENET (direct UDS, no E-SYS) -> automatic network
preparation -> Install CarPlay. The Start page also selects one-port or
two-port laptop operation before Start. The release is shipped as two labeled
EXEs: **with E-SYS** (automatic path plus optional manual E-SYS fallback) and
**without E-SYS** (automatic-only). The optional E-SYS fallback is present only
in the with-ESYS build. Direct coding verifies its
write with a full post-write readback test, runs a second read-only
verification test if the first fails, and restores the original coding from a
backup if both fail; the install runs an automatic second service test if the
first service test fails, and a safety rollback if both fail.
The USB stick / FLIC path is explicit: a prepared FLIC file does not override
the automatic network path; the stick path is used only when automatic coding
is unavailable or the owner selects the stick fallback.

> REAL HARDWARE STATUS (27.12.2026)
> The first real-car run (friend's F31) was outside scope: F101 reports
> 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD 3.15.28), not
> the supported 130.026.001 or 130.016.001. The automatic vehicle check
> validated only BTLD 00001ABA and CAFD 00000DED and wrote HUTR 01 anyway.
> CarPlay was not installed; the vehicle remains on HUTR 01; no restore lock
> exists. Network preparation failed on 192.0.2.2, but that result is
> overlaid by the unsupported profile and is not a valid test of the supported
> path. The installer process ended before the restart check. Review:
> [../reports/FELDTEST-0.10.0-2026-12-27.md](../reports/FELDTEST-0.10.0-2026-12-27.md).
> The supported-profile acceptance run, coding recovery and all install/CarPlay
> gates remain open. The software-profile gate is prepared in the source tree
> but is not part of the released 0.10.0 EXE. Do not use 0.10.0 on 130.008.003.
> Acceptance plan: [docs/REAL-HEADUNIT-TEST-0.10.0-EN.md](../docs/REAL-HEADUNIT-TEST-0.10.0-EN.md).
> Release notes: [docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md](../docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md).

## Requirements

- A DUB-E100 (USB ID 2001:3c05) or AX88772B (USB ID 0b95:772b) USB Ethernet
  adapter in the armrest data port, and an Ethernet adapter on the laptop.
  Other USB Ethernet chips are not loaded in the field mode.
- An OBD2/ENET cable for automatic coding. Two-port mode keeps it connected
  on its own laptop interface (169.254.x.x link-local). One-port mode uses the
  only laptop port for the OBD2/ENET cable first and for the armrest adapter
  after coding.
- A laptop with Windows 10/11 x64 for the official EXE, or macOS/Linux with
  Python 3.9 or newer for a source run. Admin rights are needed to set the
  temporary laptop network address (UAC on Windows, admin password on macOS,
  pkexec/sudo on Linux).
- Car parked, parking brake applied, ignition on, engine off, and a battery
  charger connected for the whole coding and install run.
- For SSH access: port 22 open with the verified head unit root password (the
  installer tries it automatically and installs its own key; see
  [docs/ROOT-CREDENTIAL-2026-12-26.md](../docs/ROOT-CREDENTIAL-2026-12-26.md)).
  The password opens no port. If only DLT 3490 is open, the installer uses the
  hybrid field-mode DLT boot race and needs a head unit restart. Automatic
  coding can set HUTR=01 first when it is available. If neither port opens
  after coding and the network stage, stop; the experimental HUTR=0/FLIC
  fallback is a separate, untested route that must be selected explicitly.

## Quick start (normal user path: EXE)

1. Obtain the labeled 0.10.0 EXE that you want and its SHA-256 from the
   release package (the AirDrop notes beside the EXEs). Normal automatic-only
   use: `EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`. Optional manual
   E-SYS path: `EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe`. Use only the
   labeled file. Verify the hash in PowerShell:

   ```powershell
   Get-FileHash .\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe -Algorithm SHA256
   .\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --version
   .\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --self-test
   ```

   `--version` must print `0.10.0 (without E-SYS)` or
   `0.10.0 (with E-SYS)`. `--self-test` must end with `SELF-TEST OK` and include
   `coding=keys` and the matching `variant=without-esys` or
   `variant=with-esys`. If it reports `coding=no-keys`, this is not a release
   EXE; automatic coding is not available and the car test must not start.

2. Connect the charger, OBD2/ENET cable and supported armrest adapter as
   described in [docs/REAL-HEADUNIT-TEST-0.10.0-EN.md](../docs/REAL-HEADUNIT-TEST-0.10.0-EN.md).
   Start the EXE normally; the UI opens on `http://127.0.0.1:8765/` (or the
   next free port). Keep the console window open. `Ctrl+C` stops the server.

3. On the Start page choose "Automatic (no E-SYS)" (or "E-SYS manual
   (optional)") and "Two ports" or "One port", then click Start. Start triggers
   automatic coding and network preparation immediately. The first click is
   Start; the second click is Install CarPlay. There is no install confirmation
   dialog in 0.10.0.

4. Watch automatic coding, the head unit restart and network preparation. If
   the UI asks for the root password, enter it once. If it asks for an ignition
   cycle (one-port mode or an unconfirmed OBD2 reset), switch the ignition off
   and on once while the window stays open and every cable stays connected. Do
   not unplug cables during writes.

5. When the Install CarPlay step is current, click "Install CarPlay". The
   installer backs up the existing state, uploads, configures and starts the
   service, runs the first service test and, if that fails, an automatic
   second service test. If both tests fail, it performs a safety rollback.
   Wait for the final state; do not click the button again while the task is
   running.

6. After a successful install: click "Test status", then "Disconnect the
   laptop", remove the USB Ethernet adapter from the armrest data port and
   connect the iPhone there. CarPlay starts automatically when an iPhone is
   detected. There is no iDrive menu entry in this version. Keep the log and
   the backups.

Rehearsal without touching the car:

```powershell
.\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --demo --no-browser
```

The demo opens clean at the Start page and shows the full two-click flow
without touching the car. A demo run is not acceptance evidence.

## Source run (macOS, Linux, development)

```bash
python3 installer/f31_carplay_installer.py
```

The source ZIP has the same layout; run `python3 f31_carplay_installer.py`
from its top folder, or use the included `Start-F31-CarPlay-Installer.cmd` /
`.command` launchers. Python 3.9 or newer and only the standard library are
needed for the application. The source ZIP does not contain the direct coding
keys, so automatic coding is unavailable there; the UI disables it. Use the
E-SYS fallback in a with-ESYS source build (or the experimental FLIC path)
instead. The two labeled release EXEs are the only builds with the coding keys.

Options common to the EXE and source runs: `--version`, `--self-test`,
`--demo`, `--no-browser`, `--port N`, `--data-dir DIR`, `--lan` (bind to all
interfaces, required token), `--host`, `--hu-ip`, `--ssh-port`, `--payload-dir`
and `--docs-dir`. Without `--lan`, the server binds to localhost only. Do not
expose the UI to an untrusted network.

## Automatic coding or optional E-SYS

| Path | When to use | What happens |
|---|---|---|
| Automatic (no E-SYS) | Official EXE with coding keys, supported BTLD/CAFD, OBD2/ENET cable connected | Start runs automatic preparation: OBD2/ENET discovery, F101 check for BTLD 00001ABA and CAFD 00000DED, read the coding, verify the existing signature, save a backup, write HUTR 01 with a fresh signature, verify, restart the display, and prepare the armrest network |
| E-SYS manual (optional) | No coding keys (source run), automatic coding unavailable or rejected, or the owner prefers E-SYS | The installer guides three checkpoints: Read Coding Data in E-SYS, set HUTR 00 -> 01 in the local NCD (with backup and SHA-256), then Save and Code NCD in E-SYS and confirm. E-SYS still signs and writes the car; the installer edits only the local NCD |
| USB stick / FLIC (experimental) | HUTR=0 symptoms: supported adapter is not recognized and SSH 22, DLT 3490 stay closed | Explicitly selected stick path (or available when automatic coding is unavailable) with a FAT32 USB stick and a single `p.mp4`; no BMW coding, no OBD2 reset, no DLT. A prepared FLIC file does not override automatic mode. Untested on real hardware; see the HUTR=0 section |

The automatic path and E-SYS path both continue through the same CarPlay
install, backup, service test, second test and safety rollback. E-SYS manual
steps and the HUTR guide are in
[docs/ESYS-HUTR-GUIDE-EN.md](../docs/ESYS-HUTR-GUIDE-EN.md). E-SYS is not part
of the installer.

## One port or two ports

Set the mode on the Start page before Start. The selector also exists in the
coding step and in Details; it is locked while a task runs.

- **Two ports:** the OBD2/ENET cable stays on its own laptop Ethernet interface
  (169.254.x.x link-local) and the armrest adapter uses a second port. The
  installer tests active Ethernet interfaces other than the OBD interface and
  only marks the armrest ready when DLT 3490 or SSH 22 answers; a wrong
  interface is restored to its previous address before the next one is tried.
  The installer can restart the head unit by OBD2 UDS reset during the install.
- **One port:** the OBD2/ENET cable first uses the only laptop port. After
  coding, unplug it from the laptop and connect the armrest adapter to that
  same port when the UI asks. The installer adds the link-local address
  203.0.113.253/16 itself, including before OBD discovery if the interface
  has no link-local address yet. No OBD2 reset is sent; the UI may ask for an
  ignition cycle during the install.

Do not switch mode during a running task; the UI locks the selectors and the
backend rejects interface and port-mode changes while a task runs. The old
separate "Unplug the OBD2 cable" step is gone; the current tutorial has one
cable step (`plug.cable`).

## Verification, backup, restore and rollback

- **Coding backup:** before writing HUTR 01, direct coding saves the original
  coding data. The path is shown in the automatic coding panel and Details
  (`state.direct`), normally
  `%USERPROFILE%\.f31-carplay-installer\backups\coding\entrynav_original_<timestamp>.json`.
  It contains the VIN and coding data; keep it private.
- **Coding verification and fallback:** direct coding verifies the existing
  signature before writing and verifies the written coding with a full
  post-write readback test. If that test fails, it runs a second read-only
  verification test automatically. If the write fails or both verification
  tests fail, it restores the original coding and CPS from the saved backup,
  verifies the restore, and reports the outcome. The UI and log state whether
  the car is confirmed back on the original coding or whether the restore
  could not be confirmed. If the restore could not be confirmed, automatic
  retry is locked in the UI and backend; review the log and backup before any
  manual recovery. It does not silently continue. The lock is stored in
  `%USERPROFILE%\.f31-carplay-installer\coding_restore_uncertain.json` (or
  `coding_restore_uncertain.json` in the chosen data folder), survives a
  restart, and blocks automatic coding and the Install CarPlay action.
- **Install backup:** before upload, the installer archives the existing
  `/var/local/data/EntryCarPlay` path and its service files under
  `/var/local/data/EntryCarPlay-backup/<id>` on the head unit and copies
  `files.tar` plus `manifest.json` to
  `%USERPROFILE%\.f31-carplay-installer\backups\<id>\` on the laptop. The
  backup id and paths are shown in the log and Details.
- **First service test:** after the service is started, the installer polls
  for the CarPlay service to become active (about 15 seconds in the current
  implementation). The install is accepted if this test passes.
- **Second service test:** runs automatically only if the first test fails
  (about 10 seconds in the current implementation). If it passes, the install
  is accepted and the UI says the first service test failed but the automatic
  second test passed.
- **Automatic safety rollback:** if both service tests fail, the installer
  runs the rollback script, reports whether the script completed and reports
  that CarPlay is not installed. It does not hash-verify every restored file,
  so review the rollback log. If the safety rollback script fails, the UI
  says the car state is uncertain and the backup remains. Stop the test and
  follow the recovery plan.
- **Manual rollback:** Details > Rollback removes the CarPlay service and
  installation files and restores the saved original state. It requires access
  and a confirmation. Use it only after reviewing the log.
- **Coding is separate from the CarPlay rollback:** the install rollback does
  not by itself revert HUTR. Reverting the coding needs the coding backup and
  a separate coding write. The backup contains the raw coding data and CPS,
  not an E-SYS NCD file. A BMW coding workshop can read and compare the car's
  coding, but a restore from this JSON backup needs an agreed recovery
  procedure with the project lead; 0.10.0 does not expose a manual
  direct-UDS restore action. The E-SYS "Restore original NCD" only restores
  the local file; E-SYS must code the car again to revert it.

The exact wait times, labels and error strings can differ in the final build;
the release notes and the live UI are authoritative.

## EXE use and data folder

- Each labeled release EXE is a single PyInstaller one-file Windows program.
  It contains the UI, payload, Windows OpenSSH, FLIC assets, knowledge base
  and the direct coding keys. No Python installation and no side files are
  needed. The EXEs are unsigned; SmartScreen may warn.
- Normal runs store data in `%USERPROFILE%\.f31-carplay-installer` (logs,
  backups, SSH keys, network state). Use `--data-dir` to change it.
  `--demo` uses a temporary folder. The log is also available from the UI Log
  page.
- `--lan` requires a token and prints the full URL with the token; without a
  token the API is not reachable. For normal use, keep the default localhost
  binding.
- `--self-test` checks embedded assets and builds a FLIC payload in a
  temporary directory; it does not touch the car.
- The keyed EXEs are tracked in the private repository under `dist/`; keep the
  repository private. The standalone `coding_keys.json` is not committed, and
  the source ZIP is built without keys. Do not copy key material into source
  files or a public ZIP.

## HUTR=0 / FLIC fallback (experimental)

For a head unit that boots with HUTR=0 symptoms (the supported adapter is not
recognized, so DLT 3490 and SSH 22 stay closed). This path needs no BMW coding,
no OBD2 reset and no DLT, but it is experimental and has never been run on real
hardware. A prepared FLIC file does not change the automatic path; select the
USB stick fallback explicitly (or use it when automatic coding is
unavailable).

1. In the installer, prepare the FLIC file. It creates one `p.mp4` with the
   installer's SSH public key and shows path, size and SHA-256.
2. Copy `p.mp4` to the root of a FAT32 USB stick and keep it the only media
   file on the stick.
3. Park the car, switch on the head unit, let it boot, insert the stick, press
   MEDIA, select USB, open Directory/Folder or Music (not Videos), play the
   entry `p`, and leave it running for at least 60 seconds.
4. Swap the stick for the DUB-E100 or AX88772B adapter, reconnect the laptop
   and continue with the normal install. The root stage installs the installer
   key, starts SSH and configures `usbDLink0` as 192.0.2.2/24.

Known limits: only qemu end-to-end runs on the gst-launch/decodebin2 bench and
mocked root stages exist; the real vmost run is untested. An unresolved PLT
slot can abort the process before the target call. Root/sshd/iptables/PSM/ASIX,
`/opt` remount, module names, real udev/hotplug timing, USB trigger and
`p.mp4` indexing, the adapter swap and CarPlay picture/sound/touch are hardware
gates. Keep the car parked and have a backup and recovery plan for the first
run. Details and warnings: [docs/CARPLAY-GUIDE-EN.md](../docs/CARPLAY-GUIDE-EN.md)
and [docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md](../docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md).

## Root access and safety

- The repository contains the verified root password of the head unit in
  plaintext (see [docs/ROOT-CREDENTIAL-2026-12-26.md](../docs/ROOT-CREDENTIAL-2026-12-26.md)).
  Keep the repository private. The installer tries the known password
  automatically when SSH 22 is open, then installs its own key. The password
  stays in process memory only; it is not written to the state, log or files.
- The installer does not open SSH 22. If the unit stays at HUTR=0 and both
  SSH and DLT stay closed, the FLIC path or another access route is needed.
  F028 debug start needs SecurityAccess and is not available without the key.
  The RSA check cannot be bypassed.
- The SSH host key of the head unit is pinned
  (`StrictHostKeyChecking=yes`). Network changes are limited to the direct
  connection on 192.0.2.1/24; no default router is set. The UI's
  "Disconnect the laptop" removes the temporary address. On Windows the
  address is normally added in the volatile ActiveStore; the existing adapter
  configuration and default route stay unchanged.
- In the hybrid DLT path, the temporary root hash is written only for the key
  installation, backed up in `/tmp/f`, then restored and the backup deleted.
- Park the car, connect the charger and keep hands off cables, ignition and
  doors during coding and install writes. Do not drive during or immediately
  after a failed run. One automatic attempt at a time; review the log before
  any retry. Never clear DTCs during acceptance testing.
- Backups are kept remotely under `/var/local/data/EntryCarPlay-backup/<id>`
  and locally under
  `%USERPROFILE%\.f31-carplay-installer\backups\<id>\`. Do not delete them
  while a test or a rollback is pending.
- If the coding restore lock is active, do not delete
  `coding_restore_uncertain.json` until the car's coding has been checked
  manually with E-SYS or an equivalent workshop tool and a recovery has been
  agreed with the project lead. Only then stop the installer and remove that
  single safety-lock file from the data folder.

## Known limits and hardware status

- No real-car verification: direct coding over UDS, its readback verification
  and backup restore, automatic preparation, the second service test and
  safety rollback, the E-SYS HUTR write, the one-port cable swap and manual
  restart, the OBD2 ECU reset, the DLT boot race, and the FLIC path remain
  hardware gates. Unit tests mock the gateway, the head unit, DLT and install
  steps.
- The HUTR value of the car is not read by the installer; automatic coding
  reads it through OBD2/ENET, and E-SYS reports it. The HUTR=0/FLIC route does
  not change HUTR.
- CarPlay display, touch, audio, microphone, phone calls and iPhone
  auto-start are untested on the EntryNav 1 head unit and on this car.
- No iDrive CarPlay menu or HMI plugin is included; the service starts when
  an iPhone is detected.
- The Windows EXE has not been run on a physical Windows 10/11 machine in the
  project's build environment; a physical Windows run remains a separate gate.
  Check the release notes for the exact build and verification status.
- E-SYS, PSdZData and E-SYS keys are not included. The installer's E-SYS path
  edits only a local NCD file.

## Tests and build

From the source repository:

```bash
python3 -m unittest discover -s installer/tests -p 'test_*.py' -v
python3 installer/f31_carplay_installer.py --self-test
```

Optional tests that need root, qemu or local extras:

```bash
sudo python3 installer/tests/ssh_transport_check.py
sudo python3 installer/tests/ssh_old_sshd_check.py
./exploit/flic_stock/run_tests.sh
```

- `test_coding.py`: key validation, RSA 1024 signature math, NCD and L3
  re-signing, HSFZ/UDS write sequence, readback, backup and restore, and error
  paths, against a mocked gateway.
- `test_installer.py`: installer state machine, network and one-port handling,
  OBD2 parsing and reset, DLT guards and boot race, automatic preparation with
  mocked modules, the automatic second service test and safety rollback,
  HUTR, HTTP API and demo flow.
- `test_hutr.py`: local CAFD NCD scan, HUTR edit, backup and restore.
- `test_flic_backend.py` and `exploit/flic_stock/run_tests.sh`: FLIC prepare,
  demo, error handling and qemu/mock builder tests.
- `ssh_transport_check.py` and `ssh_old_sshd_check.py`: SSH transport against a
  local OpenSSH server and the real EntryNav 1 `sshd` (OpenSSH 5.2p1) under
  qemu, if the local extract and qemu-arm-static are available.

Mock tests do not prove the car. The unit and mock suite does not include the
real head unit, a real NCD, E-SYS, a physical Windows machine or an iPhone.

Build the source bundle (source ZIP, without coding keys):

```bash
python3 installer/build_bundle.py --out /path/to/EntryNav1-CarPlay-Installer.zip
```

The two labeled EXEs are built from staged bundles as PyInstaller one-file
programs. The builder supports `--variant with-esys|without-esys` and receives
the coding keys only in the release staging build through `--coding-keys`.
That option requires `--no-copy` and an explicit `--out` outside the repository
and outside `/workspace/AirDrop`. Do not commit the standalone `coding_keys.json`
or put it into the source ZIP. See
[docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md](../docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md)
for the exact release build and verification status; hashes of both EXEs and
the source ZIP are in the AirDrop notes.

## Files and documentation

- `f31_carplay_installer.py`: start, HTTP server, token.
- `core.py`: network, access, preflight, backup, upload, service, tests,
  automatic preparation, rollback.
- `coding.py`: direct coding over OBD2/ENET, signature checks, backup/restore.
- `dlt.py`, `obd.py`, `hutr.py`, `flic.py`: access and helper modules.
- `web/index.html`: the single-file UI (Start page, steps, Details, Help, Log).
- `web/STEPS.md`: UI and step wiring notes for development.
- `payload/`: manifest, HAL, supervisor, cleanup, service unit, host key.
- `windows/`: Askpass helper and bundled OpenSSH client for Windows.
- `tests/`: unit, mock, SSH and qemu-oriented checks (not in the source ZIP).

Related documents:

- [Real head unit acceptance test plan](../docs/REAL-HEADUNIT-TEST-0.10.0-EN.md)
- [Installer 0.10.0 release notes](../docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md)
- [E-SYS HUTR guide](../docs/ESYS-HUTR-GUIDE-EN.md)
- [English quick start](../docs/QUICKSTART-EN.md) (some panel names describe
  earlier versions; the 0.10.0 UI is authoritative)
- [CarPlay guide and HUTR=0 background](../docs/CARPLAY-GUIDE-EN.md)
- [Root credential](../docs/ROOT-CREDENTIAL-2026-12-26.md)
- [Required hardware](../docs/benoetigte-hardware.md)
- [Project overview](../README.md)
