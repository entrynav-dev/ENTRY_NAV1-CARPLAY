# entrynav-ccap snapshot (2026-12-27)

Source snapshot supplied by the user for a source review. It is not a
verified release and nothing here is approved for installation on a vehicle
or head unit.

## Origin

- Original upload: `entrynav-ccap(1).zip`, 359,163 bytes.
- SHA-256: `c278c5c5e697148517ab238372aead57e934ef206fbcb68e0fbd6e026d31b8ec`.
- Archived as `entrynav-ccap-2026-12-27.zip`; extracted tree in `entrynav-ccap/`.
- Per-file hashes: `SHA256SUMS`.
- ZIP comment contains the Git commit ID
  `132481008254bbff7c4331876202d5c78150a05d`. No `.git` directory or author
  metadata is present. No public GitHub repository or commit was found for
  `entrynav-ccap`, `entrynav-vdev` or this commit on 2026-12-27.
- The file-level GPL attribution to `valinet/nbt-aacp` commit
  `fbab094af6425d777185ce775d89d484ea487dd1` (file
  `src/carplay/cp_screen.c`) was checked and is credible. The upstream
  project as a whole is PolyForm Noncommercial 1.0.0 with GPLv3 parts; the
  README's blanket "GPL-3.0-only" wording is imprecise.

## Contents

- 71 text files, 1,321,748 bytes uncompressed, 34,745 lines, no binaries,
  firmware images, media, private keys or certificates.
- Python receiver/simulator stack under `src/entrynav_ccap/`, host-side tests
  under `tests/`, native C99 pieces under `core/`, Windows USB helpers under
  `scripts/windows/`, and the separate Chinese research memo
  `entrynav-ssh-unlock.md`.
- Missing sibling repository `entrynav-vdev` (referenced by the README and
  `core/Makefile`). No full virtual-HMI host or 010_006_019 rootfs is included.

## Verification performed

- Python: `PYTHONPATH=src python3 tests/run_tests.py` -> 150 tests, 0 failed,
  0 errors, 4 skipped, 9.89 s. Skips: external offline MFi identity absent,
  `entrynav-vdev` absent (three file-MFi/MFi3 tests and one vdev test).
- C host build/tests: `make -C core test` -> parser PASS, 52 screen checks,
  179 core checks, 261 USB NCM checks, 0 failures. `make -C core all` also
  succeeded. The ARM plugin (`plugin-arm`) and ARM USB binary
  (`usb-entrynav`) were not built: no ARM cross toolchain and no
  `entrynav-vdev` sysroot were present. The plugin passed a host syntax-only
  check.
- No Windows script, driver/registry operation, real iPhone, real head unit
  or QEMU virtual-HMI run was executed during this review.
- These are self-consistency tests. They do not prove real-iPhone or
  HU_ENTRYNAV interoperability.

## Licensing and security caveats

- Root license is GPL-3.0-only; files carry mixed Apache-2.0, MIT and
  GPL-3.0-only SPDX tags. NOTICE lists 36 of 63 tagged code files and omits
  three MIT/Apache license texts; one file has no SPDX tag. Some Apache-2.0
  Python files describe themselves as ports of GPL-3.0 projects. Treat the
  Python stack's license status as unresolved; do not reuse it as
  "clean-room Apache-2.0" without review.
- No real secrets were found. The tests use fake material (`MockAcpOracle`
  with "test certificate" and 0xA5 padding, fixed development PIN 3939,
  public test vectors, and generated runtime keys in temporary/state dirs).
- The Apple authentication chip of a real HU is not used by the tested Python
  path. That path uses either an external `certificate.p7b` + `identity.pk8`
  software identity or the mock. The C99 tree contains an untested ACP
  2.0B/2.0C I2C abstraction for `/dev/i2c-0` (0x10/0x11), but it is not
  called from Python, is not linked into the HMI plugin, and has only a
  SHA-1/MFi2-style path. Our own existing payload
  (`../installer/payload/en1_carplay`) already exports the real ACP
  functions `acp_open`, `acp_open_wait`, `acp_probe`, `acp_cert`, `acp_major`
  and `acp_sign`, so this is not new chip capability. See the review for
  details.

## Review

- [ENTRYNAV-CCAP-REVIEW-2026-12-27.md](../../reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md)
