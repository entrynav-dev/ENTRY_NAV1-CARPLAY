# Installer 0.9.0 release notes (27.12.2026)

Version 0.9.0 integrates the new guided installer UI, wires the HUTR
NCD helper into the backend and UI, and removes the old placeholder step
wiring. E-Sys coding automation is deliberately not implemented yet; the
decision options are in
[ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md).

## Artifacts

- `EntryNav1-CarPlay-Installer.exe` (single Windows x64 file)
- `EntryNav1-CarPlay-Installer.zip` (developer/portable bundle)
- `SHA256SUMS-0.9.0.txt` next to the AirDrop copies

The EXE contains the new UI, payload, Windows OpenSSH, FLIC builder assets,
HUTR helper and knowledge base. No Python installation and no side files are
required. It starts the local UI and opens the browser.

## New UI

- One self-contained `web/index.html` (about 4 MB, no external requests) with
  the 3D F31 scene, step-by-step flow, Details, Help and Log.
- Steps advance from real backend state: `obd.ok`, `hutr`, `flic.prepared`,
  network/interface state, `hu.ssh_open`/`dlt_open`, `access.root`,
  `install.state`, `test.done`/`service_active`, and `state.steps` where the
  backend can prove a step. Where no sensor or signal exists (battery charger,
  unplugging OBD, armrest, USB stick copy, iDrive menus), the UI says so and
  requires an explicit confirmation.
- The old `placeholder` fields and the "Placeholder" step-wiring labels are
  gone. Every step lists its real signal in Details > Step wiring.
- The separate post-install "Restart the display" step was removed. Restart
  and boot-race handling run inside the `install` task; the live
  `access.message` asks for a manual ignition cycle only when the backend
  really needs one.
- The `state.esys` progress-bar placeholder was removed. The E-Sys step now
  uses `state.hutr` and the actions `hutr_scan`, `hutr_prepare`,
  `hutr_restore`.

## HUTR and E-Sys

- The UI shows path, modification time, CAFD, version, HUTR value, candidate
  count, backup path and both SHA-256 values. It requires confirmation before
  changing HUTR and warns when more than one candidate exists.
- `hutr_prepare` changes only byte `0x30040B` in the local NCD, after saving a
  backup. It does not send vehicle frames and does not sign or code.
- E-Sys still performs the cryptographically relevant steps: Save (re-sign),
  Code NCD, bootloader 00001ABA selection if asked, then reboot and DLT 3490
  check. After Save, "Check the coding file again" re-scans the NCD.
- `hutr_restore` copies the recorded backup back and keeps a safety copy of
  the replaced file. E-Sys must code again to revert the headunit.
- The UI never claims "coding written" or "SSH active" after HUTR preparation.
- Users without E-Sys can switch to the USB stick/FLIC fallback from the HUTR
  step. The status remains experimental and hardware-gated.
- E-Sys automation was assessed in
  [ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md).
  No safe fully automatic, E-Sys-free single-EXE route is proven today.
  Direct UDS coding is the development target, gated on benchmark tests for
  the coding session, NCD signature and CPS.

## Backend/API

- `state["hutr"]`: `status`, `error`, `message`, `path`, `cafd`, `version`,
  `hutr`, `hutr_text`, `candidates`, `modified`, `backup`,
  `original_sha256`, `edited_sha256`, `scanned_at`, `prepared_at`.
- HTTP `/api/action` accepts an optional `path` string (max 4096 characters)
  for `hutr_scan` and `hutr_prepare`; `hutr_restore` needs no path.
- `state["steps"]` exposes only backend-proven signals. It deliberately does
  not map the edited local NCD to `prepare.esys`.
- Existing install, access, network, OBD2, FLIC, test and rollback behavior is
  unchanged.

## Verification

- `test_hutr.py`: 9 tests, OK.
- `test_installer.py`: 79 tests, OK.
- `test_flic_backend.py`: 22 tests, OK.
- `python3 installer/f31_carplay_installer.py --self-test`:
  `SELF-TEST OK: flic=21932 bytes, hutr=ok`.
- Real Chromium UI run without demo: scan, prepare with dialog, backup/hash
  display, re-scan, restore and Details verified against a synthetic CAFD
  00000DED NCD. Candidate warning and abort were also checked.
- Demo flow in Chromium reaches `install.state=done` and `finish.ready`.
- Frozen EXE under Wine 8.0: `--version` returns 0.9.0, `--self-test` passes,
  demo API and UI served; HUTR scan/prepare/restore and demo install pass.
- Not verified on a physical Windows machine, a real headunit, a real NCD or
  a car. The HUTR/E-Sys flow and all hardware gates remain open.

## EXE build note

The 0.9.0 EXE was rebuilt with PyInstaller 6.22.3 one-file mode using
Windows Python 3.11.9 under Wine 8.0. The application modules are bundled as
Python bytecode; the Cython native compilation and generated junk module from
the 0.8.0 build were not reproduced in this build. The EXE is still a single
self-contained file. The FLIC helper requires `pdb` and `elftools` inside the
frozen runtime; both are now included explicitly.
