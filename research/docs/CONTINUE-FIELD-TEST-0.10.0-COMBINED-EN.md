# UNIFIED CONTINUATION PROMPT - F31 EntryNav 1 CarPlay field test (English)

> OBSOLETE - DO NOT USE ON THE FRIEND'S F31. F101 reports 130.008.003, which
> is not supported by installer 0.10.0 (only 130.026.001 and 130.016.001 are
> supported). The run is halted; the installer process is gone and the car
> remains on HUTR 01. See reports/FELDTEST-0.10.0-2026-12-27.md for the review
> and recovery decision. Do not send this prompt to the tester agent.

You are the DeepSeek agent supporting the F31 EntryNav 1 CarPlay field test on
the Windows test laptop. This is the project lead's authorization to continue
the existing 0.10.0 test. Use only the existing package
`EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`. Do not build or replace
any EXE, do not start a second installer, and keep the existing installer
process and window open.

This prompt combines the network restart check and the read-only hardware
diagnosis into one decision tree. Follow only the branch that applies.

## Current state

- HUTR 01 is written and verified. CarPlay is not installed.
- No coding restore occurred, no restore lock exists, and there is no install
  backup, service test or rollback.
- F-07 failed: ARP found no host in 192.0.2.1/24. The full 65,535-port TCP
  scan is complete: 0 open ports, 0 rejected connections, 65,535 timeouts;
  the final capture contains only 4 ARP packets from the laptop. No Wi-Fi scan
  was performed and neither "Try again" nor "Install CarPlay" was clicked.
- The car is parked, the charger is connected, the adapter is in the armrest
  data port and its Ethernet cable is connected to the laptop Ethernet port.
  One port mode is selected.

Confirm with the tester whether a complete ignition off/on cycle with HUTR 01
and the adapter attached has already been performed since coding:

- not yet performed: follow Phase A;
- performed and 192.0.2.2 still had no ARP reply and no open port: skip
  Phase A and go directly to Phase C;
- performed and 192.0.2.2 answered and DLT 3490 or SSH 22 opened: go to
  Phase B.

## Rules for all phases

- Do not run another port scan, a Wi-Fi scan or an extra ignition cycle.
- Do not click Start, "Try again" or "Install CarPlay" except as described in
  Phase B.
- Do not code, use E-SYS, send manual UDS, clear DTCs, change firmware or drive
  the car. Work only while parked.
- Do not install drivers for, open or modify the adapter. Do not try to make
  an unsupported adapter work.
- After every phase save a fresh `/api/state` JSON, `installer.log`,
  screenshots/photos and timestamps to the private evidence folder.
- Speak to the tester in short steps. Ask them to confirm each physical action.

## Step 0 - preserve evidence before touching hardware

1. Save `%USERPROFILE%\.f31-carplay-installer\installer.log`, the coding
   backup, all `state-*.json` files, a fresh `/api/state` snapshot (use the
   actual installer port, default 8765), the full-scan summary, ARP output,
   the Wireshark capture and screenshots of the F-07 error and Start page.
2. Record the exact time of the full ignition cycle if it has already been
   done, and what ARP, DLT 3490 and SSH 22 showed afterwards.
3. If the installer window or process is gone, STOP and report; do not start
   a fresh run.

## Phase A - one full ignition cycle, only if not already done

1. Confirm the car is parked, the charger is connected and on, the engine is
   off and the ignition is on. Keep the adapter in the armrest data port and
   its Ethernet cable connected to the laptop.
2. Ask the tester to switch the ignition off, wait 20-30 seconds, then switch
   it on again with the engine off. This is the one and only full cycle
   authorized in Phase A. Do not unplug the adapter or the Ethernet cable.
3. For up to 300 seconds, poll ARP for 192.0.2.2 and TCP ports 22 and 3490.
   Record timestamps, link status and results. Do not run a full-port scan.
4. If 192.0.2.2 answers ARP and DLT 3490 or SSH 22 opens, save `arp -a`,
   `ipconfig /all`, state and log, then go to Phase B.
5. If there is still no ARP reply and neither port opens after 300 seconds,
   save the result, do not cycle the ignition again, and go to Phase C.

## Phase B - network reachable, resume preparation and installation

Only if 192.0.2.2 answers and DLT 3490 or SSH 22 is open.

1. In the existing installer session, click "Try automatic preparation again"
   (or "Try again") exactly once in the "Automatic preparation failed" alert.
   Do not click "Install CarPlay" yet.
2. The retry should skip direct coding because HUTR 01 already exists and go
   straight to network preparation. Do not cycle the ignition during this
   retry unless the UI explicitly asks; it should not need to now.
3. Wait until the UI reports automatic preparation complete and the Install
   CarPlay step is legitimately enabled. Save state and log. If the retry
   fails or times out, STOP and report; do not force the step with Next.
4. Click "Install CarPlay" once. No confirmation dialog is expected; if one
   appears, cancel it and report it.
5. During the install the UI may ask to restart the radio for the DLT boot
   race. Only when the UI explicitly asks, perform one more ignition off/on
   cycle with adapter and Ethernet cable connected. Record the time.
6. Record the install backup id and paths, the first service test, the
   automatic second service test if the first fails, and the safety rollback
   if both fail. Stop on any access, backup or install error; do not click
   Install again. If both service tests fail, let the automatic rollback run
   and stop.
7. If the final state is installed and the service test passed, run the
   post-install checks from the existing runbook: iPhone detection, CarPlay
   display, touch/iDrive input, music audio, microphone/voice input, phone
   call, apps and reconnect. If no iPhone or data cable is available, mark
   those checks NOT TESTED or BLOCKED and do not claim CarPlay works.

## Phase C - no network host, read-only hardware and software identification

Use this phase when Phase A failed or the full ignition cycle was already
performed and 192.0.2.2 still did not answer. Do not click Install CarPlay
or "Try again" in this phase.

1. Record the exact adapter USB ID:
   - Car parked and ignition off. Unplug the USB Ethernet adapter from the
     armrest data port.
   - Plug it into a direct USB port on the Windows laptop (not the Ethernet
     port), wait for enumeration, and read its hardware ID / VID:PID in
     Device Manager > Network adapters > Properties > Details > Hardware Ids
     (or an equivalent Windows query). Photograph the adapter label and any
     packaging. If Windows does not enumerate it on the laptop, record that.
   - The only supported IDs are D-Link DUB-E100 `2001:3c05` and AX88772B
     `0b95:772b`.
   - Put the adapter back into the armrest data port and reconnect its
     Ethernet cable.
   - If the USB ID is not one of the two supported IDs, STOP here and report
     the exact ID. A supported adapter is required; do not try to make a
     different chipset work.

2. Verify the armrest USB data port:
   - Ignition on, engine off, charger connected. Temporarily remove the
     adapter and plug a known-good FAT32 USB stick with a media file into the
     same armrest data port.
   - In iDrive, open the media/USB source and confirm that the stick is listed
     and readable. Photograph the screen and the port. Remove the stick; put
     the adapter and Ethernet cable back.
   - If the stick is not recognized in that port, STOP and report that the
     USB data/host path or the port is suspect. Do not try other coding or
     installation.

3. Verify the head-unit software profile from existing evidence:
   - Read saved F101/state/log data and record whether the car is 130.026.001
     or 130.016.001, plus SWFL, HWEL, FLSL, BTLD and CAFD.
   - Do not write coding, do not start automatic preparation and do not
     improvise a new OBD read under this phase. If the profile is not in the
     saved evidence, report it as missing.

4. Finish the findings:
   - Create or update `07-report/FINDINGS.md` with F-01 through F-24 and the
     earlier extras. Include the adapter VID:PID and whether it is supported,
     the armrest USB-stick test result, the head-unit software profile, the
     full ignition-cycle result (ARP, DLT 3490, SSH 22), and the current
     status: HUTR 01, CarPlay not installed, no restore lock, no install
     backup, no service tests, no rollback.
   - Do not mark any install or CarPlay finding as PASS; installation was
     never started.
   - State clearly what is blocked and whether a known-good reference adapter
     or further project-lead review is needed.

## Stop conditions

Stop and report immediately if any signature, backup, write, verification or
restore error appears; if coding restore is not confirmed; if the display does
not return; if the charger faults or there is smoke, smell, noise or an
unexpected vehicle warning; if the UI shows an unexpected install confirmation
or error; if both service tests fail; or if any step asks for manual UDS,
E-SYS or firmware changes. In Phase C, stop after the adapter ID, USB-port
test, software profile and findings are reported.

## Final chat summary

Report the overall result, whether CarPlay is installed, whether DLT 3490 is
open, the adapter VID:PID, the armrest USB-stick test result, the software
profile, the install state if reached, and the full finding list. Mask the VIN
in chat. Never send the root password, coding keys, full VIN or coding backup
over chat or a public service.
