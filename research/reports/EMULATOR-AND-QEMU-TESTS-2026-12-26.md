# Emulator, Wine and qemu tests - 2026-12-26

Scope: additional practical tests of installer 0.7.0 and the CarPlay payload
requested after the 0.7.0 release. No real head unit was available. No secret
or private key was captured in this report.

## 1. Windows 11 emulator (server app)

Started with `/workspace/Projekte/DSH/emulierter-rechner/bin/emu switch windows`.
The VM booted, but the screen showed a Windows Setup dialog:

> Der Computer wurde unerwartet neu gestartet, oder ein unerwarteter Fehler ist
> aufgetreten. Die Windows-Installation kann nicht fortgesetzt werden. Klicken
> Sie auf "OK", um den Computer neu zu starten, und fuehren Sie die Installation
> dann erneut aus.

Pressing OK rebooted and returned to the same setup error. The VM never
reached a Windows desktop, so the installer CMD could not be tested inside this
Windows 11 emulator. The failure is in the emulator's Windows installation
state, not in the installer. The emulator was stopped with the QEMU monitor
`quit` command after the test.

Follow-up the same day: the emulator was repaired with a clean Windows install
and `RAM_CHECK=N`, and the CMD was then tested successfully in the real Windows
11 guest. See
[WINDOWS-EMULATOR-FIX-2026-12-26.md](WINDOWS-EMULATOR-FIX-2026-12-26.md).

## 2. Installer CMD under Wine 8.0 (fallback Windows environment)

Host container, Wine 8.0 (`/usr/lib/wine/wine64`), fresh prefix, extracted
0.7.0 ZIP. Tested from a CMD prompt.

- `Start-F31-CarPlay-Installer.cmd --version`:

  ```text
  F31 CarPlay Installer 0.7.0
  ```

- Demo server launched through the same CMD (`--demo --no-browser --port 18791`):
  - `/api/health` returned `{"ok": true, "version": "0.7.0"}`.
  - `/` had `<title>F31 CarPlay Installer`.
  - `/api/state` reported `demo: true`, `flic.prepared: true` and the demo
    placeholder.

- Non-demo server launched through the same CMD (`--no-browser --port 18792`):
  - Environment detected `system: Windows`, Python 3.11.9, bundled
    `ssh.exe`/`ssh-keygen.exe`/`askpass.exe`, OpenSSH_for_Windows_9.5p1.
  - POST `/api/action` with `{"action":"flic_prepare","params":{}}` completed
    (`task.name=flic_prepare`, `progress=100`, no error).
  - FLIC output:
    `C:\users\root\.f31-carplay-installer\flic\p.mp4` (`Z:\tmp\f31-wineprefix\drive_c\users\root\.f31-carplay-installer\flic\p.mp4`),
    21,932 bytes, SHA-256
    `7c88ce8859f4b087aafc105f7ff2f998c346056b5dec5d18435be5b2d6a17057`.
  - `flic.prepared=true`; message reported `exploit=w1-cmd`, restart-on-end
    instruction, adapter swap and the hardware-untested warning.
  - The installer generated its own key with the bundled Windows
    `ssh-keygen.exe` under Wine.

Limits: Wine is not real Windows 10/11. UAC, SmartScreen, the real PowerShell
network stack and a real Windows GUI were not tested. The CMD itself, the
bundled Windows Python and the real FLIC builder path are now exercised under
Wine.

## 3. CarPlay payload under qemu-arm-static

Command form:

```bash
qemu-arm-static -L extract/evfs_root/1608752697/ev_fs \
  installer/payload/en1_carplay <options>
```

Results:

- `--help`: prints the entry_carplay usage and exits 2.
- `--i2c-probe`: starts, prints `800x480 at 30 fps`, probes 0 I2C addresses and
  exits 1. The container has no `/dev/i2c-0` or Apple authentication chip.
- `--stop-after acp --seconds 2`: opens `/dev/i2c-0` and fails with
  `No such file or directory` after retries; exits 1.
- `--display --seconds 2`: reads a screen size (1920x1080 in this container),
  then stops at the same missing `/dev/i2c-0`; exits 1. No CarPlay session and
  no picture are produced. The EntryNav1 display pipeline also needs the
  head unit's `/dev/nvhost-ctrl` and X11/EGL/OMX stack, which qemu does not
  provide.

Conclusion: the ARM CarPlay binary runs under qemu and reaches the Apple
authentication stage, but qemu has no ACP chip, no iPhone/iAP2 link and no
EntryNav1 display hardware. CarPlay itself cannot be verified in qemu; only
startup, screen selection and the expected Apple-auth failure were observed.

## 4. CarPlay logic-only host tests

These tests run on the x86-64 container against faked hardware and do not
verify the real car chain. They are the maximum additional CarPlay test
available on this server without an iPhone, ACP chip or head unit.

- `make -C carplay-en1 test`: `EN1 HAL TEST OK` (display-size parsing and touch
  scaling helpers).
- `make -C references/upstream-entry-carplay test`: `acp: all passed`
  (including ACP chip retry logic against a wrapped/faked I2C device), plus
  NCM, USB descriptor, touch, file-info and panel host tests.
- `sh references/upstream-entry-carplay/tests/info/run.sh`: `INFO TEST OK`
  (AirPlay `/info` response with and without audio).

Internet research on CarPlay test options without a car is in
[CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md](CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md):
Apple's CarPlay Simulator needs a Mac and a real iPhone and tests iPhone apps,
not a head-unit receiver; Linux/PC receivers still need a real iPhone; no
software-only sender or emulator validates our EntryNav 1 payload.
