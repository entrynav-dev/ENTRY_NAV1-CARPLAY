#!/bin/bash
# Build the static soft-float H.264 helper against the FFmpeg 7.1.1 musl
# static archives.  FFMPEG_MUSL_PREFIX must point at the install prefix that
# contains include/libavcodec/libavutil and libavcodec.a/libavutil.a.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../build"
prefix="${FFMPEG_MUSL_PREFIX:?set FFMPEG_MUSL_PREFIX to an FFmpeg 7.1.1 ARMv7/musl prefix}"
if [ -f "$prefix/libavcodec/libavcodec.a" ] && [ -f "$prefix/libavutil/libavutil.a" ]; then
    # In-tree FFmpeg build layout (as used for the original validated build).
    inc="$prefix"
    libdir="$prefix"
elif [ -f "$prefix/lib/libavcodec.a" ] && [ -f "$prefix/lib/libavutil.a" ]; then
    # Installed FFmpeg prefix layout produced by build_ffmpeg_arm_musl.sh.
    inc="$prefix/include"
    libdir="$prefix/lib"
else
    echo "ERROR: no static libavcodec/libavutil under $prefix" >&2
    exit 1
fi
test -f "$inc/libavcodec/avcodec.h"
test -f "$inc/libavutil/error.h"
mkdir -p "$out"
"$here/zig-cc-arm-musl" -O3 -static -s -I"$inc" -o "$out/h264sb" "$here/h264sb.c" \
  "$libdir/libavcodec.a" "$libdir/libavutil.a" -lpthread -lm
ls -l "$out/h264sb"
sha256sum "$out/h264sb" 2>/dev/null || shasum -a 256 "$out/h264sb"
