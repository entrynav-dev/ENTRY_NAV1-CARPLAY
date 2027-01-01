# Verified results (bench unit, 2026-12-29/30)

No VIN, passwords, keys or firmware bytes are reproduced here.

## Hashes

| Artifact | Size | SHA-256 |
|---|---:|---|
| stock `swfl_00002465.bin.130_026_001` | 30,223,722 | `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7` |
| patched EVFS SWFL (builder output) | 30,223,722 | `a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5` |
| original `debug_mode_manager-3.9.0` | 29,052 | `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4` |
| temporary patched debug manager | 29,052 | `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0` |
| original debug manager MD5 | — | `4bf630dede9ac52c48c01191f41ec398` |
| temporary patched debug manager MD5 | — | `0c2a961fd1a9165b6e412770daf05a4c` |

The builder was tested: it regenerated the patched SWFL byte-for-byte and produced the
`a44b39…` hash above from the stock `6ed24c…` file.

## Observed final state after the switch method

After restoring the original debug manager bytes and rebooting from the temporary root
window:

- SSH root login: `uid=0(root) gid=0(root) ...`
- `/bin/debug_mode_manager-3.9.0`: mode `-rwsr-x--- root udsdiag`, 29,052 bytes; original
  SHA-256 and `cmp -s` with the uploaded original matched.
- `/var/opt/firewall/switch`: `04 86`, two bytes, 0644 root:root.
- Uptime on one boot advanced from **64.59 s to 110.85 s** without a reset loop.
- Later, after user E-Sys coding, SSH reopened at a new HU IP (`203.0.113.78`) and root login
  worked again: `/proc/uptime` read **69.90 s**, then **657.91 s** later on the same boot and
  **1559.66 s** in a later check.
- SVK after coding: **24 entries**, including `CAFD_00000DED_003_015_041`.
- `debug_mode_manager-3.9.0 status` printed `debug`.
- `fis_client get_scan_status` returned `FisState: 3` and the FIS daemon responded.
- `/proc/mounts` for `/var`:
  `/dev/mmcblk0p1 /var ext4 rw,nosuid,nodev,noexec,noatime,nodiratime,user_xattr,commit=21600,barrier=1,data=ordered 0 0`
- SSH was `SSH-2.0-OpenSSH_5.2` on TCP 22.

## CheckMemory

- Patched EVFS flash: `71 01 02 02 01` (expected mismatch because the SWE descriptor was
  left stock).
- Stock EVFS restore: `71 01 02 02 00`.
- After the final in-place debug-manager restore (the working method), CheckMemory was not
  re-run. The EVFS container remains the patched flash; only the file content is restored.
  The relevant live checks after the final method were the FIS response, original file MD5,
  switch content and stable SSH after reboot.

## What has not been tested

The new `entrynav1_ssh_unlock.py` wrapper was tested for syntax, CLI help and the offline
builder (exact hash match). Its complete flash → root-window → restore → reboot path has
**not** been run end-to-end as a single command; the unit was not reachable when this package
was prepared. The steps it automates were each executed manually on the bench and produced
the results above.

Before relying on it, test on a bench unit with a known-good stock SWFL/E-Sys recovery path
and confirm the 8-byte reverse equals the original manager hash.

## 2026-12-30 multi-version update

All three stock `swfl_00002465` versions were patched and SHA-256 verified offline through
`entrynav1_evfs_patch.py`:

- `010_006_019` -> `f18c8bb9d6cc610edd8392f7543e9b37d4eccb9f1d6abbaf5a4e7ce782de18b6`
- `130_016_001` -> `bcdc06fba654505c7d6a5b5555b456de5a94a47a88123b26463d41c00f6dd870`
- `130_026_001` -> `a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5`
  (the only one that has also been booted on the bench)

`tests/test_evfs_builder.py` rebuilt all three from the local PSdZData stock files and
matched these hashes. The 130_016_001 build uses LZMA preset 7 (16 MiB dictionary) to fit
its fixed stream slot; the 3.5.0 build uses the equivalent `mov r0,#0; mov pc,lr` stub to fit
its 2,040-byte UBIFS slot. Neither of these two new versions has been flashed on hardware.

The Tkinter GUI (`entrynav1_ssh_unlock_gui.py`) was smoke-tested with the local INI and a
synthetic supported inventory: it loaded config/key status, populated the SVK tree,
highlighted BTLD/EVFS rows, showed the patchable banner and enabled the unlock button.
The local `entrynav1.ini` contains real values and remains untracked (`.gitignore`); only
the placeholder `entrynav1.example.ini` is committed. A real HU connection for the GUI
could not be tested because the unit was offline.

## SSH Exploiter validation (2026-12-30)

`ssh_exploiter.py` was added as a separate PSdZData-driven GUI. Against the local
PSdZData it found the three `swfl_00002465` versions and derived both L3 and L4 RSA
private keys for BTLD 00001ABA in memory (1024-bit each); the derived values exactly matched
the separately extracted local key files. It scanned the selected stock EVFS UBIFS and
found the root crypt hash in all three builds: `des-crypt` for 130_016_001 and 130_026_001
and `md5-crypt` for 010_006_019. The known root password verified against both DES hashes;
a wrong password was rejected. No password or key value is logged.

The full 10-test suite passed (including the earlier builder/config/inventory tests) once
`ENTRYNAV1_TEST_PASSWORD` was supplied through the local private reference. The new
`--self-test` mode also passed inside the frozen `SSH_Exploiter.exe` (PyInstaller one-file
windowed), proving the bundled Crypto/cryptography/Pillow/passlib/lzo stack works. The
frozen GUI was smoke-tested with real PSdZData plus a synthetic HU inventory; the live
vehicle connect path could not be re-tested because the bench HU was offline.
