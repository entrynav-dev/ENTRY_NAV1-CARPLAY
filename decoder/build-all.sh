#!/bin/bash
# Build FFmpeg (if needed) and every ARMv7 binary of the software decoder path.
#
# Required: ZIG_BIN pointing at a Zig executable.
# Outputs:  decoder/build/{h264sb,libnvomx.so,omx_test,omx_test_musl,
#           omx_flush_test,vmost_bridge} and build/ffmpeg-7.1.1-musl/.
# FFmpeg 7.1.1 is LGPL-2.1-or-later by default; see docs/SOFTWARE-DECODER.md.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
: "${ZIG_BIN:?set ZIG_BIN to a zig executable}"
export ZIG_BIN
export FFMPEG_MUSL_PREFIX="${FFMPEG_MUSL_PREFIX:-$here/build/ffmpeg-7.1.1-musl}"
if [ ! -f "$FFMPEG_MUSL_PREFIX/libavcodec/libavcodec.a" ] && \
   [ ! -f "$FFMPEG_MUSL_PREFIX/lib/libavcodec.a" ]; then
    "$here/src/build_ffmpeg_arm_musl.sh"
fi
cd "$here/src"
./build_h264sb.sh
./build_swomx.sh
./build_omx_test.sh
./build_vmost_bridge.sh
echo
echo "Decoder binaries are in $here/build:"
ls -l "$here/build/h264sb" "$here/build/libnvomx.so" "$here/build/omx_test" \
      "$here/build/omx_test_musl" "$here/build/omx_flush_test" "$here/build/vmost_bridge"
expected_h264sb=1a9c2d7c22f78a4cb6a83482f48c3354ecdb499191eff308f88d5b6a2a73e398
expected_libnvomx=2c28cebd8f4fe50e2249d4ad0516058902d0a09c54cd438c7a9f25e88e4154c6
if command -v sha256sum >/dev/null 2>&1; then
    got_h=$(sha256sum "$here/build/h264sb" | awk '{print $1}')
    got_l=$(sha256sum "$here/build/libnvomx.so" | awk '{print $1}')
else
    got_h=$(shasum -a 256 "$here/build/h264sb" | awk '{print $1}')
    got_l=$(shasum -a 256 "$here/build/libnvomx.so" | awk '{print $1}')
fi
extra=""
if [ "$got_h" != "$expected_h264sb" ] || [ "$got_l" != "$expected_libnvomx" ]; then
    extra=" --allow-unverified-decoder"
    echo
    echo "Note: $here/build differs from the tested binary hashes."
    echo "h264sb is byte-identical reproducible; a fresh libnvomx.so normally differs only"
    echo "in debug-information sections (all executable/writable sections were identical in"
    echo "the verified rebuild). Use --allow-unverified-decoder to accept your own build."
fi
echo
echo "Next: python3 ssh-install/carplay130.py check --bundle /path/to/entrynav-carplay-130_026_001-armv7 --decoder-dir $here/build$extra"
