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
- The upstream core (`src/`, `deps/`, build system) is **not** vendored.
  Fetch it from the project URL above if you want to rebuild `carplay-en1`.
- The upstream `hmiapp/` (iDrive menu plugin) is under PolyForm
  Noncommercial 1.0.0 and is **not** included here; no code from it was
  copied. The 130 HMI plugin binary mentioned in the documentation is a
  separate third-party binary and is also not included.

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

The offline host tests under `decoder/offline-tests/audio/` are project-local
code (GPL-3.0-only). They build a mock `libvmostclient` at test time; no mock
binary is committed.

## Daemon patch scripts

`daemon-patch/patch_130_daemon.py`,
`daemon-patch/patch_130_daemon_alloc4m.py` and
`daemon-patch/patch_130_daemon_maxfps.py` were written for this project.
They contain only addresses, expected bytes, replacement bytes and SHA-256
hashes, not BMW code or binaries. The original 130.026.001 daemon and the
patched output are not distributed here.

## EVFS exploit and build helper

`exploit/*.py` and `tools/lzma1_noeos.c` were written for this project and are
published under GPL-3.0-only. They contain no firmware, stock binaries, L3/L4
keys, credentials or PSdZData. The stock EVFS SWFL, the stock
`debug_mode_manager` binary, the BTLD `00001ABA` L3 key and the head-unit root
password are supplied by the operator and must not be committed. `ubi_reader`
and `python-lzo` are external build-time dependencies and are not vendored.
The public [BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1)
project documents the same EVFS patch method and PSdZData key derivation; no
code from it is included here.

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
