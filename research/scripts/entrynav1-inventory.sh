#!/bin/sh
# entrynav1-inventory.sh - read-only inventory for a bench HU_ENTRYNAV (EntryNav 1).
# SPDX-License-Identifier: GPL-3.0-only
#
# Usage (after you already have a shell on the bench unit):
#   sh entrynav1-inventory.sh > entrynav1-inventory.txt 2>&1
#
# This script only reads. It does not write files, change settings, probe the
# network, unload modules or touch the flash. It is intended for a bench unit
# on a static, safe surface. Review the output before sharing: it can contain
# a hostname, serial numbers in /sys, installed app names and vehicle coding.
# No VIN is explicitly requested, but paths below may expose vehicle data.

LC_ALL=C

section() { printf '\n\n===== %s =====\n' "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }
show_file() {
    # Keep output bounded and never fail the script for a missing path.
    f=$1; n=${2:-200}
    if [ -r "$f" ]; then
        printf -- '--- %s (first %s lines) ---\n' "$f" "$n"
        head -n "$n" "$f" 2>/dev/null
    else
        printf -- '--- %s: absent/unreadable ---\n' "$f"
    fi
}
show_ls() {
    # Show exact paths; useful for symlinks/devices/directories.
    printf -- '--- ls -ld %s ---\n' "$*"
    ls -ld "$@" 2>&1
}
show_find() {
    # $1=dir, $2=maxdepth, $3=max lines
    d=$1; md=${2:-2}; lim=${3:-160}
    if [ -d "$d" ]; then
        printf -- '--- find %s -maxdepth %s (first %s entries) ---\n' "$d" "$md" "$lim"
        find "$d" -maxdepth "$md" -print 2>/dev/null | head -n "$lim"
    else
        printf -- '--- %s: absent ---\n' "$d"
    fi
}

section "Collector"
printf 'date (UTC): '; date -u '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || date
printf 'uid/gid: '; id 2>/dev/null || echo unknown
printf 'hostname: '; hostname 2>/dev/null || echo unknown
printf 'cwd: '; pwd 2>/dev/null || echo unknown
printf 'warning: read-only inventory; review before publishing\n'

section "Kernel / ABI"
uname -a 2>&1
show_file /proc/version 80
show_file /proc/cmdline 5
if have getconf; then printf 'getconf GNU_LIBC_VERSION: '; getconf GNU_LIBC_VERSION 2>&1; fi
if have file; then printf 'file /bin/sh: '; file /bin/sh 2>&1; fi
if have readelf; then
    printf -- '--- readelf -h /bin/sh (ELF class/machine/flags) ---\n'
    readelf -h /bin/sh 2>&1 | head -n 40
fi
if have ldd; then
    printf -- '--- ldd --version (first 2 lines) ---\n'
    ldd --version 2>&1 | head -n 2
fi

section "CPU / device tree"
show_file /proc/cpuinfo 90
for p in /proc/device-tree/compatible /proc/device-tree/model /sys/firmware/devicetree/base/compatible /sys/firmware/devicetree/base/model; do
    if [ -r "$p" ]; then
        printf -- '--- %s (NULs shown as spaces) ---\n' "$p"
        tr '\000' ' ' < "$p" 2>/dev/null; printf '\n'
    fi
done

section "Memory / storage / mounts"
show_file /proc/meminfo 30
show_file /proc/swaps 20
show_file /proc/partitions 80
show_ls /dev/mmcblk* /dev/mtd* /dev/mtdblock* /dev/nand* /dev/sd* /dev/nvme* 2>&1
show_ls /sys/class/mmc_host /sys/class/block /sys/class/mtd 2>&1
show_find /sys/class/mmc_host 2 80
show_find /sys/class/mtd 2 80
if have df; then printf -- '--- df -h ---\n'; df -h 2>&1 | head -n 80; fi
if [ -r /proc/mounts ]; then printf -- '--- /proc/mounts ---\n'; cat /proc/mounts 2>&1; fi

section "Graphics / display"
show_ls /dev/fb* /dev/dri /dev/fb0 2>&1
for f in /proc/fb /sys/class/graphics/*/name /sys/class/graphics/*/virtual_size /sys/class/graphics/*/stride; do
    if [ -r "$f" ]; then printf -- '--- %s ---\n' "$f"; head -n 12 "$f" 2>/dev/null; fi
done
if have fbset; then printf -- '--- fbset -i (first 60 lines) ---\n'; fbset -i 2>&1 | head -n 60; else echo 'fbset: not present'; fi
if have xrandr; then printf -- '--- xrandr ---\n'; xrandr 2>&1 | head -n 40; else echo 'xrandr: not present'; fi

section "Audio"
for f in /proc/asound/cards /proc/asound/pcm /proc/asound/devices /etc/asound.conf /usr/share/alsa/alsa.conf; do show_file "$f" 100; done
show_ls /dev/snd /dev/dsp /dev/mixer 2>&1
if have aplay; then printf -- '--- aplay -l ---\n'; aplay -l 2>&1 | head -n 60; fi
if have arecord; then printf -- '--- arecord -l ---\n'; arecord -l 2>&1 | head -n 60; fi
if have pactl; then printf -- '--- pactl info (first 20 lines) ---\n'; pactl info 2>&1 | head -n 20; fi

section "Input / HMI / buses"
show_ls /dev/input /dev/input/* /dev/i2c-* /dev/spidev* /dev/ttyS* /dev/ttyUSB* /dev/ttyACM* 2>&1
show_file /proc/bus/input/devices 160
for f in /proc/bus/input/devices /sys/class/input/event*/device/name; do
    if [ -r "$f" ]; then printf -- '--- %s ---\n' "$f"; head -n 30 "$f" 2>/dev/null; fi
done
if have i2cdetect; then printf -- '--- i2cdetect -l (read-only bus list) ---\n'; i2cdetect -l 2>&1; else echo 'i2cdetect: not present'; fi

section "USB"
if [ -d /sys/bus/usb/devices ]; then
    printf -- '--- /sys/bus/usb/devices ---\n'
    ls -l /sys/bus/usb/devices 2>&1 | head -n 80
    for d in /sys/bus/usb/devices/*; do
        [ -d "$d" ] || continue
        for f in idVendor idProduct manufacturer product bDeviceClass bNumConfigurations; do
            [ -r "$d/$f" ] && printf '%s/%s: ' "$d" "$f" && head -n 1 "$d/$f" 2>/dev/null
        done
    done
else
    echo '/sys/bus/usb/devices: absent'
fi
show_ls /dev/bus/usb /dev/bus/usb/*/* /dev/usb 2>&1
show_file /proc/bus/usb/devices 80

section "Network interfaces (passive only; no scan)"
if have ip; then printf -- '--- ip addr (passive) ---\n'; ip addr 2>&1 | head -n 80; else ifconfig -a 2>&1 | head -n 80; fi
show_file /etc/hosts 20
if [ -r /proc/net/route ]; then printf -- '--- /proc/net/route ---\n'; cat /proc/net/route 2>&1; fi
if have ss; then printf -- '--- ss -lntup (listening sockets, first 50) ---\n'; ss -lntup 2>&1 | head -n 50; elif have netstat; then netstat -lntup 2>&1 | head -n 50; fi

section "Libraries (ldconfig cache if available)"
if have ldconfig; then
    ldconfig -p 2>/dev/null | grep -Ei 'bwi|apple|iap|carplay|airplay|asound|vmost|vmostclient|xsvideo|wayland|layermanager|ilm|egl|gles|gbm|drm|avcodec|avformat|gst|openmax|omx|usb-1|udev|jack|glib-2|pthread|stdc\+\+' | head -n 220
else
    echo 'ldconfig: not present'
fi
for d in /usr/lib /lib /usr/local/lib /opt; do
    if [ -d "$d" ]; then
        printf -- '--- top-level library-ish matches in %s ---\n' "$d"
        find "$d" -maxdepth 4 -type f \( -name 'libBMWi*' -o -name 'libApple*' -o -name '*carplay*' -o -name '*CarPlay*' -o -name 'libvmost*' -o -name 'libxsvideo*' -o -name 'libasound*' -o -name '*layer*' \) -print 2>/dev/null | head -n 80
    fi
done

section "Processes / services"
if have ps; then
    printf -- '--- ps w (first 160 lines) ---\n'
    ps w 2>&1 | head -n 160
fi
show_ls /etc/systemd/system /lib/systemd/system /etc/init.d 2>&1
for d in /opt /opt/hmi /opt/app /usr/local /var/local/data /etc/udev/rules.d /run /var/run; do show_find "$d" 2 80; done

section "Startup / app / package clues (read-only listing)"
show_file /etc/os-release 40
show_file /etc/issue 10
for f in /etc/version /etc/build /etc/version.txt /etc/firmware-version /etc/image-version; do show_file "$f" 20; done
if have systemctl; then printf -- '--- systemctl list-units --type=service --all (first 80 lines) ---\n'; systemctl list-units --type=service --all --no-pager 2>&1 | head -n 80; fi
if [ -d /etc/init.d ]; then printf -- '--- /etc/init.d list ---\n'; ls -la /etc/init.d 2>&1 | head -n 80; fi
show_file /etc/rc.local 40
show_ls /opt/hmi /opt/hmi/data /opt/hmi/data/ro /opt/hmi/data/ro/Plugins 2>&1
if [ -d /opt/hmi/data/ro/Plugins ]; then ls -la /opt/hmi/data/ro/Plugins 2>&1 | head -n 120; fi
show_ls /var/local/data 2>&1

section "Tools available (for planning next read-only step)"
for t in sh bash busybox dash python python3 perl nc netcat telnet ssh scp ftpget wget curl dd head tail hexdump od xxd strings file readelf objdump gdb strace ltrace tar gzip unzip busybox udevadm systemctl mount umount losetup i2cdetect i2cget aplay arecord amixer fbset xrandr weston-info gst-launch-1.0 pactl; do
    if have "$t"; then p=$(command -v "$t" 2>/dev/null); printf '%-16s %s\n' "$t" "$p"; fi
done

section "End of inventory"
printf 'Read-only inventory complete. Copy the output from your terminal if it was not redirected to a file.\n'
