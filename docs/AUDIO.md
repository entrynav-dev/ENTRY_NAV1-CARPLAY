# Audio: what is known, what is open

Status: 2026-12-31 offline analysis, extended by the 2027-01-01 live tests.
The section below records the pre-live offline model; see the live update
immediately after it and the detailed audio test note.

## Live update 2027-01-01 (evening)

- F4 service payloads are **big-endian**. The older little-endian bridge
  payloads produced `ErrorAck 0x09` only because source 30 was encoded as
  `0x1e00`; this is not evidence of a missing source. The offline model and
  the repository's `decoder/tools/vmost_bridge.c` still use the old
  little-endian layout and address 0; they need correction before live use.
- With BE bytes, legacy `PhysicalAllocate` returned ErrorAck `0x02` (source 30
  known, JACK connected), and `PhysicalAllocateEvo` returned `ResultAck`; the
  AudioRoutingManager allocated source 30 (`A4A_1_Ent_MultiMedia`).
- `J_a4a_mixP` must not be opened alongside `J_a4aP` during this test: the
  manager reported "found more than 2 ports for J_a4a" and aborted. With
  `--audio-alt null`, and once the HMI plugin made the JACK client active, it
  connected `J_a4aP.out_000 -> system:playback_2` and
  `out_001 -> system:playback_1`.
- No sound was audible and the volume knob did not respond. The first
  ConnectionMaster (`FBlock 0x03`) probes targeted `0x0088`/`0x008C`/`0x008D`;
  those are RSE_USB connections and returned ErrorAck `0x07`. The true A4A
  connection `0x0100` is accepted and processed for about 11 s, then returns
  ErrorAck `0x20` (info `0xC3`); the table stays `0x0084`/`0x0085`. DLT shows
  AuxIn `24.0C` (`vmostAuxInUSB`) logging "Allocate received before device
  ready"; the same happens without a prior Evo allocation.
- Stock `vmostAuxInUSB`, on a CM Allocate for source 3, sends F4.01.103
  CreateConnection and forwards the returned channel stream to the CM; on CM
  SourceActivity it sends F4.01.107 PhysicalAllocateEvo. Its device state
  requires a ready Apple or AndroidA4A USB device; the iPhone in CarPlay mode
  is not classified as Apple. A replacement source reproducing the AuxIn/F4
  sequence is implemented and host-tested, but not yet live-tested. DSI focus
  is a fallback if sound or volume still fail after that chain. The detailed
  log and open questions are in
  [research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](../research/knowledge/LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).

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
- A direct Evo call switches the physical source: live it allocated source 30
  and, after the JACK client was active, connected the two JACK ports. It did
  **not** yet produce audible sound or a working volume knob. Volume is
  expected to require either a valid active high-sync route or the AudioProcess
  / HMI A4A focus path (DSI); this is not finally resolved.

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

**Warning:** the repository's offline-tested tool (`decoder/tools/vmost_bridge.c`)
still writes the earlier little-endian layout with F4 address 0 and does not
register an F4.01 shadow. On the HU this produced no response / wrong source
values. The live-validated layout is big-endian, address `0xffff`, and needs
the F4.01 shadow; see the live update above. Do not use the old tool for live
F4 calls until it is corrected.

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
2. Evo allocation and JACK links are live-verified, but no sound is audible.
   The CM A4A build `0x0100` fails at AuxIn `24.0C` because no ready USB/A4A
   device is reported. Replace that source and reproduce the stock F4.01.103
   CreateConnection plus F4.01.107 Evo chain, using the real F4 channel stream
   rather than dummy channels. This helper is implemented and offline-tested,
   but not yet live-tested.
3. After a successful CM grant and F4 chain, check JACK and PCM flow, then
   verify the physical volume control and vehicle volume UI. If sound or
   volume still fail, examine the AudioProcess/DSI focus path.
4. Only after routing works, capture output again with a known test signal
   and verify level, channel balance, clipping and resampler transparency.
