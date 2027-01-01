# Experiment register

**Date:** 2026-12-29 (updated 2026-12-30)

This is the working list of experiments for the first-generation EntryNav1 in
the owner's 2015 BMW 318d. It is a research plan, not a promise that any route
will work. Destructive or persistent payloads belong on a restorable bench
unit, not the daily driver.

**Current stage:** two developer units (the original bench unit and a second
F31 car) now report a successful EVFS flash, finalization and debug SSH. The
second run also showed that the raw flash overwrites `/coding` and the SVK and
that residual flash/CommunicationControl state can keep the display dark until
cleanup. The second-car hardware-tested image (`2e575f98…`) has been reproduced
byte-for-byte by our builder. The first developer's public builder produces a
different, independently bench-tested `a44b39…` image. Our own car remains untested.
The next safe step is a preflight NCD/CPS and `/coding` backup, followed by a
spare-unit run with a proven stock-EVFS restore and the full cleanup/restore
sequence. The [stock-restore method](evfs-stock-restore-2026-12-30.md) and
offline kit checker now define that unwind, but the stock reflash is still
unexecuted and the F101 SVK entry remains open. All other tracks are secondary
unless that route fails.

The first developer's public CLI at
<https://github.com/BimmerSLO/entrynav1> implements the manual unlock flow and
a stock `restore` command, but its complete CLI has not been rerun end to end.
Its restore requires F101 to report the expected inventory, defaults F15A to the
reference unit, does not clear the `/var` debug switch, and does not restore
coding or SVK. The second developer's
car-tooling repository is private; the supplied handoff package is the
comparison source for that side.

Some private correspondence received during this project is intentionally not
summarized in this public repository. Any unverified claim from that material
must be handled separately and only published with its owner's consent.

## Evidence grades

- **A — verified here from primary public sources:** upstream Linux v3.1.10
  and the exact delivered 130.026.001 `hfsplus.ko` lack the CVE-2012-2319
  bounds checks; public EntryNav SGBD lists KISU signature/hash failures; our
  inspection found `post_inst.scr` staging copies and a dormant
  `Startusbrecovery` helper in a public update.
- **B — on-car or static community evidence:** F028 L5 gate; TRACE=01 selects
  hybrid/DLT; live TRACE coding; no CAFD debug switch.
- **C — proposed:** a modified update container directly enabling `sshd`, a
  complete USB-to-shell package, and any branch-specific chain not yet
  independently verified here.
- **D — private developer evidence, not independently reproduced here:** the
  reported modified-EVFS direct flash that forces `debug_mode_manager` into
  debug mode and produces and persists root SSH on ENET. The report, live/flash
  logs, scripts and manifest-verified hashes are now available and reviewed;
  the stock image, manager, patch bytes and L3 key have been independently
  checked. Two developer units (a bench unit and a second F31 car) are now
  reported successful; the raw 26-car logs are not included, and this project
  has not reproduced the chain. Treat the hardware evidence as developer
  reports pending our own verified bench run.

## Gate zero: establish our own unit

- [x] **G-01** Read F101/SVK over ENET. Record HWEL, BTLD, CAFD, EVFS, AppFS,
  APPKERN, IBAD, FLSL, every SWFL version and I-Step.
  (Completed on the owner car; see owner-unit-baseline.md.)
- [ ] **G-02** Back up NCD and read original TRACE. A coding backup is not a
  firmware or NAND restore. *(2026-12-30: the second-car handoff supplies a
  helper that backs up NCD/CPS and all `/coding` files, but our own car has not
  yet been backed up. The raw EVFS flash is now known to overwrite them.)*
- [ ] **G-03** Complete matching PSdZData extraction for the later tracks.
  Obtain EVFS 00002465, AppFS 00002466, APPKERN 0000246D and HMI packages as
  needed.
  *(2026-12-30: partially complete for the current route. The selective F30
  EntryNav1 v4.63.11 subset is present; EVFS 00002465 and its debug manager are
  verified, and the BTLD/security files were used for L3 validation. APPKERN and
  its embedded config, AppFS and its `hfsplus.ko` have now been recovered for
  Track H; HMI extraction remains incomplete. This is not a global full
  PSdZData tree.)*
- [x] **G-04** Extract and hash the kernel image/`vmlinux`, `hfsplus.ko`, kernel
  config and build identifiers. Completed for the 130.026.001 branch: the
  ZV/LZF kernel, 76,343-byte config and 93 KiB `hfsplus.ko` were extracted and
  hashed; see the
  [HFS+ feasibility assessment](hfsplus-usb-feasibility-2026-12-30.md).
- [ ] **G-05** Record which branch and exact versions every later test applies
  to. Never reuse another branch's symbols, offsets or test images.

**Stop condition:** if the exact SVK/kernel is unknown, do not run any
branch-specific kernel image. Do not run an unproven kernel payload on the
daily car. Do not flash a modified EVFS or reuse another build's function
offset on the daily car.

## Track F: reported modified-EVFS direct flash and debug SSH

**2026-12-30 update:** a developer report plus a manifest-verified evidence
archive (flash/live logs, scripts, hashes) was received and reviewed. It
confirms the method on one matching 130.026.001 bench unit and establishes that
E-Sys was not a prerequisite. Our car has not been reproduced. L3 key material
and proprietary firmware were not in the archive; the owner subsequently
supplied the L3 key privately and it passed the captured-response self-test
(not committed). See
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).

**Second-car handoff (2026-12-30):** a separate developer reports a successful
EVFS flash and finalize on another 130.026.001 vehicle. The raw flash overwrote
the vehicle's `/coding` and SVK record. NCD/CPS and `/coding` were restored
from that car's own pre-flash backup, after which the full menu returned; the
F101 SVK entry was not fully restored. The dark display was
caused by residual flash/CommunicationControl state and was cleared by
cleanup; the updated client does this automatically. An F101
`SWFL_00002465` `TYPE_46` placeholder remains after coding restore. The
second developer's builder and our public implementation reproduce the second
car's hardware-tested SWFL (`2e575f98…`) byte-for-byte. The first developer's
public builder reproduces its own bench-tested `a44b39…` image, which differs in
its UBIFS index branch and LZMA form. Our own car, a brick-recovery run and
cold-power testing remain open. See
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).

- [x] **F-01 Evidence and provenance.** Obtain the sanitized raw flash and SSH
  transcript, original/patched hashes, exact HWEL/BTLD/CAFD/SWFL versions and
  E-Sys/PSdZData versions from the reporter. Confirm whether the unit was
  stock before the experiment and whether any prior debug enablement, root,
  L5 or bootloader modification existed. Keep exact artifacts private until
  sharing terms are clear. *(2026-12-30: report/logs/scripts received; firmware,
  L3 key and full E-Sys log were not included; the L3 key was later supplied
  privately and validated.)*
- [x] **F-02 Programming-session authorization.** Establish how the unit was
  put into the programming/flash state, which SecurityAccess level or token
  was used, whether E-Sys or another tool held the session, and whether the
  writer handled erase/RequestDownload itself. PSdZData alone is not a flash
  recipe. Do not assume the reporter's authorization is available to us.
  *(2026-12-30: developer used Programming session 02 with L3 SecurityAccess;
  the L3 key came from BTLD 00001ABA/PSdZData but was not included. The owner
  later supplied it privately; it passed the captured-response self-test.)*
- [x] **F-03 Capture the UDS recipe.** Obtain or independently capture the full
  sanitized request/response sequence for EVFS: session setup, erase target,
  RequestDownload addresses/lengths, transfer units, CheckMemory and reset.
  Confirm block numbering, delays and recovery on error. Back up the stock
  EVFS package before any experiment. *(2026-12-30: patch log and script
  received; exact preconditions and erasure/download addresses are visible in
  the private evidence pack.)*
- [x] **F-04 Verify the exact target binary.** Extract EVFS `00002465` at our
  `130.026.001` version and locate `debug_mode_manager-3.9.0` (or the actual
  version present). Compare hash/strings with the reported build. Do not
  reuse the reported virtual address or ELF file offset without confirming it.
  *(2026-12-30: EVFS SWFL and manager hashes verified against v4.63.11; patch
  offset and bytes confirmed; patched-manager hash reproduced. See
  [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).)*
- [ ] **F-05 Validate the patch design.** Confirm `check_debug_mode()` return
  semantics, debug-switch arithmetic and all callers. The reported entry
  patch returns zero unconditionally. If other callers depend on its side
  effects or on field/undefined results, evaluate forcing the single debug
  branch in the automatic dispatcher instead. Verify the chosen bytes with a
  disassembler and a local ARM test if possible. *(The reported bytes and hash
  are confirmed. A full audit of other callers is still desirable.)*
- [x] **F-06 Offline image rebuild.** Reproduce the modification with the
  correct LZO data-node slot, UBIFS node length/CRC, LEB-to-PEB mapping and
  UBI geometry. Check whether the volume's VID data-CRC is unused
  (`0xffffffff`) or must change. Preserve the SWE descriptor and wrapper
  metadata for the first test; recompress the UBI, preserve the expected
  length/header, and verify the final SWFL decompresses byte-for-byte to the
  intended UBI before any flash. *(2026-12-30 corrected: our earlier builder
  omitted the active TNC index-branch length/CRC update and used an
  EOS-emitting LZMA stream. The second developer's builder with
  [lzma1_noeos.c](../tools/lzma1_noeos.c) reproduces the hardware-tested
  second-car image `2e575f98…` exactly. The first developer's public builder
  independently reproduces its bench-tested `a44b39…` image with the index
  branch left at 2,043 while the data node reports 2,046; the exact index
  tolerance is unresolved. Both variants need matching tooling and bench
  validation is still required for our own flash.)*
- [ ] **F-07 Determine what actually accepts the modified image.** Establish
  why the reported `CheckMemory` mismatch did not block boot. Separate
  client-side E-Sys checks from ECU-side verification, and verify whether
  signature/hash enforcement is absent, bypassed or merely reported. Capture
  FIS/DTC output. This is the key security question, not an invitation to
  disable checks.
- [ ] **F-08 Confirm SSH over ENET on our branch.** Verify the exact debug
  firewall rules: reported TCP 22 on `eth0` via `debug-input-hsfz`, plus
  `usbDLink0`. Test whether the ordinary OBD/ENET path exposes SSH without
  TRACE=01 or a USB dongle. Read the current HU address with the reported
  read-only DID `0x172A` rather than assuming an IP. Use an isolated network.
- [ ] **F-09 Persistence mechanism.** The second report says the stock debug
  manager restored on the patched-EVFS boot reads `/var/opt/firewall/switch`
  = raw bytes `04 86` (`0x0486` = 617·1 + 541) and enters debug mode after
  reboot. Verify the exact storage, byte order/format, permissions and boot
  reader. Determine what a stock-EVFS restore or factory update would do. Do
  not leave debug mode enabled on the daily car.
- [ ] **F-10 Verify login and reduce exposure.** After a port-22 listener is
  proven, test the known EN1 credential without printing it. The reported
  daemon is OpenSSH 5.2, requiring legacy host-key/KEX options. On the bench,
  if the goal is continued use, plan to rotate the credential or add a
  controlled key and restrict SSH to the isolated link.
- [ ] **F-11 Bench and restore gate.** Require a spare unit, stable power and a
  verified stock-EVFS restore or physical recovery path before the first
  modified flash. Preserve the original SWFL and full image hashes. A failed
  boot, bad CRC or interrupted multi-minute transfer can brick the daily car.
  *(2026-12-30: the second car's stock-recovery path was prepared but not
  executed. Its coding backup/restore worked, but that is not a brick-recovery
  test. A stock-restore method, backup checker and explicit order are now
  documented in [evfs-stock-restore-2026-12-30.md](evfs-stock-restore-2026-12-30.md).
  The bench execution still has to be done. This gate remains open.)*
- [ ] **F-12 Check the claimed USB alternative separately.** The reported
  modified/signed USB update did not open SSH and is not the chain above.
  Obtain its mechanism only if public and lawful; do not assume SWE signing
  or updater privileges are equivalent to the direct UDS path.
- [ ] **F-13 EntryNav2 transfer.** Do not apply this patch to EntryNav2. Its
  SSH gate, images and verification model differ. Treat EN2 only as a
  separate research question, not an expected beneficiary of this result.
- [ ] **F-14 Disclosure and artifacts.** Keep the modified BMW-derived image,
  exact patch artifacts, credentials and unpublished report out of Git and
  public issues. Publish only sanitized method, identifiers and verified
  results after consent and independent validation.
- [ ] **F-15 Replicate the stable transition on the bench.** Only during the
  controlled root window, write the two raw bytes `04 86` to the exact switch
  path, restore the original debug manager with its owner/group/mode and any
  xattrs intact, verify with `cmp`/hash, reboot, and prove root SSH returns
  under the stock binary. Record no reboot loop and stable uptime. This still
  requires the initial patched-EVFS flash.
- [ ] **F-16 Test real persistence.** Determine the `/var` filesystem/mount and
  whether `/var/opt/firewall/switch` is in NAND, eMMC or an overlay. Test a
  full ignition-off/power-loss cycle or Bus Ruhe, not only a warm reboot.
  Check whether a KISU or dealer update clears or replaces the file.
- [ ] **F-17 Separate FIS from SWE container integrity.** Confirm FIS file
  hashes/modes after restoring the original manager (the report says FIS is
  untouched/valid). Separately check whether the EVFS image/SWE descriptor
  still fails `CheckMemory`. If safe on a spare, test reflashing stock EVFS
  while retaining the persistent `/var` switch; do not assume that works.
- [x] **F-18 Request the stable-phase artifacts.** Ask for the sanitized
  `root_window_actions.py` (or equivalent), raw `cmp`/mode output, post-reboot
  `id`/`uname`/SSH banner/uptime, switch ownership/mode and FIS status. Keep
  exact scripts and outputs private until sharing terms and independent
  verification. *(2026-12-30: scripts, logs, hashes and live state received.)*
- [ ] **F-19 Manage the exposure if it becomes operational.** Persistent debug
  mode with OpenSSH 5.2 and a known root credential is a bench/research state,
  not a safe daily-driver configuration. Replace/rotate the credential or add
  a controlled key on the isolated bench, keep port 22 off public networks,
  and plan to revert the switch/restore stock behavior after research.
- [x] **F-20 Resolve the E-Sys-first/version-alignment requirement.** The
  developer says the trick is only manageable after first flashing with E-Sys,
  because the SWFL versions must match. Establish the exact E-Sys/PSdZData
  versions, target I-Step, affected module set and before/after SVK/SVT. Decide
  whether E-Sys was needed for version alignment, programming authorisation,
  or both, and whether E-Sys or a custom client wrote the patched EVFS. Ask
  specifically whether any E-Sys flash is still required when the car already
  reports the exact patch-source EVFS/AFS/APPKERN versions (our car reports
  `130.026.001`). Do not run an E-Sys flash on the car until this is answered.
  Use [evfs-reproduction-information-request.md](evfs-reproduction-information-request.md).
  *(2026-12-30 resolved: E-Sys was not needed for version alignment or
  authorisation; the unit already had the exact 130.026.001 inventory. E-Sys
  was used to capture the flash PDU sequence and later repair CAFD/SVK.)*
- [x] **F-21 Bound the E-Sys flash scope.** Determine the minimal safe target:
  EVFS only, the whole HU SWFL/CAFD set, or a full-vehicle I-Step update. Check
  whether BTLD/IBAD/CAFD or other ECUs change, whether coding is affected and
  whether the target I-Step can still be obtained from an authorised
  PSdZData/E-Sys source. Keep the daily car out of any exploratory full-vehicle
  flash.
  *(2026-12-30 resolved: no E-Sys flash is needed for the EVFS patch on our
  matching 130.026.001 unit. E-Sys/SVKManager remains the tool named for the
  open F101 `SWFL_00002465` `TYPE_46` placeholder.)*
- [x] **F-22 Derive and validate our L3 key.** From our own authorised Full
  PSdZData, derive the BTLD `00001ABA` L3 key in the `l3_00001ABA.py` format
  (`L3_N`, `L3_D`, `L3_E`, `L3_MODLEN`) and match the captured signature
  self-test in the developer client. Keep the key private; it is not the L5
  key and the developer archive did not include it. *(2026-12-30: the owner
  supplied the derived key privately. Developer-client self-test and an
  independent calculation both match the captured response; RSA-1024/e=3,
  128-byte modulus. Stored only in ignored private storage.)*
- [x] **F-23 Verify exact binary/container hashes.** Obtain our stock
  `swfl_00002465.bin.130_026_001` and check for SHA-256 `6ED2...`; extract
  `debug_mode_manager-3.9.0` and check for 29,052 bytes and SHA-256 `85D9...`.
  Do not flash if either differs. Record owner/group/mode.
  *(2026-12-30: exact matches; FIS record confirms uid 0, gid 2002, mode
  104750 octal, setuid-root. See
  [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).)*
- [x] **F-24 Verify F15A portability.** Compare our F101 SVK's 13-byte F15A
  field with the successful unit's. Determine whether our own current
  fingerprint can be written, or whether the developer's captured value can be
  reused safely. Test only on the bench; record the write response and post-boot
  SVK/F101.
  *(2026-12-30 resolved method: the second-car client reads each car's 13-byte
  F15A from F101 and aborts unless `2E F15A` is accepted. The second car had a
  different value and SVK composition and succeeded. Do not reuse a captured
  value; our car's own preflight still has to be done.)*
- [ ] **F-25 Adapt and review the raw-UDS client.** The supplied scripts are
  Windows/PuTTY-oriented and use developer paths/IPs. Review the protocol and
  preconditions, parameterise the gateway discovery, and implement/adapt a
  macOS-capable client without committing any L3 key, password, raw firmware
  or unpublished developer code. Exercise only against a bench unit.
  *(2026-12-30: a tested macOS/Linux client is in the private second-car
  handoff, with explicit gateway/local IP, F15A auto, voltage gate and automatic
  post-flash cleanup. It has not been reviewed or integrated into this public
  repository. The first developer's public MIT CLI now provides another
  implementation with build/preflight/unlock/restore commands, but its complete
  CLI has not been rerun end to end; its restore defaults F15A to the reference
  unit, requires the expected F101 inventory and does not clear the `/var`
  switch.)*
- [ ] **F-26 Test the optional clean final state.** After writing the persistent
  switch and restoring the manager, test whether reflashing the stock EVFS
  preserves `/var` and SSH while making CheckMemory/SWE integrity correct.
  Also test a full cold power-loss/Bus-Ruhe cycle and a later coding/update
  cycle.
  *(2026-12-30: the second car's restore fixed CAFD/NCD and `/coding`, but did
  not include a stock-EVFS reflash or a cold-power test. CheckMemory was not
  rechecked after the manager restore. Still open. The stock reflash must also
  keep root available long enough to restore `/coding`, then restore the
  original `/var` switch before the final field-mode boot.)*
- [x] **F-27 Obtain an independent second-unit reproduction.** One developer
  bench unit was not independent verification. Seek a second unit/owner
  reproduction. *(2026-12-30: a second developer reports success on another
  130.026.001 car with different SVK/F15A composition. Raw logs referenced by
  the handoff are not included in the archive; this project has not reproduced
  it on hardware. Our own-car work is tracked by F-11 and F-26.)*
- [ ] **F-28 Resolve the F101 SWFL placeholder after coding restore.** After
  NCD/CPS and `/coding` restore, F101 still showed `SWFL_00002465` as
  `TYPE_46_46464646_070_070_070`. Repair it with E-Sys/SVKManager or an
  equivalent authoritative tool; do not reflash the EVFS for it. Verify the
  inventory, CAFD and NCD after repair on a bench unit.
- [ ] **F-29 Reconcile the first-run E-Sys scope count.** The scope summary
  names 13 SWFLs while the report says 18. Decide whether this is a summary
  filter or a different count; keep it as an evidence-provenance caveat, not a
  reason to reflash.
- [ ] **F-30 Capture the original persistent state before finalizing.** At the
  first root window, before the finalize helper writes `04 86`, record whether
  `/var/opt/firewall/switch` exists, download its exact bytes and inventory
  research-only keys, services and data under `/var`. Do not assume the
  original switch was the field value. This cannot be done on the stock car
  because there is no root SSH. The reported bootstrap branch skips the switch
  write because its patched `check_debug_mode()` already reports debug mode;
  verify the still-present value before finalizing.
- [ ] **F-31 Execute the stock restore on the bench.** Flash the exact stock
  EVFS, confirm whether the retained `/var` switch still provides root SSH,
  restore the car's NCD/CPS and `/coding`, verify CAFD/NCD/menu and CheckMemory,
  then restore the recorded switch and prove SSH is closed in normal field
  mode. Repeat a cold boot and compare F101/SVK with the pre-flash snapshot.
  Follow the [stock-restore method](evfs-stock-restore-2026-12-30.md); do not
  run this on the daily car before the bench result.
- [ ] **F-32 Establish an E-Sys/SVKManager recovery route.** If relying on
  E-Sys for coding or F101 SVK repair, obtain a licensed, tested installation
  with the correct PSdZData/I-Step and prove it on a responsive bench unit.
  E-Sys is not installed in this workspace. It does not recover an
  unresponsive BTLD and is not a substitute for the car-specific backup when
  exact `/coding` bytes are required.
- [ ] **F-33 Reconcile the two known-good patch-image variants.** The first
  developer's public builder reproduces the bench-tested `a44b39…` image, whose
  data node reports 2,046 bytes while its index branch remains 2,043. The
  second developer's builder, matched by ours, updates the branch to 2,046 and
  produces `2e575f98…`. Establish on a bench whether the difference is
  compression/padding tolerance or another variable before generalising across
  firmware. The current own-car plan uses the second variant.
## Track H: HFS+ / CVE-2012-2319

### What is independently supported

The exact 130.026.001 APPKERN and AppFS have now been recovered offline. Their
ZV/LZF-compressed Linux Image expands to 5,807,812 bytes, its embedded config
and kallsyms were recovered, and the exact `hfsplus.ko` was found in AppFS. The
module lacks all three bounds checks added for CVE-2012-2319
(`hfsplus_readdir()` at `.text` offsets `0x4bf8` and `0x4d3c`, and
`hfsplus_rename_cat()` at `0x4840`). The destination is a 248-byte
`hfsplus_cat_entry` union. `hfsplus_bnode_read()` copies the full on-disk
record length without a cap.

The delivered kernel has `# CONFIG_CC_STACKPROTECTOR is not set`, no KASLR and a
fixed text base of `0x80008000`; the module has no canary checks. The stock
`ceconn` recognises HFS+, both stock configs set `MOUNT_READONLY=YES`, and the
mount call uses `MS_RDONLY|MS_NOSUID|MS_NOEXEC|MS_NOATIME`. HFS+ is a module
(`CONFIG_HFSPLUS_FS=m`) that Linux 3.1 can autoload by its filesystem name; the
module tree and `modprobe` are present. `vmostMMP` watches mount points and has
recursive-scan code; `bullet` has per-mount indexing paths. The automatic
insertion-to-directory-enumeration chain is therefore strongly indicated by
static evidence but has not been observed live. Full evidence and hashes are
in [the HFS+ USB feasibility assessment](hfsplus-usb-feasibility-2026-12-30.md).

The practical exploit constraint is that the overflow crosses the live
`hfs_find_data` before reaching saved return state, and the normal exit uses
that overwritten object in `hfs_find_exit()`. A naive malformed record is
expected to panic rather than give control. No exploit was built or found.

The track is parked because this project lacks physical UART access without
opening the unit. TRACE=1 and OBD/ENET do not substitute: TRACE exposes
userspace DLT on hybrid network interfaces, not the kernel console, and the
exact kernel has no netconsole, pstore, ramoops, kexec or crash-dump support.
A malformed test without kernel observability cannot produce a stack trace or
reliable attribution.

### Tests

- [x] **H-01 Static vulnerability check.** Disassemble our `hfsplus.ko`; confirm
  absent length bound before the catalog copy and record struct/stack offsets.
  Confirmed at both `hfsplus_readdir()` copies and in `hfsplus_rename_cat()`;
  the 248-byte union, on-disk length propagation, uncapped `hfsplus_bnode_read`
  and absence of stack canaries were checked in the exact binaries.
- [ ] **H-02 Mitigations and symbols.** Kernel base, no-KASLR, canary state,
  ARM mode, SMP/PREEMPT, LSM/SECCOMP settings and the embedded kallsyms symbol
  table are recovered from the exact image. Remaining: any runtime memory-
  permission checks, gadget selection and exact module/stack addresses for a
  candidate chain.
- [ ] **H-03 Trigger chain.** Kernel autoload, `ceconn` HFS+ recognition, the
  stock read-only mount flags and mount-watching/recursive-scan code are
  confirmed in binaries. Remaining: observe a benign HFS+ mount and directory
  enumeration live on a spare, and establish whether insertion alone suffices
  or user selection of the USB source is required.
- [ ] **H-04 Independent PoC.** Reproduce a minimal malformed HFS+ trigger on a
  spare or a controlled ARM32 test kernel before any car test. Start with a
  benign HFS+ control and retain UART/kernel logs. The earlier white-screen
  observation is not a reproducible PoC. **Blocked** until a UART-equipped
  spare bench or an emulated ARM32 test kernel is available; TRACE/DLT cannot
  substitute for kernel logging.
- [ ] **H-05 Privilege-escalation design.** Evaluate whether the stack overflow
  can yield controlled kernel execution on this ARM32 build. This must account
  for the overwritten `hfs_find_data` and `hfs_find_exit()` cleanup path, which
  a naive saved-return-address overwrite does not survive. If a primitive is
  found, verify a stable delivery context, background jobs, a usable
  `/dev/null`, and the ports/timing needed to turn it into the project's root
  outcome.
- [ ] **H-06 Delivery A — direct network shell.** Once root execution exists,
  use foreground-only actions to open a shell to the owner's host on an
  interface/port allowed by the active firewall profile. Confirm host firewall
  and interface addressing.
- [ ] **H-07 Delivery B — enable SSH/debug, then DUB-E100.** Invoke the actual
  debug-mode/SSH mechanism at runtime, attach the supported DUB-E100 in
  `TRACE=01` (or resulting debug) mode, and connect on port 22. This combines a
  root primitive with the known USB-Ethernet surface and is preferable to
  relying on an ad-hoc network shell if it can be made runtime-only.
- [ ] **H-08 Delivery C — persistence.** Only on a bench with a documented
  restore plan, test saving configuration/authorized keys and surviving reboot.
- [ ] **H-09 Trigger reliability.** Insert after boot, never boot with a
  modified stick, capture the media event and host packet activity, remove at
  the first anomaly or timeout.
- [ ] **H-10 Proof.** Accept success only on an interactive `id` showing uid 0
  and a controlled write. Reboots, a frozen UI or a blank/white screen are not
  proof of root. The earlier white-screen observation should not be counted as
  an HFS+ success signal without kernel/service logs.
- [ ] **H-11 Cleanup.** Remove the stick, reboot, and verify normal HU state.
  Do not use a kernel exploit on the daily car while no validated restore
  exists.

**Safety:** HFS+ corruption can hang/reboot the unit. No validated NAND/eMMC
restore is known for the field cars described in this project. Prefer a
restorable bench.

## Track D: enable debug mode without the F028/L5 signature

F028 is one caller of the debug-mode machinery, not the machinery itself. The
goal is either to invoke `debug_mode_manager start` via another trusted path or
to change the state that `debug_mode_manager` reads at boot. Retrying the same
F028 request with `0x01` and a lower-level coding key is not a new experiment:
the static gate requires session `0x60` plus SecurityAccess level `0x15`.

- [ ] **D-01 Call-site inventory.** Search the exact EVFS/AppFS/rootfs and all
  systemd units, udev rules, D-Bus services and scripts for every reference to
  `debug_mode_manager` and `/var/opt/firewall/switch`. Confirm whether any
  caller other than the diagnostic routine and the automatic boot path exists.
- [ ] **D-02 Orphan-unit investigation.** Determine whether
  `fw-debug-mode.service` can be started indirectly through systemd/D-Bus,
  dependencies or sockets, despite having no `[Install]` section. Static
  absence from `*.wants/` is not proof that no runtime path can start it.
- [ ] **D-03 `vmostcdcfb` reference.** Reverse the one non-diagnostic binary
  said to reference the debug manager. Determine whether vehicle/MOST events,
  D-Bus messages, files or environment values can make it invoke the manager.
  A string reference alone is not a trigger.
- [ ] **D-04 Setuid contract.** Inspect `debug_mode_manager` file mode,
  ownership/group, argument handling, caller checks, inherited environment and
  the exact `start` operation. Determine whether any unprivileged process can
  legally invoke it, whether only group 2002 may, and what it requires from
  the caller. If any local code execution is obtained, this decides whether it
  can be escalated to debug mode.
- [ ] **D-05 Switch semantics.** Reverse the two-byte
  `/var/opt/firewall/switch` parser: accepted debug/field values, read timing,
  reboot requirement and file permissions. Determine whether any existing
  writable interface, update transaction or recovery path can set it without
  full root.
- [ ] **D-06 Other diagnostic jobs.** Enumerate the other EntryNav routines and
  SGBD jobs reachable from Default/Extended without SecurityAccess. Check
  whether any indirectly writes the switch, calls the manager, or passes a
  string to a privileged shell/executor. Require static evidence before any
  fuzzing; do not assume names such as “factory” or “GPIO” are safe.
- [ ] **D-07 Alternative privilege paths.** Look for D-Bus/Polkit/systemd
  methods, writable service configuration, or setuid/symlink/TOCTOU issues
  that cross from an unprivileged service user to root or group 2002.
- [ ] **D-08 Already-root convergence.** If HFS+, KISU staging, a network
  service or a media parser yields code execution as root or as a caller
  allowed to run the manager, invoke the runtime-only debug/SSH path and test
  the known root password over the DUB-E100. This is not an L5 bypass; it is a
  different route to the capability F028 would provide.
- [ ] **D-09 Normal coding and CAFD.** Keep this closed unless contradictory
  evidence appears: the only relevant CAFD function is TRACE (`00/01/02`), and
  `01` selects hybrid rather than debug. `TRACE=02` was treated as field in
  the reference binaries.
- [ ] **D-10 Signing bypass only with evidence.** Do not pursue raw F028 replay
  or key guessing without a concrete verifier flaw. Static review found RSA
  shared-prime/ROCA/small-factor/perfect-power/padding checks negative; L5
  remains the strong boundary.
- [ ] **D-11 Locate the F028 verifier.** Determine from the exact firmware
  whether the Start gate is enforced by the gateway/BTLD/MPC5668 diagnostic
  component, a Linux service, or both. A patch must reach that actual code;
  changing `debug_mode_manager` in the Linux rootfs does not remove an upstream
  diagnostic gate.
- [ ] **D-12 Boot-time persistence preconditions.** If (and only if) a root
  write primitive exists, test on a bench whether the root filesystem can be
  remounted/overlaid and whether the boot chain enforces signed files or
  dm-verity. FIS is reported to be a DTC-only detector, but that does not prove
  the kernel/rootfs is unverified or writable. Runtime-only debug enablement is
  preferred.
- [ ] **D-13 Least invasive persistent action.** Once arbitrary root write is
  available, setting the debug value in `/var/opt/firewall/switch` and cleanly
  rebooting is likely simpler and safer than editing `sshd.service`, the
  setuid manager or F028 code. Verify the exact value/parser and keep a restore
  plan. If the only primitive is runtime execution, invoke
  `debug_mode_manager start` directly and do not make a persistent change.

## Track N: TRACE=01 and direct USB-Ethernet

- [ ] **N-01** Read original TRACE; back up NCD. If 00, consider normal NCD
  coding to 01 with readback and reboot. If 02, stop.
- [ ] **N-02** Insert supported DUB-E100/AX88772B into armrest USB; configure
  host 192.0.2.1/24 and verify enumeration.
- [ ] **N-03** Probe 192.0.2.2 for 3490, 3804, 3806, 48925, navigation and
  conn-static chains, and 22.
- [ ] **N-04** If 3490 is open, capture DLT and query GET_SOFTWARE_VERSION.
  Fingerprint the daemon; reproduce suspected bugs only on a local replica.
- [ ] **N-05** If 3804/3806 are open, map the owning process and protocol from
  the exact rootfs before sending non-passive probes.
- [ ] **N-06** If 48925 is open, establish actual DSI request dispatch and
  whether any path reaches a privileged executor. Do not assume from symbols.
- [ ] **N-07** Do not expect 22/65200/8888 in field-hybrid mode. Plain-field
  Ethernet firewall rules and the `usbDLink0` hybrid profile are different.
- [ ] **N-08 Hybrid on `eth0` as well as `usbDLink0`.** New public 130.x static
  analysis says the hybrid rules open DLT/UDS/speech ports on both `eth0` and
  `usbDLink0`. After `TRACE=01` and reboot, scan the existing OBD/ENET `eth0`
  path first as well as the dongle interface; do not assume the DUB-E100 is
  required for the services to be reachable. Treat as static until measured.
- [ ] **N-09 Speech/DSI protocol recovery.** If 48925 is bound, recover the
  Harman DSI method/interface definitions and `servicebroker` relationship.
  The public static analysis reports root UID, DAC-override/ptrace caps and a
  single `system()` used for a `cp -f` backup routine, but no proven
  attacker-controlled path into it. Do not send malformed DSI to the car.
- [ ] **N-10 Adapter revision check before car test.** Confirm with `lsusb` on
  a Linux host (or system information on macOS) that the adapter enumerates as
  `2001:3c05` for DUB-E100 or `0b95:772b` for AX88772B. Other DUB-E100
  revisions/VID:PIDs may not match the udev rule and are not evidence about the
  supported path.
- [ ] **N-11 Static ASIX/rename audit.** From the exact EVFS/AppFS extract,
  read `/etc/udev/rules.d/96-ethDLink.rules`, `startNET.sh`, mount flags and
  the `set_kmodule_asix` disassembly in `debug_mode_manager`. Check for any
  file rename/write on a read-only path. An unverified report claims adapter
  recognition but activation failure due to renaming an ASIX file on a
  read-only partition; current static analysis says hybrid loads ASIX when
  TRACE=01 and debug loads it unconditionally. Do not accept the claim or a
  universal "SSH impossible" conclusion without this check.
- [ ] **N-12 Live link verification.** In TRACE=01 with a supported adapter,
  check for link/ARP/192.0.2.2 and expected hybrid listeners. If the adapter
  is absent, distinguish USB enumeration failure, wrong VID:PID, ASIX load
  failure and udev/network setup failure. Do not expect port 22 in hybrid.

## Track K: KISU, SWUP/SWIP and recovery

### Exact-binary status (2026-12-30)

The matching PSdZData AppFS/EVFS supplied `kisuswagnt`, `kisuswman`,
`kisurecovery`, `kisuconf.ini`, `SWIP_0_3_6.xsd` and libarchive 2.8.4. Both
agent and manager services run as root; the agent has `CAP_DAC_OVERRIDE`.
`kisuswagnt` scans USB media for `updNNNNN.bin`, SWIP XML and SWUP `.bin`
files. Its `ControlCommandCheck` path extracts SWPC entries into
`/tmp/kisu/control_command_chk/` and parses the SWIP `ctrlcommand` metadata.
The extraction helper sets `archive_write_disk_set_options(0xE7)` and writes
entries using a prefix plus the raw `archive_entry_pathname()`, without
`ARCHIVE_EXTRACT_SECURE_NODOTDOT` or `ARCHIVE_EXTRACT_SECURE_SYMLINKS`.
Signature helpers and A&S completion callbacks are separate from this
scan/extraction chain, making pre-verification extraction a strong candidate;
the effective ordering has not yet been verified dynamically.

`kisurecovery` is now available and confirms root script execution
(`/usr/bin/timeout -t 120 /bin/sh`, `ExecuteScript`, `system()`), staging paths
`/aufs/kisu/install_area` and `/aufs/kisu/active_area`, and overlay selection
through `do_mount_overlay`. Full details and hashes are in the
[KISU feasibility assessment](kisu-update-feasibility-2026-12-30.md).

- [ ] **K-01** Reverse the exact signed-update verifier: SWIP signature, SWUP
  hash, SWUP signature, format/corruption checks and their order. Public SGBD
  error codes include 0x40, 0x42, 0x43 and 0x44.
- [ ] **K-02** Verify `SIGNVERIFYOPTION`, SHA-1/SHA-256 handling, and any
  signature-bypassed branch in `kisuswagnt`.
- [ ] **K-03** Audit libarchive 2.8.4 XAR/symlink/path handling in the update
  extraction path; look for a way to stage files into `/aufs/kisu/install_area`.
  Exact flag usage (`0xE7`) and raw entry-path concatenation are confirmed;
  the archive-entry filter and an actual escape still need testing.
- [ ] **K-04** Reverse `kisurecovery` selection of `install_area`/`active_area`,
  trigger units, quoting and script execution. The binary is now available and
  root script execution and overlay selection are present; the exact script
  names/inputs and privilege boundary remain to be traced.
- [ ] **K-05** Check whether `istep_update_requested.log` or `kisu_session.log`
  can influence recovery. These are hypotheses, not findings.
- [ ] **K-06** Confirm reachability of the observed `post_inst.scr` privileged
  copy/find staging boundary on a stock signed unit.
- [ ] **K-07** Obtain the mechanism/sample for any claimed modified update
  container. Public SGBD uses SWUP/SWIP terminology; resolve naming and verify
  signature/hash gates. Keep this distinct from HFS+.
- [ ] **K-08** Only after an offline PoC, validate on a restorable unit. A
  failed write on the daily car is the highest software brick risk.
- [ ] **K-09 Control-command trigger and privilege.** Confirm the caller,
  trigger and priority of the SWIP `ctrlcommand` check. The "control command"
  is an XML element (`ctrlcommand`) with values `install`/`undo`/`reset`; the
  caller is the root `kisuswagnt` SWPC scan, and the extraction helper is
  identified. The menu/USB state gate and whether a hostile archive can reach
  the scan remain open. Do not test it on the car.
- [ ] **K-10 Archive traversal potential.** Test `..`, absolute paths and
  symlink/hardlink entries only in an isolated replica. Determine whether
  writes can escape `/tmp/kisu/control_command_chk` into a path later trusted
  by root or into `/var/opt/firewall/switch`. The libarchive options (`0xE7`)
  and `prefix + "/" + name` construction are confirmed. Extraction is
  restricted to an entry-name vector built from package content; that filter
  must be tested before either `..` or symlink traversal is claimed.
- [ ] **K-11 `SIGNVERIFYOPTION` reality check.** Confirm from the exact
  `kisuswagnt` and `kisuconf.ini` which values map to full SHA-256 versus the
  SHA-1/“signature bypassed” branch, when it is read and whether the file is
  writable. It is on a read-only filesystem, so this is useful only after a
  write primitive or NAND access; do not treat it as a standalone USB bypass.
- [ ] **K-12 FIS enforcement boundary.** Confirm the public claim that Marelli
  FIS is only an integrity detector producing a DTC, not a boot/execution gate,
  and which paths it omits. This affects persistence after a write primitive,
  not whether signed updates are verified.
- [ ] **K-13 Rootfs provenance for rules/configuration.** The udev rule,
  `startNET.sh`, module files and `debug_mode_manager` come from the HU
  application/system SWFL containers (for example 00002466 AppFS and
  00002465 EVFS), not from public update fragments or PSdZData Lite. After the
  SVK is read, extract the exact versions from PSdZData Full or an authorised
  dump before drawing conclusions about read-only-path behaviour.
- [ ] **K-14 Pre-verification ordering.** Establish dynamically whether the
  `ControlCommandCheck` extraction occurs before the SWIP signature is
  accepted, including whether a callback or earlier state check outside the
  scan function changes the order.
- [ ] **K-15 Isolated archive-filter test.** With a legal format sample or a
  synthetic archive, test the entry-name filter and `0xE7` extraction in a
  disposable ARM/rootfs replica using harmless marker paths. Do not write a
  persistent state file or attempt recovery execution until this passes.
  The exact sequence, existing package baselines and stop conditions are in the
  [KISU bench test plan](kisu-bench-test-plan-2026-12-30.md).

## Track S: SWFL re-signing and signed modified firmware

- [ ] **S-01 Obtain the exact claim.** Locate any public statement reporting SSH
  after a SWFL modification. Record the unit, generation, BTLD, SWFL version,
  evidence shown and whether a signature key or verifier flaw was used. As of
  the 2026-12-29 issue review the closest public statement described commercial
  SWE signing capability; no EN1 SSH proof was shown.
- [ ] **S-02 Separate EN1 from EN2.** Confirm the claimant's head unit is
  first-generation EntryNav1 (130.026/Tegra 2x branch, Linux 3.1.10, BTLD 00001ABA) rather than
  EntryNav2/EntryEvo or NBT EVO. Commercial “EntryNav” tools and SSH Feature
  Installer codes generally target EntryNav2; do not transfer their results.
- [ ] **S-03 Map the signing layers.** From official public SWFL/SWUP/SWIP files,
  determine what the inner SWE signature covers, what the outer update
  signatures cover, and which keys are required to modify and install each
  layer. Distinguish SWE/SWUP signing from NCD/L3/L4 coding and from L5
  debug-activation SecurityAccess. Treat all key identities as unverified until
  checked from the actual verifier.
- [ ] **S-04 Check authorised key availability only.** Determine whether a
  legitimately licensed BMW tool or service can produce a signed modified
  package for the owner's own unit. Do not acquire, request, copy, publish or
  test leaked/unauthorised signing keys or pre-signed vendor payloads.
- [ ] **S-05 Establish what would need patching.** If signing were available,
  identify the minimal rootfs change that enables debug/SSH (AFS `00002466`
  likely carries systemd/debug files; confirm from the exact extraction). Do not
  assume a single service edit survives read-only mounts, FIS or boot checks.
- [ ] **S-06 Bench-only validation.** Only after a lawful signed sample and a
  verified full restore would a spare unit be risked. Verify normal KISU/SWIP
  and SWUP acceptance, SSH persistence after reboot, and FIS behaviour. Never
  flash a modified SWFL to the daily car.

## Track M: MP3/MP4 and media stack

- [ ] **M-01** Fingerprint TagLib, Tracker extractors and GStreamer versions
  and privileges in the exact rootfs. Public 110-branch update contains old
  TagLib, `libextract-mp3.so`, GStreamer 0.10 and `vmostMMP`.
- [ ] **M-02** Determine automatic trigger surface: insertion/indexing versus
  playback.
- [ ] **M-03 Cover-art path mapping.** Trace ID3 APIC, FLAC PICTURE, MP4 `covr`
  or other embedded images from TagLib/Tracker into `vmostMMP` and the HMI.
  Determine which image decoder (for example `libDevIL`, libpng/libjpeg, or a
  custom path) receives the raw bytes and whether thumbnail/cover selection is
  automatic.
- [ ] **M-04 Privilege check.** Identify the UID/GID of every process in the
  cover-art decode and display path. A decoder bug is only a direct root route
  if that process is privileged; otherwise identify the next privilege step.
- [ ] **M-05 EN2 lab lead verification.** A public EntryNav2 repository claims
  crafted PNG cover art reached the EN2 HMI decoder and gave root in QEMU only,
  using a replacement kernel/shims with no public payload or root cause. Ask
  for the responsible library/bug class if permitted, and search the EN1
  decoder for the same defect rather than assuming code reuse. Do not treat
  the ZGW synthetic forwarder as evidence for a real gateway bypass.
- [ ] **M-06 Local decoder testing.** Reproduce the own-firmware parsing path
  with benign PNG/JPEG/WebP images first; then fuzz image decoders and metadata
  parsers under ASan/QEMU on local ARM/emulated builds. No specific EN1 bug is
  identified yet.
- [ ] **M-07 Optional read-only `0x172A`.** The EN2 diagnostic tool reads DID
  `0x172A` for a candidate IP layout. Probe EN1 read-only in Default/Extended
  and record positive/negative response; do not assume the EntryEvo layout.
- [ ] **M-08** Keep media-content tests separate from filesystem tests and from
  unrelated display/service watchdog failures.
- [ ] **M-09 Coverage reconciliation.** Before new fuzzing, collect which
  formats/parsers other researchers already exhausted (including FLIC), which
  libraries and UIDs were involved, and whether crashes were memory-corruption
  or ordinary errors. Do not duplicate completed FLIC work.
- [ ] **M-10 Metadata-to-UI path.** Trace ID3v2/ID3 unsync, UTF-16, APIC, MP4
  atoms, FLAC/APE/Vorbis comments through TagLib and Tracker into
  `vmostMMP`/HMI text handling. Test long, malformed and inconsistent lengths
  in local builds; a decoder bug is not required for a metadata-path bug.
- [ ] **M-11 Malicious USB peripheral / `ceconn`.** Determine whether MTP,
  Apple accessory, Android or mass-storage plugin parsing occurs automatically
  from the armrest port and as which UID. If privileged, evaluate emulating a
  minimal MTP/accessory device on a dedicated test board and fuzz host-side
  enumeration metadata locally. Do not connect untrusted devices to the car.
- [ ] **M-12 Exact GStreamer plugin inventory.** The public update names core,
  typefind, decodebin, audioparsers, FLAC and OMX components; `vmostMMP` may
  contain more. Enumerate loaded plugins from rootfs before choosing targets.
  Exclude FLIC unless new evidence changes its status.

## Track W: hardware fallback

- [ ] **W-01** Locate card-edge UART/console on a spare module or with a
  documented pinout; use the cracked root password only at a real login prompt.
- [ ] **W-02** Confirm SoC and RCM PID before considering physical recovery;
  the exact 130.026.001 kernel selects `CONFIG_ARCH_TEGRA_2x_SOC=y`, while the
  second developer's public 110.x teardown reports Tegra 3/T30 and no baseboard
  UART. Do not transfer T30 or T20 RCM details across branches.
- [ ] **W-03** Full NAND/eMMC dump is a recovery prerequisite, not an entry
  route.

## Verification discipline

- Validate any privately supplied exploit report against raw artifacts:
  hashes, kernel module disassembly, builder scripts, emulator output and raw
  logs. Prose alone is not verification.
- Check branch and build identifiers before applying any result.
- Keep independently verified findings separate from community reports and
  proposed chains.
- Publish nothing from private correspondence without its owner's consent.

## Convergent next strategy

1. The gate-zero inventory, matching EVFS/APPKERN/rootfs sources, image
   builders, BTLD L3 key and F15A auto-read method are all demonstrated or
   verified. Our builder reproduces the second-car hardware-tested SWFL
   (`2e575f98…`) byte-for-byte; the first developer's public builder produces
   the separate bench-tested `a44b39…` image.
2. For our car, read its own F15A and take a pre-flight NCD/CPS plus `/coding`
   backup before any flash. Review the supplied raw-UDS client, test on a spare
   unit with a verified stock-EVFS restore, and keep the daily car out of the
   first run.
3. After the flash, clear residual flash/CommunicationControl modes and confirm
   the display. Restore the original `debug_mode_manager`, write `/var` switch
   `04 86`, restore the same car's coding and verify the full menu. Then test
   stock-EVFS reflash, final CheckMemory, cold-power persistence and the F101
   `TYPE_46` placeholder via E-Sys/SVKManager.
4. If the EVFS bench path stalls, continue HFS+/CVE-2012-2319 from the exact
   recovered kernel and `hfsplus.ko`: prove benign enumeration, then assess
   the readdir exploitability constraint. Also continue KISU/recovery,
   DLT/speech and media parsing as independent secondary tracks. None should
   be made a prerequisite for the EVFS work.
