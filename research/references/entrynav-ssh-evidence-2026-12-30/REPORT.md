# EntryNav1 130.026.001 — SSH enablement evidence (sanitized)

Date: 2026-12-30 (Europe/Ljubljana)
Scope: one bench EntryNav1, final working state. No VIN, passwords, private keys or firmware are in this package.

## Bottom line

The E-Sys update was **not a version-alignment or authorisation prerequisite**. The unit already had the exact 130.026.001 inventory before it. The E-Sys run was useful because its PDU log revealed the missing flash sequence (the 13-byte F15A record and the EVFS-specific erase/download layout). The patched EVFS itself was then written with raw HSFZ/UDS, not with E-Sys.

If another car already has the exact same EVFS (`SWFL_00002465_130_026_001`) and the same `debug_mode_manager-3.9.0`, no E-Sys update is needed. You still need:
1. a temporary root route (we used the patched EVFS only for this);
2. write the 2-byte debug switch;
3. restore the original debug manager bytes so FIS stays valid.

E-Sys/coding was only needed later in our run because our manual experiments had left CAFD/SVK incomplete. Subsequent coding restored CAFD (SVK 24), after which SSH was still open.

## E-Sys/PSdZ environment used for the trace

- E-Sys installation: `C:\EC-APPS\E-Sys2610` (E-Sys 26.10.x; release notes file `RELEASENOTES_26.10.01.pdf`).
- PSdZ job library: `005.063.003`, date `2026-02-03 04:22:00`.
- PSdZData root: `C:\Data\psdzdata`.
- Target selector used: `F020_26_07_530_V_004_000_000` (target I-Step `F020-26-07-530`). E-Sys listed both `F020-26-03-550` and `F020-26-07-530` as programmable.
- Update window: 2026-12-29 17:03–17:37 local time.
- Scope from the filtered log: `FlashTask` only for **HU_ENTRYNAV**. No other ECU was flashed in this window. 18 SWFLs were written, then HU coding (`CAFD`).

## Inventory

### Before the E-Sys update (28 SVK entries)

- `HWEL_00001703_004_002_001`
- `FLSL_0000246E_130_026_001`
- `BTLD_00001ABA_130_026_001`
- 18 SWFLs, all `130_026_001`:
  `0000245C, 0000245D, 0000245E, 0000245B, 0000245F, 00002460, 00002461, 00002462, 00002250, 00002251, 0000246D, 00002465, 00002466, 0000225E, 0000225F, 000022C4, 0000268D, 00002468`
- `TYPE_A1_00001DDF_255_001_139`
- `TYPE_0C_0000246A_130_026_001`
- `CAFD_00000DED_003_015_041`
- 4 extra `TYPE_C0` entries (from earlier app updates):
  `TYPE_C0_00001E44_130_009_020`, `TYPE_C0_0000244D_130_008_020`, `TYPE_C0_00001E45_130_025_041`, `TYPE_C0_00002450_130_025_041`

### After the E-Sys update (24 SVK entries)

Exactly the same 24 base entries, namely the HWEL/FLSL/BTLD above, the same 18 SWFLs, `TYPE_A1_00001DDF_255_001_139`, `TYPE_0C_0000246A_130_026_001`, and `CAFD_00000DED_003_015_041`. The 4 `TYPE_C0` entries were removed.

**Version comparison:** HWEL, BTLD, CAFD and every SWFL version were unchanged (all 130.026.001). After later experiments, a further E-Sys run restored CAFD and produced SVK 24 again. Final live state has SVK 24 including `CAFD_00000DED_003_015_041`.

## How the working EVFS patch was written

Tool: `entrynav1_flash_evfs_patch.py` (raw HSFZ/UDS, not E-Sys).
Gateway endpoint: TCP 6801 at the ENET gateway; HU diagnostic address `0x63`.

Sequence after entering Programming session 02 and L3 auth (BTLD 00001ABA L3 private key, not included):

- `27 11 FF FF FF FF` → seed; `27 12` L3 response → `67 12`.
- F15A fingerprint: `2E F15A 26 12 29 8F 04 D2 01 00 00 10 00 00 00` → `6E F1 5A`.
- `31 01 FF00 02 40 07 FF FE 00 06` → `71 01 FF00 00` (EVFS erase).
- Three segments, each via `34` RequestDownload / `36` TransferData / `37` TransferExit:
  1. `0x03500000`, 8 bytes (`48758784`)
  2. `0x03500020`, `0x01CD2BD6` bytes (LZMA stream)
  3. `0x07FFFE00`, `0x18C` bytes (SWE descriptor)
- `31 01 0202 12 40 07 FF FE 00 00 00` → `71 01 0202 01` for the patched SWFL.

No E-Sys process was involved in this upload. E-Sys supplied the sequence trace; the L3 key came from local PSdZData; the F15A record was replayed from the captured trace.

## The two-stage EVFS/root method

### Temporary patch (only to get root SSH)

EVFS `SWFL_00002465_130_026_001` contains `/bin/debug_mode_manager-3.9.0`.
At file offset `0x2C20` (ARM ELF vaddr `0xAC20`, function `check_debug_mode`) the 8-byte instruction sequence was changed to:

```
00 00 a0 e3 1e ff 2f e1   (mov r0,#0; bx lr)
```

This makes automatic mode choose debug; the container was rebuilt, recompressed with LZMA (same 30,223,318-byte stream length padded with zeroes; original 396-byte SWE descriptor preserved), and flashed as above. The unit booted to SSH; checkMemory returned the expected nonzero/mismatch result `71 01 02 02 01`.

### Persistent debug switch (the actual lasting change)

In that root SSH session:

- Wrote `/var/opt/firewall/switch` = two bytes **`04 86`** (big-endian `0x0486`).
- Uploaded the stock `/bin/debug_mode_manager-3.9.0` and restored it byte-for-byte in place (`cat /tmp/dm.orig > /bin/...`); `cmp -s` returned 0. Mode remained `-rwsr-x--- root udsdiag`.
- Rebooted.

With the original binary and valid FIS record, the stock `debug_mode_manager automatic` reads the switch, selects debug, calls `check_and_set_sshd(true)`, installs the debug firewall rule allowing TCP/22 on `eth0`, and writes no new switch value because it is already a valid debug value.

## Exact artifacts and hashes (SHA-256)

- Stock EVFS SWFL `swfl_00002465.bin.130_026_001` (30,223,722 bytes):
  `6ED24C4891B730DE4E983C248D303C4372E6995E2AFB43524F2F000CAE233EB7`
- Patched EVFS SWFL `swfl_00002465_patched.bin` (same length):
  `A44B39FB064CAD42D995DD956989D62603FBC15B07BD5FC7F0C1E8AA0D82E7D5`
- Stock `debug_mode_manager-3.9.0` (29,052 bytes):
  `85D94A165FA624A454A3DE3E322C904BA3724E4CFBA3A977825C4035BA609FC4`
- Patched `debug_mode_manager-3.9.0` (temporary only):
  `0ED3D47B0B122EC6F271D3D07132130D5F6BB914BC630BCD943B6FC14B33A8C0`
- Other intermediate hashes: patched UBI `7C9BF5C6DEE8A4F6A5E27CFC9E9D9743C14EBFC3A5847F0DD42C8FE71B88F0E9`;
  patched UBIFS `E47321DD591D137C0E1C2586E29426FE8AD1D2FD76E2E361788E24A9B80E9E75`.

## FIS, CheckMemory, cold-boot results

- FIS database `etc/fis/db/00003A.xml` contains an integrity record for `/bin/debug_mode_manager-3.9.0` (stored hash `S/Yw3t6axSxIwBGR9B7DmA==`; action `/usr/sbin/default_action`). Modifying the binary is detected; this is why the binary patch is not permanent.
- With the original binary restored, live `fis_client get_scan_status` returned:
  `[ struct { string "swt" int32 0 } ]` and `FisState: 3`.
- Stock EVFS reflash checkMemory: `71 01 02 02 00` (correct).
- Patched EVFS flash checkMemory: `71 01 02 02 01` (mismatch, as expected; the stock SWE descriptor was kept).
- After the final in-place binary restore (with the switch set), we did not re-run CheckMemory; the EVFS flash is the patched one, but the file content is stock again. CheckMemory therefore is not a valid indicator of this final file-level state. FIS is the relevant check, and the system was stable.
- Cold/reboot: after setting switch and restoring original binary we rebooted; SSH came up at a new link-local IP. After subsequent E-Sys coding and another reboot, SSH was still open at `203.0.113.78` (session `01 81`), SVK 24 with CAFD. `/proc/uptime` read `69.90 s` shortly after that boot and `657.91 s` later on the same boot; no reboot loop.
- `debug_mode_manager-3.9.0 status` printed `debug`.

## Switch file path / format / mount (live)

- Path: `/var/opt/firewall/switch`
- Size/content: 2 bytes, big-endian `0x0486` → `04 86`
- Mode/owner: `-rw-r--r-- root root` (0644)
- `/proc/mounts` line:
  `/dev/mmcblk0p1 /var ext4 rw,nosuid,nodev,noexec,noatime,nodiratime,user_xattr,commit=21600,barrier=1,data=ordered 0 0`
- `/var` is a separate ext4 mount from EVFS; it survives reboot and coding. The EVFS patch is not persistent after restoring the original file.

## Reuse boundary

- The binary patch and raw flash addresses are tied to EVFS `SWFL_00002465_130_026_001` and `debug_mode_manager-3.9.0`. Do not use the patched SWFL on a different EVFS version or build.
- For a car already at the exact same software inventory, the E-Sys flash step is not required. E-Sys is optional once you know the session/F15A/flash sequence; it is also useful for recovery/coding if CAFD was lost.
- A different build requires checking its `debug_mode_manager` switch logic/path. The `0x0486` value is a valid debug value if the same `check_debug_mode` formula is present. The rest of the EVFS flash payload/addresses are build-specific.
