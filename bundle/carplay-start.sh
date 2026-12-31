#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# POSIX /bin/sh launcher for entrynav_carplayd_entrynav on HU_ENTRYNAV.
# Runs from /aufs/kisu/entrynav_carplay (ext4 rw,exec, zero FIS entries).
set -eu

CARPLAY_HOME="${CARPLAY_HOME:-/aufs/kisu/entrynav_carplay}"
ENV_FILE="${CARPLAY_ENV_FILE:-$CARPLAY_HOME/etc/carplay.env}"

if [ -f "$ENV_FILE" ]; then
    # shellcheck disable=SC1090
    . "$ENV_FILE"
fi

STATE_DIR="${CARPLAY_STATE_DIR:-$CARPLAY_HOME/state}"
MFI_DIR="${CARPLAY_MFI_DIR:-$CARPLAY_HOME/mfi}"
ACP_I2C="${CARPLAY_ACP_I2C:-/dev/i2c-0}"
RHMI_SOCK="${CARPLAY_RHMI_SOCK:-/tmp/entrynav-rhmi.sock}"
DAEMON_BIN="${CARPLAY_DAEMON_BIN:-$CARPLAY_HOME/entrynav_carplayd_entrynav}"

if [ ! -d "$STATE_DIR" ]; then
    mkdir -p "$STATE_DIR"
    chmod 0700 "$STATE_DIR" 2>/dev/null || true
fi

# Ensure libjack.so.0 / media libs are discoverable for ALSA-over-JACK PCMs
# (dev_a4a/dev_a4a_mix/dev_mic) and libspeexdsp.so.1.
for libdir in /opt/system/lib /opt/media/lib; do
    if [ -d "$libdir" ]; then
        case ":${LD_LIBRARY_PATH:-}:" in
            *:"$libdir":*) ;;
            *) LD_LIBRARY_PATH="$libdir${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ;;
        esac
    fi
done
if [ -n "${LD_LIBRARY_PATH:-}" ]; then
    export LD_LIBRARY_PATH
fi

# Ensure USB CDC NCM kernel modules are loaded before spawning the daemon.
if [ ! -d /sys/module/cdc_ncm ]; then
    kver="$(uname -r 2>/dev/null || echo "")"
    for kmod in usbnet cdc_ncm; do
        [ -d "/sys/module/$kmod" ] && continue
        if command -v modprobe >/dev/null 2>&1 && modprobe "$kmod" 2>/dev/null; then
            continue
        fi
        loaded=0
        if [ -n "$kver" ]; then
            for kdir in \
                "/opt/system/lib/modules/$kver/kernel/drivers/net/usb" \
                "/lib/modules/$kver/kernel/drivers/net/usb"; do
                if [ -f "$kdir/${kmod}.ko" ]; then
                    if command -v insmod >/dev/null 2>&1 && insmod "$kdir/${kmod}.ko" 2>/dev/null; then
                        loaded=1
                        break
                    fi
                fi
            done
        fi
        if [ "$loaded" -eq 0 ] && [ ! -d "/sys/module/$kmod" ]; then
            echo "[carplay-start] WARN: kernel module ${kmod}.ko unavailable (continuing)" >&2
        fi
    done
fi

set -- --mode usb \
    --state-dir "$STATE_DIR" \
    --rhmi-sock "$RHMI_SOCK"

# Daemon default is 30 fps; only pass --max-fps when explicitly set in
# carplay.env so persisted settings.json (OPT 203) is not overridden.
if [ -n "${CARPLAY_MAX_FPS:-}" ]; then
    set -- "$@" --max-fps "$CARPLAY_MAX_FPS"
fi

# Auto-detect MFi identity mode:
#   1) Software MFi 3.0 identity (if externally provisioned on-target at install time)
#   2) OEM hardware ACP 2.0C over /dev/i2c-0 (default real-car path)
if [ -f "$MFI_DIR/certificate.p7b" ] && [ -f "$MFI_DIR/identity.pk8" ]; then
    set -- "$@" --mfi-dir "$MFI_DIR"
else
    set -- "$@" --acp-i2c "$ACP_I2C"
fi

if [ -n "${CARPLAY_WIDTH:-}" ]; then
    set -- "$@" --width "$CARPLAY_WIDTH"
fi
if [ -n "${CARPLAY_HEIGHT:-}" ]; then
    set -- "$@" --height "$CARPLAY_HEIGHT"
fi
if [ -n "${CARPLAY_IFACE:-}" ]; then
    set -- "$@" --iface "$CARPLAY_IFACE"
fi
if [ "${CARPLAY_RHD:-0}" = "1" ]; then
    set -- "$@" --rhd
fi
if [ "${CARPLAY_NO_CORNER_MASKS:-0}" = "1" ]; then
    set -- "$@" --no-corner-masks
fi
if [ -n "${CARPLAY_VIDEO_BACKEND:-}" ]; then
    set -- "$@" --video-backend "$CARPLAY_VIDEO_BACKEND"
fi
if [ -n "${CARPLAY_AUDIO_BACKEND:-}" ]; then
    set -- "$@" --audio-backend "$CARPLAY_AUDIO_BACKEND"
fi
if [ -n "${CARPLAY_VMOST_MODE:-}" ]; then
    set -- "$@" --vmost-mode "$CARPLAY_VMOST_MODE"
fi
if [ -n "${CARPLAY_EXTRA_ARGS:-}" ]; then
    # Intentional word splitting for optional operator-supplied flags.
    # shellcheck disable=SC2086
    set -- "$@" $CARPLAY_EXTRA_ARGS
fi

exec "$DAEMON_BIN" "$@"
