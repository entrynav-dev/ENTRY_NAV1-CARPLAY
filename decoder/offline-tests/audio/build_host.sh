#!/bin/bash
# Build the host test harness for tools/vmost_bridge.c.  Offline only.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
out="$here/build"
mkdir -p "$out"
if [ "$(uname -s)" = "Darwin" ]; then
  cc -O2 -Wall -Wextra -Werror -fPIC -dynamiclib -o "$out/libvmostclient.so.1" "$here/mock_vmostclient.c"
  cc -O2 -Wall -Wextra -Werror -pthread -o "$out/vmost_bridge_host" "$repo/tools/vmost_bridge.c"
else
  cc -O2 -Wall -Wextra -Werror -fPIC -shared -o "$out/libvmostclient.so.1" "$here/mock_vmostclient.c"
  cc -O2 -Wall -Wextra -Werror -pthread -o "$out/vmost_bridge_host" "$repo/tools/vmost_bridge.c" -ldl -lrt
fi
ls -l "$out/vmost_bridge_host" "$out/libvmostclient.so.1"
