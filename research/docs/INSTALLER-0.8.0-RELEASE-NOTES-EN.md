# EntryNav 1 CarPlay Installer 0.8.0

Date: 2026-12-26

## What changed

- **Simple guide is now the default view.** The installer opens on one large
  step card with one action. The old detailed panels remain under
  "Expert view".
- **The guide installs in one click.** "Install CarPlay" now selects the
  Ethernet adapter, configures the laptop IP, probes the car and starts the
  normal installation itself. The separate "Connect network" step is gone.
- **The USB fallback prepares itself.** If a normal install fails because
  neither SSH nor DLT is open, the installer automatically creates the FLIC
  USB file and switches the guide to the USB steps. The user only has to copy
  and play `p.mp4` in the car.
- **Fewer USB steps.** After playing the file and swapping the USB stick for
  the Ethernet adapter, one "Install CarPlay" click configures the network
  and installs. There is no separate "Connect network" step on this path.
- **Vehicle-agnostic product.** The user-facing name and header are
  "EntryNav 1 CarPlay Installer" (HU_ENTRYNAV, ROUTE). The old F31 branding
  and the "own F31 316d 2018" identity text are gone. The project and its
  data folder keep their historical names for compatibility.
- **Second software profile: 130.016.001.** Static analysis shows its
  `vmostAuxInUSB` and `vmostcdcfb` are code-identical to 130.026.001; only
  embedded build paths and debuglink CRCs differ. The W1 FLIC payload built
  from the 130.026.001 ELF is byte-identical and the preflight accepts both
  profiles. See [ENTRYNAV-PROFILES-2026-12-26.md](ENTRYNAV-PROFILES-2026-12-26.md).
- **Unknown software is flagged but attempted.** The firmware check is no
  longer a hard exact-hash gate. A car whose software is not in the tested
  list is reported as unverified in preflight, and installation is attempted
  with backup and rollback protection. The done page shows a warning.
- **130.016.001 DLT is not included.** The DLT hybrid route still uses fixed
  LayerManagerService addresses validated only for 130.026.001. The SSH and
  FLIC routes are the supported 130.016.001 routes.
- **No support claim for 130.008.003 or 010.006.019.** PSdZData contains no
  130.008.003 firmware. 010.006.019 has a different media and rootfs layout;
  a candidate W1 address set exists but is static-only. Both remain
  unverified and are not part of this release's tested profiles.

## Verification

- Installer unit tests: 93 passed.
- Demo run from the built ZIP: version 0.8.0, payload OK, one-click guide page
  loaded.
- UI checked in a headless browser at 1280 px and 390 px width.
- 130.016.001 equivalence: static section hashes, W1 payload equality and
  static write verification; no 130.016.001 head unit was available.
- The FLIC path is still not verified on real hardware. The debug run in the
  owner's car remains open; the installer now writes its own logs on the USB
  stick only in the separately built debug payload.

## Known limits

- "Universal" means vehicle-independent EntryNav 1 support for the tested
  software profiles. It does not mean every EntryNav 1 firmware build.
- A different software build can be added by providing its EVFS/AFS images
  (`swfl_00002465` and `swfl_00002466`); the profile report lists the exact
  checks.
- The USB fallback still requires playing `p.mp4` in the car. The media
  browser cannot be driven from the laptop.


## Standalone Windows EXE

A single-file Windows build is available as `EntryNav1-CarPlay-Installer.exe`.
It embeds the web UI, payload, Windows OpenSSH, FLIC assets and docs, and
requires no Python installation or side files. The main modules are compiled
with Cython to native `.pyd` files and the build adds random dead functions and
strings. Details, hashes and build limits:
[ENTRYNAV-STANDALONE-EXE-2026-12-26.md](ENTRYNAV-STANDALONE-EXE-2026-12-26.md).
