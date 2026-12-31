# Software H.264 decoder, OMX shim and maxFPS

Status: 2026-12-31. Target: EntryNav1 (`HU_ENTRYNAV`), SW `130.026.001`,
800x480. This is the decoder generation with the framed helper protocol. It
is **offline-tested only so far**; the live test on the F31 head unit is
still pending.

## Why this exists

CarPlay sends H.264 High Profile 3.1 with CABAC and 8x8 transforms. The stock
TVMR path of the 130 head unit decodes only Baseline and Main/CAVLC for this
stream and produces black frames (Y=0, UV=127). The software path replaces
the decoder behind the daemon's unchanged OMX calls:

- `h264sb` is a static ARMv7 soft-float helper (musl, FFmpeg 7.1.1,
  libavcodec, two threads by default). It reads a framed protocol from stdin
  and writes framed raw I420 frames to stdout.
- `libnvomx.so` is a minimal OpenMAX IL replacement for
  `OMX.Nvidia.h264.decode`. The daemon loads it through `LD_LIBRARY_PATH`
  instead of the stock library. No stock file is overwritten.
- The shim forwards complete access units to `h264sb` and returns frames
  through the daemon's existing `FillBufferDone` path to the GLES renderer.

The daemon binary, HMI plugin and stock libraries are not part of this
repository.

## Framed helper protocol (`src/bridgeproto.h`)

The old raw-Annex-B/parser interface was replaced. `bridgeproto.h` defines
two record types and asserts their sizes at compile time on both sides:

- Input record: 24-byte `BridgeInHdr` (magic, type, generation, flags,
  length, sequence) followed by the payload. Type AU carries H.264 bytes;
  type FLUSH is a control record.
- Output record: 32-byte `BridgeOutHdr` (magic, generation, size, flags,
  PTS, sequence, reserved) followed by 576,000 bytes of I420 for 800x480.

Input records with `flags & 0x10` (`ENDOFFRAME`) are complete access units.
Records without it are accumulated until the next complete AU. The daemon's
captured stream only delivered complete AUs (SPS/PPS, IDR, non-IDR), but the
helper still handles fragments.

- `h264sb` no longer uses `av_parser`; this removes parser lookahead (up to
  a whole access unit, in one trace 27 s) and `used==0` data loss.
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
  threads have more throughput but deliver one frame later. The live choice
  is still open.

## Shim behavior

The OMX API stays the same: 96-byte port definition, ten input and ten
output buffers, 4 MB output buffers, I420 (`0x13`), 800x480.

- `BufRec` tracks each buffer's state (`client`/`queued`/`worker`),
  generation and `owned` flag. Duplicate `EmptyThisBuffer`/`FillThisBuffer`
  calls are logged and ignored. `UseBuffer` memory is not wrongly freed by
  the shim.
- FLUSH increments the generation, stops the feeder, waits up to 5 s for
  reader/feeder buffers, collects waiting buffers, sends the FLUSH record,
  returns every buffer at most once through its callback, and then
  continues. The helper is **not** stopped or restarted.
- P0 flush-race fix: only inputs submitted before the generation increment
  belong to the flush. Inputs enqueued while the flush waits (they already
  carry the new generation) remain in the queue for the next helper stream
  and are counted as `kept_in`. The host flush-race test checks `kept_in=1`
  and a frame from generation 1.
- Feeder null-buffer balancing is handled in the worker loop, and the
  FLUSH-marker write blocks SIGPIPE.
- The reader reads the frame header first and only then asks for an output
  buffer, so old-generation payloads can be dropped without a buffer.
- The FLUSH marker is written with SIGPIPE temporarily blocked, so a dead
  helper cannot kill the daemon thread.
- Repeated helper failures during shutdown (Idle/Loaded/FreeHandle) are no
  longer logged as runtime errors.
- **No automatic helper restart.** If `h264sb` exits unexpectedly, the reader
  currently ends; the helper must be restarted by restarting the daemon.
- Error/bad AU handling no longer ends the process: the helper waits for the
  next IDR, skips corrupt-marked frames and drains cleanly at EOF.

## maxFPS daemon patch

The stock 130 daemon accepts only `--max-fps 30` or `--max-fps 60`. The
iPhone honours the `maxFPS` value from the AirPlay `/info` display record, so
a lower value can cap the source rate before the software decoder.
`daemon-patch/patch_130_daemon_maxfps.py` replaces the two equality checks
with `sub r2, r3, #15; cmp r2, #45; bhi error`, accepting every integer from
15 to 60 and storing it unchanged. The default remains 30.

- Input: alloc4m daemon `d3a67768...`; output: maxFPS daemon
  `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
- Invalid values print `invalid --max-fps (expected 15 to 60)` and exit 2.
- The runtime `--help` text is truncated by an already existing NUL byte in
  the usage string before the maxFPS line; the error message is correct.
- The static flow is parser -> `cp_daemon_create` (config +0x117c to object
  +0x11a8) -> `cp_daemon_start` -> `cp_airplay_build_info_bplist` as
  `maxFPS`. An exact `/info` capture with the iPhone is still outstanding.
- QEMU parser test: 15/20/25/30/60 accepted; 10/14/61 rejected.

## Offline verification (new generation)

| Check | Result |
|---|---|
| `h264sb` host test groups | **9/9 PASS** |
| Shim host self-test with deterministic fake helper | **4/4 PASS** (flush-race included: input submitted during flush stays queued, `kept_in=1`, frame gen=1) |
| Shim + `h264sb`, QEMU, 800x480, 60 frames | **60/60**, all FNV hashes identical to the validated baseline |
| QEMU flush / mid-GOP test | one helper process; 24/24 inputs returned; 10 zero-length outputs; 10 frames before flush; P-frames continue mid-GOP; IDR restart after a second flush with identical hash |
| maxFPS parser, QEMU ARM | 15/20/25/30/60 accepted; 10/14/61 rejected |
| Audio bridge host tests | **26/26 PASS** |

The QEMU runs use an Alpine ARMv7 kernel, `qemu-system-arm -M virt -cpu
cortex-a15` and a static direct link of shim and client. They do not replace
a test of the dynamically loaded glibc `libnvomx.so` or real iPhone streams.
Logs and evidence are private and not in this repository.

## Validated artifacts

| Artifact | SHA-256 |
|---|---|
| `libnvomx.so` | `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35` |
| `h264sb` | `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7` |
| maxFPS daemon | `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553` |
| `vmost_bridge` | `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b` |

## Building

Requirements: Zig (`ZIG_BIN`), FFmpeg 7.1.1 static libraries for
ARMv7/musl/soft-float, and a host that can run the wrappers.

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`decoder/build-all.sh` builds FFmpeg 7.1.1 if the prefix is missing (see
[`decoder/src/build_ffmpeg_arm_musl.sh`](../decoder/src/build_ffmpeg_arm_musl.sh),
SHA-256-checked release tarball, LGPL-2.1-or-later configuration) and then
builds `h264sb`, `libnvomx.so`, `omx_test`, `omx_test_musl`,
`omx_flush_test`, `omx_flush_test_musl` and `vmost_bridge` into
`decoder/build/`. `bridgeproto.h` is in `decoder/src/` and is included from
there by both sources.

- `h264sb` rebuilds byte-identically with the tested hash.
- A fresh `libnvomx.so` normally differs from the tested file only in debug
  sections; allocated, executable and writable sections were verified
  identical. Use `--allow-unverified-decoder` with `ssh-install/`.
- Build outputs are not tracked.

Optional FFmpeg variables: `FFMPEG_MUSL_PREFIX`, `FFMPEG_TARBALL`,
`FFMPEG_SRC_DIR`. Optional shim variables: `CARPLAY_SWDEC_HELPER` (default
`/tmp/carplay130-sw/h264sb`), `CARPLAY_SWDEC_HELPER_LOG`,
`CARPLAY_SWDEC_THREADS` (1 or 2), `SWOMX_TRACE`.

## Known limitations

1. **Live test pending** with the new helper/shim pair on the F31 HU.
2. **No audio**: see [AUDIO.md](AUDIO.md); volume binding is open. Source
   rate must be captured live; 48 kHz -> 44.1 kHz uses linear 16-bit
   interpolation with saturation, no antialias/dither (not transparent).
3. **No runtime mode change**: fixed 800x480 and I420; a mid-stream format
   change needs a daemon restart.
4. **No dropped-frame accounting.**
5. **No hardware-decoder fallback.**
6. **vMOST auto reboot risk** remains on the daemon's vMOST auto path; the
   explicit bridge modes exist to avoid it.

Open residual risks in the shim/helper (not fixed, not claimed as resolved):

- helper auto-restart after unexpected exit;
- callbacks on Stop/Idle;
- 5-second timeout recovery;
- missing multi-AU splitting;
- 0-byte ENDOFFRAME records;
- SPS/PPS staging edge cases;
- non-IDR sync after flush;
- missing command mutex.

## Evidence

Raw logs, frame dumps, clips and phone/session data remain private. Only
sources and sanitized findings are published.
