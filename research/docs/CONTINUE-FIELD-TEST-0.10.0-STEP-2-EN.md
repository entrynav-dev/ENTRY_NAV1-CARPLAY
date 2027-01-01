# CONTINUATION PROMPT 2 - F31 EntryNav 1 CarPlay field test (English)

> OBSOLETE - DO NOT USE ON THE FRIEND'S F31. F101 reports 130.008.003, which
> is not supported by installer 0.10.0 (only 130.026.001 and 130.016.001 are
> supported). The run is halted; the installer process is gone and the car
> remains on HUTR 01. See reports/FELDTEST-0.10.0-2026-12-27.md for the review
> and recovery decision. Do not send this prompt to the tester agent.

Copy the text below into the DeepSeek agent on the test laptop. Use this only
if the full ignition off/on with HUTR 01 and the armrest adapter attached has
already been performed and 192.0.2.2 still showed no ARP reply and no open
DLT 3490/SSH 22.

---

You are the DeepSeek agent supporting the F31 EntryNav 1 CarPlay field test on
the Windows test laptop. This is the next instruction from the project lead.
Use only the existing
`EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe`; do not build or replace
any EXE and do not start a second installer.

Precondition: the full ignition off/on cycle with HUTR 01 and the adapter in
the armrest has already been performed, and 192.0.2.2 still showed no ARP
reply and no open DLT 3490 or SSH 22. If that full cycle was not actually
performed, stop and report; do not do it under this instruction.

Current state: HUTR 01 is written and verified. CarPlay is not installed. No
coding restore occurred, no restore lock exists, and there is no install
backup, service test or rollback. The full 65,535-port TCP scan is complete
(0 open, 0 rejected, 65,535 timeouts); ARP found no host; the capture showed
only 4 ARP packets from the laptop. No Wi-Fi scan was performed and neither
"Try again" nor "Install CarPlay" was clicked. Keep the installer window
open.

Do not run more port scans, Wi-Fi scans or ignition cycles. Do not click
Start, Try again or Install CarPlay. Do not code, use E-SYS, use manual UDS,
clear DTCs, change firmware or drive the car. The job now is read-only
hardware and software identification.

Step 1 - preserve evidence:

- Save `installer.log`, the coding backup, all state JSON files, a fresh
  `/api/state` snapshot, screenshots, the current ARP output and the
  full-scan/Wireshark summary to the private evidence folder.
- Record the exact time of the full ignition cycle and what ARP, DLT 3490 and
  SSH 22 showed after it.
- Save this before touching any hardware.

Step 2 - read the exact adapter USB ID:

- Car parked, ignition off. Unplug the USB Ethernet adapter from the armrest
  data port.
- Plug it into a direct USB port on the Windows laptop (not the Ethernet
  port), wait for Windows to enumerate it, and read its hardware ID / VID:PID
  in Device Manager > Network adapters > Properties > Details > Hardware Ids
  (or with an equivalent Windows query). Photograph the adapter label and any
  packaging. If Windows does not enumerate it at all on the laptop, record
  that as well.
- Supported IDs are only D-Link DUB-E100 `2001:3c05` and ASIX AX88772B
  `0b95:772b`.
- Unplug the adapter from the laptop, put it back in the armrest data port and
  reconnect its Ethernet cable. Do not install drivers, change its
  configuration, flash it or open it.
- If the USB ID is not one of the two supported IDs: STOP here. Report the
  exact ID and tell the project lead that a supported adapter is required. Do
  not try to make a different chipset work.

Step 3 - verify the armrest USB data port:

- Ignition on, engine off, charger connected. Remove the adapter temporarily
  and plug a known-good FAT32 USB stick with a media file into the same
  armrest data port.
- In iDrive, open the media/USB source and confirm that the stick is listed
  and readable. Photograph the screen and the port. Remove the stick and
  reinsert the adapter and its Ethernet cable.
- If the stick is not recognized in that port, STOP and report: the USB
  data/host path or the port is suspect. Do not try other coding or
  installation.

Step 4 - verify the head-unit software profile from existing evidence:

- Read the saved F101/state/log and record whether the car is 130.026.001 or
  130.016.001, plus SWFL, HWEL, FLSL, BTLD and CAFD.
- Do not write coding or start automatic preparation to get this; use the
  existing evidence. If the profile is not in the saved evidence, report that
  it is missing and do not improvise a new OBD read under this instruction.

Step 5 - conclusion and findings:

- Create or update `07-report/FINDINGS.md` with F-01 through F-24 and the
  earlier extras. Include:
  - exact adapter VID:PID and whether it is supported;
  - armrest USB data-port / USB-stick test result;
  - head-unit software profile;
  - full ignition-cycle result (ARP, DLT 3490, SSH 22);
  - status: HUTR 01, CarPlay not installed, no restore lock, no install
    backup, no service tests, no rollback;
  - what is blocked and what hardware or next step the project lead must
    decide.
- Do not mark any install or CarPlay finding as PASS; installation was never
  started.
- In the final chat summary, state the adapter ID, stick test result, software
  profile, and whether a known-good reference adapter or further project-lead
  review is needed. Mask the VIN; never write the root password, coding keys
  or the full VIN to chat or logs.

Stop and report immediately on any unexpected warning, error or physical
problem. Do not click Install CarPlay or Try again under this instruction.
