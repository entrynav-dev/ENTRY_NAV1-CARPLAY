# KISU update path: pre-verification extraction assessment (130.026.001)

**Date:** 2026-12-30  
**Status:** offline static analysis of the exact AppFS/EVFS binaries. No update
archive, exploit payload, function harness or vehicle test has been produced.
The extracted binaries and configuration remain in ignored private storage.

## Bottom line

The exact KISU software agent contains a **root-owned archive-extraction path
with unsafe destination handling**. During a scan for update packages it creates
`/tmp/kisu/control_command_chk/`, calls an extraction routine, and reads the
SWIP manifest to inspect its `ctrlcommand` element. That routine:

- uses **libarchive 2.8.4**;
- sets `archive_write_disk_set_options(0xE7)`;
- constructs the destination from a fixed prefix plus the **raw archive entry
  pathname**;
- omits both `ARCHIVE_EXTRACT_SECURE_NODOTDOT` and
  `ARCHIVE_EXTRACT_SECURE_SYMLINKS`.

The service runs as root with `CAP_DAC_OVERRIDE`. If an attacker-controlled
entry can pass the scanner's entry-name filter, this is a credible
**arbitrary-file-write-as-root** primitive reachable from the update scan,
before any signature acceptance is visible in that call chain. If a suitable
persistent target can be written, it could bypass the kernel-exploit and
EVFS-flash paths entirely.

This is **not yet a proven exploit**. Three gates remain untested: whether a
hostile archive can reach the scan path, whether its entry name survives the
filter, and whether the resulting in-memory signature failure occurs only after
the write. No PoC or modified update package exists here.

A second, potentially stronger primitive exists in the EVFS recovery program:
`/sbin/kisurecovery` runs as root and contains explicit script-invocation code
using `/usr/bin/timeout -t 120 /bin/sh` and the `system()` library call. The
exact inputs that select those scripts have not been traced. A write into its
trusted staging/log area would therefore be another route to root if one can be
constructed.

## Exact components recovered

The selective F30 EntryNav1 PSdZData v4.63.11 subset contains these binaries in
the AppFS (`SWFL 00002466`) and EVFS (`SWFL 00002465`) containers.

| Component | Location | SHA-256 | Purpose |
|---|---|---|---|
| `kisuswagnt` | `/opt/system/bin/kisuswagnt` | `98882ad472973ca2f629944108e2cafebca985f3ae4d1deebc121b51b9fea2d9` | KISU software agent: USB scan, package extraction, signature/hash states, installation orchestration |
| `kisuswman` | `/opt/system/bin/kisuswman` | `ea5f161709c519d624d6f889018c9a8c3a97497c096b91c34507be454b09bc00` | KISU software manager/HMI bridge |
| `kisurecovery` | `/sbin/kisurecovery` | `65487bc115471682b6a070e0dd694b281aa29f66ab74d47fd9f857759d926a22` | Root session and I-Step recovery, overlay selection, script execution |
| `kisuconf.ini` | `/opt/system/etc/kisu/kisuconf.ini` | `c1f9d309702d44c9ec0eed042a7510145dab826b75f572a66b9e284be019a22f` | KISU verification mode and stub configuration |
| `SWIP_0_3_6.xsd` | `/opt/system/etc/kisu/SWIP_0_3_6.xsd` | `2683debf248f9b38096514d62b1552524173dc187f1a576e6bf0defc6f254b09` | SWIP manifest schema, including `ctrlcommand` |
| libarchive | `/usr/lib/libarchive.so.2.8.4` | — | Archive reader/writer used by the agent |

The systemd units are explicit about privilege:

- `kisuswagnt.service` starts `/opt/system/bin/kisuswagnt` as `User=root` with
  `CAP_DAC_OVERRIDE`, `CAP_CHOWN` and `CAP_FOWNER`.
- `kisuswman.service` starts `/opt/system/bin/kisuswman` as `User=root` with
  `CAP_DAC_OVERRIDE`.
- `kisu-isteprestore.service` and `kisu-sessrollback.service` start
  `/sbin/kisurecovery 2` and `/sbin/kisurecovery 1`, respectively, as
  `User=root`.

The manager is built with `UMask=0077`; the agent's service unit deliberately
does not set a restrictive `UMask` (the unit comments out the field). The
extraction helper also requests ownership and permission restoration.

## Update format and scan path

The filesystem and binary identifiers narrow the earlier SWPC/SWUP terminology
gap:

- The KISU XSD calls the outer structure the **SWUP Package Container
  (SWPC)** and the contained packages SWUPs.
- The agent scans mounted USB storage for names matching
  `upd[0-9]{5}.bin` and `swup_[0-9a-f]{8}_[0-9]{3}_[0-9]{3}_[0-9]{3}.bin`.
  It also recognises `swip_[0-9a-f]{8}_[0-9]{3}_[0-9]{3}_[0-9]{3}.xml`.
- The update can be presented as a combined container or as extracted SWIP/SWUP
  files. The scanner's libarchive support accepts all archive formats and
  compression methods; it is not restricted to one extension or tar format.
- The XSD describes an optional `ctrlcommand` element with values `install`,
  `undo`, `reset` or empty. It is a **special command carried in the SWIP
  manifest**, not a UDS service or an external control command. The server's
  "control command" strings refer to this manifest field.

This resolves the public discussion's "SWPC" naming confusion: SWPC is the
package container, not a different transport. The real question is not what
acronym was used but whether the container is parsed before it is authenticated.

## The exact unsafe extraction path

The relevant call chain in `kisuswagnt` is:

1. `ScanMntPointAndCtrlCmd` (function at `.text` offset `0x6a660`) scans a
   candidate mount point for SWPC/SWIP/SWUP content.
2. It calls `ControlCommandCheck` (`.text` offset `0x69760`) for the manifest.
3. That function discovers the SWIP names, creates
   `/tmp/kisu/control_command_chk/`, and calls the extraction helper at
   `0x73dec` (arguments include a destination string and a vector of entry
   names).
4. The helper builds a filtered extraction using the function at
   `0x920d4`.
5. The low-level routine calls `archive_write_disk_new()` and
   `archive_write_disk_set_options(0xE7)`, iterates archive entries with
   `archive_read_next_header()`, compares each raw pathname against the
   supplied filter vector, constructs a new pathname from a prefix plus a
   separator plus the archive's raw `archive_entry_pathname()`, calls
   `archive_entry_set_pathname()`, and passes the entry to
   `archive_write_header()`.

The exact-path code is visible, for example, at `0x92390`–`0x92408`:
`archive_entry_pathname()` is taken directly, concatenated after a destination
prefix, assigned back with `archive_entry_set_pathname()`, and then written.
No normalisation, canonical-path check or rejection of `..` is present at that
layer.

### What `0xE7` means

The delivered `libarchive.so.2.8.4` and upstream 2.8.4 definitions give:

| Bit | Flag | In `0xE7`? |
|---|---|---|
| `0x0001` | `ARCHIVE_EXTRACT_OWNER` | yes |
| `0x0002` | `ARCHIVE_EXTRACT_PERM` | yes |
| `0x0004` | `ARCHIVE_EXTRACT_TIME` | yes |
| `0x0008` | `ARCHIVE_EXTRACT_NO_OVERWRITE` | no |
| `0x0010` | `ARCHIVE_EXTRACT_UNLINK` | no |
| `0x0020` | `ARCHIVE_EXTRACT_ACL` | yes |
| `0x0040` | `ARCHIVE_EXTRACT_FFLAGS` | yes |
| `0x0080` | `ARCHIVE_EXTRACT_XATTR` | yes |
| `0x0100` | `ARCHIVE_EXTRACT_SECURE_SYMLINKS` | **no** |
| `0x0200` | `ARCHIVE_EXTRACT_SECURE_NODOTDOT` | **no** |

Version 2.8.4's own header comments say `SECURE_NODOTDOT` must be requested to
"reject entries with '..' as path elements" and that without the symlink flag
the extractor does not guard against paths redirected by symlinks. There is no
separate absolute-path flag in this libarchive generation; the application
itself replaces the pathname with its prefixed construction. The write helper
also leaves parent-directory auto-creation enabled because `NO_AUTODIR` is not
set.

Because `OWNER` is enabled, root can restore archive-specified ownership and
mode through the extraction. The service already has `CAP_DAC_OVERRIDE`.

### The filter is the first unresolved gate

The low-level extraction is not indiscriminate. At `0x9230c`–`0x92368` it
loops over a vector of names and compares each with the archive entry's raw
pathname; only matching entries proceed. The `ControlCommandCheck` caller
passes a vector that it has populated while discovering files in the SWPC, so
the list is derived from package content rather than being a fixed root-owned
allowlist. However, the exact name-discovery and matching rules for entries
with path components have **not** been dynamically tested.

This matters in both directions:

- If all archive entry names are collected and copied to the filter, a crafted
  `../` entry can be extracted.
- If only names matching a stricter SWIP pattern are collected, the attacker
  must put the traversal component into a name that still satisfies that
  pattern. The regex/wildcard code is present, but its anchoring and pathname
  treatment need confirmation.

That is why this is recorded as a vulnerability candidate, not a confirmed
root primitive.

## Signature ordering: promising but not yet proven

The normal signed-update gate is real. `kisuconf.ini` sets
`[SIGNVERIFYOPTION]:1` (SHA-256), and its own comment says option `2` uses
SHA-1 and bypasses SWUP signature verification. The file is on the read-only
AppFS, so changing it requires an existing write primitive or flash access. The
SGBD error model and the agent strings contain distinct SWIP signature, SWUP
hash and SWUP signature states.

The suspicious point is ordering:

- The scan/control-command functions call the libarchive extraction helper and
  then parse the SWIP XML/schema to inspect `ctrlcommand`.
- The agent's SWIP signature helpers are in separate functions. In particular
  `GetSwipSignatures` is reached from a different call site, and the A&S
  completion handler (which logs "SWIP Signature verification Complete" and
  "SWUP Signature verification Complete") is a callback outside this extraction
  chain.
- The SWIP XSD itself says, in its `spcData/description` annotation, that the
  update description is read if a valid signature was found and the user is
  then asked to confirm or cancel. That is the intended gate. The extraction
  needed to inspect the XML happens before the user-facing description stage.

The static evidence therefore points to package contents being extracted for
control-command inspection before the signature has been accepted. This still
must be confirmed dynamically on a test system, because a callback or earlier
state check outside these functions could change the effective ordering.

The likely trigger is the KISU agent's SWPC validation path, not plain mounting
of a USB stick. The agent has explicit logs for checking whether the user
selected the software-update menu and for processing USB attachment/startup
state. The exact user-interaction requirement has not been measured. In
practical terms, the test target is the moment the agent begins scanning the
USB for a software update.

## What a successful write would be worth

If the filter and ordering gates resolve in the attacker's favour, the agent
would write files as root outside its sticky `/tmp` directory. The project
already knows that persistent debug/SSH state is controlled from `/var`, which
is a writable ext4 mount (`rw,noexec,nosuid,nodev`), while the root filesystem
and AppFS are read-only deployment images with a non-enforcing integrity
detector. A persistent firewall or debug state
file, or the KISU recovery staging directory, would be a substantially simpler
end state than a kernel ROP chain.

The recovery program is a particularly important second stage. Its exact
binary contains:

- `C_KISU_SwagntPkgUpdateBase` and the staging paths
  `/aufs/kisu/install_area` and `/aufs/kisu/active_area`;
- the string `/usr/bin/timeout -t 120 /bin/sh ` and `ExecuteScript` success and
  failure messages;
- imports of `system()`, `popen()`, `scandir()`, `cp -prfl`, `cp -prf`, and
  `do_mount_overlay`;
- code that writes `do_mount_overlay`, which makes the root boot unit
  `aufs-mounting.service` select `active_area` as part of the `/opt` overlay.

A write into the staged/active area followed by the correct session or I-Step
recovery condition could therefore lead to root execution at boot. Whether a
particular path is writable while the agent is scanning, and how the recovery
condition is triggered, are unresolved. The project's existing FIS analysis is
relevant: FIS detects integrity changes but has not been shown to enforce them
before execution, and it does not cover `/system/bin/*` or
`/opt/system/etc/*`.

## What PSdZData does and does not supply

PSdZData v4.63.11 is valuable here because it supplies the exact KISU binaries,
the XSD, the config and the surrounding services. It does **not** contain:

- a SWPC/UPD update container;
- a SWUP package or SWIP manifest;
- a valid package-signing private key.

The tree contains `kiswb/F020/KIS.data` (566 MB) and `KIS.script`, but these are
an HSQLDB software-catalogue database and schema used by BMW/E-Sys software
management, not an update payload. `extLibs/kis.jar` is likewise software-
management logic, not the on-device KISU update agent. No `*.swup`, `*.swip`,
`upd*.bin` or KISU package was found in the local PSdZData subset. The L3 and
coding keys recovered elsewhere are not evidence of update-signing capability.

Consequently PSdZData lets us inspect and model the verifier; it does not make
a signed modified update, nor is a signature required for this candidate path
if extraction truly precedes verification. Only a legitimate owner update
package would be useful as a format sample, and it should remain private.

## Recommended next steps

1. **Use the existing official packages for format observation only.** The
   local analysis workspace already holds official `UPD07032`, `UPD07041`,
   `UPD07044` and `UPD07052` packages containing real SWIP/SWUP wrappers.
   They contain no `ctrlcommand` element, so they are baselines rather than
   proof of that branch. Do not modify the originals or install a modified copy
   on the daily car. The staged plan is in the
   [KISU bench test plan](kisu-bench-test-plan-2026-12-30.md).
2. **Validate the extraction primitive in isolation.** Exercise the archive
   routine with harmless marker paths under a disposable filesystem, first with
   a normal archive, then with a single `../` or symlink entry. Confirm whether
   the entry filter admits it and whether libarchive writes where expected.
   This needs an ARM/rootfs replica or a controlled bench, not a car.
3. **Capture the state order.** On a bench with hybrid DLT logging, observe
   whether the SWPC/control-command scan happens before the SWIP signature
   completion/error and whether a user must open the software-update menu.
4. **Only then test the smallest persistent target on a restorable spare.**
   Stop at a harmless marker first. Do not use `/var/opt/firewall/switch` or the
   EVFS/recovery state on the daily car or before a full storage backup and
   tested restore.
5. **Keep the HFS+ track parked.** KISU is a userspace root-service candidate
   that need not depend on UART or kernel symbol work. If the extraction gate is
   confirmed, it is the better near-term route; if the filter blocks traversal,
   KISU returns to the normal signed-update problem and HFS+ remains the
   stronger offline-known vulnerability.

## References

- [Libarchive 2.8.4 `archive.h`](https://github.com/libarchive/libarchive/blob/v2.8.4/libarchive/archive.h)
  for the extraction flags.
- The exact `SWIP_0_3_6.xsd`, `kisuswagnt`, `kisuswman`, `kisurecovery`,
  `kisuconf.ini` and `libarchive.so.2.8.4` extracted from the matching PSdZData
  containers.
- The public EntryNav analysis that first flagged the control-command extraction
  path and the recovery script invocation:
  [issue #1 discussion](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1).
- [Attack-vector assessment](attack-vectors.md) and
  [experiment register](experiment-register.md) for the existing KISU tests.
