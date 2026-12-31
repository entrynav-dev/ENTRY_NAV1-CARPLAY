# Installer source (EntryNav1 CarPlay 0.10.0)

Sanitized source of the project's earlier native-app installer. It is not the
software-decoder chain that produced working video, and it has not been
validated on a supported `130.026.001` car. Read
[../docs/INSTALLER.md](../docs/INSTALLER.md) first.

## Run

```sh
python3 f31_carplay_installer.py
```

Python 3.9+ and standard library only. The local web UI opens on
`http://127.0.0.1:8765/` (or the next free port). `--demo --no-browser`
exercises the flow without touching a car. Keep the default localhost
binding; `--lan` exposes the UI with a token.

The release EXEs, the compiled `en1_carplay` payload, `payload/manifest.json`,
the head-unit host public key, bundled Windows runtimes, direct coding keys
and unit tests are not included. The FLIC builder source is in
`../exploit/`; a payload build still needs the stock `vmostAuxInUSB` from your
own unit, passed with `F31_FLIC_BUILDER_ARGS="--main /path/to/vmostAuxInUSB"`.
Without the installer payload and manifest the real install still cannot
complete.

## Credentials and operator-supplied material

No root password, password hash, coding key, pairing record or MFi material
is in this repository. The original root password/hash and DLT temporary
password/hash are removed; the code reads:

| Variable | Meaning |
|---|---|
| `ENTRYNAV_ROOT_PASSWORD` | Optional root password for unattended SSH login. |
| `ENTRYNAV_ROOT_HASH` | Optional expected root shadow hash for the preflight check. |
| `ENTRYNAV_DLT_TEMP_PASSWORD` | Temporary root password for the DLT path. |
| `ENTRYNAV_DLT_TEMP_HASH` | Matching shadow hash for the DLT path. |
| `F31_CODING_KEYS` | Path to the operator's RSA coding keys JSON. |
| `F31_FLIC_BUILDER`, `F31_FLIC_BUILDER_ARGS`, `F31_FLIC_FILENAME` | FLIC builder overrides. |

Without the DLT variables the DLT path refuses to run. Without
`ENTRYNAV_ROOT_PASSWORD` the UI asks for the root password at runtime.

## Layout

| Path | Contents |
|---|---|
| `f31_carplay_installer.py` | Entry point and local HTTP server. |
| `core.py` | Network, access, preflight, backup, upload, service and rollback. |
| `coding.py` | Direct HUTR coding and signature handling; keys are external. |
| `dlt.py` | DLT injection path; temporary credentials are external. |
| `flic.py` | FLIC fallback preparation; builder source is in `../exploit/`, the stock target ELF is external. |
| `hutr.py` | Local NCD edit for HUTR `00` -> `01`. |
| `obd.py` | OBD2/ENET discovery and read helpers. |
| `web/` | Single-file web UI and development notes. |
| `payload/` | Text supervisor, cleanup and service unit from the earlier route. |
| `windows/askpass.c` | Source for the Windows askpass helper. |
| `Start-*.sh`, `.command`, `.cmd` | Launchers. |

The payload scripts and the `en1_carplay` program they were written for are
derived from `entry-carplay` (GPL-3.0-only). The payload program itself is
not in this repository.

## Safety

The installer can write vehicle coding and install its own SSH key on the
head unit. Use it only on hardware you own or are authorized to service,
with the car parked, a charger connected and a tested recovery path. See
[../SECURITY.md](../SECURITY.md).
