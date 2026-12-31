# Software H.264 decoder and OMX shim

Status: 2026-12-31. Target: EntryNav1 (`HU_ENTRYNAV`), SW `130.026.001`,
800x480, root SSH. Test vehicle: F31 LCI 2018.

## Why this exists

CarPlay sends H.264 High Profile 3.1 with CABAC and 8x8 transforms. The
stock TVMR path of the 130 head unit decodes only Baseline and Main/CAVLC
for this stream: the picture stays black (Y=0, UV=127). The software path
replaces the decoder behind the daemon's unchanged OMX calls:

- The daemon first needs the two binary patches in
[`daemon-patch/`](../daemon-patch/) and the software decoder needs the shim
described here. `h264sb` is a static ARMv7 soft-float helper (musl, FFmpeg 7.1.1,
  libavcodec + parser, two decode threads). Input: Annex-B H.264 on stdin.
  Output: raw I420 frames, 800x480 = 576,000 bytes per frame.
- `libnvomx.so` is a minimal OpenMAX IL replacement for
  `OMX.Nvidia.h264.decode`. The unmodified 130 daemon `dlopen()`s it through
  `LD_LIBRARY_PATH` instead of the stock `libnvomx.so`. No stock file is
  overwritten or patched by the shim.
- The shim forwards the daemon's input buffers to `h264sb` and returns the
  software frames through the existing OMX `FillBufferDone` path to the
  daemon's GLES renderer. The renderer uses its planar I420 path when
  `eColorFormat=0x13`.

The shim and helper do not include, link or embed the daemon or any stock
BMW library. The daemon binary is not part of this repository.

## Verified results

| Test | Result |
|---|---|
| `h264sb` under QEMU ARM, 800x480 High Profile CABAC/8x8, 60 frames | exit 0, exactly 34,560,000 bytes (60 x 576,000) |
| Shim + helper under QEMU (static musl direct link) | 60/60 frames, 576,000 bytes each, clean teardown |
| Shim + helper on the real head unit, High Profile test clip | 60/60 frames, exit 0, frame hashes identical to the QEMU run |
| Visual inspection of head-unit frames 0 and 30 | real test picture (color bars, time counter, diagonal), not a black frame |
| Real 130 daemon on the head unit, shim active, no phone/plugin | shim loaded from `/tmp/carplay130-sw/libnvomx.so`, 10 input + 10 output buffers, helper started, `video: backend=1 ready (800x480)`, clean stop |
| Real phone session with the 130 daemon, 130 HMI plugin and shim | video became visible; audio absent; picture artifacts, latency and session resets as described in the top-level README |

The real phone session confirmed the path but is not a clean pass: see
"Known limitations and open points" below and the top-level README.

## Decoder benchmark on the head unit

FFmpeg 7.1.1 CLI, static ARMv7/musl/soft-float, High Profile CABAC/8x8,
800x480, 60 frames, `-f null`:

| Clip | Threads | Effective fps | Max RSS |
|---|---:|---:|---:|
| Low-motion (UI-like) | 1 | 42.4 | 7,564 KiB |
| Low-motion (UI-like) | 2 | 61.2 | 10,552 KiB |
| `testsrc2` (high motion) | 1 | 25.7 | 7,832 KiB |
| `testsrc2` (high motion) | 2 | 41.0 | 10,888 KiB |

`h264sb` uses the same libavcodec and two threads. This benchmark is a CLI
run, not the helper under full HMI/daemon load, and not the real phone
stream. Latency and frame rate with a real session must be judged from the
known issues, not from these numbers.

## OMX contract implemented by the shim

The daemon is not stripped; the OMX calls were reconstructed from the
original and patched binaries. The shim reproduces this contract:

- `OMX_GetHandle("OMX.Nvidia.h264.decode", pAppData, &cbs)` with callbacks
  in the order EventHandler, EmptyBufferDone, FillBufferDone. EventHandler is
  called with five arguments.
- Method table offsets: `SendCommand` +0x14, `GetParameter` +0x18,
  `SetParameter` +0x1c, `GetExtensionIndex` +0x28, `GetState` +0x2c,
  `UseBuffer` +0x34, `AllocateBuffer` +0x38, `FreeBuffer` +0x3c,
  `EmptyThisBuffer` +0x40, `FillThisBuffer` +0x44, `SetCallbacks` +0x48.
- 96-byte port definition (the old `libnvomx` ABI): input port 0 with
  `nBufferCountMin=10` and `nBufferSize=1,566,720`; output port 1 with
  `nBufferCountMin=4` and `nBufferSize=4,194,304`; width 800, height 480,
  stride 800, slice height 480, `eColorFormat=0x13` (I420).
- Vendor index queries `OMX.Nvidia.index.param.h264disabledpb` and
  `OMX.Nvidia.index.param.vdecfullframedata` are answered.
- Ten input and ten output buffers (the daemon raises the output count to
  the input count), 4 MB each on output. `AllocateBuffer` allocates them;
  `FreeBuffer` frees them.
- `SendCommand(StateSet)` for Idle/Executing/Loaded is acknowledged. On the
  transition to Executing the shim starts `h264sb` and two threads (feeder,
  frame reader); leaving Executing stops helper and threads. Callbacks into
  the daemon are never made while the shim's internal lock is held.
- The `shm` video backend is only an NV12 output ring for debugging and
  simulation; it is not a software-decode input. The integration point is
  the Tegra path, where the shim replaces the old NVIDIA OMX component.

The renderer reads the format fields from the output port and uses the
planar path when `eColorFormat != 0x15`: Y from `pBuffer`, U at
`pBuffer + stride*sliceHeight`, V after the U plane. For 800x480, stride 800,
slice height 480 these offsets are 0, 384,000 and 480,000. `h264sb` writes
exactly this layout.

## Helper environment

| Variable | Default | Meaning |
|---|---|---|
| `CARPLAY_SWDEC_HELPER` | `/tmp/carplay130-sw/h264sb` | Helper executable started by the shim. It must be executable. |
| `CARPLAY_SWDEC_HELPER_LOG` | `/tmp/carplay130-sw/helper.log` | stderr log of the helper. |
| `SWOMX_TRACE` | unset | Enable shim tracing when set. |

The helper is invoked as `h264sb 800 480 2` (`width height threads`).

## Building

Requirements:

- Zig (set `ZIG_BIN`).
- FFmpeg 7.1.1 static libraries and headers for ARMv7/musl/soft-float
  (libavcodec, libavutil). `build-all.sh` builds them if missing; otherwise
  set `FFMPEG_MUSL_PREFIX`.
- `curl`, `tar`, `make` and a host that can run the wrappers in `src/`.

One command from the repository root:

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`decoder/build-all.sh` calls `decoder/src/build_ffmpeg_arm_musl.sh` when the
FFmpeg prefix has no `libavcodec.a`. That script downloads the FFmpeg 7.1.1
release tarball from ffmpeg.org, verifies SHA-256
`733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1`, and
builds it static with the tested flags: `--target-os=linux --arch=arm
--cpu=cortex-a9 --enable-cross-compile`, Zig `arm-linux-musleabi`
soft-float, `--disable-asm --disable-neon --disable-vfp --disable-everything`,
H.264 and HEVC decoders, H.264 parser/demuxer, file protocol, null muxer and
the ffmpeg CLI. A local tarball can be passed with `FFMPEG_TARBALL`; the
prefix and build directory default to `decoder/build/ffmpeg-7.1.1-musl` and
`decoder/build/ffmpeg-7.1.1-src`.

Manual variant with an existing FFmpeg prefix:

```sh
export ZIG_BIN=/path/to/zig
export FFMPEG_MUSL_PREFIX=/path/to/ffmpeg-7.1.1-musl
cd decoder/src
./build_h264sb.sh        # ../build/h264sb
./build_swomx.sh         # ../build/libnvomx.so
./build_omx_test.sh      # ../build/omx_test, omx_test_musl, omx_flush_test
./build_vmost_bridge.sh  # ../build/vmost_bridge
```

The wrappers deliberately disable NEON: the tested unit is a Cortex-A9
class CPU with VFPv3-D16 only, and a NEON build crashed with `undefined
instruction` in `mbedtls_ctr_drbg_seed` on the earlier native route. The
helper is musl soft-float because it only needs integer/libavcodec code;
the shim is hard-float glibc 2.15 because daemon and head-unit runtime are.
A rebuild with this repository's scripts was verified during publication:
`h264sb` came out byte-identical (SHA-256
`1a9c2d7c22f78a4cb6a83482f48c3354ecdb499191eff308f88d5b6a2a73e398`), and a
fresh `libnvomx.so` had byte-identical executable/writable/allocated sections
compared with the tested binary, with differences only in debug information
and resulting ELF header/table offsets. Use your own rebuilt shim with
`--allow-unverified-decoder`.

Build products go to `build/` and are not tracked in Git.

## Standalone head-unit test

Files were staged under `/tmp/carplay130-sw`:

```sh
LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/media/lib:/usr/lib:/lib \
  /tmp/carplay130-sw/omx_test \
  /tmp/carplay130-sw/libnvomx.so \
  /tmp/carplay130-sw/test.h264 60 /tmp/carplay130-sw/test-out
```

`omx_test` mirrors the daemon's call order: 96-byte port definition,
input/output configuration, ten input and ten output buffers, Idle ->
Executing, ten `FillThisBuffer`, two copies of a 60-frame High Profile clip
plus AUD in one input buffer, `EmptyThisBuffer`. It counts frames with
`nFilledLen=576000`, writes FNV-1a hashes and frames 0/30 as raw I420. It
does not modify HMI, USB, firewall or `/aufs`.

`omx_flush_test` additionally exercises `OMX_CommandFlush` while buffers are
held and verifies that decoding works again afterwards.

## Known limitations and open points

1. **Performance and latency are not solved.** The software path adds
   latency, and the real session is unstable (see the top-level README).
2. **No persistent installation.** All files were staged in `/tmp`. A
   production path, systemd service, HMI plugin installation and a narrow
   persistent `usb0` firewall rule are still required.
3. **No runtime mode change.** Fixed 800x480 and I420. `1280x480` or a
   mid-stream format change needs code changes and a daemon restart.
4. **No dropped-frame counter.** The shim does not report or compensate for
   dropped frames.
5. **No audio.** Audio is a separate, unresolved problem. The JACK meter
   in `tools/` exists for diagnosing it.
6. **No fallback.** There is no automatic fallback to the stock decoder if
   the helper dies; the daemon's behavior with a failing helper was not
   fully characterized.

## Evidence

Raw logs, frame dumps, clips and phone/session data from the tests remain
private and are not part of this repository. Only the sources and the
sanitized findings above are published.
