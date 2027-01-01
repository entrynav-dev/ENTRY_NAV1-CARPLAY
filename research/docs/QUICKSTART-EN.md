# F31 CarPlay Installer - English Quick Start

This guide installs CarPlay on a stock BMW F31 EntryNav 1 (ROUTE, software
130.026.001). The installer UI is in English.

> Version 0.9.0 note: the UI is now a guided step flow with Details, Help and
> Log, and an E-Sys HUTR step. Some panel names below ("Adapter & Network",
> "Single-port mode: 2 steps") refer to 0.8.0; in 0.9.0 the same functions are
> under Details and the network step, with a "Only one Ethernet port?" button.
> See [INSTALLER-0.9.0-RELEASE-NOTES-EN.md](INSTALLER-0.9.0-RELEASE-NOTES-EN.md)
> and [ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md).

## Requirements

- A DUB-E100 or AX88772B USB Ethernet adapter plugged into the headunit USB
  data port (the center-console adapter).
- One Ethernet port on the laptop. A second Ethernet interface is optional and
  enables the automatic two-interface flow.
- An OBD2/ENET cable for the optional vehicle check in single-port mode.
- For the normal DLT route, the headunit must start in the hybrid field mode
  (HUTR=1) so DLT 3490 and the USB Ethernet driver become available. Without
  this mode the DLT boot path cannot work.
- For a headunit with HUTR=0 symptoms, installer 0.7.0 adds the experimental
  FLIC fallback (section below): a FAT32 USB stick and the same USB Ethernet
  adapter for the second phase.
- Park the car. Backup and rollback are built into the installer.
- Hardware status: the full path is not yet tested on a real headunit,
  including the experimental FLIC route.

If a supported USB adapter is still not recognized after an ignition cycle
with the adapter connected, the head unit is probably not booting in HUTR=1.
The exact HUTR value in this car has not been read. Installer 0.9.0 can
prepare a local E-Sys NCD (HUTR 00 -> 01), but it does not write HUTR to the
head unit; E-Sys still signs and codes it. Read the
[HUTR=0 CarPlay guide](CARPLAY-GUIDE-EN.md) and use the experimental FLIC
fallback below if no E-Sys is available. BMW coding is an alternative, not a
prerequisite for that fallback.

## One Ethernet port, one cable at a time

This is the two-step flow for a laptop with a single Ethernet port.

1. Unpack the installer ZIP completely and start
   `Start-F31-CarPlay-Installer.cmd` on Windows (or the `.command` on macOS, or
   run `python3 installer/f31_carplay_installer.py`).
   On Windows, use Explorer "Extract All" or PowerShell `Expand-Archive`;
   Windows built-in `tar` fails on this ZIP because it has no directory
   entries. The ZIP will include directory entries in a later build.
2. On the Installation page, tick **Only one Ethernet port?** (or use the same
   option in **Adapters & Network**). The page now shows
   **Single-port mode: 2 steps**.
3. **Step 1 - OBD2/ENET at the laptop.** Plug the OBD2/ENET cable into the
   laptop Ethernet port. Optionally click **Read vehicle (OBD2)** to check the
   gateway and software status. This step reads only; it does not restart the
   radio.
4. **Step 2 - Switch cable, install, restart the radio.** Unplug the OBD2/ENET
   cable from the laptop and connect the Ethernet cable from the center-console
   USB adapter. The adapter must be plugged into the car. Click **Install
   CarPlay** and confirm the dialog.
5. The installer checks the headunit and whether the cable is still in the
   OBD2 adapter. If the cable is still there, it stops with a clear message.
   Otherwise it waits for DLT 3490. Single-port mode sends no OBD2 reset.
6. When the page shows **Restart the radio now**, turn the ignition off and on
   once. The radio boots with the USB adapter connected, so the car can detect
   the adapter (requires HUTR=1 and a supported adapter). This is the same boot
   condition as the automatic OBD2 reboot in
   two-interface mode; the installer is already listening while the radio
   restarts. If DLT 3490 was already open, it first waits for the old port to
   close.
7. The installer then catches the fresh LayerManager start and continues:
   root via DLT, backup, upload, service setup, and test. Follow the messages
   on the page. If it reports that the LayerManager start was missed, restart
   the radio again when asked (ignition off/on), then repeat the installation.
8. After the installation, plug in the iPhone. The `entry-carplay` service
   starts automatically when the phone is detected. This version has no iDrive
   menu.

### Why is there no automatic OBD2 reset in single-port mode?

With one cable at a time, the laptop cannot be connected to the OBD2 port and
the center-console adapter during the same reboot. Sending the OBD2 reset
would force a cable swap inside the radio's boot window. The guided flow moves
the cable first, starts listening, and then asks you to restart the radio.
The radio still boots with the USB adapter connected, which is what makes the
car detect the adapter. The automatic OBD2 ECU reset remains available in
two-interface mode.

If you need the fully automatic OBD2-triggered reboot, both adapters must be
reachable at the same time (for example through a second Ethernet interface).
With a single interface and one cable at a time, the manual restart is the
equivalent trigger.

## Two Ethernet interfaces

With a second Ethernet interface available, select no single-port mode:

1. Connect the OBD2/ENET cable and the center-console adapter to the laptop.
2. Click **Install CarPlay**.
3. The installer may reboot the headunit via OBD2 UDS `11 01` and then catch
   the fresh DLT/LayerManager start. If the automatic reset is not confirmed,
   restart the radio manually at the prompt.

## HUTR=0 / FLIC fallback (experimental, installer 0.7.0)

Use this for a head unit that boots with HUTR=0 symptoms (the supported USB
Ethernet adapter is not recognized, so DLT 3490 and SSH 22 stay closed). The
fallback needs no BMW coding, no OBD2 reset and no DLT. The installer itself
still does not write HUTR to the head unit.

1. Start the installer. Open the HUTR step, click **No E-Sys? Use the USB
   stick fallback** (or open Details > USB stick fallback and click
   **Prepare FLIC USB file**). The installer builds one
   file `p.mp4` with its own SSH public key and shows the file path, size and
   SHA-256.
2. Copy `p.mp4` to the root of a FAT32 USB stick and keep it the only media
   file on the stick.
3. Park the car, switch on the head unit and wait until it has fully booted.
   Insert the stick into the USB port.
4. Press **MEDIA** and select the USB source. If playback starts by itself,
   let it run. Otherwise open **Directory / Folder** or **Music** (not
   **Videos**) and select the entry shown as `p` (the media browser strips the
   `.mp4` suffix).
5. Keep the stick inserted and the unit powered for at least 60 seconds. The
   track may restart when the file ends; let it run. If playback stops, select
   `p` and play it again. Do not remove the stick before the wait is over.
6. After the wait, remove the stick. Connect a DUB-E100 or AX88772B adapter to
   the car's USB port and the Ethernet cable to the laptop.
7. Connect the laptop and click **Install CarPlay**. If SSH 22 answers with
   the installer key, the installer continues with the normal preflight,
   backup, upload, service setup, test and rollback. If neither SSH 22 nor
   DLT 3490 is open, it sends no OBD2 reset and stops with the FLIC steps.

**Experimental:** The FLIC route is verified under qemu end-to-end on the
gst-launch/decodebin2 bench (installer bootstrap as uid=0, installer key
installed once, mocked root stage DONE); the `w1-cmd` payload is statically
verified against the real `vmostAuxInUSB`, but the actual `vmostAuxInUSB`
runtime and hardware are not verified. No real head-unit run exists yet. The
root/sshd/iptables/PSM/ASIX chain, the USB media trigger and indexing of
`p.mp4`, the adapter swap and CarPlay display, audio and touch are hardware
gates. An unresolved PLT slot may abort the process before the target call on
a real unit. `w1-url` and pre-warm are research fallbacks, not part of the
default owner flow. Test on a parked car with a backup and a recovery plan.
Details: [HUTR=0 guide](CARPLAY-GUIDE-EN.md) and
[release notes](INSTALLER-0.7.0-RELEASE-NOTES-EN.md).

## If something goes wrong

- **"Ethernet cable is still in the OBD2 adapter"**: move the cable to the
  center-console USB adapter and start again.
- **DLT 3490 not found / LayerManager start not seen**: make sure the USB
  adapter is plugged into the car's USB data port, then restart the radio
  (ignition off/on) while the installer is waiting.
- **No adapter detected by the car**: the radio must boot with the USB adapter
  inserted and in hybrid field mode. Without HUTR=1 the DLT path cannot open.
  For HUTR=0 symptoms, use the experimental FLIC fallback above.
- **FLIC entry not listed**: check that `p.mp4` sits in the root of a FAT32
  stick, is the only media file on the stick, and open Directory/Folder or
  Music, not Videos. The entry is shown as `p`, without the `.mp4` suffix.
- **No SSH after the FLIC wait**: keep the stick inserted and the unit powered
  for at least 60 seconds, then play `p` a second time if playback stopped.
  If SSH 22 still does not answer, the FLIC route did not succeed on this
  unit. The installer sends no OBD2 reset in this mode and stops with the
  steps; check the Log tab.
- Check the **Log** tab for diagnostics. Backup and rollback remain available.
