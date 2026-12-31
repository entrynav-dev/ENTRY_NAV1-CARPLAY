#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Deterministic rollback / uninstaller for BMW F18 HU_ENTRYNAV Native CarPlay.
# Pure POSIX /bin/sh (busybox/ash safe).
set -eu

TARGET_ROOT="/"
PURGE_STATE=0
DRY_RUN=0

usage() {
    cat <<'EOF'
Usage: uninstall.sh [options]

Options:
  --root <dir>     Uninstall from <dir> instead of / (no systemctl/umount actions)
  --purge-state    Also delete /aufs/kisu/entrynav_carplay/state and mfi/
  --dry-run        Print planned actions without removing files
  -h, --help       Show this help text
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --root)
            [ $# -ge 2 ] || { echo "ERROR: --root requires a directory" >&2; exit 2; }
            TARGET_ROOT="$2"
            shift 2
            ;;
        --root=*)
            TARGET_ROOT="${1#--root=}"
            shift
            ;;
        --purge-state)
            PURGE_STATE=1
            shift
            ;;
        --dry-run)
            DRY_RUN=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "ERROR: unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

case "$TARGET_ROOT" in
    /) PFX=""; IS_LIVE=1 ;;
    *) PFX="${TARGET_ROOT%/}"; IS_LIVE=0 ;;
esac

rm_path() {
    rel_path="$1"
    full="$PFX$rel_path"
    if [ ! -e "$full" ] && [ ! -L "$full" ]; then
        return 0
    fi
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[dry-run] rm -rf $full"
        return 0
    fi
    rm -rf "$full"
}

echo "[uninstall] Removing EntryNav CarPlay from root=${TARGET_ROOT} (purge-state=${PURGE_STATE}, dry-run=${DRY_RUN})"

# 1. Stop services & release bind mount ONLY on live target (/)
if [ "$IS_LIVE" -eq 1 ] && [ "$DRY_RUN" -eq 0 ]; then
    if command -v systemctl >/dev/null 2>&1; then
        systemctl stop entrynav-carplay.service 2>/dev/null || true
        systemctl stop entrynav-ceconn-mask.service 2>/dev/null || true
    fi
    if [ -r /proc/mounts ] && awk '$2=="/opt/ceconn/etc/custom.conf"{found=1} END{exit !found}' /proc/mounts 2>/dev/null; then
        umount /opt/ceconn/etc/custom.conf 2>/dev/null || true
    fi
fi

# 2. Remove systemd units and wants symlinks
rm_path /lib/systemd/system/entertainment.target.wants/entrynav-carplay.service
rm_path /lib/systemd/system/start.target.wants/entrynav-ceconn-mask.service
rm_path /lib/systemd/system/entrynav-carplay.service
rm_path /lib/systemd/system/entrynav-ceconn-mask.service

# 3. Remove RHMI plugin metadata under /var
rm_path /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay

# 4. Remove executable payload under /aufs/kisu/entrynav_carplay/
rm_path /aufs/kisu/entrynav_carplay/entrynav_carplayd_entrynav
rm_path /aufs/kisu/entrynav_carplay/cp_usb_switch_entrynav
rm_path /aufs/kisu/entrynav_carplay/libEntryNavCarPlay.so
rm_path /aufs/kisu/entrynav_carplay/carplay-start.sh
rm_path /aufs/kisu/entrynav_carplay/uninstall.sh
rm_path /aufs/kisu/entrynav_carplay/.installed_manifest
rm_path /aufs/kisu/entrynav_carplay/etc

if [ "$PURGE_STATE" -eq 1 ]; then
    rm_path /aufs/kisu/entrynav_carplay/state
    rm_path /aufs/kisu/entrynav_carplay/mfi
    rm_path /aufs/kisu/entrynav_carplay
else
    # Clean directory only if empty (preserves state/ and optional mfi/).
    if [ "$DRY_RUN" -eq 0 ] && [ -d "$PFX/aufs/kisu/entrynav_carplay" ]; then
        rmdir "$PFX/aufs/kisu/entrynav_carplay" 2>/dev/null || true
    fi
fi

# 5. Reload systemd ONLY on live target (/)
if [ "$IS_LIVE" -eq 1 ] && [ "$DRY_RUN" -eq 0 ]; then
    if command -v systemctl >/dev/null 2>&1; then
        systemctl daemon-reload
    fi
    echo "[uninstall] Rollback complete. Run 'systemctl restart ceconn.service && systemctl restart HMI.service' to restore OEM state immediately."
else
    echo "[uninstall] Offline/dry-run rollback complete."
fi
