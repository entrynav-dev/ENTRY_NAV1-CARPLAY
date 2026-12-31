#!/bin/bash
# EntryNav 1 CarPlay Installer - macOS-Launcher (doppelklicken)
cd "$(dirname "$0")" || exit 1
if [ ! -f f31_carplay_installer.py ]; then
    echo "f31_carplay_installer.py is missing."
    echo "Fully unpack the ZIP and start this file from the unpacked folder."
    read -r -p "Press Enter to close..." _
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is required: https://www.python.org/downloads/"
    read -r -p "Press Enter to close..." _
    exit 1
fi
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    echo "Python 3.9 or newer is required."
    read -r -p "Press Enter to close..." _
    exit 1
fi
python3 -u f31_carplay_installer.py "$@"
rc=$?
if [ "$rc" -ne 0 ]; then
    echo
    echo "The installer exited with code $rc."
fi
echo
read -r -p "Press Enter to close..." _
exit "$rc"
