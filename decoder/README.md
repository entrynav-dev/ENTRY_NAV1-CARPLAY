# Software decoder and diagnostic tools

Sources for the working software-H.264 path on EntryNav1 SW 130.026.001 and
the tools used around it. No binaries, clips, logs or firmware are included.

- `src/swomx.c` -> `libnvomx.so`: legacy OMX IL shim for
  `OMX.Nvidia.h264.decode`; starts `h264sb`, passes input buffers, returns
  I420 frames through `FillBufferDone`.
- `src/h264sb.c` -> `h264sb`: static ARMv7 soft-float FFmpeg/libavcodec H.264
  decoder, Annex-B stdin to raw I420 stdout.
- `src/omx_test.c` -> `omx_test`, `omx_test_musl`: standalone OMX client
  mirroring the 130 daemon's call order.
- `src/omx_flush_test.c` -> `omx_flush_test`: flush tests for the shim.
- `src/qemu_init_omxtest.c`: init wrapper for the QEMU test client.
- `tools/vmost_bridge.c` -> `vmost_bridge`: iDrive controller (vMOST FBlock
  `0xE5`) to RHMI `term_key` bridge; development workaround for the test
  vehicle.
- `tools/rhmi_proxy.c` -> `rhmi_proxy`: diagnostic RHMI stream proxy with an
  injection FIFO.
- `tools/jack_meter.c` -> `jack_meter`: peak/RMS meter for two JACK source
  ports (audio diagnosis).
- `tools/watchdog.sh`: bounded restore of the stock HMI after a test run.
- `src/zig-cc-arm`, `src/zig-cc-arm-musl`: compiler wrappers (NEON disabled,
  hard-float glibc 2.15 and soft-float musl targets).

## Build

One command from the repository root builds FFmpeg 7.1.1 for ARMv7/musl (if
the static prefix is missing) and then all decoder binaries:

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`build-all.sh` calls `src/build_ffmpeg_arm_musl.sh` unless
`FFMPEG_MUSL_PREFIX` already contains `libavcodec/libavcodec.a`. The FFmpeg
script needs `curl` and `tar`, downloads the FFmpeg 7.1.1 release tarball
(SHA-256 `733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1`),
verifies it, and configures with the flags used for the tested build:
Cortex-A9, musl, soft-float, no asm/NEON, static, only H.264/HEVC decode,
H.264 parser/demuxer, file protocol and the ffmpeg CLI. Pass
`FFMPEG_TARBALL=/path/to/ffmpeg-7.1.1.tar.xz` to avoid the download, or
`FFMPEG_MUSL_PREFIX` / `FFMPEG_SRC_DIR` to choose build locations.

Manual variant (if you already have an FFmpeg 7.1.1 ARMv7/musl prefix):

```sh
export ZIG_BIN=/path/to/zig
export FFMPEG_MUSL_PREFIX=/path/to/ffmpeg-7.1.1-musl
cd decoder/src
./build_h264sb.sh
./build_swomx.sh
./build_omx_test.sh
./build_vmost_bridge.sh
```

Outputs go to `../build/`. The wrappers target a Cortex-A9 without NEON:
the test unit has VFPv3-D16 but no NEON. `build_omx_test.sh` also needs a
C compiler/headers for the host-side pieces if you change the targets.

## Run on the head unit

Files are normally staged in `/tmp/carplay130-sw`. The shim looks for
`/tmp/carplay130-sw/h264sb` (override with `CARPLAY_SWDEC_HELPER`), logs the
helper to `/tmp/carplay130-sw/helper.log` (override with
`CARPLAY_SWDEC_HELPER_LOG`), and enables tracing with `SWOMX_TRACE=1`.

```sh
LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/media/lib:/usr/lib:/lib \
  /tmp/carplay130-sw/omx_test \
  /tmp/carplay130-sw/libnvomx.so \
  /tmp/carplay130-sw/test.h264 60 /tmp/carplay130-sw/test-out
```

The daemon must be started with `LD_LIBRARY_PATH` pointing at the shim
directory. See [../docs/SOFTWARE-DECODER.md](../docs/SOFTWARE-DECODER.md) and
[../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) for the contract, tests,
limits and current known issues.

`vmost_bridge [inject-fifo|-] [exit-request-file|-] [audio]`,
`rhmi_proxy <listen_path> <daemon_path> <inject_fifo>`,
`jack_meter SECONDS SOURCE_PORT_L SOURCE_PORT_R`, and
`watchdog.sh SECONDS`.

Default helper log and watchdog paths are under `/tmp/carplay130-sw`; the
watchdog only removes the plugin directory if it was installed by the test
runner. It is a test cleanup aid, not a recovery product.

## Status

The shim and helper are validated under QEMU and on the test head unit with
a test clip, and with the real 130 daemon preloaded. The real phone session
produced visible video but has the problems listed in the top-level
[README](../README.md): no audio, visible H.264 artifacts, frequent session
resets/crashes (often correlated with the Blitzer speed-camera app
auto-starting over CarPlay), occasional head-unit reboots during audio
experiments, and high latency. Build scripts and sources are provided as
they were used; there are no compiled artifacts here.
