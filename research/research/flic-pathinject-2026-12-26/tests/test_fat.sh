#!/bin/bash
# Validate the exact tree names on a FAT32 filesystem created/read with mtools.
# The container lacks CAP_SYS_ADMIN, so a Linux vfat mount cannot be tested here.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BASE=$(cd "$HERE/.." && pwd)
REPO=$(cd "$BASE/../.." && pwd)
WORK="$BASE/work"
EV="$BASE/evidence"
OUT="$EV/fat_image.txt"
mkdir -p "$WORK" "$EV"
: > "$OUT"

command -v mkfs.vfat >/dev/null || { echo "dosfstools missing" >&2; exit 1; }
command -v mcopy >/dev/null || { echo "mtools missing" >&2; exit 1; }

MOCK_FLIC="$WORK/mock_flicx.mp4"
if [ ! -f "$MOCK_FLIC" ]; then
    python3 "$HERE/build_mock_flic.py" --boot-offset 8192 --root-offset 12288 \
        --out "$MOCK_FLIC" >/dev/null
fi

TREE="$WORK/fat-tree"
rm -rf "$TREE"
python3 "$BASE/make_tree.py" --flic "$MOCK_FLIC" --out "$TREE" \
    --boot-offset 8192 --root-offset 12288 --variant a --mount-name FATUUID \
    --manifest "$WORK/layout-fat.json" >/dev/null
# The FAT test does not need the generated x.sh's exact content, but keep it:
# the shipped root contains x.sh next to the directory tree.
IMG="$WORK/pathinject-fat32.img"
rm -f "$IMG"
python3 "$HERE/build_fat_image.py" --tree "$TREE" --image "$IMG" --label F31FLIC

{
    echo "### tree copied to FAT32"
    (cd "$TREE" && find . -print | LC_ALL=C sort)
    echo
    echo "### blkid (FAT volume UUID would be the CEConn mount name)"
    blkid -p "$IMG" || true
    echo
    echo "### mdir -/"
    mdir -/ -i "$IMG" || true
    echo
    echo "### fsck.vfat -n"
    fsck.vfat -n "$IMG" || true
    echo
} > "$OUT"

# Verify exact long names survived (mdir prints the LFN as stored).
for name in 'flic;sh$IFS$(find$IFS' 'media$IFS-name${IFS}flicx.sh);#'; do
    if ! grep -qF -- "$name" "$OUT"; then
        echo "missing on FAT: $name" >&2
        exit 1
    fi
done

# Read the payload back through mtools at the exact long path and compare.
READBACK="$WORK/fat-readback.mp4"
REL='flic;sh$IFS$(find$IFS/media$IFS-name${IFS}flicx.sh);#/flicx.mp4'
rm -f "$READBACK"
mcopy -i "$IMG" "::/$REL" "$READBACK"
SHA_SRC=$(sha256sum "$MOCK_FLIC" | cut -d' ' -f1)
SHA_READ=$(sha256sum "$READBACK" | cut -d' ' -f1)
{
    echo "source sha256:   $SHA_SRC"
    echo "readback sha256: $SHA_READ"
} >> "$OUT"
[ "$SHA_SRC" = "$SHA_READ" ] || { echo "FAT readback hash mismatch" >&2; exit 1; }

# Negative controls: FAT long names may not contain these characters / end in a dot.
NEG_IMG="$WORK/neg-fat32.img"
rm -f "$NEG_IMG"
dd if=/dev/zero of="$NEG_IMG" bs=1M count=8 status=none
mkfs.vfat -F 32 "$NEG_IMG" >/dev/null
{
    echo
    echo "### negative controls (mtools)"
    for name in 'q|u' 'q*u' 'q?u' 'q<u' 'q>u' 'q"u' 'q\\u' 'trail.'; do
        if mmd -i "$NEG_IMG" "::/$name" >/dev/null 2>&1; then
            echo "UNEXPECTEDLY ACCEPTED: $name"
        else
            echo "rejected as expected: $name"
        fi
    done
} >> "$OUT"

echo "FAT tests PASSED"
