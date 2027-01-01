# Installer 0.9.1 release notes (27.12.2026)

Version 0.9.1 implements the selected E-SYS route (Option C) with an explicit
guided workflow inside the installer. E-SYS automation is still not included;
E-SYS or a coding workshop performs Read Coding Data, Save and Code NCD.

## What changed

### Guided E-SYS/HUTR workflow

- The HUTR step is now a three-checkpoint guide:
  1. Read coding data in E-SYS (vehicle target F020, HU_ENTRYNAV).
  2. Find the CAFD 00000DED NCD in the installer and set HUTR 00 -> 01 in the
     local file, with backup and SHA-256.
  3. Save and Code NCD in E-SYS (bootloader 00001ABA if asked): Save ->
     re-scan in the installer (HUTR must stay 01) -> Code NCD (or Code FDL,
     depending on version; never Code Default Values) -> re-scan again ->
     confirm in the installer.
- The installer never auto-completes the HUTR step just because a local
  re-scan shows HUTR 01. After the re-scan it asks for an explicit confirmation
  with a dialog that lists Save, Code NCD and the local HUTR result.
- The confirmation button is "I saved and coded it in E-SYS". It does not
  restart the radio. The installer triggers or requests the radio restart
  during `Install CarPlay`.
- The button can appear after the first re-scan (after Save); the guide and
  the confirmation dialog require the second re-scan after Code NCD before
  confirming.
- Removed the old instruction to restart and check DLT 3490 before continuing.
  An early manual restart can make the installer request a second restart;
  the guided flow now avoids it.
- Links in the HUTR step:
  - "Open the step-by-step guide" opens the new in-app help document
    `ESYS-HUTR-GUIDE-EN.md`.
  - "E-SYS manual (PDF)" opens the public E-SYS manual V22.06.
  - "Copy workshop request" copies a complete workshop hand-off text
    (HUTR byte, CAFD, bootloader, adapter IDs, DLT 3490 check).
- The guide covers E-SYS target F020 (not F030 and not `_DIRECT`), Edit NCD /
  Edit FDL, Save with bootloader 00001ABA, Code NCD, backup/restore,
  troubleshooting and the workshop path.

### Ethernet port mode guidance

- The OBD2 step, HUTR step, network step and Details view show the selected
  laptop setup and offer a "Only one Ethernet port?" / "Use two Ethernet
  ports" switch.
- Single-port mode: after E-SYS coding, unplug the OBD2/ENET cable and use
  that port for the armrest adapter. The installer adds the OBD2 link-local
  address itself, sends no OBD2 reset, and asks for an ignition cycle.
- Two-port mode: keep the OBD2/ENET cable connected on its own interface
  (169.254.x.x link-local) and use a second Ethernet port for the armrest
  adapter. The installer can restart the radio by OBD2 reset.
- The "Unplug the OBD2 cable" step is now shown only in single-port mode.
- The Install dialog and live access guidance are mode-aware.

### Documentation

- New guide: `docs/ESYS-HUTR-GUIDE-EN.md`.
- Release notes 0.9.0 remain as history.
- `installer/web/STEPS.md` documents the guided step, the explicit
  confirmation and the mode-dependent flow.

## Verification

- `test_hutr.py`: 9 tests, OK.
- `test_installer.py`: 79 tests, OK.
- `test_flic_backend.py`: 22 tests, OK.
- `python3 installer/f31_carplay_installer.py --self-test`:
  `SELF-TEST OK: flic=21932 bytes, hutr=ok`.
- Chromium test against a synthetic CAFD 00000DED NCD:
  scan, prepare with dialog, backup/hash, re-scan, E-SYS confirmation dialog,
  guide link, mode switch, and Start/Next behavior.
- The frozen EXE under Wine 8.0: `--version`, `--self-test`, demo API/UI,
  HUTR actions and demo install.
- Not verified on real hardware: HUTR/E-SYS coding, Code NCD, DLT 3490 on the
  car, CarPlay display/audio/touch.

## Build note

The 0.9.1 EXE is a single self-contained file built with PyInstaller 6.22.3
(one-file, Windows Python 3.11.9 under Wine 8.0). The Cython native
compilation from 0.8.0 is not part of this build; the application modules are
bundled as Python bytecode.
