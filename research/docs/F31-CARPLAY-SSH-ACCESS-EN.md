# SSH ACCESS ATTEMPT - F31 EntryNav 1 (English)

You are the DeepSeek agent on the Windows test laptop for the F31 EntryNav 1
CarPlay field test. The project lead's current priority is to obtain root SSH
access first, not to install CarPlay. The previous installer process is gone.
This instruction authorizes starting ONE new instance of the existing verified
0.10.0 without-ESYS package and using its access action only. Do not build or
replace any EXE.

Use only
`%USERPROFILE%\F31-CarPlay-Package\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
(SHA-256 `2dbf66bf399c5aaf8c9bbfb1614d11fec0ed74b53501a489c2c60bf8100ab177`),
started normally. The project lead accepts the risk that the DLT injection
uses 130.026.001 addresses and gadgets on the 130.008.003 head unit and that
this may fail, crash a service or leave the head unit in an unclear state. No
second access attempt is authorized.

Current state:
- HUTR 01 is written and verified. CarPlay is not installed. No restore lock,
  install backup, service test or rollback exists.
- F101 reports 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD
  3.15.28); the profile is unsupported by design.
- The car is parked, charger connected, adapter in the armrest data port, its
  Ethernet cable connected to the laptop, laptop NIC 192.0.2.1/24. No full
  ignition cycle has been performed since coding. DLT 3490 and SSH 22 were
  not open at the last observation.
- Earlier continuation prompts are obsolete. This prompt replaces them.

Step 0 - preserve evidence:
- Save installer log, coding backup, state JSON files, screenshots and the
  previous ARP/scan summary to the private evidence folder. Record times.
- Verify the EXE hash before starting.

Step 1 - adapter USB ID:
- Ignition off. Unplug the adapter from the armrest data port and plug it into
  a direct USB port on the laptop.
- Read its hardware ID / VID:PID in Device Manager > Network adapters >
  Properties > Details > Hardware Ids (or an equivalent query). Supported IDs
  are only D-Link DUB-E100 `2001:3c05` and ASIX AX88772B `0b95:772b`.
- If the ID is different or Windows cannot enumerate it, STOP and report.
  Photograph the label. Put the adapter back into the armrest data port and
  reconnect its Ethernet cable.

Step 2 - one full ignition cycle:
- Confirm: car parked, parking brake applied, engine off, charger connected
  and on, adapter in armrest, Ethernet cable connected to the laptop.
- Switch the ignition off, wait 20-30 seconds, then switch it on again with the
  engine off. Keep charger, adapter and Ethernet cable connected. This is the
  one authorized cycle in this step.
- For up to 300 seconds check ARP/ping for 192.0.2.2 and TCP ports 3490 and
  22. Do not run a full-port scan or Wi-Fi scan. Record timestamps and link
  status.
- If neither port opens and there is no ARP reply after 300 seconds: STOP and
  report. Do not start the installer.
- If DLT 3490 or SSH 22 opens: record the result and go to Step 3. Do not cycle
  the ignition again in this step.

Step 3 - start the installer and run the access action only:
- Start the EXE from the package path above. Keep exactly one instance and the
  installer window open.
- Confirm in the UI or `/api/state` that One port mode is active. If it is not,
  set One port mode in the UI, then confirm it again. Do not click Start or
  Install CarPlay.
- The laptop must be connected to the armrest adapter with link to
  192.0.2.2. The installer's local API is normally at
  `http://127.0.0.1:8765`; use the actual port shown by the installer. With
  PowerShell, trigger only the access action:

  ```powershell
  Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8765/api/action" `
    -ContentType "application/json" -Body '{"action":"access"}'
  ```

- Wait for the task to finish and read `/api/state`. The access action probes
  192.0.2.2; with DLT 3490 open it starts the DLT boot race and shows a live
  message asking for a head-unit restart.
- When, and only when, the live message asks: switch the ignition off and on
  once with adapter, Ethernet cable and charger connected. This is the second
  and final authorized ignition cycle. Keep the installer window open and
  wait. Do not click Start, Install CarPlay or Try again.
- If the action fails (DLT not detected, LayerManager start not seen, warmup
  not confirmed, injection error, connection lost or no root), STOP. Do not
  retry. Save the log and state and keep the car parked.
- If the action succeeds, confirm `state.access.root` is true and record the
  method (`ssh-key` or `ssh-password`) and message. Save a fresh `/api/state`.

Step 4 - verify SSH and stop:
- At minimum, record the successful access state and log. If a Windows SSH
  client is available, optionally verify a root shell with the installer key
  at `%USERPROFILE%\.f31-carplay-installer\ssh\id_rsa`:

  ```powershell
  ssh -i "$env:USERPROFILE\.f31-carplay-installer\ssh\id_rsa" `
    -o IdentitiesOnly=yes `
    -o KexAlgorithms=+diffie-hellman-group14-sha1 `
    -o HostKeyAlgorithms=+ssh-rsa `
    -o PubkeyAcceptedAlgorithms=+ssh-rsa `
    -o Ciphers=+aes128-cbc -o MACs=+hmac-sha1 `
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL `
    root@192.0.2.2 "id -u"
  ```

  Expected output: `0`. If the SSH client is not available or the connection
  fails, do not install anything or change settings; record the result and
  report.
- Update `07-report/FINDINGS.md` with a new finding for the SSH access attempt:
  ignition-cycle result, access action result, `state.access` fields, whether
  a root shell was verified, and any failure. Do not mark successful SSH if
  only a port was open.
- Stop after SSH verification. Do not install CarPlay. Keep the car parked and
  the evidence private; mask the VIN in chat.

Stop conditions: no DLT 3490/SSH 22 after Step 2; adapter ID unsupported;
access action fails or asks for manual intervention; DLT injection or
connection error; no root after the task; display does not return; charger,
smoke, smell or unexpected vehicle warning. In every case stop, save evidence
and report. Do not click Install CarPlay, do not click Try again, do not start
another installer instance, do not use E-SYS or manual UDS, do not clear DTCs
and do not update firmware.
