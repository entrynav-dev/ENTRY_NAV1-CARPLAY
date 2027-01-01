# RISKY CARPLAY INSTALL ATTEMPT - F31 EntryNav 1 (English)

> ON HOLD - current priority is SSH access. Use
> F31-CARPLAY-SSH-ACCESS-EN.md first; run this install attempt only after SSH
> is obtained and the project lead explicitly asks for it.

You are the DeepSeek agent on the Windows test laptop for the F31 EntryNav 1
CarPlay field test. The project lead explicitly authorizes one risky attempt
to install CarPlay on the friend's F31, even though the car reports software
130.008.003 and installer 0.10.0 only supports 130.026.001 and 130.016.001.
The previous installer process is gone; this instruction authorizes starting
a fresh instance of the existing verified package. Do not build or replace
any EXE.

Use only
`%USERPROFILE%\F31-CarPlay-Package\EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
(SHA-256 `2dbf66bf399c5aaf8c9bbfb1614d11fec0ed74b53501a489c2c60bf8100ab177`),
started normally, not with `--demo`. The project lead accepts the risk that
the 130.008.003 DLT/root path may differ from 130.026.001 and that the attempt
may fail, crash a service or leave the head unit in an unclear state. Do not
start a second attempt or repeat the install.

Current state:
- HUTR 01 is written and verified. CarPlay is not installed. No restore lock,
  install backup, service test or rollback exists.
- F101 reports 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD
  3.15.28); the profile is unsupported by design.
- The car is parked, charger connected, adapter in the armrest data port, its
  Ethernet cable connected to the laptop, laptop NIC 192.0.2.1/24. ARP
  previously found no host on 192.0.2.2. No full ignition cycle has been
  performed since coding.
- Earlier continuation prompts are obsolete. This prompt replaces them.

Step 0 - preserve evidence:
- Save installer log, coding backup, state JSON files, screenshots and the
  previous ARP/scan summary to the private evidence folder. Record times.
- Verify the EXE hash and start only after that.

Step 1 - adapter USB ID:
- Ignition off. Unplug the adapter from the armrest data port and plug it into
  a direct USB port on the laptop.
- Read its hardware ID / VID:PID in Device Manager > Network adapters >
  Properties > Details > Hardware Ids (or an equivalent query). Supported IDs
  are only D-Link DUB-E100 `2001:3c05` and ASIX AX88772B `0b95:772b`.
- If the ID is different or Windows cannot enumerate it, STOP and report; do
  not use drivers or another chipset. Photograph the label.
- Put the adapter back into the armrest data port and reconnect its Ethernet
  cable.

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

Step 3 - fresh installer session and automatic preparation:
- Start the EXE from the package path above. Keep exactly one instance and the
  installer window open.
- On the Start page select One port and Automatic (no E-SYS). Connect the
  OBD2/ENET cable to the laptop Ethernet port for the start of automatic
  preparation (the adapter stays in the armrest).
- Click Start once. The car is already HUTR 01; the installer should detect
  already hybrid and must not write coding again. If it reports a new HUTR
  write or a coding error, STOP and report.
- When the UI asks to move the Ethernet cable to the armrest adapter, do so.
  Wait for automatic preparation to complete. If it fails or times out, STOP
  and report; do not click Install CarPlay.
- The released 0.10.0 has no software-profile gate; that is why this risky
  attempt is possible.

Step 4 - install CarPlay:
- Once automatic preparation is complete, click Install CarPlay once.
- If the install UI asks to restart the radio for the DLT boot race, perform
  one ignition off/on only when the UI asks, keeping adapter, Ethernet cable
  and charger connected. Record the time.
- If the installer asks for a root password and cannot log in automatically,
  stop; do not guess and do not brute-force. If it reports unsupported
  firmware in preflight but still allows continuation, continue; do not edit
  files or run manual commands.
- If DLT injection fails, the connection is lost, or the installer reports an
  error: STOP. Do not click Install a second time. Save the log and state and
  keep the car parked.
- Record the install backup id and paths, service test 1, the automatic second
  service test if the first fails, the automatic safety rollback if both fail,
  and the final state. If both tests fail, let the automatic rollback run and
  stop. If rollback fails or the state is uncertain, keep charger and cables
  connected and report immediately.
- If the final state is installed and the service test passed, run the
  post-install iPhone checks from the runbook and record PASS/FAIL. If no
  iPhone or data cable is available, mark them NOT TESTED.

Step 5 - evidence and final report:
- Update `07-report/FINDINGS.md` with all standard findings F-01 through F-24
  plus F-30 through F-36 and any new observation. Include the adapter VID:PID,
  ignition-cycle result, automatic-preparation result, install backup, service
  tests, rollback and final state. Do not mark any failed or unreached gate as
  PASS. Keep the evidence private, mask the VIN in chat and never write the
  root password or coding keys to logs or chat.

Stop conditions: no DLT 3490/SSH 22 after Step 2; adapter ID unsupported;
automatic preparation starts a coding write or fails; installer asks for
manual intervention; DLT injection or install error; both service tests fail;
rollback unsafe; display does not return; charger, smoke, smell or unexpected
vehicle warning. In every case stop, save evidence and report. Do not click
Install CarPlay again, do not restart the installer, do not clear DTCs, do not
use E-SYS, manual UDS or firmware updates.
