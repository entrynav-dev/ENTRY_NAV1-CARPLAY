# EVFS stock restore and vehicle-coding preservation

**Date:** 2026-12-30  
**Status:** restore method and offline kit checker. No stock-EVFS reflash or
end-to-end restore has been executed. Both the first developer's public
restore command and the second developer's private stock fallback exist, but
neither path has been bench-validated end to end.

## Bottom line

The original EVFS is the ordinary stock `SWFL_00002465` container, not a
car-specific backup. Its exact 130.026.001 image has SHA-256
`6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`
and is already available locally. Reflashing it restores the EVFS container and
its stock debug manager. It does not remove the separate `/var` debug switch or
restore the car's coding.

The complete unwind therefore has four parts:

1. flash the stock EVFS with a reviewed raw-UDS client;
2. restore the car's own pre-flash NCD/CPS and six `/coding` files;
3. restore the original `/var` switch state and remove research-only access;
4. resolve the remaining F101 SVK entry with E-Sys/SVKManager if a stock
   reflash does not restore it.

Parts 1–3 form the proposed procedure. Part 4 is **not solved** by this method.

| Item | After stock-EVFS reflash | Status |
|---|---|---|
| EVFS container and `debug_mode_manager-3.9.0` | Stock image restored; expected `CheckMemory` result `71 01 02 02 00` | Supported by both stock-capable clients; not executed end to end |
| NCD/CPS and six `/coding` files | Overwritten again by the stock EVFS flash; must be restored from that car's pre-flash backup | Backup, dry-run and manual restore operations were used on the second car; the complete wrapper was not rerun |
| `/var` debug switch and research keys | Normal `/var` content survives the EVFS flash | Must be restored or removed explicitly |
| F101 entry for `SWFL_00002465` | Left as `TYPE_46_46464646_070_070_070` after the reported patched-flash/coding restore | Open; E-Sys/SVKManager may be required |
| Vehicle identity and software inventory | F101 raw data and F15A can be preserved before flashing | Backup is possible; automatic SVK restoration is not implemented |

Do not treat a stock reflash as a complete factory reset.

TRACE=01/HUTR=01 is a separate CAFD coding change, not part of this EVFS
chain. It is not required for the stock flash, the coding backup, or the first
root window. The [TRACE scope](#why-trace01-is-not-part-of-the-evfs-run) is
explained below.

## What to preserve, and when

There are two capture points:

- **Before any flash, over ENET:** the stock EVFS image, NCD/CPS, `/coding`,
  F101/SVK snapshot and F15A.
- **At the first patched-EVFS root window, before finalizing:** the original
  `/var` state, including the existing debug switch and any research-only
  files.

`/var` cannot be captured from the stock car through the intended interface:
there is no root SSH yet. The reported bootstrap code path makes
`check_and_write_debug_mode(true)` see debug mode through the patched
`check_debug_mode()` and skip rewriting the switch. The original `/var` state
should therefore still be present at that first root window. Verify the bytes
before running the finalize step; do not assume the original switch was the
field value.

### 1. The stock EVFS image

Keep an exact copy of the PSdZData file:

`swfl_00002465.bin.130_026_001`

Its required SHA-256 is
`6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`.
Two local copies have been verified against that hash. Do not substitute the
rebuilt patched image.

### 2. The vehicle's pre-flash coding

On the unmodified car, use the private coding helper's `backup` operation over
ENET. Do not wait for root; this is a pre-flash, stock-state backup. It records:

- one `entrynav_original_*.json` containing NCD groups 3000–3007 and CPS 37FE;
- the six reconstructed `/coding` files;
- `F101.raw`, `F101.hex`, `F101-svk.txt` and the car's F15A;
- `metadata.json` and `SHA256SUMS.txt`.

The backup must come from the same car that will be restored. The helper checks
for valid NCD state, the expected BTLD/CAFD/SWFL baseline and a recorded
component count. A backup made after the F101 placeholder appears is diagnostic
only and must not be the original restore source.

Keep this directory private. It contains a VIN, F15A, CPS and the car's coding.
Do not copy one vehicle's backup to another.

### 3. The original persistent state — at first root, not before

At the first root window, **before the finalize step changes it**, record whether
`/var/opt/firewall/switch` existed and save its exact bytes. Copy any other
research-only `/var` files that will need cleanup, such as investigator SSH
keys, and inventory services or data installed under `/var`.

The known field value is `02 1D`; the debug value is `04 86`. A missing file
selects the field/default behaviour. Record the actual original state rather
than assuming it was the field value. If it cannot be recorded, restoring a
field-mode switch is a fallback, not proof that the exact original state was
recovered.

The private finalize helper writes the debug switch; it does not preserve the
previous value. Capture it first.

### 4. Keys and helper scripts

The L3 programming key, NCD key, root credential and private helper scripts
must remain in private, access-controlled storage. They must not be added to the
restore kit or public archive.

## Offline restore-kit check

The public [restore-kit checker](../tools/evfs_restore_kit.py) verifies the stock
image and the private coding backup without reading keys or contacting a
vehicle:

```sh
python3 tools/evfs_restore_kit.py \
  --stock-swfl /path/to/swfl_00002465.bin.130_026_001 \
  --coding-backup /path/to/private/backup-directory
```

It checks the stock SWFL size, header and SHA-256; every entry in the backup's
SHA-256 manifest; the NCD group/CPS lengths and reconstructed `/coding` bytes;
the recorded NCD validity; the F101 snapshot hash; the F15A backup; and the
pre-flash BTLD/CAFD/SWFL_00002465 records. It rejects a diagnostic
`--allow-modified-f101` backup, a missing CAFD and a `TYPE_46` placeholder.

Its success summary intentionally does **not** print the VIN, F15A or switch
bytes. It also does not replace the private helper's cryptographic NCD
verification, and it does not flash or write anything.

## Public and private client differences

The first developer's [public repository](https://github.com/BimmerSLO/entrynav1)
contains an MIT-licensed CLI with `build`, `preflight`, `unlock`,
`root-window` and `restore` commands. Its README says the underlying manual
steps were bench-verified, but the packaged CLI has not been rerun end to end.
Its documented workflow targets Windows with PuTTY; it is not a native macOS
implementation.
For recovery, its `restore` command has four important limits:

- it runs preflight first and requires F101 to still report BTLD `00001ABA` and
  EVFS `SWFL_00002465_130_026_001`; it has no assume-BTLD fallback;
- `--f15a` defaults to the reference unit's 13-byte value, so this car's own
  fingerprint must be supplied;
- it has no charger-voltage gate and no automatic post-flash cleanup; and
- it does not clear `/var/opt/firewall/switch`. After it flashes stock EVFS,
  an existing `04 86` switch still selects debug mode. Its printed “normal
  field mode” message is therefore not a complete field-mode restore. It also
  does not restore NCD/CPS, `/coding` or the F101 SVK entry.

The second developer's private client adds automatic reading of each car's F15A,
a DME-voltage gate, image allow-listing and post-flash cleanup. Its stock-image
`--assume-btld` fallback accepts an explicit saved F15A, but that fallback was
prepared and not executed. It is the more appropriate client for this car, but
it is not a proven brick-recovery tool either.

Do not mix the two patch-image variants or their paired tools:

- the first developer's public builder produces `a44b39…`; and
- the second developer's builder, and this repository's builder, produce
  `2e575f98…`.

Both are bench-tested on their respective 130.026.001 units. The exact reason
UBIFS tolerates the index/CRC differences in the first image is unresolved;
this project uses the second image because it matches the second-car flashing
and restore workflow.

## Restore order

These steps are for the bench after the backup and stock image are frozen and
the kit check passes. Keep the charger connected and do not interrupt the
multi-minute write.

### 1. Flash the stock EVFS

Use the reviewed second-car private client with the stock image and the car's
own F15A. It already recognises the stock hash and performs post-flash cleanup.
Pass the stock image's exact SHA-256 and use its voltage gate. Its documented
`--assume-btld` mode is restricted to the stock image and an explicit saved
F15A, for the case where the unit no longer answers F101/BTLD. The first
developer's public `restore` command is an alternative only under the limits
above.

If the unit still boots and answers identification, use normal identification.
Do not use the assume-BTLD fallback merely because identification is slow.

The raw flash intentionally takes time. A dark display after reset is treated
with the client's flash-mode/CommunicationControl cleanup before any other HMI
or image change.

### 2. Keep the debug switch until coding is restored

The `/var` partition is separate, so the debug switch survives the stock EVFS
flash. With the switch still set to `04 86`, the restored stock debug manager is
expected to return root SSH. That is useful during the repair: the coding
restore needs root to write `/coding`.

Do not switch back to field mode yet. If SSH does not return after a successful
stock reflash, do not churn the flash or the switch. Diagnose via the direct
diagnostic connection or restore the coding with E-Sys before disabling debug.
This ordering is a key bench-test item.

### 3. Restore NCD/CPS and `/coding`

Run the private coding helper's restore operation for this car's original
backup:

1. run its `--dry-run` first; this verifies the backup, private keys and target
   VIN without writing;
2. run the restore once dry-run passes.

The helper validates the NCD signature, writes NCD/CPS, waits for the reset,
uploads all six `/coding` files as root, reboots and verifies CAFD, the NCD
signature and byte-identical `/coding`. It saves the current `/coding` files
under `/var/backup-coding-*-pre-restore` before writing.

If the target VIN cannot be read, stop unless there is a deliberate bench
exception. The restore helper treats VIN mismatches as fatal by default.

### 4. Verify the normal coded state

- CAFD `00000DED_003_015_041` is present.
- The NCD signature is valid and the six `/coding` files match the backup.
- The full iDrive menu is back and HMI is active.
- FIS reports valid and the stock `CheckMemory` result is `71 01 02 02 00`.
- The stock debug manager is the image's `85d94a…` build, mode
  `4750`/setuid root:udsdiag.
- F15A still matches the pre-flash value.

Then inspect F101 for `SWFL_00002465`. If it still shows
`TYPE_46_46464646_070_070_070`, the coding restore is not a full SVK restore.
Use E-Sys/SVKManager or the equivalent authoritative repair; do not reflash the
EVFS again for that field.

### 5. Return `/var` to field mode

Only after the coding and all required root work is finished:

- restore `/var/opt/firewall/switch` to the recorded original bytes and mode;
- if it did not exist originally, remove it; do not create `02 1D`;
- remove investigator-added SSH keys and any CarPlay/research service or data
  under `/var` that is listed in the pre-finalize inventory;
- save a final root-owned list of the remaining `/var` changes while access is
  still available;
- reboot and verify that the unit starts normally with SSH closed.

Do not disable the switch before coding restoration, or the root SSH needed for
the final `/coding` upload may be gone.

### 6. Final acceptance

A restore is not complete until all of these are recorded:

- stock EVFS and stock debug-manager hashes;
- stock `CheckMemory` and FIS status;
- NCD signature, CAFD, full menu and all `/coding` bytes;
- pre-flash F15A and F101/SVK comparison;
- `/var` switch state and absence of research-only services or keys;
- SSH closed in normal field mode;
- a clean cold reboot with no flash or debug state.

If the F101 entry still differs, label the result as **coding restored, SVK
entry open** rather than fully restored.

## Where E-Sys fits in recovery

E-Sys is useful, but it is not a single substitute for the stock image,
vehicle-specific coding backup and a bootloader that still answers.

- **Stock EVFS reflash:** E-Sys is not required if the unit still answers
  diagnostics. Both raw-UDS clients accept the exact stock image. The public
  client's restore path is still unexecuted end to end, and the private
  client's stock fallback was not executed. If BTLD/UDS no longer answers,
  E-Sys cannot reach the unit either.
- **Coding restore:** after a successful stock reflash, keep the debug switch
  so root SSH returns, then restore NCD/CPS and `/coding` with the private
  coding helper. This does not need E-Sys. If root cannot be obtained but the
  unit still answers diagnostics, E-Sys coding is a plausible repair route.
  It is not a drop-in reader for this project's custom backup, and the
  `/coding` upload still needs root SSH. A fresh E-Sys coding session must be
  tested rather than assumed to reproduce the saved files.
- **SVK/F101:** E-Sys or SVKManager is the named repair route for the
  `SWFL_00002465` `TYPE_46` placeholder. E-Sys is not installed in this
  workspace, and this repair has not been validated on our car.
- **A true brick:** if the bootloader no longer answers, neither E-Sys nor the
  raw client can recover the unit. UART/JTAG or direct storage access would be
  required.

So E-Sys is valuable insurance for coding and SVK repair on a responsive
head unit, but it does not make the first EVFS flash safe or replace a
recoverable bench.

## Brick recovery limits

The second-car private client can flash the stock image through the captured
raw-UDS sequence, including a prepared fallback that assumes BTLD `00001ABA`
and uses a saved explicit F15A. That fallback was prepared but **not executed**
on the second car. The first developer's public CLI has a `restore` command,
but its preflight requires the unit to still report the expected BTLD and EVFS
inventory, so it is not a fallback for that situation.

There is still no verified blind recovery for a dead BTLD or storage failure,
and no UART console available on this unit. A spare with a full backup and a
tested physical recovery path is required before risking the daily car. Do not
describe the stock image as an unconditional brick-recovery guarantee.

## Automation and verification status

The first developer's public repository now includes automated `unlock` and
`restore` commands. Its README states that the underlying steps were executed
manually and that the complete CLI has not been rerun end to end. Its
preflight-dependent restore does not cover a unit that can no longer report
the expected inventory, and it does not restore field mode, coding or SVK.

The second developer's private client has the stronger per-car safety checks
and a prepared but unexecuted assume-BTLD stock path. The coding restore wrapper
was also not rerun end to end, and the SVK entry remains open. No single chain
has been demonstrated from a bricked state back to a normal field-mode unit.

This repository therefore does not add another destructive wrapper. The
offline checker is deliberately read-only; the flash and coding commands
remain separate, explicit operator actions until a full bench restore is
demonstrated.

## Why TRACE=01 is not part of the EVFS run

CAFD group `3004`, byte `0x30040B` is the TRACE/HUTR value. Setting it to
`01` selects hybrid field mode with DLT logging. It does not start `sshd`,
provide programming access, or change the EVFS trust boundary.

The EVFS flash uses programming session 02 with the BTLD L3 key and the car's
own F15A. It does not require a coding write. Testing TRACE coding in the same
session would add a second variable and alter the very coding baseline the
restore method is preserving.

The private installer contains a direct HUTR=1 write path with NCD/CPS
verification and rollback, and one 130.026 car is reported to have been coded
from TRACE=00 to `01` with a normal NCD. That shows the coding change is
feasible, but it is a separate experiment and has not been run on our car.
The complete coding-backup restore helper expects root SSH for the `/coding`
upload, so a failed coding write on a stock unit cannot complete the full
wrapper restore without another route back (for example E-Sys or a bench
recovery).

Leave TRACE at its current value during the first EVFS run. If DLT is needed
for the later KISU observation work, test TRACE=01 on the spare only after the
EVFS coding restore path is proven, and restore the original NCD/CPS baseline
afterwards.

Related records: [second-car handoff](evfs-second-car-handoff-2026-12-30.md),
[EVFS evidence assessment](evfs-evidence-assessment-2026-12-30.md),
[first developer's public implementation](https://github.com/BimmerSLO/entrynav1),
[experiment register](experiment-register.md), and
[restore-kit checker](../tools/evfs_restore_kit.py).
