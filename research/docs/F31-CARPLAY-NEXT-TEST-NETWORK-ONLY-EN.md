# NEXT TEST PROMPT - F31 EntryNav 1 network-only check (English)

You are the DeepSeek agent on the Windows test laptop for the F31 EntryNav 1
CarPlay field test. The old installer process is gone. Do not start it again.
Do not build, replace or run any new EXE. This is a read-only network and
hardware test authorized by the project lead; it installs nothing.

Current state:
- HUTR 01 is written and verified. CarPlay is not installed; no restore lock,
  install backup, service test or rollback exists.
- F101 reports software 130.008.003. This profile is not supported by installer
  0.10.0. Do not try to install on this car under this instruction.
- The car is parked, the charger is connected, the adapter is in the armrest
  data port, its Ethernet cable is connected to the laptop Ethernet port and
  the laptop NIC is 192.0.2.1/24.
- ARP previously found no host on 192.0.2.2; the full-port scan is complete
  and must not be repeated. No full ignition off/on cycle has been performed
  since coding.

Task: test only whether one full ignition cycle with HUTR 01 and the adapter
attached brings up 192.0.2.2.

1. Preserve evidence first: copy installer.log, the coding backup, state JSON
   files, screenshots and the previous ARP/scan summary to the private
   evidence folder. Record the current time. Do not delete anything.
2. Confirm with the tester: car parked, parking brake applied, engine off,
   charger connected and on, adapter in the armrest data port, Ethernet cable
   connected to the laptop. Do not change any other setting.
3. Ask the tester to switch the ignition off, wait 20-30 seconds, then switch
   it on again with the engine off. Keep the charger, adapter and Ethernet
   cable connected. This is the only full ignition cycle authorized here.
4. Wait up to 300 seconds. Check only ARP/ping for 192.0.2.2 and TCP ports
   3490 and 22 (3804 and 3806 optional). Record timestamps and link status. Do
   not run a full-port scan or a Wi-Fi scan.
5. If 192.0.2.2 answers ARP and port 3490 or 22 opens: STOP and report. Do
   not click Install or Try again, do not start the installer, and do not run
   DLT injection or any coding. The software profile is unsupported; the
   project lead decides the next step.
6. If there is still no host after 300 seconds: record that result. With the
   ignition still on and engine off, unplug the adapter from the armrest data
   port and plug it into a direct USB port on the laptop. Read its USB VID:PID
   in Device Manager > Network adapters > Properties > Details > Hardware Ids
   (or an equivalent Windows query). The only supported IDs are D-Link
   DUB-E100 `2001:3c05` and ASIX AX88772B `0b95:772b`. Photograph the label. If
   Windows does not enumerate it, record that. Put the adapter back into the
   armrest data port and reconnect its Ethernet cable.
7. With the ignition still on and engine off, remove the adapter temporarily
   and plug a known-good FAT32 USB stick with a media file into the same
   armrest data port. In iDrive, open the media/USB source and confirm that
   the stick is listed and readable. Photograph the screen and port. Remove
   the stick and put the adapter back.
8. Update `07-report/FINDINGS.md` with the ignition-cycle result, the
   ARP/port result, the adapter VID:PID and the USB-stick result. No install
   or CarPlay finding can be marked PASS. Keep the car parked and the evidence
   private. Mask the VIN in chat.

Do not start the installer. Do not click Install CarPlay or Try again. Do not
code, use E-SYS, send manual UDS, clear DTCs or update firmware. Do not repeat
the ignition cycle. Report the exact results to the tester and the project
lead.
