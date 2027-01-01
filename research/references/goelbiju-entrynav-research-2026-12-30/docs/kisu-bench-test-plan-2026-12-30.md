# KISU bench test plan (130.026.001)

**Date:** 2026-12-30  
**Status:** plan only. No marker archive has been built and no package, agent or
vehicle test has been run. This document turns the
[KISU feasibility assessment](kisu-update-feasibility-2026-12-30.md) into a
sequence of controlled tests.

## What must be resolved first

Two questions decide whether the extraction finding can become a root
primitive:

1. Does an archive entry with `..`, an absolute path or symlink redirection
   survive the SWPC entry-name filter?
2. Does `ControlCommandCheck` extract package entries before the SWIP
   signature is accepted, or does an earlier state check prevent that?

The update-menu trigger is a separate question. Finding it does not help if
the filter blocks every hostile entry or signature verification runs first.

## Existing packages and the branch caveat

The local analysis workspace already holds official `UPD07032`, `UPD07041`,
`UPD07044` and `UPD07052` packages. They are proprietary BMW files and are not
part of the public repository or archive. Each is a GNU tar file containing a
signed SWIP XML file and SWUP payloads.

None of those four SWIP manifests contains a `ctrlcommand` element. They are
useful format baselines, but they do not prove that the control-command branch
runs. The branch's exact gate must be established in Stage 0. If the check
only runs when `ctrlcommand` is present, a test copy must advertise a harmless
control command; that copy will fail the SWIP signature, which is expected
for this pre-verification hypothesis.

## Test sequence

| Stage | Question | Materials | Advance only if |
|---|---|---|---|
| 0. Static filter and branch trace | How is `m_tar_file_filter_list` populated? Which raw entry names pass? Is extraction gated on `ctrlcommand`, file type, or another check? Which event state invokes the scan? | Exact `kisuswagnt`, KISU config/schema and the official packages. No vehicle. | A path-bearing or symlink entry can plausibly satisfy the filter and the extraction branch is reachable. |
| 1. Isolated extraction test | Does libarchive 2.8.4 with options `0xE7` and prefix-plus-raw-name handling write outside `/tmp/kisu/control_command_chk` for a filter-admitted entry? | Disposable ARMv7 Linux environment, exact libarchive and a small harness around the extraction logic. | A harmless marker appears outside the extraction prefix without overwriting an existing file. |
| 2. Real-agent order | Does the exact agent create the temporary extraction directory and write the marker before the signature completion handler? Does the update menu or another state gate the scan? | Instrumented emulator or rooted spare with DLT/process tracing. | The extraction is observed before signature acceptance and the trigger is identified. |
| 3. Bench persistence | Can a marker outside `/tmp` be reached by a subsequent root process, and later by a chosen persistence target? | Only a spare unit with a full storage backup, the car's own coding backup and a tested restore. | The marker survives the relevant reboot and the persistence mechanism is understood. |

## Stage details and safety rules

### Stage 0 — static work

- Trace the callers of `ExtractSweNamesFromSWPC` and the code that populates the
  name vector. Record whether names come from the SWIP manifest, tar entries or
  a fixed pattern.
- Check whether directory entries, leading slashes, `..` components and
  symlink/hardlink records survive that selection.
- Establish whether a missing `ctrlcommand` skips the extraction or still
  causes it. Resolve the update-menu and USB-state conditions from the event
  dispatcher.
- No archive is written and no service is run during this stage.

### Stage 1 — isolated extraction

- Docker Desktop is installed on the current analysis machine but was not
  running at the last check; host QEMU user-mode was not installed. A
  `linux/arm/v7` container or a locally installed ARM emulator is sufficient
  for this stage. It does not need the infotainment UI, D-Bus or vehicle
  network.
- Use the exact `libarchive.so.2.8.4` and reproduce the `0xE7` disk-write
  options and prefixed entry-pathname assignment. Validate a normal official
  package first, then a copy with one harmless `../` marker entry, then a
  separate symlink-and-file marker pair.
- Run only in a disposable root. The marker must be a new file under a
  dedicated lab directory, never `/var/opt/firewall/switch`, `/coding`,
  `/bin/debug_mode_manager-3.9.0` or any existing unit path.
- Record the flags, destination path, whether each entry passes the filter and
  whether libarchive returns an error. A negative result kills this particular
  extraction route.

### Stage 2 — ordering and trigger

- Start with an unmodified official package. Watch for the update-menu
  validation message and whether `/tmp/kisu/control_command_chk` is created.
- Relevant DLT strings include:
  - `Update Software Menu option selected, Starting SWPC validation`
  - `Check for control command`
  - `ENTER ExtractSweNamesFromSWPC`
  - `m_tar_file_filter_list size after push_back in the main loop =`
  - `SWIP Signature verification Complete`
- The extraction routine has no dedicated "marker written" log. Use process
  tracing, a filesystem watch or deliberately inspected lab directories to
  tie the write to the agent's state.
- Then use the marker package from Stage 1 only on the same isolated system.
  A signature error after a write supports the ordering hypothesis; a
  signature error that prevents any extraction rejects it.
- A modified package is not safe merely because its signature is expected to
  fail: the suspected flaw is that the write happens first. Never place such a
  file on the daily car.

### Stage 3 — persistence

This is separate from proving the primitive. Do not start it until Stages 0–2
pass. It requires a spare unit with a proven full restore, and the test should
use an unused marker first. Do not use the known `/var` debug switch as the
first target.

## Stop conditions

- The filter rejects every path-bearing and symlink entry, or normalises names
  before comparison: stop this route.
- Extraction never occurs without a valid SWIP signature: stop and reclassify
  the path as a signed-update parser question.
- The exact agent cannot be made to scan the test package under observation:
  record the limitation and return to the trigger trace.
- A test would require modifying KISU state, coding or EVFS on the daily car:
  stop. Use the spare or stay offline.

## What a completed test should record

- Exact binary, library, config and package hashes.
- Filter input and output for each entry type.
- The marker path and whether it was written.
- Signature state before and after extraction, from logs/tracing.
- UI/USB state required to reach the scan.
- Negative results. A rejected package that never reaches extraction is as
  important as a successful marker.

Link this record to the [experiment register](experiment-register.md) Track K.
Keep any official packages, modified copies, traces containing VINs and
private logs outside Git.
