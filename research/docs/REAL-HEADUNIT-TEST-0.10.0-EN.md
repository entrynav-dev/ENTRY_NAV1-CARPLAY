# F31 EntryNav 1 Real Head Unit Acceptance Test - Installer 0.10.0

Status: first-run test plan, 2026-12-27.
Audience: owner of the F31 EntryNav 1 (HU_ENTRYNAV, ROUTE) and reviewers.
Scope: one parked, stationary car, owner's own vehicle, full owner permission.

> BUILD ENVIRONMENT NOTICE
> This plan was written in the build container. No physical head unit, vehicle,
> USB Ethernet adapter, OBD2/ENET cable, display or iPhone is attached to the
> build environment. Nothing in this document is a report of a successful
> real-car test. Unit and mock tests cover software logic only. Real-car
> acceptance is still open and must be performed on the car by the owner.
> Do not use the car while it is being tested.

> FIRST RUN RESULT (27.12.2026)
> The first run of this plan on a friend's F31 was **outside scope**: F101
> reports 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD
> 3.15.28), not the supported 130.026.001 or 130.016.001. The installer's
> automatic vehicle check only validated BTLD 00001ABA and CAFD 00000DED and
> wrote HUTR 01 anyway. CarPlay was not installed; the car remains on HUTR 01.
> Network preparation failed on 192.0.2.2, but that result is overlaid by
> the unsupported profile. The installer process ended before the authorized
> restart check. Evidence completeness was marked FAIL. Review and next steps
> are in `reports/FELDTEST-0.10.0-2026-12-27.md`. The earlier continuation
> prompts (`CONTINUE-FIELD-TEST-0.10.0-*.md`) are obsolete for this car.
> This plan may only be used on 130.026.001 or 130.016.001, and 0.10.0 does
> not enforce that profile gate itself.

Related documents: [INSTALLER-0.10.0-RELEASE-NOTES-EN.md](INSTALLER-0.10.0-RELEASE-NOTES-EN.md),
[ESYS-HUTR-GUIDE-EN.md](ESYS-HUTR-GUIDE-EN.md),
[CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md), and
[ROOT-CREDENTIAL-2026-12-26.md](ROOT-CREDENTIAL-2026-12-26.md).

## 1. What 0.10.0 changes for this test

- The installer opens on a Start page ("What you need") with a choice of
  automatic coding and, in the with-ESYS build, the optional E-SYS manual
  fallback, plus a choice of laptop Ethernet ports (two ports or one port).
- The normal flow has two clicks: Start, then Install CarPlay. Start launches
  automatic preparation immediately. Automatic preparation reads the coding
  through OBD2/ENET, sets hybrid mode (HUTR 01) with a fresh signature, restarts
  the display, and prepares the armrest network without E-SYS.
- The release is shipped as two labeled single-file EXEs: **with E-SYS**
  (automatic path plus optional manual E-SYS fallback) and **without E-SYS**
  (automatic-only). E-SYS manual is selectable on the Start page and in the
  coding step only in the with-ESYS build. It is not required for the automatic
  attempt. This plan covers both variants; section 11 needs the with-ESYS EXE.
- The USB stick / FLIC access path is explicit. A prepared FLIC file does not
  override the automatic network path; the stick path is used only when
  automatic coding is unavailable in the build or the owner selects the stick
  fallback.
- Direct coding verifies its write with a full post-write readback test, runs a
  second read-only verification test automatically if the first fails, and
  restores the original coding from the backup (and verifies the restore) if
  the write or both tests fail. The installer keeps the original coding data in
  a backup before writing. The UI describes the result in user terms; this plan
  does not depend on exact field names or error strings.
- The install task starts the CarPlay service and runs the first service test.
  If that test fails, it automatically runs a second service test. If both
  fail, it automatically performs a safety rollback using the pre-install
  backup before reporting the failure.
- The automatic coding path needs one of the two labeled 0.10.0 EXEs, both of
  which contain the coding keys. The source ZIP does not contain them;
  automatic coding is unavailable there.

The backend exposes the current state in `state.direct` (direct coding),
`state.auto` (automatic preparation), and `state.steps` (verified tutorial
steps). Exact fields, timings and messages can change; the
[0.10.0 release notes](INSTALLER-0.10.0-RELEASE-NOTES-EN.md) and the live UI are
authoritative.

## 2. What must be verified on the car, and what mock tests cover

| Area | Covered by unit, mock or qemu tests | Must be verified on the real car |
|---|---|---|
| Installer and UI | State machine, HTTP demo, step wiring, demo automatic preparation, E-SYS demo | Live UI behavior with the real head unit and real delays |
| Direct coding | RSA 1024 signature math, NCD and L3 re-signing, HSFZ frames, UDS request and write sequence, post-write readback verification with retry, backup save and load, automatic restore and restore verification, error states, with mocked gateway sockets | Real gateway and head unit accept the coding session, existing NCD signature, HUTR 01 write, fresh signature, CPS commit, readback verification and display reset |
| Vehicle gate | BTLD 00001ABA / CAFD 00000DED check with synthetic F101 records | Actual F101 records on this car and the car's CAFD / I-Step |
| OBD2/ENET | Frame parsing, discovery candidate selection, F101/F028 parsing, ECUReset parser | Real gateway discovery, link, F101/F028 and reset behavior on this car |
| Network / ports | Interface parsing, 192.0.2.1/24 setup, single-port link-local alias, two-port selection, adapter-ready logic | Real DUB-E100 or AX88772B detection, real link on 192.0.2.2, DLT 3490 / SSH 22 behavior |
| Access | SSH key and password flows, known root password use, DLT leak/payload/guards and boot race (qemu) | Real SSH/DLT access, root login and service setup on this unit |
| HUTR / E-SYS fallback | Local CAFD 00000DED NCD scan, HUTR 00 -> 01 edit, backup, restore, confirmation dialog | E-SYS `Save`, `Code NCD`, real HUTR write to the car, DLT 3490 after restart |
| Install backup and rollback | Backup upload, manifest, rollback file restore scripts, automatic safety rollback control flow | Actual remote tar backup, rollback of files and service state on this unit |
| Service tests | First and second service test control flow, safety rollback completion and failure paths, with mocked status scripts | Real systemd service, Supervisor start, second test and rollback on this unit |
| CarPlay | None | Display, touch or iDrive input, audio output, microphone, phone calls, iPhone detection and reconnect |
| HUTR=0 / FLIC | qemu end-to-end on the gst-launch/decodebin2 bench, root stage with mocked commands, static payload checks | Real vmost trigger, USB stick indexing, root stage, adapter swap; experimental and untested |

The build environment tests prove code and protocol assumptions, not the
vehicle. In particular, a successful demo, a mock coding run or a qemu run is
not acceptance evidence for the real F31.

## 3. Prerequisites

### 3.1 Car and software

- F31 EntryNav 1, head unit HU_ENTRYNAV, ROUTE.
- The reference software in this project is 130.026.001 (also listed for
  130.016.001). Automatic coding validates the read F101 records and refuses
  to write if BTLD 00001ABA or CAFD 00000DED is missing. If the car has other
  software, stop and use the E-SYS manual path only after review.
- Car parked, parking brake applied, transmission in Park, ignition on, engine
  off. The battery charger must be connected and switched on for the whole
  coding and install run. Do not disconnect the charger or the battery.
- No other diagnostic tool (E-SYS, ISTA, another OBD2 program) may be connected
  to the car during the automatic attempt.
- No work on the car while driving. Keep people and loose objects away from the
  OBD2 socket, armrest and cables.

### 3.2 Laptop and release EXE

- Windows 10/11 x64 for the labeled EXE, connected to mains power, sleep and
  screen lock disabled for the run.
- The labeled 0.10.0 single-file PyInstaller EXE you intend to test:
  `EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe` for the automatic-only
  build, or `EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe` when the
  optional E-SYS manual fallback is needed. Use only the file and SHA-256
  published with the release. The source ZIP does not include the direct
  coding keys and cannot run automatic coding.
- A free local port; the UI runs at `http://127.0.0.1:8765/` by default and
  advances the port if 8765 is busy. Do not use `--lan` on an untrusted
  network; `--lan` requires a token.
- Enough free disk for the log, the local install backup and the coding backup.
- A browser with WebGL is preferred; the UI falls back to a flat picture if the
  3D view cannot start. That alone is not an acceptance failure.
- One of the two supported USB Ethernet adapters in the armrest USB data port:
  DUB-E100 (USB ID 2001:3c05) or AX88772B (USB ID 0b95:772b). Other chipsets
  are not loaded in the field mode.
- An Ethernet cable from that adapter to the laptop, and a laptop Ethernet
  adapter. For "Two ports", a second laptop Ethernet interface is required for
  the OBD2/ENET cable. For "One port", the laptop has a single Ethernet port
  and the OBD2/ENET cable is swapped for the armrest adapter at the prompted
  moment.
- The OBD2/ENET cable from the car's OBD2 socket to the laptop for automatic
  coding. The installer discovers the gateway on a 169.254.x.x link-local
  interface; in one-port mode it adds its own link-local alias.
- Optional: an iPhone and its USB cable for the post-install CarPlay checks,
  and an OBD2 scan tool to record diagnostic trouble codes before and after.
  Do not clear codes during this test.
- The verified head unit root password, if the installer asks for it when SSH
  22 is open. Do not write the password into logs, photos or reports. If SSH
  22 and DLT 3490 are both closed after coding and the network stage, stop and
  report; do not improvise with the experimental FLIC path.

### 3.3 Evidence folder

Create one folder for this run (for example `f31-carplay-0.10.0-<date>`). Save
the EXE hash, version output, self-test output, photos, log, backup paths and
`state` snapshots there. The folder is private: it can contain the VIN and
coding data.

## 4. Read-only preflight checks (no writes to the car)

Perform every check in this section before clicking Start. None of these steps
writes coding or installs files on the head unit. The OBD2 read and the
installer's interface setup may configure the laptop only.

### 4.1 Laptop and EXE checks

Open PowerShell in the folder that holds the EXE.

```powershell
Get-FileHash .\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe -Algorithm SHA256
.\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --version
.\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --self-test
```

Expected:

- The SHA-256 matches the value for that labeled file in the 0.10.0 AirDrop
  notes. If it differs, stop and get the file again.
- `--version` prints `EntryNav 1 CarPlay Installer 0.10.0 (without E-SYS)`, or
  `(with E-SYS)` for the other build. The label must match the file name.
- `--self-test` ends with `SELF-TEST OK` and includes `coding=keys` and
  `variant=without-esys` (or `variant=with-esys`). If it says `coding=no-keys`,
  fails, or the variant does not match the file name, stop: this is not the
  expected release EXE.

Optional rehearsal, not acceptance evidence:

```powershell
.\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --demo --no-browser
```

The demo opens clean at the Start page, shows the full two-click flow and
simulates it without touching the car. Close it before the real run.

Then start the normal EXE. Confirm in Details:

- installation files are complete and verified;
- the environment shows Windows and the expected data folder;
- the detected Ethernet interfaces include the laptop adapter you intend to
  use;
- the status pill is not in an error state.

Do not skip the self-test because the demo works. The demo can succeed even
when the frozen EXE is missing the real coding keys.

### 4.2 Car, cable and mode checks

- Charger connected, ignition on, parked as described in section 3.1.
- Supported adapter is seated in the armrest USB data port (not a charge-only
  port), with its Ethernet cable ready.
- OBD2/ENET cable is connected to the car and to the laptop.
- On the Start page, choose the port setup before starting:
  - "Two ports": OBD2/ENET cable on its own laptop port, armrest adapter on a
    second laptop port. The OBD2/ENET interface must have a 169.254.x.x
    link-local address; the installer does not assign that address.
  - "One port": the OBD2/ENET cable uses the only laptop port now; after
    coding, swap that port to the armrest adapter when the UI asks. One-port
    mode does not use the OBD2 reset and may ask for an ignition cycle during
    the install.
- In the coding step there is another port selector; in Details there is a
  network port selector. Use the Start page selector now. Changing it while a
  task is running is blocked.
- Run the read-only vehicle check before Start:
  Details > Vehicle (OBD2/ENET) > "Read vehicle (OBD2)" (or the OBD2 step's
  "Check the connection" before any automatic task is running).
  Expected: gateway found, F028 mode shown (field or debug), F101 contains
  BTLD 00001ABA and CAFD 00000DED. This is a read-only check for the car.
  If the gateway is not reachable, or BTLD/CAFD differ, stop. Do not click
  Start; the automatic coding path would refuse an unsupported vehicle, and a
  code path for another vehicle must not be forced here. In two-port mode the
  OBD2/ENET laptop interface needs an active 169.254.x.x link-local address
  before this check; the installer does not assign it in that mode. Setting
  an address on the laptop is allowed for the preflight; if the gateway still
  is not found, stop.

### 4.3 Baseline evidence before the first write

- Date, time and time zone.
- VIN from the car and, later, the VIN shown in the automatic coding panel
  (`state.direct`). Keep the VIN out of public reports.
- Car details: model, head unit, software version read from F101, CAFD and
  BTLD records, battery voltage if measured.
- EXE SHA-256, `--version` and `--self-test` output saved to a text file.
- DTC baseline from a scan tool if available. Record codes; do not clear them.
- Photos of the charger, OBD2 connection, armrest adapter, cable routing,
  laptop network mode and the Start page.

### 4.4 Go / no-go gate

Click Start only if all of the following are true:

- labeled 0.10.0 EXE for the chosen variant, correct SHA-256, self-test reports
  `coding=keys` and the matching `variant=...`;
- car parked, charger on, ignition on, stable cables;
- read-only OBD2 check found the gateway and BTLD 00001ABA plus CAFD 00000DED;
- port mode on the Start page matches the real cable setup;
- "Automatic (no E-SYS)" is selected (if it is disabled, the build has no
  coding keys or auto coding is unavailable; stop);
- evidence folder exists and the baseline is recorded.

If any item fails, do not start the automatic attempt.

## 5. One-pass automatic attempt

The rule for the first run is one attempt, not repeated button pressing. If the
run stops, capture the evidence and review before trying again.

### 5.1 Click 1: Start

1. On the Start page, select "Automatic (no E-SYS)" and the correct "Two ports"
   or "One port" button.
2. Make sure everything is connected for the chosen mode. Start triggers the
   automatic task immediately; it does not wait for another confirmation.
3. Click Start once. The button is locked while the task runs. Do not click
   twice, and do not open E-SYS or another OBD2 tool in parallel.
4. The tutorial advances through the OBD2, coding, cable, network and radio
   steps as the backend verifies them. The live message shows the actual stage
   (`state.auto`), for example waiting for the OBD2/ENET gateway, reading the
   car, checking the coding, or preparing the network.

### 5.2 Automatic coding stage

While the coding stage is active:

- Keep the ignition on, charger connected and every cable in place. Do not
  unplug the OBD2/ENET cable, the armrest adapter or power.
- The install UI may show the head unit display restarting or going dark after
  the coding is written. That is expected; a completed coding write resets the
  head unit and restarts the display. Wait for the UI; do not cycle the ignition
  now.
- The installer verifies the existing coding signature before writing. It
  saves the original coding data to a backup, writes HUTR 01 with a fresh
  signature, and verifies the result with a full post-write readback test. If
  that test fails, it runs a second read-only verification test automatically.
  If the write fails or both verification tests fail, it restores the original
  coding and CPS from the backup, verifies the restore, and reports the outcome.
  The car may be back on the original coding, or the UI may say that the restore
  could not be confirmed. If the restore is not confirmed, automatic retry is
  locked in the UI and backend, and the lock survives a restart. Do not issue
  your own coding commands.
- Record the backup path shown in the automatic coding panel or Details >
  Automatic coding: `state.direct.backup`. On Windows it is normally under
  `%USERPROFILE%\.f31-carplay-installer\backups\coding\`, with a name like
  `entrynav_original_<timestamp>.json`. The exact path in the UI is the
  authoritative one.
- If the UI reports "already hybrid" (the coding was already HUTR 01), that
  is not a failure; the write is skipped. Record the message and continue when
  the UI allows it.
- If the UI reports unsupported vehicle data, an invalid existing signature, a
  backup failure or a coding failure: stop in this run and go to section 7.
  Do not click "Try automatic preparation again" until the log has been
  reviewed.

### 5.3 Automatic network preparation stage

When HUTR was written, the coding step resets the head unit. The installer then
waits for the armrest adapter and for DLT 3490 or SSH 22 on 192.0.2.2.

- Two-port mode: keep the OBD2/ENET cable connected on its own port. Keep the
  armrest adapter in the USB data port and its Ethernet cable on the second
  laptop port. Wait for the live message that the adapter is connected and the
  head unit answers. If more than one non-OBD Ethernet interface is active,
  the installer tests them in turn; it marks the armrest ready only after DLT
  3490 or SSH 22 answers. A wrong interface is restored before the next one is
  tried. Do not connect unrelated Ethernet hardware during this stage.
- One-port mode: when the live message asks, unplug the OBD2/ENET cable from
  the laptop (the car end may stay) and connect the Ethernet cable from the
  armrest adapter to that same laptop port. Wait for the link and for DLT 3490
  or SSH 22. Automatic preparation adds the OBD2/ENET link-local address
  before discovery if the port has none.
- Do not cycle the ignition or unplug the armrest adapter during this wait
  unless the UI explicitly asks. If the wait ends in a timeout, stop and
  record; do not switch modes in a running task.
- Automatic preparation is complete when the UI reports hybrid mode active and
  the coding/network steps are done. The Install CarPlay step becomes current.
  If it does not, read the alert and log; do not force the step with Next.

### 5.4 Click 2: Install CarPlay

1. Once the Install CarPlay step is current, click "Install CarPlay" once.
   If the coding restore lock is active, the button is disabled and the
   backend refuses the install; stop instead of forcing it.
2. No confirmation dialog appears for this action in 0.10.0. If a modal asks
   to confirm the install, cancel it and report it as a finding; only the
   rollback and HUTR/E-SYS actions use confirmation dialogs.
3. Do not click the button again while the task runs. The UI disables it and
   warns if you try to close the window, but a reload or a second browser tab
   can be dangerous.
4. Watch the install steps: network, access, preflight, backup, upload,
   configure service, start service, verify.
   - If SSH 22 is open and the installer key is not yet installed, the UI may
     ask for the head unit root password once. The installer also tries the
     known root password automatically. Enter the password only if asked. It
     is kept in memory for the run and is not written to the log.
   - In one-port mode, or if an OBD2 reset is not confirmed, the UI may ask for
     an ignition cycle. Switch the ignition off and on once only when the live
     message asks, keep all cables and the charger connected, and keep the
     window open.
   - A backup is created before files are uploaded. If the backup step fails,
     the install must not proceed; stop if it reports an error.
   - The safety rollback note and the log show what the service tests did;
     `state.test` carries the test history. Do not close the laptop or browser
     during this stage.

### 5.5 Install first verification, install second verification and rollback

Do not confuse the install service tests below with the direct coding
verification in section 5.2. Direct coding has its own up-to-two readback
tests and its own backup restore. The install has two service tests and a
safety rollback.

Install first verification is the first service test in the install task.
After the service is started, the installer polls for the CarPlay service to
become active (current 0.10.0 implementation: up to about 15 seconds). The
install is marked complete if this test passes. The UI shows the service test
as passed and the final "CarPlay installed" state.

Install second verification is automatic and only happens if the first service
test fails. The installer does not wait for another click: it runs a second
service test (current implementation: up to about 10 seconds). If the second
test passes, the install is accepted and the UI notes that the first service
test failed but the automatic second test passed. If both tests fail, the
installer performs an automatic safety rollback using the backup taken before
the upload and reports the failure. The final state is then an error, not
installed.

Read the final result from the UI and log, not from a single progress line.
The test results and history are in `state.test.attempts` and
`state.test.history`; the rollback outcome is in `state.rollback.state` and
`state.rollback.message`. The exact wait times, labels and messages can change
in the final 0.10.0 build; the release notes and the state shown by the
installer are authoritative.

Automatic backup and restore:

- Coding backup: direct coding saves the original coding data before writing.
  The path is shown in the automatic coding panel / Details (`state.direct`).
  This file is the fallback for direct coding and is also needed if the coding
  must be reverted later. It contains the VIN and coding data; keep it private.
- Install backup: before upload, the installer archives the existing
  `/var/local/data/EntryCarPlay` path and service files under
  `/var/local/data/EntryCarPlay-backup/<id>` on the head unit and downloads a
  local copy to `%USERPROFILE%\.f31-carplay-installer\backups\<id>\files.tar`
  with a `manifest.json`. Record the backup id and both paths.
- Automatic restore: the direct coding backup fallback and the install safety
  rollback are automatic. On a failed coding write or verification, the
  installer restores the original coding and CPS from the coding backup and
  verifies the restore; the UI and log state whether the restore was confirmed.
  The install safety rollback restores the saved CarPlay files and service
  state. It does not, by itself, revert the HUTR coding written by direct
  coding.
- Manual rollback: Details > Rollback (or the rollback action) removes the
  CarPlay service and installation files and restores the saved original
  state. It requires access and confirmation. Use it only after reviewing the
  failure.

### 5.6 Success

Success for the automatic attempt means:

- automatic preparation reached hybrid mode active and completed network
  preparation;
- Install CarPlay reached the installed state, the service test passed and
  `state.install.state` is done;
- no safety rollback was triggered;
- the log and final state are saved;
- the post-install checks in section 9 are performed and recorded.

Do not claim real-car success for the whole project from this run alone; the
CarPlay checks in section 9 are separate acceptance items.

## 6. Expected UI states

Exact wording can differ in the final build. Match the meaning and the state.

| Stage | Expected UI |
|---|---|
| Start page | Header "Before you start"; title "What you need"; choice "Automatic (no E-SYS)" and, only in the with-ESYS build, "E-SYS manual (optional)"; without-ESYS shows "Automatic-only build"; "Two ports" / "One port" buttons with a check mark on the current mode; Start button |
| Automatic coding, before start | Coding step shows "Ready to prepare automatically" and a "Run automatic preparation" button if available |
| Automatic coding, running | Spinner and live message from `state.auto`; Start/install buttons locked; Details > Automatic coding shows status running, VIN, HUTR, signature, backup, verification and restore data when known |
| Automatic coding, success | "Hybrid mode is active"; HUTR shown as 01 (Hybrid) where available; Verification / Verification tests rows; backup path present; if the first readback test failed and the second passed: "The second verification test passed after the first failed."; Next button; `prepare.coding` verified in the step wiring |
| Automatic coding, failure | Error note with the cause; if the coding write failed, the error states whether the original coding was restored and verified or the restore could not be confirmed; a "Backup restore: the original coding and CPS were written back and verified." note when restored; "Try automatic preparation again" and "Use E-SYS fallback" links when the restore is confirmed or no write occurred; if the restore is not confirmed, "Restore not confirmed", no retry, only "Open the log"; the coding step stays current and is not reported as hybrid |
| E-SYS fallback | Manual E-SYS warning; three checkpoints (Read Coding Data, set HUTR in local NCD, Save and Code NCD); file path, CAFD, HUTR, candidates, backup and SHA-256 values; "Find E-Sys coding file", "Set HUTR to Hybrid", "Check the coding file again", and "I saved and coded it in E-SYS"; guide and workshop links |
| OBD2 | "OBD2 reachable" with gateway and F028 mode, or a warning; automatic task live message while it is reading |
| Network | Interface selector and tags (link up, LAN interface); 192.0.2.1/24 and 192.0.2.2; port mode note; automatic wait messages |
| Install | Step list with running / done / waiting / error; progress count; root password field only if needed; manual restart note only when the live message asks |
| Verification | Test step running; then passed. If the first test failed but the second passed: message "The first service test failed; the automatic second test passed." |
| Safety rollback | Error state; safety backup note from `state.rollback`; if the rollback script completed, CarPlay is not installed and the log should be reviewed; if the script failed, an explicit warning that the state is uncertain and the backup remains |
| Finish | "Test status"; "Disconnect the laptop"; final "CarPlay is installed" step; the iDrive note (no menu entry in this version) |

Header status pill values: Ready, Running, Password, Error, Installed.

Step wiring in Details must show the backend source for steps confirmed by
`state.steps` (for example `prepare.coding`, `plug.cable`, `connect.network`,
`connect.radio`) and the manual or hand source for steps only a person can
confirm.

## 7. Abort and stop criteria

Stop immediately, record the evidence and do not retry blindly if any of the
following occurs.

Before the first write:

- EXE hash mismatch, wrong version, or self-test does not report `coding=keys`.
- Automatic mode is unavailable or the Start page shows automatic coding
  unavailable.
- F101 does not contain BTLD 00001ABA and CAFD 00000DED, or the gateway is not
  reachable.
- Car is not parked, charger is not connected or is faulty, or cables or
  adapters are not secure.
- Port mode does not match the actual laptop ports/cable setup.
- Any other diagnostic tool is connected or another installer task is running.

During automatic coding:

- A signature check, backup, write or verification error is reported. The
  automatic fallback is expected to restore the original coding and verify it.
  Stop in this run either way. If the UI says the restore could not be
  confirmed, treat the car state as uncertain and go to section 10.3. The
  safety lock also remains after closing and reopening the installer.
- The display does not return after the reset, or the automatic preparation
  wait times out without DLT 3490 / SSH 22.
- Any smoke, burning smell, unusual noise, charger fault or unexpected vehicle
  warning occurs. Switch off safely, disconnect the charger, do not continue.

During the install and tests:

- The pre-install backup fails or is missing.
- The root password is rejected twice; stop rather than guessing.
- A manual ignition cycle is refused or the display does not return.
- Both service tests fail and the safety rollback fails: the car state is
  uncertain. Keep the charger, cables and laptop connected; do not drive; go to
  section 10.3 and escalate.
- The second service test fails and the safety rollback completes: CarPlay is
  not installed. Do not repeat the install until the log has been reviewed.
- Any unexpected UI state, repeated task, unknown error or lost connection.

The owner can abort at any time. A first run is one attempt, not a series of
retries. If in doubt, stop and preserve the log and backups.

## 8. Evidence to capture

Save all items in the evidence folder. Do not delete logs, backups or photos
until acceptance review is complete.

- Photos:
  - charger connection and battery area;
  - OBD2/ENET cable at the OBD2 socket and at the laptop;
  - armrest adapter, USB port and Ethernet cable routing;
  - Start page with mode and port selection;
  - automatic coding panel before, during and after (especially backup path,
    HUTR, VIN and any error);
  - network/radio steps and the install step list;
  - the final verification message, including the automatic second test note
    or any safety rollback note;
  - the final screen, CarPlay screen, iPhone connection and any DTC display.
- Text files:
  - EXE SHA-256, `--version`, `--self-test` output;
  - installer log: copy it from the Log page, or from
    `%USERPROFILE%\.f31-carplay-installer\installer.log`;
  - current installer state from `http://127.0.0.1:<port>/api/state` saved as
    JSON if the browser allows it (for example at the end of the run). Treat it
    as private: it includes the VIN. The direct coding result is in
    `state.direct` (`verified`, `verification`, `verification_attempts`,
    `restored`, `fallback`, VIN and backup path); the install test results and
    history are in `state.test.attempts` and `state.test.history`; the rollback
    outcome is in `state.rollback.state` and `state.rollback.message`;
  - backup manifest (`manifest.json`) and the backup id.
- Identifiers and hashes:
  - VIN (from the car and from the automatic coding panel);
  - coding backup path (`state.direct.backup`) and its SHA-256;
  - install backup id, remote path (`/var/local/data/EntryCarPlay-backup/<id>`)
    and local `files.tar` path, with SHA-256 if practical;
  - if E-SYS fallback is used: original NCD and edited NCD paths, original and
    edited SHA-256 values, CAFD and candidate count;
  - current EXE hash and release note version.
- Car health: DTCs before and after if a scan tool is available; do not clear
  them. Record other warnings, battery voltage and any unusual behavior.
- Functional observations: iPhone model, iOS version, whether CarPlay starts,
  display, touch or iDrive input, audio, microphone, phone call and reconnect.
- Never capture or share the root password. Mask the VIN in any report that
  leaves the owner's private folder.

## 9. Post-install CarPlay checks

Only run these after the install reached the installed state and the service
test passed. Keep the car parked and the charger connected until the checks
are finished.

1. Service state while the laptop is still connected: click "Test status" (or
   open the Finished step). Expect the CarPlay service active and the
   Supervisor started; before an iPhone is connected, "waiting for an iPhone"
   is normal.
2. Click "Disconnect the laptop" when shown. This removes the fixed
   192.0.2.1 address (and the one-port link-local alias) from the laptop.
   Save the log first. The laptop is no longer needed for CarPlay.
3. Remove the USB Ethernet adapter from the armrest data port, pull out its
   Ethernet cable and plug the iPhone into that USB data port with a data
   cable. Keep the charger on.
4. CarPlay checks, each recorded as pass/fail with a photo or note:
   - the iPhone is detected and the CarPlay home screen appears without a
     manual service restart;
   - display output is correct (no black screen, no wrong geometry);
   - touch input and the iDrive controller/buttons work as intended;
   - audio output works (music);
   - microphone and voice input work (Siri or a phone call);
   - a phone call has two-way audio;
   - map/navigation and music apps stay usable;
   - reconnecting after an ignition off/on cycle works and the service is still
     active.
5. The service starts automatically when an iPhone is detected; there is no
   iDrive CarPlay menu entry in this version. That is expected, not a failure.
6. If CarPlay does not start: check the iPhone cable, the USB data port and the
   service state, capture the log, and do not reinstall blindly. Reconnect the
   adapter and laptop only if needed to use Details > Test status or Rollback.
7. Remove the charger only after the checks and when the car is otherwise
   safe to leave.

CarPlay display, touch, audio, microphone, phone calls and iPhone detection are
hardware-only checks. No unit test in this repository can replace them.

## 10. Rollback and recovery path

Use the least invasive action first; preserve the log and backups.

### 10.1 Automatic safety rollback

The install task performs it automatically when both service tests fail. Wait
for the final message. If the rollback script completed, the CarPlay files and
service state were processed by the pre-install backup restore and CarPlay is
not installed. Completion means the script exited with its success marker, not
that every restored file was separately hash-verified; review the rollback log.
The HUTR coding may still be 01; that is separate from the CarPlay file
rollback. Do not drive the car until the final status is clear, but a completed
file rollback with a clear UI is not a reason to repeat the install
immediately.

If the safety rollback fails, the UI says the car state is uncertain and the
backup remains. Go to 10.3.

### 10.2 Manual rollback

- In the installer, open Details > Rollback. Confirm only after the log has
  been reviewed. The action removes the installed CarPlay files/service and
  restores the saved original state; it needs access to the head unit.
- Rollback of the CarPlay install does not restore the coding. The automatic
  direct coding fallback runs only after a failed coding write or verification;
  it is not a user-triggered rollback after a successful coding. Reverting a
  successful HUTR 01 write requires the coding backup and a separate coding
  write. The backup stores raw coding data and CPS, not an E-SYS NCD file.
  0.10.0 does not expose a manual direct-UDS restore action; agree on a
  recovery procedure with the project lead. Do not attempt ad hoc UDS or NCD
  commands.
- E-SYS local NCD (with-ESYS build only): "Restore original NCD" only copies
  the recorded backup over the local NCD file in the CAF folder. E-SYS must
  then reopen and Code NCD the restored file to revert the car. This is not an
  automatic vehicle rollback. The without-ESYS build has no such path.
- If the service still responds and CarPlay works, leaving the hybrid coding in
  place is acceptable for the owner; record it. If the owner wants the factory
  coding restored, plan it separately with a workshop and the coding backup.

### 10.3 If rollback fails or the state is uncertain

- Stop. Do not drive the car. Keep the charger connected if safe, keep the
  armrest adapter and OBD2/ENET connection available, and do not repeatedly
  power-cycle the car.
- Keep the laptop running and the installer window open if possible; copy the
  complete log immediately. Record the install backup id, remote path, local
  `files.tar` path, coding backup path and all error messages.
- Do not clear DTCs. Do not attempt manual shell commands, other exploits or
  code changes on the vehicle.
- Contact the project lead / a BMW coding workshop with the log and the backup
  paths. Decide recovery from the evidence. A workshop with E-SYS can read the
  car's coding and compare HUTR with the coding backup. If the UI reports that
  the direct coding restore could not be confirmed, do not retry coding on your
  own; ask the project lead about a restore procedure from the coding backup.
- The unconfirmed-restore lock is stored as `coding_restore_uncertain.json` in
  the installer data folder (`%USERPROFILE%\.f31-carplay-installer\` on
  Windows). Do not delete it while the coding state is unresolved. Restarting
  the installer does not clear it. Only after a manual car-side check and an
  agreed recovery may the project lead stop the installer and remove that one
  lock file to allow a new automatic attempt.

### 10.4 Laptop cleanup

- Use "Disconnect the laptop" in the final step if available; this removes the
  192.0.2.1/24 address and, in one-port mode, the 203.0.113.253 alias.
- If the installer window is already closed: remove the temporary address
  manually in the laptop network settings (192.0.2.1/24 and, if present,
  203.0.113.253/16 on the adapter). Do not leave the fixed address or the
  default route changed. The installer normally sets only a temporary address.
- Keep the EXE, the log, the local install backup and the coding backup in the
  evidence folder. Do not delete the backup.

## 11. Optional E-SYS manual fallback

Use the **with-ESYS** EXE for this section. The without-ESYS build hides the
E-SYS controls and rejects manual HUTR/E-SYS actions, so it has no manual
fallback.

Use E-SYS manual when the automatic coding path is unavailable (for example a
source build without coding keys), when the owner prefers E-SYS, or after an
automatic coding failure that needs E-SYS review. This path is also untested on
real hardware.

Selection:

- On the Start page, choose "E-SYS manual (optional)" before Start. The Start
  button then does not launch automatic preparation.
- Or, in the coding step while idle, choose "Use E-SYS manual fallback". In
  automatic mode the link is disabled while the task is running.

Procedure in the installer (see [ESYS-HUTR-GUIDE-EN.md](ESYS-HUTR-GUIDE-EN.md) for the full guide):

1. E-SYS target F020, connection via VIN; Expert Mode > Coding > HU_ENTRYNAV >
   Read Coding Data. Confirm CAFD 00000DED and copy the original NCD.
2. In the installer, find the NCD (CAF folder or explicit path), check CAFD,
   HUTR and candidates, then "Set HUTR to Hybrid". This changes only the local
   file; it saves a backup and shows original and edited SHA-256.
3. In E-SYS: Edit NCD or Edit FDL > Save (bootloader 00001ABA if asked) >
   installer "Check the coding file again" (HUTR must stay 01) > Code NCD (or
   Code FDL; never Code Default Values) > installer check again > confirm "I
   saved and coded it in E-SYS". Do not restart the radio before Install.
4. Continue with the network adapter/cable and Install CarPlay. The install
   path, backup, first/second service tests and safety rollback are the same as
   in the automatic path. One-port mode: swap the cable and cycle the ignition
   only when the UI asks. Two-port mode: keep the OBD2/ENET cable connected;
   the OBD2 reset is available.
5. If HUTR is not 01 on the re-scan, or Save/Code NCD fails, stop and restore
   the local NCD; do not confirm success. The installer only edits the local
   NCD, and E-SYS still signs and writes the car's coding.

If E-SYS is not available, the "Copy workshop request" text can be handed to a
BMW coding workshop. The experimental HUTR=0 / FLIC USB stick fallback is a
separate access path, not a substitute for coding and not part of this first
automatic acceptance run. A prepared FLIC file does not override the automatic
path; it must be selected explicitly (or automatic coding must be unavailable).
It remains untested on real hardware and has its own risks. See
[CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md) and
[ESYS-HUTR-GUIDE-EN.md](ESYS-HUTR-GUIDE-EN.md).

## 12. Acceptance record

Fill in one row per item. Keep the evidence references in the private folder.
Do not mark an item passed unless it was observed.

| Item | Expected | Result | Evidence |
|---|---|---|---|
| EXE hash, version, self-test | 0.10.0, hash matches, `coding=keys` | | |
| Read-only OBD2 check | gateway, BTLD 00001ABA, CAFD 00000DED | | |
| Start page mode and port choice | automatic, correct port mode | | |
| Automatic coding | HUTR 01, signature valid, backup path shown, no error | | |
| Direct coding verification | up to two readback tests; result and any second-test note recorded | | |
| Direct coding fallback | if triggered: restore confirmed, or explicit not-confirmed warning | | |
| Automatic network preparation | armrest adapter active, DLT or SSH reachable | | |
| Install click | no install confirmation modal; task starts | | |
| Install backup | backup id, remote and local path present | | |
| First service test | service active, install accepted | | |
| Second service test | only if first failed; automatic; result recorded | | |
| Safety rollback | only if both tests failed; script completion or explicit failure reported | | |
| Final UI state | Installed, or clear error/rollback state | | |
| Post-install: iPhone detection | CarPlay starts by itself | | |
| Post-install: display | correct picture | | |
| Post-install: touch/iDrive | input works | | |
| Post-install: audio | music audio works | | |
| Post-install: microphone | voice/call audio works | | |
| Post-install: reconnect | works after ignition cycle | | |
| DTCs before/after | recorded, not cleared | | |
| Log and backups saved | complete evidence folder | | |

Overall result: PASS / FAIL / STOPPED AT: __________________
Owner: __________________ Date: __________________
Lead review: __________________

The build environment has no physical head unit attached. The next step after
this form is filled is the real-car run, not a code change based on a guess.
