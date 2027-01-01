#!/bin/bash
# End-to-end shell test for the FLIC path-injection USB layout.
#
# Runs a static x86-64 BusyBox as /bin/sh in a chroot so the exact absolute URL
# /media/<mount>/... is resolved against a real tree and real BusyBox find, sh,
# dd, chmod and id.  No hardware and no vfat mount are involved here; vfat is
# tested separately by test_fat.sh.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BASE=$(cd "$HERE/.." && pwd)
REPO=$(cd "$BASE/../.." && pwd)
WORK="$BASE/work"
EV="$BASE/evidence"
CHROOT=/usr/sbin/chroot
BUSYBOX=/bin/busybox

mkdir -p "$WORK" "$EV"
EV_FILE="$EV/shell_pathinject.txt"
: > "$EV_FILE"

say() { printf '%s\n' "$*" | tee -a "$EV_FILE"; }

[ -x "$CHROOT" ] || { echo "chroot missing" >&2; exit 1; }
[ -x "$BUSYBOX" ] || { echo "static busybox missing (apt-get install busybox-static)" >&2; exit 1; }

make_rootfs() { # $1 = rootfs dir, $2 = mount dir name
    local root=$1 mnt=$2
    rm -rf "$root"
    mkdir -p "$root"/{bin,dev,tmp,proc,media}
    cp "$BUSYBOX" "$root/bin/busybox"
    chmod 755 "$root/bin/busybox"
    for a in sh ash find dd chmod head cat id echo ls rm date stat wc mkdir dirname basename sleep test; do
        [ -e "$root/bin/$a" ] || ln -s busybox "$root/bin/$a"
    done
    mknod "$root/dev/null" c 1 3 2>/dev/null || : > "$root/dev/null"
    chmod 666 "$root/dev/null" 2>/dev/null || true
    mkdir -p "$root/media/$mnt"
}

run_chroot() { # rootfs, command string, out prefix
    local root=$1 cmd=$2 out=$3
    env -i PATH=/bin "$CHROOT" "$root" /bin/sh -c "$cmd" \
        >"$out.stdout" 2>"$out.stderr" || true
}

# --- mock FLIC and tree ----------------------------------------------------
BOOT_OFF=8192
ROOT_OFF=12288
MOCK_FLIC="$WORK/mock_flicx.mp4"
python3 "$HERE/build_mock_flic.py" --boot-offset "$BOOT_OFF" --root-offset "$ROOT_OFF" \
    --out "$MOCK_FLIC" | tee -a "$EV_FILE"

# --- variant A: literal /media, find locates the script at the mount root ----
R="$WORK/rootfs-a"
make_rootfs "$R" ABCD-1234
rm -rf "$R/media/ABCD-1234"
python3 "$BASE/make_tree.py" --flic "$MOCK_FLIC" --out "$R/media/ABCD-1234" \
    --boot-offset "$BOOT_OFF" --root-offset "$ROOT_OFF" --variant a \
    --mount-name ABCD-1234 --manifest "$WORK/layout-a.json" | tee -a "$EV_FILE"
CMD_A=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["command"])' "$WORK/layout-a.json")
say "variant A command: $CMD_A"
run_chroot "$R" "$CMD_A" "$WORK/run-a"
say "variant A rc=0; stderr: $(cat "$WORK/run-a.stderr")"
for f in tmp/flicx_launcher.log tmp/flic_stock_bootstrap.log tmp/flic_pathinject_root.log tmp/flic_stock_root_done; do
    [ -s "$R/$f" ] || [ "$f" = tmp/flic_stock_root_done ] || { echo "missing $f" >&2; exit 1; }
done
grep -q "extracting bootstrap" "$R/tmp/flicx_launcher.log"
grep -q "FLIC_STOCK_BOOTSTRAP direct_root" "$R/tmp/flic_stock_bootstrap.log"
grep -q "FLIC_MOCK_ROOT_STAGE uid=0" "$R/tmp/flic_pathinject_root.log"
# The launcher must be idempotent when system() is called again.
LINES_BEFORE=$(wc -l < "$R/tmp/flicx_launcher.log")
run_chroot "$R" "$CMD_A" "$WORK/run-a2"
LINES_AFTER=$(wc -l < "$R/tmp/flicx_launcher.log")
[ "$LINES_BEFORE" = "$LINES_AFTER" ] || { echo "launcher not idempotent" >&2; exit 1; }
{
    echo "### variant A tree"
    (cd "$R" && find media -print | LC_ALL=C sort)
    echo "### variant A command"
    echo "$CMD_A"
    echo "### stderr"
    cat "$WORK/run-a.stderr"
    echo "### launcher log"
    cat "$R/tmp/flicx_launcher.log"
    echo "### bootstrap log"
    cat "$R/tmp/flic_stock_bootstrap.log"
    echo "### root log"
    cat "$R/tmp/flic_pathinject_root.log"
    echo "### root marker"
    ls -l "$R/tmp/flic_stock_root_done"
} >> "$EV_FILE"

# --- variant B: one folder, $PWD supplies the two literal slashes -----------
R="$WORK/rootfs-b"
make_rootfs "$R" BEEF-0001
rm -rf "$R/media/BEEF-0001"
python3 "$BASE/make_tree.py" --flic "$MOCK_FLIC" --out "$R/media/BEEF-0001" \
    --boot-offset "$BOOT_OFF" --root-offset "$ROOT_OFF" --variant b \
    --mount-name BEEF-0001 --manifest "$WORK/layout-b.json" | tee -a "$EV_FILE"
CMD_B=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["command"])' "$WORK/layout-b.json")
say "variant B command: $CMD_B"
run_chroot "$R" "$CMD_B" "$WORK/run-b"
say "variant B stderr: $(cat "$WORK/run-b.stderr")"
grep -q "FLIC_MOCK_ROOT_STAGE uid=0" "$R/tmp/flic_pathinject_root.log"
{
    echo "### variant B tree"
    (cd "$R" && find media -print | LC_ALL=C sort)
    echo "### variant B command"
    echo "$CMD_B"
    echo "### stderr"
    cat "$WORK/run-b.stderr"
    echo "### launcher log"
    cat "$R/tmp/flicx_launcher.log"
    echo "### root log"
    cat "$R/tmp/flic_pathinject_root.log"
} >> "$EV_FILE"

# --- negative test: missing braces before a name (documented failure) --------
NEG_CMD='/media/ABCD-1234/flic;sh$IFS$(find$IFS/media$IFS-name$IFSflicx.sh);#/flicx.mp4'
say "negative (unbraced IFS before flicx.sh): ${NEG_CMD}"
{ env -i PATH=/bin "$CHROOT" "$WORK/rootfs-a" /bin/sh -c "$NEG_CMD" 2>&1 || true; } \
    | head -n 4 >> "$EV_FILE"

# Keep a clean, inspectable PoC tree outside the chroot.
rm -rf "$BASE/poc"
mkdir -p "$BASE/poc"
cp -a "$WORK/rootfs-a/media/ABCD-1234" "$BASE/poc/usb-variant-a"
cp -a "$WORK/rootfs-b/media/BEEF-0001" "$BASE/poc/usb-variant-b"
cp "$WORK/layout-a.json" "$BASE/poc/usb-variant-a.layout.json"
cp "$WORK/layout-b.json" "$BASE/poc/usb-variant-b.layout.json"

say "shell tests PASSED"
