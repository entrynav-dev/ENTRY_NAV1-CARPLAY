#!/bin/bash
# Re-run all local (no-hardware) tests for the path-injection design.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
EVFS="$REPO/extract/evfs_root/1608752697/ev_fs"

mkdir -p "$HERE/bb" "$HERE/evidence" "$HERE/work"
if [ ! -x "$HERE/bb/busybox" ]; then
    cp "$EVFS/bin/busybox" "$HERE/bb/busybox"
    chmod 755 "$HERE/bb/busybox"
fi

bash "$HERE/tests/test_shell.sh"
bash "$HERE/tests/test_target_ash.sh"
bash "$HERE/tests/test_fat.sh"

echo "all path-injection tests PASSED"
