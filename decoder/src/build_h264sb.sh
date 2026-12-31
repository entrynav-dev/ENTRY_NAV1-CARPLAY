#!/bin/bash
# Build the static soft-float H.264 helper against the FFmpeg 7.1.1 musl
# static archives.  FFMPEG_MUSL_PREFIX must point at the install prefix that
# contains include/libavcodec/libavutil and libavcodec.a/libavutil.a.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../build"
prefix="${FFMPEG_MUSL_PREFIX:?set FFMPEG_MUSL_PREFIX to an FFmpeg 7.1.1 ARMv7/musl install prefix}"
test -f "$prefix/libavcodec/libavcodec.a"
test -f "$prefix/libavutil/libavutil.a"
mkdir -p "$out"
"$here/zig-cc-arm-musl" -O3 -static -s -I"$prefix" -o "$out/h264sb" "$here/h264sb.c" \
  "$prefix/libavcodec/libavcodec.a" "$prefix/libavutil/libavutil.a" -lpthread -lm
ls -l "$out/h264sb"
sha256sum "$out/h264sb" 2>/dev/null || shasum -a 256 "$out/h264sb"
