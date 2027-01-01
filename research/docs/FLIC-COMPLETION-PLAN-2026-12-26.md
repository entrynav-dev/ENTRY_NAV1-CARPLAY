# FLIC Completion Plan - HUTR=0 Installer (2026-12-26)

## Goal

Make the F31 CarPlay installer complete without BMW coding or dealer access.

The target is a HUTR=0 EntryNav 1 with no DLT 3490 and no SSH before the exploit:

1. The installer prepares a FLIC USB file with the installer's own SSH public key.
2. The owner plays that file once in the car's media browser.
3. The FLIC chain runs as the media user, reaches root, installs the installer key, starts `sshd`, and prepares the USB Ethernet path.
4. The owner swaps the USB stick for the DUB-E100/AX88772B adapter.
5. The installer connects by SSH key and runs preflight, backup, upload, service setup, test and rollback as it already does.

The software path must be as complete and verified as the qemu/test environment allows. Real hardware validation remains a separate gate and must not be reported as done until it actually ran on the head unit.

## Phase status (2026-12-26, installer 0.7.0)

Software status: implemented. Installer 0.7.0 adds an experimental
`HUTR=0 / FLIC fallback`: the installer prepares one `p.mp4` with its own SSH
public key, the owner plays it in the car's media browser, the root stage
installs the key and starts `sshd`, and the normal SSH install, backup, test
and rollback flow runs after the adapter swap.

Hardware status: not verified. No real EntryNav 1 has run the FLIC chain and
there is no CarPlay display, audio, touch or HMI result. The HUTR byte in the
owner's car is still unread; this is the route for a unit that boots with
HUTR=0 symptoms, not a measured HUTR=0 result.

| W | Outcome |
|---|---|
| W1 FLIC core | `w1-cmd` single-file chain implemented (W10). QEMU-verified end-to-end on the `gst-launch`/`decodebin2` bench: arm `g_uri_unescape_string@got`, `std::string::c_str` fixed-pointer gadget `0xb4d84`, command at `0x197020` ending in the `;#` guard, dynamic resolver calls `__libc_system` on the second `playTrack`; installer bootstrap as uid=0, installer key installed once, mocked root stage DONE. Statically verified against the real `vmostAuxInUSB`; the actual `vmostAuxInUSB` runtime and hardware are NOT verified. `w1-url` stays an explicit research fallback; `known-layout` stays an explicit bench fallback. |
| W2 argument site | PLT/GOT call-site ranking (`g_uri_unescape_string`, `g_file_test`, `g_utf8_validate`, `g_free`), raw URL/path analysis and trigger options; the recommendation became the default W1 path. |
| W3 player trigger | Single `p.mp4` at FAT32 root, only media file; MEDIA -> USB source -> Directory/Folder or Music (not Videos) -> entry shown as `p`; keep stick inserted and unit powered >= 60 s; EOS auto-advance or replay; minimum size > 4096 bytes. Listing/playback on hardware is still open. |
| W4 root stage | Builder embeds the installer public key; `root_stage.sh` installs it in `/home/root/.ssh/authorized_keys`, starts `sshd`, loads `asix`/`edimax_asix` (including the disabled `no-*.ko` rename/`insmod` fallback), adds port-22 firewall rules and configures `usbDLink0` as `192.0.2.2/24` via a bounded hotplug helper. Tested with mocked root commands under qemu (UID 0; UID 65534 PSM branch with mocked `dbus-send`; BusyBox ash; hotplug READY/TIMEOUT). Real module/udev/psmd/sshd behaviour is untested. |
| W5 installer backend | `installer/flic.py` builder adapter and `flic_prepare` action/state; prepared FLIC file with neither SSH 22 nor DLT 3490 open sends no OBD2 reset and starts no stock attempt, fails fast with the steps; SSH 22 with the installer key resumes the normal key flow. Tests in `installer/tests/test_flic_backend.py`. |
| W6 installer UI | `HUTR=0 / FLIC fallback` panel with prepare button, path, size, SHA-256, five owner steps and experimental/untested-on-hardware warning; no OBD2-reset wording in FLIC mode. |
| W7 packaging | Complete in source: the 0.7.0 ZIP bundles the FLIC runtime assets (builder scripts, `vmostAuxInUSB` target ELF, public recovery fallback key only, bundle-root plus `_vendor` copies of `pyelftools`/`typing_extensions`), resolves the real builder by default without environment variables and includes `flic.py`; a clean-venv builder and `flic.prepare` check passed. Final AirDrop copy and release are done by the lead. |
| W8 documentation | README, English CarPlay guide, English quick start, installer README, this plan and `docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md` are updated. An independent task-8 verification audit runs before push and writes `reports/FLIC-VERIFICATION-2026-12-26.md`. |
| W9 path injection | Directory-name command design for the explicit `w1-url` fallback; CEConn mount naming (`/media/<ID_FS_UUID>` or `/media/mass-storage<N>`), mount-independent two-directory tree plus `x.sh` validated locally through the shell, stock bootstrap and a mocked root stage. Not the default installer flow. Report: `research/flic-pathinject-2026-12-26/REPORT.md`. |

### Verified without hardware

- qemu `gst-launch`/`decodebin2` bench with the stock binaries: `w1-cmd` is qemu-verified end-to-end (FLIC decode, resolver chain and command execution, installer bootstrap as uid=0, installer key installed once, mocked root stage DONE; `evidence/W10-test-run-2026-12-26.txt`). Payload writes are statically verified against the real `vmostAuxInUSB` by `tests/verify_vmost_payload.py`; the actual `vmostAuxInUSB` runtime and hardware are NOT verified.
- Builder (W10): final `w1-cmd` payload 21,932 bytes with the test key, 120-character command ending in the `;#` guard, `boot_off=7132`; installer key substitution, one-line errors for bad keys, filenames and bases. The `w1-url` payload leaves `c_str@got` untouched (static check).
- Root stage with mocked root commands under qemu: key installed once, `sshd` start, firewall rules, interface config, hotplug helper incl. timeout, module rename/`insmod` fallback, BusyBox ash run.
- Installer unit tests, including `test_flic_backend.py`, pass; UI checks are reported by the UI workstream.

### Hardware-only (not verified)

- USB stick listing/indexing of `p.mp4` in Directory/Music (and absence from Videos) and playback to EOS.
- The actual `vmostAuxInUSB` runtime and hardware are NOT verified: real `vmostAuxInUSB` must reach the second `playTrack` without hitting an unresolved PLT slot or a global `c_str` side effect. The payload relies only on fixed addresses of the non-PIE `vmostAuxInUSB`, but the real runtime is unmeasured.
- Real `/opt` remount, `modprobe`/`insmod`, possible `no-asix.ko`/`no-edimax_asix.ko` names, real udev rename to `usbDLink0`, hotplug timing and field-firewall interaction.
- Real OpenSSH 5.2p1 `sshd` start and key/PAM login, the real `psmd` D-Bus `CreateNewUser` path from UID 65534, and which media service opens the USB file (`vmostMMP` as root or `vmostAuxInUSB` as media).
- Adapter swap recognition, `192.0.2.2` reachability, the installer install/backup/test/rollback run on the head unit, and CarPlay display/audio/touch plus HMI (the HMI plugin is not in the payload).
- Exact HUTR byte in the owner's car.

### Owner flow for 0.7.0

1. In the installer, click `Prepare FLIC USB file` in the `HUTR=0 / FLIC fallback` panel.
2. Copy `p.mp4` to the root of a FAT32 USB stick; keep it the only media file on the stick.
3. In the car: MEDIA -> USB source -> Directory/Folder or Music (not Videos) -> select `p` (the `.mp4` suffix is hidden in the display).
4. Keep the stick inserted and the unit powered for at least 60 seconds; the track may restart when the file ends, so let it run, or play `p` a second time if playback stops.
5. Remove the stick, connect a DUB-E100/AX88772B adapter plus Ethernet, connect the laptop and click `Install CarPlay`.

No BMW coding, no OBD2 reset and no DLT are used by this route. The installer
still cannot change HUTR.

### Research options not in the default flow

- `w1-url` (path injection via directory names under the CEConn mount `/media/<ID_FS_UUID>` or `/media/mass-storage<N>` plus a separate `x.sh`): explicit research fallback only; W9 validated the directory tree locally through the shell, stock bootstrap and a mocked root stage (`research/flic-pathinject-2026-12-26/REPORT.md`).
- Pre-warm (prior Next/Prev query or a benign track first) to resolve PLT slots before arming: documented risk reduction, not automated.
- `known-layout` RCE (`flic_poc.py --variant rce`): explicit bench fallback only with calibrated frame/plugin/libc bases; never presented as a HUTR=0 success.

## Current facts at phase start (2026-12-26 morning)

- The supported normal path needs HUTR=1 and DLT 3490. The owner's car appears to be HUTR=0, and the supported adapter was not recognized after multiple ignition cycles.
- The installer cannot set HUTR and cannot use the OBD2 reset to enable hybrid mode.
- FLIC assets in `exploit/flic_stock/` already provide:
  - an ASLR-independent absolute-write primitive into the main binary's fixed addresses;
  - a working main-GOT/PLT control-flow hijack proof under qemu;
  - an experimental dynamic resolver that resolves `__libc_system` without a libc base, but its call argument is not yet attacker-controlled;
  - a known-layout RCE builder that needs fixed frame/plugin/libc bases;
  - a bootstrap and root stage that were tested under qemu with mocked root commands, not on real hardware.
- The main technical gap is one deterministic FLIC code-execution path with a controlled command argument under ASLR. The hardware gap is the USB trigger/indexing and the real post-exploit chain.

Resolution at phase end: the controlled-argument software gap is closed under qemu with the `w1-cmd` single-file chain; the unresolved-PLT-slot risk, the real media daemon run, the USB trigger and the post-exploit chain remain hardware or runtime gates.

## Definition of done for this phase

- A qemu-tested FLIC payload can execute attacker-selected shell code in the media path without relying on unmeasured ASLR bases, or every remaining blocker is explicitly recorded with a reproducible test.
- The HUTR=0 root stage works without DLT: loads the ASIX/Edimax network driver, starts `sshd`, permits TCP 22 from the laptop side, installs the installer's public key, and survives the swap from the USB stick to the USB Ethernet adapter.
- The installer can prepare the FLIC USB file using its own key, shows clear instructions, does not attempt an OBD2 reset in FLIC mode, and uses the existing SSH install flow once the radio is reachable.
- Existing installer tests and FLIC qemu tests still pass; new FLIC tests cover the prepared, waiting, connected and failed states.
- The installer bundle includes the FLIC builder assets; version, README, quickstart, guide and release notes are updated honestly.
- Changes are committed and pushed to GitHub. Real hardware status is clearly marked as not yet verified.

## Workstreams and ownership

| Workstream | Owner | Write scope | Deliverable |
|---|---|---|---|
| W1 FLIC exploit core | `flic-stock` | `exploit/flic_stock/flic_stock.py`, new tests/evidence under `exploit/flic_stock/` | Close the controlled-argument root RCE gap in qemu, or produce the best tested candidate and exact blockers |
| W2 Argument call-site analysis | `flic-argsite` | `research/flic-argsite-2026-12-26/` only | Concrete PLT call sites, controllable strings, triggers and xrefs; qemu harness if possible |
| W3 Player/indexer trigger analysis | `flic-player` | `research/flic-player-2026-12-26/` only | Minimum reliable USB file naming/indexing/playback trigger and bench test procedure |
| W4 Root stage and HUTR=0 network | `flic-root` | `exploit/flic_stock/bootstrap.sh`, `root_stage.sh`, `build_usb_payload.py`, `run_tests.sh`, `evidence/` | Installer-key injection, ASIX/udp network setup, sshd/iptables, adapter-swap handling; mock/qemu tests |
| W5 Installer backend | `install-integration` | `installer/flic.py`, `installer/core.py`, `installer/f31_carplay_installer.py`, new backend tests | Prepare FLIC payload, state/actions, HUTR=0 access flow, no OBD reset in FLIC mode |
| W6 Installer UI | `installer-ui` | `installer/web/index.html` | FLIC panel, instructions, status/errors; use the backend state/action contract |
| W7 Packaging and verification | `release-verify` (spawn after W5) | `installer/build_bundle.py`, packaged ZIP, verification report | Include FLIC assets in the installer bundle, run all tests, build candidate ZIP |
| W8 Documentation and release | lead / docs helper | `README.md`, `docs/QUICKSTART-EN.md`, `docs/CARPLAY-GUIDE-EN.md`, release text | Honest HUTR=0 FLIC instructions, limitations and hardware test gate |

W1/W2/W3 are read-mostly research and can run in parallel. W4 depends on the payload format decision but can harden the shell/network path immediately. W5 and W6 share a contract defined below. W7 and W8 wait for the code paths to exist.

## Installer contract (backend and UI)

- Action: `flic_prepare`. It generates the payload file and stores its path and checksum. It uses the installer's own SSH public key.
- State: `state["flic"]` with `prepared` (bool), `path` (str), `filename` (str), `sha256` (str), `size` (int), `message` (str), `error` (str).
- UI: a clearly labeled `HUTR=0 / FLIC fallback` panel with a `Prepare FLIC USB file` button, the file path, checksum, and the five ordered owner steps from "Owner flow for 0.7.0" above (FAT32 root and only media file; MEDIA -> USB source -> Directory/Folder or Music, not Videos -> entry shown as `p`; keep stick and power >= 60 s; adapter swap; `Install CarPlay`).
- Install flow:
  - With `flic.prepared` true and neither SSH nor DLT open, do not send an OBD2 reset and do not run the stock attempt; fail fast with the five-step FLIC instruction.
  - With SSH 22 open and the installer key installed by the root stage, the normal key-based access and installation flow is used.
  - If only DLT is open, keep the existing hybrid path.
- Demo mode: show a prepared FLIC file without requiring the builder to run.
- The file must include the public key from the installer's existing `~/.f31-carplay-installer/ssh/id_rsa.pub`.

## Milestones

- **M0:** Done - plan and task board exist; agents started.
- **M1:** Done for the software extent: `w1-cmd` executes a controlled command under qemu on the bench; the `vmostAuxInUSB` target chain is static only and the hardware runtime is open.
- **M2:** Done with mocked root commands/qemu; real module, udev, `psmd`, `sshd` and firewall behaviour remains hardware-only.
- **M3:** Done in source (backend, UI, tests); see the current installer tests.
- **M4:** Documentation and packaging are done; independent verification, commit and push are being completed by the lead.

## Decision rules

1. No BMW coding, no dealer access, no F028/security access dependency.
2. Prefer the ASLR-independent route; known-layout calibration may be kept only as an explicitly marked fallback and may not be presented as a HUTR=0 success.
3. The HUTR=0 path must not depend on DLT 3490 or hybrid field mode.
4. Every claim about hardware must be marked as untested unless a real head unit run is documented.
5. Do not break the 70 existing installer tests; new tests are required for new states.
6. No secrets, private keys, or tokens in Git. The recovery test key in `exploit/flic_stock/recovery/` is deliberately test material; do not add production secrets.

## Hardware gate after this phase

The software can be complete and still fail on the real car until these bench checks pass:

- USB stick is listed and the `.mp4`-named FLIC file plays on the stock head unit.
- The FLIC root chain reaches root, installs the key, and starts `sshd`.
- The ASIX adapter appears after the swap, links at `192.0.2.2`, and accepts SSH with the installer key.
- The installer completes on the real unit and CarPlay display/audio/touch are tested.

Status against the definition of done (2026-12-26): the software path, docs
and packaging are implemented and covered by qemu/mock/unit tests to the
extent listed above. Real hardware validation has not run and is not
claimed. Independent verification, final release and push are the remaining
lead steps.
