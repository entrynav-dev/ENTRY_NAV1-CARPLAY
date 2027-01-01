# Tony delivery ENTREGA_USB_08_2026-12-29 - review

Date: 2026-12-30 (received 05:24 CET via chat attachment)
Source: `ENTREGA_USB_08_2026-12-29.zip`, 3,264,195 bytes, SHA-256
`d2edcc90547be643b6c1baeb32a529e3345fdf5905cc28663ac30714d406b0a9`.
Archive in repo:
[`references/entrega-usb-08-2026-12-29/`](../references/entrega-usb-08-2026-12-29/README.md)
(extracted, with the original zip and a local `VERIFICATION-2026-12-30.txt`).
Private, owner-supplied working set; not for public redistribution.

## 1. Bottom line

This is **the missing-files delivery**. It contains the 20 requested files
plus a generated README and MANIFEST.csv (22 files total):

- the shared base raw/USB pair;
- the v19 raw image, metadata JSON, monitor and USB writer;
- the nine sanitized v1-v9 builders;
- the corrected 72-ID answers file;
- the 08 `vmlinux.elf`, `main_kernel.config`, ROP report and raw CAFD NCD.

All 21 manifest rows verify (size and SHA-256). The v19 builder, run here with
the delivered base pair, reproduces both the raw and USB v19 images
byte-for-byte. All nine v1-v9 builders also reproduce their documented raw
**and** USB image hashes exactly. The 08 kernel ELF symbols, the fixed
addresses used by the chain and the expected NCD HUTR value (`0x30040B = 0x00`)
check out. **What has changed in substance:**

- The v19 reproduction gap is closed (base pair, metadata, monitor, writer).
- The 08 kernel/ROP artifacts are now local: `vmlinux.elf`
  (`55a6c52a...`), `main_kernel.config` (`1d31e324...`), ROP report
  (`5558065a...`), raw 08 NCD (`32ec78e6...`, HUTR=0x00, 2026-12-05 read).
- The corrected 72-ID answer file is in hand (`8ca8d376...`). Our previous
  copy `f8eff76e...` stays as the defective/truncated version for the record.
- The nine v1-v9 builders are the **sanitized delivered copies** (owner paths
  replaced by `C:\ENTRYNAV_WORK`); their hashes differ from the original
  hashes in Appendix A of the follow-up answers, as the README states. They
  still rebuild the documented images when `SRC` is repointed at the base
  directory and `HERE` is the working directory (we did both in a temp copy;
  no payload executed).
- v19 remains **offline build only**: no v19 monitor log, root proof or field
  result. The builder metadata still says `offline build only; not written to
  USB yet`. Nothing was run on a car; no USB stick was written.
- Still not delivered: the other 198 exact originals of the 213-file manifest
  (reports, most tooling, 35 validators, 20 extra POC images, logs,
  monitors, validators, evidence). The v1-v9 images themselves are not in this
  zip (only the builders); they reproduce from the base pair, so their
  hashes can be regenerated locally.

## 2. Verified hashes (all from the delivered zip)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `base/hfsplus_cve2012_2319_rop_nc_shell_compact.img` | 8,388,608 | `6c4d99dd...efb9` |
| `base/usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img` | 9,437,184 | `6178b241...18b7` |
| `v19/...raw.img` | 8,388,608 | `67d8c0e7...43fde` |
| `v19/workqueue_v19...build_meta.json` | 1,984 | `87c2c314...fa58c` |
| `v19/v19_nc_monitor.py` | 7,168 | `5d8727a4...e446` |
| `v19/write_usb_v19_clear_raw.ps1` | 3,214 | `56bc54b9...e7bd` |
| `core-08/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` | 69,168 | `8ca8d376...fdb8` |
| `core-08/vmlinux.elf` | 6,943,127 | `55a6c52a...9e08` |
| `core-08/main_kernel.config` | 76,343 | `1d31e324...59de1` |
| `core-08/INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24.md` | 22,269 | `5558065a...4b4b` |
| `core-08/CAFD_00000DED_003_015_028.ncd` | 2,590 | `32ec78e6...e8c4` |

The nine v1-v9 builders have their own delivered hashes recorded in
`MANIFEST.csv` (sanitized copies, not Appendix A originals).

## 3. Reproduction run (local, no car/USB)

Working copies only under `/workspace/tmp`:

- **v19:** portable builder + delivered base pair -> `rc=0`; raw
  `67d8c0e7...43fde` and USB `b6410350...d95e3a` match the delivered/archived
  images. Rebuilt metadata is 1,961 bytes (LF) vs delivered 1,984 bytes
  (CRLF); identical after CRLF normalization (23 extra bytes = 23 line ends).
- **v1-v9:** all nine delivered builders, `SRC` repointed to a local `poc/`
  and `HERE` set to the working dir -> all `rc=0`; all nine raw and nine USB
  outputs match the documented hashes exactly:

| Version | Raw SHA-256 prefix | USB SHA-256 prefix |
| --- | --- | --- |
| v1 | `63b10ca5` | `8a316777` |
| v2 | `9c8ad635` | `2fb9e494` |
| v3 | `bf0ed535` | `c2213817` |
| v4 | `afd71054` | `87f1a6f1` |
| v5 | `4fbfba18` | `d4891a64` |
| v6 | `9a366a4e` | `d5ce80c7` |
| v7 | `8f97ff19` | `27315dc6` |
| v8 | `67077435` | `03af5960` |
| v9 | `477f9dcc` | `2cbd7da4` |

No payload was executed and no image was written to a USB stick or a car.

## 4. Kernel / ROP content checks

- `vmlinux.elf` is ELF32 ARM, `.kernel` at VA `0x80008000`, banner
  `Linux version 3.1.10-WR3.0.2ax_standard ... #1 SMP PREEMPT Wed Feb 10
  19:13:32 EET 2016`.
- Symbols present: `__call_usermodehelper` `0x8005a86c`, `schedule_work`
  `0x8005c470`, `msleep` `0x80052c34`, `do_exit` `0x80049d54`,
  `orderly_poweroff` `0x80057eb8`, `kernel_execve` `0x80010e48`.
- Config: `CONFIG_IKCONFIG=y`, `SMP=y`, `PREEMPT=y`, `VMSPLIT_2G=y`, no
  `CONFIG_CC_STACKPROTECTOR`, no `CONFIG_SECURITY` (DAC default) - matches the
  chain notes.
- `poweroff_cmd` at `0x8056e574` contains `/sbin/poweroff`.
- `CAFD..._028.ncd` S-records: 0x30040B = `0x00` (TRACE=nicht_aktiv, plain
  field at the 2026-12-05 read), group 3004 present.
- The installed 08 `hfsplus.ko` (`0d74d67f...`) and the lab reference
  (`f5eab534...`) are still not in this delivery; the earlier module
  distinction (F-075) stands and the 26 module still matches the lab
  reference, not the installed 08 byte-for-byte.

## 5. What is still missing / open

1. **Remaining 213-manifest originals.** Local exact-hash matches: 6 of 213
   (base pair, ROP report, config, vmlinux, raw 08 NCD). The nine sanitized
   builders are name matches, not exact originals. 198 files are still absent:
   - 185 under `P/experiments/` (reports, HFS+ builders/wrappers,
     fallback harness, validators, logs/evidence, POC images, metadata, etc.);
   - 11 under `P/logs/` (USB writers, ethernet logs);
   - 2 under `F/analysis/` (installed 08 module `file_00486.bin` and CAFD
     container).
   The v1-v9 images themselves can be regenerated locally from the delivered
   builders + base pair, but the original images, logs and validators are not in this zip.
2. **v11 anomaly** from the 213 manifest remains unresolved: four v11
   Unicorn validator/evidence files, no v10/v11 builder/image/field result.
3. **v19 field status unchanged:** offline build only; no v19 monitor log,
   root proof or car test. v8/v9 and v17/v18 gave no connection. Do not test
   v19 on 26 or 08 without a restorable bench, 26-specific chain and
   firewall/monitor validation.
4. **26 kernel/ZV/symbols** still missing; no 26 vmlinux/System.map/ZV
   decoder and no 26-specific ROP addresses. Never reuse the 08 addresses.
5. **Local tools/scripts with raw personal data:** `v19_nc_monitor.py` keeps
   source/gateway link-local addresses; `write_usb_v19_clear_raw.ps1` keeps
   the original Windows path and a USB disk serial; the raw NCD and corrected
   answers file are car-specific (the repo is private). Do not post them
   publicly.

## 6. Assessment and next steps

- **Archive and use as reference.** The 08 chain is now reproducible offline
  and the v19 missing inputs are closed.
- **Next:** check the remaining 198 manifest originals with Tony; ask for the
  v11 artifacts if they exist; run the original validators only after all
  originals are present (still no car test).
- **26:** continue ZV/kernel recovery and derive a 26-specific chain; resolve
  a restorable bench and a non-rebooting delivery test. The corrected
  builders/images are reference only, never 26-compatible.
- **No public disclosure** of the zip, credentials, NCD, monitor addresses or
  the original builder paths.

## 7. Local evidence

- `references/entrega-usb-08-2026-12-29/` - extracted zip, `MANIFEST.csv`,
  `VERIFICATION-2026-12-30.txt`, `ZIP-SHA256SUMS.txt`, the original zip.
- Existing archive `references/tony-hfsplus-v19-2026-12-29/` (builder/USB
  from the earlier delivery) and `references/tony-hfsplus-bundle-status...`
  for the earlier pending-bundle history.
- `repro/tony_hfsplus/` harness and tests (15 passing).
