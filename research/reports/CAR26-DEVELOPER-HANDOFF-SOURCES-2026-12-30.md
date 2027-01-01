> Repo copy of the handoff source list. Local paths under `$HOME` and the
> private package layout are specific to the handoff machine/archive. The VIN is
> masked. Private keys/firmware are not in this repository.

# Sources - EntryNav1 130.026.001 Developer Handoff

This file lists the sources, evidence, file hashes and upstream references
for [README-HANDOFF-EN.md](CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md) (and the German
[README-HANDOFF.md](CAR26-DEVELOPER-HANDOFF-2026-12-30.md)). It is intentionally separate from
the procedure.

All times are CET unless noted. Paths in `pkg/` and `EXTRAS/` are relative
to the handoff package root. Local workspace paths refer to the machine on
which the 26-car work was performed.

---

## 1. Primary evidence from the 26 car (2026-12-30)

Reference vehicle: BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, VIN WBA8L7********6927 (mask VIN before sharing). The stable
state was captured at 02:41-02:44 CET.

| Source | Location | Notes |
|---|---|---|
| Job directory | `automotive/jobs/2026-12-30_f31-car26-bootstrap/` | Logs, evidence, scripts, firmware, installer, reports |
| Final flash/repair report | `EXTRAS/CAR26-FLASH-RUN-2026-12-30.md` | Includes section 10: test clip evidence correction |
| Coding restore report | `EXTRAS/CAR26-CODING-RESTORE-2026-12-30.md` | NCD/CPS + `/coding` restore |
| Test clip evidence correction | `EXTRAS/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md` | Display was off during all clip tests |
| ccap simulator / 010 bundle review | `EXTRAS/CAR26-CCAP-EMULATOR-AND-010-BUNDLE-2026-12-30.md` | Added after the first handoff |
| Flash log | `automotive/jobs/2026-12-30_f31-car26-bootstrap/logs/stage2-flash-20261230-010819.log` | 7,403 blocks, 1,546.8 s |
| Finalize log | `.../logs/stage3-finalize-20261230-013556.log` | Switch 0486, stock binary, state final |
| Finalize post-reboot log | `.../logs/stage3-finalize-postreboot-20261230-014152.log` | State final after reboot |
| Cleanup log | `.../logs/flash-cleanup-20261230-022034.log` | Comm normal / flash mode off / DTC on |
| Coding restore log | `.../logs/coding-restore-20261230-023127.log` | NCD/CPS write; immediate verify timed out |
| `/coding` restore log | `.../logs/coding-files-restore-20261230-023438.log` | Six files written, reboot |
| ACP probe log | `.../logs/stage4-probe-i2c-acp-newpayload-20261230-014850.log` | Chip 0x03, protocol 2.0, cert 908 B |
| Display probe log (old caps) | `.../logs/stage4-probe-display-20261230-013838.log` | GStreamer caps error; payload still exit 0 |
| Final stable check | `.../evidence/2026-12-30-final-display-restored.json` | State final; check-only evidence |
| Full menu screenshot | `.../evidence/2026-12-30-menu-after-coding-files.png` | Full iDrive menu after coding restore |
| LM/X screenshots | `.../evidence/2026-12-30-lm-screen-converted.png`, `.../evidence/2026-12-30-xroot.png` | Dark phase, HMI layer only |

Stable backup archive (private; not part of the handoff package):
`$HOME/Downloads/26-CAR-STABLE-BACKUP-2026-12-30-024114.tar.gz`
(142 MB, SHA-256
`453ffe93b46fb11abc82f8b31d238eef10a2eea51371345a8606f402759a1933`).

### Verified state at capture (02:41-02:44 CET)

- F101: 23 SVK entries, CAFD `CAFD_00000DED_003_015_041` present,
  `SWFL_00002465` replaced by `TYPE_46_46464646_070_070_070` (open item).
- NCD signature valid; HUTR 00.
- Active `/coding` files byte-identical to original NCD groups:
  `3000->HMI`, `3001->ExBox`, `3002->Audio_System`,
  `3003->Telefon_Telematik_Online`, `3004->System_Adjustment`,
  `3005->APIX_CID`.
- Switch `04 86`; stock `debug_mode_manager-3.9.0`; HMI active; root SSH
  on `203.0.113.172` at capture (dynamic).
- No `entry-carplay.service`, no `/var/local/data/EntryCarPlay`.

---

## 2. Reports in the project repository

Repository: <https://github.com/lerngaertenforchheim/carplay-f31-entrynav>
(private; verify access before sharing).

Relevant commits:

- `35d2efc` - Add coding backup/restore tool and developer handoff for
  130.026.001
- `6842dcd` - Correct testclip evidence: display was off; fail probe on
  GStreamer errors
- `85cc08a` - Review ccap simulator and native 010_006_019 CarPlay bundle

Reports (in `reports/`):

- `CAR26-FLASH-RUN-2026-12-30.md` - final flash run and correction addendum
- `CAR26-CODING-RESTORE-2026-12-30.md` - coding restore procedure
- `CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md` - why the
  "test clip not visible" claim was not established
- `CAR26-CCAP-EMULATOR-AND-010-BUNDLE-2026-12-30.md` - ccap simulator test
  results and 010_006_019 bundle compatibility
- `CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md` - valid SWFL rebuild,
  F15A auto, voltage gate, automatic cleanup
- `CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md` - display/ILM/OMX/EGL tests on
  2026-12-30 afternoon (initial result; later corrected: decoder supports
  only Baseline and Main/CAVLC, High Profile stays black)
- `CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md` - review of the external
  design assessment; verified and unverified claims
- `references/entrynav-130-carplay-assessment-2026-12-30/` - external AI
  assessment (static design analysis, not hardware-tested)
- `research/car26-carplay-display-2026-12-30/` - ILM/OMX/EGL probe sources and
  evidence logs/screenshots
- `CAR26-DEVELOPER-HANDOFF-2026-12-30.md` - German handoff (same content as
  `README-HANDOFF.md`)
- `EMULATOR-AND-QEMU-TESTS-2026-12-26.md` - earlier QEMU/Wine/emulator tests
- `ENTRYNAV-CCAP-REVIEW-2026-12-27.md` - ABI review of the EntryNav1
  010_006_019 HMI plugin (section 5.2: do not load on 130.026.001)

---

## 3. Tool and code inventory

All hashes are SHA-256. Full inventory of the private package:
`pkg/SHA256SUMS-VERIFIED.txt`.

| File in `pkg/` | SHA-256 | Role |
|---|---|---|
| `scripts/entrynav1_flash_evfs_patch.py` | `e08359d3e38be70996af0eb25f8eb2a4a22587c1ece11328597d569558d50bbf` | Raw HSFZ/UDS EVFS flash, F15A auto, voltage gate, post-flash cleanup |
| `scripts/entrynav1_finalize_ssh.py` | `caafa247878d17ab6d01abe8d76c2d30c114b2ab3db60d9453d1e3ebf8de94ea` | Switch 04 86, stock binary, reboot, check-only |
| `scripts/entrynav1_debug_ssh.py` | `769b5056d04c86cb5e64f169215568ea6751b151b6dedb7a00c5866812c7d8b0` | Debug status and `--cleanup-modes` |
| `scripts/entrynav1_carplay_probe.py` | `8cfbcdfa7c22e8ef119c8f0b1062b3082144149c4255ce18d8c3b8347c04d6fe` | CarPlay gates without installation; fails display gate on GStreamer errors |
| `scripts/entrynav1_coding_backup_restore.py` | `db9952f6125cefa7e9352a2c7f86b0e19f3b2f11a99f409a9ba8ab99985c8aa9` | New: preflight NCD/CPS + `/coding` backup and restore |
| `installer/coding.py` | `e79f2d031bcf4869db63559492e3354b7a1768cfaba2ebfe888f92e1a4ad1cc4` | NCD/CPS read/write, signature, backup format |
| `installer/core.py` | `e040cf53e08a1231e0d6d7e8a8c8b1435bbd9bb9d967616fc04ce92d53c93194` | SSH client and private root credential |
| `installer/payload/en1_carplay` | `1a48c6c0df9a7a993648ae59ec374eaf3bab5de21330095e3a717eef833da953` | NEON-free payload, manifest 0.1.1 |
| `installer/payload/manifest.json` | `9478b381c6388764225c336b09d7fcea2886934057d3c791388658d2a4bc5f17` | Payload hashes and targets |

The new `entrynav1_coding_backup_restore.py` was validated as follows:

- Read-only backup run against the 26 car at 02:53 and 02:54 CET:
  F101 read, VIN read, NCD signature valid, six `/coding` files
  reconstructed; local manifest verified; permissions 600/700.
- Restore dry-run against the generated backup: backup loads, VIN matches,
  `DRY RUN OK`, nothing written.
- Actual restore: uses `coding.restore_backup` (covered by
  `installer/tests/test_coding.py`), SSH wait, `/coding` upload and
  post-reboot verification. The full wrapper restore was not executed on
  the 26 car separately; the underlying operations were executed manually
  on 26 on 2026-12-30.

---

## 4. Firmware, binaries and keys

| Item | SHA-256 | Notes |
|---|---|---|
| Patched EVFS SWFL `pkg/firmware/swfl_00002465_patched.bin` | `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2` | Valid local rebuild; flashed on 26 car; 30,223,722 bytes |
| Stock EVFS SWFL `pkg/firmware/stock/swfl_00002465.bin.130_026_001` | `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7` | Recovery image |
| Rejected corrupted SWFL `pkg/firmware/rejected/swfl_00002465_patched.bd7346cf.corrupt.bin` | `bd7346cf55199c829eac0d487eb853e7722c04823121092babde3506abb6b750` | Corrupt LZMA; never use |
| Stock debug binary `pkg/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0` | `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4` | 29,052 bytes |
| Private L3 key `pkg/l3keys/l3_00001ABA.py` | `418265ac9f478b3b7e6bd7e735988ad6c92e2b8a82db6ee9d10fe9e576291981` | BTLD 00001ABA; keep private |
| Private coding keys `pkg/installer/coding_keys.json` | `5872b6117a57e16d56141d4b6fdee2420effbc6ba8b68abd88cb7624a1920ec5` | L3 + NCD; keep private |

The earlier package README stated that the local rebuild had not been on
hardware. That is superseded by the 26-car run: `2e575f98...` was flashed
on 2026-12-30 and finalized successfully.

---

## 5. Upstream and external sources

| Source | Location / URL | Used for |
|---|---|---|
| deathwalker80 / entry-carplay | `references/upstream-entry-carplay/`; project page <https://github.com/deathwalker80/entry-carplay> | Upstream CarPlay stack; EntryNav2 HMI plugin `hmiapp/EntryCarPlayDW` |
| Entry Plus / DeathWalkeR installer | <https://github.com/deathwalker80/entry-plus> | Upstream install ecosystem (not this EntryNav1 flash route) |
| Jiraiya43 EntryNav2 Android Auto | <https://github.com/Jiraiya43/EntryNav2-Android-Auto> | Upstream HMI plugin framework reference for EntryNav2, not EntryNav1 |
| zukica EntryNav2 wired CarPlay | <https://github.com/zukica/Entrynav2-wired-carplay-no-wifi-port> | EntryNav2 field report, not EntryNav1 |
| Mathis MINI EntryNav1 research | <https://github.com/mathisverleye02-arch/MINI-EntryNav1-CarPlay>; local `references/mathis-mini-entrynav1-carplay-2026-12-29/` | EntryNav1 USB/iAP2/QEMU lab findings; CarKit reaches Apple auth request, no working projection |
| `entrynav-ccap` simulator/protocol stack | `$HOME/Downloads/entrynav-ccap/`; working copy `re/entrynav-ccap-downloads-20261230/` | Simulator and protocol tests; 010_006_019 HMI plugin source |
| Native 010_006_019 bundle | `$HOME/Downloads/entrynav-carplay-010_006_019-armv7.tar`; extracted `re/entrynav-carplay-010_006_019-armv7/` | Native installation bundle; **not** an emulator, **not** for 130.026.001 |
| Native bundle hash | `83922406befc123dada7a0844735772f95c7ed629e010afdcac0aef9b8ffda3b` | Integrity check |
| Earlier emulator/QEMU audit | `reports/EMULATOR-AND-QEMU-TESTS-2026-12-26.md` | Windows VM installer tests; qemu-arm-static payload startup failures; no CarPlay in QEMU |

Other upstream acknowledgements (protocol work, HMI framework, etc.) are
preserved in the repository `NOTICE` and `references/` documents; they are
not part of the 130.026.001 flash proof.

---

## 6. ccap simulator test results (2026-12-30, after the first handoff)

Working copy: `re/entrynav-ccap-downloads-20261230/`
Python: 3.13.9 in a local venv with `cryptography` 51.0.1 (the ctypes
OpenSSL fallback aborted on macOS with "loading libcrypto in an unsafe way").

```text
python tests/run_tests.py --json artifacts/tests.json
  150 tests, 0 failed, 0 errors, 4 skipped, 9.15 s
```

```text
python scripts/carplay-e2e.py --mode protocol-only --mock-mfi \
  --out-dir artifacts/e2e-protocol
  Act 1 (nbt-aacp wire vectors): PASS
  Act 1b (file-mfi ECDSA auth): SKIP (offline-mfi not present)
  act4_hid: PASS
  act5_audio_call_mic: PASS
  act6_kombi_hud: PASS
  act7_rvc_preemption: PASS
  act8_rhmi_menu: PASS
  all_passed=True, elapsed 4.79 s
```

Artifacts:

- `re/entrynav-ccap-downloads-20261230/artifacts/tests.json`
- `re/entrynav-ccap-downloads-20261230/artifacts/e2e-protocol/carplay-e2e-summary.json`

Limits: the E2E runs against `entrynav_ccap.sim`, a synthetic iPhone
simulator. Acts 2/3 (live OEM `HmiMain3D`, GPU overlay, screenshots) need
the sibling repository `entrynav-vdev`, which was not present in Downloads
or the workspace. The ccap README explicitly states that all validation is
offline/WSL2/QEMU and that no real HU_ENTRYNAV hardware validation has been
completed. This is protocol/simulator evidence, not proof of a real iPhone
or of the 26 car's display.

The native 010_006_019 bundle's plugin matches the known ccap plugin; the
ABI review (`ENTRYNAV-CCAP-REVIEW-2026-12-27.md`, section 5.2) and
`docs/ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md` state that it must not be
loaded on 130.026.001. The 26 car was not modified during this review.

---

## 7. What these sources do and do not prove

They prove:

- The 26 car's EVFS flash, finalize, display cleanup and coding restore
  happened and the final state was captured.
- The test clip runs were in the dark-display phase; the old pipeline
  failed on GStreamer caps; the post-fix visibility was not established.
- The ccap protocol/simulator stack passes its offline tests.
- The 010_006_019 bundle is native software for a different firmware/HMI.

They do **not** prove:

- CarPlay or the test clip is visible on the 26 car's display.
- A second 130.026.001 car will reproduce the flash without its own coding
  backup and a controlled bench/vehicle session.
- The 010_006_019 bundle or its HMI plugin is compatible with 130.026.001.
- There is a complete QEMU environment that runs CarPlay with real display
  output; none was available.

For any public sharing: mask VINs, remove private keys/credentials and
confirm the repository visibility. This handoff package is private.
