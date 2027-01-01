# Attack-vector assessment

**Date:** 2026-12-29 (updated 2026-12-30)

**Status:** this project has not run any exploit or flash on a vehicle. A
developer-supplied EVFS method has been checked offline against matching
PSdZData, has a validated L3 key and is now reported successful on two
developer units, including a second F31 car. Our own car is still untested and
no brick-recovery path has been demonstrated.
Private artifacts and unpublished correspondence are excluded from this public
document; sanitized assessments are in
[evfs-debug-patch-assessment.md](evfs-debug-patch-assessment.md) and
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).
The latest findings are in
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).

The candidates discussed in the community are not one chain. They divide into
the directly flashed EVFS debug-manager patch, a kernel filesystem bug,
userspace media-parser bugs, network-service bugs, the KISU update/recovery
trust boundary, and invasive hardware access. The right next step differs for
each; the EVFS route currently has all offline inputs and now needs bench
validation. The handoff also shows that the raw EVFS flash overwrites
vehicle-specific `/coding` and SVK and leaves diagnostic modes active; coding
backup/restore and cleanup are mandatory parts of the procedure.

## Summary

| Candidate | Evidence so far | Main uncertainty | Priority |
|---|---|---|---|
| Modified EVFS direct flash + debug-manager patch | Two developer reports now describe success on matching 130.026.001 units: an original bench unit and a second F31 car. The second run confirms raw-UDS flashing with the stock SWE descriptor, temporary `CheckMemory` mismatch, debug-manager restoration and `/var` switch persistence. It also shows the flash overwrites `/coding` and the SVK record; NCD/CPS and `/coding` were restored, but the F101 SVK placeholder remained. Residual flash/CommunicationControl state can keep the display dark until cleanup. Our stock EVFS/manager hashes, builder, L3 key and offline restore-kit checker are verified. Two bench-tested patched-image variants are known; the first developer's public CLI and the second-car handoff use different ones. | Back up the car's own coding, capture the original switch and test the stock reflash → coding restore → field-mode sequence on a spare. Resolve the F101 `TYPE_46` placeholder with E-Sys/SVKManager. Our car and brick recovery remain untested. | **Highest-impact route; two developer units, bench/car validation still needed** |
| Crafted HFS+ image → kernel bug | The exact 130.026.001 `hfsplus.ko` lacks the CVE-2012-2319 bounds checks at both `hfsplus_readdir()` copies and in `hfsplus_rename_cat()`. The exact kernel has no stack protector or KASLR. Stock `ceconn` recognises HFS+, auto-loads the module and mounts it read-only; stock media code contains mount-watching and recursive-scan paths. | No exploit or benign HFS+ trigger has been run; the readdir cleanup path obstructs a naive return-address overwrite; automatic enumeration is inferred statically. The exact build has no netconsole/pstore/kexec crash logging, and this project lacks physical UART access. | **Highest known-CVE candidate; confirmed offline, parked pending a UART-equipped bench or emulated test kernel** |
| KISU update/recovery | The exact root-owned agent scans USB packages and extracts SWIP metadata into `/tmp/kisu/control_command_chk/`. The extraction helper uses libarchive 2.8.4 with `0xE7` and sets each entry path to prefix plus raw archive path, omitting the `SECURE_NODOTDOT` and `SECURE_SYMLINKS` flags. `kisurecovery` in EVFS also contains root script execution and overlay selection. | Whether a hostile SWPC reaches the scan before signature acceptance, and whether its traversal/symlink entry passes the entry-name filter. No archive or harness has been run. | **Strongest userspace root-write candidate; offline/bench only** |
| DLT on TCP 3490 in field-hybrid | Old GENIVI DLT daemon; unauthenticated control channel; historical memory-safety CVEs | Does TRACE=01 bind it on `usbDLink0`? Is any bug remotely triggerable in the exact build? | Recon first; exploit uncertain |
| Speech/DSI or 3804/3806 services | Firewall permits them once an interface exists; root/DSI symbols are present in the stack | Whether they bind to the USB-Ethernet interface; protocol and ownership unknown | High if live-open |
| MP3/MP4/TagLib/GStreamer/image parsing | Old TagLib, Tracker extractor and GStreamer 0.10 components; EN1 `vmostMMP` has cover-art extraction/selection code and HMI links `libDevIL`. An EN2 lab report claims crafted PNG cover art reached the HMI decoder and gave QEMU-only root | Whether the EN2 bug exists in EN1's different HMI/decoder; automatic trigger; privileges; no public PoC or root cause | Focused cover-art/image-decoder track, unverified |
| Card-edge UART + cracked password | Tegra UART/USB0/JTAG cross the daughterboard edge; password may match a login | No public pinout; exact branch/password must match | Hardware fallback |
| F028/L5 or a hidden CAFD debug switch | No offline signing key; no CAFD debug flag | Only genuine BMW online authority could test residual F028 path | Not a productive owner route |

## How the community progress maps onto this assessment

The public [issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1)
and the merged [PR #3 cross-check](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3)
are reflected here as follows. Several early hypotheses were explicitly
superseded; the corrected versions are the ones used in this repository.

| Topic | Earlier stage in the thread | Current state used here |
|---|---|---|
| EVFS patch / modified firmware | A modified SWFL was assumed to need a BMW package-signing key; debug/SSH was expected to require F028 or a runtime exploit | Two developer reports now document raw-UDS flashing of a modified EVFS with stock SWE descriptor, temporary root, stock-manager restoration and `/var` switch persistence on 130.026.001 units. The second car restores NCD/CPS and `/coding` from a pre-flash backup and clears residual flash modes to bring the display back; the SVK record was not fully restored. Our stock EVFS/manager hashes, corrected image build, L3 key and offline restore-kit checker are verified. Our own car, F101's `TYPE_46` placeholder and brick recovery remain open. |
| F028 | Thought to require a Programming/Coding session and possibly a seed/key shortcut | Corrected gate: session `0x60` plus SecurityAccess level `0x15`, RSA-1024/e=3 selector 5. L5 private key is not in E-Sys/PSdZData. Offline owner route closed; online ISTA/AOS remains the only untested authority. |
| `fw-debug-mode.service` / coding flag | Initial hope that a CAFD debug flag would enable `sshd` through `debug_mode_manager` | CAFD typo `000009C8` corrected to `00000DED`. The only debug-shaped CAFD name is unrelated Bluetooth tracing. `TRACE=01` gives hybrid/DLT, not debug. The systemd unit is an orphan with no `[Install]`; debug mode is selected by `/var/opt/firewall/switch` or `debug_mode_manager start`. |
| Root password | Unbroken DES hash; a distributed cracking effort was requested | Solved and verified by multiple people against 130.016/130.026 shadows. It is a post-entry credential, not a route. The older 010 image uses a different MD5-crypt hash. |
| SoC / RCM | The earlier notes alternated between T20 and T30 | The exact 130.026.001 kernel selects `CONFIG_ARCH_TEGRA_2x_SOC=y`, supporting a Tegra 2/T20-family unit. The second developer's public 110.x teardown identifies that separate unit as Tegra 3/T30 and found no async UART on its baseboard. Hardware findings are branch-specific; RCM access on the hidden card-edge is unexecuted. |
| SWFL readability | Unknown whether SWFL containers were encrypted and unreadable | SWE metadata blocks are signed, not encrypted. EVFS/AFS/kernel containers are readable offline for inspected 130.x versions. Exact matching versions still matter. |
| TRACE coding | Initially only reference images showed `TRACE=01` | A live 130.026 car shipped at `00` and was coded to `01` with normal NCD (`10 41`, level `0x01`), clean readback and reboot. Hybrid/DLT can therefore be enabled by the owner. |
| Direct USB-Ethernet network | Firmware-derived only | Whether 3490/3804/3806/48925 actually bind on `usbDLink0` is still unmeasured on a car. This is the fallback recon experiment if the EVFS bench path stalls. |
| USB-stick exploit | @cemck reported an exploit and emulator/UI hooks; a bench owner offered to test | Mechanism and PoC are not public in the thread. Treat as an unverified claim; the specific questions that would make it evaluable are listed under KISU below. |

## 0. Reported modified-EVFS direct flash (strongest current lead)

A developer bench-session summary supplied on 2026-12-29, later backed by logs
and scripts, describes a first-generation EntryNav1 root result. It shows that
replacing the entry of
`check_debug_mode()` in EVFS `00002465`'s `debug_mode_manager-3.9.0` with an
immediate return of zero forces the automatic debug path at boot. That path
enables `sshd`, installs the debug firewall and writes the debug switch before
a later ASIX module-load failure. The modified EVFS was rebuilt at the UBIFS,
UBI and LZMA layers with the stock SWE descriptor preserved, written through a
captured EVFS UDS flash sequence, and reportedly booted despite `CheckMemory`
returning a mismatch. The reporter observed OpenSSH 5.2, DLT on 3490 and a
successful root login; the state persisted across reboots.

**Second-car update (2026-12-30):** a second developer handoff reports the same
EVFS flash/finalize sequence succeeding on a second F31 316d. That run adds
three critical facts:

- The raw EVFS flash overwrote the car's vehicle-specific `/coding` files and
  reset the SVK. CAFD disappeared and the NCD signature became invalid. The
  owner's own pre-flash NCD/CPS and six `/coding` files had to be restored to
  bring back the full menu. `SetMMFactoryCoding` is not a substitute.
- The initial dark display was caused by residual flash/CommunicationControl
  state left by the raw sequence. The HMI was running but the display/backlight
  was off. Clearing the modes brought the display back immediately; the
  updated handoff client performs the cleanup automatically.
- The handoff provides a corrected rebuilt EVFS image
  (`2e575f98…eaf2`) and builder. Our earlier `7cb624db…` candidate omitted the
  active TNC index-branch length/CRC update and used a stream with an EOS
  marker. It is superseded. Our public builder now reproduces the second-car
  hardware-tested image byte-for-byte.

The second car's F15A was read from its own F101 and accepted; it differed from
the earlier unit. The handoff also records a remaining F101 SVK anomaly:
`SWFL_00002465` appears as `TYPE_46_46464646_070_070_070` even after coding
restore. See
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).

**Restore status (2026-12-30):** the stock EVFS image, its hash and the
per-car NCD/CPS and `/coding` backup path are identified. An offline kit
checker now verifies those inputs. The stock reflash, retaining root long
enough to restore `/coding`, restoring the original `/var` switch and a clean
field-mode boot still need to be executed on a bench. The F101
`SWFL_00002465` record remains an open SVK repair, not something the coding
helper restores. The full order and limitations are in the
[EVFS stock-restore method](evfs-stock-restore-2026-12-30.md).

### Public first-developer implementation and two patch-image variants

The first developer has a public MIT implementation at
[BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1), initial release
`70788f5`. It provides an end-to-end CLI (`build`, `preflight`, `unlock`,
`root-window`, `restore`), the UDS handling and a builder. Its README says the
underlying manual steps were executed on the bench, but the packaged CLI has
not been rerun end to end.

Its builder reproduces a different bench-tested 130.026.001 image,
`a44b39…`, from the second developer's `2e575f98…`. Inspecting both images
shows the concrete difference:

- `a44b39…` updates the manager's UBIFS data-node length to 2,046 but leaves
  the active TNC index branch at 2,043; its LZMA output is EOS form with a
  rewritten known-size header. Its stored data-node CRC is the uninverted
  CRC32 of the body, its two pad bytes are `ff ff`, and its index node retains
  the stock CRC.
- `2e575f98…` updates both the data node and its index branch to 2,046 and
  uses a known-size LZMA1 stream without an end marker. Its stored data-node
  CRC is inverted like the stock image, its pad bytes are `00 00`, and its
  index-node CRC is recomputed.

The data-node bodies and LZO payloads are identical. After decompression the
two UBIs differ in only 11 bytes (the two CRCs, two padding bytes and one
index-length byte); the fixed-slot LZMA streams differ in 223,800 positions
because of the compression-mode difference.

Both images reportedly booted their respective units. The reason the first
image is tolerated with the unchanged branch is not established, so we should
not claim the index update is universally mandatory. This project follows the
second image because it is internally consistent and matches the second-car
tooling; our earlier, separate `7cb624db…` candidate remains superseded.

The first developer's public `restore` command is not a complete brick or
field-mode restore. It preflights F101 and requires BTLD `00001ABA` and EVFS
`SWFL_00002465_130_026_001` to still be reported; it defaults F15A to the
reference car's value; and it does not clear `/var/opt/firewall/switch` or
restore NCD/CPS, `/coding` or the SVK. The second handoff client adds per-car
F15A, a voltage gate, automatic post-flash cleanup and a prepared (but
unexecuted) assume-BTLD stock fallback. The second developer's EVFS tooling
repository is private (GitHub returned not-found); this comparison uses the
supplied handoff package.

A second screenshot reports the stable phase. From the root window on the
patched-EVFS boot, the reporter wrote `/var/opt/firewall/switch` with the two raw
bytes `04 86` (`0x0486` = 1158 = 617·1 + 541), restored the original 29,052-byte
`/bin/debug_mode_manager-3.9.0` (`cmp` equal, setuid-root mode preserved),
rebooted, and got root SSH back under the stock manager with no reboot loop.
The reporter says FIS is untouched and valid because the manager binary is
original; the reporter's intended persistent change was the `/var` switch, which
stock code reads to enter debug mode. Later second-car evidence showed the raw
flash also resets vehicle-specific `/coding` and SVK, which must be backed up
and restored. The initial modified-EVFS flash was still required to obtain that
first root window.

A developer report and evidence archive supplied on 2026-12-30 now back this
with flash/live logs, scripts, hashes and a 12-file manifest that verified
internally. The unit used the same HWEL/BTLD/CAFD/EVFS/AFS/APPKERN versions as
our car (all relevant software at `130.026.001`). The developer's logs confirm
the raw-UDS sequence: flash preconditions, Programming session 02, L3
SecurityAccess, F15A fingerprint, EVFS erase, three download segments,
`CheckMemory` mismatch and reset. This first report describes one bench unit;
the second-car run is described above.

The technical details that can be checked are consistent:

- the reported ARM bytes decode to `mov r0,#0; bx lr`, over a valid prologue;
- the switch arithmetic matches the independent public rule
  `617*k + 541`, and public analysis already placed SSH/firewall enablement in
  the debug branch;
- the reported kernel, architecture, root password family and OpenSSH version
  match the EN1 130.x evidence base.

Three consequences of the report, and their current evidentiary status:

1. **The signing key is unnecessary for this path.** The developer kept the
   stock SWE descriptor and still booted. That is a direct-flash trust-boundary
   issue, not evidence for the SWE Creator re-signing claim. The developer's
   log shows the prerequisite was the EVFS erase/write sequence with L3 auth,
   not a re-signed container.
2. **The USB dongle is unnecessary for SSH on this path.** The developer's
   report and live state show SSH on the ENET interface, and the report says
   the debug firewall opens TCP 22 on `eth0` via `debug-input-hsfz`. We still
   need to confirm the exact firewall profiles on our build.
3. **Persistence is just a two-byte switch in `/var`.** The developer's stable
   phase used stock program code, a separate ext4 `/var` mount and switch mode
   `0644 root:root`. Its survival across a real cold power loss and future
   updates remains to be tested. FIS file integrity is also distinct from the
   SWE container `CheckMemory` value; restoring the manager at runtime cleared
   the FIS mismatch in the report but did not re-sign the EVFS container.

The E-Sys question is resolved: **E-Sys was not a version-alignment or
programming-authorisation prerequisite.** The successful units already had the
exact 130.026.001 inventory. The first run used E-Sys to capture the EVFS PDU
sequence and repair CAFD/SVK; the second showed that the raw flash itself
overwrites `/coding` and the SVK record. It restored NCD/CPS and `/coding` from
the car's own pre-flash backup without E-Sys; the F101 SVK placeholder
remained. The patched image was written by the custom raw-UDS
client, using L3 SecurityAccess from the BTLD `00001ABA` key. That L3 key was
supplied privately and passed the captured-response self-test; it stays out of
Git. The stock EVFS/manager hashes, second-car image rebuild and tested image hash are
verified. Our own car, a bench restore path and the F101 placeholder remain
open. Exact scripts, raw logs and development details remain
in ignored `reports/private/`; the sanitized evidence assessment is
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).

The stable state is also confirmed in more detail: `/var` is a separate
`/dev/mmcblk0p1` ext4 mount, the switch is two bytes at mode `0644 root:root`,
and the restored manager is `-rwsr-x--- root udsdiag`. SSH returned after
reboots and later E-Sys coding. FIS was reported clean, but `CheckMemory` was
not re-run after the in-place file restore; the EVFS container remains the
patched image. The second car repeated the stable switch/manager transition and
confirmed the residual-mode display failure and coding overwrite. Its
`SWFL_00002465` F101 entry remains a `TYPE_46` placeholder; CAFD and NCD were
restored.

This route must not be tested on the daily car. It changes boot-critical EVFS
state during the initial flash, deliberately fails the normal check value, and
has no demonstrated restore path for our unit. Leaving the stable debug state
enabled also exposes a known root credential and a legacy SSH daemon; restrict
it to an isolated bench link and restore/disable it after research.

## 1. HFS+ filesystem bug: the strongest known-CVE candidate

### What is verified

The owner's exact `130.026.001` APPKERN and AppFS have now been extracted
offline. The APPKERN payload is a ZV/LZF-compressed Linux Image that expands to
5,807,812 bytes with a matching CRC32; its embedded configuration and kallsyms
were recovered. The AppFS contains the exact `hfsplus.ko`. Full artifact hashes,
addresses and extraction details are in
[the HFS+ feasibility assessment](hfsplus-usb-feasibility-2026-12-30.md).

CVE-2012-2319 describes multiple buffer overflows in the Linux HFS+ driver before
3.3.5 caused by a crafted HFS+ filesystem. The fix commit
`6f24f892871acc47b40dd594c63606a17c714f77` adds length checks before copying an
on-disk catalog record into a fixed-size stack object:

- `hfsplus_readdir()` in `fs/hfsplus/dir.c` calls
  `hfs_bnode_read(fd.bnode, &entry, fd.entryoffset, fd.entrylength)` without
  checking that `fd.entrylength` fits the 248-byte `entry` union. Both readdir
  copy sites are unguarded in the delivered module.
- `hfsplus_rename_cat()` in `fs/hfsplus/catalog.c` has the same unguarded copy
  with `src_fd.entrylength`.
- The fix rejects `entrylength > sizeof(entry)` or a negative value. The exact
  vendor module has none of the three checks; the B-tree reader supplies the
  length from the on-disk record fields and `hfsplus_bnode_read()` copies the
  full request without a cap.

The exact kernel is a fixed-base ARMv7 build (text at `0x80008000`) with
`CONFIG_CC_STACKPROTECTOR` off and no KASLR. It has `CONFIG_HFSPLUS_FS=m` and
`CONFIG_HFS_FS=m`. The compiled module has no stack-canary imports or checks.
This removes two common mitigations; it does not by itself supply an exploit.

The stock USB path is now bounded more tightly:

- `ceconn` recognises `hfsplus` and can mount it under `/media/`.
- Both stock `ceconn` configuration files set `MOUNT_READONLY=YES`, and the
  mount call uses `MS_RDONLY|MS_NOSUID|MS_NOEXEC|MS_NOATIME`.
- Linux 3.1 requests the plain filesystem name (`hfsplus`) when autoloading a
  module; the delivered module tree and `/sbin/modprobe` make that path
  available.
- `vmostMMP` watches mount points and has recursive-scan code; `bullet` has
  per-mount-point indexing paths. This is strong static evidence that an
  inserted HFS+ volume would be enumerated, but that chain has not been
  measured live.

A read-only mount is sufficient for the `hfsplus_readdir()` bugs. The
`hfsplus_rename_cat()` bug would require a writable mount and is not reachable
through the stock mass-storage settings.

### Exploit hypothesis

1. A crafted HFS+ filesystem image is written to a USB mass-storage device.
2. Insertion causes `ceconn` to auto-load `hfsplus` and mount the partition
   read-only below `/media/`. A media indexer, or user selection of USB media,
   then enumerates a directory and reaches `hfsplus_readdir()`.
3. The catalog record length is attacker-controlled through the B-tree record
   fields. With a length above 248 bytes, the copy overruns the stack union.
   The saved return address is 852 bytes from the buffer start and there is no
   canary.
4. A naive oversized record is likely to crash before return: the overlay
   reaches the live `hfs_find_data` before it reaches saved control data, and
   every normal exit calls `hfs_find_exit()` with those overwritten fields.
   Turning the overflow into controlled execution requires either preserving
   enough of that object to survive cleanup or finding another corruption
   target. That work has not been done.
5. With a viable kernel primitive, the fixed base, absent canary and embedded
   kallsyms would make a ROP-based approach a serious engineering project.
   The attacker still needs a self-contained chain from the filesystem context
   to root, not merely a local-user `commit_creds()` call. No public exploit or
   EntryNav-specific PoC was found in the sources reviewed.

This is attractive because it needs no F028, no SSH, no ENET and no EVFS flash,
and a read-only mount would leave `/coding`, the SVK and CheckMemory untouched.
The old white-screen observation is not evidence that this bug was reached:
without a kernel stack trace it cannot be distinguished from a service,
watchdog or unrelated media failure.

The current project constraint therefore stops this track at static analysis:
physical UART access is unavailable without opening the unit. TRACE=1 exposes
userspace DLT over hybrid-mode network interfaces; it does not carry kernel
output, and OBD/ENET reaches the gateway rather than the head unit's DLT
service. The exact kernel also has no netconsole, pstore, ramoops, kexec or
crash-dump support. A malformed HFS+ test without UART would produce only an
unexplained freeze/reboot, not evidence of the overwrite or a stack trace.
A clean-volume UI recognition check is not a substitute for H-04.

### Workqueue caveat

The later HFS+ workqueue use-after-free fixed by commit
`66072c29328717072fd84aaff3e070e3f008ba77` in 2018 is a different bug: it relies
on `sbi->sync_work`, and the exact 3.1.10 source does not contain that code.
Do not assume the 2018 workqueue bug applies here merely because the symptom
appeared during a "workqueue test." Other later HFS+ CVEs were not assessed.

### Experiments that distinguish the layers

- On a spare, insert a clean HFS+ volume and confirm module load, the read-only
  mount under `/media/`, and directory traversal by the stock scanner. This is
  a benign reachability test.
- Once the benign chain is understood, use minimal malformed catalog records to
  establish reproducibility and capture kernel logs. A stack trace through
  `hfs_bnode_read`/`hfsplus_readdir` would be decisive.
- Use a benign file and the same file on FAT32 vs HFS+ as controls. If FAT32
  does not fail, the filesystem is implicated.
- Put malformed `.mp3`/`.mp4` files on FAT32 to distinguish a media-parser bug
  from the filesystem bug.
- Capture UART or persistent kernel logs during any failure. A white screen
  alone is not attribution.

All such tests should use a read-only image and a spare unit. A daily driver can
hang and require recovery even when the bug is "only" a crash.

## 2. MP3/MP4 and media parsers: broad userspace surface

The official 110-branch update contains a substantial old media stack:

- `vmostMMP` imports TagLib and contains `extractTaglibMetadata` references.
- The Tracker extractor includes `libextract-mp3.so`.
- GStreamer 0.10 libraries/plugins, including typefind, audio parsers and an
  OMX H.264 decoder, are present.
- The user-facing USB port is a host port that reads media sticks, so this
  surface is intentionally exposed to an owner-supplied stick.

TagLib, GStreamer demuxers and metadata/thumbnail extractors parse
attacker-controlled files automatically or during indexing. Historical
memory-safety bugs exist in such libraries, and old release notes mention
crashes on corrupted MP4 files. That is a reason to test the exact pinned
libraries, not proof of an exploitable bug here.

Two facts decide whether a media-parser bug is useful:

1. **Automatic reachability:** does insertion of the stick alone trigger the
   parser through Tracker/media indexing, or must the file be played/selected?
2. **Privilege:** does the parsing process run as root? If it is unprivileged,
   a memory-corruption bug may still give a foothold but needs a second step.

The right method is to determine the exact library versions and process
privileges from the matching rootfs, then fuzz a local emulated/ARM build under
ASan with a crash-to-exploit goal. This is a broader and less directed track
than the known HFS+ bug.

### Cover art and image decoders: new EN2 lab lead

The [EntryNav2/ZGW research repository](https://github.com/elsi06/entrynav2-zgw-research)
reports that a specially crafted PNG embedded as MP3 cover art reached the
original EN2 HMI image decoder through the normal USB media path. Its
[FINDINGS.md](https://github.com/elsi06/entrynav2-zgw-research/blob/main/FINDINGS.md)
claims root code execution in five of seven isolated QEMU runs for EntryNav2
SWFL `00003BB8` / `002.176.001`, and root SSH over a virtual network after a
temporary TCP/22 firewall exception. Important limits stated by the author:

- Root was demonstrated only in QEMU, not in the vehicle.
- The guest used a replacement kernel and shims; original media processes and
  SSH were started manually in normal USB-path runs.
- The public repository contains no crafted cover, payload generator or
  exploit artifacts and identifies no root cause/CVE in the decoder.
- The separate offline shell lab is said to reproduce the finding, but that is
  not equivalent to a stock vehicle reproduction.

This is a reason to inspect **EntryNav1's own** cover-art pipeline, not to
assume the EN2 exploit transfers. Public evidence for EN1 shows:

- `vmostMMP` contains cover-art extraction, callback, selection and raw-data
  classes (`CCoverArtInfo::getCoverArtRawData`, `CSelectCurrentCoverArt`,
  `EMAC_GetCoverArt` and related strings).
- The Tracker MP3 extractor contains APIC/album extraction code.
- The public 130.x HMI profile reports that `HmiMain3D` directly links
  `libDevIL`, an image-decoding library, alongside the Tegra graphics stack.

The open questions are which process receives the tag image, whether it uses
DevIL/libpng/libjpeg or another decoder, whether decoding happens automatically
on indexing or only when cover art is selected, and what UID that process runs
as. A memory-safety bug in that path could be a direct userspace route to code
execution if the decoder is privileged. The EN2 result remains an unverified
lab lead until its root cause is disclosed or independently found in EN1.

### Adjacent EN1 components worth checking

FLIC/container-format fuzzing and the cover-art path are not equivalent. If
other researchers have already exhausted FLIC, repeating that format has low
expected value. The more useful question is which *other shared components*
can be reached automatically, process attacker-controlled data in privileged
code, and have not already been covered.

| Component / path | Why it is interesting | Trigger and caveat |
|---|---|---|
| HMI image decoder (`HmiMain3D` + `libDevIL`, possibly libpng/libjpeg) | Concrete EN1 dependency; the EN2 lab lead reached an HMI image decoder. A flaw there could be reused through multiple carriers | Cover art (possibly automatic) or user-opened photos. Need exact DevIL/libpng/libjpeg version, call path and HMI UID; EN2 PoC not transferable without root cause |
| TagLib → Tracker → UI metadata path | `vmostMMP` calls `extractTaglibMetadata`; `libextract-mp3.so` parses ID3/APIC, and old TagLib had memory-safety bugs | Automatic on media indexing. Long/Unicode/compressed tags may corrupt storage or the HMI even without an image-decoder bug; determine process boundary |
| Album-art carriers beyond PNG | If the HMI image decoder is vulnerable, ID3 APIC, FLAC PICTURE, MP4 `covr` and standalone image files may reach it by different code paths | More carriers do not create a new vulnerability; useful once a decoder defect exists |
| GStreamer 0.10 demuxers/decoders other than FLIC | The stack is obsolete and the public update includes typefind, decodebin, audio parsers and FLAC/OMX components | Mostly playback/thumbnail-triggered, not necessarily automatic. Map the exact installed plugins before fuzzing; `vmostMMP` may statically include more |
| `ceconn` USB plugins (`libMtp_plugin`, `libApple_plugin`, `libMassStorage_plugin`, `libAndroid_plugin`) | A malicious USB peripheral can supply more than files: MTP/PTP or accessory descriptors and metadata are parsed by privileged host-side code | Potential automatic enumeration from the armrest port. Requires emulating a USB device (for example a small Linux board) and knowing the daemon UID/version; no bug identified |
| File parsers outside media: HFS+, other mountable filesystems | Kernel filesystem bugs bypass userspace privilege boundaries and are reached by insertion | Separate HFS+ track; do not mix with decoder fuzzing |
| Network-facing IPC parsers (DLT, speech/DSI, navigation) | If field-hybrid binds them, malformed protocol messages may reach root services | Conditional on the unbinding test; separate from USB media |

The best adjacent non-FLIC candidates are therefore the **image-decoder cover
path**, the **metadata-to-UI path**, and **malicious USB peripheral parsing in
`ceconn`**, in that order. Before spending more fuzzing effort, obtain the
coverage map of what other researchers already tried (which parser, library,
format, process UID, crash behavior, harness). A negative FLIC result says
nothing about those components.

### ZGW model and auxiliary tools are not an exploit

The same repository's `zgw_lab.py` is explicitly a **synthetic TCP forwarder on
127.0.0.1**, not ZGW firmware. It has not been shown to represent a real
gateway's filtering, routing or authentication. `hu_ssh.py` only reads DIDs
F101/172A over HSFZ or checks an explicit SSH banner; it does not enable SSH.
The MINI EntryEvo ext4 mount observations also concern a different head unit.

For EN1 this means:

- There is no demonstrated ZGW-side bypass here that can be replayed on
  EntryNav1's FEM/BDC/gateway or onboard SPC5668.
- DID `0x172A` is an optional read-only diagnostic check for IP-layout
  disclosure; its layout is unverified even for EntryEvo and should not be
  assumed to apply to EN1.
- The transferable contribution is the cover-art lead and disciplined
  read-only tooling, not a gateway exploit.

## 3. DLT and the direct-Ethernet services

Field-hybrid mode is expected to load the ASIX adapter and expose a direct HU
interface at `192.0.2.2/24`. The permitted TCP targets include 3490, 3804 and
3806, plus interface-agnostic chains such as speech 48925. Binding is unverified
until the DUB-E100 test.

The latest public 130.x static analysis also describes hybrid rules as applying
to **both `eth0` and `usbDLink0`**, unlike earlier comments that emphasised only
`usbDLink0`. That has not been measured on a car. If true, after coding
`TRACE=01` the existing OBD/ENET `eth0` path may already expose DLT, 3804/3806
and the speech port without the USB dongle. The experiment should therefore
probe both interfaces, while treating this as a static claim until measured.

### Unverified claim: read-only partition blocks ASIX by rename

An anecdotal report says TRACE `01` makes the HU recognise an Ethernet adapter
but fail to activate it because a remaining step tries to rename an ASIX file
on a read-only partition. The reporter concludes SSH through the USB port is
impossible. This does not match the current public disassembly and should not
be treated as established:

- `do_field_mode()` is reported to call `set_kmodule_asix(get_coding_flags())`;
  `TRACE=01` makes that flag true. `do_debug_mode()` passes true unconditionally.
  Thus hybrid and debug are both intended to have ASIX available.
- `TRACE=01` alone does **not** start `sshd` or open port 22. SSH belongs to
  debug mode (F028 or the local debug state), where ASIX is hardcoded on and
  TRACE is not a prerequisite.
- A udev rule naming the interface `usbDLink0` is not a filesystem rename.
  Nothing in the published analysis says the supported-adapter path requires
  renaming a file on `/`.

The claim could still describe a real branch-specific bug or a misread symptom
on an unsupported adapter/revision. It should be checked by extracting the exact
rootfs and reading `set_kmodule_asix`, `/etc/udev/rules.d/96-ethDLink.rules`,
`startNET.sh` and the module/overlay layout. On-car confirmation requires the
correct USB VID:PID to enumerate and `usbDLink0` to acquire `192.0.2.2`.
Even if ASIX comes up, finding 3490/3804/3806/speech does not imply SSH; finding
no port 22 in TRACE=01 is expected.

### DLT on 3490

The 110-branch license metadata includes GENIVI DLT daemon and DLT system
components, so this is an old 2.x-era stack. DLT is unauthenticated and supports
control requests. The immediate value is information disclosure:

- daemon/software version;
- buffered startup logs;
- component names, paths and service state.

CVE-2020-36244 is a heap overflow in old dlt-daemon versions prior to 2.18.6.
CISA describes it as remotely exploitable, but the original issue #265 describes
the overflow in the client ring-buffer path reached by a connected local DLT
producer and daemon state changes. A TCP client is normally a consumer/control
peer, not a producer. Whether an unauthenticated TCP peer can force the daemon
into that buffered path with attacker-controlled data is not established.

Therefore DLT is currently a **recon and local-fuzzing target**, not a proven
remote exploit. Capture logs/version first, then reproduce with the exact daemon
or closest public version under ASan against TCP control-message input.

### 3804, 3806 and 48925

`3804` and `3806` have no public identity yet. `48925` is associated with the
speech-input chain. The latest public static analysis identifies the voice
service as running as root with `CAP_DAC_OVERRIDE` and `CAP_SYS_PTRACE`, using
Harman DSI through `servicebroker` (TCP 3746) and firewall-opened port 48925.
It reports only one in-binary command-execution sink, a `system()` call for a
`cp -f` backup routine, and explicitly says whether any network-reachable DSI
method feeds it attacker-controlled strings is unknown. First prove the port is
bound, then recover the DSI interface definitions/method table before probing.

## 4. KISU update/recovery: modified USB container hypothesis

This is now the strongest userspace design-flaw lead, behind the EVFS
direct-flash route in hardware proof but ahead of the parked HFS+ kernel work.
It would be high-payoff if a KISU trust-boundary mistake allowed a modified
update, and it remains worth examining if the EVFS bench test fails.

### New public static findings — 130.x, not yet on-car

The update added to the EntryNav repository on 2026-12-29 reports the following
from offline 130.x disassembly. They come from the issue owner's analysis, not
from our own binary inspection and not from execution:

- **Normal install path:** SWUP is hash- and signature-verified before
  extraction to `/aufs/kisu/install_area`; pre/post-install scripts then run via
  `/bin/sh`. The naive “feed it an unsigned update” idea is closed on that path.
- **Second control-command path:** a chain extracts to
  `/tmp/kisu/control_command_chk/` with no signature-verify call visible. The
  libarchive disk-write options (`0xE7`) omit secure no-dotdot/no-absolute/
  symlink restrictions, and the destination is described as
  `prefix + "/" + raw-tar-entry-name` without `..` filtering. This is the same
  path-traversal class as the NBT `apnnavc` overflow's file-write primitive,
  but here it is an archive extraction path. The author calls it observed in
  disassembly, not exercised. The trigger, caller privileges, archive format,
  whether an attacker controls the tar, and whether a traversal can escape the
  fixed `/tmp` prefix into a privileged location are all still to be verified.
- **`SIGNVERIFYOPTION`:** `kisuconf.ini` reportedly contains mode `1` (full
  SHA-256) in the reference image, while a BMW comment says mode `2` (SHA-1)
  bypasses SWUP signature verification. The setting is read once at startup,
  is not FIS-monitored, but sits on a read-only filesystem. Changing it would
  require an existing filesystem-write primitive or NAND rewrite; it is not a
  standalone USB bypass.
- **FIS is a detector, not an enforcer:** the Marelli integrity database stores
  hashes/modes/ownership for many rootfs files, but the analysis says a
  mismatch does not gate boot or execution; the worst observed consequence is
  a DTC. It does not cover `/system/bin/*` (including `kisuswagnt`) or
  `/opt/system/etc/*` (including KISU/firewall configuration). This makes FIS a
  weak obstacle to persistence after a write primitive, but does not provide
  the write primitive and does not disable signed-update verification.

### Exact-binary confirmation — our inspection

We have now extracted `kisuswagnt`, `kisuswman`, `kisurecovery`,
`kisuconf.ini`, `SWIP_0_3_6.xsd` and `libarchive.so.2.8.4` from the matching
130.026.001 AppFS/EVFS and checked the claimed extraction chain directly. Full
offsets, hashes and the unresolved gates are in the
[KISU feasibility assessment](kisu-update-feasibility-2026-12-30.md).

- The KISU agent and manager run as **root**; the agent has
  `CAP_DAC_OVERRIDE`. The agent scans USB media for `updNNNNN.bin`,
  `swup_<hash>_<version>.bin` and `swip_<hash>_<version>.xml`.
- The SWIP schema confirms that `ctrlcommand` is an XML element with values
  `install`, `undo`, `reset` or empty. The public issue's "control command"
  therefore lives in the update manifest rather than being a separate UDS
  request. The schema's own `spcData/description` note says the description is
  read only if a valid signature was found.
- `ControlCommandCheck()` creates `/tmp/kisu/control_command_chk/` and calls
  archive-extraction helpers. The low-level helper uses libarchive
  `archive_write_disk_new()`, sets
  `archive_write_disk_set_options(0xE7)`, takes the archive's raw
  `archive_entry_pathname()`, prefixes it with the destination, and writes it
  with `archive_write_header()`. `0xE7` omits both
  `ARCHIVE_EXTRACT_SECURE_SYMLINKS` (`0x100`) and
  `ARCHIVE_EXTRACT_SECURE_NODOTDOT` (`0x200`); libarchive 2.8.4 permits parent
  directory creation and treats dot-dot rejection as an opt-in flag.
- The helper is not indiscriminate: it extracts only entries whose raw
  pathname matches a supplied list of package names. That filter is the
  first gate: a traversal or symlink entry must still be admitted during
  package-name discovery.
- The SWIP/SWUP signature operations are separate functions and A&S callbacks;
  no signature-verification call is present in the scan →
  `ControlCommandCheck()` → extraction chain we traced. This makes extraction
  before signature acceptance a strong candidate, but the effective order and
  trigger still need a dynamic check on a bench.
- `/sbin/kisurecovery` is present in EVFS and runs as root at boot when its
  session/I-step log triggers exist. Its exact code contains
  `/usr/bin/timeout -t 120 /bin/sh`, `ExecuteScript` messages, `system()` and
  overlay/staging handling (`/aufs/kisu/install_area`,
  `/aufs/kisu/active_area`, `do_mount_overlay`). The inputs that select script
  names have not been traced.

The exact path is now a concrete candidate for an arbitrary-file-write-as-root
from a root service, needing no kernel exploit or UART. It is not yet an
exploit: no SWPC sample or function harness was available, and the entry-name
filter, pre-verification ordering and trigger are unproven.

### NBT Evo public-key replacement / debug flash is not an EN1 route

The repository [vandelayautollc/nbt-evo-reversing](https://github.com/vandelayautollc/nbt-evo-reversing)
describes NBT Evo work and is explicitly largely superseded by its toolkit
successor. Its two ideas do not transfer directly:

1. **Replacing the on-device FSC verification public key** is for NBT Evo's FSC
   certificate store used to validate feature/map codes. It does not replace
   the firmware-update signing key. The described workflow copies a replacement
   modulus over SSH *after* already obtaining root/debug access, so it is not an
   initial foothold. Even on EN1, forging an FSC would affect feature/map
   activation, not Linux debug mode or `sshd`.
2. **Flashing a config change to enable debug** relies on NBT Evo-specific
   bootloader/UDS behavior. The public script targets NBT Evo 007.xxx
   (`BTLD 00001FFD`), uses an owner-local L3 flash-auth key and unsigned
   “WOODOO” file-copy containers written live to
   `/fs/sda0/opt/sys/etc/starter.cfg`, changing an `OPT_DEBUG` option to enable
   `sshd`/`telnetd`/`qconn`. EntryNav1 has a different processor/OS, KISU
   update format, partition layout, bootloader/security levels and no known
   `starter.cfg`/`OPT_DEBUG` equivalent. The NBT Evo key, addresses and
   containers are not applicable; trying this on EN1 would at best be ignored
   and at worst brick the unit.

The transferable *concept* is that a small configuration change can enable
debug access if a writable path exists. EN1's equivalent configuration is the
root-owned `/var/opt/firewall/switch` and `debug_mode_manager`, not an NBT Evo
flash option. A root helper or post-install/file-write primitive should change
that state or invoke the manager directly. The new KISU control-command path is
a more relevant EN1-specific analogue to pursue than porting NBT Evo flashing.

### Two transports must not be conflated

New community notes from someone working on a USB-stick exploit describe a
two-stage chain:

1. **Payload delivery:** the HU's official update path reads a modified
   container from a **FAT-formatted USB mass-storage stick** (described in the
   note as an `updXXXXX.bin`-style / "SWPC" container).
2. **Post-exploitation network:** only after the payload has obtained code
   execution and enabled `sshd` is the DUB-E100 used as the network link to the
   now-open SSH service. The USB-Ethernet adapter **does not feed the KISU
   update parser** and is not the exploit entry path.

That distinction is correct in principle and is now adopted here. The DUB-E100
is an independent, read-only reconnaissance surface in `TRACE=01`; it is not a
delivery mechanism for a modified update package. Conversely, a successful USB
update payload need not depend on the hybrid network at all.

The container terminology still needs confirmation. The public
[EntryNav SGBD documentation](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/)
uses **SWUP** (Software Update Package), **SWIP** (software index
XML) and process classes such as `0xC0` software update package and `0xC1` SWUP
index package; it contains no `SWPC` token. The claimed sample's real filename,
magic, layout and branch should be obtained before equating "SWPC" with a SWUP
or SWIP container.

### What the public SGBD error model says about signature gates

The public [`entrynav.prg` documentation](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/)
lists distinct KISU failure codes:

- `0x40` KISU SWIP signature verification failed;
- `0x41` KISU SWIP XML corrupt;
- `0x42` KISU SWUP hash validation failed;
- `0x43` KISU SWUP corrupt or unexpected format;
- `0x44` KISU SWUP signature verification failed;
- `0x24` pre-installation script error and `0x25` post-installation script error.

This is the expected guardrail, not proof that every implementation is
bug-free. It means a modified container on a stock signed unit needs one of:

- a parser memory-corruption or logic bug reached **before** those checks;
- a signature/hash verification bypass, confusion between the SWIP and SWUP
  checks, or a downgrade/replay weakness;
- the separate recovery path executing staged content that does not pass
  through the normal signed-update checks;
- a payload that already carries a valid signature under a key the attacker
  does not legitimately own.

If a claimed modified container simply fails with `0x40`, `0x42` or `0x44`, it
is not a stock exploit. A screenshot of a working UI on an emulator or on a
pre-relaxed test rootfs is not proof that the signed retail unit accepts it.

### Unverified claim: re-signed modified SWFL opens SSH

On 2026-12-29 the public issue thread gained a claim that BMW coding-industry
tools modify and sign SWFL, BTLD and SWFK files with “SWE Creator”, using a
signing key stored in E-Sys. The same commenter also posted a root password.
No modified package, hash, signature, flash log or SSH session accompanied the
claim. Another participant disputed whether the E-Sys coding key was relevant,
and the repository itself still reports no shell or code execution. The public
claim as written concerns signing capability, **not a demonstrated EntryNav1
SSH login**.

This is technically separate from the F028/L5 gate:

- L5 is the UDS SecurityAccess level used to authorize debug activation.
- Re-signing a modified SWFL is a firmware supply-chain capability. If someone
  can patch AFS/EVFS/APPKERN (for example `00002466`, `00002465` or `0000246D`),
  correctly regenerate the inner SWE metadata and outer SWUP/SWIP signatures
  accepted by the unit, and flash it through a supported route, Linux could boot
  with `sshd` enabled, a modified `debug_mode_manager`, or an added login key.
  That would make F028 unnecessary rather than bypassing L5 at the UDS layer.
- It is not a free exploit. It requires a private signing key or signing
  service, plus a valid programming path. A known root password supplies
  neither.
- The L3/L4 coding key is not automatically an SWFL or SWUP package-signing key.
  The assertion that the required SWE key is present in E-Sys is unverified.
  Recovering or possessing a coding key must not be treated as equivalent.
- Even a validly re-signed SWFL must fit a correctly signed container or another
  accepted flashing path. The normal KISU path verifies both SWIP and SWUP.
  FIS being only a detector affects detection after a write; it supplies no
  signing capability.
- Commercial “EntryNav SSH” offerings commonly mean second-generation
  EntryNav2/EntryEvo, which has different hardware, firmware, images and unlock
  procedures. The public `kdrcoding` tool explicitly excludes first-generation
  EntryNav. EN2/EntryEvo or NBT EVO successes are not EN1 evidence.

For an owner without a BMW signing capability this is not currently actionable
through signing. Do not obtain, copy, publish or use a leaked signing key, and
do not include such a key, a modified vendor package, a password or a signed
proprietary image in this repository. The separate modified-EVFS direct-flash
report may avoid the signing step; see
[evfs-debug-patch-assessment.md](evfs-debug-patch-assessment.md).

Evidence that would establish the claim:

1. The unit is first-generation EN1 (for example BTLD `00001ABA`, SWFL
   `130.026.001`, Linux 3.1.10), not EntryNav2/EntryEvo.
2. An SSH transcript from that unit showing a root shell and `uname -a`, with
   interface, address and connection path identified.
3. The modified SWFL ID/version, a human-readable change summary and hashes of
   the signed inputs and outputs (no private keys).
4. How the inner SWE and outer SWUP/SWIP signatures were produced and accepted:
   legitimate signing capability, verifier flaw, or a pre-relaxed bench unit.
5. Flash log, persistence across reboot and a verified restore path on a spare
   unit, not on the daily car.

### Questions for the USB-stick claimant

1. What is the exact input filename, container magic/format and on-disk layout?
2. Which binary parses it first, and what happens on a stock signed unit?
3. Does the SWIP signature remain valid? Does the SWUP hash and signature
   verify? If not, which check is bypassed and why?
4. Which branch/versions were used: 110.x, 130.x, or only a modified/emulated
   image?
5. Does the update require the owner to select Software Update in iDrive, or
   does USB insertion trigger it automatically?
6. Is a user-space hook/UI patch part of the chain? If so, it is not an
   unassisted stock exploit.
7. What restore path was verified for the donor unit?

### Concrete staging and recovery hypotheses

Concrete observation from the official 110-branch boot-config package:
`post_inst.scr` selects files with
`find /aufs/kisu/install_area -type f -name ...` and copies them into `/bin` and
`/lib/systemd/system` as root. The named files include `earlystarter`, systemd
units and a script.

Attack hypotheses to test against the exact update binaries:

- **Recovery script execution:** does `kisurecovery` execute scripts or binaries
  from `install_area`/`active_area` after an unsigned or partially verified
  recovery path? If filenames reach a shell, quoting/metacharacter behaviour
  matters.
- **Staging replacement:** can a crafted archive, symlink, filename or failed
  update leave a malicious same-named file in `install_area` that
  `post_inst.scr` later copies into a privileged location?
- **Extraction before verification:** are any tar/XML/UBI/LZMA parsers exposed to
  user-supplied input before signature verification? Are payload hashes checked
  separately from the manifest?

A public commenter claimed an exploit over USB and an emulator with UI hooks,
but did not publish the mechanism or answer the entry-point questions. It is an
unverified lead. The 110-branch
`earlystarter` analysed here contains a dormant USB-recovery helper that would
launch `sshd -D`, but that helper has no caller in this build. Do not base a
plan on a latent routine being reachable.

The SGBD's `TAB_RECOVERY_STEPS` values describe recovery actions such as
restarting the process/system, clearing KISU updates, resetting to the last
I-Step, clearing persistence and activating subsystem mode. They do not by
themselves show a shell path, but they confirm that recovery/rollback is a
distinct code path worth inspecting for how staged/active areas are selected.

This route must be developed offline and tested on a spare unit or after a
proven full restore. A failed update on the daily car is the largest brick risk
among the software paths.

## 5. Hardware, RCM and the password

- The Tegra's UARTs, JTAG and device USB are on the card-edge side. A UART login
  prompt, if present, would let the owner test the cracked root credential. This
  may be the shortest practical path for someone comfortable probing the module,
  but there is no public pinout.
- The exact 130.026.001 kernel selects `CONFIG_ARCH_TEGRA_2x_SOC=y`. The
  second developer's public 110.x teardown reports a Tegra 3/T30 unit and no
  async UART on its baseboard; do not transfer its T30 pin or RCM assumptions
  to our 130.026.001 unit. For our branch, T20 RCM support is not established
  and the `fusee-launcher-new` path is not a pre-shell bootstrap. Treat RCM as
  an open hardware investigation, not a known exploit.
- The root password is a post-entry credential. It does not create an entry
  path and must be checked against the exact target shadow.

## Recommended order

1. PSdZData v4.63.11, the stock EVFS/manager, the BTLD L3 key and our second-car
   builder are verified. It reproduces the second developer's hardware-tested
   image (`2e575f98…`) byte-for-byte. The first developer's public builder
   independently reproduces its bench-tested `a44b39…` image. Two developer
   units now report success, but our own car has not been tested.
2. Before our own flash, read that car's own F15A, take a pre-flash NCD/CPS and
   `/coding` backup, capture the original `/var` switch at the first root
   window, and use a reviewed client that gates voltage and clears residual
   flash modes. After flashing, restore the same car's coding and verify the
   full menu. Use the second-car private client for its per-car F15A, voltage
   gate and cleanup; do not substitute the first public CLI's default F15A.
   E-Sys is not required for the EVFS write, but remains the relevant tool for
   the still-open F101 `TYPE_46`/SVK repair. The
   [stock-restore method](evfs-stock-restore-2026-12-30.md) defines the unwind
   order; a bench execution and brick-recovery test remain outstanding.
3. KISU is the active userspace track. The exact agent contains a root-owned
   libarchive extraction path with insecure traversal/symlink handling.
   Confirm the entry-name filter and pre-verification ordering in a disposable
   bench replica, then test only harmless marker targets. HFS+ is parked at
   static analysis until a UART-equipped spare bench or an emulated ARM32 test
   kernel is available.
4. If required for logging or an alternative surface, run the TRACE=01
   direct-Ethernet probe and fingerprint DLT and the other bound services.
   Do not expect SSH from TRACE alone.
5. Map EN1's cover-art path first: TagLib/Tracker extraction, `vmostMMP` raw
   image handling, the HMI image decoder and its UID. Then fuzz image decoders
   and metadata parsers in local ARM/emulated builds once exact versions and
   privileges are known. Do not repeat exhausted FLIC work; compare fuzzing
   coverage for the image decoder, metadata-to-UI path and privileged
   `ceconn` USB plugins.
6. Leave card-edge UART/RCM as the invasive fallback.
