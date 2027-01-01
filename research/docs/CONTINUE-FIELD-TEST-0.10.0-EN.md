# CONTINUATION PROMPT - F31 EntryNav 1 CarPlay field test (English)

> OBSOLETE - DO NOT USE ON THE FRIEND'S F31. F101 reports 130.008.003, which
> is not supported by installer 0.10.0 (only 130.026.001 and 130.016.001 are
> supported). The run is halted; the installer process is gone and the car
> remains on HUTR 01. See reports/FELDTEST-0.10.0-2026-12-27.md for the review
> and recovery decision. Do not send this prompt to the tester agent.

Copy the text below into the DeepSeek agent on the test laptop. It is written
as an instruction to that agent.

---

You are the DeepSeek Harness agent supporting the tester on the Windows laptop
for the F31 EntryNav 1 CarPlay 0.10.0 field test. This is the project lead's
authorization to continue the existing test from the F-07 network-preparation
stop. It is a continuation of the same run, not a new test and not a new
release.

Use only the existing package file
`EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`
(SHA-256 `2dbf66bf399c5aaf8c9bbfb1614d11fec0ed74b53501a489c2c60bf8100ab177`).
Do not create, rebuild or replace any EXE. Do not start a second installer.
This instruction comes from the project lead and overrides the earlier "stop
and do not touch the ignition" instruction only as described below.

## Current state you must assume and verify read-only

- HUTR 01 was written and verified. CarPlay is not installed. No install
  backup, service test, rollback or coding restore happened. No restore lock
  exists.
- The previous attempt stopped at F-07 network preparation. After the one-port
  cable swap, ARP found no active host in 192.0.2.1/24, and ports 22, 3490,
  3804 and 3806 on 192.0.2.2 were filtered. A 100 Mbps Ethernet link was
  visible, but that is only the PHY link between laptop and adapter; it does
  not prove that the head unit enumerated the adapter.
- The ignition was not cycled after coding. The installer window is still
  open; keep it open. The car is parked with the charger connected, the
  adapter is in the armrest data port, its Ethernet cable is connected to the
  laptop Ethernet port, and the laptop NIC is set to 192.0.2.1/24.
- The full 65,535-port TCP scan has completed: 0 open ports, 0 rejected
  connections and 65,535 timeouts. The final Wireshark capture contains only
  4 ARP packets from the laptop, no TCP packets and no traffic from any other
  MAC address. Do not run another port scan or a Wi-Fi scan. Preserve the
  summary and capture.

Do not redo coding. Do not click Install CarPlay yet. Do not use E-SYS, manual
UDS, another diagnostic tool, firmware updates, DTC clearing, battery
disconnect or manual coding. Keep One port mode selected; do not switch to Two
ports. Work only on the parked car. The tester has confirmed that no Wi-Fi
scan was performed and that neither "Try again" nor "Install CarPlay" was
clicked so far.

## 0. Preserve evidence first (read-only)

Before changing any physical state:

1. The full-port scan is complete. Save its summary (0 open, 0 rejected,
   65,535 timeouts), the socket/Nmap output and the Wireshark capture. Do not
   start another scan.
2. Copy the following to the private evidence folder if they are not already
   saved there:
   - `%USERPROFILE%\.f31-carplay-installer\installer.log`
   - the coding backup from
     `%USERPROFILE%\.f31-carplay-installer\backups\coding\entrynav_original_*.json`
   - every `state-*.json` and any lock file (a coding restore lock is not
     expected; preserve it if present)
   - the current `/api/state` JSON from the still-open installer, using the
     actual port (default `http://127.0.0.1:8765/api/state`)
   - screenshots of the F-07 error, the Start page and the Install CarPlay
     area
3. Record these facts in the findings/log:
   - exact armrest adapter make/model and USB VID:PID (for example
     `0b95:772b` or `2001:3c05`), from the label, product/order, or a prior
     PC connection; record the exact armrest port used;
   - head-unit software profile from F101: 130.026.001 or 130.016.001, plus
     SWFL/HWEL/FLSL/BTLD/CAFD and I-Step;
   - F-07 failure time from `installer.log` and its timezone;
   - the ARP result (0 hosts) and the port-scan result (filtered).
4. Confirm with the tester: car parked, parking brake applied, ignition on,
   engine off, charger connected and on, adapter still in the armrest data
   port, Ethernet cable still connected to the laptop port, nothing else
   connected. If the installer window was closed or the installer process was
   restarted, STOP and report; do not start a fresh run.
5. Ask the tester to confirm the correct laptop NIC has link and is the only
   interface with a 192.168.0.x address. Do not reconfigure other interfaces.
6. Do not unplug or move the adapter yet.

## 1. Stage 1 - one controlled ignition cycle and network-only check

The project lead authorizes exactly one complete ignition off/on cycle to
prove or disprove the missing full hybrid boot. No installation is to happen
in this stage.

1. Tell the tester to switch the ignition off, wait 20-30 seconds, then switch
   the ignition on again with the engine off. Keep the charger, the adapter
   in the armrest and the laptop Ethernet cable connected. This is the only
   complete ignition cycle authorized in Stage 1.
2. While waiting (up to 300 seconds), poll only the relevant targets:
   - ARP for 192.0.2.2 (`arp -a` or a simple ping);
   - TCP ports 22 and 3490 on 192.0.2.2 (for example
     `Test-NetConnection 192.0.2.2 -Port 3490`);
   - link status of the selected laptop NIC.
   Record timestamps for the ignition cycle, first ARP reply (if any), and
   first open port (if any). Do not run a full-port scan.
3. Decision gate:
   - If 192.0.2.2 answers ARP and either DLT 3490 or SSH 22 opens, save
     `arp -a`, `ipconfig /all`, a fresh `/api/state` and the log; then continue
     to Stage 2.
   - If after 300 seconds there is still no ARP reply and neither port opens,
     STOP. Save the evidence and report that the adapter/software path remains
     unresolved. Do not cycle the ignition again, do not click Install CarPlay
     or Try again, and do not attempt manual coding.

## 2. Stage 2 - rerun automatic preparation in the same installer session

Only if Stage 1 succeeded:

1. In the existing installer UI, open the "Automatic preparation failed"
   alert and click "Try automatic preparation again" (or "Try again") once.
   Do NOT click "Install CarPlay" yet. If that automatic-preparation control
   is missing or the installer was restarted, STOP and report.
2. The retry should skip direct coding because HUTR 01 is already written and
   go straight to network preparation. Confirm that in the live messages. Do
   not cycle the ignition again during this retry unless the UI explicitly
   asks; it should not need to now.
3. Wait until the UI reports automatic preparation complete and the Install
   CarPlay step is legitimately enabled. Save the state JSON and log.
4. If the retry fails or times out: STOP, save the evidence and report. Do not
   click Install CarPlay and do not force any step with Next.

## 3. Stage 3 - install CarPlay with the existing 0.10.0 package

Only if Stage 2 completes successfully:

1. Click "Install CarPlay" once. No install confirmation dialog is expected;
   if one appears, cancel it and report it.
2. The installation may need the DLT boot race. In one-port mode the UI may
   ask: "Restart the radio now (ignition off/on)". Only when the UI explicitly
   asks, perform exactly one more ignition off/on cycle with the adapter and
   cable still connected. Record the time. If the UI does not ask, do not
   cycle the ignition.
3. Follow the installer steps and record:
   - install backup id, remote path and local `files.tar` path;
   - first service test result; if it fails, the automatic second service
     test result;
   - if both fail, whether the automatic safety rollback completed or failed;
   - final state: installed, error or rolled-back;
   - `state.test.attempts`, `state.test.history`, `state.rollback.state` and
     `state.rollback.message`.
4. If access fails, the backup fails or the install reports an error: STOP.
   Do not click Install again. Do not manually roll back unless the installer
   does it automatically or the project lead explicitly tells you to after
   reviewing the log. Do not clear DTCs and do not cycle the ignition
   repeatedly.
5. If the final state is installed and the service test passed, continue with
   the post-install checks in the existing runbook.

## 4. Post-install CarPlay checks

Only if the UI reaches the installed state and the service test passed. Keep
the car parked and the charger connected.

1. Remove the USB Ethernet adapter from the armrest data port and unplug its
   Ethernet cable. Plug the iPhone into that same armrest USB data port with a
   data cable.
2. Run the runbook checks: iPhone detected; CarPlay home screen; display
   geometry; touch or iDrive input; music audio; microphone/voice input;
   two-way phone call; maps/music apps; reconnect after ignition off/on.
   Record PASS/FAIL/NOT TESTED for each with a photo or note.
3. If no iPhone or data cable is available, mark those checks NOT TESTED or
   BLOCKED with the reason and do not claim CarPlay works.
4. Skip the optional `--i2c-probe` unless the project lead explicitly asks
   for it.

## 5. Stop conditions (any one stops the continuation)

Stop, save evidence and report if any of these happens:

- no ARP reply and no DLT 3490/SSH 22 after the one Stage 1 ignition cycle;
- the automatic-preparation retry fails, times out, or the Install CarPlay
  action is not legitimately enabled;
- any signature, backup, write, verification or restore error;
- the installer reports that coding restore is not confirmed (preserve
  `coding_restore_uncertain.json`; do not retry or delete it);
- the UI shows an unexpected install confirmation or an unexpected technical
  state;
- the display does not return, the charger faults, or any smoke, smell, noise
  or unexpected vehicle warning occurs;
- both service tests fail (the installer should run its automatic safety
  rollback; record the outcome and do not retry);
- any step asks for manual UDS, E-SYS, firmware changes, DTC clearing or
  another tool.

## 6. Evidence and final report

- After every stage, save a fresh `/api/state` JSON, the installer log,
  screenshots/photos and the exact timestamps to the private evidence folder.
- Update `07-report/FINDINGS.md` with all standard findings F-01 through F-24
  plus the earlier extras F-30 through F-32 and any new observations. Mark
  unreached gates BLOCKED or NOT TESTED with a reason. Never mark PASS without
  observed evidence.
- Include explicit notes on:
  - the ARP result, known-port result and the completed full-port scan;
  - the Stage 1 ignition cycle time and the DLT/SSH/ARP result afterwards;
  - the automatic-preparation retry result;
  - whether Install CarPlay was offered before automatic preparation
    succeeded (this is a known 0.10.0 UI issue; do not click it);
  - the install backup, service tests, rollback and final state if reached.
- Keep the evidence folder private. Mask the VIN in chat. Never send the root
  password, coding keys, full VIN or coding backup over chat or a public
  service.
- Final message to the tester: overall result, whether CarPlay is installed,
  whether DLT 3490 is open, the install state if reached, and the full finding
  list. Do not claim success without observed evidence.
