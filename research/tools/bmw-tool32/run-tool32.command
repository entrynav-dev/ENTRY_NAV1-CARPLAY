#!/bin/bash
# Launch the workspace copy of EDIABAS ToolSet 32 (Tool32) in the running
# Parallels Windows 11 VM. All Tool32 files stay in this workspace folder.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
VM_NAME="${BMW_TOOL32_VM:-Windows 11}"
if [[ "$HERE" != $HOME/* ]]; then
  echo "Workspace is not under $HOME update the \\\\Mac\\Home mapping." >&2
  exit 1
fi
UNC='\\Mac\Home'"${HERE#$HOME"
UNC="${UNC//\//\\}"
PS="Stop-Process -Name Tool32 -Force -ErrorAction SilentlyContinue; Start-Sleep -Milliseconds 600; Start-Process -FilePath '${UNC}\\Tool32.exe' -WorkingDirectory '${UNC}'"
prlctl exec "$VM_NAME" --current-user powershell -NoProfile -Command "$PS"
echo "Started $UNC\\Tool32.exe in $VM_NAME"
