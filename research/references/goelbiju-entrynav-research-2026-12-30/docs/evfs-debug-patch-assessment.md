# Assessment: modified-EVFS direct flash and EntryNav1 SSH (reported)

**Date:** 2026-12-29  
**Source:** a private screenshot summarising an AI-assisted bench session,
supplied by the owner, followed by a second screenshot reporting the stable
phase. A developer report, flash/live logs and scripts followed on 2026-12-30.
The proprietary firmware image was not included. The L3 key was supplied
privately later and validated; it is not in the repository. The result has
**not** been reproduced by this project. A second developer later reported
success on a second car.

**2026-12-30 update:** the developer supplied a report, flash/live logs and
scripts, plus a 12-file manifest-verified evidence archive. That resolves the
E-Sys question: E-Sys was not a prerequisite for the successful unit. Sections
below that describe the E-Sys-first uncertainty are superseded by
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).
The L3 key has since been supplied privately and validated, and the exact EVFS
hash match has been verified. Our own bench validation remains.

**Second-car update:** a separate developer handoff reports the full flash,
finalization and coding restore succeeding on a second F31 316d. The handoff
shows the raw EVFS flash overwrites the car's `/coding` and SVK, and that a
dark display was caused by residual flash/CommunicationControl state and
cleared by cleanup. The second developer's corrected image builder, matched by
our public implementation, reproduces that car's hardware-tested SWFL. See
[evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md).
This page remains the original first-unit report assessment.

**Public implementation update:** the first developer's public repository,
[BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1), now packages the
manual procedure as a CLI with its own builder and a stock-restore subcommand.
That builder reproduces the separately bench-tested `a44b39…` image, which
differs from the second developer's `2e575f98…` image. Its complete CLI has
not been rerun end to end, and its restore command is not a full field-mode or
dead-unit recovery. See the
[public-tooling comparison](evfs-evidence-assessment-2026-12-30.md#public-implementations-and-patch-image-variants-2026-12-30).

## Verdict

This is the strongest claimed first-generation EntryNav1 shell result seen so
far. If accurate, it changes the leading route substantially:

- it modifies **EVFS SWFL `00002465`**, not F028/L5;
- it forces the existing **debug branch of `debug_mode_manager`** at boot;
- it writes a modified EVFS image through a **direct UDS flash sequence**;
- the unit boots despite a preserved stock SWE descriptor and a reported
  `CheckMemory` mismatch;
- `sshd` listens on the ENET interface, the known root credential works, and
  the result survives reboot;
- in the reported stable phase the original `debug_mode_manager` was restored,
  the two-byte debug value `04 86` (`0x0486`) was written to
  `/var/opt/firewall/switch`, and the stock binary alone entered debug mode
  after reboot.

The described behaviour is internally consistent with the public 130.x static
analysis and with the previously solved 130.x root password. The developer
later supplied logs and scripts (see the update below); it remains a
developer-reported result not yet independently reproduced for our car.

## Reported chain

1. Extract EVFS `00002465`, locate `debug_mode_manager-3.9.0`, and identify
   `check_debug_mode()`.
2. That function returns `0` for debug, `1` for field and `2` for
   missing/undefined. Debug mode is selected when the switch value satisfies
   the debug arithmetic (`value mod 617 == 541`).
3. Replace the function entry with an immediate return of `0`. In the automatic
   boot path that forces the debug branch, which calls the SSH-enable helper,
   installs the debug firewall profile and writes the persistent debug switch.
   The later ASIX module-load failure does not undo those earlier actions.
4. Rebuild the single LZO-compressed UBIFS data node containing the binary,
   update its UBIFS CRC and node length, map the LEB to its physical UBI PEB,
   and re-wrap the UBI as the original LZMA payload. The stock 8-byte size
   header and 396-byte SWE descriptor were preserved.
5. Write the modified EVFS through the captured EVFS UDS flash sequence. The
   transfer took about 1,238 seconds. `CheckMemory` returned a positive UDS
   response with an incorrect-check status, but the head unit booted anyway.
6. After reboot the reporter observed `SSH-2.0-OpenSSH_5.2`, DLT on 3490, and a
   successful root login. Reported platform output included
   `Linux 3.1.10-WR3.0.2ax_standard`, `armv7l`, `TEGRA_R19064A` and
   `uid=0(root)`. SSH returned after a further reboot.
7. In the reported stable phase, while root during the patched boot, the
   reporter wrote `/var/opt/firewall/switch` with the two raw bytes `04 86`,
   restored the original 29,052-byte `/bin/debug_mode_manager-3.9.0` (verified
   equal to the original, setuid-root mode preserved), and rebooted. Root SSH
   returned with the stock manager. The reporter described FIS as untouched
   and valid because only the `/var` debug switch remained changed.

Exact file offsets, instruction bytes and flash addresses are retained in the
ignored private notes rather than this public document pending independent
validation and clarity on sharing terms.

## Why the report is credible enough to prioritise

- The reported ARM patch bytes decode exactly to `mov r0,#0; bx lr`. The
  replaced prologue is also a valid ARM function prologue.
- The reported debug-switch arithmetic matches the independently recovered
  public rule `617*k + 541`, equivalent to `value mod 617 == 541`.
  `0x0486` is 1158 = 617·1 + 541, exactly the first valid debug value.
- Public 130.x disassembly already described the three field/hybrid/debug
  profiles, `check_and_set_sshd(true)` in the debug branch, and ASIX loading
  after the debug decision. The report's mechanism follows those facts.
- The reported kernel string, OpenSSH version, ARM architecture and root
  password match the EN1 130.x evidence base.
- FIS is reported by public analysis to be a detector, not a boot gate. This
  route does not use the normal KISU update verifier at all.

## What this changes

### A different gate from signing or L5

The report did not re-sign the modified SWFL with a BMW key: it preserved the
stock SWE descriptor. The barrier was therefore not SWE Creator or the L5/F028
key. The weakness would be that a modified image is accepted, or at least not
blocked from booting, through this direct programming path when the descriptor
and check value no longer match.

That is a firmware-flashing trust-boundary issue. It does not validate the
earlier claim that commercial tools re-sign modified SWFLs, and it does not
show that L5 was bypassed: F028 was never involved.

### The remaining prerequisite is programming access

A normal diagnostic session cannot erase or write the EVFS partition. The
report relied on a captured E-Sys flash recipe. It is not yet clear:

- how the programming session was entered and authorised;
- whether E-Sys performed SecurityAccess on the reporter's behalf;
- whether the custom client replayed captured credentials or used a key from
  the extracted system;
- whether the reporter's unit was stock, already relaxed, or a bench unit with
  unusual state;
- whether the write sequence can be reproduced on an ordinary owner's unit.

The developer's 2026-12-30 evidence answers this: **E-Sys was not required for
version alignment or authorisation.** The successful unit already had the
exact 130.026.001 inventory. E-Sys was used to capture the EVFS flash PDU
sequence and later to repair CAFD/SVK state. The second-car handoff showed that
the raw EVFS flash itself overwrites `/coding` and the SVK record. The second
car restored NCD/CPS and `/coding` from a pre-flash backup, but its F101 SVK
entry remained a placeholder; see the
[stock-restore method](evfs-stock-restore-2026-12-30.md). The patched EVFS
itself was written with a custom raw HSFZ/UDS
client using Programming session 02 and L3 SecurityAccess from the BTLD
`00001ABA` key extracted from PSdZData. Our car's relevant 130.026.001
inventory matches the successful unit; the L3 key was later supplied privately
and validated, and our exact EVFS hashes have been verified. Bench validation
remains. See
[evfs-evidence-assessment-2026-12-30.md](evfs-evidence-assessment-2026-12-30.md).

### SSH may no longer require the USB dongle

The report says the debug firewall opens TCP 22 on `eth0` through
`debug-input-hsfz` and also permits it on `usbDLink0`. Earlier public analysis
only described port 22 on `usbDLink0`. If the report is correct, a debug-patched
EN1 should expose SSH over the ordinary OBD/ENET connection without
`TRACE=01` and without a DUB-E100.

That is beneficial but must be checked against the exact `00002465`
`fw-*-mode-v4` profiles and measured on a bench. Do not assume the rule set is
identical on 130.026.001.

### Stable phase: stock debug manager plus a persistent switch

The second report says the modified manager was only needed for the first root
window. After writing `/var/opt/firewall/switch` = `0x0486` and restoring the
stock manager, a reboot brought SSH back with unmodified program code. The
reported uptime advanced from 64.59 s to 110.85 s on the same boot with no reboot
loop.

The 2026-12-30 report adds that `/var/opt/firewall/switch` is `0644 root:root`
on a separate `/dev/mmcblk0p1` ext4 mount, the restored manager's mode is
`-rwsr-x--- root udsdiag`, and SSH remained available after later E-Sys coding
and another reboot. FIS was reported clean; CheckMemory was not re-run after
the in-place file restore.

This is much cleaner than depending permanently on the EVFS patch: the
boot-critical executable is restored, while the stock binary reads the switch
to select debug mode. It also suggests a cleanup path—reflashing the stock EVFS
while retaining the separate persistent `/var` switch—but that was not reported
as tested.

Two integrity layers must not be conflated:

- **FIS** is the file-level integrity database. Restoring the original manager
  binary and mode makes that file match stock; if FIS does not cover `/var`,
  it may show no mismatch. The reporter says FIS is untouched/valid.
- **The EVFS SWE container check** is different. The EVFS was modified and then
  restored at the file level at runtime. UBIFS metadata/journal state and the
  SWE-container hash may still differ from stock. A reported `CheckMemory`
  mismatch may therefore persist even though FIS and the manager hash are
  clean. Reflashing stock EVFS would restore exact container provenance, but
  must be tested without destroying the `/var` debug switch.

## What was still unproven before the 2026-12-30 evidence

1. Exact HWEL, BTLD, CAFD and SWFL versions of the reported unit. It is not
   stated in the screenshot.
2. Whether its `debug_mode_manager-3.9.0` is byte-identical to the binary in our
   EVFS `00002465 130.026.001`.
3. The raw E-Sys/UDS transcript, including session entry, SecurityAccess,
   erase, RequestDownload, TransferData, CheckMemory and reset.
4. Why `CheckMemory` mismatch did not prevent boot: ignored status, bootloader
   verification not called, absent payload signature enforcement, or a relaxed
   test unit.
5. Whether the modified EVFS still passes any signature check during the write,
   or only at a client/tool layer that was bypassed.
6. Whether the debug manager runs automatically at boot on our branch, and
   which service/boot script invokes it.
7. FIS/DTC consequences and whether a dealer or KISU update can subsequently
   restore stock software.
8. A tested restore path for a failed or interrupted flash.
9. Whether `/var/opt/firewall/switch` survives a full power loss/Bus Ruhe, a
   battery disconnect and a dealer/KISU update. Normal reboots are not enough.
10. The exact `/var` mount, switch ownership/mode and whether `/var` is separate
    from EVFS or included in FIS.
11. Whether restoring the stock debug manager and optionally stock EVFS leaves
    a valid FIS but still a SWE `CheckMemory` mismatch, and whether that matters
    for boot or future updates.

## Initial evidence requested on 2026-12-29

- Sanitised raw output of the flash and the authenticated SSH session.
- Exact component versions and original/patched image hashes.
- A statement of how the unit was put into the programming session and how
  write authorisation was obtained.
- The exact E-Sys log or UDS recipe, with any credentials/keys removed.
- Confirmation that this was first attempted on a stock unit, not one already
  running a debug-enabled or otherwise unlocked image.
- Independent reproduction on a second unit or by a second researcher.
- Demonstration of the restore procedure on a spare.
- Raw post-reboot `cmp`, `stat`/mode, `id`, `uname`, SSH banner and FIS status
  from the stable phase, plus a cold power-cycle and switch-persistence test.
- The sanitized `root_window_actions.py` or equivalent action list.

## Patch design review

The reported target is appropriate: it reuses the existing debug path rather
than reimplementing SSH startup or firewall configuration. It should not be
changed to patch F028, TRACE or `sshd` itself.

Before using the reported offset, a matching binary must be extracted and
analysed. The virtual address and ELF file offset are different; the reported
mapping applies only to that build. Confirm the function's semantics and
callers. If `check_debug_mode()` has callers other than the automatic boot
dispatch, an entry-return override could change more than intended. Forcing
the debug branch at its single caller may be safer if that call graph is
confirmed, although the reporter's entry patch is simpler and evidently worked
on their build.

The image-rebuild steps are equally build-specific: the target compressed
node, LZO length, UBIFS node length/CRC, LEB-to-PEB mapping and LZMA wrapper
must all be recalculated from our exact EVFS image.

## Risk

This is a persistent firmware modification to the boot-critical system
filesystem. The reported procedure deliberately leaves a check mismatch, so
standard tooling may report an error and may not provide a normal recovery
workflow. Interrupted erase/write, wrong LEB mapping, invalid CRC, incorrect
LZMA length, or the wrong EVFS version can make the unit fail to boot.

Do not perform this on the daily car. Use a spare module with a full backup and
a verified restore method. On success, the unit will have persistent root SSH
enabled with a legacy SSH server and a debug firewall; keep it on an isolated
link, rotate or replace the known root credential for a long-lived bench unit,
and plan to disable debug mode after research. The stable switch-only phase
reduces the installed binary footprint; it does not remove the initial flash
risk or the security exposure of an always-on debug SSH service.

## EntryNav2 is not covered by this result

Do not apply this result to EntryNav2/EntryEvo. EN2 has different hardware,
Linux version, images, boot flow and SSH gate (`m4/DebugModeFlag` through
`earlystarter`/`shadow-odp` in public EN2 research). Its known SSH route uses a
Feature Installer code, and public EN2 notes report per-SWE hash verification
blocking patched rootfs images. The presence of an EN2 debugging mechanism is
not evidence that this EN1 function or direct-flash flaw exists there.

## Immediate next actions

1. **L3 key — resolved:** the owner supplied the derived BTLD `00001ABA` L3
   key privately. It passed the captured-response self-test and is stored only
   in ignored private storage. A fresh derivation via the public extractor
   would still need the two E-Sys `resource.jar` logo images, but that is no
   longer necessary.
2. **PSdZData and image verification complete:** EVFS `00002465 130.026.001`,
   the stock manager and the patch bytes have been verified. The second
   developer's builder and our public implementation reproduce the second
   car's hardware-tested SWFL (`2e575f98…`) exactly; the earlier `7cb624db…`
   candidate is superseded. The first developer's public builder reproduces
   its separately bench-tested `a44b39…` image. See
   [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).
3. **Our own bench:** first take the car's NCD/CPS and `/coding` backup, read its
   own F15A, and use a reviewed client with voltage gating and post-flash
   cleanup. After the flash, restore the same car's coding and confirm the full
   menu, stock-code SSH and uptime stability.
4. **Remaining checks:** test a full cold power cycle, re-check CheckMemory
   after the manager/coding restore, test a stock-EVFS reflash while retaining
   `/var`, and resolve the F101 `SWFL_00002465` `TYPE_46` placeholder. Do not
   test these on the daily car.
