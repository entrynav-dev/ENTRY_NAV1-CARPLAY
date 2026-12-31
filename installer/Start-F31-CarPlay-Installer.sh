#!/bin/bash
# EntryNav 1 CarPlay Installer - Linux-Launcher
cd "$(dirname "$0")" || exit 1
if [ ! -f f31_carplay_installer.py ]; then
    echo "f31_carplay_installer.py is missing."
    echo "Fully unpack the ZIP and start this script from the unpacked folder."
    exit 1
fi
exec python3 -u f31_carplay_installer.py "$@"
