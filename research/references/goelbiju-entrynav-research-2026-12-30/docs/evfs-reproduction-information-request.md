# EVFS reproduction: information request for the developers

**Date:** 2026-12-29  
**Purpose:** collect the minimum technical details needed to reproduce the
reported first-generation EntryNav1 EVFS debug patch/root-SSH result on the
owner's car. This is a request for versions, procedure, sanitized logs and
hashes—not credentials, signing keys or proprietary firmware.

**2026-12-30 update — most questions answered.** The developer supplied a
report and manifest-verified evidence archive. E-Sys was not required for
version alignment or authorisation; it captured the EVFS flash sequence and
later repaired CAFD/SVK; the later second-car handoff showed the raw EVFS
flash itself overwrites vehicle-specific `/coding` and SVK. The patched EVFS was written
with raw HSFZ/UDS. The successful unit already had the exact 130.026.001
inventory, and our car's relevant baseline matches. See
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).

**Later second-car handoff:** a separate developer reports the same flash and
finalize succeeding on another F31 316d. That run read its own F15A from F101,
restored vehicle-specific coding and fixed a dark display by clearing residual
flash/CommunicationControl state. The second developer's builder reproduces that car's
hardware-tested image. See
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).

Remaining questions are narrower:

- **answered:** the BTLD `00001ABA` L3 key was supplied privately after this
  request and passed the captured-response self-test. The PSdZData security
  files are present; the E-Sys `resource.jar` logos would only be needed to
  derive the key from scratch;
- **answered:** the owner's stock EVFS SWFL matches SHA-256 `6ED2...`, the
  `debug_mode_manager` matches `85D9...`, and the patch bytes reproduce the
  patched-manager hash. See
  [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md);
- **answered:** the second-car client reads each car's own 13-byte F15A from
  F101 and refuses to continue unless it is accepted. Do not reuse another
  unit's value;
- **new requirement:** take an NCD/CPS and `/coding` backup for our exact car
  before flashing and restore it afterwards;
- whether a stock-EVFS reflash while retaining the `/var` switch preserves
  debug mode and clears CheckMemory;
- whether the `/var` switch survives a real cold power loss and future updates;
- **answered:** a second developer reports success on a second car with a
  different SVK/F15A composition. Raw logs referenced by the handoff were not
  included, and our own car remains untested.

The detailed questions and short message below are retained as the original
2026-12-29 request. Do not resend the old E-Sys-first message; use the
remaining questions above and the [evidence assessment](evfs-evidence-assessment-2026-12-30.md).

## What the owner's car is

Read-only ENET F101/SVK confirmed:

- HWEL `00001703` `004.002.001`
- BTLD `00001ABA` `130.026.001`
- CAFD `00000DED` `003.015.041`
- EVFS `00002465` `130.026.001`
- AFS `00002466` `130.026.001`
- APPKERN `0000246D` `130.026.001`
- 24 SVK records; the installed 130.026.001 SWFL set is listed in
  [owner-unit-baseline.md](owner-unit-baseline.md).

The owner is obtaining PSdZData Full and will verify that it contains the exact
`00002465 130.026.001` etc. before touching the car.

## The immediate ambiguity: “first flash with E-Sys, then patch”

The developer says the trick only works after first flashing with E-Sys,
because the SWFL versions must match. We need to know precisely what that
means. Possible interpretations include, but are not limited to:

1. **Version alignment:** E-Sys flashed stock HU software to a target I-Step so
   the installed EVFS/AFS/APPKERN matched the exact SWFL versions from which the
   patched image was built.
2. **Programming authorisation:** E-Sys established a programming session and
   SecurityAccess that the subsequent raw-UDS patched-EVFS write reused.
3. **Both:** E-Sys changed the installed SWFL set and also authorised the
   subsequent write.
4. **E-Sys itself flashed the patched image** after the baseline flash, rather
   than a separate capture/replay client doing it.

The earlier report described a custom/captured UDS flash of a modified EVFS
with the stock SWE descriptor preserved and `CheckMemory` reporting a mismatch.
We need the exact division of labour between E-Sys and the custom patch step.

## Highest-priority information

### 1. Exact software versions and target I-Step

- PSdZData release and edition used (Full/Lite, e.g. 4.63.22 Full).
- E-Sys version and any launcher/integration level.
- Exact target I-Step/SVT used for the initial E-Sys flash.
- The EVFS SWFL version actually patched and installed: ID, version and
  SHA-256 of the stock container.
- The `debug_mode_manager` size/hash/version and `check_debug_mode()` source
  build.
- Whether a version other than `00002465 130.026.001` was used.

### 2. Before/after vehicle inventory

Please provide a sanitized SVK/SVT or table for each stage:

1. before any E-Sys flash;
2. after the E-Sys stock flash;
3. after the patched-EVFS flash;
4. after restoring the original debug manager.

For each stage, list HWEL, BTLD, CAFD, IBAD/FLSL if relevant, and every SWFL
ID/version present. Specifically answer:

- Did the car originally have a different SWFL set from the patch source?
- What exactly did E-Sys change: only HU_ENTRYNAV's EVFS, the whole HU software
  set, or a full-vehicle I-Step update?
- Did E-Sys update BTLD, CAFD, IBAD or other ECUs? Was re-coding required?
- Which SWFL IDs must match: only `00002465`, all HU SWFLs, or the whole
  vehicle SVT?

### 3. Why the first E-Sys flash is mandatory

- If the car already has the exact same EVFS/AFS/APPKERN SWFL versions as the
  source PSdZData and patch, is the E-Sys flash still required?
- If yes, what does that flash change or establish that was not already present?
- If no, can the patched EVFS be written directly as the first operation on an
  already-matching car?
- Did E-Sys have to be online/authorised (AOS/ISTA token), or was it an offline
  flash with PSdZData? What licence/authorised access is required?
- Was the initial E-Sys flash stock, or did it already contain any modified/
  patched SWFL? If stock, which SWFL/container?
- Did E-Sys finish all programming and disconnect before the patch, or was the
  patch performed while E-Sys held the session? Did the E-Sys-created
  programming session/SecurityAccess authorise the raw write?
- Did E-Sys or a custom tool send the modified EVFS? If custom, what tool and
  how was erase/write authorised?

### 4. Exact flash/authorisation sequence

- The sanitized E-Sys log and/or raw UDS transcript for the initial flash.
- The sanitized UDS transcript for the modified EVFS: session entry,
  SecurityAccess level/seed-key exchange (secrets removed), erase routine and
  addresses, RequestDownload addresses/lengths, block size/delays, CheckMemory,
  reset and retries.
- The reported `CheckMemory` mismatch value and at which point it appeared.
- Whether E-Sys rejected the modified image/check value, and the workaround.
- Did the procedure require E-Sys to remain connected, or does it work
  standalone after the initial flash?
- Did the developer first flash **stock EVFS** with E-Sys and then patch, or
  flash **stock full HU** and then patch? Was "patch" a raw UDS write or an
  E-Sys TAL containing the modified SWFL?
- Any required ignition state, battery support voltage, wait times or special
  bus conditions.

### 5. Patch and rebuild artifacts

- The patcher/rebuild script or sanitized commands that produced the modified
  EVFS from stock SWFL: extraction, LZO/UBIFS node patch, UBIFS CRC, UBI
  rebuild, LZMA wrapper and descriptor handling.
- SHA-256 of the stock and modified SWFL/UBIFS/manager; ideally a binary diff of
  the original and patched `debug_mode_manager`.
- The reported `root_window_actions.py` or equivalent script, with paths and
  commands visible; sanitize credentials.
- The exact target offset/bytes, clearly labelled with the binary version.
- Whether the stock SWE descriptor was preserved in all successful attempts and
  what the final `CheckMemory` status was.

### 6. Stable phase and persistence details

- Exact path and raw content of the debug switch:
  `/var/opt/firewall/switch` = two bytes `04 86` (`0x0486`).
- File owner/group/mode, whether it uses big-endian two bytes only and how the
  stock parser treats extra bytes.
- Filesystem/mount for `/var`, partition/volume and whether it is separate from
  EVFS.
- Exact method used to restore the original `debug_mode_manager` with
  setuid-root mode and any xattrs preserved; raw `cmp`, `sha256sum`, `stat`
  output.
- What happens after a cold power loss/Bus Ruhe, ignition off, battery
  disconnect and a dealer/KISU update? Does the switch persist?
- Is the switch initially absent/zero, and what is the stock field value?
- Did they later reflash the stock EVFS? If so, did the switch survive, did the
  EVFS SWE/CheckMemory match again, and did debug/SSH remain?
- FIS status and DTCs before/after; whether restoring the manager made FIS
  clean while the EVFS container checksum remained mismatched.

### 7. Environment, safety and recovery

- Bench or vehicle? Name only the ECU generation and connection topology (OBD
  via ZGW, direct HU Ethernet, bench power supply). No VIN.
- Hardware used: ENET cable/adapter, laptop OS, battery support, gateway/bench
  state.
- How long the full sequence took.
- What happened on failed boots/attempts; what recovery was proven.
- Whether a stock EVFS reflash successfully restored the car and whether the
  switch had to be removed.
- Any coding backups, FSC/FSCN, CAFD re-coding or side effects.

### 8. Evidence quality

- Raw sanitized terminal/E-Sys logs, not just an AI session summary.
- Original/patched image hashes and the modified manager's size/mode.
- The developer's notes/README versions as of the successful test.
- An independent second-unit run or another person's replication, if available.

## What not to request or publish publicly

Do not request or post VINs, serial numbers, raw vehicle dumps, root passwords,
private/SecurityAccess keys, seed-key material, tokens, CAFD/NCD backups,
proprietary SWFL/SWUP binaries or modified BMW firmware. Share only what the
owner is entitled to and what the source owner permits, preferably privately
and sanitized. We do not need a cracked or leak-sourced E-Sys/PSdZData
distribution.

## Short message to send

> Our EntryNav1 is confirmed at HWEL 00001703 004.002.001, BTLD 00001ABA
> 130.026.001, CAFD 00000DED 003.015.041, with EVFS 00002465, AFS 00002466,
> APPKERN 0000246D and the other SWFLs at 130.026.001. We are obtaining Full
> PSdZData and can match the exact package version. You said the EVFS patch only
> works if the car is first flashed with E-Sys and then patched because the
> SWFL versions must be the same. Please detail exactly what you flashed first:
> E-Sys/PSdZData versions and target I-Step; pre- and post-flash HWEL/BTLD/CAFD/
> SWFL inventory; whether it was EVFS only, whole HU or full vehicle; whether
> E-Sys was needed for version alignment or programming authorisation (or
> both); and whether E-Sys itself or a custom UDS tool wrote the patched EVFS.
> If our car already has the exact same EVFS SWFL version as the patched source,
> is the E-Sys step still required, and why? Please share sanitized E-Sys/UDS
> logs, the exact EVFS SWFL version/hashes, the patcher and root_window_actions
> scripts, the switch path/format/mode/mount and cold-boot persistence/FIS/
> CheckMemory results. No VINs, passwords, keys or proprietary firmware.
