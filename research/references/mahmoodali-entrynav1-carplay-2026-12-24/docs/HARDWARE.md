# Read-only discovery for the F48

Owner baseline, awaiting an independent read — 2016 F48 sDrive18d, F056, Business Navigation, HU_ENTRYNAV, EUROPE ROUTE 2016-2, RL_EntryNav_Nav_I16293A. Map and navigation builds identify neither the whole OS nor the board. Keep VIN, registration and serials local.

## First pass (stop here initially)

1. If you have a recent head-unit identification screen from this car, use it. Otherwise park securely, apply the parking brake, engine off, ignition on. Keep the session short. Stop on low voltage, warning, unexpected restart or uncertain prompts. Close other diagnostic apps.
2. Use your existing working [BimmerCode connection procedure](https://bimmercode.app/manual/). For ENET use a compatible Ethernet interface on the device running BimmerCode. Plug ENET into the driver footwell OBD socket and Ethernet into that device. Select the ENET cable adapter type, Connect and the X1 F48 where prompted. Phone OS network settings vary, follow the matching manual section. A Windows cable alone doesn't connect an iPhone. Don't buy anything for this pass.
3. Select Headunit and wait for reading to finish. Record the exact ECU name and any CAFD number **with version** from identification/details if shown. If only a friendly name appears, capture that and the available information screen. Crop out identifiers, QR codes, paired devices and file names. If another generation appears, stop. No Code, restore or reset.
4. If already visible, record current I-Step and HWEL, BTLD and all SWFL entries. Otherwise leave them blank. No full FA/VO, SVT, backup or extra vehicle session required for the first pass.
5. Optional only if comfortable viewing Expert Mode. Within the HU search each of REMOTE_HMI, TERMINAL_UI, CARPLAY, APPLE, WLAN, APIX. Record section, exact matching label and displayed value privately. Do not touch values. Back out without saving or coding. If search is unavailable, leave unchecked. Disconnect in app, unplug and switch ignition off.

For step 2 follow [BimmerCode's wired instructions](https://bimmercode.app/manual/) with the transmission in Park or neutral as appropriate and unnecessary electrical loads off. After plugging in, enable airplane mode. On iOS turn off Bluetooth and Wi-Fi, wait for an address in Settings → Ethernet, then allow local network access in the app. On Android 11+ use Ethernet tethering under Connections if supported. Android 5–10 uses the separate static configuration in the manual. If the necessary adapter is missing, skip this connection. Restore phone settings after disconnecting.

All six labels are **unknown** on this CAFD. REMOTE_HMI and TERMINAL_UI are integration leads from [other generations](https://github.com/dommett/bmw-cic-carplay/blob/main/docs/TROUBLESHOOTING.md). CARPLAY and APPLE may be unrelated media/configuration strings. WLAN and APIX cannot establish radio population or a graphics API. A filtered UI or opaque backup can hide labels. Compare with the matching CAFD definition offline before drawing conclusions.

## Windows, disconnected

Python 3.13 was found locally. No packages, administrator rights or E-Sys needed.

```powershell
# From the repository root
python .\tools\discover.py --quick
Get-Content .\private\quick.json
```

Enter HU_ENTRYNAV only if explicitly visible. A friendly name alone means leave blank and stop. For the optional CAFD paste one full identifier such as `CAFD_000012AB_001_002_003` or leave blank. Do not copy the F30 values into the form. Disconnect normally even if skipping steps 4 and 5.

For a later full inventory run the following in the same directory.

```powershell
python .\tools\discover.py
Get-Content .\private\report.json
```

Schema 2 compares the entries against [one public F30 report](https://github.com/SimonRenggli1/entrynav1-carplay/issues/1). Each result says whether the listed ID and version appeared in your input. Other versions and missing versions are separate. Unchecked means no entries supplied. The reference lists one SWFL and may be incomplete. Keep all your SWFL entries. A partial match never approves installation. A stop report is saved successfully even when the generation is unknown. Check the status field.

Enter just the eight hex digits following a component type, optionally followed by its three underscore-separated version fields, e.g. 000012AB_001_002_003. Enter additional entries one per prompt. Press Enter on a blank line to finish each group. Leave unavailable fields blank. Check the report before sharing. Rename an earlier report locally before repeating. Prompts and errors go to the console. No files are sent anywhere.

Optional backup check **instead of** the plain command. BimmerCode stores coding data when read. On iOS use Files → On My iPhone → BimmerCode → Backups. On Android use the app's export/share option where available or the Backups path in the [manual](https://bimmercode.app/manual/). Copy only a known HU file to a private local folder and rename the copy hu.bin. Skip if ambiguous. Example with a copy in Documents —

```powershell
python .\tools\discover.py --backup "$HOME\Documents\hu.bin"
```

The scanner looks for six case-insensitive byte substrings in ASCII and both UTF-16 byte orders. It cannot decode NCD, archives, encrypted data, values or provenance. Null means skipped, [] means no plain matches. Never share the raw export. A report is a worksheet, not ECU verification.

## Escalate only if identification is incomplete

ENET is transport. No raw requests, service discovery, security access or third-party probe scripts. If BimmerCode cannot expose the hardware, request an existing BMW workshop/ISTA ECU identification printout for the HU only, with part number and software versions. Decline programming, service functions, resets and fault clearing.

If E-Sys already works with an appropriate authorised dataset, use the following read controls only. [E-Sys 22.06 Help](https://bimmerguide.de/wp-content/uploads/2022/10/E-Sys_Manual_V22_06_ENG.pdf) describes Coding and VCM. Names may differ in 24.06.01. Stop if uncertain.

1. Connect via ENET to the matching F056 target using the vehicle connection, no direct ECU/Gateway workaround. If PSdZ initialisation fails, stop. Preserve the redacted error, configured data root and dataset version. A local archive name does not establish integrity, compatibility or installation. No dataset changes required now.
2. Expert Mode → VCM → Master → I-Steps → Read. Record current, shipment and last if available. In SVT Actual use Read SVT for the stored inventory. In Coding → Read ECU where supported obtain the live inventory. Distinguish cached from live and flag differences. Never calculate a target or execute a TAL.
3. Expand only HU_ENTRYNAV (often 63 hex). Transcribe HWEL (hardware reference), BTLD (bootloader), every SWFL (application firmware) and CAFD (coding definition) with versions. Prioritise HWEL and SWFL for matching firmware. A version alone cannot identify a populated component.
4. FA/VO describes ordered equipment. Only if needed for an option discrepancy use Coding → Read FA and record relevant option codes locally. Never activate changes or write FA. Full exports can contain VIN. Disconnect without coding.

If connection fails, check cable seating, correct vehicle selection, ignition and exclusive adapter use, then disconnect. Do not cycle repeatedly, disable protections or try other chassis. A supported diagnostic read may wake modules. The local utility never connects.
