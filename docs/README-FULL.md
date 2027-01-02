# EntryNav1 CarPlay - complete documentation

Source and working notes for wired CarPlay on an EntryNav1 head unit
(`HU_ENTRYNAV`, ROUTE) in a 2018 BMW F31 LCI. This is an experimental,
owner-run retrofit, not a finished product or a supported BMW procedure.

- **Target / test vehicle:** BMW F31 LCI 2018, EntryNav1 (`HU_ENTRYNAV`),
  SW `130.026.001`, 800x480 display, root SSH available.
- **Status date:** 2027-01-02 (CET).
- **Repository state:** final source plus a curated, sanitized knowledge
  archive. No firmware, stock or patched binaries, MFi material, credentials,
  VINs or raw logs are published here.
- **Short overview:** [../README.md](../README.md).

Contents: [Current status](#current-live-status-2027-01-02) |
[Known issues and history](#known-issues-and-history) |
[Offline evidence](#offline-evidence-2026-12-31) |
[Repository contents](#what-is-in-this-repository) |
[Missing pieces](#what-is-not-in-this-repository) |
[Knowledge base](#knowledge-base) |
[Architecture](#architecture) |
[Reproduction](#reproducing-the-working-chain) |
[SSH installer](#ssh-installer) |
[Building](#building-the-software-decoder) |
[Daemon patches](#daemon-patches) |
[Audio](#audio) |
[Installer 0.10.0](#installer-source-earlier-route) |
[Hardware layer](#carplay-en1) |
[Exploit](#flic--hutr0-stock-path-exploit) |
[Test status](#test-status) |
[Licenses](#license-and-notices)

## Current live status (2027-01-02)

The best run so far achieved **audible CarPlay audio, a responding volume
knob, a moving picture and working iDrive menu input at the same time** on
the F31.

Configuration: EntryNav1 130.026.001, maxFPS 15, two decoder threads,
ALSA/JACK audio, CM build `0x0100` with the live-tested AuxIn 24.0C
replacement and its F4 CreateConnection/Evo chain, plus the RHMI proxy and
persistent E5 controller bridge for input.

The run decoded **858 frames**, produced CM/F4 results with real channels
`f0..f3`, linked `J_a4aP.out_000 -> system:playback_2` and `out_001 ->
playback_1`, and showed screenshot changes in all three captured phases
(7.4 %, 10.2 %, 36.7 % of 384,000 pixels). The tester rated fluidity as not
completely smooth but clearly the best attempt so far. The stock HMI/AuxIn
state was restored after the run.

Details and the open latency, CM-table and HMI-menu items:
[research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md](../research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md).

| Core function | Live status 2027-01-02 |
|---|---|
| Audio | audible |
| Volume knob | responds |
| CarPlay picture | moving, updates on input |
| iDrive menu input | works |
| Software H.264 decoder | 858 frames decoded |

## Known issues and history

> The bullets below preserve the dated research history. Where they say that
> audio/volume are missing, that the AuxIn replacement was not live-tested,
> or that the working chain is limited to 20 fps/audio-null, the 2027-01-02
> live status above supersedes them.

- **New decoder generation (2027-01-01, historical; audio/route superseded
  by 2027-01-02): live-tested on 2027-01-01, with limits.** The framed-helper
  build (P0 flush-race fix included) brought up MFi/AirPlay,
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
  `0x0088` ff.; those are RSE_USB connections and fail with Error 0x07. The
  real A4A connection `0x0100` is accepted and processed for about 11 s,
  then fails with Error 0x20/Info 0xC3. DLT shows why: AuxIn source `24.0C`
  reports `Allocate received before device ready`; the same happens without
  a prior Evo allocation. The stock source then uses F4 CreateConnection for
  the real channels and F4 PhysicalAllocateEvo on CM SourceActivity. An
  offline replacement helper now implements this chain; its host tests pass.
  With the ALSA audio backend active the tester also reported severe video
  artifacts at 20 fps/2 and 15 fps/2 (the clean 20 fps/2 result above was
  with audio backend `null`). Video details:
  [research/knowledge/LIVE-CARPLAY-2027-01-01.md](../research/knowledge/LIVE-CARPLAY-2027-01-01.md).
  Audio details:
  [research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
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
  [research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
  The AuxIn source response and the F4 CreateConnection/Evo chain were the
  missing pieces.
- **AuxIn 24.0C and the F4 chain: root cause found; replacement live-tested
  on 2027-01-02.** On a CM Allocate for source 3
  (`A4A_1_Ent_MultiMedia`), stock `vmostAuxInUSB` checks that a ready
  Apple or AndroidA4A device is present, sends F4.01.103 CreateConnection and
  forwards the returned channel stream to the CM; on CM SourceActivity it
  sends F4.01.107 PhysicalAllocateEvo. The phone in CarPlay mode is not
  classified as an Apple USB device, and D-Bus injection is not provided by
  CEConn. The replacement source answers those AuxIn requests and reproduces
  the F4 sequence. Its protocol, state machine and a mock-vMOST end-to-end
  host test pass; the ARM cross-build is done. The replacement has since
  been live-tested together with CM, F4, JACK, audio and input; see the
  2027-01-02 status above.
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
  installer in `installer/` is an earlier route; it has not been validated
  on a supported 130.026.001 car and does not install the software-decoder
  chain.
- **Decoder limits.** Fixed 800x480 I420 output; no runtime resolution or
  format change; no dropped-frame accounting. The shim has no
  hardware-decoder fallback.
- **Narrow test coverage.** Only one vehicle; other phones, software
  versions, screen sizes and long sessions are untested.

Current details: [TEST-STATUS.md](TEST-STATUS.md),
[LIVE-CARPLAY-2027-01-02-BEST-RUN.md](../research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md),
[LIVE-CARPLAY-2027-01-01.md](../research/knowledge/LIVE-CARPLAY-2027-01-01.md),
[LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md),
[AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](../research/knowledge/AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md),
[SOFTWARE-DECODER.md](SOFTWARE-DECODER.md) and [AUDIO.md](AUDIO.md).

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
[`research/evidence/`](../research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/README.md).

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
| [`decoder/`](../decoder/) | Framed software-decode path: `h264sb` helper, `libnvomx.so` OMX shim, `bridgeproto.h`, OMX test clients, vMOST/RHMI tools, JACK meter, watchdog, build scripts and offline audio-bridge tests. |
| [`ssh-install/`](../ssh-install/) | One-command root-SSH installer/stager (`carplay130.py`): validates bundle/decoder, patches the daemon through the maxFPS stage, stages, starts with a chosen `--maxfps`, waits for the phone, installs the HMI plugin, reports status and cleans up. |
| [`daemon-patch/`](../daemon-patch/) | Reproducible binary patch chain for the third-party 130.026.001 CarPlay daemon: OMX ABI, input buffer count, 4 MB output buffer and maxFPS range 15..60. No daemon binary included. |
| [`exploit/`](../exploit/) | Experimental FLIC / HUTR=0 stock-path exploit sources and the installer's USB payload builder. No stock ELF, evidence or tests included; never validated on real hardware. |
| [`bundle/`](../bundle/) | Four Apache-2.0 deployment scripts from the third-party native CarPlay bundle (reference only; the bundle binaries are not included). |
| [`installer/`](../installer/) | EntryNav1 CarPlay installer 0.10.0 source (Python, web UI), launchers, service/cleanup/supervisor scripts and the Windows askpass helper source. |
| [`carplay-en1/`](../carplay-en1/) | EntryNav1 hardware layer (display, touch, iDrive knob) for the upstream `entry-carplay` core, with its Makefile and host test. Upstream core is not vendored. |
| [`docs/`](.) | Architecture, reproduction guide, software-decoder notes, audio notes, installer notes and test status. |
| [`research/`](../research/README.md) | Curated knowledge archive from the working project: historical docs, reports, research sources, selected evidence and references, with manifest, sanitization notes and exclusions. |
| [`NOTICE.md`](../NOTICE.md) | Third-party provenance and what was deliberately excluded. |
| [`SECURITY.md`](../SECURITY.md) | What must never be published and how to report a leak. |

## What is NOT in this repository

The live chain also needs the third-party native CarPlay bundle: the original
130 daemon (`entrynav_carplayd_entrynav`), the 130 HMI plugin
(`libEntryNavCarPlay.so`), `EntryNavCarPlay.manifest` and `CarPlay.xml`.
These binaries and the stock head-unit libraries/multimedia stack are **not**
included. With your own copy of the bundle, `ssh-install/` automates the
route over root SSH; without it the daemon cannot start.

Deliberately excluded: firmware images and extracted root filesystems, stock
and patched BMW binaries/libraries, MFi libraries and certificates, pairing
records, credentials and password hashes, VINs, phone identifiers, UDIDs,
serial numbers, IP/MAC addresses from real sessions, raw uncurated
logs/evidence and binary captures, test build artifacts, third-party files
with unclear licensing, external source trees and the upstream HMI
application (PolyForm Noncommercial). Sanitized working knowledge, reports
and selected evidence are included under [`research/`](../research/README.md);
see [NOTICE.md](../NOTICE.md), [research/SANITIZATION.md](../research/SANITIZATION.md)
and [research/EXCLUSIONS.md](../research/EXCLUSIONS.md) for the exact scope.

Also not included, but referenced by the docs: the AuxIn `24.0C`
replacement source, the `vmost_bridge_be` variant and the RHMI/bridge start
scripts used in the 2027-01-02 best run. They are described in the research
notes but not published in the repository yet.

## Knowledge base

[`research/`](../research/README.md) contains the curated knowledge archive
from the active working repository (snapshot 2026-12-31, plus one late-arriving
2026-12-31 audio-routing note imported on 2027-01-01; 1,067 imported files,
12.84 MB, plus manifest and notes). It includes the findings database, the
complete report corpus, historical docs, research sources, selected
offline-validation evidence, reference notes and the import manifest. The
source repository was read only; firmware, secrets, keys, device identifiers,
binary captures and foreign source trees were excluded or redacted. See
[`research/SANITIZATION.md`](../research/SANITIZATION.md) and
[`research/EXCLUSIONS.md`](../research/EXCLUSIONS.md).

Index:

| Path | Contents |
|---|---|
| [`research/docs/`](../research/docs/) | 120 historical working documents. |
| [`research/knowledge/`](../research/knowledge/) | Findings DB (MD/JSON), full knowledge snapshot, CAFD/HUTR trace, sanitizer, the late 2026-12-31 audio-routing issue note (the byte-identical master prompt is mapped into `research/docs/`). |
| [`research/reports/`](../research/reports/) | All 61 reports, including the 2026-12-31 software-decoder work. |
| [`research/research/`](../research/research/) | Notes, decompilation output, helper sources, tests and patch scripts. |
| [`research/scripts/`](../research/scripts/), [`research/installer/`](../research/installer/), [`research/exploit/`](../research/exploit/), [`research/repro/`](../research/repro/), [`research/tools/`](../research/tools/) | Historical sources/notes; final current code is in the root directories. |
| [`research/references/`](../research/references/) | 394 stored reference texts (395 selected; one duplicate mapped); catalogue with upstream URLs in [`research/references/README.md`](../research/references/README.md). |
| [`research/evidence/`](../research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/) | Selected evidence and reports from the 2026-12-30 bootstrap job, incl. offline validation, h264sb/shim tests, audio-bridge results and audio-quality report. |
| [`research/README-SOURCE.md`](../research/README-SOURCE.md), [`research/MANIFEST.tsv`](../research/MANIFEST.tsv), [`research/EXCLUSIONS.md`](../research/EXCLUSIONS.md) | Working README snapshot, per-file manifest, coverage/exclusions. |

Key entry points:

- Final decoder sources and build: [`decoder/`](../decoder/),
  [`decoder/README.md`](../decoder/README.md),
  [`docs/SOFTWARE-DECODER.md`](SOFTWARE-DECODER.md),
  [`docs/TEST-STATUS.md`](TEST-STATUS.md).
- Audio status: [AUDIO.md](AUDIO.md) and
  [LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
  The 2027-01-01 test reached Evo/JACK but no audible sound or volume control;
  the 2027-01-02 run resolved this with the AuxIn replacement and F4 chain.
- Offline validation:
  [2026-12-31-offline-validation/README.md](../research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/README.md),
  [audio-quality/REPORT.md](../research/evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-offline-validation/audio-quality/REPORT.md).
- Findings database:
  [FINDINGS-DB-2026-12-28.md](../research/knowledge/FINDINGS-DB-2026-12-28.md).

## Architecture

Details and paths are in [ARCHITECTURE.md](ARCHITECTURE.md). The diagram is
in [images/architecture.svg](images/architecture.svg).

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
   before live use.
5. Temporary IPv6 `usb0` rules let the phone reach the AirPlay port.
   `watchdog.sh` restores the stock HMI after a test run.
6. The daemon's `--max-fps` value is passed to the iPhone as `maxFPS` in the
   AirPlay `/info`; the patched daemon accepts 15..60 (default 30).

### Components

| Component | In repo | Role |
|---|---|---|
| 130 CarPlay daemon (`entrynav_carplayd_entrynav`) | No (patches in [`daemon-patch/`](../daemon-patch/)) | Handles USB/NCM, Apple authentication, iAP2, AirPlay, screen-data, OMX video integration, GLES output and the RHMI Unix stream. The tested daemon is the third-party native daemon after the binary patches in `daemon-patch/`. |
| 130 HMI plugin (`libEntryNavCarPlay.so`) | No | Third-party HMI plugin that gives CarPlay a screen surface and route. Installed below `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`; HMI must be restarted for it to load/unload. |
| `libnvomx.so` (source: `decoder/src/swomx.c`) | Yes | Minimal OMX IL replacement for `OMX.Nvidia.h264.decode`. The daemon loads it through `LD_LIBRARY_PATH` instead of the stock library. |
| `h264sb` (source: `decoder/src/h264sb.c`) | Yes | Static ARMv7 helper; reads framed access units (24-byte `BridgeInHdr`, `bridgeproto.h`) from stdin and writes framed I420 frames (32-byte `BridgeOutHdr`) on stdout using libavcodec without a parser. |
| `bridgeproto.h` (`decoder/src/`) | Yes | Shared wire format between shim and helper: AU/FLUSH input records, generation/PTS output records, compile-time size asserts. |
| `vmost_bridge` (source: `decoder/tools/vmost_bridge.c`) | Yes | Reads iDrive-controller messages (vMOST FBlock `0xE5`) through `libvmostclient.so.1` and turns them into RHMI `term_key` lines. Explicit, gated one-shot audio diagnostics: `--audio-alloc` sends PhysicalAllocateEvo (FBlock 0xF4, function 0x0107, op 6, 5-byte payload) and `--audio-dealloc` sends PhysicalDeallocate (0x0101, op 6, 4 bytes). The old `audio` argument is inert. Diagnostic only; volume/focus binding is open. |
| `rhmi_proxy` (source: `decoder/tools/rhmi_proxy.c`) | Yes | Diagnostic man-in-the-middle between HMI plugin and daemon RHMI socket. Logs both directions and forwards lines from an injection FIFO to the daemon. |
| `jack_meter` (source: `decoder/tools/jack_meter.c`) | Yes | Connects to two JACK source ports for a few seconds and reports peak/RMS. Used while investigating the missing audio. |
| `watchdog.sh` (source: `decoder/tools/watchdog.sh`) | Yes | Bounded auto-restore after a test run: stops only the test daemon/proxy/helper, removes only the test plugin directory, restarts HMI, removes only firewall rules marked by the test runner. |
| `omx_test`, `omx_test_musl`, `omx_flush_test` | Source yes, binaries no | Standalone OMX shim test clients; `omx_flush_test` exercises `OMX_CommandFlush`. |
| Stock NVIDIA OMX/TVMR libraries, kernel, HMI, audio stack | No | Remain on the head unit. |

### Data flow

```
iPhone (wired USB CarPlay)
   |
   v
130 CarPlay daemon ---- AirPlay / H.264 stream over usb0/IPv6 (TCP 7000)
   |                         ^
   | LD_LIBRARY_PATH         | narrow ip6tables ACCEPT rule for usb0
   v
libnvomx.so (swomx)  --framed AU/FLUSH-->  h264sb
   ^                                          |
   |  32-byte BridgeOutHdr + I420, 800x480    |
   |  OMX FillBufferDone                      |
   +------------------------------------------+
   |
   v
daemon GLES renderer -> HMI screen surface
   ^
   | RHMI Unix stream (/tmp/entrynav-rhmi.sock)
   |
130 HMI plugin  <--- rhmi_proxy <--- vmost_bridge <--- vmostd FBlock 0xE5 (iDrive)
```

### OMX shim contract

The tested daemon uses the old 96-byte `OMX_PARAM_PORTDEFINITIONTYPE` of the
26x-generation `libnvomx` and needs 10 input buffers. The shim implements:

- Port 0 (input): 10 buffers, 1,566,720 bytes each, H.264/AVC.
- Port 1 (output): 10 buffers, 4,194,304 bytes each, I420 (`0x13`),
  800x480, stride 800, slice height 480.
- `OMX_GetHandle`, `SendCommand`, `GetParameter`, `SetParameter`,
  `GetExtensionIndex`, `GetState`, `AllocateBuffer`, `FreeBuffer`,
  `EmptyThisBuffer`, `FillThisBuffer`, `SetCallbacks`.
- Vendor index queries for `OMX.Nvidia.index.param.h264disabledpb` and
  `OMX.Nvidia.index.param.vdecfullframedata`.
- `StateSet` transitions Idle/Executing/Loaded; the helper and its threads
  start on Executing and stop when Executing is left. Callbacks are never
  invoked while the internal shim lock is held.
- Input/output buffers have an owner state, a generation and an `owned`
  flag. Duplicate `EmptyThisBuffer`/`FillThisBuffer` calls are ignored.
- FLUSH increments the generation, keeps the helper alive and its decoder
  reference state intact, and returns each buffer at most once. Late
  old-generation frames are discarded. Inputs submitted during FLUSH for the
  next generation stay queued (`kept_in`); the flush-race test expects
  `kept_in=1` and a generation-1 frame. FLUSH writes block SIGPIPE.
- Unexpected helper exit currently ends the reader; there is no automatic
  helper restart.

The renderer uses its planar I420 path when `eColorFormat != 0x15`:
Y at offset 0, U at `stride*sliceHeight`, V after the U plane. `h264sb`
writes exactly that layout.

### Head-unit paths and state

| Path | Purpose |
|---|---|
| `/tmp/carplay130-sw` | Staging directory used by the tests for `libnvomx.so`, `h264sb`, test clips, logs, PID/state markers and the helper log. `/tmp` is tmpfs and is cleared on reboot. |
| `/tmp/carplay130-sw/h264sb` | Default helper path expected by the shim; override with `CARPLAY_SWDEC_HELPER`. |
| `/tmp/carplay130-sw/helper.log` | Default helper log; override with `CARPLAY_SWDEC_HELPER_LOG`. |
| `/tmp/entrynav-rhmi.sock` | RHMI Unix socket the daemon listens on in the test setup. |
| `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay` | HMI plugin directory. Removed again after tests; not persistent in the working setup. |
| `/var/local/data/EntryCarPlay` | Install path of the earlier 0.10.0 native-app route. Not used by the decoder chain. |
| `/run/vmost_sockstream` | vmostd socket used by the native `carplay-en1` route. |

Mounts observed on the test unit: `/` is UBIFS (`ubi0:ev_fs`, rw, about
23 MB free), `/var` is ext4 (rw, **noexec**, about 772 MB free), `/tmp` is
tmpfs (32 MB, rw, exec, volatile), `/aufs/kisu` is ext4 and read-only. A
persistent installation therefore needs either a path on `/` for the
binaries or a `/var` copy staged into `/tmp` at start, plus a systemd unit.
The working setup does neither yet.

### Network

IPv6 INPUT is DROP by default. The phone's inbound AirPlay connection to
TCP port 7000 on `usb0` needs an ACCEPT rule. Tests added temporary rules
such as:

```sh
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

and removed them afterwards. A permanent narrow rule (for example
`-i usb0 -p tcp --dport 7000 -j ACCEPT`) is still to be implemented and
installed by a production installer.

### Test-run environment variables

| Variable | Consumed by | Meaning |
|---|---|---|
| `LD_LIBRARY_PATH` | daemon | Must point at the directory containing the shim `libnvomx.so`. |
| `CARPLAY_SWDEC_HELPER` | shim | Helper executable path; default `/tmp/carplay130-sw/h264sb`. |
| `CARPLAY_SWDEC_HELPER_LOG` | shim | Helper stderr log; default `/tmp/carplay130-sw/helper.log`. |
| `CARPLAY_SWDEC_THREADS` | shim | Helper decode threads: 1 or 2 (default 2). One thread sets low-delay mode but has less throughput. |
| `SWOMX_TRACE` | shim | If set, enables shim tracing. |
| `EN1_GIVE_BACK` | cleanup script | Set to `uevent` to prefer uevent re-enumeration over the default authorized toggle. |
| `EN1_BIN_DIR`, `EN1_DATA`, `EN1_STAGE`, `EN1_STOP_CECONN` | supervisor | Paths and staging behavior of the earlier native-app service. |

`vmost_bridge` usage: `vmost_bridge [inject-fifo|-] [exit-request-file|-]`
followed optionally by `--audio-alloc SOURCE EDSP HANDLE` or
`--audio-dealloc SOURCE HANDLE`. No audio message is sent without one of
these explicit options; the legacy `audio` positional argument prints a
warning and sends nothing. Only one audio action per invocation.
`rhmi_proxy` usage: `rhmi_proxy <listen_path> <daemon_path> <inject_fifo>`.
`jack_meter` usage: `jack_meter SECONDS SOURCE_PORT_L SOURCE_PORT_R`.
`watchdog.sh` takes a timeout in seconds; write
`/tmp/carplay130-sw/watchdog.cancel` to disarm it.

### Failure modes and open risks

- From the earlier live build: repeated session resets/crashes, often when
  the Blitzer speed-camera app auto-starts over CarPlay; root cause not
  isolated. Whether the new decoder changes this is untested live.
- Occasional head-unit reboots during audio experiments; not isolated.
- The daemon's vMOST auto mode rebooted the EntryNav1 under test when
  started; the explicit bridge exists to avoid it, and the vMOST auto reboot
  risk remains.
- No audio in CarPlay sessions. Direct Evo allocation is a physical
  diagnostic; AudioProcess/HMI A4A volume focus (DSI) is not implemented.
- Open residual risks (not fixed): helper auto-restart after unexpected
  exit; callbacks on Stop/Idle; 5-second timeout recovery; missing multi-AU
  splitting; 0-byte ENDOFFRAME records; SPS/PPS staging; non-IDR sync after
  flush; missing command mutex.
- Earlier live decoder showed visible H.264 artifacts and high latency;
  re-measure with the new generation.

### Operational safety

All tests were staged from `/tmp`. HMI, USB mode, firewall and plugin
directory were restored after each run. No firmware, coding or `/opt` content
was changed by the decoder tests. The test-run watchdog is a convenience, not
a substitute for a recovery plan.

## Reproducing the working chain

[REPRODUCE.md](REPRODUCE.md) reconstructs the manual sequence from the
2026-12-31 test automation. The automated route for root-SSH units is
[ssh-install/carplay130.py](../ssh-install/carplay130.py). Manual outline:

### What you need

1. An EntryNav1 unit on SW `130.026.001` with 800x480 display and root SSH.
2. The third-party native CarPlay bundle for `130.026.001`, providing:
   - `entrynav_carplayd_entrynav` (original daemon, SHA-256
     `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`),
   - `libEntryNavCarPlay.so` (HMI plugin, SHA-256
     `4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec`),
   - `EntryNavCarPlay.manifest` and `CarPlay.xml`.
3. `libnvomx.so` and `h264sb` built from `decoder/` (see
   [SOFTWARE-DECODER.md](SOFTWARE-DECODER.md)). Final offline-validated
   binaries: `libnvomx.so` `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35`,
   `h264sb` `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`.
4. An iPhone with a wired CarPlay-capable cable.
5. A charged car battery / charger and a parked car.

Make a backup of anything you change. This procedure lives in `/tmp` only;
`/tmp` is cleared on reboot. It does not flash firmware or change coding.

### 1. Patch the daemon

```sh
python3 daemon-patch/patch_130_daemon.py \
  /path/to/bundle/entrynav_carplayd_entrynav \
  /tmp/carplay130-sw/entrynav_carplayd.v2

python3 daemon-patch/patch_130_daemon_alloc4m.py \
  /tmp/carplay130-sw/entrynav_carplayd.v2 \
  /tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m

python3 daemon-patch/patch_130_daemon_maxfps.py \
  /tmp/carplay130-sw/entrynav_carplayd_entrynav.alloc4m \
  /tmp/carplay130-sw/entrynav_carplayd.alloc4m.maxfps
```

Stage the maxfps output under the name
`entrynav_carplayd_entrynav.alloc4m` on the head unit. Expected final SHA-256:
`0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
All patches refuse unexpected inputs. The maxFPS option accepts 15..60; use
`--max-fps 30` for the default or another value in that range.

### 2. Build the decoder

See [SOFTWARE-DECODER.md](SOFTWARE-DECODER.md). `libnvomx.so` and `h264sb`
must both be ARMv7 builds for the head unit; do not use host builds.

### 3. Stage the files on the head unit

The tested layout is `/tmp/carplay130-sw` (tmpfs, writable, executable). Copy
these files there and make the executable ones executable:

| File | Mode |
|---|---|
| `entrynav_carplayd_entrynav.alloc4m` | 755 |
| `libEntryNavCarPlay.so` | 755 |
| `libnvomx.so` | 755 |
| `h264sb` | 755 |
| `EntryNavCarPlay.manifest` | 644 |
| `CarPlay.xml` | 644 |

The plugin manifest shipped in the bundle points at the bundle install path.
Change its `<file>` element to the staged plugin:

```text
<file>/tmp/carplay130-sw/libEntryNavCarPlay.so</file>
```

Create the state directory (`/tmp/carplay130-sw/state`). Do not put the
binaries under `/var`: `/var` is mounted `noexec` on this unit.

### 4. Open the IPv6 path for AirPlay

IPv6 INPUT is DROP by default, so the phone's inbound AirPlay connection to
TCP port 7000 fails. The tested run added temporary rules:

```sh
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

Remove them when done. A narrow rule for TCP port 7000 is preferable for
long-term use but was not what was tested. Check first whether a rule is
already present; `ip6tables` 1.4.7 on this unit does not support `-C`, so the
test automation inspected `ip6tables -S`.

### 5. Start the daemon with the shim

The daemon must load `libnvomx.so` through `LD_LIBRARY_PATH` instead of the
stock OMX library. In an SSH shell on the head unit:

```sh
cd /tmp/carplay130-sw
rm -f /tmp/entrynav-rhmi.sock
mkdir -p /tmp/carplay130-sw/state
: > daemon.log

export JACK_NO_START_SERVER=1
export JACK_PROMISCUOUS_SERVER=1
export JACKS_USE_CMDLINE='jackd -v -p %p -d alsa -d %d -D -S -r44100 -p512 -n4'
export LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/system/lib/jack:/opt/media/lib:/usr/lib:/lib
export DISPLAY=:0.0

nohup ./entrynav_carplayd_entrynav.alloc4m --mode usb \
  --state-dir /tmp/carplay130-sw/state \
  --rhmi-sock /tmp/entrynav-rhmi.sock \
  --acp-i2c /dev/i2c-0 --width 800 --height 480 \
  --video-backend tegra --audio-backend null \
  --audio-main dev_a4a --audio-alt dev_a4a_mix --audio-mic dev_mic \
  --vmost-mode none --max-fps 30 < /dev/null >> daemon.log 2>&1 &

echo $! > daemon.pid
```

`--audio-backend null` was used for the software-decoder run; check the log
and process:

```sh
grep -E 'swomx: GetHandle|helper started|video: backend=1 ready|ready mode=usb' daemon.log
grep libnvomx.so /proc/$(cat daemon.pid)/maps
```

You should see the shim mapped and `helper started`. If `libnvomx.so` is not
in the maps, the stock decoder was loaded; stop the daemon and check
`LD_LIBRARY_PATH`. Do not start a second daemon.

The 2027-01-02 best run used `--audio-backend alsa`, `--audio-main dev_a4a`,
`--audio-alt null`, `--audio-mic dev_mic`, `--max-fps 15` and two decoder
threads, plus the AuxIn replacement, the CM build `0x0100` custom table and
the RHMI proxy with persistent E5 bridge for input.

### 6. Pair the phone

Connect the iPhone over USB and wait until CarPlay has started its USB/session
stage. The test automation waited for `CarPlayStartSession` in `daemon.log`
before installing the plugin, so that the stock iDrive stays visible during
pairing:

```sh
grep -a -c 'CarPlayStartSession' /tmp/carplay130-sw/daemon.log
```

A count of at least 1 was the gate. If pairing does not happen, check the
daemon log and the USB connection.

### 7. Install the HMI plugin and restart HMI

Once the CarPlay session exists, copy the two metadata files and restart HMI:

```sh
mkdir -p /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay
cp /tmp/carplay130-sw/CarPlay.xml \
   /tmp/carplay130-sw/EntryNavCarPlay.manifest \
   /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/

systemctl restart HMI.service
systemctl is-active HMI.service
```

Verify that the running `HmiMain3D` has the plugin mapped:

```sh
grep libEntryNavCarPlay.so /proc/$(pidof HmiMain3D)/maps
```

Then open CarPlay from the iDrive Media menu.

The iDrive controller bridge (`decoder/tools/vmost_bridge.c`) and the RHMI
diagnostic proxy are separate tools, described in
[ARCHITECTURE.md](ARCHITECTURE.md). The verified result here is the video
path; do not assume the control bridge is required or that it is itself
tested to a finished state.

### 8. Cleanup

```sh
# Stop the daemon by its exact PID and let it stop its helper.
kill "$(cat /tmp/carplay130-sw/daemon.pid)"
sleep 2
pgrep -a h264sb || true

# Remove only the plugin directory you installed, then restart HMI.
D=/tmp/EntryNavCarPlay.disabled.$(date +%s)
mv /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay "$D"
systemctl restart HMI.service

# Remove only the firewall rules you added.
ip6tables -D INPUT -i usb0 -j ACCEPT
ip6tables -D OUTPUT -o usb0 -j ACCEPT

rm -rf /tmp/carplay130-sw /tmp/entrynav-rhmi.sock
```

If a leftover `h264sb` process remains after the daemon exits, terminate
only that process after checking its parent. Do not remove a plugin directory
you did not install; move it only if its manifest points at your staged copy.
The moved directory remains in `/tmp` until reboot.

### Limits of this guide

- Reconstructed from the project's 2026-12-31 test automation; the automation
  itself is not published. The tested run used exactly the hashes above.
- No persistent installation, no systemd unit, no permanent firewall rule.
- No audio, no long-session validation, no other phone or SW version.
- The bundle binaries are not redistributable here; obtaining them is your
  responsibility.
- The FLIC/HUTR=0 route is separate, experimental and not required when root
  SSH is available.

## SSH installer

`ssh-install/carplay130.py` is the one-command helper for people who already
have **root SSH** on their EntryNav1 (usually with the head-unit root
password). It automates the sequence documented in
[REPRODUCE.md](REPRODUCE.md):

1. validate the third-party 130 native CarPlay bundle and the decoder binaries,
2. patch the daemon reproducibly (OMX ABI, input buffer count, 4 MB buffer),
3. upload everything to `/tmp/carplay130-sw` on the head unit,
4. add the temporary IPv6 `usb0` rules and start the daemon with the shim,
5. wait for the iPhone to reach `CarPlayStartSession`,
6. install the HMI plugin and restart `HMI.service`,
7. verify shim/plugin mappings, print status, or clean up again.

It changes only volatile files under `/tmp`, the HMI plugin directory, the HMI
service state and temporary firewall rules. It does **not** flash firmware,
change coding, install a persistent service, or touch `/aufs`.

### What you still need to supply

1. **The third-party 130.026.001 native CarPlay bundle directory** containing:
   - `entrynav_carplayd_entrynav`
   - `libEntryNavCarPlay.so`
   - `EntryNavCarPlay.manifest`
   - `CarPlay.xml`

   The tool checks these hashes and refuses other files:

   | File | SHA-256 |
   |---|---|
   | `entrynav_carplayd_entrynav` | `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe` |
   | `libEntryNavCarPlay.so` | `4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec` |

2. **`libnvomx.so` and `h264sb`** built from `decoder/`. From the repository
   root, `ZIG_BIN=/path/to/zig ./decoder/build-all.sh` builds FFmpeg 7.1.1 and
   both binaries into `decoder/build/`. Pass `--decoder-dir`,
   `--libnvomx` or `--h264sb` to use other locations. A freshly built
   `libnvomx.so` normally has a different file hash because its debug sections
   contain the new source paths; in a verified rebuild all executable and
   writable sections were byte-identical. Pass `--allow-unverified-decoder`
   to accept your own rebuild after checking it.

3. Root SSH access to the head unit (password or key) and the system `ssh`
   client. Python 3.9 or newer is required locally.

### Quick start

```sh
# From the repository root. Keep the password out of shell history if possible:
read -rsp 'Head-unit root password: ' ENTRYNAV_ROOT_PASSWORD; echo
export ENTRYNAV_ROOT_PASSWORD

# Offline validation: checks bundle/decoder hashes and patches the daemon in a temp dir.
python3 ssh-install/carplay130.py check \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir /path/to/decoder/build

# Full run: stage, start, wait for the phone, install the HMI plugin.
python3 ssh-install/carplay130.py all \
  --host 169.254.x.x \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir /path/to/decoder/build \
  --maxfps 30 --yes

# When finished:
python3 ssh-install/carplay130.py cleanup --host 169.254.x.x --yes --purge
```

`--maxfps` accepts 15..60 (default 30) and is passed to the daemon as
`--max-fps`; the value is advertised to the iPhone as `maxFPS` in the AirPlay
`/info` display record. The daemon is patched through all three stages
(v2, alloc4m, maxfps); `check` reports the final maxfps daemon hash.

Connect and unlock the iPhone when the tool waits for `CarPlayStartSession`.
The plugin is installed only after that, so the stock iDrive stays visible
while the phone pairs.

Other password options: `--password-stdin` (first stdin line) or `--password`
(visible in process list/history; avoid). Without a password the tool uses
SSH key/agent authentication. `--host-key-file` pins the head unit's OpenSSH
public key; otherwise the first connection is accepted and stored in
`~/.entrynav-carplay-ssh/known_hosts`.

### Subcommands

| Command | What it does |
|---|---|
| `check` | Local only: validate bundle/decoder, patch the daemon through the maxFPS stage, rewrite the plugin manifest, print hashes. No SSH. |
| `stage` | Upload the final maxfps-patched daemon (staged as `entrynav_carplayd_entrynav.alloc4m`), plugin, shim, helper, manifest and XML to `/tmp/carplay130-sw` and verify checksums. |
| `start` | Refuse if a daemon/plugin exists; add temporary `usb0` IPv6 rules; start the daemon with `--max-fps <--maxfps>`; require `ready mode=usb` and the shim mapped. |
| `wait-session` | Wait for `CarPlayStartSession` in the daemon log (default 300 s). |
| `install-plugin` | Require a running daemon and a started session (or `--force`); copy manifest/XML to the HMI plugin directory; restart HMI; require the plugin mapped. |
| `status` | Read-only summary: daemon, shim, helper, HMI/ceconn, plugin directory, iPhone USB presence, firewall rules, log milestones. |
| `stop` | Stop the daemon by PID and matching helper processes. |
| `cleanup` | Stop daemon; move only our plugin directory away; restart HMI; remove only firewall rules we added; optional `--purge` removes `/tmp/carplay130-sw`. |
| `all` | `stage` -> `start` -> `wait-session` -> `install-plugin`. |

The default remote staging directory is `/tmp/carplay130-sw`; `--remote-dir`
must stay under `/tmp`. `--yes` skips the confirmation prompt. In a
non-interactive shell the tool refuses to continue without `--yes`.

### What it changes and what it does not

- Creates `/tmp/carplay130-sw` (tmpfs; cleared on reboot) and `/tmp/entrynav-rhmi.sock`.
- Adds temporary rules `-A INPUT -i usb0 -j ACCEPT` and
  `-A OUTPUT -o usb0 -j ACCEPT` if missing, and records markers; `cleanup`
  removes only rules it added.
- Installs `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/EntryNavCarPlay.manifest`
  and `CarPlay.xml` pointing at `/tmp/carplay130-sw/libEntryNavCarPlay.so`, then
  restarts `HMI.service`. `cleanup` moves the directory to
  `/tmp/EntryNavCarPlay.disabled.<timestamp>` and restarts HMI again.
- No firmware, coding, `/aufs`, `/opt`, or permanent systemd unit is touched.

### Known issues of the result

The automation reproduces the tested command sequence, not a finished
product. The new decoder generation is offline-validated only; its live test
is pending. In the earlier live run video worked with visible H.264
artifacts, there was no audio, latency was high and sessions frequently
reset/crashed (often correlated with the Blitzer speed-camera app
auto-starting over CarPlay); occasional head-unit reboots were observed
during audio experiments. The result is not persistent across a reboot.

### Verification status of this script

The underlying commands come from the project automation that ran on the test
car on 2026-12-31. This standalone script was validated locally: bundle and
decoder hashes, daemon patching against the real bundle, manifest rewriting,
`sh -n` syntax of every remote script, and the SSH option/askpass assembly
with a fake `ssh`. **It has not yet been run end-to-end against a head unit as
this packaged script.** Treat the first run like the manual test: parked car,
charger connected, backup/recovery path, and check `status`/logs.

For units without root SSH (HUTR=0), this tool does not apply; see the
installer and FLIC notes in [INSTALLER.md](INSTALLER.md) and
[`../exploit/README.md`](../exploit/README.md).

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

The FFmpeg build script downloads FFmpeg 7.1.1 (SHA-256
`733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1`) and
builds without `--enable-gpl` (LGPL-2.1-or-later). Optional variables:
`FFMPEG_MUSL_PREFIX`, `FFMPEG_TARBALL`, `FFMPEG_SRC_DIR`. Shims options:
`CARPLAY_SWDEC_HELPER`, `CARPLAY_SWDEC_HELPER_LOG`, `CARPLAY_SWDEC_THREADS`
(1 or 2), `SWOMX_TRACE`.

### Decoder details

CarPlay sends H.264 High Profile 3.1 with CABAC and 8x8 transforms. The stock
TVMR path of the 130 head unit decodes only Baseline and Main/CAVLC for this
stream and produces black frames (Y=0, UV=127). The software path replaces
the decoder behind the daemon's unchanged OMX calls.

Framed helper protocol (`src/bridgeproto.h`):

- Input record: 24-byte `BridgeInHdr` (magic, type, generation, flags,
  length, sequence) followed by the payload. Type AU carries H.264 bytes;
  type FLUSH is a control record.
- Output record: 32-byte `BridgeOutHdr` (magic, generation, size, flags,
  PTS, sequence, reserved) followed by 576,000 bytes of I420 for 800x480.
- Input records with `flags & 0x10` (`ENDOFFRAME`) are complete access units.
  Records without it are accumulated until the next complete AU. The helper
  still handles fragments.
- No `av_parser`: removes parser lookahead (up to a whole access unit, in one
  trace 27 s) and `used==0` data loss.
- SPS/PPS-only AUs are held and prepended to the next VCL AU; duplicate
  SPS/PPS are not inserted.
- FLUSH drops only partial input and parameter-set staging. The decoder
  reference state is kept, so a flush in the middle of a GOP can continue
  with P-frames.
- Every AU gets `pts = (generation << 32) | seq`. The helper returns the
  generation in the frame header; the shim discards frames from an old
  generation.
- The VCL scan detects IDR (NAL type 5). After send/receive errors the helper
  sets `need_keyframe` and drops non-IDR AUs until the next IDR. Frames with
  `AV_FRAME_FLAG_CORRUPT` or `decode_error_flags` are not emitted.
- `CARPLAY_SWDEC_THREADS` selects 1 or 2 threads (default 2). One thread sets
  `AV_CODEC_FLAG_LOW_DELAY` and emits immediately after a keyframe; two
  threads have more throughput but deliver one frame later.

Shim behavior:

- OMX API: 96-byte port definition, ten input and ten output buffers, 4 MB
  output buffers, I420 (`0x13`), 800x480.
- `BufRec` tracks each buffer's state (`client`/`queued`/`worker`),
  generation and `owned` flag. Duplicate `EmptyThisBuffer`/`FillThisBuffer`
  calls are logged and ignored. `UseBuffer` memory is not wrongly freed.
- FLUSH increments the generation, stops the feeder, waits up to 5 s for
  reader/feeder buffers, collects waiting buffers, sends the FLUSH record,
  returns every buffer at most once through its callback, and then continues.
  The helper is **not** stopped or restarted.
- P0 flush-race fix: only inputs submitted before the generation increment
  belong to the flush. Inputs enqueued while the flush waits (they already
  carry the new generation) remain in the queue for the next helper stream
  and are counted as `kept_in`.
- Feeder null-buffer balancing is handled in the worker loop, and the
  FLUSH-marker write blocks SIGPIPE.
- The reader reads the frame header first and only then asks for an output
  buffer, so old-generation payloads can be dropped without a buffer.
- Repeated helper failures during shutdown (Idle/Loaded/FreeHandle) are no
  longer logged as runtime errors.
- **No automatic helper restart.** If `h264sb` exits unexpectedly, the reader
  currently ends; the helper must be restarted by restarting the daemon.
- Error/bad AU handling no longer ends the process: the helper waits for the
  next IDR, skips corrupt-marked frames and drains cleanly at EOF.

maxFPS daemon patch: the stock 130 daemon accepts only `--max-fps 30` or
`--max-fps 60`. The iPhone honours the `maxFPS` value from the AirPlay
`/info` display record, so a lower value can cap the source rate before the
software decoder. `patch_130_daemon_maxfps.py` replaces the two equality
checks with `sub r2, r3, #15; cmp r2, #45; bhi error`, accepting every
integer from 15 to 60 and storing it unchanged. The default remains 30.
Invalid values print `invalid --max-fps (expected 15 to 60)` and exit 2.
The runtime `--help` text is truncated by an already existing NUL byte in
the usage string before the maxFPS line; the error message is correct.
Static flow: parser -> `cp_daemon_create` (config +0x117c to object +0x11a8)
-> `cp_daemon_start` -> `cp_airplay_build_info_bplist` as `maxFPS`. An
exact `/info` capture with the iPhone is still outstanding.

## Daemon patches

The 130.026.001 CarPlay daemon in the native CarPlay bundle needs three
binary patch scripts before it can drive the test unit's OMX stack and the software
decoder with the configurable maxFPS range. The scripts apply the patches
reproducibly and verify both the input and output SHA-256. They contain no
BMW code: only offsets, expected bytes, replacement bytes and hashes.

The base daemon is **not** included. Obtain the 130.026.001 native CarPlay
bundle from its author/community, verify the original daemon hash below, and
run the patches on your own copy.

### Patches at a glance (three scripts, four changes)

1. **OMX port-definition size 176 -> 96.** The daemon was built against a
   176-byte `OMX_PARAM_PORTDEFINITIONTYPE`; the older `libnvomx` on this unit
   expects 96 bytes. `GetParameter(OMX_IndexParamPortDefinition)` with
   `nSize=176` returns `OMX_ErrorBadParameter` (0x80001005), and the daemon
   exits with `video: backend unavailable (rc=-4)`. Six `mov r3, #176`
   instructions become `mov r3, #96`.
2. **Input buffer clamp 8 -> 10.** Port 0 reports `nBufferCountMin=10`, but
   the daemon clamped `nBufferCountActual` to 8, allocated eight buffers,
   never populated the port and timed out in Loaded -> Idle. The clamp becomes
   10. The daemon's OMX app structure already has room for ten input buffer
   pointers.
3. **4 MB output buffer.** The daemon asked for a 38,016-byte output buffer
   for the first frame, but an 800x480 I420 frame is 576,000 bytes.
   `SetParameter` for a larger `nBufferSize` is accepted but ignored by the
   old `libnvomx`, so the patch redirects the first output-buffer size load
   to a small code cave that requests 4 MB. The cave overwrites the
   `--video-shm` help string, so that option no longer works in the patched
   daemon; the tegra video backend does not use it.
4. **maxFPS.** The stock daemon accepts only `--max-fps 30` or `--max-fps 60`.
   It accepts every integer from 15 to 60 after the patch, stores the value
   unchanged and exports it as `maxFPS` in the AirPlay `/info` record (default
   remains 30). An earlier variant used a `cmp` instruction with a nonzero
   destination register, which is undefined and caused SIGILL in QEMU; the
   corrected patch was checked at the boundaries.

### Hashes

| Stage | SHA-256 |
|---|---|
| Original 130.026.001 daemon `entrynav_carplayd_entrynav` | `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe` |
| After `patch_130_daemon.py` (v2) | `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695` |
| After `patch_130_daemon_alloc4m.py` | `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26` |
| After `patch_130_daemon_maxfps.py` (final, `--max-fps 15..60`) | `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553` |

All three scripts refuse unexpected input bytes or hashes and never modify
the input. Each later script expects the output of the previous one; a script
also accepts its own already-patched output and copies it through. The SSH
installer performs the whole chain automatically and uploads the result
under the staged name `entrynav_carplayd_entrynav.alloc4m`.

### What the patches do not fix

- H.264 High Profile/CABAC/8x8 decoding (use the software decoder path).
- Audio. CarPlay sessions currently have no working audio; the volume binding
  through AudioProcess/HMI A4A focus is still open.
- The IPv6 firewall rule for AirPlay port 7000.
- The HMI plugin, pairing, or session stability.
- Any stock file. Nothing here flashes firmware or modifies the car coding.

## Audio

Status: 2026-12-31 offline analysis, extended by the 2027-01-01 live tests and
the 2027-01-02 best run. The detailed analysis is in [AUDIO.md](AUDIO.md).

### What works (2027-01-02)

- Audible CarPlay audio; the volume knob responds.
- CM build `0x0100`, F4 CreateConnection with real channels, F4
  PhysicalAllocateEvo; AudioRoutingManager links
  `J_a4aP.out_000 -> system:playback_2` and `out_001 -> system:playback_1`.
- The AuxIn `24.0C` replacement and persistent E5 bridge are live-tested.

### Format and sink

- The iPhone audio arrives as encrypted AirPlay RTP LPCM. The daemon
  decrypts it, converts 16-bit big-endian samples to little-endian and passes
  PCM plus the negotiated rate/channel count to the ALSA worker.
- There is **no AAC or Opus** in this path. It is 16-bit stereo LPCM.
- The current JACK/ALSA sink is configured for **44.1 kHz**:
  `JACKS_USE_CMDLINE='jackd ... -r44100 -p512 -n4'`. The A4A client
  outputs are 16-bit signed mono.
- The AirPlay setup decoder can accept several audio format masks (for
  example 44.1 kHz stereo by default and 48 kHz stereo for mask 0x4000). The
  rate the iPhone actually negotiates in a live session is not yet captured;
  capture it during the next car test.
- If the input rate differs from the 44.1 kHz sink (for example a 48 kHz
  source), the daemon resamples with linear 16-bit interpolation and
  saturation, without antialiasing or dithering. That is not a transparent
  conversion; verify it with a known test signal once routing works.
- The ALSA `tee` capture, correctly interpreted as S16_LE stereo at 44.1 kHz,
  contains non-silent audio with RMS about 9240 (~-11 dBFS) and 0.0034 %
  full-scale samples. That indicates rare full-scale peaks rather than
  pervasive clipping, but it does not establish the iPhone source rate or
  resampler transparency.

### Routing: direct Evo path vs AudioProcess focus

- AudioRoutingManager (FBlock 0xF4, instance 1) accepts
  `PhysicalAllocateEvo` as function `0x0107`, op 6, length 5:
  `[handle u16 BE][source u16 BE][edsp command u8]` (live-validated
  2027-01-01; earlier drafts incorrectly said little-endian).
  The old method `0x0100` with op 0, length 1 is rejected; with op 6 and
  length 4, legacy `PhysicalAllocate` returns ErrorAck `0x02`
  ("METHOD NO MORE SUPPORTED") after the source and JACK checks.
- The A4A source service `vmostAuxInUSB` sends eDSP `0x1a` for source 30
  (`A4A_1_Ent_MultiMedia`) and eDSP `0x1c` for source 31
  (`A4A_1_Int_Mix` / `A4A_1_Int_Abs`).
- Deactivation is function `0x0101`, op 6, length 4:
  `[handle u16 BE][source u16 BE]`.
- `J_a4a_mixP` must not be opened alongside `J_a4aP` during this test: the
  manager reported "found more than 2 ports for J_a4a" and aborted. With
  `--audio-alt null`, and once the HMI plugin made the JACK client active, it
  connected the two ports.
- Focus/volume: **no offline-proven, live-capable focus trigger** exists. The
  AudioProcess-DSI interface `AudioManagement.DMMAudioManagement`; in the
  NavEntryController proxy the method IDs 2 = RequestFocus, 4 = MakeAudible,
  3 = ReleaseFocus with payload `[source:i32][sink:i32]`; candidate enum
  values `eSRC_A4A_ENT1=90 (0x5a)` and `eSNK_SPEAKERS=3` (not
  live-validated). Still open: DSI/HB transport, component/service IDs,
  serialization, import parameters, ConnectionIdTable entry, and whether
  RequestFocus/MakeAudible alone reach the A4A source service. The HMI has
  the A4A framework but no plugin audio API. No guessed DSI IDs in code.

### `vmost_bridge` audio options (diagnostic, gated)

**Warning:** the repository's offline-tested tool
(`decoder/tools/vmost_bridge.c`) still writes the earlier little-endian
layout with F4 address 0 and does not register an F4.01 shadow. On the HU this
produced no response / wrong source values. The live-validated layout is
big-endian, address `0xffff`, and needs the F4.01 shadow; see the live
update above. Do not use the old tool for live F4 calls until it is corrected.

The bridge sends no audio message at startup and no longer has a default
audio action. The old positional `audio` argument is accepted only to print a
warning and sends nothing. Every value must be explicit:

```sh
vmost_bridge <inject-fifo|-> <exit-request-file|-> --audio-alloc <source> <edsp-cmd> <handle>
vmost_bridge <inject-fifo|-> <exit-request-file|-> --audio-dealloc <source> <handle>
```

- `source` and `handle`: 0..0xffff; `edsp-cmd`: 0..0x83; decimal or
  0x-prefixed. Only one audio action per invocation.
- The source-service values are source `0x1e` with eDSP `0x1a`, and source
  `0x1f` with eDSP `0x1c`. They are not defaults; pass them explicitly.
- The handle is an opaque caller-chosen in-flight tag and must be unique.
  The real instance-derived handle from `vmostAuxInUSB` is not verified
  live.
- The bridge is a **diagnostic tool**, not a complete audio solution. A
  reboot risk from the daemon's old vMOST auto mode remains; the bridge does
  not make that safe.

Offline proof: 26/26 host tests pass (exact Evo/dealloc bytes, F4 server
model, reply parsing, CLI validation, inert legacy `audio` mode). The ARM
cross-build succeeds. These tests do not prove vmostd routing, the real
AudioRoutingManager I2C/JACK execution, AudioProcess focus/volume binding or
safe live parameters.

### Open items

1. Capture the negotiated audio sample rate and channel count from the
   iPhone's AirPlay SETUP exchange.
2. Verify a known test signal for level, channel balance, clipping and
   resampler transparency after routing works.
3. Confirm the CM table transition `0x0100` -> `0xC7` seen after the
   listening window in the best run; the helper did not process a
   DeAllocate/RemoveConnection while HMI still showed source 55 and JACK ports
   stayed connected.
4. Check the Handling of the CM build's two ResultAcks (`[a5 d0]` and
   `[f0 f5]`; the second is presumably another listener).
5. Decide whether the AudioProcess/DSI focus path is needed at all now that
   sound and the volume knob work with the AuxIn/F4 chain.

## Installer source (earlier route)

```sh
python3 installer/f31_carplay_installer.py
```

`installer/` is the sanitized 0.10.0 source. It needs Python 3.9+ and only
the standard library, but does **not** include the payload binary, Windows
runtimes, direct-coding keys or credentials. The FLIC builder source is under
[`exploit/`](../exploit/) but still needs the stock `vmostAuxInUSB` from your
own unit. Root access must be supplied by the operator. See
[INSTALLER.md](INSTALLER.md); 0.10.0 was field-tested on an unsupported
vehicle, did not install CarPlay there, and has no supported-car acceptance
run. It is not the software-decoder chain.

What the installer did:

- Check the laptop, network adapters and head unit.
- Bring up a direct Ethernet link to the head unit (armrest adapter DUB-E100
  or AX88772B, plus OBD2/ENET for coding).
- Obtain root through SSH (key or root password), a DLT boot race, or the
  experimental FLIC fallback.
- Optionally set HUTR `01` in the head-unit coding through direct UDS
  coding, with backup, readback verification and restore; or guide the user
  through E-SYS manual coding of a local NCD file.
- Upload and start the native `en1_carplay` payload as a systemd service with
  a supervisor and cleanup script, test the service, and roll back on
  failure.

Status: the field test on 2026-12-27 was on a different vehicle that reported
`130.008.003` instead of the supported `130.026.001` / `130.016.001` profiles.
The automatic vehicle check passed only BTLD `00001ABA` and CAFD
`00000DED`, wrote HUTR `01`, and did **not** install CarPlay. The vehicle was
left on HUTR `01` with no restore lock. That run is not acceptance evidence
for a supported car. A supported-car acceptance run, the automatic coding
path, readback verification, coding restore, the second service test and
safety rollback, one-port cable swap, OBD2 ECU reset, DLT boot race and FLIC
path remain unproven on real hardware. The FLIC fallback was only exercised
in emulation with mocked stages and was never run on a real head unit.

### Included files

| Path | Purpose |
|---|---|
| `f31_carplay_installer.py` | Entry point, local HTTP server, browser UI. |
| `core.py` | Network setup, access, preflight, backup, upload, service handling, rollback. |
| `coding.py` | Direct HUTR coding over OBD2/ENET, signature checks, backup/restore. |
| `dlt.py` | DLT injection path to a debug root shell. |
| `flic.py` | FLIC fallback payload preparation interface. |
| `hutr.py` | Local CAFD NCD edit for HUTR `00` -> `01` (E-SYS still writes the car). |
| `obd.py` | OBD2/ENET gateway discovery and read-only F101/F028/OBD reset helpers. |
| `web/index.html` | Single-file UI with embedded fonts, textures and 3D assets. |
| `web/STEPS.md` | UI and step wiring notes. |
| `payload/entry-carplay-supervisor`, `payload/entry-carplay-cleanup`, `payload/entry-carplay.service` | Text service scripts from the earlier route. GPL-3.0-only, derived from `entry-carplay`. |
| `windows/askpass.c` | Source of the Windows `SSH_ASKPASS` helper. |
| `Start-*.sh`, `.command`, `.cmd` | Launchers. |

### Intentionally missing

- The compiled `en1_carplay` payload, `payload/manifest.json` and the
  head-unit SSH host public key. Without the manifest the install step
  refuses to start; without the payload there is nothing to install. The
  manifest and binary can be rebuilt from `carplay-en1/` plus upstream
  `entry-carplay` and the project toolchain, but that is not done here.
- Direct coding keys. The source expects them in the file named by
  `F31_CODING_KEYS` or in `coding_keys.json` next to `coding.py`; no keys are
  included and the automatic coding path is unavailable without them.
- Passwords and password hashes. The original source embedded the verified
  head-unit root password and its DES shadow hash for automatic login. Both
  are removed. The operator must enter the root password in the UI or set
  `ENTRYNAV_ROOT_PASSWORD`; `ENTRYNAV_ROOT_HASH` is optional and only lets
  the read-only preflight compare the unit's shadow hash.
- DLT temporary credentials. `dlt.py` originally embedded a temporary root
  password and hash used during the DLT injection. Both are removed. The DLT
  path now requires `ENTRYNAV_DLT_TEMP_PASSWORD` and
  `ENTRYNAV_DLT_TEMP_HASH`; without them it refuses to start.
- The stock target ELF for the FLIC builder (`vmostAuxInUSB`). The builder
  and FLIC sources are in `exploit/` (including vendored pyelftools and
  typing_extensions); `flic.py` finds
  `../exploit/flic_stock/build_usb_payload.py`, but a payload build still
  needs `vmostAuxInUSB` from your own unit. Pass it with
  `F31_FLIC_BUILDER_ARGS="--main /path/to/vmostAuxInUSB"`.
- FLIC test harnesses, evidence and the recovery public key from the original
  package.
- Bundled Windows runtimes (portable Python embeddable, Win32-OpenSSH ZIP)
  and the compiled `askpass.exe`. Only `windows/askpass.c` is included.
- Unit tests, the release bundle builder (`build_bundle.py`), the project
  knowledge base and the third-party documentation snapshots.

### Running the source

```sh
cd installer
python3 f31_carplay_installer.py
```

The UI listens on `http://127.0.0.1:8765/` by default and opens a browser.
Useful options: `--version`, `--demo`, `--no-browser`, `--port N`,
`--data-dir DIR`, `--host ADDR`, `--lan` (binds all interfaces and requires a
token), `--hu-ip IP`, `--ssh-port N`, `--payload-dir DIR`, `--docs-dir DIR`.
Keep the default localhost binding unless you understand the risk of exposing
a root-capable installer on a network. `--demo` runs the UI flow without
touching a car. Without the payload, manifest, coding keys, operator-supplied
credentials or the stock `vmostAuxInUSB` ELF, the real install, coding and
FLIC actions cannot complete. That is expected in this sanitized source tree.

### Environment variables for operator-supplied material

| Variable | Used by | Meaning |
|---|---|---|
| `ENTRYNAV_ROOT_PASSWORD` | `core.py` | Optional head-unit root password for unattended login. Never stored in the repository. |
| `ENTRYNAV_ROOT_HASH` | `core.py` | Optional expected root shadow hash for the preflight check only. |
| `ENTRYNAV_DLT_TEMP_PASSWORD` | `dlt.py` | Temporary root password the DLT path writes/logs in with. |
| `ENTRYNAV_DLT_TEMP_HASH` | `dlt.py` | Matching shadow hash for the DLT path. |
| `F31_CODING_KEYS` | `coding.py` | Path to the JSON file with the RSA coding keys (`l3`, `ncd`). |
| `F31_FLIC_BUILDER` | `flic.py` | Optional path to a FLIC payload builder. |
| `F31_FLIC_BUILDER_ARGS` | `flic.py` | Extra builder arguments for bench work. |
| `F31_FLIC_FILENAME` | `flic.py` | Override the payload filename (default `p.mp4`). |

### Safety and limits

The installer can write vehicle coding, overwrite the CarPlay service path
and install its own SSH key on the head unit. Only run it on a unit you own
or are explicitly authorized to service, with the car parked, a charger
connected, backups made and a tested recovery route. The original README
required a charging voltage gate, a coding backup and a restore path; those
guards remain in the source where present, but the sanitized tree cannot be
validated end to end without the missing material.

## carplay-en1

EntryNav1 hardware layer for the upstream `entry-carplay` core. The upstream
core is **not** vendored here; fetch it from
<https://github.com/deathwalker80/entry-carplay> (GPL-3.0-only). This tree
was built against a December 2026 snapshot of that project.

| Upstream EntryEvo | EntryNav1 here |
|---|---|
| `cp_display_evo.c` (libxsvideo, omapdrm, LayerManagerControl) | `src/en1_display.c`: `gst-launch-0.10` child, `fdsrc ! video/x-h264,stream-format=byte-stream,alignment=au ! nv_omx_h264dec ! nv_gl_eglimagesink`, screen size from `/sys/class/graphics/fb0` |
| `cp_touch_evo.c` (UDP 30567) | `src/en1_touch.c`: evdev `/dev/input/event*`, ABS_X/Y + BTN_TOUCH or ABS_MT_*, EVIOCGRAB, same HID report |
| `cp_knob_evo.c` (socket `/var/run` or `/tmp`) | `src/cp_knob_evo.c`: also `/run/vmost_sockstream` (EntryNav1 vmostd.socket). Modified copy of the upstream file (Copyright (C) 2026 DeathWalkeR, GPL-3.0-only). |
| `cp_alsa_evo.c` | unchanged upstream; EntryNav1 PCMs such as `dev_a4a` (out) and `dev_mic` (in) |
| `cp_source_evo.c` | unchanged upstream; needs the vMOST socket and `vmostFblockRegister` |

Build:

```sh
git clone https://github.com/deathwalker80/entry-carplay ../references/upstream-entry-carplay
make -C ../references/upstream-entry-carplay deps
make && make check        # ARM hard float, glibc <= 2.15 symbols
make test                 # host test of the display-size parser and touch axis scaling
```

The Makefile expects the upstream tree at
`../references/upstream-entry-carplay` (relative to this directory), or pass
another path with `make U=/path/to/entry-carplay`. Upstream's `make deps` /
`make` must work first; it fetches lwIP, Monocypher and Mbed TLS at pinned
versions (not included here). `ZIG` defaults to `python3 -m ziglang`.
`MCPU` defaults to `cortex_a9-neon`, which in Zig means Cortex-A9 **without**
NEON. Builds with NEON crashed on the test unit's Cortex-A9; keep NEON
disabled. Environment overrides: `EN1_GST_LAUNCH`,
`EN1_DISPLAY_PIPELINE`, `EN1_FB0`, `EN1_TOUCH_GRAB=0`.

Status: this is **not** the chain that produced the working video reported in
the top-level README. It is included as the source of the native
`en1_carplay` payload used by the earlier 0.10.0 installer. Builds and host
tests pass; the replacement display/touch code was exercised on the test unit
only partially. The shipped payload had been built with NEON and crashed with
`undefined instruction` at `mbedtls_ctr_drbg_seed` (`vmov.i32 q8`). A
NEON-free build passed the Apple authentication coprocessor probe (chip
version 0x03, protocol 2.0). The display pipeline needed complete H.264 caps
(width/height/framerate) and a small fdsrc blocksize (4096) before a test
clip reached EOS. Physical visibility of that clip was **not** established:
the backlight was off during the test and the clip was not retested
afterwards. `EntryCarPlayDW` is an EntryNav2 HMI plugin and not a drop-in
EntryNav1 fix. Audio routing and the vMOST controller protocol on this
generation are unverified in this route.

## FLIC / HUTR=0 stock-path exploit

`exploit/` holds the project's FLIC media-parser exploit chain for an
EntryNav1 unit starting with HUTR=0 (no DLT/hybrid path, no root SSH). It is
the backend used by the 0.10.0 installer's experimental USB-stick fallback
(`installer/flic.py`). It is **not** needed for the normal working video
chain when root SSH is already available. This path has **never been run on
real hardware**; all results in the project were emulated (qemu-arm-static)
or mocked. Treat it as research code.

What it exploits:

- Stock GStreamer 0.10.31 `flxdec` (CVE-2016-9634 family) processes the
  crafted FLIC stream, giving an out-of-bounds write in the media process.
- The `w1-cmd` builder stores a shell command in writable main-binary memory
  and routes it through a fixed pointer gadget into an armed
  `g_uri_unescape_string` PLT slot; a dynamic resolver calls `system()`
  without needing a libc base.
- `bootstrap.sh` escalates from the media user through `psmd`'s unchecked
  `CreateNewUser` D-Bus command construction, or runs the root stage directly
  if already UID 0.
- `root_stage.sh` / `root_stage_car26.sh` install the installer's SSH public
  key, start sshd, enable the USB Ethernet modules and add SSH firewall rules
  for the recovery network.

Files:

| Path | Purpose |
|---|---|
| `flic_poc.py` | Minimal FLIC PoC generator for the decoder out-of-bounds write. |
| `flic_stock/flic_stock.py` | FLIC payload generator: `abs-write`, `hijack`, resolver/W1 modes. |
| `flic_stock/build_usb_payload.py` | USB payload builder used by the installer (`auto` = W1 `w1-cmd`). |
| `flic_stock/bootstrap.sh` | Media-user bootstrap; runs the root stage. |
| `flic_stock/root_stage.sh` | Root stage for a HUTR=0 plain unit. |
| `flic_stock/root_stage_car26.sh` | Root stage adapted for a 130.026.001 car with hybrid eth0/DLT. |
| `flic_stock/_vendor/` | pyelftools 0.33 (public domain / bundled construct license) and typing_extensions 4.16.0 (PSF-2.0), with license texts. |

No stock binaries, extracted firmware, evidence logs, test harnesses or
recovery private keys are included. The stock `vmostAuxInUSB` ELF, which the
builder analyses for its W1 mode, is **not** in this repository; extract it
from your own unit or pass your own copy with `--main`.

Building a payload:

```sh
python3 exploit/flic_stock/build_usb_payload.py --help

python3 exploit/flic_stock/build_usb_payload.py \
  --out /tmp/p.mp4 \
  --pubkey-file /path/to/installer_id_rsa.pub \
  --main /path/to/your/vmostAuxInUSB \
  --filename p.mp4
```

The builder normally looks for `vmostAuxInUSB` beside the script or in the
project's `extract/` tree; neither is shipped. Without `--main` (and without
that stock file), payload generation stops with an error. The installer's
`flic.py` calls this builder and can be given the same argument through
`F31_FLIC_BUILDER_ARGS="--main /path/to/vmostAuxInUSB"`.

A FLIC payload only works if the unit indexes and plays the media file from
the USB stick. The project's notes: use a FAT32 stick, name the file
`p.mp4`, place it at the root and play it from Directory/Folder or Music; the
file must be larger than 4096 bytes. The trigger is the second play (or the
automatic replay at end of file). This is untested on hardware.

Status and limits:

- **No hardware validation.** FLIC was exercised only in emulation and with
  mocked root commands. Real `psmd`/D-Bus policy, OpenSSH, iptables, udev,
  media indexing, playback, the adapter swap and CarPlay remain unproven.
- The static target-chain analysis found 465 PLT entries with only a small
  scratch area; any unresolved PLT slot before the target can abort the
  media process.
- The HUTR byte is not read by this path. The USB media route goes through
  `vmostAuxInUSB` (user `media`); the CD route `vmostMMP` runs as root but
  is not the owner route.
- No CarPlay display, audio or input function is part of this payload.
- A failed exploit can crash head-unit processes; only run it on hardware
  you own or are explicitly authorized to service, with a recovery plan.

## Bundle scripts (reference)

`bundle/` contains four shell scripts from the third-party EntryNav1
native-CarPlay deployment bundle for the 130.026.001 ARMv7 daemon. They carry
an explicit `SPDX-License-Identifier: Apache-2.0` header, so they are
reproduced unmodified under the Apache License 2.0 (full text in
`third_party/Apache-2.0.txt`). No copyright holder is named in the files.

- `install.sh` - offline installer for the bundle layout
- `preflight-check.sh` - read-only pre-checks
- `uninstall.sh` - rollback / uninstall
- `carplay-start.sh` - daemon launcher

The rest of that bundle is **not** included: the `entrynav_carplayd_entrynav`
and `libEntryNavCarPlay.so` binaries, `EntryNavCarPlay.manifest`,
`CarPlay.xml`, systemd units, `ceconn-custom.conf.tmpl` and the install
READMEs have no explicit license header in the copy examined, so their
redistribution terms were not verified. These scripts target
`/aufs/kisu/entrynav_carplay` and a package layout that the 130.026.001 test
car does not provide for writes: `/aufs/kisu` is read-only on that unit. The
working test-car route stages the files under `/tmp/carplay130-sw`. The
bundle scripts are reference for the daemon's expected layout and
install/rollback steps, not the recommended route for the 26er car.

## Test status

Status date: 2027-01-02 (CET). Test vehicle: BMW F31 LCI 2018, EntryNav1
(`HU_ENTRYNAV`), SW `130.026.001`, 800x480 display, root SSH. Only this one
vehicle was used for live tests. Full detail: [TEST-STATUS.md](TEST-STATUS.md).

### Current live status (2027-01-02, best run so far)

Audio, a reacting volume knob, a moving CarPlay picture and working iDrive
menu input were demonstrated together on the F31. The reference
configuration is maxFPS 15, two decoder threads, ALSA/JACK audio, CM build
`0x0100` with the live-tested AuxIn 24.0C replacement plus its F4 chain,
and RHMI proxy with the persistent E5 controller bridge. The daemon decoded
858 frames; CM/F4 returned real channels `f0..f3`; JACK linked
`J_a4aP.out_000 -> system:playback_2` and `out_001 -> playback_1`. X-root
screenshots taken before, immediately after and late in the run all changed
substantially; the visible selection moved and the playing track's progress
advanced. The user confirmed sound and volume response and rated fluidity
as not completely smooth but by far the best attempt so far.

Evidence: [LIVE-CARPLAY-2027-01-02-BEST-RUN.md](../research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md).

### Live status (new decoder generation, 2027-01-01, historical)

The final framed helper, including the P0 flush-race fix, was tested live on
the F31 for about 45 minutes in several sessions. MFi/AirPlay,
`CarPlayStartSession`, the HMI plugin and live video worked; pairing state
survived daemon restarts in that boot. The input workaround (`rhmi_proxy`
plus `vmost_bridge`, because `vmost-mode none` was used) was required: without
it the picture was visible but the iDrive controls did not reach the daemon.

| Setting | Result |
|---|---|
| maxFPS 20, 2 threads, audio null | clean picture and working input; not fluid enough for animations; only usable video setting |
| maxFPS 25, 2 threads | user-visible artifacts, stuttering/backlog up to 17 frames |
| maxFPS 30, 2 threads | clean picture but decoder backlog up to 19 frames (~0.6 s at 30 fps) |
| maxFPS 30, 3 threads | no initial picture; helper produced no outputs at first |
| maxFPS 20, 1 thread | severe reference-picture errors and artifacts |

No head-unit reboot and no session reset were observed during this single
session; the Blitzer speed-camera trigger and long-term stability were not
re-tested. The protocol/display latency was not measured end-to-end.

A follow-up evening audio test established that the F4 service payloads are
big-endian. The earlier `ErrorAck 0x09` came from a little-endian test payload
(source 30 encoded as `0x1e00`), not from a missing source. With BE bytes,
legacy `PhysicalAllocate` returned ErrorAck `0x02` (source 30 known, JACK
connected); `PhysicalAllocateEvo` returned `ResultAck` and the manager
allocated source 30. With `--audio-alt null` and the HMI plugin active (so the
JACK client was active), the AudioRoutingManager connected the ports. No
sound was audible and the volume knob did not respond. The first
ConnectionMaster probes used `0x0088` ff., which are RSE_USB connections and
returned Error 0x07. The real A4A connection `0x0100` is accepted and
processed for about 11 s, then ends with ErrorAck `0x20` (info `0xC3`); the
table stays `0x0084`/`0x0085`. DLT shows the cause at AuxIn `24.0C`
(`vmostAuxInUSB`): `Allocate received before device ready`. Stock then uses
F4.01.103 CreateConnection for the real channels and F4.01.107
PhysicalAllocateEvo on CM SourceActivity. A replacement source implementing
this chain is built and host-tested; it was then live-tested on 2027-01-02.
With the ALSA audio backend active and the HMI plugin installed, the tester
also reported severe video artifacts at 20 fps/2 and 15 fps/2; the clean
20 fps/2 result was with audio backend `null`.

### Earlier live run, older decoder build

The earlier live test used an older software decoder. It produced visible
CarPlay video with the 130 HMI plugin, but with visible H.264 artifacts, no
audio, high latency and frequent session resets/crashes. Resets were often
correlated with the Blitzer speed-camera app auto-starting over CarPlay; the
cause is not isolated. Occasional head-unit reboots were observed during
audio experiments.

### Offline verification (2026-12-31)

| Check | Result |
|---|---|
| `h264sb` host test groups (protocol, fragmentation, flush/generation, errors, threads, EOF, config staging, protocol errors) | **9/9 PASS** |
| Shim host self-test with deterministic fake helper | **4/4 PASS**: input dedupe, output dedupe, flush keeps helper and discards old generations, flush-race (input submitted during flush stays queued, `kept_in=1`, frame gen=1) |
| Shim + `h264sb`, QEMU (Cortex-A15, 800x480, 60 frames) | **60/60 frames**, all 60 FNV hashes identical to the validated baseline |
| QEMU flush / mid-GOP test | one helper process; 24/24 inputs returned; 10 zero-length outputs; 10 frames before flush; P-frames mid-GOP continue after flush; IDR restart after a second flush with identical hash |
| maxFPS parser, QEMU (ARM Linux) | 15/20/25/30/60 -> exit 0; 10/14/61 -> `invalid --max-fps (expected 15 to 60)`, exit 2 |
| Audio bridge, host | **26/26 PASS**: exact Evo/dealloc bytes, F4 server model, reply parsing, CLI validation, legacy `audio` mode sends nothing |
| Audio bridge, ARM | cross-build succeeds (hash `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b`) |

The QEMU runs use an Alpine ARMv7 kernel, `qemu-system-arm -M virt -cpu
cortex-a15` and a static direct link of shim and client. They do not replace
a test of the dynamically loaded glibc `libnvomx.so`, the real iPhone stream
or the HMI/GLES load. Logs and evidence remain private. Note: the offline
audio-bridge model and the repository's `decoder/tools/vmost_bridge.c` still
use the earlier little-endian F4 layout (address 0); the 2027-01-01 live test
shows big-endian payloads, address 0xffff and an F4.01 shadow are required.

### Daemon patches

- Original bundle daemon `43546736...` -> v2 `0d96b2c8...` -> alloc4m
  `d3a67768...` -> maxFPS `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
- Each script verifies its input and output hashes and never modifies the
  input. The maxFPS step was tested in QEMU for the accepted and rejected
  boundary values.

### Publication-time checks (this repository)

- FFmpeg 7.1.1 ARMv7/musl build script plus `build_h264sb.sh` rebuilds
  `h264sb` byte-identically (`651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`).
- A fresh `libnvomx.so` rebuild differs from the tested binary
  (`879bcc399d...`) only in debug information; all allocated, executable and
  writable ELF sections were byte-identical. Use
  `--allow-unverified-decoder` for a local rebuild.
- `ssh-install/carplay130.py` was exercised end-to-end against a simulated
  SSH remote (upload, three-stage daemon patch, start with `--maxfps`,
  session wait, plugin install, status, cleanup) and its remote scripts
  passed `sh -n`. **It has not been run end-to-end against a real head unit
  as this packaged script**; the underlying command sequence comes from the
  2026-12-31 project automation and the offline commands above.

### Not verified / open

- **Live performance and stability:** the new decoder pair has run live
  (2027-01-01) at 20 fps/2 threads, but not fluently. No stable 25/30 fps
  setting exists; the P0 fix's effect on long-term reset behaviour and the
  Blitzer trigger have not been re-tested, and end-to-end display latency is
  still unmeasured.
- **Audio and volume:** resolved for the 2027-01-02 best run (audible sound,
  working volume knob) with the AuxIn replacement and F4 chain; see above.
  Still open: the CM table transition `0x0100` -> `0xC7`, the second CM
  ResultAck, and whether any DSI focus work is needed at all.
- **Open shim/helper residual risks (not fixed):** helper auto-restart;
  callbacks on Stop/Idle; 5-second timeout recovery; missing multi-AU
  splitting; 0-byte ENDOFFRAME records; SPS/PPS staging; non-IDR sync after
  flush; missing command mutex.
- **Session stability and latency:** one 45-minute live session with the new
  decoder showed no reset/reboot, but latency and animation smoothness are
  still unsatisfactory and long-term stability is unproven.
- **Head-unit reboot risk** with the daemon's vMOST auto mode remains.
- **Persistence:** the chain lives in `/tmp`; no service unit or permanent
  firewall rule is installed.
- **Display formats:** only 800x480 I420; no runtime format change.
- **Other phones / SW versions / screen sizes / long sessions:** untested.
- **Installer 0.10.0 and FLIC/HUTR=0 routes:** still unproven on a supported
  car and never run on real hardware respectively.
- **Native `carplay-en1` route:** not run end-to-end on a head unit.

## License and notices

GPL-3.0-only. The entry-carplay core and its EntryNav1 hardware-layer
derivatives are GPL-3.0-only, so the combined work uses the same license.
The full text is in [LICENSE](../LICENSE); third-party notices are in
[NOTICE.md](../NOTICE.md).

- Upstream `entry-carplay`: <https://github.com/deathwalker80/entry-carplay>,
  GPL-3.0-only; a port of `nbt_carplay` by Valentin Radu
  (<https://github.com/JayJay3071/nbt-android-auto>, commit
  `6c06f9e320107a43d0cafb19fa23b89ce36d6959`), with the EntryEvo port by
  DeathWalkeR. The upstream core is not vendored. The upstream `hmiapp/` is
  PolyForm Noncommercial 1.0.0 and is not included.
- `carplay-en1/src/cp_knob_evo.c` is a modified copy of an upstream file
  (Copyright (C) 2026 DeathWalkeR, GPL-3.0-only).
- `installer/payload/entry-carplay-{supervisor,cleanup,service}` are modified
  forks of the upstream scripts (GPL-3.0-only).
- Installer Python sources and web UI were written for this project, published
  under GPL-3.0-only. The installer web UI embeds "2014 BMW 3 Series (F31)"
  by DisneyCars (CC BY 4.0) and Roboto/Inter fonts (SIL OFL 1.1).
- `decoder/src/*` and `decoder/tools/*` were written for this project. They
  build against FFmpeg 7.1.1 (LGPL-2.1-or-later by default, no
  `--enable-gpl`), Zig (compiler) and mbedTLS/lwIP via the upstream build
  where applicable.
- `exploit/flic_stock/_vendor` contains pyelftools 0.33 and
  typing_extensions 4.16.0 with their license texts.
- `bundle/` scripts are Apache-2.0 (see `third_party/Apache-2.0.txt`).
- `research/` is a curated, sanitized archive; see
  `research/SANITIZATION.md`, `research/EXCLUSIONS.md` and
  `research/MANIFEST.tsv`.

This project is not affiliated with or endorsed by Apple Inc. or BMW AG.
Apple, CarPlay and iPhone are trademarks of Apple Inc.; BMW and MINI are
trademarks of BMW AG.

## Repository history and status dates

| Date | Event |
|---|---|
| 2026-12-23 | Research knowledge base snapshot (ALLES, findings DB). |
| 2026-12-24 to 2026-12-26 | Hardware/access research, FLIC exploitation in emulation, root SSH paths. |
| 2026-12-27 | Installer 0.10.0 field test on an unsupported 130.008.003 vehicle (no CarPlay). |
| 2026-12-28 | Low-risk test plan, findings DB 2026-12-28. |
| 2026-12-30/31 | Software decoder bootstrap, offline validation, ssh-install. |
| 2027-01-01 | First live test of the framed decoder generation; F4 big-endian discovery; audio tests. |
| 2027-01-02 | Best live run: audio + volume + picture + input; this documentation. |

For the complete chronological record see [TEST-STATUS.md](TEST-STATUS.md),
the reports under [`../research/reports/`](../research/reports/) and the
findings database [`../research/knowledge/FINDINGS-DB-2026-12-28.md`](../research/knowledge/FINDINGS-DB-2026-12-28.md).
