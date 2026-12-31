# EntryNav1 CarPlay installer 0.10.0 (earlier route)

The `installer/` directory contains the sanitized 0.10.0 source of the
project's earlier, native-app CarPlay installer. It is a Python 3.9+
application with a local web UI. It is **not** the chain that produced the
working software-decoded video on the test car, and it has not been validated
on a supported `130.026.001` vehicle.

## What the installer did

- Check the laptop, network adapters and head unit.
- Bring up a direct Ethernet link to the head unit (armrest adapter DUB-E100
  or AX88772B, plus OBD2/ENET for coding).
- Obtain root through SSH (key or root password), a DLT boot race, or the
  experimental FLIC fallback.
- Optionally set HUTR `01` in the head-unit coding through direct UDS coding,
  with backup, readback verification and restore; or guide the user through
  E-SYS manual coding of a local NCD file.
- Upload and start the native `en1_carplay` payload as a systemd service with
  a supervisor and cleanup script, test the service, and roll back on
  failure.

## Status

- Field test on 2026-12-27 was on a different vehicle that reported
  `130.008.003` instead of the supported `130.026.001` / `130.016.001`
  profiles. The automatic vehicle check passed only BTLD `00001ABA` and CAFD
  `00000DED`, wrote HUTR `01`, and did **not** install CarPlay. The vehicle
  was left on HUTR `01` with no restore lock. That run is not acceptance
  evidence for a supported car.
- A supported-car acceptance run, the automatic coding path, readback
  verification, coding restore, the second service test and safety rollback,
  one-port cable swap, OBD2 ECU reset, DLT boot race and FLIC path remain
  unproven on real hardware.
- The FLIC fallback was only exercised in emulation with mocked stages and
  was never run on a real head unit.
- The current software-decoder chain (patched 130 daemon, 130 HMI plugin,
  `libnvomx.so` shim, `h264sb`) is not integrated into this installer.

## What is included

| Path | Purpose |
|---|---|
| `f31_carplay_installer.py` | Entry point, local HTTP server, browser UI. |
| `core.py` | Network setup, access, preflight, backup, upload, service handling, rollback. |
| `coding.py` | Direct HUTR coding over OBD2/ENET, signature checks, backup/restore. |
| `dlt.py` | DLT injection path to a debug root shell. |
| `flic.py` | FLIC fallback payload preparation interface. |
| `hutr.py` | Local CAFD NCD edit for HUTR `00` -> `01` (E-SYS still writes the car). |
| `obd.py` | OBD2/ENET gateway discovery and read-only F101/F028/OBD reset helpers. |
| `web/index.html` | Single-file UI with embedded fonts, textures and 3D assets. |
| `web/STEPS.md` | UI and step wiring notes. |
| `payload/entry-carplay-supervisor`, `payload/entry-carplay-cleanup`, `payload/entry-carplay.service` | Text service scripts from the earlier route. GPL-3.0-only, derived from `entry-carplay`. |
| `windows/askpass.c` | Source of the Windows `SSH_ASKPASS` helper. |
| `Start-*.sh`, `.command`, `.cmd` | Launchers. |

## What is intentionally missing

- The compiled `en1_carplay` payload, `payload/manifest.json` and the
  head-unit SSH host public key. Without the manifest the install step
  refuses to start; without the payload there is nothing to install. The
  manifest and binary can be rebuilt from `carplay-en1/` plus upstream
  `entry-carplay` and the project toolchain, but that is not done here.
- Direct coding keys. The source expects them in the file named by
  `F31_CODING_KEYS` or in `coding_keys.json` next to `coding.py`; no keys are
  included and the automatic coding path is unavailable without them.
- Passwords and password hashes. The original source embedded the verified
  head-unit root password and its DES shadow hash for automatic login. Both
  are removed. The operator must enter the root password in the UI or set
  `ENTRYNAV_ROOT_PASSWORD`; `ENTRYNAV_ROOT_HASH` is optional and only lets
  the read-only preflight compare the unit's shadow hash.
- DLT temporary credentials. `dlt.py` originally embedded a temporary root
  password and hash used during the DLT injection. Both are removed. The DLT
  path now requires `ENTRYNAV_DLT_TEMP_PASSWORD` and
  `ENTRYNAV_DLT_TEMP_HASH`; without them it refuses to start.
- The stock target ELF for the FLIC builder (`vmostAuxInUSB`). The builder
  and FLIC sources are in `exploit/` (including vendored pyelftools and
  typing_extensions); `flic.py` finds
  `../exploit/flic_stock/build_usb_payload.py`, but a payload build still
  needs `vmostAuxInUSB` from your own unit. Pass it with
  `F31_FLIC_BUILDER_ARGS="--main /path/to/vmostAuxInUSB"`.
- FLIC test harnesses, evidence and the recovery public key from the original
  package.
- Bundled Windows runtimes (portable Python embeddable, Win32-OpenSSH ZIP)
  and the compiled `askpass.exe`. Only `windows/askpass.c` is included.
- Unit tests, the release bundle builder (`build_bundle.py`), the project
  knowledge base and the third-party documentation snapshots.

## Running the source

```sh
cd installer
python3 f31_carplay_installer.py
```

The UI listens on `http://127.0.0.1:8765/` by default and opens a browser.
Useful options: `--version`, `--demo`, `--no-browser`, `--port N`,
`--data-dir DIR`, `--host ADDR`, `--lan` (binds all interfaces and requires a
token), `--hu-ip IP`, `--ssh-port N`, `--payload-dir DIR`, `--docs-dir DIR`.
Keep the default localhost binding unless you understand the risk of exposing
a root-capable installer on a network.

`--demo` runs the UI flow without touching a car. Without the payload,
manifest, coding keys, operator-supplied credentials or the stock
`vmostAuxInUSB` ELF, the real install, coding and FLIC actions cannot
complete. That is expected in this sanitized source tree.

## Environment variables for operator-supplied material

| Variable | Used by | Meaning |
|---|---|---|
| `ENTRYNAV_ROOT_PASSWORD` | `core.py` | Optional head-unit root password for unattended login. Never stored in the repository. |
| `ENTRYNAV_ROOT_HASH` | `core.py` | Optional expected root shadow hash for the preflight check only. |
| `ENTRYNAV_DLT_TEMP_PASSWORD` | `dlt.py` | Temporary root password the DLT path writes/logs in with. |
| `ENTRYNAV_DLT_TEMP_HASH` | `dlt.py` | Matching shadow hash for the DLT path. |
| `F31_CODING_KEYS` | `coding.py` | Path to the JSON file with the RSA coding keys (`l3`, `ncd`). |
| `F31_FLIC_BUILDER` | `flic.py` | Optional path to a FLIC payload builder. |
| `F31_FLIC_BUILDER_ARGS` | `flic.py` | Extra builder arguments for bench work. |
| `F31_FLIC_FILENAME` | `flic.py` | Override the payload filename (default `p.mp4`). |

## Safety and limits

The installer can write vehicle coding, overwrite the CarPlay service path
and install its own SSH key on the head unit. Only run it on a unit you own
or are explicitly authorized to service, with the car parked, a charger
connected, backups made and a tested recovery route. The original README
required a charging voltage gate, a coding backup and a restore path; those
guards remain in the source where present, but the sanitized tree cannot be
validated end to end without the missing material.

No E-SYS, PSdZData, Windows build, head unit, phone or real vehicle was
tested for this publication.
