#!/bin/bash
# Validate the command syntax under the stock EVFS BusyBox ash (ARM, qemu).
#
# The qemu container has no binfmt_misc, so child ARM binaries cannot be
# executed from the emulated shell.  The expansion is therefore tested with
# shell functions replacing sh/find: parsing, $IFS field splitting, command
# substitution and the # comment are all still evaluated by the target ash.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BASE=$(cd "$HERE/.." && pwd)
REPO=$(cd "$BASE/../.." && pwd)
EV="$BASE/evidence"
mkdir -p "$EV"
OUT="$EV/target_ash_expansion.txt"
: > "$OUT"

EVFS="$REPO/extract/evfs_root/1608752697/ev_fs"
BB="$BASE/bb/busybox"          # copy of EVFS/bin/busybox, chmod +x
QEMU=$(command -v qemu-arm-static || true)
[ -x "$BB" ] || { echo "target busybox copy missing: $BB" >&2; exit 1; }
[ -n "$QEMU" ] || { echo "qemu-arm-static missing" >&2; exit 1; }

{
    echo "target busybox sha256: $(sha256sum "$BB" | cut -d' ' -f1)"
    echo "EVFS busybox sha256:   $(sha256sum "$EVFS/bin/busybox" | cut -d' ' -f1)"
    echo "qemu: $($QEMU --version | head -1)"
} >> "$OUT"

run_target() { # label, command string
    local label=$1 cmd=$2
    printf '=== %s\ncommand: %s\n' "$label" "$cmd" >> "$OUT"
    # Define shell functions so no child exec is needed; the command text is
    # passed verbatim to the target ash -c parser.  The find stub logs its
    # arguments so the $IFS field splitting is visible in the evidence.
    "$QEMU" -L "$EVFS" "$BB" sh -c '
        find() { echo "TARGET_FIND_CALLED args=[$*]" >&2; echo "/media/ABCD-1234/flicx.sh"; }
        sh() { echo "TARGET_SH_CALLED args=[$*] argc=$#"; }
        '"$cmd" >> "$OUT" 2>&1 || true
    echo >> "$OUT"
}

run_target "variant A" '/media/ABCD-1234/flic;sh$IFS$(find$IFS/media$IFS-name${IFS}flicx.sh);#/flicx.mp4'
run_target "variant B" '/media/BEEF-0001/flic;sh${IFS}$(find${IFS}${PWD}media${IFS}-name${IFS}flicx.sh);#/flicx.mp4'
run_target "negative unbraced IFS" '/media/ABCD-1234/flic;sh$IFS$(find$IFS/media$IFS-name$IFSflicx.sh);#/flicx.mp4'

# Syntax-check the generated launcher with the target ash (no execution).
if [ -f "$BASE/poc/usb-variant-a/flicx.sh" ]; then
    "$QEMU" -L "$EVFS" "$BB" sh -n "$BASE/poc/usb-variant-a/flicx.sh" >> "$OUT" 2>&1 || true
    echo "target ash syntax check flicx.sh rc=$?" >> "$OUT"
fi

cat "$OUT"
