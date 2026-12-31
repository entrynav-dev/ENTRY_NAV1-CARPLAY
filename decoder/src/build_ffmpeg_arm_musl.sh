#!/bin/bash
# Build FFmpeg 7.1.1 for ARMv7 / musl / soft-float (Cortex-A9, no NEON/asm)
# and install the static libavcodec/libavutil prefix used by build_h264sb.sh.
#
# Required: ZIG_BIN pointing at a Zig executable.
# Optional: FFMPEG_MUSL_PREFIX (install prefix, default ../build/ffmpeg-7.1.1-musl),
#           FFMPEG_TARBALL (local ffmpeg-7.1.1.tar.xz to avoid a download),
#           FFMPEG_SRC_DIR (source/build directory, default ../build/ffmpeg-7.1.1-src).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
: "${ZIG_BIN:?set ZIG_BIN to a zig executable}"
version=7.1.1
sha256=733984395e0dbbe5c046abda2dc49a5544e7e0e1e2366bba849222ae9e3a03b1
prefix="${FFMPEG_MUSL_PREFIX:-$here/../build/ffmpeg-7.1.1-musl}"
src="${FFMPEG_SRC_DIR:-$here/../build/ffmpeg-7.1.1-src}"
downloads="$here/../build/downloads"
tarball="${FFMPEG_TARBALL:-$downloads/ffmpeg-$version.tar.xz}"
mkdir -p "$prefix" "$src" "$downloads"

if [ ! -f "$tarball" ]; then
    echo "Downloading FFmpeg $version ..."
    curl -fL --retry 3 --max-time 300 -o "$tarball.part" "https://ffmpeg.org/releases/ffmpeg-$version.tar.xz"
    mv "$tarball.part" "$tarball"
fi

if command -v sha256sum >/dev/null 2>&1; then
    got=$(sha256sum "$tarball" | awk '{print $1}')
else
    got=$(shasum -a 256 "$tarball" | awk '{print $1}')
fi
if [ "$got" != "$sha256" ]; then
    echo "ERROR: SHA-256 mismatch for $tarball: $got" >&2
    exit 1
fi

if [ -f "$src/ffbuild/config.mak" ]; then
    echo "Reusing configured FFmpeg tree at $src"
else
    tar -xf "$tarball" -C "$src" --strip-components=1
    cd "$src"
    ./configure \
      --target-os=linux --arch=arm --cpu=cortex-a9 --enable-cross-compile \
      --cc="$here/zig-cc-arm-musl" --ar="$here/zig-ar" --ranlib="$here/zig-ranlib" \
      --disable-asm --disable-neon --disable-vfp --disable-everything \
      --enable-decoder=h264 --enable-decoder=hevc \
      --enable-parser=h264 --enable-demuxer=h264 --enable-protocol=file \
      --enable-encoder=wrapped_avframe --enable-muxer=null --enable-ffmpeg \
      --disable-ffprobe --disable-ffplay --disable-doc --disable-network \
      --disable-autodetect --disable-debug --disable-iconv --disable-zlib \
      --disable-bzlib --disable-lzma --enable-static --disable-shared \
      --extra-cflags=-O3 --extra-ldflags='-s -static' \
      --prefix="$prefix"
fi

cd "$src"
jobs=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)
make -j"$jobs"
make install

test -f "$prefix/lib/libavcodec.a"
test -f "$prefix/lib/libavutil.a"
test -f "$prefix/include/libavcodec/avcodec.h"
test -f "$prefix/include/libavutil/error.h"
echo "FFmpeg $version ARMv7/musl static libraries installed in $prefix"
