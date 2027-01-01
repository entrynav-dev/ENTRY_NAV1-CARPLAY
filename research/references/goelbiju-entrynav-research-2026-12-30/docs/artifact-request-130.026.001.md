# Artifact request — confirmed 130.026.001 EntryNav1

**Date:** 2026-12-29  
**Status (2026-12-30): historical request, largely fulfilled.** The matching F30
EntryNav1 PSdZData v4.63.11 subset is now available and verified, and the L3
key was supplied privately and validated. This document is retained as a record
of what was originally requested; current status is in
[psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md)
and [evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md);
latest findings are in
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).

**Owner unit:** HWEL `00001703` `004.002.001`, BTLD `00001ABA` `130.026.001`,
CAFD `00000DED` `003.015.041`, with EVFS `00002465`, AFS `00002466`, APPKERN
`0000246D` and related SWFL all at `130.026.001`.

**2026-12-30 update:** the developer evidence and logs answer the E-Sys
question: **no E-Sys flash was required for the patch**, and the successful unit
already had the same 130.026.001 inventory. E-Sys was used to capture the EVFS
PDU sequence and later to repair CAFD/SVK. The later second-car handoff showed
that the raw EVFS flash itself overwrites vehicle-specific `/coding` and SVK,
which must be backed up and restored. The raw-UDS
method and stable `/var` switch state are documented in
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).

The stock EVFS and manager have now been verified from the F30 EntryNav1
PSdZData v4.63.11 subset (exact hashes match). The BTLD `00001ABA` L3
programming key was subsequently supplied privately and passed the
captured-response self-test. Fresh derivation via the public extractor would
still need two logo images from an E-Sys `resource.jar`, but that step is no
longer required for our route.
The L3 key, private signing keys, root password and proprietary firmware must
not be posted publicly.

## Which PSdZData release?

PSdZData version, I-Step and SWFL version are three different things. Our car's
F101 read gives the exact SWFL versions to search for; it does not by itself
name one mandatory PSdZData release. Any Full PSdZData release that actually
contains the required SWFL containers at `130.026.001` is usable, regardless of
whether its release label matches the car's old 2015 factory I-Step.

Public evidence identifies these releases as containing the relevant 130.026.001
material:

| PSdZData release | Evidence |
|---|---|
| **4.55.11 Full** | Strongest direct evidence: Mahmoodali's offline inspection selected `00002465`, `00002466`, `0000246D` and `0000225E` at SWFL `130.026.001` from this release and decoded the four pairs successfully. |
| **4.63.11** | The independent cross-check's reference set was 4.63.11 and its static analysis covered 130.026.001, 130.016.001 and 010.006.019. |
| **4.63.22 Full** | Xander reports the full set extracted (341 GB expanded, 146,813 files) and the late-December 130.x analysis uses full EVFS/AFS materials. Exact 2465/2466/246D membership should be confirmed by directory/hash before relying on it. |

**Preferred minimum:** PSdZData **4.55.11 Full**, because the four exact
130.026.001 packages including APPKERN/246D were demonstrated from it in public
documentation. If only 4.63.11 or 4.63.22 is available, use it first if its
`swe/swfl` tree contains the exact package/version directories below.

Do not substitute a newer 130.x version such as 130.045 or 130.027 for
`130.026.001`: a nearby version is a different binary set, and kernel symbols
or branch behaviour may differ. PSdZData Lite is not sufficient for
EVFS/AFS/kernel containers; a Full/authorised extract is needed.

Before extracting, verify a release by checking for the exact package/version
directories/files:

```text
00002465 at 130.026.001   EVFS
00002466 at 130.026.001   AFS/AppFS
0000246D at 130.026.001   APPKERN
0000225E at 130.026.001   HMI/navigation application set (optional first pass)
```

A directory listing showing those IDs and versions, plus the `BINARY-HEADER`
XML identifiers and container hashes, is enough to confirm the right set before
transferring any large files.

### Exact files to source now

PSdZData stores each SWFL as a payload/metadata pair directly under the `swe/swfl`
tree (normally lowercase filenames; some releases vary hex-letter case):

```text
swfl_0000246D.bin.130_026_001
swfl_0000246D.xml.130_026_001
swfl_00002466.bin.130_026_001
swfl_00002466.xml.130_026_001
swfl_00002465.bin.130_026_001
swfl_00002465.xml.130_026_001
```

**These six files are the core minimum:**

- `0000246D` is APPKERN: the boot image containing the 3.1.10 kernel. The
  `.bin` is needed to extract the kernel; the `.xml` identifies the SWFL and
  source ranges/signature metadata.
- `00002466` is AFS/AppFS: the LZMA/UBI UBIFS application rootfs. It is expected
  to contain `debug_mode_manager`, udev rules, KISU binaries/config and kernel
  modules such as `hfsplus.ko` and ASIX modules.
- `00002465` is EVFS/Early Video filesystem: early system services, graphics
  libraries and additional rootfs files. Needed for full debug/network/HMI
  mapping.

Useful optional HMI/media set (same `.bin` + `.xml` pair pattern):

```text
swfl_0000225E.bin.130_026_001   # HMI application tree, HmiMain3D/libs
swfl_0000225E.xml.130_026_001
swfl_0000225F.bin.130_026_001   # HMI_EVA resources; optional
swfl_0000225F.xml.130_026_001
swfl_0000245B.bin.130_026_001   # HMI ENTRYNAV small component; optional
swfl_0000245B.xml.130_026_001
```

`0000225E` is the useful next one after the six core files because public
analysis places `HmiMain3D`, framework libraries and the image-decoder path in
that application tree. `0000225F` and `0000245B` are lower priority for the
shell investigation.

Not needed for the first analysis pass: CAFD/other SWFL IDs (245C etc.),
FLSL/IBAD, navigation map data (`00001DDF`), the full vehicle SVK, FA, SVT or
coding files. If only a complete SWFL folder can be copied, the three core IDs
are the ones to prioritise; the full set will cover them when it finishes
downloading.

Public size references for sanity-checking extraction: decoded APPKERN kernel
is about 4.37 MB; decoded 2465 UBI is about 48.76 MB; decoded 2466 UBI is about
169.74 MB; decoded 225E tar is about 292.57 MB. The PSdZData containers are
compressed and include wrapper/trailer bytes, so their on-disk sizes differ.

## Why this is needed

At the time of this request the branch was confirmed but the exact binaries had
not yet been supplied locally. The matching PSdZData subset has since been
obtained and verified.
Public BMW software updates contain only selected application packages and do
not include the EVFS, AFS rootfs or APPKERN for 130.026.001. PSdZData Lite lacks
the SWFL binaries. Without the matching APPKERN/rootfs we cannot independently:

- verify whether CVE-2012-2319 is present in this build's `hfsplus.ko` or derive
  branch-specific kernel addresses/gadgets;
- disassemble the exact `set_kmodule_asix` / udev / network logic;
- verify the reported KISU control-command path and signature gates;
- inspect `debug_mode_manager`, KISU config, firewall and systemd units.

## Minimum useful artifacts

All should match `130.026.001`; exact hashes and source PSdZData version are
requested. Please share privately and only if legally permitted. Nothing here
will be redistributed publicly or used to bypass BMW server authorisation.

### 1. APPKERN / kernel — SWFL `0000246D` `130.026.001`

- Original SWFL container or extracted kernel image (`zImage`/APPKERN).
- Uncompressed `vmlinux.elf` with symbols if available, and/or `System.map`.
- Kernel configuration (production IKCONFIG if embedded).
- Matching `hfsplus.ko` (or confirmation it is built in).
- SHA-256 of each file and the extraction method used.

For comparison, a public analysis of this branch reports a ZV-compressed
APPKERN expanding to 5,807,812 bytes; exact format/hash should be recorded.

### 2. Root filesystem — EVFS `00002465` / AFS `00002466` `130.026.001`

Specific files or path listing from the extracted tree:

- `/usr/bin/debug_mode_manager` (or exact path/version).
- `/etc/udev/rules.d/96-ethDLink.rules`.
- `startNET.sh` and any interface/network helper it calls.
- ASIX module files/module aliases and load/unload mechanism.
- Systemd units: `fw-debug-mode.service`, `sshd.service`, firewall units,
  `dlt.service`, debug target/units and symlink state under `*.wants/`.
- KISU binaries: `kisuswagnt`, update manager/recovery executable(s) and
  `kisuconf.ini` (including `SIGNVERIFYOPTION` context).
- Firmware integrity database location/format and relevant config under
  `/opt/system/etc/fw/`.

If the whole rootfs cannot be shared, a file listing plus the small named files
above is enough for the first verification pass.

### 3. Optional first-pass metadata

- Sanitized `package-map.json` / manifest for the 130.026.001 packages.
- SHA-256 of source SWFL containers.
- A short confirmation of the extraction tool/version and whether symlinks were
  preserved. (Missing symlinks matter for systemd enablement.)
- Any already-computed `readelf`/symbol summary for `debug_mode_manager`,
  `hfsplus.ko`, KISU binaries or HMI image decoder.

### 4. HMI/media packages (lower priority)

- `0000225E` / `0000225F` `130.026.001` only if needed for cover-art/HMI
  decoder mapping (DevIL/libpng/libjpeg versions, process UID and call path).

### 5. EVFS flash-path evidence (new, separate from PSdZData)

PSdZData provides the stock binary/container, not the ability to flash a
modified image. Please share only if legally permitted and sanitized:

*2026-12-30: most of the following was supplied in the developer evidence pack.
The L3 key was subsequently supplied privately and validated; EVFS/manager
hashes were also verified. Remaining open points are F15A cross-unit
portability, cold-power persistence and the optional stock-EVFS reflash test.
See
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).*

- The exact unit HWEL/BTLD/CAFD/SWFL versions used in the modified-EVFS report,
  and E-Sys/PSdZData versions.
- The E-Sys/UDS EVFS flash log: session entry, erase, RequestDownload
  addresses/lengths, TransferData block parameters, CheckMemory result and
  reset. Remove credentials, seeds/keys, VIN, serials and host identifiers.
- A statement of how the programming session/write was authorized and whether
  E-Sys or a custom client sent the modified data.
- Confirmation whether the unit was stock, the exact `debug_mode_manager`
  path/version and SHA-256 of the original binary/SWFL.
- Verification of why a modified EVFS booted with the stock SWE descriptor and
  a `CheckMemory` mismatch, plus FIS/DTC output if available.
- The firewall rule/profile that allowed TCP 22 on `eth0`, and whether SSH was
  reachable over the ordinary ENET connection without a USB dongle.
- The reported stable-phase transition: `/var/opt/firewall/switch` initial
  content, exact two-byte format, owner/group/mode, filesystem/mount and
  persistence across cold power loss; how the original debug manager was
  restored with setuid-root mode intact; and whether stock EVFS was later
  reflashed or still has a `CheckMemory` mismatch.
- The sanitized `root_window_actions.py` (or equivalent action list) and raw
  post-reboot `cmp`, mode, `id`, `uname`, SSH banner, uptime and FIS status.
- The E-Sys-first sequence: E-Sys/PSdZData versions, target I-Step, original
  and resulting HWEL/BTLD/CAFD/SWFL inventory, which modules were flashed
  (EVFS only, whole HU or full vehicle), and whether E-Sys or a custom client
  wrote the patched EVFS. Include the sanitized E-Sys/UDS log and how the
  programming session was authorised.

Do not send private signing keys, root passwords, VINs, raw dumps or
proprietary firmware into public issues.

## Explicitly not requested

No VINs, serial numbers, customer data, NCD/FA/SVT backups, root password
hashes/plaintext, private keys, tokens, pairing material, raw captures or full
NAND/eMMC dumps. No credentials, keys or exploit details should be posted
publicly. Share only with the owner's consent and under the source owner's
redistribution terms.

## Where legitimate full data may come from

- BMW Aftersales Online System (AOS) or an authorised workshop/ISTA
  programming-data subscription, if the owner has lawful access.
- An owner/researcher who already extracted the matching 130.026.001 packages
  from an authorised PSdZData Full copy and is willing to share a private
  extract.
- A read-only hardware dump from an equivalent spare unit, with owner consent
  and safe handling of personal/vehicle data.

Unofficial mirrors, leaked credentials and bypassing BMW access controls are
out of scope.

## Suggested short request

> My car is confirmed on EntryNav1 130.026.001 (HWEL 00001703 004.002.001,
> BTLD 130.026.001, CAFD 00000DED 003.015.041). I do not have PSdZData Full.
> Could you privately share (or point me to an authorised source for) the
> extracted APPKERN 0000246D_130_026_001 kernel/vmlinux, config and hfsplus.ko,
> plus a file listing and the small rootfs files debug_mode_manager,
> 96-ethDLink.rules, startNET.sh and the KISU binaries/config? No VINs,
> credentials, raw dumps or public redistribution. I only need enough to verify
> the 130.026 static findings and identify whether HFS+ is exploitable on this
> exact branch.
