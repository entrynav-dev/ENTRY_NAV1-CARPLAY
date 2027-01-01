# EntryNav1 SSH unlock

> ## ⚠ IMPORTANT — update the head unit first
> **The head unit must first be fully updated to the latest I-Step using the latest matching
> PSdZData** (for example with E-Sys/ISTA) **before this tool can be used.** Only after that
> update is complete should you select that same latest PSdZData in SSH Exploiter and use the
> patch/unlock. If the HU's BTLD or SWFL_00002465 versions do not match the selected PSdZData,
> the tool refuses the patch. This tool is not a replacement for the I-Step / PSdZData update.

**Windows downloads:** [GitHub Release v1.0.0](https://github.com/BimmerSLO/entrynav1/releases/tag/v1.0.0)
— SSH Exploiter, both ZIP packages, launchers and SHA-256 checksums.

SSH-enable tooling for the first-generation BMW/MINI **EntryNav1** (`HU_ENTRYNAV`,
ARMv7 Linux, software 130.026.001). The repository contains:

- a **Tkinter desktop application** (read gateway/HU, VIN, full SVK inventory, patchability check, full unlock);
- **SSH Exploiter** — a PSdZData-driven app: pick PSdZData, read the HU, auto-derive L3/L4 keys,
  verify the PSdZData BTLD/SWFL match, verify the root password against the EVFS crypt hash, then patch and unlock;
- the original command-line tools;
- an offline EVFS **builder for all three PSdZData `swfl_00002465` versions**.

No BMW firmware, L3/L4 keys, passwords, VINs or other private data are in this repository.
The original GUI reads keys/passwords from a local `entrynav1.ini` which is in `.gitignore`.
SSH Exploiter derives L3/L4 from your selected PSdZData at runtime and reads the root password
hash from the stock EVFS; it stores no key or password file.

> **Status and risk.** The 130_026_001 profile and the full procedure were executed manually on
> our bench unit on 2026-12-29. The 010_006_019 and 130_016_001 patches are built offline and
> hash-verified but have **not been flashed on a unit**. The new CLI/GUI wrapper has not yet
> been run end-to-end on a live HU (it was offline when this release was prepared). This is
> not a supported BMW procedure. Use only on your own bench hardware, with a tested E‑Sys /
> stock-SWFL recovery path and stable power.

## Supported EVFS versions

All three `swfl_00002465` versions present in our PSdZData tree are handled. The builder selects
the profile from the SHA-256 of the stock SWFL you supply.

| EVFS version | debug manager | stock SHA-256 | patched SWFL SHA-256 | status |
|---|---|---|---|---|
| `010_006_019` | `debug_mode_manager-3.5.0` | `85163e65…222227` | `f18c8bb9…de18b6` | offline-built, not flashed |
| `130_016_001` | `debug_mode_manager-3.9.0` | `7c822251…8f92023` | `bcdc06fb…0f6dd870` | offline-built, not flashed |
| `130_026_001` | `debug_mode_manager-3.9.0` | `6ed24c48…ae233eb7` | `a44b39fb…0d82e7d5` | bench-verified path |

Full hashes are in [docs/PATCH_REPORT.md](docs/PATCH_REPORT.md).
The EVFS number is `SWFL_00002465`; BTLD must be `00001ABA` (the tested unit is 130.026.001).

Two version-specific details:

- **3.5.0** needs the equivalent return stub `mov r0,#0; mov pc,lr` rather than
  `mov r0,#0; bx lr`, because its LZO block + 2040-byte aligned slot has zero spare bytes.
- **130_016_001** needs LZMA preset 7 (16 MiB dictionary) to fit the fixed 30,241,120-byte
  stream slot; default 8 MiB dictionary is slightly too large. It is a valid standard LZMA
  stream and round-trips, but that version has not been booted on hardware yet.

## SSH Exploiter — automatic PSdZData-driven unlock

**`ssh_exploiter.py`** is a separate GUI with one PSdZData-driven flow:

0. **Prerequisite:** update the HU to the **latest I-Step** with the latest matching **PSdZData**
   first. This tool is only used after that update, on a HU whose software is already up to date.
1. **Select the PSdZData folder** (Browse…). It scans `security/` and the
   `swe/swfl/swfl_00002465.bin.*` / `swe/btld/btld_00001aba.bin.*` files.
2. **Connect & read HU** auto-discovers the gateway over UDP 6811 and reads VIN, IP,
   SSH state and the complete SVK inventory.
3. It compares the HU's **BTLD 00001ABA** and **SWFL_00002465** versions with the files in the
   selected PSdZData (including the stock SWFL SHA profile check).
4. It **automatically derives both the L3 and L4 RSA keys** for the HU's BTLD from
   `security/sec_auth_l3.xml` / `sec_auth_l4.xml` + `sec_security.lic` +
   `sec_keyreference.xml` and the E-Sys logo passphrase. There are no key files to select.
   The E-Sys `resource.jar` containing `bmw_logo.png` / `bmw_mini_logo.png` is searched
   automatically under `C:\EC-APPS\E-Sys*\lib\PsdZ\resource.jar`. If yours is elsewhere, set
   `SSH_EXPLOITER_RESOURCE_JAR` to the `resource.jar` path.
5. **The only text the user enters is the SSH root password.** It is checked against the
   root hash found in the selected stock EVFS: **DES crypt** (13-character hash) on the
   130_x builds; the older 010 build uses MD5-crypt and is handled as well. A wrong password
   aborts before any patch or flash.
6. Only when versions match, both keys are derived and the password matches does the
   **Patch SWFL and unlock SSH…** button enable the existing full unlock procedure.

Run from source:

```powershell
python -m pip install -r requirements.txt
python ssh_exploiter.py
# optionally prefill the path:
python ssh_exploiter.py --psdzdata C:\Data\psdzdata
```

Build its windowed EXE:

```powershell
python build_exe.py --app exploiter
```

This creates `dist\SSH_Exploiter.exe` and `dist\Run_SSH_Exploiter.cmd`. Use the `.cmd`
launcher for the same local-TEMP reason as the other EXE. No `entrynav1.ini` is needed here:
SSH Exploiter has no INI and asks only for PSdZData plus the password.

![SSH Exploiter preview](docs/images/ssh_exploiter_preview.png)

Offline checks with the real PSdZData confirm the three SWFL versions, exact L3/L4 key
derivation, shadow-hash extraction and DES password verification. The live Connect/Read HU
path could not be re-tested because the bench HU was offline; the HU inventory screen was
smoke-tested with synthetic SVK data.

Offline diagnostic (works without a HU):

```powershell
python ssh_exploiter.py --self-test --psdzdata C:\Data\psdzdata
# optional: set SSH_EXPLOITER_SELF_TEST_PASSWORD to also verify the DES password check
```

## Quick start — GUI

Requirements: Python 3.10+, `python-lzo`, Windows with PuTTY `plink.exe`/`pscp.exe`, and
OpenSSH `ssh-keyscan`/`ssh-keygen` (or a pinned `hostkey_sha256` in the INI).

```powershell
cd entrynav1-ssh-unlock
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

copy entrynav1.example.ini entrynav1.ini
notepad entrynav1.ini      # fill in your own stock SWFL, L3/L4 keys, SSH password
.venv\Scripts\python entrynav1_ssh_unlock_gui.py
```

The GUI:

1. reads `entrynav1.ini` (or use **Choose INI…**);
2. **Read HU** connects to the gateway/HU and reads VIN, IP, SVK (every BTLD/SWFL entry);
3. displays whether the HU's `SWFL_00002465` version is in the patch table and whether the
   configured stock SWFL matches it;
4. enables **Full SSH unlock…** only when everything matches and TCP 22 is closed;
5. runs the procedure in a background thread and streams the full log. Do not disconnect
   power/ENET during the ~21-minute transfer.

![GUI preview](docs/images/gui_preview.png)

### Build a Windows EXE (optional)

The GUI can be packaged as a single windowed EXE with Tkinter and python-lzo bundled:

```powershell
python -m pip install -r requirements-build.txt
python build_exe.py
```

Output: `dist\EntryNav1_SSH_Unlock.exe`, `dist\entrynav1.example.ini`, and
`dist\Run_EntryNav1_SSH_Unlock.cmd`.

**Start the app with `dist\Run_EntryNav1_SSH_Unlock.cmd`, not directly with the EXE.**
This launcher sets TEMP/TMP to a local `_temp` folder beside the EXE. On our Windows
environment the PyInstaller one-file bootloader could not create its temporary directory
under the normal TEMP path (`Could not create temporary directory!`); the launcher fixes it.

The **real `entrynav1.ini` is not bundled**: copy your local `entrynav1.ini` next to the
EXE (the local build already has it in `dist\`), or select it with **Choose INI…**. The stock
SWFL is also external (its path comes from the INI). `python build_exe.py --console` makes a
console build for debugging.

### What the GUI checks before enabling unlock

- gateway and HU respond; VIN shown (UDS DID F190, gateway discovery fallback)
- BTLD is `00001ABA`; EVFS is `SWFL_00002465` with a supported version
- the configured stock SWFL SHA-256 selects the same version as the HU
- an L3 key for the HU's BTLD is configured; L4 is loaded and displayed if present (not used
  by the unlock sequence)
- SSH password is configured and TCP 22 is not already open

## INI configuration

Copy [`entrynav1.example.ini`](entrynav1.example.ini) to `entrynav1.ini` (ignored by Git).
The real file may contain secrets; never commit it.

The INI can hold **key paths**:

```ini
[keys]
l3_00001ABA = keys/l3_00001ABA.py
l4_00001ABA = keys/l4_00001ABA.py
```

or **inline numeric key values** (same names `N`, `D`, `E`, `MODLEN`), which override paths:

```ini
[L3_00001ABA]
N = 0x...
D = 0x...
E = 65537
MODLEN = 256

[L4_00001ABA]
N = 0x...
D = 0x...
E = 65537
MODLEN = 256
```

Other INI fields: `gateway`, `tester_address`, `stock_swfl`, optional `f15a`, `work_dir`,
`timeout`, timeouts, `[ssh] username/password/hostkey_sha256/plink/pscp`.
Relative paths resolve from the INI file's folder.

## CLI

```powershell
# offline: build the correct patched SWFL for whichever stock version you give it
python entrynav1_ssh_unlock.py build `
    C:\Data\psdzdata\swe\swfl\swfl_00002465.bin.130_026_001 `
    .\swfl_00002465_patched.bin

# read-only preflight (shows VIN, SVK, EVFS version, patchability, SSH state)
python entrynav1_ssh_unlock.py preflight --gateway 203.0.113.86

# full unlock; it builds automatically from the supplied stock SWFL
python entrynav1_ssh_unlock.py unlock `
    --gateway 203.0.113.86 `
    --stock-swfl C:\Data\psdzdata\swe\swfl\swfl_00002465.bin.130_026_001 `
    --l3-key .\private\l3_00001ABA.py

# emergency recovery: reflash the stock EVFS over UDS
python entrynav1_ssh_unlock.py restore ... --stock-swfl ... --l3-key ...
```

`unlock` prompts for the SSH password before flashing if it is not in
`ENTRYNAV1_SSH_PASSWORD`/`--password-file`. It stops if TCP 22 is already open. Other
subcommands: `root-window` to resume at an existing SSH window.

## Offline tests

```powershell
$env:ENTRYNAV1_STOCK_SWFL_DIR = 'C:\Data\psdzdata\swe\swfl'
python -m unittest discover -s tests -v
```

The builder tests read the three stock SWFL files from that directory and verify their expected
patched hashes. Without the environment variable those tests are skipped; INI and inventory
parser tests still run.

## How the unlock works

1. Build a patched EVFS from your own stock SWFL: put `mov r0,#0` at the start of
   `DebugModeManager::check_debug_mode()` in the EVFS `/bin/debug_mode_manager-*`, so the
   temporary boot selects the Linux-debug branch and starts `sshd`.
2. Flash the patched EVFS over UDS (session 02 + L3 SecurityAccess + F15A + erase +
   three RequestDownload segments + CheckMemory + reset). CheckMemory returns `01` for the
   patched image by design (stock SWE descriptor).
3. Catch the brief root SSH window. Download the patched debug manager, reverse its 8 bytes,
   verify its original SHA-256, upload it and restore `/bin/debug_mode_manager-*` in place.
4. Write `/var/opt/firewall/switch` = two bytes `04 86` (valid debug value; mode 0644) into
   the separate `/var` ext4 partition.
5. Reboot. Stock EVFS + stock debug manager read the switch, choose debug mode, start
   `sshd`, and FIS stays valid. The original file on the tested unit was 29,052 bytes.

The exact stock-switch test: `0x0486 % 0x269 == 0x21D` -> debug branch.

## Files

| File | What it is |
|---|---|
| `entrynav1_ssh_unlock_gui.py` | Tkinter application. |
| `ssh_exploiter.py` | SSH Exploiter GUI: PSdZData picker, HU/SVK read, auto key search, password-gated patch/unlock. |
| `entrynav1_psdzdata.py` | PSdZData scan, logo/session-key derivation of L3+L4, EVFS shadow hash + crypt verify. |
| `entrynav1_ssh_unlock.py` | CLI + shared unlock/inspect core. |
| `entrynav1_evfs_patch.py` | EVFS profile table and offline patched-SWFL builder (3 versions). |
| `entrynav1_uds.py` | HSFZ/UDS transport, SVK, VIN (F190), L3 auth, flash-prep. |
| `entrynav1_config.py` | INI reader for connection, SSH and inline/path L3/L4 keys. |
| `entrynav1.example.ini` | Template only; copy to `entrynav1.ini`. |
| `build_exe.py`, `requirements-build.txt` | Optional PyInstaller one-file windowed EXE build (`--app unlock` default, or `--app exploiter`). |
| `docs/TECHNICAL.md`, `docs/PATCH_REPORT.md`, `docs/RESULTS.md` | Protocol details and verified results. |

## Safety / secrets

- `.gitignore` excludes `entrynav1.ini`, key/password files, firmware, work output and host keys.
- Never commit `l3_*.py`, `l4_*.py`, `entrynav1.ini`, stock/patch firmware or VIN-bearing logs.
- E-Sys was not needed for version alignment in our case; it was only used earlier to capture
  the UDS flash sequence. The tool replays that sequence itself.
- If anything fails after the flash, do not keep retrying the patch. Reflash the matching stock
  EVFS with `restore` (or a full E-Sys HU update with HTTP transfer disabled).
- Do not flash while driving. Use a bench supply. Do not leave the temporary binary patch in
  place; FIS watches it and earlier testing produced a reboot loop.

## Licence

MIT. Independent research project; not affiliated with BMW, Magneti Marelli or Apple.
