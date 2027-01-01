# EntryNav 1 CarPlay Installer: standalone Windows EXE

Date: 2026-12-26

> Note 27.12.2026: This document describes the 0.8.0 build. The 0.9.0 build
> with the new UI and HUTR helper is documented in
> [INSTALLER-0.9.0-RELEASE-NOTES-EN.md](INSTALLER-0.9.0-RELEASE-NOTES-EN.md).
> The 0.9.0 rebuild uses PyInstaller one-file with Python bytecode; the
> Cython native compilation and junk module described below were not carried
> over into that build.

## Artifact

- File: `EntryNav1-CarPlay-Installer.exe` (one file, Windows x64 console program)
- Size: about 17 MB
- SHA-256: the final hash is reported with the release/AirDrop copy (the document is embedded in the EXE, so a fixed self-hash cannot be stored inside it).
- Source version: 0.8.0

The EXE contains everything the ZIP bundle contains: web interface, payload,
Windows OpenSSH and askpass, FLIC builder assets (canonical `vmostAuxInUSB`,
builder scripts, public recovery key), and the knowledge documents. It does not
require a Python installation, the ZIP, or any side files.

## Usage

1. Copy only the EXE to the Windows laptop and double-click it.
2. The installer starts the local web UI and opens the browser. The console
   shows the local URL and `Press Ctrl+C to stop`.
3. Commands such as `--demo`, `--no-browser`, `--port`, `--data-dir`,
   `--self-test` and `--version` work the same as in the ZIP launcher.
4. `--self-test` checks the embedded assets and builds a real FLIC payload with
   the public recovery key; it does not touch the car.

## Reverse-engineering protection

- The main Python modules (`core`, `dlt`, `obd`, `flic`, the HTTP/UI entry and
  the junk module) are compiled to native Windows `.pyd` files with Cython
  3.3.2 and linked against the Windows Python 3.11.9 runtime. The EXE does not
  ship readable `.py` files for those modules.
- The EXE is built with PyInstaller 6.22.3 in one-file mode.
- A build-time generated `junk` module adds 18 random dead functions, random
  strings and a never-taken branch. The entry module imports it and the
  functions are referenced from a branch controlled by a random environment
  variable that is not normally set.
- This is native compilation plus junk-code noise, not a commercial
  anti-debug/VM protector. A determined analyst can unpack a one-file
  PyInstaller EXE and disassemble or dump native modules at runtime. The goal
  is to stop casual extraction and make copying impractical without a
  substantial reverse-engineering effort.

## Build method that produced this file

The build was done in the Linux build container, not on a physical Windows
machine:

1. Windows Python 3.11.9 (full NuGet distribution, headers and import libraries)
   was run under Wine 8.0.
2. `core.py`, `dlt.py`, `obd.py`, `flic.py`, the entry script and the generated
   `junk.py` were translated with Cython 3.3.2 and cross-compiled with
   `x86_64-w64-mingw32-gcc` 12.2 to `*.cp311-win_amd64.pyd`.
3. A staging tree was assembled (web, payload, docs, FLIC assets, Windows
   OpenSSH, pyd modules).
4. PyInstaller 6.22.3 built the one-file EXE under Wine with the hidden stdlib
   imports needed by the extension modules and the embedded FLIC scripts.
5. The frozen EXE dispatches embedded FLIC helper scripts through its own
   `--internal-script` mode; the outer app and the nested builder use the same
   executable.

## Verification performed

- `--version` -> `EntryNav 1 CarPlay Installer 0.8.0`.
- `--self-test` -> `SELF-TEST OK: flic=21932 bytes` under Wine; this runs the
  embedded FLIC builder through the frozen internal-script path.
- `--demo --no-browser` under Wine: HTTP UI loaded, `/api/state` returned
  version 0.8.0, payload OK; `/api/action` install completed with state `done`.
- The standalone EXE has not been run on a physical Windows 10/11 machine in
  this step. The Windows build and the smoke tests ran under Wine.

## Known limits

- Windows x64 only. There is no single-file macOS or Linux build in this step.
- The EXE still requires the usual two USB Ethernet adapters and the in-car
  USB step for the HUTR=0 fallback. It does not automate the car's media
  browser.
- SmartScreen or antivirus may warn because the EXE is unsigned and built with
  PyInstaller; that is expected for a new unsigned binary.
- Real-car verification of the 0.8.0 installer and the FLIC path remains open.
