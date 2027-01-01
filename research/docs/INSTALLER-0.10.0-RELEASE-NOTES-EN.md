# Installer 0.10.0 release notes (27.12.2026)

Version 0.10.0 turns the installer into a two-click automatic path without
E-SYS: **Start** prepares the car (direct coding over OBD2/ENET, network
preparation), and **Install CarPlay** runs the installation. Version 0.10.0
is shipped as two clearly labeled single-file EXEs: one **with E-SYS**
(automatic path plus optional manual E-SYS fallback) and one **without E-SYS**
(automatic-only). The release adds post-write verification, an
automatic second service test, backup restore/rollback paths, and a durable
safety lock for an unconfirmed coding restore.

> REAL HARDWARE STATUS
> No physical head unit, OBD2/ENET gateway, USB Ethernet adapter or iPhone was
> attached to the build environment. Nothing in 0.10.0 - direct UDS coding,
> readback verification, automatic coding restore, network selection, the
> second service test, automatic safety rollback, the E-SYS HUTR path, the FLIC
> fallback or CarPlay display/audio/touch - has been verified on a real car.
> Mock and unit tests cover software logic only. Follow
> [REAL-HEADUNIT-TEST-0.10.0-EN.md](REAL-HEADUNIT-TEST-0.10.0-EN.md) for the
> first real-car acceptance run.

> POST-RELEASE FIELD RESULT (27.12.2026)
> The first real-car run on a friend's F31 was outside scope: F101 reports
> 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD 3.15.28), not
> the supported 130.026.001 or 130.016.001. The automatic vehicle check only
> validated BTLD 00001ABA and CAFD 00000DED and wrote HUTR 01 anyway. CarPlay
> was not installed; the vehicle remains on HUTR 01; no coding restore lock
> exists. Network preparation failed on 192.0.2.2, but that result is
> overlaid by the unsupported software profile and is not a valid test of the
> supported path. The installer process ended before the authorized restart
> check. Evidence completeness was marked FAIL. Review, open causes and the
> coding-recovery decision are in `reports/FELDTEST-0.10.0-2026-12-27.md`.
> **Release defect:** 0.10.0 does not enforce the supported software profile
> before automatic coding. A software-profile gate is prepared in the source
> tree but is not part of the released 0.10.0 EXE. Do not use 0.10.0 on
> 130.008.003.

## What changed

### Two-click automatic path

- The new Start page ("What you need") offers:
  - hybrid mode: "Automatic (no E-SYS)" or "E-SYS manual (optional)";
  - laptop ports: "Two ports" or "One port".
  The automatic-only EXE hides the E-SYS mode, panel and fallback links and
  rejects manual HUTR/E-SYS actions in the backend. Both variants use the same
  automatic coding, verification, restore and install flow.
- **Click 1, Start:** when automatic mode is available, the UI sends
  `auto_prepare`. The backend waits for the OBD2/ENET gateway, reads F101,
  requires BTLD 00001ABA and CAFD 00000DED, reads and verifies the existing
  NCD, saves a backup, writes HUTR 01 with a fresh signature, verifies the
  write, restarts the head unit and prepares the armrest network.
- The UI follows real backend state (`state.obd`, `state.direct`,
  `state.network`, `state.hu`). It marks `plug.cable` only after the armrest
  interface answers with DLT 3490 or SSH 22.
- **Click 2, Install CarPlay:** starts the install task directly. The old
  separate install confirmation dialog is removed. Backup, upload, configure,
  start, test and rollback remain part of the install task.
- The port selector on the Start page lets the owner choose one-port cable
  swapping or two-port operation before the task starts. Interface and
  port-mode changes are rejected while a task runs.

### Direct coding verification and backup fallback

- `state.direct` now includes `verified`, `verification`,
  `verification_attempts`, `restored` and `fallback`, in addition to the
  existing status, VIN, HUTR, signature and backup fields.
- After CPS commit and reset, coding reconnects on a fresh TCP connection and
  reads back DIDs 0x3000..0x3007 and CPS 0x37FE. Verification requires full
  equality of the written data and CPS, HUTR 01 and a valid NCD signature.
- If the first read-only verification test fails, a second read-only test is
  run once. No write or reset occurs between the two tests.
- If both verification tests fail, or the write sequence fails after the
  backup was saved, the installer writes the original coding and CPS back from
  the saved backup, resets the head unit and verifies the restore. Every write
  still sends CPS only after `31 01 0F 01` succeeds.
- Restore/fallback connection attempts are bounded and retried only for
  connection establishment; the restore write itself is not repeated.
- If the restore cannot be confirmed, the installer reports that the car state
  is uncertain, retains the backup path, locks automatic coding and refuses
  the automatic install. The lock is stored in
  `coding_restore_uncertain.json` in the installer data folder, survives a
  restart, and fails closed if the lock file is corrupt. A manual E-SYS check
  and an agreed recovery are required before the lock is removed.
- The UI shows verification, verification attempts, restore/fallback rows and
  an explicit "Restore not confirmed" state. It hides retry controls and
  disables Install CarPlay while the lock is active.

### Install second service test and safety rollback

- The install task runs the first service test (up to about 15 seconds).
- If it fails, a second service test runs automatically (up to about 10
  seconds) without another click. If the second test passes, the install is
  accepted and `state.test.attempts`/`state.test.history` record both tests.
- If both tests fail, the installer runs the existing rollback script with the
  pre-install backup. The final error reports whether the rollback script
  completed or failed. Rollback completion means the script exited with its
  success marker; it is not a per-file hash verification, so the rollback log
  must be reviewed. If the rollback script fails, the car state is reported as
  uncertain and the backup remains available.
- The automatic rollback does not silently continue, mark the install done or
  hide the coding state. Coding is separate: the install rollback does not
  revert HUTR. Version 0.10.0 does not expose a manual direct-UDS restore
  action; a restore from the coding backup requires an agreed recovery
  procedure.

### Network preparation

- In two-port mode, automatic preparation no longer assumes the first active
  non-OBD interface is the armrest. It sorts candidates by newly appeared,
  link-local, unconfigured and previously selected state, configures one
  candidate, and waits for DLT 3490 or SSH 22. A wrong candidate is restored
  to its previous address before the next interface is tried. The armrest is
  marked ready only after the head unit answers.
- In one-port mode, automatic preparation adds the OBD2/ENET link-local
  address to the single Ethernet interface before OBD discovery if the
  interface has none.
- A second candidate that appears while the install task is waiting is picked
  up by the next candidate round.

### UI, demo, E-SYS and FLIC

- The Start page, tutorial, Details, Help and Log remain a single local HTML
  file. All new UI copy is English.
- Demo mode now starts from a clean pre-install state at the Start page, so the
  automatic two-click flow can be exercised without the car. The E-SYS panel
  and the optional mode switch are available only in the with-ESYS build; the
  without-ESYS build shows an automatic-only Start page.
- The USB stick / FLIC path is explicitly selected. A prepared FLIC file no
  longer overrides the automatic network path; the stick path is auto-selected
  only when automatic coding is unavailable, otherwise the USB-stick links set
  it by hand.
- Switching from E-SYS manual back to automatic no longer starts a write on
  the mode link itself; the owner must press "Run automatic preparation".
- Stale step examples using removed IDs are replaced with `prepare.obd`.
- New English documentation:
  [installer/README.md](../installer/README.md),
  [installer/web/STEPS.md](../installer/web/STEPS.md), and the
  [real-head-unit acceptance plan](REAL-HEADUNIT-TEST-0.10.0-EN.md).

### Build and key handling

- `installer/coding.py` is part of the source bundle and the PyInstaller EXE.
- The two labeled release EXEs are tracked in `dist/` in the private GitHub
  repository and mirrored in `/workspace/AirDrop/`:
  - `EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe`
  - `EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
- Both EXEs embed the private L3/NCD coding keys. The repository must remain
  private. The standalone `coding_keys.json`, the source files and the source
  ZIP do not contain the private exponents; keys load at runtime from
  `F31_CODING_KEYS` or from `coding_keys.json` beside the module. The release
  staging build adds that file at the `_MEIPASS` root; `--self-test` reports
  `coding=keys` only for a keyed build and fails in a frozen EXE without valid
  keys.
- `installer/build_bundle.py --coding-keys` requires `--no-copy` and an
  explicit private `--out` outside the repository and outside
  `/workspace/AirDrop`. The source ZIP in AirDrop is built without that option.
- `installer/build_bundle.py --variant with-esys|without-esys` writes a
  `variant.txt` marker. The frozen EXE reads it; `--version` and `--self-test`
  label the build (`with E-SYS` / `without E-SYS` and `variant=...`). The
  backend rejects HUTR/E-SYS actions in the without-ESYS variant.
- The old unlabeled root `EntryNav1-CarPlay-Installer.exe` was removed; the
  labeled EXEs live under `dist/` and are intentionally tracked because the
  repository is private. The root EXE pattern remains ignored for unlabeled
  local builds.

## Verification

### Automated tests

Run from `installer/` with the development coding keys present:

```text
test_coding.py:        33 tests
test_installer.py:    100 tests
test_hutr.py:           9 tests
test_flic_backend.py:  22 tests
total:                164 tests, OK
```

- `test_coding.py` covers key validation, RSA-1024 signature math, NCD and L3
  re-signing, HSFZ/UDS framing and write sequence, CPS-safety checks, post-write
  full readback verification, the second read-only verification test, automatic
  restore and restore verification, restore-connection retry, rejected
  signature/CPS writes and invalid backups. Without coding keys, the suite
  still passes with one intentionally skipped real-key pin test.
- `test_installer.py` covers the UI asset markers, automatic preparation with
  mocked OBD/coding/network, the single-port link-local step, two-port wrong-NIC
  fallback, the OBD2/ENET vehicle gate, persisted and corrupt safety locks, the
  install second service test, automatic safety rollback success and failure,
  interface/port race rejection, with-ESYS/without-ESYS variant gating, HUTR
  and FLIC integration, HTTP API and demo flow.
- `test_hutr.py` and `test_flic_backend.py` cover the local NCD E-SYS helper
  and the FLIC backend.

### Browser (demo, software only)

Playwright with Chromium 159 headless and WebGL disabled (flat fallback
picture):

- clean demo Start page for both variants, two-port/one-port selector and
  persistence through the local API;
- Start -> automatic preparation -> Install CarPlay -> installed state, with
  no install confirmation dialog;
- with-ESYS: automatic and E-SYS mode choices, E-SYS manual panel with HUTR
  path input, guide link and switch back to automatic; switching mode does not
  itself start a write;
- without-ESYS: no E-SYS mode button, no E-SYS fallback link and no E-SYS
  Details section; the automatic Start -> Install flow still works;
- unconfirmed-restore lock UI: no retry, Install button disabled, explicit
  "Restore not confirmed" text and log link;
- no browser console or page errors.

This is a browser test of the same HTML/backend under Linux, not a head-unit
or Windows rendering test.

### Source self-test

```text
SELF-TEST OK: flic=21932 bytes, hutr=ok, coding=keys, variant=with-esys
SELF-TEST OK: flic=21932 bytes, hutr=ok, coding=keys, variant=without-esys
SELF-TEST OK: flic=21932 bytes, hutr=ok, coding=no-keys, variant=with-esys  (source without keys)
```

### Build verification

Both labeled EXEs were rebuilt with PyInstaller 6.22.3 (one-file, Windows
Python 3.11.9 under Wine 8.0) from private keyed staging bundles. Verified:

- `EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe --version` ->
  `EntryNav 1 CarPlay Installer 0.10.0 (with E-SYS)`
- `EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe --version` ->
  `EntryNav 1 CarPlay Installer 0.10.0 (without E-SYS)`
- Both `--self-test` runs report `SELF-TEST OK ... coding=keys` with the
  matching `variant=with-esys` / `variant=without-esys`.
- Both PyInstaller archives contain the `coding` module, `coding_keys.json`
  and `variant.txt`; the source ZIP contains neither key file nor key
  material.
- Both frozen EXEs under Wine 8.0 started the demo API at version 0.10.0. In
  Chromium Playwright runs, the with-ESYS EXE exposed both modes and the
  without-ESYS EXE exposed only the automatic path; both completed Start ->
  automatic preparation -> Install CarPlay -> installed with no browser
  console/page errors.

The hashes and byte sizes of both EXEs and the source ZIP are published in the
AirDrop notes, not inside this document. A physical Windows 10/11 run,
UAC/SmartScreen and head-unit hardware remain separate gates.

### Real hardware

Not tested. See the acceptance plan. The first real-car run must be performed
with the labeled keyed EXE, the car parked, a charger connected, and the
procedure in [REAL-HEADUNIT-TEST-0.10.0-EN.md](REAL-HEADUNIT-TEST-0.10.0-EN.md).

## Distribution

- Labeled single-file EXEs, tracked in the private GitHub repository under
  `dist/` and mirrored in `/workspace/AirDrop/`:
  - `EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe`
  - `EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
- SHA-256 and sizes for both EXEs and the source ZIP:
  `/workspace/AirDrop/EntryNav1-CarPlay-Installer-0.10.0-NOTES.md`.
- Source ZIP (no coding keys):
  `/workspace/AirDrop/EntryNav1-CarPlay-Installer.zip`.
- The keyed EXEs contain coding key material. The GitHub repository must stay
  private. The standalone `coding_keys.json` and the source ZIP remain
  outside the repository and contain no private exponents.

## Known limits

- No real-car verification and no real iPhone/CarPlay verification. The
  CarPlay payload, display, touch, audio, microphone and reconnect behavior
  remain hardware gates.
- Direct coding, verification, automatic restore and the install rollback are
  proven against the mock HSFZ/UDS server and mocked install steps only. They
  do not prove the ECU accepts the reused CPS, commits the coding persistently
  or survives a reboot; that is a real-car gate.
- An unconfirmed coding restore requires manual review and recovery. The
  installer does not expose a manual direct-UDS restore UI in 0.10.0.
- The without-ESYS EXE has no manual E-SYS fallback. If an automatic coding
  attempt fails and the owner wants the manual E-SYS path, use the with-ESYS
  EXE and follow the acceptance plan.
- Automatic safety rollback completion is based on the rollback script's
  success marker; restored files are not individually hash-verified by the
  installer.
- The Windows EXE is verified under Wine 8.0 only; a physical Windows 10/11
  run, UAC and SmartScreen remain separate checks.
- E-SYS, PSdZData and E-SYS keys are not included. The E-SYS path edits only a
  local NCD file.
- The HUTR=0/FLIC route remains experimental and hardware-untested.
