# SSH ONLY - compressed prompt (English)

Goal: get root SSH access on the friend's F31. Ignore CarPlay, installation,
USB-stick tests and documentation cleanup. Use only the existing verified
`EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
(SHA-256 `2dbf66bf399c5aaf8c9bbfb1614d11fec0ed74b53501a489c2c60bf8100ab177`).
Find it in the same local folder used for the last run (ask the tester when
needed; search for the exact filename if necessary). Do not build, download or
replace any EXE. One access attempt only; the project lead accepts the risk
that the DLT injection uses 130.026.001 addresses on the 130.008.003 head
unit.

State: HUTR 01 is written and verified; CarPlay is not installed; no restore
lock exists. F101 reports 130.008.003, unsupported by design. The previous
installer process is gone. The car is parked, charger connected, adapter in
the armrest data port, Ethernet cable connected to the laptop, laptop NIC
192.0.2.1/24. No full ignition cycle has been done since coding; DLT 3490
and SSH 22 were not open at the last observation.

1. Adapter ID: ignition off. Unplug the adapter from the armrest data port and
   plug it into a direct USB port on the laptop. Read its VID:PID. Supported
   are only D-Link DUB-E100 `2001:3c05` and ASIX AX88772B `0b95:772b`. If it is
   different or Windows cannot enumerate it, STOP and report. Put it back in
   the armrest data port and reconnect its Ethernet cable.

2. One full ignition cycle: confirm car parked, parking brake on, engine off,
   charger on, adapter in armrest, Ethernet cable connected to the laptop.
   Switch ignition off, wait 20-30 seconds, switch ignition on again with the
   engine off. Keep everything connected. For up to 300 seconds check only
   ARP/ping for 192.0.2.2 and TCP ports 3490 and 22. No port scans. If neither
   port opens, STOP and report; do not start the installer.

3. If DLT 3490 or SSH 22 is open: start the EXE above once, keep the window
   open. Select the laptop Ethernet adapter if needed. Confirm One port mode.
   Do NOT click Start or Install CarPlay. The laptop stays connected to the
   armrest adapter. Trigger only the access action:

   Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8765/api/action" -ContentType "application/json" -Body '{"action":"access"}'

   Use the actual installer port if it is not 8765. Wait for the task and read
   `/api/state`.

   - If the live message asks to restart the radio for the DLT boot race,
     switch the ignition off and on once, keeping adapter, Ethernet cable and
     charger connected. This is the second and final ignition cycle. Wait for
     the access task.
   - If SSH 22 is open, the access action tries the known root password. If it
     asks for a password or rejects the known one, STOP and report.
   - If access fails, DLT injection errors, the connection is lost or the
     display does not return: STOP. Do not retry and do not click Try again.

4. Success check: `/api/state` must show `access.root=true` and method
   `ssh-key` (or `ssh-password`), with a root-access message in the log. Save
   the state JSON and log. Optionally try `ssh` with the installer key in the
   installer data folder (`%USERPROFILE%\.f31-carplay-installer\ssh\id_rsa`
   by default) and legacy algorithms; `id -u` must print `0`. Do not install
   CarPlay. Stop after confirming SSH.

If any step fails: stop, keep the car parked, save the log and state, report.
Do not click Start, Install CarPlay or Try again. Do not use E-SYS, manual
UDS, DTC clearing or firmware updates.
