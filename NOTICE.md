# Notices and license scope

This repository is distributed under **GPL-3.0-only**; the full license text
is in [LICENSE](LICENSE). The entry-carplay code it builds on is also
GPL-3.0-only, which is why the combined work uses that license rather than
MIT.

## Upstream entry-carplay

- Project: `entry-carplay`, wired Apple CarPlay for the BMW/MINI EntryNav2
  (EntryEvo) head unit, <https://github.com/deathwalker80/entry-carplay>.
- License: GNU General Public License version 3 only
  (`SPDX-License-Identifier: GPL-3.0-only`).
- Origin: a port of `nbt_carplay` by Valentin Radu
  (<https://github.com/JayJay3071/nbt-android-auto>, commit
  `6c06f9e320107a43d0cafb19fa23b89ce36d6959`), with the EntryEvo port by
  DeathWalkeR.
- Portions included here:
  - `carplay-en1/Makefile` and the EntryNav1 HAL files in `carplay-en1/src/`
    were written for this project to replace the EntryEvo HAL named in the
    Makefile. `carplay-en1/src/cp_knob_evo.c` is a copy of the upstream file
    with an EntryNav1 socket path added; its header keeps the upstream
    copyright notice (Copyright (C) 2026 DeathWalkeR) and
    `SPDX-License-Identifier: GPL-3.0-only`.
  - `installer/payload/entry-carplay-supervisor` and
    `installer/payload/entry-carplay-cleanup` are modified forks of the
    upstream supervisor/cleanup scripts (GPL-3.0-only), adapted for
    EntryNav1. `installer/payload/entry-carplay.service` is the matching
    service unit for that route.
- The upstream core (`src/`, `deps/`, build system) is **not** vendored.
  Fetch it from the project URL above if you want to rebuild `carplay-en1`.
- The upstream `hmiapp/` (iDrive menu plugin) is under PolyForm
  Noncommercial 1.0.0 and is **not** included here; no code from it was
  copied. The 130 HMI plugin binary mentioned in the documentation is a
  separate third-party binary and is also not included.

## Installer source

`installer/f31_carplay_installer.py`, `core.py`, `coding.py`, `dlt.py`,
`flic.py`, `hutr.py`, `obd.py`, `web/` and `windows/askpass.c` were written
for this project. No third-party Python packages are vendored. The original
release bundle additionally contained portable Python, Win32-OpenSSH and
FLIC exploit assets; none of those are in this repository.

The project documentation states that the installer was written for this
work and that the supervisor, cleanup and HAL parts derive from
`entry-carplay` (GPL-3.0-only). No separate license file was found for the
installer Python files; they are published here under the repository's
GPL-3.0-only license. If you are a rights holder and disagree with that,
open an issue before reusing the code.

## Web UI assets (installer/web/index.html)

- The embedded 3D car scene is a modified version of "2014 BMW 3 Series
  (F31)" by DisneyCars (https://sketchfab.com/3d-models/2014-bmw-3-series-f31-71746440f98d48ca9ea41ceeaa3504c7),
  licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes:
  materials, light, badge, plate, armrest and all added parts. The attribution
  is also preserved in the HTML header comment.
- The embedded fonts are Roboto (Copyright 2011 The Roboto Project Authors)
  and Inter (Copyright 2020 The Inter Project Authors), both under the SIL
  Open Font License 1.1. The license text is in
  [third_party/OFL-1.1.txt](third_party/OFL-1.1.txt); see
  [third_party/README.md](third_party/README.md).

## Software decoder and tools

`decoder/src/*` and `decoder/tools/*` were written for this project. They
build against external dependencies that are not included:

- FFmpeg 7.1.1 (libavcodec, libavutil), used as static libraries for the
  ARMv7 soft-float helper. FFmpeg is LGPL-2.1-or-later by default and
  GPL-2.0-or-later when built with `--enable-gpl`; the build script in
  `decoder/src/build_ffmpeg_arm_musl.sh` does not enable GPL and produces an
  LGPL-2.1-or-later build. No FFmpeg source is in this repository; the script
  downloads the release tarball from ffmpeg.org and verifies SHA-256
  `733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1`.
- Zig, used through the `zig-cc-arm*` wrappers as the compiler. No Zig code
  is in this repository.

`h264sb` links against FFmpeg when built. Distributing a compiled `h264sb`
requires complying with the license of the FFmpeg build used (and with
GPL-3.0-only for the project code). This repository ships sources only.

## Daemon patch scripts

`daemon-patch/patch_130_daemon.py`,
`daemon-patch/patch_130_daemon_alloc4m.py` and
`daemon-patch/patch_130_daemon_maxfps.py` were written for this project.
They contain only addresses, expected bytes, replacement bytes and SHA-256
hashes, not BMW code or binaries. The original 130.026.001 daemon and the
patched output are not distributed here.

## FLIC stock-path builder

`exploit/flic_poc.py`, `exploit/flic_stock/flic_stock.py`,
`exploit/flic_stock/build_usb_payload.py`,
`exploit/flic_stock/bootstrap.sh`, `exploit/flic_stock/root_stage.sh` and
`exploit/flic_stock/root_stage_car26.sh` are project-local code, published
under GPL-3.0-only. The stock `vmostAuxInUSB` ELF they analyse is not
included; users must supply their own copy from their own unit.

The offline host tests under `decoder/offline-tests/audio/` are project-local
code (GPL-3.0-only). They build a mock `libvmostclient` at test time; no mock
binary is committed.

Vendored under `exploit/flic_stock/_vendor/`:

- pyelftools 0.33 (public domain; the bundled `construct` parser notices are
  in `LICENSE-pyelftools.txt`), from https://github.com/eliben/pyelftools.
- typing_extensions 4.16.0 (PSF-2.0, `LICENSE-typing_extensions.txt`).

No FLIC test harness, evidence or recovery private key is included.

## Bundle scripts (Apache-2.0)

`bundle/install.sh`, `bundle/carplay-start.sh`, `bundle/uninstall.sh` and
`bundle/preflight-check.sh` come from the third-party EntryNav1 native CarPlay
deployment bundle. Each carries `SPDX-License-Identifier: Apache-2.0`; they
are reproduced unmodified. No copyright holder is named in those files. The
Apache License 2.0 text is in
[third_party/Apache-2.0.txt](third_party/Apache-2.0.txt). The rest of that
bundle (binaries, manifest, XML, systemd units, docs) is not included.

## SSH installer

`ssh-install/carplay130.py` and its README were written for this project and
are published under GPL-3.0-only. The script contains no bundle binaries and
does not redistribute the third-party native CarPlay bundle; it expects the
operator to supply it.

## Curated knowledge archive (research/)

`research/` contains a curated, sanitized snapshot of the project's working
knowledge repository (state 2026-12-31, imported 2027-01-01). It includes
historical docs, reports, research sources, selected offline evidence and
third-party notes or quotations. It is not part of the build. The archive
contains no firmware, binaries, private keys, credentials or real-session
identifiers; the replacement rules and scan results are in
`research/SANITIZATION.md`, and the coverage table is in
`research/EXCLUSIONS.md`. Third-party source trees are not vendored under
`research/references/`; only notes, README-derived text and text captures are
kept, with upstream URLs and commit notes in `research/references/README.md`.

## Not included (explicitly)

- Firmware images, extracted root filesystems, stock or patched BMW
  binaries, stock libraries, the modified 130 CarPlay daemon, the 130 HMI
  plugin, the NVIDIA OMX/TVMR libraries, the native `en1_carplay` binary and
  MFi libraries or certificates.
- MFi certificates/private keys, pairing records, tokens, API keys,
  passwords, password hashes, root credentials, VINs, phone identifiers,
  UDIDs, serial numbers, private personal contact details, home directory
  paths, raw session logs and binary captures.
- Third-party source code with unclear or noncommercial licensing; attribution
  notes and public reference texts under `research/references/` are kept as
  text only.

## Trademarks

Apple, CarPlay and iPhone are trademarks of Apple Inc. BMW and MINI are
trademarks of BMW AG. This project is not affiliated with or endorsed by
Apple Inc. or BMW AG.
