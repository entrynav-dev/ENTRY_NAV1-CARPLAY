# Test status: what is verified and what is not

Status date: 2027-01-02 (CET). Test vehicle: BMW F31 LCI 2018, EntryNav1
(`HU_ENTRYNAV`), SW `130.026.001`, 800x480 display, root SSH. Only this one
vehicle was used for live tests.

## Current live status (2027-01-02, best run so far)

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

The full evidence and open points (latency, a CM table transition from
`0x0100` to `0xC7`, HMI auto-connect menu) are in
[LIVE-CARPLAY-2027-01-02-BEST-RUN.md](../research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md).
The sections below preserve the earlier 2027-01-01 findings; their
statements that audio/volume are unsolved or that the replacement was not
live-tested are superseded.

## Live status (new decoder generation, 2027-01-01)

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
re-tested. The protocol/display latency was not measured end-to-end; trace
backlog and order-latency values are shim-level approximations.

A follow-up evening audio test established that the F4 service payloads are
big-endian. The earlier `ErrorAck 0x09` came from a little-endian test payload
(source 30 encoded as `0x1e00`), not from a missing source. With BE bytes,
legacy `PhysicalAllocate` returned ErrorAck `0x02` (source 30 known, JACK
connected); `PhysicalAllocateEvo` returned `ResultAck` and the manager
allocated source 30. With `--audio-alt null` and the HMI plugin active (so the
JACK client was active), the AudioRoutingManager connected
`J_a4aP.out_000 -> system:playback_2` and `out_001 -> system:playback_1`.
No sound was audible and the volume knob did not respond. The first
ConnectionMaster probes used `0x0088` ff., which are RSE_USB connections and
returned Error 0x07. The real A4A connection `0x0100` is accepted and
processed for about 11 s, then ends with ErrorAck `0x20` (info `0xC3`); the
table stays `0x0084`/`0x0085`. DLT shows the cause at AuxIn `24.0C`
(`vmostAuxInUSB`): `Allocate received before device ready`. The same occurs
without a prior Evo allocation. Stock then uses F4.01.103 CreateConnection
for the real channels and F4.01.107 PhysicalAllocateEvo on CM SourceActivity.
A replacement source implementing this chain is built and host-tested; it has
not been live-tested.
Audio and volume therefore remain unsolved. With the ALSA audio backend
active and the HMI plugin installed, the tester also reported severe video
artifacts at 20 fps/2 and 15 fps/2; the clean 20 fps/2 result was with audio
backend `null`.

Audio and connection details:
[research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md);
external research:
[research/knowledge/AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](../research/knowledge/AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md).

## Earlier live run, older decoder build

The earlier live test used an older software decoder. It produced visible
CarPlay video with the 130 HMI plugin, but with visible H.264 artifacts, no
audio, high latency and frequent session resets/crashes. Resets were often
correlated with the Blitzer speed-camera app auto-starting over CarPlay; the
cause is not isolated. Occasional head-unit reboots were observed during
audio experiments. The 2027-01-01 session above is the first live re-test of
the new decoder generation; the Blitzer correlation was not deliberately
re-tested there.

## Offline verification (new decoder generation, 2026-12-31)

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
The host model and tool need that correction.

## Daemon patches

- Original bundle daemon `43546736...` -> v2 `0d96b2c8...` ->
  alloc4m `d3a67768...` -> maxFPS `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
- Each script verifies its input and output hashes and never modifies the
  input. The maxFPS step was tested in QEMU for the accepted and rejected
  boundary values.

## Publication-time checks (this repository)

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

## Not verified / open

- **Live performance and stability:** the new decoder pair has now run live
  (2027-01-01) at 20 fps/2 threads, but not fluently. No stable 25/30 fps
  setting exists; the P0 fix's effect on long-term reset behaviour and the
  Blitzer trigger have not been re-tested, and end-to-end display latency is
  still unmeasured.
- **Audio and volume:** still no working CarPlay audio. Evo and JACK links now
  work live with the BE-corrected protocol, but no sound or volume response
  was obtained. The CM A4A build `0x0100` currently fails at AuxIn `24.0C`
  because no ready USB/A4A device is reported; stock then uses F4
  CreateConnection and Evo. A replacement source is implemented and
  offline-tested but not yet live-tested. Source rate, channel count,
  resampling behaviour and
  physical volume binding remain unmeasured live. No focus helper exists; DSI
  focus is a fallback if sound or volume still fail after the complete
  AuxIn/F4/CM chain. The AudioProcess-DSI candidates and open items are listed
  in [AUDIO.md](AUDIO.md) and the audio test note.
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
