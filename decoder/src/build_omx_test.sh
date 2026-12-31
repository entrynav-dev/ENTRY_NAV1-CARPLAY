#!/bin/bash
# Build the standalone glibc OMX client and the static musl direct-link
# variant used for the QEMU test.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../build"
mkdir -p "$out"
"$here/zig-cc-arm" -O2 -Wall -Wextra -Wno-unused-parameter -pthread \
  -o "$out/omx_test" "$here/omx_test.c" -ldl -lrt
"$here/zig-cc-arm-musl" -O2 -Wall -Wextra -Wno-unused-parameter \
  -DDIRECT_OMX -static -pthread -o "$out/omx_test_musl" \
  "$here/omx_test.c" "$here/swomx.c"
"$here/zig-cc-arm" -O2 -Wall -Wextra -pthread \
  -o "$out/omx_flush_test" "$here/omx_flush_test.c" -ldl -lrt
"$here/zig-cc-arm-musl" -O2 -Wall -Wextra -Wno-unused-parameter \
  -DDIRECT_OMX -static -pthread -o "$out/omx_flush_test_musl" \
  "$here/omx_flush_test.c" "$here/swomx.c"
ls -l "$out/omx_test" "$out/omx_test_musl" "$out/omx_flush_test" "$out/omx_flush_test_musl"
sha256sum "$out/omx_test" "$out/omx_test_musl" "$out/omx_flush_test" \
  "$out/omx_flush_test_musl" 2>/dev/null || \
  shasum -a 256 "$out/omx_test" "$out/omx_test_musl" "$out/omx_flush_test" \
  "$out/omx_flush_test_musl"
