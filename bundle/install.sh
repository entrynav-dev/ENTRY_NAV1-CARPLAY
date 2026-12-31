#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# FIS-safe offline installer for BMW F18 HU_ENTRYNAV Native CarPlay.
# Pure POSIX /bin/sh (busybox/ash safe). Never modifies any FIS-tracked OEM path.
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC_DIR="$SCRIPT_DIR"
TARGET_ROOT="/"
DRY_RUN=0
NO_CECONN_MASK=0
ENABLE_FDL_CHECK=0
EXT_MFI_DIR=""

usage() {
    cat <<'EOF'
Usage: install.sh [options]

Options:
  --root <dir>          Install under <dir> instead of / (no systemctl actions)
  --src <dir>           Source bundle directory (default: directory of install.sh)
  --dry-run             Print planned actions without writing files or invoking systemctl
  --no-ceconn-mask      Skip installing entrynav-ceconn-mask.service and etc/custom.conf
  --enable-fdl-check    Abort if /coding/HMI lacks REMOTE_HMI / A4A / A4A_REMOTE_APPS bits
  --mfi-dir <dir>       Provision external MFi certificate.p7b + identity.pk8 (0700/0600)
  -h, --help            Show this help text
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
        --src)
            [ $# -ge 2 ] || { echo "ERROR: --src requires a directory" >&2; exit 2; }
            SRC_DIR="$2"
            shift 2
            ;;
        --src=*)
            SRC_DIR="${1#--src=}"
            shift
            ;;
        --dry-run)
            DRY_RUN=1
            shift
            ;;
        --no-ceconn-mask)
            NO_CECONN_MASK=1
            shift
            ;;
        --enable-fdl-check)
            ENABLE_FDL_CHECK=1
            shift
            ;;
        --mfi-dir)
            [ $# -ge 2 ] || { echo "ERROR: --mfi-dir requires a directory" >&2; exit 2; }
            EXT_MFI_DIR="$2"
            shift 2
            ;;
        --mfi-dir=*)
            EXT_MFI_DIR="${1#--mfi-dir=}"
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

# Hard guard: refuse to ever touch FIS-tracked OEM paths.
assert_not_fis_tracked() {
    rel_path="$1"
    case "$rel_path" in
        /lib/systemd/system/HMI.service|\
        /lib/systemd/system/ceconn.service|\
        /lib/systemd/system/vmostd.service|\
        /lib/systemd/system/jack.service|\
        /etc/vmostd.conf|\
        /etc/fstab|\
        /bin/earlystarter|\
        /opt/hmi/bin/HmiMain3D|\
        /optmmc/hmi/bin/HmiMain3D|\
        /opt/hmi/lib/libAppFramework.A.so|\
        /optmmc/hmi/lib/libAppFramework.A.so|\
        /opt/system/bin/AudioRoutingManager|\
        /opt/ceconn/bin/ceconn|\
        /opt/ceconn/etc/custom.conf)
            echo "ERROR: refusing to modify FIS-tracked or OEM path: $rel_path" >&2
            exit 1
            ;;
    esac
}

MANIFEST_TMP=""
TMP_CONF=""
cleanup() {
    if [ -n "$MANIFEST_TMP" ] && [ -f "$MANIFEST_TMP" ]; then
        rm -f "$MANIFEST_TMP"
    fi
    if [ -n "$TMP_CONF" ] && [ -f "$TMP_CONF" ]; then
        rm -f "$TMP_CONF"
    fi
}
trap cleanup EXIT

record_path() {
    rel_path="$1"
    assert_not_fis_tracked "$rel_path"
    if [ "$DRY_RUN" -eq 0 ] && [ -n "$MANIFEST_TMP" ]; then
        printf '%s\n' "$rel_path" >> "$MANIFEST_TMP"
    fi
}

run_mkdir() {
    rel_dir="$1"
    mode="$2"
    assert_not_fis_tracked "$rel_dir"
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[dry-run] mkdir -p $PFX$rel_dir && chmod $mode $PFX$rel_dir"
        return 0
    fi
    mkdir -p "$PFX$rel_dir"
    chmod "$mode" "$PFX$rel_dir"
}

copy_file() {
    src="$1"
    rel_dst="$2"
    mode="$3"
    assert_not_fis_tracked "$rel_dst"
    if [ ! -f "$src" ]; then
        echo "ERROR: missing source file: $src" >&2
        exit 1
    fi
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[dry-run] install -m $mode $src -> $PFX$rel_dst"
        return 0
    fi
    dst_parent="$(dirname "$PFX$rel_dst")"
    mkdir -p "$dst_parent"
    cp "$src" "$PFX$rel_dst"
    chmod "$mode" "$PFX$rel_dst"
    record_path "$rel_dst"
}

make_symlink() {
    target="$1"
    rel_link="$2"
    assert_not_fis_tracked "$rel_link"
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[dry-run] ln -sf $target $PFX$rel_link"
        return 0
    fi
    link_parent="$(dirname "$PFX$rel_link")"
    mkdir -p "$link_parent"
    rm -f "$PFX$rel_link"
    ln -s "$target" "$PFX$rel_link"
    record_path "$rel_link"
}

read_byte_dec() {
    file="$1"
    offset="$2"
    if command -v od >/dev/null 2>&1; then
        od -An -tu1 -j "$offset" -N 1 "$file" 2>/dev/null | tr -d ' \t\r\n'
        return 0
    fi
    if command -v hexdump >/dev/null 2>&1; then
        hexdump -s "$offset" -n 1 -e '1/1 "%u"' "$file" 2>/dev/null | tr -d ' \t\r\n'
        return 0
    fi
    return 1
}

if [ "$ENABLE_FDL_CHECK" -eq 1 ]; then
    hmi_coding="$PFX/coding/HMI"
    if [ ! -f "$hmi_coding" ]; then
        echo "ERROR: --enable-fdl-check failed: $hmi_coding not found" >&2
        exit 1
    fi
    b6b="$(read_byte_dec "$hmi_coding" 107 || true)"
    b6c="$(read_byte_dec "$hmi_coding" 108 || true)"
    if [ -z "$b6b" ] || [ -z "$b6c" ]; then
        echo "ERROR: --enable-fdl-check failed: unable to read FDL bytes (need od or hexdump)" >&2
        exit 1
    fi
    if [ "$((b6b & 144))" -ne 144 ] || [ "$((b6c & 1))" -ne 1 ]; then
        printf 'ERROR: /coding/HMI FDL check failed (byte[0x6B]=0x%02X, byte[0x6C]=0x%02X)\n' "$b6b" "$b6c" >&2
        echo "Enable REMOTE_HMI=aktiv, A4A=aktiv, A4A_REMOTE_APPS=aktiv via E-Sys first." >&2
        exit 1
    fi
    echo "[install] FDL check PASS (REMOTE_HMI/A4A/A4A_REMOTE_APPS active)"
fi

if [ -n "$EXT_MFI_DIR" ]; then
    if [ ! -f "$EXT_MFI_DIR/certificate.p7b" ] || [ ! -f "$EXT_MFI_DIR/identity.pk8" ]; then
        echo "ERROR: --mfi-dir must contain both certificate.p7b and identity.pk8" >&2
        exit 1
    fi
fi

# Verify all required bundle files exist before writing anything.
for req in \
    entrynav_carplayd_entrynav \
    cp_usb_switch_entrynav \
    libEntryNavCarPlay.so \
    carplay-start.sh \
    EntryNavCarPlay.manifest \
    CarPlay.xml \
    entrynav-carplay.service
do
    if [ ! -f "$SRC_DIR/$req" ]; then
        echo "ERROR: missing required package file: $SRC_DIR/$req" >&2
        exit 1
    fi
done

if [ "$NO_CECONN_MASK" -eq 0 ]; then
    for req in entrynav-ceconn-mask.service ceconn-custom.conf.tmpl; do
        if [ ! -f "$SRC_DIR/$req" ]; then
            echo "ERROR: missing required ceconn mask file: $SRC_DIR/$req" >&2
            exit 1
        fi
    done
fi

generate_ceconn_custom_conf() {
    dst_rel="/aufs/kisu/entrynav_carplay/etc/custom.conf"
    live_conf="$PFX/opt/ceconn/etc/custom.conf"
    tmpl="$SRC_DIR/ceconn-custom.conf.tmpl"
    if [ "$IS_LIVE" -eq 1 ] && [ -f /aufs/opt/ceconn/etc/custom.conf ]; then
        live_conf="/aufs/opt/ceconn/etc/custom.conf"
    fi
    assert_not_fis_tracked "$dst_rel"
    if [ "$DRY_RUN" -eq 1 ]; then
        if [ -f "$live_conf" ]; then
            echo "[dry-run] derive $PFX$dst_rel from $live_conf (mask KDZ_PORT_PATH, set APPLE=NO)"
        else
            echo "[dry-run] install -m 0644 $tmpl -> $PFX$dst_rel"
        fi
        return 0
    fi
    if [ -f "$live_conf" ]; then
        # Write via temp file and cp (never '>' redirect or mv onto a bind-mount)
        # so live re-installs cannot truncate a same-inode source file.
        TMP_CONF="$(mktemp "${TMPDIR:-/tmp}/entrynav-ceconn-conf.XXXXXX")"
        if ! awk '
            BEGIN { kdz=0; apple=0 }
            /^KDZ_PORT_PATH=/ { print "KDZ_PORT_PATH=/devices/platform/disabled_usb1"; kdz=1; next }
            /^APPLE=/         { print "APPLE=NO"; apple=1; next }
            { print }
            END {
                if (!kdz)   print "KDZ_PORT_PATH=/devices/platform/disabled_usb1"
                if (!apple) print "APPLE=NO"
            }
        ' "$live_conf" > "$TMP_CONF"; then
            echo "ERROR: failed to generate custom.conf from $live_conf" >&2
            rm -f "$TMP_CONF"
            TMP_CONF=""
            exit 1
        fi
        if [ ! -s "$TMP_CONF" ] || ! grep -q '^DBUS=' "$TMP_CONF"; then
            echo "ERROR: generated custom.conf from $live_conf is empty or missing DBUS=" >&2
            rm -f "$TMP_CONF"
            TMP_CONF=""
            exit 1
        fi
        mkdir -p "$(dirname "$PFX$dst_rel")"
        cp "$TMP_CONF" "$PFX$dst_rel"
        rm -f "$TMP_CONF"
        TMP_CONF=""
        chmod 0644 "$PFX$dst_rel"
        record_path "$dst_rel"
    else
        copy_file "$tmpl" "$dst_rel" 0644
    fi
}

if [ "$DRY_RUN" -eq 0 ]; then
    MANIFEST_TMP="$(mktemp "${TMPDIR:-/tmp}/entrynav-carplay-manifest.XXXXXX")"
fi

echo "[install] Installing EntryNav CarPlay into root=${TARGET_ROOT} (dry-run=${DRY_RUN})"

# 1. Persistent exec payload under /aufs/kisu/entrynav_carplay/
run_mkdir /aufs/kisu/entrynav_carplay 0755
run_mkdir /aufs/kisu/entrynav_carplay/state 0700
run_mkdir /aufs/kisu/entrynav_carplay/etc 0755

copy_file "$SRC_DIR/entrynav_carplayd_entrynav" /aufs/kisu/entrynav_carplay/entrynav_carplayd_entrynav 0755
copy_file "$SRC_DIR/cp_usb_switch_entrynav"     /aufs/kisu/entrynav_carplay/cp_usb_switch_entrynav     0755
copy_file "$SRC_DIR/libEntryNavCarPlay.so"      /aufs/kisu/entrynav_carplay/libEntryNavCarPlay.so      0755
copy_file "$SRC_DIR/carplay-start.sh"           /aufs/kisu/entrynav_carplay/carplay-start.sh           0755
if [ -f "$SRC_DIR/uninstall.sh" ]; then
    copy_file "$SRC_DIR/uninstall.sh" /aufs/kisu/entrynav_carplay/uninstall.sh 0755
fi

# 2. Optional external MFi credentials provisioned on-target only (never bundled)
if [ -n "$EXT_MFI_DIR" ]; then
    run_mkdir /aufs/kisu/entrynav_carplay/mfi 0700
    copy_file "$EXT_MFI_DIR/certificate.p7b" /aufs/kisu/entrynav_carplay/mfi/certificate.p7b 0600
    copy_file "$EXT_MFI_DIR/identity.pk8"    /aufs/kisu/entrynav_carplay/mfi/identity.pk8    0600
    echo "[install] Provisioned external MFi identity into /aufs/kisu/entrynav_carplay/mfi (0700/0600)"
fi

# 3. RHMI plugin metadata under /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/ (no .so on /var!)
run_mkdir /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay 0755
copy_file "$SRC_DIR/EntryNavCarPlay.manifest" /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/EntryNavCarPlay.manifest 0644
copy_file "$SRC_DIR/CarPlay.xml"              /var/opt/hmi/data/rw/Plugins/EntryNavCarPlay/CarPlay.xml              0644

# 4. Systemd units under /lib/systemd/system/ (SYSTEMD_UNIT_PATH, 0 FIS entries)
run_mkdir /lib/systemd/system 0755
run_mkdir /lib/systemd/system/entertainment.target.wants 0755
copy_file "$SRC_DIR/entrynav-carplay.service" /lib/systemd/system/entrynav-carplay.service 0644
make_symlink ../entrynav-carplay.service /lib/systemd/system/entertainment.target.wants/entrynav-carplay.service

if [ "$NO_CECONN_MASK" -eq 0 ]; then
    generate_ceconn_custom_conf
    run_mkdir /lib/systemd/system/start.target.wants 0755
    copy_file "$SRC_DIR/entrynav-ceconn-mask.service" /lib/systemd/system/entrynav-ceconn-mask.service 0644
    make_symlink ../entrynav-ceconn-mask.service /lib/systemd/system/start.target.wants/entrynav-ceconn-mask.service
fi

# 5. Deterministic install manifest for audit & rollback
MANIFEST_REL="/aufs/kisu/entrynav_carplay/.installed_manifest"
if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] write $PFX$MANIFEST_REL"
else
    printf '%s\n' "$MANIFEST_REL" >> "$MANIFEST_TMP"
    cp "$MANIFEST_TMP" "$PFX$MANIFEST_REL"
    chmod 0644 "$PFX$MANIFEST_REL"
fi

# 6. Activate systemd units ONLY on live target (/)
if [ "$IS_LIVE" -eq 1 ] && [ "$DRY_RUN" -eq 0 ]; then
    if command -v systemctl >/dev/null 2>&1; then
        echo "[install] Reloading systemd and starting services..."
        systemctl daemon-reload
        if [ "$NO_CECONN_MASK" -eq 0 ]; then
            systemctl start entrynav-ceconn-mask.service || echo "[install] WARN: entrynav-ceconn-mask.service start returned non-zero (check status)"
        fi
        systemctl start entrynav-carplay.service || echo "[install] WARN: entrynav-carplay.service start returned non-zero (check status)"
    else
        echo "[install] WARN: systemctl not found; reboot or start daemon manually"
    fi
    echo "[install] NOTE: restart ceconn.service and HMI.service (or reboot) for bind-mount and manifest changes to take effect."
else
    echo "[install] Offline/dry-run mode: skipped systemctl daemon-reload/start"
fi

echo "[install] Done."
