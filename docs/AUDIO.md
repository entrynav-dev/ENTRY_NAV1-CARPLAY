# Audio: what is known, what is open

Status: 2026-12-31, offline analysis. No live car result is claimed here.

## Format and sink

- The iPhone audio arrives as encrypted AirPlay RTP LPCM. The daemon
  decrypts it, converts 16-bit big-endian samples to little-endian and passes
  PCM plus the negotiated rate/channel count to the ALSA worker.
- There is **no AAC or Opus** in this path. It is 16-bit stereo LPCM.
- The current JACK/ALSA sink is configured for **44.1 kHz**:
  `JACKS_USE_CMDLINE='jackd ... -r44100 -p512 -n4'`. The A4A client outputs
  are 16-bit signed mono.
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
  resampler transparency. Earlier RMS figures computed from a byte-swapped
  interpretation are wrong and must not be used.

## Routing: direct Evo path vs AudioProcess focus

From the firmware analysis:

- AudioRoutingManager (FBlock 0xF4, instance 1) accepts
  `PhysicalAllocateEvo` as function `0x0107`, op 6, length 5:
  `[handle u16 LE][source u16 LE][edsp command u8]`.
  The old call used function `0x0100`, op 0, length 1 and is rejected
  (ErrorAck 0x0b or 0x02 "METHOD NO MORE SUPPORTED").
- The A4A source service `vmostAuxInUSB` sends eDSP `0x1a` for source 30
  (`A4A_1_Ent_MultiMedia`) and eDSP `0x1c` for source 31
  (`A4A_1_Int_Mix` / `A4A_1_Int_Abs`).
- Deactivation is function `0x0101`, op 6, length 4:
  `[handle u16 LE][source u16 LE]`.
- A direct Evo call can switch the physical source, but it does **not**
  establish the volume binding. Volume is bound through the AudioProcess /
  HMI A4A focus path (DSI).

## Focus/volume: final assessment (2026-12-31)

- **No offline-proven, live-capable focus trigger** exists. No focus helper
  was built, and no head-unit change was made.
- What is identified from the analysis: the AudioProcess-DSI interface
  `AudioManagement.DMMAudioManagement`; in the NavEntryController proxy the
  method IDs 2 = RequestFocus, 4 = MakeAudible, 3 = ReleaseFocus with payload
  `[source:i32][sink:i32]`; candidate enum values `eSRC_A4A_ENT1=90 (0x5a)`
  and `eSNK_SPEAKERS=3`. The candidate IDs come from enum tables and are
  **not live-validated**.
- Still open: DSI/HB transport, component/service IDs, serialization,
  meaning of the import parameters, the ConnectionIdTable entry, and whether
  RequestFocus/MakeAudible alone reach the A4A source service.
- The HMI contains the A4A framework, but there is **no audio API for
  plugins**; `applicationType="Multimedia"` alone does not trigger A4A focus.
  vMOST CreateConnection/Bind/Volume without AudioProcess is not proven.
- The direct Evo bridge remains a physical diagnostic path. Automatic test
  order: explicit Evo, then check sound and the volume knob; if no binding
  appears, passive DSI traffic tracing with the existing focus caller, then
  a mock DSI client. No guessed DSI IDs in code.
- **No claim is made that the volume solution is finished.**

## `vmost_bridge` audio options (diagnostic, gated)

The bridge sends no audio message at startup and no longer has a default
audio action. The old positional `audio` argument is accepted only to print
a warning and sends nothing. Every value must be explicit:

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

## Open items for the next live test

1. Capture the negotiated audio sample rate and channel count from the
   iPhone's AirPlay SETUP exchange.
2. Verify whether the direct Evo allocation reaches the speakers; if not,
   build the AudioProcess/A4A focus path. The volume-focus question is still
   open and is not settled by the bridge tests.
3. Verify the physical volume control and the vehicle volume UI during
   CarPlay. If they do not react, focus/remote-app integration is still
   missing.
4. Only after routing works, capture output again with a known test signal
   and verify level, channel balance, clipping and resampler transparency.
