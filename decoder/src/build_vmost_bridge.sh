#!/bin/bash
# Build the vMOST controller bridge for the EntryNav1 CarPlay workaround.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../build"
mkdir -p "$out"
"$here/zig-cc-arm" -O2 -Wall -Wextra -pthread -o "$out/vmost_bridge" \
  "$here/../tools/vmost_bridge.c" -ldl -lrt
ls -l "$out/vmost_bridge"
sha256sum "$out/vmost_bridge" 2>/dev/null || shasum -a 256 "$out/vmost_bridge"
