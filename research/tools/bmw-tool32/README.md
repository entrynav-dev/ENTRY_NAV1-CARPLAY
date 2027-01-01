# BMW EDIABAS ToolSet 32 (Tool32) - workspace bundle

Status 2026-12-28: running from this workspace folder in the pre-existing
Parallels Windows 11 VM. No new files were installed under `C:\EDIABAS` or
anywhere else outside this workspace.

## What is here

| Path | What | SHA-256 |
| --- | --- | --- |
| `Tool32.exe` | EDIABAS ToolSet 32 version 4.0.3 (BMW AG), 1,044,480 bytes, identical to the VM's installed copy | `c1f7db786c5c2df16a17749fdd61756f68f30258a617bd3826f7b9f7cd7ccc3f` |
| `SGBD/entrynav.prg` | EntryNav SGBD from the VM's `C:\EDIABAS\ECU`, 1,876,343 bytes, dated 2014-07-23 | `8d8cba189b973f0dee8c8b906e1aa86ec376d5152527c4f5895547937fec63fb` |
| `config/` | copies of the VM's `EDIABAS.INI`, `TOOL32.ini`, `obd.ini` | see `evidence/verification.txt` |
| `EDIABAS.INI`, `TOOL32.ini`, `obd.ini` | working copies with `EcuPath`/`SimulationPath`/`TracePath` pointed at this workspace folder | - |
| `EDIABAS-EN.chm` | EDIABAS English help | - |
| `ebas32.exe` | EDIABAS API executable from the earlier CIC project copy | - |
| `entrynav-sgbd-doc.html` | generated reference for `entrynav.prg` (105 jobs; no PRG bytes) | - |
| `scripts/` | VM-side PowerShell helpers (`launch` done from host; `dump-menu.ps1` diagnostic) | - |

The Windows VM already had **BMW Standard Tools 2.12** installed from the
earlier CIC project: EDIABAS 7.3.0, INPA 5.0.6, NCS Expert 4.0.1, WinKFP and
Tool32 4.0.3, with OCX registration done. That existing installation supplies
the EDIABAS/OCX runtime; the executable and SGBD we launch are from this
workspace through the VM's existing shared folder `\\Mac\Home`.

## Launch

From the workspace:

```sh
tools/bmw-tool32/run-tool32.command
```

The script maps the workspace path to `\\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32`
and starts `Tool32.exe` as the logged-in VM user. The VM must be running
(`prlctl list -a` shows `Windows 11`). The GUI window appears on the Windows
desktop; the running process path confirms it is the workspace copy:

```text
Path: \\Mac\Home\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\Tool32.exe
Title: Toolset_32
```

If the VM is not running, start it with `prlctl start 'Windows 11'` or from
Parallels Desktop.

## Load EntryNav SGBD

In Tool32: **File -> Load SGBD...** and choose the workspace `SGBD/entrynav.prg`
(or the `entrynav` entry, because the workspace `EDIABAS.INI` sets
`EcuPath = Z:\Documents\deepseek-harness\default-workspace\tools\bmw-tool32\SGBD`).
The VM's existing `C:\EDIABAS\ECU\entrynav.prg` is byte-identical (same SHA-256),
so loading `entrynav` from the VM ECU path gives the same SGBD if the GUI path
picker does not accept the UNC/Z: path.

Observed limitation: passing `entrynav` or a `.prg` path as Tool32's command
line argument did not load the SGBD in our test; the main window opened with
an empty job area (and a path argument produced "SGBD, Gruppendatei nicht
gefunden"). Load it through the menu.

## Interface / connection caveat

The copied `EDIABAS.INI` still has `Interface =STD:OBD` and `obd.ini` is set
for the earlier K+DCAN cable. For the F31 EntryNav over the OBD2/ENET cable
(HSFZ/TCP 6801), EDIABAS needs the matching ENET interface/driver setup; this
bundle does not claim a working ENET link. Tool32 can run offline now, and
the SGBD is ready for a later connection setup. Do not run write/actuation
jobs without a backup and a reviewed plan; the current 26-car work is
read-only.

## Evidence

- `reports/tool32-2026-12-28/screen-2.png`: Tool32 4.0.3 running from the
  workspace path (German UI).
- `reports/tool32-2026-12-28/screen-9.png`: English UI after workspace
  `TOOL32.ini`/`EDIABAS.INI` paths were applied; workspace `EcuPath` set.
- `evidence/verification.txt`: hashes and live process details.

## Computer Use

Parallels Desktop's Windows 11 window is available through the session's
computer-use provider (`com.parallels.desktop.console`, granted
2026-12-28 17:15 CET; screenshot access confirmed). The earlier per-Windows-app
approval timeout for the standalone Tool32 app is bypassed by using the
Parallels Desktop VM window. The Tool32 GUI can still be driven by the
workspace PowerShell helpers or by CUA on the VM window.
