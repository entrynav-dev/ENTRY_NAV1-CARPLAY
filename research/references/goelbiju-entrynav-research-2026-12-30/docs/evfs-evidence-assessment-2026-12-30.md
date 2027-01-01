# Developer evidence assessment — EVFS patch, stable switch and root SSH

**Date:** 2026-12-30  
**Source:** developer-provided `REPORT.md` and a sanitized 13-file evidence
archive, supplied by the owner. Extracted privately; not committed. The
archive's 12-entry SHA-256 manifest verified. The report's SHA-256 matched both
the archive copy and the standalone copy. No firmware, VIN, root password or
L3 private key was included. IP addresses, host-key fingerprints and developer
paths are present in the raw pack and remain private.

**Second-car update:** a later private developer handoff reports a successful
EVFS flash and finalization on a second F31 316d. That run also showed that the
raw flash overwrites vehicle-specific `/coding` and SVK, and that a dark display
after the flash was caused by residual CommunicationControl state and cleared by
cleanup. The second developer's corrected builder and our public implementation
reproduce that car's hardware-tested image (`2e575f98…`). See
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).
The original assessment below remains the first-unit evidence record.

**Status:** two developer units (one bench unit in this pack and one car in the
later handoff) are now reported successful. We have not reproduced the chain
on our own car. One of the first-unit's open points—whether a replayed F15A
would work on another unit—was addressed by the second car reading and using
its own fingerprint.

**Later PSdZData check:** the owner's F30 EntryNav1 PSdZData v4.63.11 subset
has now been checked. The stock EVFS/manager hashes, FIS record and patch bytes
match this evidence; an offline rebuilt UBI extracts the expected patched
manager. See
[psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).
The owner subsequently supplied the derived L3 key privately; it passed the
captured-response self-test. The PSdZData tree itself still does not include
the E-Sys `resource.jar` logo images that would be needed for a fresh
derivation.

## Bottom line

The 2026-12-30 report resolves the E-Sys question:

- **E-Sys was not required for version alignment or programming
  authorisation.** The bench unit already had the exact 130.026.001 inventory.
- E-Sys was used to observe the EVFS flash PDU sequence and later to repair
  CAFD/SVK state. The second-car handoff established that the raw EVFS flash
  itself overwrites `/coding` and the SVK record. The second car restored
  NCD/CPS and `/coding` from its pre-flash backup; the F101 SVK entry
  remained a placeholder.
- The patched EVFS was written with a custom raw HSFZ/UDS client, using
  Programming session 02 and L3 SecurityAccess from the BTLD `00001ABA` key.
- The E-Sys run did not change any SWFL/HWEL/BTLD/CAFD version. It removed four
  old `TYPE_C0` app-update records and re-flashed/coded the HU as stock.
- After the temporary patched-EVFS boot, the developer wrote the two-byte debug
  switch `/var/opt/firewall/switch` = `04 86`, restored the original
  `debug_mode_manager-3.9.0` byte-for-byte, rebooted, and root SSH returned
  under stock code. FIS was reported clean.

For our car, the EVFS SWFL and `debug_mode_manager` hashes were later verified
from PSdZData v4.63.11, and the owner supplied the L3 key privately; it passed
the captured-response self-test. The second car used its own F15A from F101
successfully. Our remaining checks are the car's own coding backup, a spare
bench, the full cleanup/restore flow, brick recovery and the residual F101
`TYPE_46` placeholder.

## What the evidence confirms

### E-Sys environment (diagnostic run, not a prerequisite)

The report names E-Sys 26.10.x, PSdZ job library `005.063.003` dated
2026-02-03, and target selector `F020_26_07_530_V_004_000_000`
(`F020-26-07-530`), with `F020-26-03-550` also offered. It says only
`HU_ENTRYNAV` was flashed in that window, with no other ECU. The package-release
label of the PSdZData tree is not stated. This E-Sys run was used for the PDU
trace and later CAFD/SVK repair; it was not needed for the raw EVFS write.

### Version compatibility

The successful unit's base inventory has the same relevant identifiers as the
owner's car:

| Component | Successful unit | Owner car |
|---|---|---|
| HWEL | `00001703 004.002.001` | `00001703 004.002.001` |
| BTLD | `00001ABA 130.026.001` | `00001ABA 130.026.001` |
| CAFD | `00000DED 003.015.041` | `00000DED 003.015.041` |
| EVFS | `00002465 130.026.001` | `00002465 130.026.001` |
| AFS | `00002466 130.026.001` | `00002466 130.026.001` |
| APPKERN | `0000246D 130.026.001` | `0000246D 130.026.001` |

The same 18 SWFL IDs and versions appear in both inventories. Differences:

- Our `00001DDF` is `255.003.002`; the successful unit shows
  `255.001.139`. This is navigation/map metadata, not the EVFS patch target.
- The successful unit had four extra old `TYPE_C0` entries before its E-Sys
  run, which were removed. Our car already has the 24-entry base inventory and
  no extra `TYPE_C0` entries.

Therefore the owner's car appears to be in the same relevant software state.
The subsequent PSdZData v4.63.11 check confirmed that the stock EVFS SWFL and
manager match the reported hashes.

### Flash sequence

The developer's raw flash log (`patched_evfs_flash_round3.log`) confirms:

1. `10 02` was initially refused with NRC `0x22`. Coding-session L3 auth
   (`27 01`) succeeded but did not make Programming available.
2. The tool applied the E-Sys-style `PrepareVehicleForFlash` preconditions:
   `10 03`, flash-mode activation, energy-mode read, DTC suppression,
   communication control, extended-mode set, then return to Default.
3. `10 02` then succeeded, with the expected reset delay.
4. Programming-session L3 SecurityAccess (`27 11` seed, `27 12` response)
   succeeded with the BTLD `00001ABA` key.
5. The 13-byte `F15A` programming fingerprint was written and accepted.
6. EVFS erase (`31 01 FF00 02 ...`) succeeded.
7. Three download segments were written:
   - 8-byte `48758784` header at `0x03500000`;
   - 30,223,718-byte LZMA stream at `0x03500020` (log: 7,403 blocks,
     1,244.7 s; report's approximate 1,238 s is slightly rounded);
   - 396-byte stock SWE descriptor at `0x07FFFE00`.
8. CheckMemory returned `71 01 02 02 01` (mismatch), then reset was sent.

The report says the stock EVFS re-flash checked correctly
(`71 01 02 02 00`), while the patched image with stock descriptor did not.

### L3 SecurityAccess

The custom client requires `l3_00001ABA.py` containing RSA key values
`L3_N`, `L3_D`, `L3_E` and `L3_MODLEN`. It computes the response over
`MD5(tester_id || BTLD_id || seed)` using RSA-1024/e=3 and sends the
signature in 32-bit words. A captured-response self-test is present.

The L3 key file was **not** included in the evidence archive. The report says it
was derived from local PSdZData. It is not the L5/F028 debug key. The owner
later supplied the specified 1024-bit key privately; it passed the
captured-response self-test and is stored only in ignored private storage.
It must not be committed or posted.

### F15A fingerprint

E-Sys generated a 13-byte fingerprint with `FingerprintHelper`, then wrote it
with `2E F15A`. The log shows the same value at the start of the SVK response.
Our own read-only F101 SVK begins with the same 13-byte field but with older
leading bytes (consistent with a programming date); the trailing nine bytes
are identical. That suggests it is a programming-event fingerprint rather than
a VIN blob, but it does not prove that a value captured from another car is
accepted. We should use our own recorded value or confirm cross-unit reuse on a
bench.

### Stable state

The live-state log and scripts confirm:

- `/bin/debug_mode_manager-3.9.0`: 29,052 bytes, original restored with
  `cmp -s` equal, mode `-rwsr-x--- root udsdiag`.
- `/var/opt/firewall/switch`: two raw bytes `04 86`, mode `0644 root:root`.
- `/var` is a separate `/dev/mmcblk0p1` ext4 rw mount, not EVFS.
- `debug_mode_manager-3.9.0 status` printed `debug`.
- FIS scan output and `FisState: 3` were recorded after the original binary was
  restored; the report treats this as clean.
- SSH root login with OpenSSH 5.2 persisted across reboots and subsequent E-Sys
  coding. Uptime advanced from 69.90 s to 657.91 s on one boot with no loop.
- After the final manager restore, CheckMemory was not re-run. The EVFS flash
  image is still the patched one, though the on-disk manager file is stock.
  FIS file integrity and SWE container integrity are separate.

## Evidence limitations

- The E-Sys log excerpt covers only 17:07:06–17:08:59 and contains one visible
  SWE load line. The scope summary says 13 SWFLs, while the report says 18 SWFLs
  were written. This discrepancy is not material to the patch but should be
  reconciled if a full stock E-Sys restoration is needed.
- The archive contains no full 17:03–17:37 E-Sys log, no original/patched
  firmware, no L3 key, no root password and no L5 key.
- On-device `od` and `sha256sum` were absent; those commands failed. Content
  equality was later recorded by `cmp -s`, and mode by `ls`; the supplied SHA-256
  values were computed from host-side files.
- No second-unit or independent reproduction was provided.
- Persistence was demonstrated across warm reboots and coding, not an extended
  cold power loss or a dealer/KISU update.
- A stock-EVFS reflash while retaining the `/var` switch has not been tested.

## Remaining prerequisites for our car

**Later verification (2026-12-30):** the actual F30 EntryNav1 PSdZData v4.63.11
subset has now been checked. The stock EVFS and `debug_mode_manager` hashes
match the developer's exactly, the FIS record matches, the patch bytes
reproduce the developer's patched-manager hash, and an offline rebuilt UBI
round-trips to the expected patched binary. Full details and hash caveats are
in [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).
The remaining list is therefore:

1. **L3 key — resolved:** PSdZData contains the BTLD `00001aba` entry, and the
   owner subsequently supplied the derived `l3_00001ABA.py` privately. It
   passed the captured-response self-test (RSA-1024, e=3, 128-byte modulus).
   The key is kept only in ignored private storage and is not published.
   Extracting it from scratch would still require the two logo images from an
   E-Sys `resource.jar`, but that is no longer needed here.
2. **F15A — procedure resolved for another car:** the second-car client read
   that car's own 13-byte value from F101 and it was accepted. Never reuse
   another unit's value; our car's own preflight still has to be done.
3. **Coding/SVK backup and restore — mandatory, but only partly solved:** the
   raw flash overwrites the car's `/coding` and SVK record. The second car
   restored NCD/CPS and `/coding` from its own pre-flash backup; the F101
   `SWFL_00002465` entry remained a `TYPE_46` placeholder. Generic factory
   coding is not a substitute, and the backup of the SVK is preservation
   rather than a proven full restore. See the
   [second-car assessment](evfs-second-car-handoff-2026-12-30.md) and the
   [stock-restore method](evfs-stock-restore-2026-12-30.md).
4. **Bench and restore:** a spare identical EN1, stable power, a stock EVFS
   image and a recovery method before our first modified flash. The
   second-car stock-restore path was prepared but not executed, so brick
   recovery remains unproven. The stock image, coding backup, restore order
   and read-only kit checker are now documented in the
   [stock-restore method](evfs-stock-restore-2026-12-30.md).
5. **Image validation:** our earlier rebuilt candidate was missing the active
   TNC index-branch update and used an incorrect LZMA form. The corrected
   builder, using [lzma1_noeos.c](../tools/lzma1_noeos.c), reproduces the
   second car's hardware-validated SWFL exactly. The first developer's public
   builder separately reproduces its bench-tested `a44b39…` image with an
   unmodified index branch; the two variants are described below.

## Public implementations and patch-image variants (2026-12-30)

The first developer's public repository,
[BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1), is available at
initial release commit `70788f5` under the MIT licence. It packages an
end-to-end CLI (`build`, `preflight`, `unlock`, `root-window`, `restore`), the
UDS transport and a builder. Its README states that the underlying manual
steps were bench-verified but that the packaged CLI has not been rerun end to
end.

The second developer's named EVFS tooling repository
`lerngaertenforchheim/carplay-f31-entrynav` is private and returned GitHub
not-found during this review; the second side here is verified against the
supplied private handoff package. The second developer's accessible public
repository is a hardware teardown of a different 110.x/T30 unit, not the EVFS
tooling for the 130.026.001 car.

The two patch images are both bench-tested but differ:

- the first developer's public builder produces `a44b39…`. The manager's
  UBIFS data node reports 2,046 bytes while the active TNC index branch
  remains at 2,043; its stored data-node CRC is the plain CRC32 of the body
  (`0x1c125e6a`) rather than the inverted convention used in the stock image;
  the two pad bytes are `ff ff`; and the LZMA stream is EOS form with the
  known-size header rewritten.
- the second developer's builder produces `2e575f98…`. Both the data node and
  its index branch are 2,046; its stored CRC (`0xe3eda195`) is the inverted
  CRC32 of the same body; its pad bytes are `00 00`; and the stream is
  known-size LZMA1 without an end marker.

The data-node bodies and 1,998-byte LZO payloads are identical, as are the
8-byte size prefix and 396-byte stock SWE descriptor. After decompression the
two UBIs differ in only 11 bytes: the 4-byte data-node CRC, 2 padding bytes,
the 4-byte index-node CRC and 1 byte of the target index-branch length. The
fixed-slot LZMA streams differ at 223,800 byte positions because of the
compression-mode difference.

We reproduced both outputs with the local stock image and private Python
environment. Both units are reported to have booted their respective images.
The exact reason the first image tolerates the unchanged branch is not
established, so it would be inaccurate to describe the index update as
universally required. Our public builder follows the second developer's
internally consistent image because it matches the second-car tooling and
recovery workflow. Our earlier, distinct `7cb624db…` candidate remains
superseded.

The first developer's public `restore` command has recovery limits: preflight
requires F101 to still report BTLD and EVFS `00002465`; `--f15a` defaults to the
reference car; there is no voltage gate or automatic post-flash cleanup; it does
not clear `/var/opt/firewall/switch`; and it does not restore NCD/CPS,
`/coding` or the F101 SVK. It restores the stock EVFS image but not normal
field mode. The second handoff client adds per-car F15A, voltage gating, image
allow-listing and cleanup, with an unexecuted assume-BTLD stock fallback.

## Reproduction outline

1. Verify the stock EVFS/manager hashes and read the car's own F15A.
2. Take a pre-flash NCD/CPS and `/coding` backup for that car, or do not flash.
3. Rebuild with the second developer's builder and check for SWFL SHA-256
   `2e575f98…`.
4. On a bench unit, use the captured preconditions, Programming session 02,
   L3 auth, the car's own F15A, EVFS erase, three download segments, reset.
5. Clear residual flash/CommunicationControl modes; confirm the display and
   HMI return. A dark display is not a reason to reflash or edit the HMI.
6. After root is available, write raw `04 86` to `/var/opt/firewall/switch`,
   restore the original manager in place to preserve its owner/group/setuid
   mode, then reboot.
7. Restore the car's NCD/CPS and `/coding`; confirm CAFD, NCD signature, full
   menu, stock-code debug status, SSH and FIS state. Expect the F101
   `SWFL_00002465` `TYPE_46` placeholder to remain open.
8. Only then test a stock-EVFS reflash while retaining the switch, re-check
   CheckMemory, and run a cold power-loss test.

## Safety

This is still a bench-only procedure. The initial raw flash writes a modified
system image and deliberately fails CheckMemory. A wrong version, LEB mapping,
LZMA length or interruption can brick the unit. A successful stable result
leaves debug mode, an old SSH daemon and a known root credential enabled; keep
it on an isolated link, restrict/rotate access, and plan to disable debug mode
after research.
