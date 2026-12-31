#!/bin/bash
# Build the hard-float glibc OMX shim loaded by the 130 daemon.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../build"
mkdir -p "$out"
"$here/zig-cc-arm" -shared -fPIC -O2 -Wall -Wextra -Wno-unused-parameter \
  -Wl,-soname,libnvomx.so -pthread -o "$out/libnvomx.so" "$here/swomx.c"
ls -l "$out/libnvomx.so"
sha256sum "$out/libnvomx.so" 2>/dev/null || shasum -a 256 "$out/libnvomx.so"
