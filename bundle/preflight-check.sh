#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Read-only preflight check for BMW F18 HU_ENTRYNAV CarPlay installation.
# Pure POSIX /bin/sh (busybox/ash safe). Supports --root <dir> for offline checks.
set -u

TARGET_ROOT="/"

usage() {
    cat <<'EOF'
Usage: preflight-check.sh [--root <dir>]

Strictly read-only compatibility check for HU_ENTRYNAV CarPlay deployment.
Options:
  --root <dir>   Inspect an extracted rootfs tree instead of /
  -h, --help     Show this help text
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --root)
            if [ $# -lt 2 ]; then
                echo "ERROR: --root requires a directory argument" >&2
                exit 2
            fi
            TARGET_ROOT="$2"
            shift 2
            ;;
        --root=*)
            TARGET_ROOT="${1#--root=}"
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

# Normalize root prefix so PFX="" when TARGET_ROOT="/"
case "$TARGET_ROOT" in
    /) PFX=""; IS_LIVE=1 ;;
    *) PFX="${TARGET_ROOT%/}"; IS_LIVE=0 ;;
esac

PASS_COUNT=0
WARN_COUNT=0
FAIL_COUNT=0

report() {
    status="$1"
    label="$2"
    detail="$3"
    case "$status" in
        PASS) PASS_COUNT=$((PASS_COUNT + 1)) ;;
        WARN) WARN_COUNT=$((WARN_COUNT + 1)) ;;
        FAIL) FAIL_COUNT=$((FAIL_COUNT + 1)) ;;
    esac
    printf '[%-4s] %-28s %s\n' "$status" "$label" "$detail"
}

find_in_dirs() {
    name="$1"
    shift
    for d in "$@"; do
        if [ -e "$PFX$d/$name" ]; then
            printf '%s\n' "$d/$name"
            return 0
        fi
    done
    return 1
}

find_kmod() {
    mod="$1"
    for base in "$PFX/lib/modules" "$PFX/opt/system/lib/modules"; do
        if [ -d "$base" ]; then
            found="$(find "$base" -name "$mod" 2>/dev/null | head -n 1 || true)"
            if [ -n "$found" ]; then
                printf '%s\n' "${found#"$PFX"}"
                return 0
            fi
        fi
    done
    return 1
}

read_byte_dec() {
    file="$1"
    offset="$2"
    if command -v od >/dev/null 2>&1; then
        od -An -tu1 -j "$offset" -N 1 "$file" 2>/dev/null | tr -d ' \t\r\n'
        return 0
    fi
    if command -v hexdump >/dev/null 2>&1; then
        hex="$(hexdump -s "$offset" -n 1 -e '1/1 "%u"' "$file" 2>/dev/null | tr -d ' \t\r\n')"
        printf '%s' "$hex"
        return 0
    fi
    return 1
}

echo "=== HU_ENTRYNAV CarPlay Preflight Check (root: ${TARGET_ROOT}) ==="

# 1. Kernel version
if [ "$IS_LIVE" -eq 1 ]; then
    kver="$(uname -r 2>/dev/null || echo unknown)"
    case "$kver" in
        3.1.10*) report PASS "Kernel version" "$kver (expected EntryNav 3.1.10)" ;;
        *)       report WARN "Kernel version" "$kver (target baseline is 3.1.10-WR3.0.2ax_standard)" ;;
    esac
else
    modver=""
    for mdir in "$PFX/opt/system/lib/modules" "$PFX/lib/modules"; do
        if [ -d "$mdir" ]; then
            for sub in "$mdir"/*; do
                if [ -d "$sub" ]; then
                    modver="$(basename "$sub")"
                    break
                fi
            done
        fi
        [ -n "$modver" ] && break
    done
    if [ -n "$modver" ]; then
        report PASS "Kernel modules dir" "$modver (offline rootfs)"
    else
        report WARN "Kernel modules dir" "not found under offline rootfs"
    fi
fi

# 2. CPU VFPv3-D16 / NEON
if [ "$IS_LIVE" -eq 1 ] && [ -r /proc/cpuinfo ]; then
    feats="$(grep -i '^Features' /proc/cpuinfo 2>/dev/null | head -n 1 || true)"
    has_vfp=0
    has_neon=0
    case "$feats" in
        *vfpv3d16*|*vfpv3*) has_vfp=1 ;;
    esac
    case "$feats" in
        *neon*) has_neon=1 ;;
    esac
    if [ "$has_vfp" -eq 1 ] && [ "$has_neon" -eq 0 ]; then
        report PASS "CPU FPU / SIMD" "VFPv3-D16 present, no NEON (Tegra 2 match)"
    elif [ "$has_vfp" -eq 1 ] && [ "$has_neon" -eq 1 ]; then
        report WARN "CPU FPU / SIMD" "VFPv3 + NEON present (non-Tegra2 CPU; VFPv3-D16 build still runs)"
    else
        report WARN "CPU FPU / SIMD" "unexpected Features line: ${feats:-<empty>}"
    fi
else
    report WARN "CPU FPU / SIMD" "skipped in offline --root mode"
fi

# 3. /aufs/kisu writable & exec
kisu_dir="$PFX/aufs/kisu"
if [ -d "$kisu_dir" ]; then
    if [ "$IS_LIVE" -eq 1 ] && [ -r /proc/mounts ]; then
        kisu_opts="$(awk '$2=="/aufs/kisu"{print $4; found=1} END{if(!found) print ""}' /proc/mounts 2>/dev/null)"
        if [ -n "$kisu_opts" ]; then
            case ",$kisu_opts," in
                *,noexec,*) report FAIL "/aufs/kisu mount" "mounted noexec ($kisu_opts)" ;;
                *,ro,*)     report FAIL "/aufs/kisu mount" "mounted read-only ($kisu_opts)" ;;
                *)          report PASS "/aufs/kisu mount" "rw,exec ($kisu_opts)" ;;
            esac
        elif [ -w "$kisu_dir" ]; then
            report WARN "/aufs/kisu mount" "directory writable; mount entry not listed separately in /proc/mounts"
        else
            report FAIL "/aufs/kisu mount" "directory exists but is not writable"
        fi
    elif [ -w "$kisu_dir" ]; then
        report PASS "/aufs/kisu dir" "exists and writable (offline mode)"
    else
        report FAIL "/aufs/kisu dir" "exists but not writable"
    fi
else
    report FAIL "/aufs/kisu dir" "missing ($kisu_dir)"
fi

# 4. /var mount flags (noexec is expected on real EntryNav)
if [ "$IS_LIVE" -eq 1 ] && [ -r /proc/mounts ]; then
    var_opts="$(awk '$2=="/var"{print $4; found=1} END{if(!found) print ""}' /proc/mounts 2>/dev/null)"
    if [ -n "$var_opts" ]; then
        case ",$var_opts," in
            *,noexec,*) report WARN "/var mount" "noexec ($var_opts) - expected; .so lives in /aufs/kisu" ;;
            *)          report PASS "/var mount" "exec enabled ($var_opts)" ;;
        esac
    else
        report WARN "/var mount" "no separate /var mount entry in /proc/mounts"
    fi
else
    if [ -d "$PFX/var/opt/hmi/data/rw" ]; then
        report PASS "/var/opt/hmi/data/rw" "exists (mount flags unchecked offline)"
    else
        report WARN "/var/opt/hmi/data/rw" "not yet created (install.sh creates Plugins/EntryNavCarPlay)"
    fi
fi

# 5. Kernel modules: cdc_ncm.ko, usbnet.ko, tun.ko
for kmod in cdc_ncm.ko usbnet.ko tun.ko; do
    kpath="$(find_kmod "$kmod" || true)"
    if [ -n "$kpath" ]; then
        report PASS "kmod $kmod" "$kpath"
    elif [ "$kmod" = "tun.ko" ]; then
        report WARN "kmod $kmod" "missing (optional userspace NCM fallback)"
    else
        report FAIL "kmod $kmod" "missing"
    fi
done

# 6. Dynamic linker
if [ -e "$PFX/lib/ld-linux-armhf.so.3" ]; then
    report PASS "ld-linux-armhf.so.3" "/lib/ld-linux-armhf.so.3"
else
    report FAIL "ld-linux-armhf.so.3" "missing"
fi

# 7. Required shared libraries
for lib in libcrypto.so.1.0.0 libssl.so.1.0.0 libilmClient.so libnvomx.so libasound.so.2 libvmostclient.so.1 libEGL.so libGLESv2.so libX11.so.6 libjack.so.0 libspeexdsp.so.1; do
    lpath="$(find_in_dirs "$lib" /lib /usr/lib /opt/system/lib /opt/hmi/lib /opt/media/lib /optmmc/hmi/lib || true)"
    if [ -n "$lpath" ]; then
        report PASS "lib $lib" "$lpath"
    else
        case "$lib" in
            libssl.so.1.0.0|libnvomx.so|libilmClient.so|libEGL.so|libGLESv2.so|libX11.so.6|libjack.so.0|libspeexdsp.so.1)
                report WARN "lib $lib" "not found in standard library paths"
                ;;
            *)
                report FAIL "lib $lib" "not found in standard library paths"
                ;;
        esac
    fi
done

# 8. Hardware ACP 2.0C I2C device
if [ -e "$PFX/dev/i2c-0" ]; then
    report PASS "ACP I2C /dev/i2c-0" "present"
else
    if [ "$IS_LIVE" -eq 1 ]; then
        report FAIL "ACP I2C /dev/i2c-0" "missing (OEM hardware ACP 2.0C unavailable)"
    else
        report WARN "ACP I2C /dev/i2c-0" "absent in offline rootfs (normal)"
    fi
fi

# 9. ceconn custom.conf
if [ -f "$PFX/opt/ceconn/etc/custom.conf" ]; then
    report PASS "ceconn custom.conf" "/opt/ceconn/etc/custom.conf present"
else
    report WARN "ceconn custom.conf" "/opt/ceconn/etc/custom.conf missing"
fi

# 10. /coding/HMI FDL bits (byte[0x6B] & 0x90, byte[0x6C] & 0x01)
hmi_coding="$PFX/coding/HMI"
if [ -f "$hmi_coding" ]; then
    b6b="$(read_byte_dec "$hmi_coding" 107 || true)"
    b6c="$(read_byte_dec "$hmi_coding" 108 || true)"
    if [ -n "$b6b" ] && [ -n "$b6c" ]; then
        ok_6b=$((b6b & 144))   # 0x90 = va_REMOTE_HMI (0x10) | va_A4A (0x80)
        ok_6c=$((b6c & 1))     # 0x01 = va_A4A_REMOTE_APPS
        if [ "$ok_6b" -eq 144 ] && [ "$ok_6c" -eq 1 ]; then
            report PASS "/coding/HMI FDL" "byte[0x6B]=$(printf '0x%02X' "$b6b") byte[0x6C]=$(printf '0x%02X' "$b6c") (REMOTE_HMI/A4A/REMOTE_APPS active)"
        else
            report WARN "/coding/HMI FDL" "byte[0x6B]=$(printf '0x%02X' "$b6b") byte[0x6C]=$(printf '0x%02X' "$b6c") (need 0x6B&0x90==0x90 and 0x6C&0x01==0x01)"
        fi
    else
        report WARN "/coding/HMI FDL" "present but od/hexdump unavailable to inspect bytes"
    fi
else
    report WARN "/coding/HMI FDL" "/coding/HMI not found"
fi

echo "=== Summary: PASS=$PASS_COUNT WARN=$WARN_COUNT FAIL=$FAIL_COUNT ==="
if [ "$FAIL_COUNT" -gt 0 ]; then
    exit 1
fi
exit 0
