# Software decoder and diagnostic tools

Sources for the framed software-H.264 path on EntryNav1 SW 130.026.001 and
the tools around it. No binaries, clips, logs or firmware are included. The
new decoder generation is offline-tested only; the live F31 test is pending.

- `src/bridgeproto.h`: wire format shared by shim and helper (24-byte input
  record, 32-byte output record; AU/FLUSH; generation/PTS).
- `src/swomx.c` -> `libnvomx.so`: legacy OMX IL shim for
  `OMX.Nvidia.h264.decode`; starts `h264sb`, sends framed AUs, handles
  buffer ownership/dedupe, FLUSH generations (including the P0 flush-race
  fix: inputs submitted during a flush for the next generation stay queued,
  `kept_in`), feeder null-buffer balancing and SIGPIPE protection, and
  returns I420 frames through `FillBufferDone`.
- `src/h264sb.c` -> `h264sb`: static ARMv7 soft-float FFmpeg/libavcodec
  helper. Reads framed access units/FLUSH from stdin, holds SPS/PPS for the
  next VCL AU, keeps decoder state across FLUSH, drops frames from old
  generations, and writes framed I420 frames to stdout. No `av_parser`.
- `src/omx_test.c` -> `omx_test`, `omx_test_musl`: standalone OMX client
  mirroring the daemon's call order.
- `src/omx_flush_test.c` -> `omx_flush_test`, `omx_flush_test_musl`:
  AU-based flush/mid-GOP test client (flushes while buffers are held,
  continues with P-frames, verifies IDR restart).
- `src/qemu_init_omxtest.c`: init wrapper for the QEMU test client.
- `tools/vmost_bridge.c` -> `vmost_bridge`: iDrive-controller (vMOST FBlock
  `0xE5`) to RHMI `term_key` bridge, plus explicit gated audio diagnostics
  (`--audio-alloc`, `--audio-dealloc`, see [../docs/AUDIO.md](../docs/AUDIO.md)).
  The legacy `audio` argument is inert. This is a diagnostic tool; volume
  binding through AudioProcess/HMI A4A focus is still open.
- `tools/rhmi_proxy.c` -> `rhmi_proxy`: diagnostic RHMI stream proxy with an
  injection FIFO.
- `tools/jack_meter.c` -> `jack_meter`: peak/RMS meter for two JACK source
  ports (audio diagnosis).
- `tools/watchdog.sh`: bounded restore of the stock HMI after a test run.
- `src/zig-cc-arm`, `src/zig-cc-arm-musl`, `src/zig-ar`, `src/zig-ranlib`:
  compiler/archiver wrappers (NEON disabled; hard-float glibc 2.15 and
  soft-float musl targets).
- `offline-tests/audio/`: host tests for the F4 audio bridge
  (`mock_vmostclient.c`, `f4_server_model.py`, `test_bridge.py`,
  `build_host.sh`). Source only; the build directory is not tracked.

## Build

One command from the repository root builds FFmpeg 7.1.1 for ARMv7/musl (if
the static prefix is missing) and then all decoder binaries:

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`build-all.sh` calls `src/build_ffmpeg_arm_musl.sh` unless
`FFMPEG_MUSL_PREFIX` already contains `libavcodec/libavcodec.a` (in-tree) or
`lib/libavcodec.a` (installed prefix). The FFmpeg script needs `curl` and
`tar`, downloads the FFmpeg 7.1.1 tarball (SHA-256
`733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1`),
verifies it, and configures Cortex-A9, musl, soft-float, no asm/NEON,
static, H.264/HEVC decode, H.264 parser/demuxer, file protocol and ffmpeg CLI.
Pass `FFMPEG_TARBALL=/path/to/ffmpeg-7.1.1.tar.xz` to avoid the download.

Outputs go to `build/`: `h264sb`, `libnvomx.so`, `omx_test`,
`omx_test_musl`, `omx_flush_test`, `omx_flush_test_musl`, `vmost_bridge`.
`bridgeproto.h` lives beside the sources and is included from there.

Rebuild checks: `h264sb` is byte-identical
(`651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`);
the tested `libnvomx.so` is
`879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35`. A
fresh shim differs only in debug sections (allocated/executable/writable
sections verified identical); use `--allow-unverified-decoder` with
`ssh-install/carplay130.py`.

The wrappers target a Cortex-A9 without NEON: the unit has VFPv3-D16 but no
NEON.

## Offline audio-bridge tests

```sh
cd decoder/offline-tests/audio
./build_host.sh
python3 test_bridge.py      # 26 checks, writes build/test-results.txt
```

The host build compiles `tools/vmost_bridge.c` against the mock
`libvmostclient`; no vmostd, head unit or live vMOST access is involved.

## Run on the head unit (offline-validated pair)

Files are staged in `/tmp/carplay130-sw`. The shim looks for
`/tmp/carplay130-sw/h264sb` (override with `CARPLAY_SWDEC_HELPER`), logs the
helper to `/tmp/carplay130-sw/helper.log` (override with
`CARPLAY_SWDEC_HELPER_LOG`), selects 1 or 2 helper threads with
`CARPLAY_SWDEC_THREADS`, and enables tracing with `SWOMX_TRACE=1`.

```sh
LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/media/lib:/usr/lib:/lib \
  /tmp/carplay130-sw/omx_test \
  /tmp/carplay130-sw/libnvomx.so \
  /tmp/carplay130-sw/test.h264 60 /tmp/carplay130-sw/test-out
```

The test clip must be raw Annex-B H.264 for `omx_test` (the test client
converts it into the framed protocol). The daemon must be started with
`LD_LIBRARY_PATH` pointing at the shim directory.

`vmost_bridge [inject-fifo|-] [exit-request-file|-]`
optionally followed by `--audio-alloc SOURCE EDSP HANDLE` or
`--audio-dealloc SOURCE HANDLE`; `rhmi_proxy <listen_path> <daemon_path>
<inject_fifo>`; `jack_meter SECONDS SOURCE_PORT_L SOURCE_PORT_R`;
`watchdog.sh SECONDS`.

## Offline validation

- `h264sb` host tests: 9/9 pass.
- Shim host self-test: 4/4 pass (input/output dedupe, flush keeps helper and
  discards old generations; flush-race keeps an input submitted during the
  flush, `kept_in=1`, frame gen=1).
- QEMU shim + helper: 60/60 frames, hashes identical to the validated
  baseline.
- QEMU flush/mid-GOP: one helper; 24/24 inputs returned; inline P-frames
  after flush; IDR restart after a second flush.
- maxFPS parser QEMU: 15/20/25/30/60 accepted; 10/14/61 rejected.
- Audio bridge host: 26/26 pass; ARM cross-build succeeds.

See [../docs/SOFTWARE-DECODER.md](../docs/SOFTWARE-DECODER.md),
[../docs/AUDIO.md](../docs/AUDIO.md) and
[../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md). Known issues: live test
pending; open residual risks (helper auto-restart, callback on Stop/Idle,
5-second timeout recovery, missing multi-AU splitting, 0-byte ENDOFFRAME,
SPS/PPS staging, non-IDR sync after flush, missing command mutex); no
audio/volume binding; vMOST auto reboot risk unchanged; maxFPS range 15..60
only.
