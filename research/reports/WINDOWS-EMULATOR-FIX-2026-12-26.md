# Windows 11 emulator repair and F31 installer 0.7.0 CMD test - 2026-12-26

Follow-up: the VM was later slimmed and reduced to 3 GB / 2 vCPU; the broken
image backup was deleted after evidence was archived. See
[WINDOWS-SLIMMING-2026-12-26.md](WINDOWS-SLIMMING-2026-12-26.md).

All times in this report are UTC unless a local Windows/ZimaOS clock value is
explicitly named (CET = UTC+1 on this host). The emulator was operated on the
ZimaOS host through the ttyd bridge as user Felix91 (docker group, no sudo).
No git commit or push was made. No secret or password is recorded here.

## 1. Result

- The broken Windows 11 image was moved out of the active storage and preserved
  at `/media/HDD-Storage/emulator-data/windows/broken-2026-12-26/`
  (`du -sh`: 7.9G; `data.qcow2` 8,898,936,832 bytes).
- A clean reinstall with Windows 11 Enterprise LTSC Evaluation (German) ran to
  a working desktop with user `dsh` autologged in. Container start to desktop
  took 37m02s (16:21:26 to 16:58:28).
- One configuration fix was required to get past the ISO-download stage:
  `RAM_CHECK: "N"` was added to `apps/windows/docker-compose.yml.tmpl` and the
  app was redeployed with `emu deploy windows --replace`. Guest RAM stayed 4G.
- Reboot verification passed: after `emu stop windows` and
  `emu switch windows`, the VM booted the installed image from the hard disk
  (no ISO present, no Setup error) and reached the `dsh` desktop in under three
  minutes. The emulator was then stopped again.
- The F31 CarPlay Installer 0.7.0 Windows CMD path was tested inside Windows 11:
  - `Start-F31-CarPlay-Installer.cmd --version` -> `F31 CarPlay Installer 0.7.0`
  - Demo server: `/api/health`, `/`, `/api/state`, `POST /api/action`
    (`flic_prepare` and `install` demo flow) all passed.
  - Non-demo server: `/api/health` and `/api/state` passed with real Windows
    environment detection, and `POST /api/action {"action":"flic_prepare"}`
    produced a real FLIC file (`p.mp4`, 21,932 bytes, SHA-256
    `49b7a0c3dc86fbf568f0b5c16a709a8a858b0f05d7a2e5e087861da7c6b5d756`).
- Final state: `dsh-windows`, `dsh-android-emulator` and `dsh-ios-sim` are all
  stopped; no `qemu-system` process remains.

## 2. Original symptom and root cause

State found at 2026-12-26 16:13 UTC:

- `dsh-windows` stopped; active storage contained `data.qcow2` (8,898,936,832
  bytes), `windows.base`, `windows.boot`, `windows.mac`, `windows.rom`,
  `windows.ver`, `windows.vars` and a stale `screen.ppm`.
- `screen.ppm` was converted to
  `reports/windows-emulator-2026-12-26/evidence/broken-setup.png` (original
  host copy preserved as `broken-2026-12-26/screen.ppm`) and shows the German
  Windows Setup dialog:
  "Der Computer wurde unerwartet neu gestartet, oder ein unerwarteter Fehler
  ist aufgetreten. Die Windows-Installation kann nicht fortgesetzt werden."
- Old markers: `windows.base`/`windows.ver`/`windows.mac` from 2026-12-20
  22:35 CET (21:35 UTC), `windows.boot` from 2026-12-21 00:04 CET (23:04 UTC),
  `windows.vars` from 2026-12-26 16:56 CET (15:56 UTC).
- Container log output observed before the reinstall (the old container was
  replaced by `emu deploy --replace`, so these lines are quoted here from the
  pre-redeploy `docker logs` output and were not preserved as a separate file):
  - 2026-12-21 07:47:04 UTC start, 07:47:37 UTC `Received SIGTERM signal,
    sending ACPI shutdown signal...`, Windows did not shut down, QEMU was
    terminated at 07:49:14 UTC, container finished at 07:49:16 UTC. This start
    was only 32 seconds before the stop signal while booting from the disk.
  - 2026-12-26 15:48:16 UTC start; firmware booted `Windows Boot Manager` from
    the disk at 15:48:19 and again at 15:56:15; the Setup error dialog was on
    screen at 15:58; container SIGTERM at 16:03:03, shutdown completed at
    16:04:29 UTC.
- `windows.boot` is written by dockurr's `markWindowsBooted()` when its logs
  confirm a Windows Boot Manager start from the hard disk, which is why the
  broken image was treated as "installed" and booted forever.

Best-supported root cause of the loop: the image's first-boot/OOBE lifecycle
was not completed cleanly. The boot marker was already present at
2026-12-20 23:04 UTC; the subsequent boot recorded in the retained logs was
the 32-second start on 2026-12-21 that ended in a hard QEMU termination after
Windows ignored the ACPI shutdown request. The next recorded boot (2026-12-26
15:48 UTC) fell into the Windows Setup rollback dialog. The image file itself
was checked and is structurally sound:

```
docker run --rm --entrypoint qemu-img \
  -v /media/HDD-Storage/emulator-data/windows/storage:/storage:ro \
  dockurr/windows check -f qcow2 /storage/data.qcow2
```

Output excerpt:

```
Leaked cluster 26693 refcount=1 reference=0
1 leaked clusters were found on the image.
This means waste of disk space, but no harm to data.
128497/1048576 = 12.25% allocated, 9.77% fragmented, 0.00% compressed clusters
Image end offset: 8898936832
```

So qcow2 metadata corruption and btrfs corruption are not supported as the
cause. The internal Windows reason (interrupted OOBE/specialize state versus
another guest-side failure) could not be inspected offline without guest file
system access; the preserved backup allows later forensic work. The original
image was not repaired; it was replaced by a clean reinstall.

Note: the btrfs warning from dockurr ("you are using the BTRFS filesystem for
/storage, this might introduce issues with Windows Setup!") still appears on
every start but did not prevent the clean install or the reboot. No
`DISK_CACHE=writeback`, tiny11 or Windows 10 fallback was needed.

## 3. Second blocker: RAM check after ISO download, and the fix

The first clean start (after moving the broken files aside) used the original
config and failed before QEMU launched:

- Container started 16:16:39 UTC, exited 16:18:46 UTC with exit code 16
  (observed in `docker inspect`/`docker logs` before the container was
  replaced; not archived as a separate file).
- Docker log: `ERROR: Windows 11 requires at least 2.0 GB of RAM, but only
  1.6 GB can be allocated.`
- At that moment the host reported 8,335 MiB available RAM (`free -m`,
  16:19 UTC), and the 5,155,368,960-byte ISO had just finished downloading into
  `/storage/tmp` (host path
  `/media/HDD-Storage/emulator-data/windows/storage/tmp/win11x64-enterprise-ltsc-eval_de.iso`).

Cause in dockurr/windows 6.06 (scripts copied for evidence to
`reports/windows-emulator-2026-12-26/evidence/dockurr-src/`):

- `/run/utils.sh` `getMemoryInfo()` uses the tighter of host available RAM and
  the container cgroup allowance (`memory.max - memory.current`).
- The freshly written 5.15 GB ISO counts as reclaimable page cache in the
  container cgroup, so with `mem_limit: 6g` the cgroup "available" value fell
  to about 2.1 GB even though the host had 8.3 GiB available.
- `checkMemory` for Windows 11 then sets `RAM_MINIMUM=2G`;
  `checkConfiguredMemory` sees `RAM_SIZE=4G` plus reserve above that value,
  switches to `max`, `configureMaxMemory` computes about 1.6 GB, and
  `checkMinimumMemory` exits 16.

Fix (documented dockurr env switch, read in `/run/init.sh` and honored in
`memory.sh`): skip the availability-heuristic check while keeping the 4G guest
size and the 6g container limit.

Config diff (`evidence/config-change.diff`, template
`Projekte/DSH/emulierter-rechner/apps/windows/docker-compose.yml.tmpl`):

```diff
       PROTECT: "Y"
       CPU_CORES: "3"
       RAM_SIZE: "4G"
+      # dockurr counts the downloaded ISO's reclaimable page cache against the
+      # container cgroup and then shrinks RAM_SIZE below the Win11 minimum.
+      # A 4G guest in the 6g limit is fine, so skip the cgroup heuristic.
+      RAM_CHECK: "N"
       DISK_SIZE: "64G"
```

Exact deploy command (ran XX:XX:XX:XX:XX:XX UTC):

```
/workspace/Projekte/DSH/emulierter-rechner/bin/emu deploy windows --replace
```

Verification after redeploy (sanitized container env is in
`evidence/win-container-env-sanitized.txt`):

```
docker exec dsh-windows sh -c 'echo RAM_CHECK=$RAM_CHECK RAM_SIZE=$RAM_SIZE'
RAM_CHECK=N RAM_SIZE=4G
```

The running QEMU command line confirmed `-m 4G`. The container memory limit
remains 6 GiB; no other compose values changed.

ISO reuse: the ISO was NOT reused between attempts. `startInstall()` calls
`cleanupTemp()`, which removes `/storage/tmp` on every start, so the partial
first attempt's ISO was deleted and the 5.15 GB ISO was downloaded again
(16:21:37.811 to 16:23:52.808 = 2m14.997s). The file is removed again by
dockurr after the boot marker is created (`REMOVE=Y`); final storage has no ISO
and no `setup.img`.

## 4. Install timeline (2026-12-26 UTC)

| Time | Event | Evidence |
|---|---|---|
| 16:13:07 | Host state checked; broken Setup screen copied | `evidence/broken-setup.png` |
| 16:16:30 | Broken image + markers moved to `broken-2026-12-26/` | `evidence/brk-*.txt`, `brk-move-time.txt` |
| XX:XX:XX:XX:XX:XX | First clean start, ISO downloaded, exited 16 on RAM check | log excerpt in section 3 |
| XX:XX:XX:XX:XX:XX | Template changed, app redeployed (`--replace`) | `evidence/config-change.diff` |
| 16:21:26.444 | Container start with `RAM_CHECK=N` | `evidence/win-container-all.log` |
| 16:21:27.308 | Requesting Windows 11 LTSC Evaluation, German | same |
| 16:21:37.811 | Downloading ISO (5.15 GB) | same |
| 16:23:52.808 | QEMU boot from DVD (`-m 4G`) | same |
| 16:23:54.700 | UEFI boot `Boot0002` DVD-ROM | same |
| 16:24:03.154 | "Windows started successfully" | same |
| 16:27:11 | Windows Setup: 23% | `evidence/win-04.png` |
| 16:30:45 | Windows Setup: 42% | `evidence/win-05.png` |
| 16:35:01 | Windows Setup: 80% | `evidence/win-06.png` |
| 16:38:15 | Windows Setup: 84% | `evidence/win-07.png` |
| 16:38:47.699 | First disk boot (`Windows Boot Manager` from HD) | `win-container-all.log` |
| 16:43:30 | Second install phase: 42% ("Wird installiert") | `evidence/win-08.png` |
| 16:46:45 | Second install phase: 55% | `evidence/win-09.png` |
| 16:47:33.644 | Second disk boot | `win-container-all.log` |
| 16:51:00 | Second install phase: 100% | `evidence/win-10.png` |
| 16:54:14 | "Dieser Vorgang kann einige Minuten dauern." | `evidence/win-11.png` |
| 16:58:28 | Desktop reached, `dsh` autologged in | `evidence/win-12.png` |
| XX:XX:XX:XX:XX:XX | First `emu stop windows` | section 5 |
| XX:XX:XX:XX:XX:XX | Reboot verification run and final stop | section 5 |

Container start to desktop: 16:21:26 -> 16:58:28 = 37m02s. QEMU launch to
desktop: 16:23:52 -> 16:58:28 = 34m36s. Old host/HDD warning from the image:
no QEMU/ISO/disk change was needed beyond `RAM_CHECK=N`.

## 5. Reboot verification

After the installer tests, the emulator was stopped and started again with the
installed disk, without any ISO:

```
/workspace/Projekte/DSH/emulierter-rechner/bin/emu stop windows
# request 17:07:09, result 17:07:58; container log:
#   17:07:14.762 Received SIGTERM signal, sending ACPI shutdown signal...
#   17:07:57.165 Shutdown completed!
# storage then contained data.qcow2 + windows.boot + windows.* markers;
# ISO and setup.img were removed, windows.boot was created at 17:07 UTC.

/workspace/Projekte/DSH/emulierter-rechner/bin/emu switch windows
# request 17:08:10, returned 17:08:25; container log:
#   17:08:16.205 Starting Windows for Docker v6.06...
#   17:08:18.165 Booting Windows using QEMU v11.1.1...
#   17:08:19.632 BdsDxe: loading Boot0005 "Windows Boot Manager" from HD(...)
#   17:08:19.637 BdsDxe: starting Boot0005 "Windows Boot Manager" from HD(...)
#   17:08:25.119 Windows started successfully...
```

Screenshots of the second boot:

- `evidence/win-reboot1.png` (17:08:51): black boot screen.
- `evidence/win-reboot2.png` (17:10:02): Windows login/welcome screen for user
  `dsh` with "Willkommen" and a spinner.
- `evidence/win-reboot3.png` (17:11:03): Windows desktop with `Shared` shortcut
  and taskbar; no Setup error dialog.

At 17:11:16 `emu stop windows` was issued again: SIGTERM at 17:11:21.497,
`Shutdown completed!` at 17:11:46.579, `emu stop` returned at 17:11:48. Final
container state: `exited`, exit code 143 (normal stop after SIGTERM), no QEMU
process. `emu status` showed android stopped, windows stopped, ios stopped.

Thus a normal reboot boots the installed Windows to the desktop and does not
enter the old Setup error loop.

## 6. Windows-side preparation and helper

The workspace shared folder on the host is
`/media/HDD-Storage/emulator-data/windows/shared`; inside the guest it is
`Z:\` (also exposed as `Shared`). The test ZIP was copied from AirDrop:

```
cp /workspace/AirDrop/F31-CarPlay-Installer.zip \
   /media/HDD-Storage/emulator-data/windows/shared/
sha256sum F31-CarPlay-Installer.zip
# 05ca46a4b1373046eabbb3d37ccf68d67fe5d6bb321188679824539b00999dcc
```

Both host and source hashes matched. Test scripts written into the evidence
folder were copied to the shared folder and run from Windows.

Monitor helper `evidence/win_ctl.py` (copied to `/shared/win_ctl.py`, run from
the host with `docker exec dsh-windows python3 /shared/win_ctl.py ...`):

- connects to QEMU HMP `/storage/monitor.sock` from inside the container;
- `shot <name>`: sends `screendump /storage/<name>.ppm`, copies it to
  `/shared/<name>.ppm`; the host converts with
  `ffmpeg -y -i .../shared/<name>.ppm .../evidence/<name>.png`;
- `key <combo>`: HMP `sendkey`;
- `type <text>`: sends one `sendkey` per character with a documented German
  and US layout map (default `de`, needed because the guest uses de-DE).

Exact input sequence used to open a command prompt and enter the shared drive
(all via the helper):

```
docker exec dsh-windows python3 /shared/win_ctl.py key meta_l-r    # Run dialog
docker exec dsh-windows python3 /shared/win_ctl.py type cmd
docker exec dsh-windows python3 /shared/win_ctl.py key ret          # cmd.exe
docker exec dsh-windows python3 /shared/win_ctl.py type "cd /d Z:"
docker exec dsh-windows python3 /shared/win_ctl.py key ret          # Z:\ prompt
```

Screenshots: `win-13.png` (Run/Ausfuehren dialog), `win-14.png` (command
prompt), `win-15.png` (`cd /d Z:` typed, prompt `Z:\>`). The Run dialog was
used as Administrator; the resulting `cmd.exe` title was "Administrator:
C:\WINDOWS\system32\cmd.exe". No login password was needed because the
unattended install auto-logs in user `dsh`; the password in `windows/.env` was
never typed, printed or written to any log or report.

Guest environment observed by the installer (non-demo `/api/state`):
`system=Windows`, `release=10`, `machine=AMD64`, `sw_version=10.0.26100`,
`python=3.11.9`, `is_admin=true`, hostname `WIN-5GCS4EB9S9T`. Windows `ver`
reported `Microsoft Windows [Version 10.0.26100.1742]`; the desktop watermark
reads "Windows 11 Enterprise LTSC Evaluation" / Build
`26100.ge_release.240331-1435`. PowerShell is 5.1.26100.1591. No Edge or Chrome
binary was found in this LTSC install, so a browser screenshot of the web UI
was not possible; the HTML/API path was verified over HTTP (section 7).

## 7. Installer 0.7.0 CMD tests and outputs

### 7.1 Extraction: Windows tar fails, PowerShell Expand-Archive works

Windows `tar` (`bsdtar` shipped with Windows 11 26100) listed the archive but
failed to extract it. `evidence/zextract.cmd` and its log
`evidence/step2-extract.txt`; failed attempt log in
`evidence/step1-attempt1.txt` / `evidence/windows-logs-run1/step1.txt`:

```
%USERPROFILE% /d Z:
Z:\>zstep1.cmd
```

`step1.txt` contains 258 errors of the form:

```
F31-CarPlay-Installer/LICENSE-GPL-3.0.txt: Can't create
'\\?\Z:\F31-CarPlay-Installer\LICENSE-GPL-3.0.txt': No such file or directory
...
tar: Error exit delayed from previous errors.
tar_rc=1
EXTRACT_FAILED
```

All 258 archive files failed because the ZIP contains no explicit directory
entries (only file paths) and Windows tar did not create the intermediate
directories; the top-level directory was never created. The listing step
(`tar -tf`) itself worked. This is a Windows-specific packaging/UX finding:
either add directory entries to the ZIP or instruct users to use
PowerShell `Expand-Archive`/Explorer.

`zextract.cmd` then ran PowerShell instead:

```
powershell -NoProfile -ExecutionPolicy Bypass -Command
  "$ErrorActionPreference='Stop'; Expand-Archive -LiteralPath
   'F31-CarPlay-Installer.zip' -DestinationPath '.' -Force; Write-Output 'EXPAND_OK'"
```

Result (`evidence/step2-extract.txt`):

```
EXPAND_OK
expand_rc=0
... top level: core.py, dlt.py, elftools, exploit, f31_carplay_installer.py,
    flic.py, obd.py, payload, python, typing_extensions.py, web, windows, wissen
==== bundled python ====
Python 3.11.9
==== Start-F31-CarPlay-Installer.cmd --version ====
F31 CarPlay Installer 0.7.0
version_rc=0
==== VERSION.txt ====
F31 CarPlay Installer 0.7.0
Payload 0.1.0
Build 2026-12-26
```

Selected SHA-256 hashes from the extracted tree (certutil, in step2 log):

- `Start-F31-CarPlay-Installer.cmd`:
  `abefb3f42e6f642938ec2181eeb5a0fdd1a8383ee12e2825de16ccf5e76b157d`
- `python\python.exe`:
  `5f7b89a612c9b8af1d6456cdfcd1dbe5ca630849e79aebced9bee9a6694952ec`

`evidence/extracted-files.txt` lists every extracted path. Screenshots:
`win-16.png` (after failed tar run, prompt back at `Z:\>`), `win-17.png`
(zextract.cmd running), `win-18.png` (after extraction/version), `win-19.png`
(PowerShell test launch), `win-20.png` (test progress), `win-21.png`
(PowerShell output), `win-22.png` (`ZAPI_DONE`, prompt back), `win-23.png`
(after verification).

### 7.2 Demo server and HTTP flow

`zapi.ps1` (evidence copy) was launched from the `Z:\>` prompt:

```
powershell -NoProfile -ExecutionPolicy Bypass -File zapi.ps1
```

It started the server through the real CMD wrapper:

```
cmd.exe /c ""Z:\F31-CarPlay-Installer\Start-F31-CarPlay-Installer.cmd"
  --no-browser --port 18765 --demo"
```

Results (full log `evidence/zapi-run1.txt`; server stdout
`evidence/windows-logs-run1/demo.out.txt`):

- Server stdout: `F31 CarPlay Installer 0.7.0 - DEMO`,
  `Interface: http://127.0.0.1:18765/`, `Press Ctrl+C to stop.`
- `GET /api/health` -> HTTP 200, body `{"ok": true, "version": "0.7.0"}`.
- `GET /` -> HTTP 200, 68,367 bytes HTML (`mentionsF31=True`).
- `GET /api/state` -> `demo=True`, `version=0.7.0`, `payload_ok=True`,
  `flic.prepared=True`, `flic.filename=p.mp4`, `flic.size=233`.
- `POST /api/action {"action":"flic_prepare"}` -> HTTP 202; task finished with
  `task.running=False`, `task.error=""`; FLIC state prepared, SHA-256
  `fc31485a05a10e1ddf3951db84984d609232bfdcac503fffc11eb32a496487fb`, message
  `Demo FLIC placeholder prepared; no FLIC builder was run.`
- `POST /api/action {"action":"install"}` -> HTTP 202; demo install completed
  in about 3 seconds: `install.state=done`, all eight steps done
  (`network`, `access`, `preflight`, `backup`, `upload`, `configure`, `start`,
  `verify`), message `CarPlay installiert (Demo)`. Demo state simulates a macOS
  host (`system=Darwin`, `machine=arm64`) by design.
- Demo server was stopped; no `python.exe` processes remained (verified later
  with `tasklist`).

### 7.3 Non-demo server, health, state, FLIC prepare

`zapi.ps1` started a second server the same way without `--demo`, on port
18766:

```
cmd.exe /c ""Z:\F31-CarPlay-Installer\Start-F31-CarPlay-Installer.cmd"
  --no-browser --port 18766""
```

Results:

- Server stdout: `F31 CarPlay Installer 0.7.0`,
  `Interface: http://127.0.0.1:18766/`, `Press Ctrl+C to stop.`
- `GET /api/health` -> HTTP 200, `{"ok": true, "version": "0.7.0"}`.
- `GET /api/state` -> `demo=False`, `system=Windows`, `machine=AMD64`,
  `python=3.11.9`, `payload_ok=True`, `access.state=unknown`,
  `flic.prepared=False` before the action. Tools detected include the bundled
  `ssh.exe`/`ssh-keygen.exe` under
  `\\host.lan\Data\F31-CarPlay-Installer\windows\openssh\` with
  `OpenSSH_for_Windows_9.5p1, LibreSSL 3.8.2`.
- `POST /api/action {"action":"flic_prepare"}` -> HTTP 202; the task finished
  (no error). Final FLIC state:

```
prepared  = true
path      = %USERPROFILE%\.f31-carplay-installer\flic\p.mp4
filename  = p.mp4
size      = 21932
sha256    = 49b7a0c3dc86fbf568f0b5c16a709a8a858b0f05d7a2e5e087861da7c6b5d756
message   = "FLIC file prepared (p.mp4, exploit=w1-cmd). Play it once from the
             car's media browser. ... Not yet verified on real hardware."
```

- Access state stayed `{"state":"unknown","method":"","root":false,
  "needs_password":false,"dlt_supported":true,"dlt_open":false,
  "ssh_open":false,"error":""}`. No headunit is present in this VM and no
  hardware/OBD/network action was attempted; only the local FLIC build was
  exercised. The non-demo access flow therefore correctly remained unauthenticated.
- The generated file was verified from a second batch file (`zafter.cmd`,
  log `evidence/windows-logs-run1/after.txt`):

```
dir:      26.12.2026  18:04   21.932 p.mp4
certutil: 49b7a0c3dc86fbf568f0b5c16a709a8a858b0f05d7a2e5e087861da7c6b5d756
copy -> f31-logs\real-p.mp4
host sha256sum: 49b7a0c3dc86fbf568f0b5c16a709a8a858b0f05d7a2e5e087861da7c6b5d756
```

  The file is preserved in evidence as `evidence/windows-logs-run1/real-p.mp4`
  and in shared `f31-logs/real-p.mp4`.
- Data directory contents after tests: `backups`, `flic\p.mp4`, `installer.log`,
  `known_hosts`, `logs`, `network`, `ssh\id_rsa`, `ssh\id_rsa.pub`,
  `ssh\hu_host_rsa.pub`, `tmp`. The SSH key pair and host-key pin file were
  generated by the installer as designed. Key contents were not printed or
  copied to the report.
- After `zapi.ps1` completed, `tasklist /FI "IMAGENAME eq python.exe"` reported
  no running `python.exe` tasks; both test servers were stopped.

No browser-based UI screenshot was taken in Windows because the LTSC image has
no installed browser (checks for Edge/Chrome binaries in `zafter.cmd` printed
nothing). The UI backend was verified via `GET /` (68,367 bytes HTML) and all
API calls above.

## 8. Exact commands (host side, for reproducibility)

All host commands were run as:

```
/usr/bin/python3 /workspace/tools/ttyd-exec.py --timeout <seconds> '<command>'
```

Preserve the broken image:

```
S=/media/HDD-Storage/emulator-data/windows/storage
B=/media/HDD-Storage/emulator-data/windows/broken-2026-12-26
mkdir -p "$B"
for f in data.qcow2 windows.base windows.boot windows.mac windows.rom \
         windows.ver windows.vars window.setup.img screen.ppm; do
  if [ -e "$S/$f" ]; then mv -v "$S/$f" "$B/$f"; fi
done
```

Check the image (read-only):

```
docker run --rm --entrypoint qemu-img \
  -v /media/HDD-Storage/emulator-data/windows/storage:/storage:ro \
  dockurr/windows check -f qcow2 /storage/data.qcow2
```

Apply the config fix, redeploy, and start:

```
# edit apps/windows/docker-compose.yml.tmpl: add RAM_CHECK: "N" under RAM_SIZE
/workspace/Projekte/DSH/emulierter-rechner/bin/emu deploy windows --replace
/workspace/Projekte/DSH/emulierter-rechner/bin/emu switch windows
```

Install the monitor helper and take a screenshot:

```
cp /media/HDD-Storage/DeepSeek-Harness/Workspace/reports/windows-emulator-2026-12-26/evidence/win_ctl.py \
   /media/HDD-Storage/emulator-data/windows/shared/win_ctl.py
docker exec dsh-windows python3 /shared/win_ctl.py shot win-04
ffmpeg -loglevel error -y \
  -i /media/HDD-Storage/emulator-data/windows/shared/win-04.ppm \
  /media/HDD-Storage/DeepSeek-Harness/Workspace/reports/windows-emulator-2026-12-26/evidence/win-04.png
```

Input and test scripts (typed at the `Z:\>` prompt in the guest):

```
zstep1.cmd                    # Windows tar extraction attempt (fails)
zextract.cmd                  # PowerShell Expand-Archive + CMD --version
powershell -NoProfile -ExecutionPolicy Bypass -File zapi.ps1
zafter.cmd                    # persist FLIC file and verify cleanup
```

Stop/reboot-test commands:

```
/workspace/Projekte/DSH/emulierter-rechner/bin/emu stop windows
/workspace/Projekte/DSH/emulierter-rechner/bin/emu switch windows
/workspace/Projekte/DSH/emulierter-rechner/bin/emu stop windows
```

Cleanup of shared test artifacts (done after saving evidence):

```
S=/media/HDD-Storage/emulator-data/windows/shared
rm -rf "$S/F31-CarPlay-Installer" "$S/f31-logs/extracted-files.txt"
rm -f "$S"/win-*.ppm "$S"/win-reboot*.ppm "$S"/win_ctl.py \
      "$S"/zstep1.cmd "$S"/zextract.cmd "$S"/zafter.cmd "$S"/zapi.ps1
rm -f /media/HDD-Storage/emulator-data/windows/storage/win-*.ppm
```

The shared folder now contains only `F31-CarPlay-Installer.zip` and
`f31-logs/` (test logs and `real-p.mp4`). The original ZIP in AirDrop was not
modified.

## 9. Final state

- Active Windows storage:
  `/media/HDD-Storage/emulator-data/windows/storage/`
  - `data.qcow2` 9,884,336,128 bytes (clean installed image)
  - `windows.base`, `windows.boot` (created 17:07 UTC), `windows.mac`,
    `windows.rom`, `windows.vars`, `windows.ver`
  - no ISO, no `setup.img`, no screenshot PPMs
- Broken image backup:
  `/media/HDD-Storage/emulator-data/windows/broken-2026-12-26/`
  - `data.qcow2` 8,898,936,832 bytes plus all original markers and
    `screen.ppm` (`du -sh`: 7.9G; about 1.2 TB free on the HDD).
- Containers: `dsh-windows` exited (exited 143 after the final clean stop),
  `dsh-android-emulator` exited 45 h ago, `dsh-ios-sim` exited 44 h ago;
  `emu status` lists all three as stopped. No QEMU process running.
- Host memory at final check: total 15,938 MiB, used 7,707 MiB, available
  8,231 MiB, swap 4,087 / 5,313 MiB; HDD 658 GB used / 1.2 TB available.
- No password or API key is included in this report or in the preserved
  evidence. The raw `docker inspect` JSON was deleted; only a sanitized
  environment/summary (`PASSWORD=<redacted>`, `OPENAI_API_KEY=<redacted>`) is
  kept. A scan of `/workspace/reports` for the Windows password found 0 files.

## 10. Remaining limitations

- No real head unit, no USB Ethernet adapter (DUB-E100/AX88772B), no
  OBD2/ENET interface and no vehicle were present. Real installation,
  SSH/DLT access, OBD2/ECUReset, preflight, upload, service start, CarPlay
  streaming and rollback on the Headunit were NOT tested. Only the Windows CMD
  path, extraction, server startup, health/state APIs, demo flow and local
  FLIC payload generation were exercised.
- In non-demo mode `flic_prepare` succeeds locally (it generates a key pair and
  a 21,932-byte FLIC file), but playing that file in a car and the subsequent
  root stage are explicitly untested on real hardware per the installer's own
  message. `access.state` remains `unknown` with no headunit reachable.
- The Windows test ran in an Administrator command prompt (started from the
  Run dialog, which displayed that the task would be created with
  Administrator rights). The UAC elevation path, PowerShell `Start-Process
  -Verb RunAs` fallback, and Windows network adapter configuration
  (`New-NetIPAddress`) were not exercised in this VM. No network commands were
  sent.
- The demo environment intentionally simulates macOS (`Darwin`/`arm64`); it is
  not evidence about Windows host detection. Real Windows host detection was
  verified in non-demo mode (`Windows`/`AMD64`/Python 3.11.9, bundled OpenSSH
  9.5p1, askpass.exe, UNC payload paths).
- The Windows 11 LTSC image has no Edge or Chrome, so the rendered browser UI
  could not be screenshotted in the guest; only the HTTP HTML response and API
  behaviour were verified.
- The old broken image's exact guest-side failure is not fully proven; see
  section 2. The image is preserved for later inspection.
- dockurr still warns about btrfs on every start. No fallback was applied; the
  clean install and reboot both succeeded on btrfs with `DISK_FMT=qcow2`,
  `DISK_CACHE=none` and `RAM_CHECK=N`.
- `RAM_CHECK=N` bypasses dockurr's cgroup-availability heuristic. The guest
  uses 4G inside a 6g container limit; during this run the host had about
  8.2 GiB available. If other host workloads grow, the 6g limit may need to be
  raised or the host load reduced.

## 11. Evidence index

Base: `/workspace/reports/windows-emulator-2026-12-26/evidence/`

Screenshots (UTC timestamps are in section 4/5; file mtimes are CET):

- `broken-setup.png` - original German Setup error dialog (from old image)
- `win-03.png` - dockurr boot logo
- `win-04.png` ... `win-11.png` - Setup progress / OOBE waiting screens
- `win-12.png` - Windows 11 desktop, user dsh
- `win-13.png` - Run (Ausfuehren) dialog
- `win-14.png` - Administrator cmd.exe
- `win-15.png` - `cd /d Z:` at `Z:\>` prompt
- `win-16.png` - after failed Windows tar extraction
- `win-17.png` - zextract.cmd running
- `win-18.png` - after Expand-Archive and CMD --version
- `win-19.png` - PowerShell test started
- `win-20.png` - API test output
- `win-21.png` - PowerShell output during demo tests
- `win-22.png` - `ZAPI_DONE` and returned `Z:\>` prompt
- `win-23.png` - after verification batch
- `win-reboot1.png` - second boot, early screen (17:08:51)
- `win-reboot2.png` - second boot, login/welcome screen for dsh (17:10:02)
- `win-reboot3.png` - second boot, desktop (17:11:03)

Logs and artifacts:

- `step1-attempt1.txt`, `windows-logs-run1/step1.txt` - Windows tar failure log
- `step2-extract.txt`, `extracted-files.txt` - PowerShell extraction + CMD version
- `zapi-run1.txt`, `windows-logs-run1/zapi.txt` - full HTTP test log (demo + real)
- `windows-logs-run1/demo.out.txt`, `demo.err.txt`, `real.out.txt`,
  `real.err.txt` - server stdout/stderr
- `windows-logs-run1/after.txt` - FLIC file hash, data-dir listing, no python
- `windows-logs-run1/real-p.mp4` - generated FLIC payload (21,932 bytes)
- `win-container-all.log` - full timestamped Docker log (install, stop, reboot,
  final stop)
- `win-container-run1.log` - earlier snapshot of the same log
- `win-container-env-sanitized.txt`, `win-container-summary-sanitized.json` -
  sanitized container environment/config/state
- `config-change.diff`, `docker-compose.yml.tmpl.before` - config change
- `dockurr-src/` - dockurr scripts copied from the container (`install.sh`,
  `disk.sh`, `utils.sh`, `memory.sh` context, `power.sh`, `entry.sh`, ...)
- `host-memory-run1.txt` - host memory and disk snapshot during run 1
- `brk-before-list.txt`, `brk-after-backup-list.txt`, `brk-move-time.txt` -
  broken-storage preservation record
- `win_ctl.py`, `zstep1.cmd`, `zextract.cmd`, `zapi.ps1`, `zafter.cmd` -
  helper and test scripts used inside Windows

Main report: `/workspace/reports/WINDOWS-EMULATOR-FIX-2026-12-26.md`
