#!/bin/sh
# Rebuild the car26 W1 FLIC USB payload with the custom root stage.
#
# Usage: scripts/car26-2026-12-28/build_car26_flic.sh [output.mp4]
# Requires: ~/.f31-carplay-installer/ssh/id_rsa.pub (or set FLIC_PUBKEY).
# The private key is never read by the builder and never committed.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
OUT=${1:-"$REPO/../car26-flic/p.mp4"}
PUBKEY=${FLIC_PUBKEY:-"$HOME/.f31-carplay-installer/ssh/id_rsa.pub"}

if [ ! -f "$PUBKEY" ]; then
    echo "build_car26_flic: public key not found: $PUBKEY" >&2
    exit 2
fi

mkdir -p "$(dirname "$OUT")"
cd "$REPO"
python3 exploit/flic_stock/build_usb_payload.py \
    --out "$OUT" \
    --exploit w1-cmd \
    --root-stage exploit/flic_stock/root_stage_car26.sh \
    --pubkey-file "$PUBKEY" \
    --filename p.mp4

shasum -a 256 "$OUT"
