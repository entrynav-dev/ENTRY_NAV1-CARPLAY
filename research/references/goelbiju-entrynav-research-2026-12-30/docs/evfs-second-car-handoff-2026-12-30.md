# Second-car EVFS handoff assessment — 2026-12-30

**Status:** a second developer has reported a successful EVFS bootstrap,
finalization and coding restore on a second `130.026.001` vehicle. This project
still has not flashed a vehicle. The handoff package is private and contains
private keys, a root credential and vehicle-specific data; only this sanitized
assessment is public.

## What was supplied

A private handoff package contained:

- the flash, finalize, diagnostic-cleanup, coding backup/restore and CarPlay
  probe scripts;
- a patched EVFS image,
  `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`,
  and a stock EVFS recovery image;
- reports describing a second car's flash, dark-display cleanup and coding
  restore;
- private L3 and coding keys and the project's root credential.

The archive, English companion and sources companion were checked. The archive
`MANIFEST.sha256` matched **77/77** files and the package
`SHA256SUMS-VERIFIED.txt` matched **69/69** files. The companion documents match
the package copies by SHA-256. The raw flash/live logs referenced by the reports
are not included in the handoff package.

## Reported result on the second car

The second car is a 2018 F31 316d with HU_ENTRYNAV, software `130.026.001`,
BTLD `00001ABA`, CAFD `00000DED_003_015_041` and 23 SVK entries. Its initial
EVFS was stock. The report says:

| Stage | Reported result |
|---|---|
| EVFS flash | **Succeeded.** The car's own 13-byte F15A was read from F101 and accepted. 7,403 blocks were transferred in 1,546.8 s. `CheckMemory` returned `71 01 02 02 01` (mismatch) and the unit was reset. |
| Temporary root | Root SSH returned after about 61 s on the patched-EVFS boot. |
| Finalization | `/var/opt/firewall/switch` was set to `04 86`, the stock `debug_mode_manager-3.9.0` (`85d94a…`) was restored and the unit rebooted. SSH returned and `debug_mode_manager status` reported `debug`. |
| Display | Remained dark after the flash until residual flash/CommunicationControl state was cleared. The HMI was running; the panel/backlight was not. The cleanup brought the display back immediately. |
| Vehicle coding | The raw EVFS flash had overwritten the vehicle-specific `/coding` files and damaged the SVK: CAFD was missing and the NCD signature was invalid. Restoring the owner's NCD/CPS backup and reconstructing the six `/coding` files restored the full iDrive menu. |
| Final state | Full menu restored, NCD signature valid, CAFD present, root SSH active. `SWFL_00002465` still appears in F101 as `TYPE_46_46464646_070_070_070`; that SVK entry remains an open E-Sys/SVKManager repair. |
| CarPlay | **Not installed.** No service or `/var/local/data/EntryCarPlay` was present. A NEON-free payload passed the Apple authentication probe, but test-clip visibility with the display on and HMI/video integration remain unproven. |

## Findings that change our working assumptions

### 1. The dark display was a cleanup problem, not evidence against the EVFS image

The raw flashing sequence left `flash mode` and CommunicationControl
(`28 01 01`) active. The HMI was rendering, but the display/backlight stayed
off. Clearing the residual modes (`flash mode off`, `28 00`, `85 01` and the
default session) turned it back on immediately. The updated flasher now runs
that cleanup automatically after reset. If a display stays dark after a raw
flash, run cleanup before changing HMI, PWM or image assumptions.

### 2. The EVFS flash overwrites vehicle-specific coding and SVK

This is the most important operational correction. The EVFS image contains
`/coding` and the software inventory. Flashing the whole EVFS image resets them
to generic/stock defaults, even though BTLD itself is untouched. On the second
car this removed CAFD, invalidated the NCD signature and reduced the visible
menu.

Consequences:

- Take a pre-flash backup of the car's **NCD/CPS and all `/coding` files**.
- After flash/finalize, restore that same car's NCD/CPS and `/coding` files.
- `SetMMFactoryCoding`/generic coding is **not** a substitute.
- A coding backup is vehicle-specific; never write one car's coding to another.

The restore helper also archives the F101 raw response and SVK list, but it
does not write the complete SVK back. The placeholder entry for
`SWFL_00002465` remained in the final result. Treat the coding and SVK as two
different recovery problems; the [stock-restore method](evfs-stock-restore-2026-12-30.md)
records the open SVK repair.

The handoff includes a preflight backup and restore helper. Its backup and
dry-run paths were run on the second car; the underlying restore operations
were executed manually, but the complete wrapper restore was not rerun end to
end. Review and bench validation are still required.

### 3. Our earlier EVFS image candidate was not correct

The corrected second-car image is
`2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`
(patched UBI `4ca5737b…89bc`; patched manager `0ed3d47b…3a8c0`). Our earlier
candidate (`7cb624db…0bad9`) is **superseded and must not be used**. It omitted
the active TNC index-branch length/CRC update for the modified UBIFS data node
and used an LZMA stream with an end-of-payload marker rather than the stock-like
known-size stream.

The local [EVFS builder](../tools/evfs_patch_builder.py) has been corrected.
Its C helper [lzma1_noeos.c](../tools/lzma1_noeos.c) uses liblzma's LZMA1EXT
filter to write the known-size stream without the end marker. Rebuilding from
the exact stock SWFL now reproduces the handoff's patched image **byte for
byte**, including the index-branch update. This validates the image-building
path offline; it does not validate a flash on our car.

### 4. F15A is read from each car, and voltage is gated

The tested client reads the car's own 13-byte F15A from F101 and refuses to
continue if the fingerprint is absent or `2E F15A` is not accepted. The second
car's value differed from the earlier unit. Do not copy the reference unit's
F15A.

The flasher also refuses to start below 13.0 V on two DME readings. The
second-car run was done with the engine running at about 14.9 V; the flash takes
roughly 26 minutes and must not be interrupted.

## What remains open

- **Our own car (and any bench unit)** has not yet been flashed or validated.
  Its SVK composition and F15A differ from the second car. Use its own preflight
  readings and its own coding backup.
- **Stock-EVFS recovery after a brick was not executed.** The handoff describes
  the stock recovery command and says it was prepared, but it was not run on the
  second car. Our project still needs a proven physical/software restore path.
- **Cold-power persistence** of `/var/opt/firewall/switch` and behaviour across
  later software updates have not been verified.
- **After restoring the original manager, CheckMemory was not re-run**, so the
  final value remains unrecorded. Coding restore fixed CAFD/NCD, not that
  container check.
- **F101 still shows a `TYPE_46` placeholder for `SWFL_00002465`.** Repair needs
  E-Sys/SVKManager or an equivalent authoritative tool; do not reflash to fix
  it.
- **Raw logs were not supplied** with the handoff. The second-car result is a
  detailed developer report plus a reproducible image, not raw-log verification
  by this project.
- **CarPlay is not installed or finished.** The test clip was never tested with
  the display on, and EntryNav1 HMI/video integration is unsolved.

## Project position

The EVFS method now has two developer-reported successful units: the original
bench unit and the second F31 test car. The second car restored its overwritten
coding from its own pre-flash backup and brought the full menu back. The
remaining blockers for touching our own car are not the L3 key, the builder or
the image; they are the coding backup/restore workflow, a proven
brick-recovery path, and a controlled first run on a spare.

See [evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md),
[psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md) and
the [experiment register](experiment-register.md) for the earlier evidence and
open tests.
