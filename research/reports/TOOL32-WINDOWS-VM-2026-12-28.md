# Tool32 4.0.3 - workspace bundle and Parallels Windows 11 run (2026-12-28)

## Result

EDIABAS ToolSet 32 (Tool32) 4.0.3, BMW AG, is running from a workspace copy:

- Executable: `tools/bmw-tool32/Tool32.exe`
  (SHA-256 `c1f7db786c5c2df16a17749fdd61756f68f30258a617bd3826f7b9f7cd7ccc3f`)
- VM process path: `\\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\Tool32.exe`
- SGBD: `tools/bmw-tool32/SGBD/entrynav.prg`
  (SHA-256 `8d8cba189b973f0dee8c8b906e1aa86ec376d5152527c4f5895547937fec63fb`,
  copied from the VM's `C:\EDIABAS\ECU\entrynav.prg`; identical hashes)
- VM: pre-existing Parallels "Windows 11", user `$USER`, session 1.
  The VM already had BMW Standard Tools 2.12 (EDIABAS 7.3.0, INPA 5.0.6,
  NCS Expert 4.0.1, WinKFP, Tool32 4.0.3) from the earlier CIC project. No
  new installation under `C:\EDIABAS` or elsewhere outside the workspace was
  made. No E-SYS was installed.
- Tool32 was NOT used for the 26-car test; direct UDS/coding scripts and the
  installer's DLT boot-race were used instead.

## What is in the workspace bundle

`tools/bmw-tool32/`:

| File | Notes |
| --- | --- |
| `Tool32.exe` | 1,044,480 bytes, 2011-11-22; identical to the VM-installed copy |
| `ebas32.exe` | from the earlier CIC `vm-inspect` workspace folder |
| `EDIABAS-EN.chm` | EDIABAS English help |
| `SGBD/entrynav.prg` | EntryNav SGBD (1,876,343 bytes, 2014-07-23) |
| `config/` | copies of VM `EDIABAS.INI`, `TOOL32.ini`, `obd.ini` |
| `EDIABAS.INI`, `TOOL32.ini`, `obd.ini` | workspace copies with `EcuPath`, `SimulationPath`, `TracePath` pointing at this workspace folder (`Z:\Documents\...\bmw-tool32\...`) |
| `entrynav-sgbd-doc.html` | generated SGBD reference (105 jobs; no PRG bytes) |
| `run-tool32.command` | launches the workspace EXE in the VM via `prlctl exec --current-user` |
| `scripts/` | PowerShell Win32 helpers used for menu/click/window diagnostics |
| `evidence/verification.txt` | hashes and live process details |
| `README.md` | launch/use/limits |

### Launch command

```sh
tools/bmw-tool32/run-tool32.command
```

It maps the workspace path to `\\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32`
and starts `Tool32.exe` as the logged-in VM user. The VM's `\\Mac\Home` share
was already present (mapped as `Z:` for the user); no new share was configured.

### Verification

- Process: `Tool32`, SessionId 1, Responding True, MainWindowTitle `Toolset_32`.
- UI screenshot: Tool32 main window, "EDIABAS ToolSet 32", Version 4.0.3,
  BMW AG (`references/tool32-2026-12-28/screen-9.png`).
- The workspace `TOOL32.ini` sets `LANGUAGE=E`; the VM UI shows English.
- `entrynav` / a `.prg` path passed as a command-line argument did **not**
  load the SGBD (empty job area; path argument produced "SGBD, Gruppendatei
  nicht gefunden"). Load it in the GUI via **File -> Load SGBD, Group file**
  (`F3`). The `File` menu was opened via Win32 input in `screen-10.png`; menu
  loading itself was not completed on the car run.
- Interface: copied `EDIABAS.INI` has `Interface =STD:OBD` (prior K+DCAN
  setup). EDIABAS ENET/HSFZ is not configured; Tool32 is offline/ready for an
  interface setup, not yet a working ENET diagnostic tool.

## Computer Use

- Parallels Desktop (`com.parallels.desktop.console`) computer-use access was
  granted in this session; Windows 11 window screenshots work via CUA.
- The standalone `EDIABAS Toolset 32` Windows-app approval timed out earlier;
  using the Parallels Desktop VM window avoids that per-app issue.
- The AX88179B USB Ethernet adapter was initially claimed by the VM; it was
  released to macOS via the Parallels **Devices -> USB & Bluetooth** menu using
  a CUA accessibility invoke (`AX88179B` menu item). After that macOS saw
  `en11` and the car test proceeded.
- Screenshots of the Tool32 setup are under `references/tool32-2026-12-28/`
  (`screen-1`..`screen-10`). They include transient diagnostics (window state,
  File menu, error dialogs for the command-line SGBD attempt).

## Commands used

```sh
# Stage the workspace bundle
cp bmw-cic-carplay/vm-inspect/Tool32.exe tools/bmw-tool32/
cp bmw-cic-carplay/vm-inspect/EDIABAS-EN.chm tools/bmw-tool32/
cp bmw-cic-carplay/vm-inspect/ebas32.exe tools/bmw-tool32/
cp carplay-f31-entrynav/references/ediabasx/entrynav-sgbd-doc.html tools/bmw-tool32/

# Copy SGBD and config from the VM into the workspace via the existing
# \\Mac\Home share (PowerShell in the VM, --current-user)
Copy-Item 'C:\EDIABAS\ECU\entrynav.prg' '\\Mac\Home\Documents\...\tools\bmw-tool32\SGBD\entrynav.prg'
Copy-Item 'C:\EDIABAS\BIN\EDIABAS.INI' '\\Mac\Home\Documents\...\tools\bmw-tool32\config\EDIABAS.INI'
Copy-Item 'C:\EDIABAS\BIN\obd.ini' '\\Mac\Home\Documents\...\tools\bmw-tool32\config\obd.ini'
Copy-Item 'C:\EDIABAS\BIN\TOOL32.ini' '\\Mac\Home\Documents\...\tools\bmw-tool32\config\TOOL32.ini'

# Workspace EDIABAS.INI overrides (Z: is the user's \\Mac\Home mapping)
EcuPath        = Z:\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\SGBD
SimulationPath = Z:\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\SIM
TracePath      = Z:\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\evidence\trace

# Launch from the workspace copy
tools/bmw-tool32/run-tool32.command
```

The in-VM launch command is equivalent to:

```powershell
Stop-Process -Name Tool32 -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 600
Start-Process -FilePath '\\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\Tool32.exe' `
  -WorkingDirectory '\\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32'
```

## Limits / next steps

- Load `entrynav.prg` in Tool32 via File -> Load SGBD, Group file; confirm the
  job list (105 jobs). Loading from the workspace SGBD path or the VM ECU path
  should give the same binary; verify in the GUI.
- Configure the EDIABAS interface for the car connection being used. The
  current `STD:OBD`/`obd.ini` is the earlier K+DCAN setting, not ENET.
  For our 26 car, the working ENET path used direct Python HSFZ/UDS scripts
  (`tools/car26_*.py`), not Tool32; Tool32 was prepared in parallel.
- Do not run write/actuation jobs without a backup and a reviewed plan. The
  current 26-car state and DLT result are in
  `reports/CAR26-ENET-DLT-2026-12-28.md`.
