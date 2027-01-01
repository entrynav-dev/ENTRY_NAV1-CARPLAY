# E-SYS HUTR Guide - F31 EntryNav 1 (Option C)

Status: 2026-12-27. Audience: F31 owner and BMW coding workshop.

> **WARNING - EXPERIMENTAL, NOT TESTED ON REAL HARDWARE**
> This HUTR/E-SYS procedure has not been run on a real head unit. The HUTR value of this car has not been read, and no success is guaranteed.
> The installer edits only a local E-SYS NCD file; E-SYS signs and writes the coding to the car. E-SYS, PSdZData and keys are not included in the installer.
> Park the car, connect a battery charger and keep the ignition on.

## 1. What this route does

- Target: BMW F31 EntryNav 1, head unit HU_ENTRYNAV, software 130.026.001, CAFD 00000DED.
- HUTR is byte 0x0B in coding group 4 / System_Adjustment; in the NCD it is address 0x30040B. `00` = Standard (nicht_aktiv), `01` = Hybrid field mode (ext_tracing).
- In CAFD 00000DED, group 3004 (`SYSTEM_EINSTELLUNGEN`) names this byte `TRACE`, mask 0xFF, with values `00=nicht_aktiv`, `01=ext_tracing`, `02=int_tracing`. Only 00 and 01 are accepted by this installer; `02` falls into field mode in debug_mode_manager 3.9.0 and is not a debug mode. See `knowledge/CAFD-TRACE-HUTR-2026-12-28.md`.
- Installer: finds the local NCD that E-SYS read, checks CAFD 00000DED, saves a backup, changes only 0x30040B from 00 to 01 and re-checks the file. It sends no vehicle frames, does not sign and does not code.
- E-SYS: Read Coding Data, Save (automatic re-sign) and Code NCD. HUTR=1 enables the hybrid field profile and DLT 3490; it does not open SSH by itself.
- Do not look for a HUTR field by name in E-SYS; the CAFD name is `TRACE`, and current PSdZData trims FDL names to dots. E-SYS opens, saves (re-signs) and codes the local file the installer edited.
- DLT 3490 open on 192.0.2.2 is runtime evidence for hybrid mode; the definitive check is HUTR in coding.

## 2. Before you start

- Parked car, ignition on, battery charger connected.
- E-SYS installed with PSdZData covering F020 and the car's I-Step. The reference F31 EntryNav 1 record lists I-Step F020-15-07-501 and BTLD 00001ABA; confirm the car's own values in E-SYS/F101. E-SYS is not part of the installer.
- OBD2/ENET cable from the car's OBD2 socket to the laptop Ethernet port (for reading the coding).
- USB Ethernet adapter DUB-E100 (2001:3c05) or AX88772B (0b95:772b) for the later install, in the center-console USB data port (not a charge-only port).
- Ethernet cable from the armrest adapter to the laptop.
- E-SYS CAF folder readable by the installer, or the full NCD path; keep a copy of the original NCD outside the CAF folder.

## 3. Choose the laptop network setup

Set the mode in the installer: "Only one Ethernet port?" turns single-port mode on, "Use two Ethernet ports" turns it off. It is shown in the OBD2 view, the network/Details view and the HUTR step.

| Item | Single-port mode | Two-port mode |
|---|---|---|
| Laptop ports | one Ethernet port | two Ethernet ports |
| OBD2/ENET cable | uses that port for reading | stays connected on its own port |
| OBD2/ENET address | installer sets link-local 203.0.113.253 itself | OBD2 interface needs 169.254.x.x (link-local) |
| Armrest adapter | same port after the cable swap | second port |
| Radio restart | manual prompt, ignition off/on | installer can use OBD2 reset (UDS 11 01) |
| OBD2 reset | not used | can be used |

- Single-port: one cable at a time. After Code NCD the OBD2 cable is unplugged and the same port is used for the armrest adapter. The installer sends no OBD2 reset; the radio restart is manual when it asks.
- Two-port: keep the OBD2/ENET cable connected. Its interface needs a 169.254.x.x link-local address (the installer discovers it; it does not assign it). The second port is the armrest adapter interface on 192.0.2.1/24.
- Pick the mode before starting a task; do not switch it while a task runs.

## 4. Step-by-step

### Step 1 - Read coding data in E-SYS

1. Connect in E-SYS: open the connection dialog (Open Connection). Target: the F020 entry matching the car's I-Step (for F30/F31 the E-SYS connection target is F020; F030 is a main-series code, not this target). Do not choose F030, and do not choose any target ending in `_DIRECT`. Interface: "Connection via VIN". Click "Connect".
2. Go to Expert Mode > Coding. If the module tree is empty, read the vehicle order (FA) and SVT first; menu names depend on the E-SYS version. Select HU_ENTRYNAV, right-click and choose "Read Coding Data" (it is also a button in the Coding view).
3. Wait until E-SYS finishes. It writes the CAFD 00000DED NCD into its CAF folder: typically `C:\Data\CAF`, `C:\ESysData\CAF`, `C:\E-Sys\Data\CAF`, `C:\EC-Apps\ESG\E-Sys\Data\CAF`, or `ESysData\CAF` / `Data\CAF` under your home folder. Check E-SYS Options > Directories for the Data folder (and NCD-Root if moved from default). The installer searches these paths or takes the path you enter.
4. Copy the original `CAFD_00000DED_...ncd` to a safe place. Do not run Read Coding Data again after the installer has edited the file, or E-SYS will refresh the CAF copy from the car and overwrite the edit.
5. Stop and report if E-SYS shows another CAFD, no CAFD for HU_ENTRYNAV, or no usable F020 connection.

### Step 2 - Find the NCD and set HUTR in the installer

1. Open the installer step "Set HUTR to Hybrid with E-SYS". Leave the path empty for the automatic search, or enter the CAF folder or the full `.ncd` path.
2. Click "Find E-SYS coding file". Check path, modified time, CAFD 00000DED, version, current HUTR (`00 (Standard)` or `01 (Hybrid)`) and candidate count. If several candidates appear, the installer selects the newest; verify path/time or enter the exact file before scanning. Stop if CAFD is not 00000DED or HUTR is not 00/01.
3. HUTR 00: click "Set HUTR to Hybrid" and confirm the dialog. The installer saves a backup (path and both SHA-256 values are shown), changes only address 0x30040B from 00 to 01, and marks the state "Local file only". The car is not coded yet.
4. HUTR already 01: no edit is needed. Use "Already Hybrid (HUTR=1) or SSH/DLT open: skip this step" if the car already runs in hybrid mode; do not click "Set HUTR to Hybrid".
5. File locked or unwritable: close the E-SYS editor (or exit E-SYS) and retry. The original stays unchanged; the backup is kept. If it still fails, stop and report.

### Step 3 - Save and Code NCD in E-SYS

1. Reopen E-SYS if needed, reconnect with F020, open Expert Mode > Coding, select HU_ENTRYNAV and CAFD 00000DED, right-click and choose "Edit NCD" or "Edit FDL" (the name depends on the E-SYS version). Change no other value.
2. Save. E-SYS signs the NCD automatically before saving and may ask for the bootloader/BTLD number. Select 00001ABA if offered; if 00001ABA is not offered, do not pick another value and do not guess: cancel and report.
3. Secure Coding / SWL-Security Backend login (NCD 2.0/3.0): cancel and report. For EntryNav 1, NCD 1.0 (132-byte signature, local signing) this should not be needed; the exact Save dialog on this unit is untested.
4. In the installer click "Check the coding file again" after Save. It must show CAFD 00000DED and HUTR 01 (Hybrid) for the same file. If HUTR is 00 again: do not click Code NCD; close the editor, click "Restore original NCD" and abort; report what happened. Do not confirm "I saved and coded it in E-SYS" yet; that button can already appear after this first re-scan.
5. Back in E-SYS click "Code NCD" (older E-SYS: "Code" or "Code FDL", depending on version). If both "Code NCD" and "Code" are offered, use "Code NCD"; do not use plain "Code" for VO/FA coding and do not use "Code Default Values". Wait for success. Do not change other values, unplug cables or switch off the car. On error: stop, see Troubleshooting.
6. In the installer click "Check the coding file again" a second time after Code NCD. It must still show CAFD 00000DED and HUTR 01 (Hybrid) for the same file. Only then click "I saved and coded it in E-SYS" and confirm the dialog. Do not confirm before Code NCD succeeded and this second re-scan shows HUTR 01. Do not restart the radio yet.

### Step 4 - Continue in the installer and install CarPlay

1. Single-port: unplug the OBD2/ENET cable from laptop and car; plug the DUB-E100/AX88772B into the center-console USB data port; connect the Ethernet cable from the adapter to the laptop port. Click "Connect network". Complete "Check the radio" if shown (optional; an active link is enough). Click "Install CarPlay".
2. Two-port: leave the OBD2/ENET cable connected on its own port; plug the adapter into the center-console USB data port and its Ethernet cable into the second laptop port. Click "Connect network", optionally "Check the radio", then "Install CarPlay". The installer can restart the radio via OBD2 reset.
3. When the installer asks for a manual restart (single-port: "restart the radio now", ignition off/on; two-port: if the OBD2 reset is not confirmed), switch the ignition off and on once while it keeps waiting. Keep charger and cables connected. Do not restart earlier; an early manual restart can make the installer request another restart.
4. The installer checks DLT 3490 and SSH and runs the install. If DLT 3490 is not open, see Troubleshooting; do not simply repeat Code NCD.
5. After the install: click "Test status". When it passes, pull out the USB Ethernet adapter and plug the iPhone into that USB data port. On problems: Rollback, Details, the DLT 3490 port check under Details > Radio (headunit), and Log. Keep the log.

## 5. Restore the original NCD

- "Restore original NCD" copies the recorded backup over the NCD in the CAF folder and keeps a safety copy of the replaced file; it does not write to the car.
- Close the E-SYS editor first if it locks the file. After a restore, E-SYS must reopen the NCD and Code NCD it to revert the car; this is untested and not an automatic vehicle rollback.
- Use it when HUTR is not 01 after Save, when Save or Code NCD failed, or when the coding was rejected. If the car was already coded and needs a revert, restore the original NCD and code it again in E-SYS (bootloader 00001ABA if asked); treat that path as untested.

## 6. No E-SYS: workshop request

If you do not have E-SYS, hand the request below to a BMW coding workshop with E-SYS and PSdZData covering F020. The installer's "Open the step-by-step guide" link opens this document; "Copy workshop request" copies exactly the text below. The workshop must read HUTR first (it may already be 01), back up the coding, change 00 to 01 only if needed, code the head unit, restart it with a supported adapter and confirm TCP 3490.

```text
BMW F31, EntryNav 1 head unit: HU_ENTRYNAV, software 130.026.001, CAFD 00000DED.
Please back up the head unit coding first, then:
1. Read coding group 4 / System_Adjustment (HUTR), byte 0x0B (NCD address 0x30040B).
2. If the value is 00, set it to 01 (Hybrid). Change no other byte.
3. Save and code the head unit (E-SYS: Edit NCD/FDL, Save, bootloader 00001ABA if asked, Code NCD).
4. Restart the head unit with a DUB-E100 (2001:3c05) or AX88772B (0b95:772b) adapter connected to the center-console USB data port.
5. Confirm that TCP 3490 is open on 192.0.2.2 and report the HUTR value, the CAFD version and the result.
```

After the workshop:

- In the HUTR step choose "Already Hybrid (HUTR=1) or SSH/DLT open: skip this step".
- Plug the adapter into the center-console USB data port, connect the Ethernet cable to the laptop, click "Connect network", optionally "Check the radio" (an active link is enough), then "Install CarPlay" and follow the restart prompt in Step 4.
- The installer cannot read HUTR from the car; the skip relies on your confirmation. If DLT 3490 stays closed, ask the workshop to confirm HUTR 01 and the adapter; do not edit coding on a guess.
- Experimental alternative: the HUTR step also offers "No E-SYS? Use the USB stick fallback" (FLIC), a separate access route that is also untested on real hardware; see [CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md).

## 7. Checklist

- [ ] Car parked, charger connected, ignition on.
- [ ] E-SYS with PSdZData covering F020 and the car's I-Step; OBD2/ENET cable ready.
- [ ] DUB-E100 or AX88772B available; center-console USB data port clear.
- [ ] Network mode selected: single-port or two-port.
- [ ] Connected to F020 (not F030, not `_DIRECT`), interface "Connection via VIN".
- [ ] HU_ENTRYNAV > Read Coding Data done; CAFD 00000DED; original NCD copied.
- [ ] Installer scan: CAFD 00000DED, version checked, one clear candidate, HUTR 00; backup saved; HUTR now 01.
- [ ] E-SYS Edit NCD/Edit FDL > Save; bootloader 00001ABA if asked; no Secure Coding login.
- [ ] After Save: installer "Check the coding file again" shows HUTR 01 (Hybrid).
- [ ] E-SYS Code NCD (or Code FDL depending on version; never Code Default Values) succeeded.
- [ ] After Code NCD: installer "Check the coding file again" still shows HUTR 01; then "I saved and coded it in E-SYS" confirmed; no manual restart before Install.
- [ ] Adapter and network connected; "Check the radio" link active; "Install CarPlay".
- [ ] Ignition cycled off/on once when the installer asked for the restart.
- [ ] DLT 3490 open; install done; "Test status" passed; iPhone plugged in.
- [ ] Backup path, CAFD version, hashes and log kept.

## 8. Troubleshooting

**No E-SYS NCD found**
Read Coding Data was not run, the wrong folder is selected, or no CAFD_00000DED NCD is there. Check the CAF folder under E-SYS Options > Directories, or type the full `.ncd` path. Run Read Coding Data for HU_ENTRYNAV again only if you have not edited the file yet.

**The NCD file is locked or cannot be written**
E-SYS or another program holds the file. Close the E-SYS NCD/FDL editor (or exit E-SYS), then click "Set HUTR to Hybrid" again. The original file stays unchanged; the backup is kept. If the error persists, stop and report.

**HUTR is 00 again after Save**
Do not click Code NCD. Close the editor, click "Restore original NCD" and report. The E-SYS Save path reset or ignored the byte; coding that file would not produce the intended HUTR 01.

**Wrong CAFD (not 00000DED)**
The installer accepts only CAFD 00000DED; it ignores other or invalid NCDs and reports an error if none matches. A foreign NCD (another ECU or CAFD) is not edited. Run Read Coding Data on HU_ENTRYNAV again, or stop if E-SYS does not offer CAFD 00000DED for this car.

**Several candidates**
The installer shows the candidate count and picks the newest file. Verify path and modified time, or type the exact `.ncd` in the path field before scanning. The confirmation dialog warns when more than one candidate exists. If you cannot tell which file is current, move old copies out of the CAF folder and scan again.

**DLT 3490 is not open on 192.0.2.2**
Check the adapter: DUB-E100 (2001:3c05) or AX88772B (0b95:772b) in the center-console USB data port, not a charge-only port. Boot the radio with the adapter connected (ignition off/on). Check the Ethernet link, the laptop interface and the port list under Details > Radio (headunit). Confirm HUTR was 01 after Save and Code NCD succeeded. Do not repeat Code NCD blindly.

**Code NCD reports an error**
Stop. Note the E-SYS message and the installer Log. Do not click Code NCD repeatedly. Re-scan HUTR; if it is not 01 or the file changed, restore the original NCD. If the car was partially coded, return to a workshop with an E-SYS backup and recovery plan; there is no automatic vehicle rollback.

**Bootloader 00001ABA is not listed**
Do not select another bootloader and do not guess. Cancel the Save or Code NCD. Check that PSdZData covers F020 and the car's I-Step (BTLD 00001ABA for the reference EntryNav 1). Report the bootloader list that E-SYS offered.

**Secure Coding / backend login dialog appears**
Cancel. For EntryNav 1, NCD 1.0 with a 132-byte signature, local signing is the documented path; Secure Coding (NCD 2.0/3.0) needs a BMW backend login. Do not enter credentials. Report the dialog.

**Wrong connection target**
If the target list has no F020 entry for the car, or you selected F030 or an entry ending in `_DIRECT`, disconnect and reopen the connection dialog. Use F020 matching the car's I-Step with Interface "Connection via VIN". If F020 is missing, PSdZData does not cover the car properly; stop and do not code with another target.

**HUTR is not 00 or 01 after scanning**
Stop. The installer refuses to edit any other value. The NCD may be from another car or CAFD version, or corrupted. Do not code it.

## 9. Limits and evidence status

Documented or verified in the repository:

- The installer scan, edit, backup and restore logic is in `installer/hutr.py` and is covered by 9 tests with synthetic S-record NCDs (no real NCD, no car).
- HUTR is byte 0x0B in coding group 4 / System_Adjustment at NCD address 0x30040B; 00 = Standard, 01 = Hybrid. The car's own HUTR value is unread.
- E-SYS menu names and automatic signing on Save are documented in the E-SYS manual V22.06 (p. 70 FDL-Editor, p. 113 Coding, p. 192 connection dialog).
- F020 as the F30/F31 connection target, the F030 difference, the `_DIRECT` warning and the Edit NCD/Edit FDL naming come from community sources (see Sources); they were not tested here.

Untested on real hardware or a real NCD:

- Whether the hidden byte survives an E-SYS Edit NCD/Edit FDL Save and is re-signed, and whether the bootloader 00001ABA dialog appears as expected.
- Whether Code NCD succeeds, HUTR remains 01 after the reboot, DLT 3490 opens on 192.0.2.2, and no Secure Coding login appears.
- Whether restore plus re-code reverts the car.
- CarPlay payload, display, audio and touch are outside this guide and remain hardware-gated.

## 10. Sources

Repository files:

- [HUTR-INSTALLER-TECHNISCH-2026-12-27.md](HUTR-INSTALLER-TECHNISCH-2026-12-27.md) - helper behavior, search paths, synthetic tests, open hardware points.
- [ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md) - Option C, open gates, test plan, evidence levels.
- [NEW-FINDINGS-2026-12-27.md](NEW-FINDINGS-2026-12-27.md) - HUTR address, normal NCD coding gate, untested E-SYS workflow.
- [CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md) - HUTR=1 requirements, adapters, workshop path, hardware limits.
- [QUICKSTART-EN.md](QUICKSTART-EN.md) - installer flow for one and two Ethernet ports.
- [obd2-enet-und-stock-2026-12-26.md](obd2-enet-und-stock-2026-12-26.md) - OBD2/ENET and hybrid mode background.
- [hardware.md](hardware.md) - reference F31 EntryNav 1 record (I-Step F020-15-07-501, BTLD 00001ABA, CAFD 00000DED).
- [installer/hutr.py](../../installer/hutr.py) - scan, prepare, restore; CAFD 00000DED only; backup; atomic write.
- [installer/core.py](../installer/core.py) - network modes, link-local 203.0.113.253, OBD2 reset, DLT 3490, port check.
- [installer/web/index.html](../../installer/web/index.html) - step flow, UI labels, "Copy workshop request" text, confirmation dialog.

Web sources (accessed 2026-12-27):

- [E-SYS Manual V22.06 ENG (PDF)](https://bimmerguide.de/wp-content/uploads/2022/10/E-Sys_Manual_V22_06_ENG.pdf) - p. 70 FDL-Editor auto-sign and BTLD/backend prompt; p. 113 Read Coding Data and Code NCD; p. 192 connection dialog with main-series filter, direct-connection filter and "Connection via VIN".
- [bmwcoding.alexvera.org: E-SYS tutorial](https://bmwcoding.alexvera.org/tutorial) - do not choose a connection ending in `_DIRECT`; Connection via VIN; Read Coding Data; Edit FDL; Save; Code / Code FDL.
- [esysmax: BMW FDL coding with E-SYS](https://esysmax.com/bmw-fdl-coding) - FDL-Editor workflow, keep the original NCD, Code / Code FDL naming.
- [BimmerPost F30/F32 coding-cable thread, page 131](https://f30.bimmerpost.com/forums/showthread/965385/coding-cable-and-esys-psdzdata/page/131) - F020 covers F30/F31 (and F20/F22/F23/F32-F36 etc.); choose F020 for these cars.
- [BimmerPost F30/F32 FDL/NCD coding report](https://f30.bimmerpost.com/forums/showthread/2126500/japanese-to-new-zealand-radio-maps-carplay) - Edit NCD may be called Edit FDL depending on E-SYS version; use Code NCD, not Code for VO/FA, not Code Default Values.
- [OpenCAFDMap README](https://github.com/shamair28/OpenCAFDMap) - main series vs E-SYS connection target; F030 as a main-series code (F82 example) while the connection target is the first part of the I-Step (F020).
