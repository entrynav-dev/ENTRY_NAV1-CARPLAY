# EntryNav Research
 
Owner-authorised, evidence-led research into the first-generation BMW
`HU_ENTRYNAV` infotainment unit ("EntryNav1") in a 2015 BMW 318d. The goal is to
find a reliable, reversible route to a root shell on the unit, starting with a
spare bench unit rather than the daily car.

> **Current status (2026-12-30):** the leading EVFS method has been reported
> successful by two developers on two units: a bench unit and a second F31 test
> car. The second run exposed two critical side effects: the flash overwrites
> vehicle-specific `/coding` and SVK, and it leaves diagnostic state that can
> keep the display dark until cleaned up. This project has verified the
> corrected image build offline but has not flashed its own car and does not
> yet have a tested brick-recovery path. This project has performed no vehicle
> writes.

## Attack vectors at a glance

An "attack vector" here is simply a possible way in. These are research routes,
not ready-to-run exploits. The table is ordered by current priority.

| Route | Plain-English idea | Where it stands | Next step |
|---|---|---|---|
| **EVFS debug-manager patch** | Temporarily patch a small debug program in the early firmware filesystem so the unit starts SSH. Once root is available, write a two-byte `/var` switch, restore the stock program and reboot; debug mode then persists under stock code. | **Primary.** Reported successful on two developer units. The flash overwrites `/coding` and the SVK record, so the car's own NCD/CPS and `/coding` backups are mandatory; the F101 SVK entry remains open. The two developers have different bench-tested 130.026.001 images (`a44b39…` and `2e575f98…`); our builder reproduces the second. Our own car is untested. | Back up the car's coding, clear residual flash modes, restore coding, and prove the full flow on a spare. |
| **HFS+ USB image (CVE-2012-2319)** | Insert a crafted HFS+ filesystem that triggers an old Linux kernel memory bug. | **Strongest known-CVE lead; confirmed offline and parked.** The exact `hfsplus.ko` lacks the bounds checks and the kernel has no stack protector or KASLR. Stock `ceconn` auto-loads HFS+ and mounts it read-only. There is no exploit, and malformed testing needs a kernel trace that this unit cannot currently provide. | Use a UART-equipped spare bench or an emulated ARM32 test kernel; TRACE=1 and OBD diagnostics are not kernel-console substitutes. |
| **KISU update/recovery** | Trick the update or recovery installer into copying or running an attacker-placed file as root. | **Strongest userspace candidate, not yet proven.** The exact root-owned agent extracts SWPC entries into `/tmp/kisu/control_command_chk/` with libarchive 0xE7 and prefix-plus-raw-path construction, omitting secure traversal and symlink flags. Signature verification is separate; the name filter and trigger are unresolved. | Validate the entry filter and pre-verification order in an isolated bench replica before any package touches a vehicle. |
| **DLT and other network services** | Set `TRACE=01` in the head-unit coding to enable diagnostic Ethernet, then inspect old logging and control services. | **Fallback reconnaissance.** We have not measured which services bind. `TRACE=01` does not start SSH, and no remote exploit is proven. | If EVFS stalls, measure what binds and fingerprint DLT on TCP 3490. |
| **Media and image parsing** | Malformed MP3, MP4 or cover art is parsed by old TagLib, GStreamer or image libraries. | **Unverified.** The public EntryNav2 cover-art result has not been shown to apply to EntryNav1. | Identify exact libraries, trigger paths and process privileges; fuzz only in a lab. |
| **Hardware UART / boot ROM / storage access** | Open the module and use debug pins, UART, boot-ROM features or NAND/eMMC access. | **Physical fallback.** The exact 130.026.001 kernel selects `CONFIG_ARCH_TEGRA_2x_SOC=y` (Tegra 2 family). The second developer's public 110.x teardown reports a Tegra 3/T30 unit, found no async UART on its baseboard and places RCM USB0 on the hidden card-edge. Hardware differs by branch; no public 130.x card-edge pinout is known. | Work on a spare module; confirm the branch's SoC and RCM access before using T30-specific physical results. |
| **F028 / L5 debug activation** | Use BMW's official debug-enable workflow. | **Closed for offline owner tools.** It needs online backend authority and an L5 key that is not in the available offline data. | None unless genuine online access is available. |

**Operational warning:** the raw EVFS flash replaces the vehicle-specific
`/coding` files and resets the SVK. A backup of the exact car's NCD/CPS and
`/coding` must be taken before flashing and restored afterwards, or features
such as navigation and telephone disappear. The flash also leaves residual
diagnostic state that must be cleaned up or the display can stay dark. A
stock-EVFS restore method and offline kit checker are now documented, but the
stock reflash is not yet bench-validated and does not fully repair the SVK
entry; see the [EVFS stock-restore method](docs/evfs-stock-restore-2026-12-30.md).

**These are not entry routes by themselves:**

- The **root password** only helps after a shell or login prompt is reachable.
- **Coding a debug flag in CAFD** does not work; `TRACE=01` enables diagnostic
  mode, not SSH.
- **Re-signing a SWFL** (a modified firmware container) remains an unverified
  claim. No EntryNav1 method is known; the EVFS result works by preserving the
  stock SWE descriptor instead.
- **EntryNav2 or EntryEvo** tools and exploits do not automatically apply to
  this older EntryNav1 unit.

## Research developments

| Date | Development | Why it matters |
|---|---|---|
| 2026-12-29 | **Owner unit baseline recorded.** Read-only ENET identified the head unit and its `130.026.001` software. Eighteen SWFL versions match the developer's unit; one navigation metadata version differs. | We know which exact firmware and hashes to study. See the [owner baseline](docs/owner-unit-baseline.md). |
| 2026-12-29 | **Public leads sorted.** F028 requires online authority; `TRACE=01` only selects hybrid/DLT mode; there is no CAFD debug switch. | Rules out dead ends and avoids repeating already-answered questions. |
| 2026-12-29 | **First EVFS report received.** Screenshots described a modified EVFS producing root SSH. | First concrete EntryNav1 shell claim, but unverified at that point. |
| 2026-12-30 | **Developer evidence checked.** Report, flash/live logs and scripts arrived; all 12 manifest hashes matched. E-Sys was not a prerequisite. The image was written with raw UDS, and SSH survived after the stock manager was restored. | Establishes the leading method on one developer bench unit. |
| 2026-12-30 | **PSdZData and stock-binaries verified.** The exact stock EVFS and debug-manager hashes matched, and the reported patch produced the expected patched manager. | The software inputs are confirmed. Our earlier offline rebuild was later found incomplete and was superseded. |
| 2026-12-30 | **Second-car handoff received.** A second developer reports a successful EVFS flash, finalize and coding restore on an F31 316d. The dark display was residual flash/CommunicationControl state, cleared by cleanup. The flash overwrote `/coding` and the SVK record; NCD/CPS and `/coding` were restored from the car's own backup, leaving the `TYPE_46` F101 entry open. | Raises the evidence to two developer units and makes vehicle-specific coding backup/restore mandatory. See the [second-car assessment](docs/evfs-second-car-handoff-2026-12-30.md). |
| 2026-12-30 | **Second-car EVFS builder reproduced.** The second developer's corrected builder reproduces the second-car hardware-tested SWFL (`2e575f98…`), including the UBIFS index-branch update and no-end-marker LZMA1 stream. | Our earlier `7cb624db…` candidate is superseded and must not be used. Our own car and brick recovery are still untested. |
| 2026-12-30 | **Public first-developer code reviewed.** [BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1) now publishes an MIT CLI (initial release `70788f5`) with build, preflight, unlock, root-window and stock-restore commands. Its builder reproduces the bench-tested `a44b39…` image; the second developer's builder produces the different `2e575f98…` image. The public CLI's complete flow has not been rerun end to end, and the second developer's EVFS tooling repository is private. | There are two hardware-tested 130.026.001 tool/image variants; use each tool with its matching image. See the [EVFS evidence assessment](docs/evfs-evidence-assessment-2026-12-30.md). |
| 2026-12-30 | **L3 programming key validated.** The owner supplied it privately; it passed the developer client's captured-response self-test and an independent calculation. | Removes the cryptographic blocker. The key is not published, and this is not the L5 debug key. |
| 2026-12-30 | **Public repositories rechecked.** Xander's repository and issue #1 were unchanged. Newer cited work covers emulation, HMI package mapping and CarPlay research. | No new EntryNav1 shell/root vector appeared; the current priorities still hold. |
| 2026-12-30 | **HFS+ path assessed and parked.** The exact kernel and `hfsplus.ko` confirm CVE-2012-2319 with no stack protector or KASLR, but the read-only mount limits the reachable copy and no kernel console or persistent crash trace is available. | Static analysis is complete, but an exploit or harmless trigger cannot be validated on this unit. See the [HFS+ feasibility assessment](docs/hfsplus-usb-feasibility-2026-12-30.md). |
| 2026-12-30 | **KISU extraction path identified.** The exact root-owned agent extracts SWPC entries into `/tmp/kisu/control_command_chk/` using libarchive 2.8.4 with unsafe path and symlink handling. Signature verification sits outside that scan chain, but the entry filter, ordering and trigger are unproven. | A credible userspace root-write candidate that needs no kernel exploit or UART. See the [KISU feasibility assessment](docs/kisu-update-feasibility-2026-12-30.md). |
| 2026-12-30 | **EVFS stock-restore method and checker added.** The stock image, NCD/CPS, six `/coding` files and F15A can be preserved and checked offline. Returning to field mode also requires restoring the original `/var` switch after coding repair. The stock reflash is unexecuted and the F101 SVK entry remains open. | Separates restorable coding from the unresolved SVK record and records the restore order for a bench test. See the [EVFS stock-restore method](docs/evfs-stock-restore-2026-12-30.md). |

**Bottom line:** the EVFS route now has successful reports from two developer
units, not just one bench proof. For our car, the next safe step is still
careful: back up its coding, validate the full flash → cleanup → coding restore
→ stock restore sequence on a spare, and resolve the residual F101
`TYPE_46` entry. Brick recovery, cold-power persistence and the post-restore
CheckMemory value remain unproven. Capture the original `/var` switch before
finalizing so the return to field mode is exact.

## Key terms

| Term | Plain-English meaning |
|---|---|
| **EntryNav1 / EN1** | First-generation BMW `HU_ENTRYNAV` head unit. |
| **Root shell / SSH** | A full administrative command prompt; SSH is the remote login service used to reach it over a network. |
| **EVFS** | An early filesystem partition on the unit that contains boot-time firmware and the debug manager. |
| **SWFL / SWE** | BMW's firmware container format and its signed metadata/descriptor. |
| **HSFZ / UDS** | Diagnostic protocol used over Ethernet to read or flash control units. |
| **L3 key** | Private programming-authentication key used to enter the flashing session. It is not the L5 debug key. |
| **F15A** | A 13-byte, per-car programming fingerprint. Read it from that car's F101; do not reuse another unit's value. |
| **F028 / L5** | BMW's official debug activation path and the higher-level key needed for it. |
| **CheckMemory** | A flash-time consistency check. The mismatched result did not stop the tested units booting; the value after the later coding restore was not recorded. |
| **CAFD** | BMW coding data. Values here control vehicle/head-unit features. |
| **NCD / CPS** | Vehicle-specific coding data and its signed container. Back these up before flashing; generic factory coding is not a substitute. |
| **SVK** | The software/hardware inventory list. The raw EVFS flash resets it; one SWFL entry can remain as a `TYPE_46` placeholder after coding restore. |
| **TRACE=01** | A CAFD value that enables diagnostic/logging mode. It does not enable SSH. |
| **KISU** | BMW's software update and recovery framework. |
| **DLT** | A diagnostic logging protocol and daemon. |
| **Bench unit / restore path** | A spare unit plus a proven way to return it to stock if a flash fails. |

## Start here: reading path

### Understand the target

- [Identifying your unit](docs/identifying-your-unit.md) — read the installed
  HWEL, BTLD, CAFD and SWFL inventory with a read-only ENET connection, and
  understand which tools are optional.
- [Attack-vector assessment](docs/attack-vectors.md) — the full reasoning,
  evidence and open questions behind the table above.
- [Owner unit baseline](docs/owner-unit-baseline.md) — the confirmed inventory
  for our car and what the `130.026.001` branch means.

### The active EVFS route

- [EVFS exploit-chain overview](docs/evfs-exploit-chain.md) — a six-stage
  visual and plain-language explanation of the temporary patch and the lasting
  `/var` switch.
- [Second-car handoff assessment](docs/evfs-second-car-handoff-2026-12-30.md)
  — the new successful car report, coding backup/restore, display cleanup and
  corrected image builder.
- [EVFS debug-patch report assessment](docs/evfs-debug-patch-assessment.md) —
  the original modified-EVFS direct-flash claim, with its evidence gaps and
  safety prerequisites.
- [Developer evidence assessment](docs/evfs-evidence-assessment-2026-12-30.md)
  — what the original report, logs and scripts confirmed and what remained
  uncertain at that stage.
- [PSdZData verification and offline rebuild](docs/psdzdata-verification-2026-12-30.md)
  — the stock EVFS/manager hashes, second-car rebuild verification, L3-key validation and
  remaining bench requirements.
- [EVFS reproduction information request](docs/evfs-reproduction-information-request.md)
  — the retained original checklist, now mostly answered. Remaining questions
  concern our own car, brick recovery and the F101 placeholder.

### Other routes, plans and records

- [First developer's public EntryNav1 repository](https://github.com/BimmerSLO/entrynav1)
  — MIT-licensed builder, UDS client and end-to-end CLI, including a stock
  restore command. Its full CLI path has not been rerun end to end.
- [Second developer's public hardware teardown](https://github.com/lerngaertenforchheim/bmw-entrynav1--entrynav-reverse-engineering)
  — baseboard, UART and RCM investigation of a 110.x/T30 unit. The second
  car's EVFS tooling repository is private; comparison here uses the supplied
  handoff package.
- [EVFS stock-restore method](docs/evfs-stock-restore-2026-12-30.md) — the
  stock image, coding/NCD/CPS restore order, `/var` switch cleanup and the
  unresolved F101 SVK entry.
- [KISU feasibility assessment](docs/kisu-update-feasibility-2026-12-30.md) —
  exact-binary extraction findings, signature-ordering questions and the
  isolated tests needed before any package work.
- [KISU bench test plan](docs/kisu-bench-test-plan-2026-12-30.md) — the staged
  static, container and spare-unit tests, existing package baselines and stop
  conditions.
- [HFS+ USB feasibility assessment](docs/hfsplus-usb-feasibility-2026-12-30.md)
  — the exact kernel and module findings, why read-only mounting limits the
  path and why the track is parked.
- [Shell-access assessment](docs/shell-access-assessment.md) — evidence table,
  route scorecard, DLT caveat and the direct-interface test runbook.
- [Experiment register](docs/experiment-register.md) — itemized tests, evidence
  grades, success signals and stop conditions.
- [MINI-EntryNav1-CarPlay assessment](docs/external-carplay-lab-assessment.md)
  — what the public CarPlay lab did and did not demonstrate.
- [130.026.001 artifact request](docs/artifact-request-130.026.001.md) —
  historical request, largely fulfilled by the verified local PSdZData set.
- [Research log](docs/research-log.md) — dated work record and open questions.

## Repository layout

```text
docs/
  identifying-your-unit.md
  owner-unit-baseline.md
  shell-access-assessment.md
  attack-vectors.md
  experiment-register.md
  evfs-debug-patch-assessment.md
  evfs-evidence-assessment-2026-12-30.md
  evfs-second-car-handoff-2026-12-30.md
  evfs-exploit-chain.md       # plus .png and .svg artwork
  evfs-reproduction-information-request.md
  evfs-stock-restore-2026-12-30.md
  psdzdata-verification-2026-12-30.md
  hfsplus-usb-feasibility-2026-12-30.md
  kisu-update-feasibility-2026-12-30.md
  kisu-bench-test-plan-2026-12-30.md
  external-carplay-lab-assessment.md
  artifact-request-130.026.001.md
  research-log.md
tools/
  evfs_patch_builder.py
  evfs_restore_kit.py
  hu_direct_probe.py
  lzma1_noeos.c
  render_evfs_chain.py
tests/
  test_evfs_patch_builder.py
  test_evfs_restore_kit.py
  test_hu_direct_probe.py
third_party/
  entrynav1-recon/
reports/
  private/            # live output; Git-ignored except for .gitkeep
```

## Tools

None of the scripts here flashes a unit or writes coding. The EVFS builder only
creates an offline image file.

The [EVFS exploit-chain diagram](docs/evfs-exploit-chain.png) is regenerated
with `python3 tools/render_evfs_chain.py` (requires matplotlib).

The read-only inventory helper is the vendored, MIT-licensed
[entrynav1-recon](third_party/entrynav1-recon/README.md) script:

```sh
python3 third_party/entrynav1-recon/en2_recon.py \
  --out reports/private/en2_recon.json
```

It reads UDS DID `0xF101` through the FEM gateway and decodes the installed
SVK. It is read-only and does not code, flash or attempt SecurityAccess. Its
output contains VIN and serial numbers; keep it private.

The direct-HU probe has no third-party dependencies:

```sh
python3 tools/hu_direct_probe.py --help
python3 -m unittest tests/test_hu_direct_probe.py -v
```

It is intended for the fallback `TRACE=01` test over `192.0.2.2` with a
DUB-E100 or AX88772B adapter in the armrest USB port. It only performs TCP
connects, optional passive banner reads, one well-formed DLT version query and
passive DLT capture. See the assessment's runbook before using it.

The offline EVFS builder requires the exact stock EVFS SWFL, `python-lzo` and a
locally built `lzma1_noeos` helper (source in `tools/lzma1_noeos.c`). It does
not read an L3 key, contact a vehicle or perform a flash:

```sh
cc -O2 -o tools/lzma1_noeos tools/lzma1_noeos.c -llzma
python3 tools/evfs_patch_builder.py \
  --stock-swfl /path/to/swfl_00002465.bin.130_026_001 \
  --output /path/to/swfl_00002465.patched.bin
```

On macOS with Homebrew liblzma, add `-I/opt/homebrew/include -L/opt/homebrew/lib`
to the compile command. The builder needs `python-lzo` in the active Python.

With that toolchain it reproduces the second-car hardware-tested image
byte-for-byte: SHA-256
`2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`. Still
verify the printed hash, and do not flash the daily car.

The read-only restore-kit checker validates the exact stock EVFS and a private
pre-flash coding backup, including its manifest, NCD/CPS lengths, reconstructed
`/coding` files, F101 snapshot and F15A presence. It reads no keys and performs
no flash or coding write:

```sh
python3 tools/evfs_restore_kit.py \
  --stock-swfl /path/to/swfl_00002465.bin.130_026_001 \
  --coding-backup /path/to/private/backup-directory
```

The flash and coding-write steps remain separate, private, bench-only actions.
The [restore method](docs/evfs-stock-restore-2026-12-30.md) explains the safe
order and the still-open SVK repair.

## Credits

| Contribution | Credit |
|---|---|
| EVFS direct-flash research, `debug_mode_manager` patch, raw-UDS client and EVFS builder for EntryNav1 `130.026.001` | [BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1) (MIT) |

## Data handling

Do not commit VINs, serial numbers, raw vehicle captures, credentials,
coding/FA/SVT backups, PSdZData, downloaded BMW update archives or extracted
proprietary firmware. Those belong in the ignored `reports/private/` or in a
separate offline analysis workspace. Public write-ups should contain only
sanitised observations, component identifiers and hashes.

SecurityAccess private keys—including `l3_00001ABA.py` and any `l3keys/`
directory—must stay in ignored private storage or outside this repository.
`.gitignore` excludes `l3_*.py` and `/l3keys/` as a backstop, but never rely on
that alone: check the diff before every commit.

The second-car handoff archive also contains private keys, a root credential,
vehicle identifiers and vehicle-specific coding. Its extracted copy is only
under ignored `reports/private/`; do not publish the archive or raw contents.

The project is unaffiliated with BMW, Magneti Marelli, NVIDIA or the authors of
the third-party research linked from the assessment.
