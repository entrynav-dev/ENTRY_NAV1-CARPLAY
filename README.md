# EntryNav1 CarPlay (F31, HU_ENTRYNAV, SW 130.026.001)

Source and working notes for wired CarPlay on an EntryNav1 head unit
(`HU_ENTRYNAV`, ROUTE) in a 2018 BMW F31 LCI. This is an experimental,
owner-run retrofit, not a finished product or a supported BMW procedure.

- Target / test vehicle: BMW F31 LCI 2018, EntryNav1 (`HU_ENTRYNAV`),
  SW `130.026.001`, 800x480 display, root SSH available.
- Status date: 2027-01-02 (CET).
- Repository state: final source plus a curated, sanitized knowledge archive.
  No firmware, stock or patched binaries, MFi material, credentials, VINs or
  raw logs are published here.

## Current live status (2027-01-02)

The best run so far achieved audible CarPlay audio, a responding volume
knob, a moving picture and working iDrive menu input at the same time on
the F31. Configuration: EntryNav1 130.026.001, maxFPS 15, two decoder
threads, ALSA/JACK audio, CM build `0x0100` with the live-tested AuxIn
24.0C replacement and its F4 CreateConnection/Evo chain, plus the RHMI
proxy and persistent E5 controller bridge for input. The run decoded 858
frames, produced CM/F4 results with real channels `f0..f3`, linked
`J_a4aP.out_000 -> system:playback_2` and `out_001 -> playback_1`, and
showed screenshot changes in all three captured phases. The tester rated
fluidity as not completely smooth but clearly the best attempt so far.
The stock HMI/AuxIn state was restored after the run.

Details and the open latency, CM-table and HMI-menu items:
[research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md](research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md).

## Known Issues / Problems (dated research log)

> The bullets below preserve the dated research history. Where they say
> that audio/volume are missing, that the AuxIn replacement was not
> live-tested, or that the working chain is limited to 20 fps/audio-null,
> the 2027-01-02 live status above supersedes them.

- **New decoder generation (2027-01-01, historical; audio/route superseded
  by 2027-01-02): live-tested on 2027-01-01, with limits.** The
  framed-helper build (P0 flush-race fix included) brought up MFi/AirPlay,
  `CarPlayStartSession`, the HMI plugin and live video on the F31. The only
  usable video setting was maxFPS 20 with 2 decoder threads: clean picture
  and working input, but animations were not fluid. 1 thread produced severe
  reference-frame artifacts; 3 frame threads produced no initial picture;
  25 fps/2 showed artifacts and backlog; 30 fps/2 built up to 19 frames of
  decoder backlog. In this single ~45 minute session no head-unit reboot and
  no session reset was observed; the Blitzer trigger was not deliberately
  re-tested. In an evening follow-up, audio tests established that the F4
  service payloads are big-endian; the earlier `ErrorAck 0x09` was a test
  error from little-endian encoding, not a missing source. Evo now returns
  `ResultAck` and the AudioRoutingManager connects `J_a4aP` to
  `system:playback_2`/`playback_1`, but no sound is heard and the volume
  knob does not respond. The earlier ConnectionMaster attempts targeted
  `0x0088` ff.; those are RSE_USB connections and fail with Error 0x07.
  The real A4A connection `0x0100` is accepted and processed for about 11 s,
  then fails with Error 0x20/Info 0xC3. DLT shows why: AuxIn source `24.0C`
  reports `Allocate received before device ready`; the same happens without
  a prior Evo allocation. The stock source then uses F4 CreateConnection for
  the real channels and F4 PhysicalAllocateEvo on CM SourceActivity. An
  offline replacement helper now implements this chain; its host tests pass,
  but it has not been live-tested.
  With the ALSA audio backend active the tester also reported severe video
  artifacts at 20 fps/2 and 15 fps/2 (the clean 20 fps/2 result above was
  with audio backend `null`).
  Video details:
  [research/knowledge/LIVE-CARPLAY-2027-01-01.md](research/knowledge/LIVE-CARPLAY-2027-01-01.md).
  Audio details:
  [research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
- **Earlier live run, older build.** On the previous build, CarPlay video was
  visible with the 130 HMI plugin and the software-decoder path, with visible
  H.264 artifacts, no audio and high latency. Sessions frequently reset or
  crashed, often correlated with the Blitzer speed-camera app auto-starting
  over CarPlay. The trigger has not been isolated. Whether the new decoder
  fixes change these live symptoms is unknown until tested.
- **Occasional head-unit reboots.** During audio experiments the head unit
  occasionally rebooted. The risk of a head-unit reboot with the daemon's
  vMOST auto mode remains; use the explicit bridge modes instead.
- **No audio / volume (status 2027-01-01; resolved 2027-01-02).**
  CarPlay sessions have no working audio.
  The path carries 16-bit stereo LPCM (no AAC/Opus); the current JACK/ALSA
  sink runs at 44.1 kHz. The source rate still has to be captured live. If
  the phone sends 48 kHz, the daemon resamples to 44.1 kHz using linear
  16-bit interpolation with saturation, without antialiasing or dithering;
  that is not transparent. The ALSA tee capture (correct S16_LE
  interpretation) shows RMS about 9240 and 0.0034 % full-scale samples.
  A 2027-01-01 evening live test showed that the F4 service payloads are
  **big-endian**: the earlier little-endian Evo attempt encoded source 30
  as `0x1e00` and therefore produced the misleading `ErrorAck 0x09`. With
  BE bytes, legacy `PhysicalAllocate` returned ErrorAck `0x02` (source 30
  known, JACK connected), Evo returned `ResultAck` and allocated source 30,
  and after the HMI plugin activated the JACK client the manager connected
  `J_a4aP.out_000 -> system:playback_2` and `out_001 -> system:playback_1`.
  No sound was audible and the volume knob did not respond. Later tests with
  the real A4A connection `0x0100` ended in Error `0x20` (Info `0xC3`); the
  earlier `0x0088` attempts were RSE_USB, not A4A. Details and DLT evidence
  are in
  [research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
  The AuxIn source response and the F4 CreateConnection/Evo chain were the
  missing pieces.
- **AuxIn 24.0C and the F4 chain: root cause found; replacement
  live-tested on 2027-01-02.**
  On a CM Allocate for source 3 (`A4A_1_Ent_MultiMedia`), stock
  `vmostAuxInUSB` checks that a ready Apple or AndroidA4A device is present,
  sends F4.01.103 CreateConnection and forwards the returned channel stream
  to the CM; on CM SourceActivity it sends F4.01.107 PhysicalAllocateEvo.
  The phone in CarPlay mode is not classified as an Apple USB device, and
  D-Bus injection is not provided by CEConn. The replacement source answers
  those AuxIn requests and reproduces the F4 sequence. Its protocol, state
  machine and a mock-vMOST end-to-end host test pass; the ARM cross-build
  is done. The replacement has since been live-tested together with CM,
  F4, JACK, audio and input; see the 2027-01-02 status above.
- **AudioProcess/DSI focus: fallback, no helper built.** There is no
  offline-proven, live-capable focus trigger; no focus helper was built and
  no head-unit change was made. Identified: AudioProcess-DSI interface
  `AudioManagement.DMMAudioManagement`; in the NavEntryController proxy the
  method IDs are 2=RequestFocus, 4=MakeAudible, 3=ReleaseFocus with payload
  `[source:i32][sink:i32]`; candidate enum values `eSRC_A4A_ENT1=90 (0x5a)`
  and `eSNK_SPEAKERS=3`, not live-validated. Open: DSI/HB transport,
  component/service IDs, serialization, meaning of the import parameters,
  ConnectionIdTable entry, and whether RequestFocus/MakeAudible alone reach
  the A4A source service. HMI has the A4A framework but no audio API for
  plugins. EntryNav2 and entry-carplay report speakers and a working volume
  knob with an own AuxIn source plus CM grant, without DSI focus. That is
  not yet verified on EntryNav1; a complete AuxIn/F4/CM chain has not been
  live-tested here. If sound or volume still fail after that chain, the DSI
  path is the next investigation. No guessed DSI IDs in code. The volume
  solution is not finished.
- **Open shim/helper residual risks (not fixed):** helper auto-restart;
  callback on Stop/Idle; 5-second timeout recovery; missing multi-AU
  splitting; 0-byte ENDOFFRAME records; SPS/PPS staging; non-IDR sync after
  flush; missing command mutex. The new P0 flush-race fix keeps inputs
  submitted during a FLUSH for the next generation (`kept_in`), but these
  listed risks remain open and are not claimed as fixed.
- **Not persistent and not installer-integrated.** The working chain is
  staged under `/tmp/carplay130-sw` and is lost on reboot. The 0.10.0
  installer in [`installer/`](installer/) is an earlier route; it has not
  been validated on a supported 130.026.001 car and does not install the
  software-decoder chain.
- **Decoder limits.** Fixed 800x480 I420 output; no runtime resolution or
  format change; no dropped-frame accounting. The shim has no
  hardware-decoder fallback.
- **Narrow test coverage.** Only one vehicle; other phones, software
  versions, screen sizes and long sessions are untested.

Current details are in [docs/TEST-STATUS.md](docs/TEST-STATUS.md),
[research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md](research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md),
[research/knowledge/LIVE-CARPLAY-2027-01-01.md](research/knowledge/LIVE-CARPLAY-2027-01-01.md),
[research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md),
[research/knowledge/AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](research/knowledge/AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md) and
[docs/SOFTWARE-DECODER.md](docs/SOFTWARE-DECODER.md); audio facts are in
[docs/AUDIO.md](docs/AUDIO.md).

## Offline evidence (2026-12-31)

| Check | Result |
|---|---|
| `h264sb` host test groups (protocol, fragmentation, flush/generation, errors, threads, EOF, config staging, protocol errors) | **9/9 PASS** |
| Shim host self-test with deterministic fake helper | **4/4 PASS** (input dedupe, output dedupe, flush keeps helper and discards old generations, flush-race: input submitted during flush stays queued, `kept_in=1`, frame gen=1) |
| Shim + `h264sb`, QEMU (800x480, 60 frames) | **60/60 frames**, all 60 FNV hashes identical to the validated baseline |
| QEMU flush / mid-GOP test | one helper process; 24/24 inputs returned; 10 zero-length outputs; 10 pre-flush frames; P-frames mid-GOP continue after flush; IDR restart after a second flush with identical hash |
| maxFPS parser, QEMU (ARM Linux) | 15/20/25/30/60 accepted (exit 0); 10/14/61 rejected with `invalid --max-fps (expected 15 to 60)` (exit 2) |
| Audio bridge, host | **26/26 PASS** (exact Evo/dealloc bytes, F4 server model, reply parsing, CLI validation, legacy `audio` mode inert) |

These are offline results, not a live car test. Raw logs and binary captures
remain private; curated, sanitized test summaries and selected logs are in
[`research/evidence/`](research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/README.md).

Final offline-validated hashes:

| Artifact | SHA-256 |
|---|---|
| `libnvomx.so` (shim) | `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35` |
| `h264sb` | `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7` |
| maxFPS-patched daemon | `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553` |
| `vmost_bridge` | `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b` |

## What is in this repository

| Path | Contents |
|---|---|
| [`decoder/`](decoder/) | Framed software-decode path: `h264sb` helper, `libnvomx.so` OMX shim, `bridgeproto.h`, OMX test clients, vMOST/RHMI tools, JACK meter, watchdog, build scripts and offline audio-bridge tests. |
| [`ssh-install/`](ssh-install/) | One-command root-SSH installer/stager (`carplay130.py`): validates bundle/decoder, patches the daemon through the maxFPS stage, stages, starts with a chosen `--maxfps`, waits for the phone, installs the HMI plugin, reports status and cleans up. |
| [`daemon-patch/`](daemon-patch/) | Reproducible binary patch chain for the third-party 130.026.001 CarPlay daemon: OMX ABI, input buffer count, 4 MB output buffer and maxFPS range 15..60. No daemon binary included. |
| [`exploit/`](exploit/) | Experimental FLIC / HUTR=0 stock-path exploit sources and the installer's USB payload builder. No stock ELF, evidence or tests included; never validated on real hardware. |
| [`bundle/`](bundle/) | Four Apache-2.0 deployment scripts from the third-party native CarPlay bundle (reference only; the bundle binaries are not included). |
| [`installer/`](installer/) | EntryNav1 CarPlay installer 0.10.0 source (Python, web UI), launchers, service/cleanup/supervisor scripts and the Windows askpass helper source. |
| [`carplay-en1/`](carplay-en1/) | EntryNav1 hardware layer (display, touch, iDrive knob) for the upstream `entry-carplay` core, with its Makefile and host test. Upstream core is not vendored. |
| [`docs/`](docs/) | Architecture, reproduction guide, software-decoder notes, audio notes, installer notes and test status. |
| [`research/`](research/README.md) | Curated knowledge archive from the working project: historical docs, reports, research sources, selected evidence and references, with manifest, sanitization notes and exclusions. |
| [`NOTICE.md`](NOTICE.md) | Third-party provenance and what was deliberately excluded. |
| [`SECURITY.md`](SECURITY.md) | What must never be published and how to report a leak. |

## What is NOT in this repository

The live chain also needs the third-party native CarPlay bundle: the original
130 daemon (`entrynav_carplayd_entrynav`), the 130 HMI plugin
(`libEntryNavCarPlay.so`), `EntryNavCarPlay.manifest` and `CarPlay.xml`. These
binaries and the stock head-unit libraries/multimedia stack are **not**
included. With your own copy of the bundle, [`ssh-install/`](ssh-install/)
automates the route over root SSH; without it the daemon cannot start.

Deliberately excluded: firmware images and extracted root filesystems, stock
and patched BMW binaries/libraries, MFi libraries and certificates, pairing
records, credentials and password hashes, VINs, phone identifiers, UDIDs,
serial numbers, IP/MAC addresses from real sessions, raw uncurated
logs/evidence and binary captures, test build artifacts, third-party files
with unclear licensing, external source trees and the upstream HMI application
(PolyForm Noncommercial). Sanitized working knowledge, reports and selected
evidence are included under [research/](research/README.md); see
[NOTICE.md](NOTICE.md), [research/SANITIZATION.md](research/SANITIZATION.md)
and [research/EXCLUSIONS.md](research/EXCLUSIONS.md) for the exact scope.

## Knowledge base

[`research/`](research/README.md) contains the curated knowledge archive from
the active working repository (snapshot 2026-12-31, plus one late-arriving
2026-12-31 audio-routing note imported on 2027-01-01; 1,067 imported files,
12.84 MB, plus manifest and notes). It includes the findings database, the
complete report corpus, historical docs, research sources, selected
offline-validation evidence, reference notes and the import manifest. The
source repository was read only; firmware, secrets, keys, device identifiers,
binary captures and foreign source trees were excluded or redacted. See
[`research/SANITIZATION.md`](research/SANITIZATION.md) and
[`research/EXCLUSIONS.md`](research/EXCLUSIONS.md).

Index:

| Path | Contents |
|---|---|
| [`research/docs/`](research/docs/) | 120 historical working documents. |
| [`research/knowledge/`](research/knowledge/) | Findings DB (MD/JSON), full knowledge snapshot, CAFD/HUTR trace, sanitizer, the late 2026-12-31 audio-routing issue note (the byte-identical master prompt is mapped into `research/docs/`). |
| [`research/reports/`](research/reports/) | All 61 reports, including the 2026-12-31 software-decoder work. |
| [`research/research/`](research/research/) | Notes, decompilation output, helper sources, tests and patch scripts. |
| [`research/scripts/`](research/scripts/), [`research/installer/`](research/installer/), [`research/exploit/`](research/exploit/), [`research/repro/`](research/repro/), [`research/tools/`](research/tools/) | Historical sources/notes; final current code is in the root directories. |
| [`research/references/`](research/references/) | 394 stored reference texts (395 selected; one duplicate mapped); catalogue with upstream URLs in [`research/references/README.md`](research/references/README.md). |
| [`research/evidence/`](research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/) | Selected evidence and reports from the 2026-12-30 bootstrap job, incl. offline validation, h264sb/shim tests, audio-bridge results and audio-quality report. |
| [`research/README-SOURCE.md`](research/README-SOURCE.md), [`research/MANIFEST.tsv`](research/MANIFEST.tsv), [`research/EXCLUSIONS.md`](research/EXCLUSIONS.md) | Working README snapshot, per-file manifest, coverage/exclusions. |

Key entry points:

- Final decoder sources and build:
  [`decoder/`](decoder/), [`decoder/README.md`](decoder/README.md),
  [`docs/SOFTWARE-DECODER.md`](docs/SOFTWARE-DECODER.md),
  [`docs/TEST-STATUS.md`](docs/TEST-STATUS.md).
- Audio focus/volume status: [`docs/AUDIO.md`](docs/AUDIO.md) and
  [`research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md`](research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
  The live test reached Evo/JACK but no audible sound or volume control; the
  real A4A build `0x0100` fails at AuxIn `24.0C` with "Allocate received
  before device ready" (Error 0x20). A software replacement source and the
  EntryNav1-specific F4 CreateConnection/Evo chain are implemented and
  host-tested, but not yet live-tested. There is no offline-proven live focus
  trigger and no
  focus helper; the AudioProcess DSI details remain documented as a fallback.
  Transport, service IDs, serialization and ConnectionIdTable remain open,
  and the volume solution is not finished.
- Offline validation:
  [`2026-12-31-offline-validation/README.md`](research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/README.md),
  [`audio-quality/REPORT.md`](research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/audio-quality/REPORT.md).
- Findings database:
  [`FINDINGS-DB-2026-12-28.md`](research/knowledge/FINDINGS-DB-2026-12-28.md).

## How the chain fits together

Details and paths are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

1. The 130 daemon serves AirPlay and loads `libnvomx.so` through
   `LD_LIBRARY_PATH` instead of the stock NVIDIA OMX library.
2. The shim sends framed access units and FLUSH markers (24-byte header,
   `bridgeproto.h`) to `h264sb` over a pipe; the helper returns framed I420
   frames (32-byte header) through the daemon's `FillBufferDone` path.
3. On FLUSH the helper is kept alive, its decoder reference state is kept,
   the shim increments the generation and discards late frames; inputs
   submitted during the flush for the next generation remain queued
   (`kept_in`). Binary ownership and duplicate OMX calls are tracked.
4. `vmost_bridge` converts iDrive controller events into RHMI `term_key`
   lines. Its optional `--audio-alloc` / `--audio-dealloc` modes send explicit
   FBlock 0xF4 Evo/dealloc messages; the legacy `audio` argument is inert.
   The live-validated F4 layout is big-endian (target address 0xffff, F4.01
   shadow); the offline-tested tool in this repository still writes the
   earlier little-endian layout with address 0 and needs that correction
   before live use. The volume binding is still open; see the audio test note.
5. Temporary IPv6 `usb0` rules let the phone reach the AirPlay port.
   `watchdog.sh` restores the stock HMI after a test run.
6. The daemon's `--max-fps` value is passed to the iPhone as `maxFPS` in the
   AirPlay `/info`; the patched daemon accepts 15..60 (default 30).

## Reproducing the working chain

[docs/REPRODUCE.md](docs/REPRODUCE.md) reconstructs the sequence: patch the
daemon (three stages including maxFPS), build the shim and helper from
`decoder/`, stage them with your own copy of the 130 native CarPlay bundle,
open the IPv6 path on `usb0`, start the daemon with `LD_LIBRARY_PATH`, pair
the phone and install the HMI plugin.

If you have **root SSH** and the bundle, [`ssh-install/carplay130.py`](ssh-install/)
does all of that in one command:

```sh
export ENTRYNAV_ROOT_PASSWORD='...'
python3 ssh-install/carplay130.py all \
  --host 169.254.x.x \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir decoder/build --maxfps 30 --yes
```

`--maxfps` accepts 15..60 (default 30). See
[ssh-install/README.md](ssh-install/README.md) for validation, separate
steps, status and cleanup.

## Building the software decoder

Requirements: Zig, FFmpeg 7.1.1 static libraries for ARMv7/musl/soft-float,
and a build host that can run the wrappers. The wrappers target a Cortex-A9
without NEON: the unit has VFPv3-D16 but no NEON.

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`build-all.sh` builds FFmpeg 7.1.1 if needed and then `h264sb`,
`libnvomx.so`, the OMX test clients (including `omx_flush_test_musl`) and
`vmost_bridge` into `decoder/build/`. `bridgeproto.h` is in `decoder/src/`
and is picked up by the sources there. Build outputs are not tracked.

`h264sb` rebuilds byte-identically (`651da229...`). A fresh `libnvomx.so`
normally differs from the tested file only in debug sections; its allocated,
executable and writable sections were verified identical. Pass
`--allow-unverified-decoder` to `ssh-install/carplay130.py` with your own
rebuild. Online audio-bridge tests on the host are:

```sh
cd decoder/offline-tests/audio
./build_host.sh
python3 test_bridge.py          # 26 checks, writes build/test-results.txt
```

## Installer source (earlier route)

```sh
python3 installer/f31_carplay_installer.py
```

`installer/` is the sanitized 0.10.0 source. It needs Python 3.9+ and only
the standard library, but does **not** include the payload binary, Windows
runtimes, direct-coding keys or credentials. The FLIC builder source is under
[`exploit/`](exploit/) but still needs the stock `vmostAuxInUSB` from your own
unit. Root access must be supplied by the operator. See
[docs/INSTALLER.md](docs/INSTALLER.md); 0.10.0 was field-tested on an
unsupported vehicle, did not install CarPlay there, and has no supported-car
acceptance run. It is not the software-decoder chain.

## License

GPL-3.0-only. The entry-carplay core and its EntryNav1 hardware-layer
derivatives are GPL-3.0-only, so the combined work uses the same license.
The full text is in [LICENSE](LICENSE); third-party notices are in
[NOTICE.md](NOTICE.md).

This project is not affiliated with or endorsed by Apple Inc. or BMW AG.
Apple, CarPlay and iPhone are trademarks of Apple Inc.; BMW and MINI are
trademarks of BMW AG.
