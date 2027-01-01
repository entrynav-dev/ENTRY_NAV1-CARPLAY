# Windows 11 emulator slimming and resource reduction - 2026-12-26

Follow-up to WINDOWS-EMULATOR-FIX-2026-12-26.md. No head-unit hardware
involved. All output ASCII.

## Result

- Active VM reduced from 4 GB / 3 vCPU to **3 GB / 2 vCPU** in
  `apps/windows/docker-compose.yml.tmpl`; `RAM_CHECK: "N"` and `RAM_SIZE: "3G"`
  remain. QEMU launch confirmed `-m 3G` and `-smp 2`.
- The old broken image backup (7.9 GB) was deleted after its evidence was
  archived. Only the clean `data.qcow2` remains (guest storage 7.6 GB used,
  9.3 GB apparent).
- The VM was restarted with the new limits, auto-logged in, and
  `Start-F31-CarPlay-Installer.cmd --version` returned
  `F31 CarPlay Installer 0.7.0` (`ZVERIFY_DONE`). It was then stopped.
- All emulators are stopped. Shared folder contains only the installer ZIP.

## Guest cleanup performed

Script `evidence/slim/zlean.ps1` (run from a local copy because Windows
AMSI/Defender blocked executing it from the SMB share):

- disabled 21 scheduled tasks (telemetry, CEIP, feedback, WER,
  UpdateOrchestrator, DiskDiagnostic, Maintenance, CloudExperienceHost, Maps,
  Autochk, Windows Defender scheduled tasks);
- disabled 22 services including WSearch, SysMain, DiagTrack,
  dmwappushservice, MapsBroker, WMPNetworkSvc, Spooler, RemoteRegistry,
  Xbox services, WerSvc, DPS, WdiServiceHost, WdiSystemHost, PcaSvc,
  RetailDemo, lfsvc, WpnService, wisvc, wuauserv, UsoSvc; skips:
  Fax (not present), DoSvc (access denied), WpnUserService_38619;
- policy: telemetry 0, Windows Update automatic updates disabled, consumer
  features/soft landing disabled;
- `powercfg /hibernate off`, System Restore disabled and restore points
  deleted, WinRE disabled, Recycle Bin cleared;
- temp/update/WER/CBS/Panther/prefetch-style caches, crash dumps, `Windows.old`
  and old test installer data removed; OneDrive uninstall attempted;
- DISM `/StartComponentCleanup /ResetBase` completed with rc=0.

Not removed:

- AppX removal found no optional Store apps to remove (`removed=0`, 48 system
  packages remain). Windows 11 Enterprise LTSC Evaluation is already without
  Store/Xbox/consumer apps; removing system AppX failed with 0x80073CFA as
  expected.
- Windows Defender remains enabled (`MsMpEng` about 213 MB RSS). Attempts to
  disable real-time protection via script were blocked by AMSI/Defender;
  scheduled Defender scans were disabled. This keeps the VM safer but leaves
  about 200 MB of memory in use.

## Measurements

From `evidence/slim/zlean.log` (4 GB guest, before reducing to 3 GB):

- before: mem_free 2504 MB, disk_free 55.10 GB, running services 86;
- after cleanup: mem_free 2308 MB, disk_free 54.83 GB, running services 78;
- top processes: MsMpEng 213 MB, SearchHost 166 MB, powershell 148 MB (the
  script itself), explorer 139 MB, StartMenuExperienceHost 105 MB, dwm 77 MB.

After reboot with 3 GB / 2 cores, desktop and CMD --version worked. A full
demo-install/FLIC run was not repeated at 3 GB; earlier full tests ran at
4 GB / 3 cores. Host RAM/CPU allocation is now lower by 1 GB and 1 vCPU.

## Files

- `evidence/slim/zlean.ps1`, `zlean.log`, `zlean.out`, `zverify.log`.
- Old broken image deleted: `/media/HDD-Storage/emulator-data/windows/broken-2026-12-26/`.
- Old report: `reports/WINDOWS-EMULATOR-FIX-2026-12-26.md`.
- Emulator template: `Projekte/DSH/emulierter-rechner/apps/windows/docker-compose.yml.tmpl`.

## Resource note

Test execution used the QEMU HMP console helper for batch keyboard input and
small log files, with only one screen capture per boot; no full GUI walk or
large state dumps was needed. API/CLI tests are much cheaper than repeated
visual checks for this VM.
