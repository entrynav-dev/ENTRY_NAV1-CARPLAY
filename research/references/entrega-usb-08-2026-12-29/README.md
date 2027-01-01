# Requested files — USB v19 and 08 core set

**Compiled:** 2026-12-29 (CST), for the 08 owner.  
**Contents:** the 20 files explicitly requested in the 2026-12-29 message (this README and `MANIFEST.csv` are additions for navigation and verification).  
**Handling:** owner-private working set. It is not a new sanitized release for the 26 project: the raw NCD and the original v19 support scripts are included because they were requested.

## Layout

### `base/` — shared by v19 and v1-v9

| File | Bytes | SHA-256 |
|---|---:|---|
| `hfsplus_cve2012_2319_rop_nc_shell_compact.img` | 8,388,608 | `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9` |
| `usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img` | 9,437,184 | `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7` |

The two images are byte-identical to the base pair in `HFS_08_TONY_BUNDLE_2026-12-29` and in the v19 package.

### `v19/` — v19 raw image, metadata and support scripts

| File | Bytes | SHA-256 |
|---|---:|---|
| `hfsplus_cve2012_2319_probe_workqueue_v19_directfw_nc65200_newuuid_2026-12-29.raw.img` | 8,388,608 | `67d8c0e7402a011639bb79cdb88f1fc18d9bffdf6043f94b95bb3c4482243fde` |
| `workqueue_v19_directfw_nc65200_newuuid_build_meta.json` | 1,984 | `87c2c314a010aa3de4a9dd95b36304929e72d20d9770a99dea94b2b8e12fa58c` |
| `v19_nc_monitor.py` | 7,168 | `5d8727a48f35d6eb4c882aaec323b32f7fb03df521e56188fc25ec72d204e446` |
| `write_usb_v19_clear_raw.ps1` | 3,214 | `56bc54b9ee595eb838e5ad10689e363c557af4e04a6abb75753b6481985ee7bd` |

The raw image and metadata are the original v19 build outputs. `v19_nc_monitor.py` and `write_usb_v19_clear_raw.ps1` are exact copies from the working project, not rewritten or sanitized copies. The writer therefore retains the original local project path, disk-number check and USB identity check; adapt those for another machine before use. The monitor retains its original link-local source/gateway addresses and relative output paths. Treat these two files as owner-private.

The v19 USB-MBR image and the portable v19 builder were supplied separately in the v19 package and are not duplicated here; they were not in this request.

### `v1-v9/builders/` — nine builders from the approved 08 bundle

| Version | File |
|---|---|
| v1 | `build_workqueue_probe.py` |
| v2 | `build_workqueue_robust_probe.py` |
| v3 | `build_workqueue_sentinel_probe.py` |
| v4 | `build_workqueue_foreground_probe.py` |
| v5 | `build_workqueue_timeout_probe.py` |
| v6 | `build_workqueue_reverse_probe.py` |
| v7 | `build_workqueue_reverse_dual_probe.py` |
| v8 | `build_workqueue_v8_probe.py` |
| v9 | `build_workqueue_v9_probe.py` |

These are the nine **sanitized delivered copies** stored in the owner-approved bundle `HFS_08_TONY_BUNDLE_2026-12-29`, not the unfiltered working-tree originals. Owner-profile paths are replaced with `C:\ENTRYNAV_WORK`; their delivered SHA-256 values differ from the original source hashes in Appendix A of the 20-answer file and are the ones recorded in `MANIFEST.csv`. Replace the placeholder paths with real local paths before attempting to run them.

### `core-08/` — corrected 72-ID answer and 08 kernel/NCD artifacts

| File | Bytes | SHA-256 |
|---|---:|---|
| `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` | 69,168 | `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8` |
| `vmlinux.elf` | 6,943,127 | `55a6c52abb9176cedd0b638cf5dde736082d5ad29247cdcfe21e8f8655ce9e08` |
| `main_kernel.config` | 76,343 | `1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1` |
| `INFORME_ROP_HFS_CVE2012_2319_ROOT_SSHD_2026-12-24.md` | 22,269 | `5558065afb6725c90d388fb4a979e3a71ae466900780ffdf53177401cebc4b4b` |
| `CAFD_00000DED_003_015_028.ncd` | 2,590 | `32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4` |

The answer file is the corrected 72-ID file (HF-01 truncation fixed, installed/reference `hfsplus.ko` hashes corrected, real NCD addendum included), matching the requested SHA-256. The ELF, config, ROP report and NCD are copied unchanged from the bundle. The NCD is the raw, car-specific E-Sys NCD read; the bundle's NCD advisory still applies.

## Verification

`MANIFEST.csv` lists every file in this folder except itself (21 data rows: the 20 requested files plus this README) with its byte size, SHA-256 and source reference. The manifest itself is not self-hashed.

## Status

- **v19 is still offline-build only.** No v19 monitor log, root proof or field result exists; v17 and v18 monitor states ended with `success=false`. There is no validated USB root shell on the 08 car.
- No exploit was run against the vehicle while assembling this folder, and the vehicle was not touched. Compiling the folder only copied files that already existed on disk.
- The owner-approved bundle and the v19 package remain unchanged.
