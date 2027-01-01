# Stock-Zugaenge EntryNav 1 (HU_ENTRYNAV, 130.026.001) - OSINT/Community

Stand: 2026-12-25, 23:45 CET. Nur lesende Recherche; keine Hardware, keine Kaeufe, keine Konten, keine Kontaktaufnahme. Ziel: praktikable Stock-Zugaenge zu Debug, Hybrid-Feldmodus, DLT 3490 oder SSH ohne F028-Key, soweit sie oeffentlich belegt oder plausibel sind.

## 1. Ergebnis

- **Kein oeffentlicher Stock-Weg zu Debug/SSH ueber Coding, BOLO, BimmerCode oder E-Sys.** Oeffentlich gibt es keinen CAFD-Namen, keine BimmerCode-Option und keinen Forenbericht, der bei EntryNav 1 per Coding DLT oder SSH oeffnet. Der einzige per Coding erreichbare Zustand ist der Hybrid-Feldmodus (DLT 3490, 3804/3806; SSH bleibt aus).
- **BOLO ist kein bekanntes EntryNav-1-Tool, keine Coding-Option und kein Service-Modus.** Belegt ist Bolo nur als NBT-EVO-V850-Firmware-/App-Komponente ("V850 Bolo version 20051B") und als BOLO-Partition in NBT-EVO-HDD-Werkzeugen. EntryNav 1 hat keinen V850/Bolo-Block; in den EntryNav-1-Updates fehlen Bolo/V850. pRoxxxDDs Satz "already open in BOLO" bleibt ein Einzelposten ohne Folgebeleg.
- **`SetMMFactoryCoding` ist kein Debug-/SSH-Schalter.** Der oeffentliche SGBD-Job `_STEUERN_CODING_MM_FACTORY` (Arg 0x00 Default, 0x01 MM Factory Test) toggelt Coding-Dateien; der setuid-Helfer kopiert `/coding/MMFactory/` bzw. `/coding/default/` nach `/coding/`. Im Referenz-Image sind die `System_Adjustment`-Dateien (und damit die Hybrid-Flagge 0x0B) in allen drei Staenden identisch (0x01); nur Audio_System, ExBox, HMI und Telefon_Telematik_Online unterscheiden sich. Kein oeffentlicher Bericht, keine CAFD-Namen, kein SID-0x31-Handler; als Stock-Weg nicht belegt.
- **F028 bleibt der einzige belegte Debug-Start.** `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` existiert in der SGBD; der Start (`31 01 F0 28 01`) ist an Session 0x60 + SecurityAccess 0x15 (RSA-1024/L5) gebunden. Oeffentlich ist kein L5-Key, kein PoC und kein erfolgreicher Login auf EntryNav 1 bekannt; Stand 25.12.2026 berichten unabhaengige Community-Autoren weiterhin "no shell" und "not passwordless".
- **BimmerCode/E-Sys Expert Mode koennen HU_ENTRYNAV-FDL (CAFD-Funktionen) editieren; eine oeffentliche Option fuer die separate `System_Adjustment`-Coding-Gruppe ist nicht bekannt.** Oeffentliche Beispiele nennen 3000 HMI, 3001 ExBox, 3003 Online-Dienste usw.; kein oeffentlicher Name/Funktion fuer Hybrid, Debug oder den Byte 0x0B. `get_coding_flags` liest Gruppe 4, Offset 0x0B, Maske 0xFF und liefert nur 1 (bei Wert 1 = Hybrid) oder 0; einen Debug-Wert gibt es nicht. Debug wird nur ueber den Switch/expliziten `start`-Befehl gewaehlt.
- **Andere Stock-Exploits:** KeenLab/CVE-2018-9322 ist ein Code-Signatur-Bypass mit Root-Shell auf **HU_NBT**, nicht auf EntryNav 1; kein oeffentlicher EntryNav-PoC. CVE-2018-6242 (Tegra-RCM) ist ein physischer BootROM-Kandidat, kein Netzweg, und ohne oeffentliche EntryNav-Toolchain. Der "Debug UART" am Harness fuehrt zum MPC5668 (MCU), nicht zum Tegra; kein Tegra-Shell. Kein oeffentlicher EntryNav-1-USB-, Bluetooth- oder OBD-Exploit; SSH-Defaults passen nicht.

## 2. BOLO

- Oeffentliche Verwendung: CarTech 125203 (27.11.2026) nennt "V850 Bolo version: 20051B / V850 App version: 20051B"; pRoxxxDD schreibt in Thread 97240 "BOLO/app" im V850-/CIC-Kontext. HUTool/HDD-Werkzeuge nennen eine BOLO-Partition fuer NBT EVO.
- EntryNav 1 (Marelli/Tegra, MPC5668) hat laut Spezifikation keinen V850/Bolo; die Projektpruefung von 127 dekomprimierten EntryNav-1-Dateien fand 0 Treffer fuer `bolo`/`v850`.
- pRoxxxDDs EntryNav-1-Satz "It's already open in BOLO, but like in CIC, you need DUB-E100" (CarTech 80075, 15.12.2026) wurde nicht erklaert oder reproduziert. Ein spaeterer Satz "system setup, in entrynav1 Linux" liefert keine Schritte. Kein oeffentlicher BOLO-Service-Modus, kein Tool, keine Coding-Option fuer EntryNav 1.

## 3. Coding / BimmerCode / E-Sys / Hybrid-Feldmodus

- **Oeffentliche BimmerCode-Nutzung auf HU_ENTRYNAV** ist belegt, aber nur fuer CAFD-Funktionen: z.B. HU_ENTRYNAV 3000 HMI `DISPLAY_SIZE_RESOLUTION`, 3001 EXBOX `DISPLAY_VARIANTE`; BimmerCode "HeadUnit -> Expert Mode" wird in Community-Guides fuer HU_EntryNav genannt. Kein oeffentlicher Eintrag fuer Hybrid/Debug/MMFactory.
- **`System_Adjustment`** ist eine eigene Coding-Gruppe (Datei `/coding/System_Adjustment`), keine oeffentlich dokumentierte CAFD-Funktion. In 130_016/130_026/130_010 ist Byte 0x0B = 0x01; `get_coding_flags` interpretiert nur 1 als Hybrid, alles andere als Feld. Es gibt keinen Wert, der Debug/SSH auswaehlt.
- **`debug_mode_manager automatic`** liest `/var/opt/firewall/switch` und im Feldzustand die Coding-Gruppe 4/0x0B. Wert 1 -> `firewall-field-hyb.service` (DLT 3490, ASIX/Edimax, 3804/3806 auf usbDLink0), SSH aus. Debug-Profil (Port 22) nur ueber expliziten `start`/Debug-Switch.
- **Kein oeffentlicher Bericht**, dass E-Sys/BimmerCode per Coding den Hybrid-Feldmodus oder DLT/SSH auf EntryNav 1 oeffnet. Die einzige oeffentliche Spur zu Hybrid/DLT ist unsere statische Analyse der 130.026.001-Binaries, nicht eine Community-Anleitung.

## 4. SetMMFactoryCoding / `_STEUERN_CODING_MM_FACTORY`

- Oeffentlich: SGBD-Doku `entrynav.prg` (EdiabasX) fuehrt `_STEUERN_CODING_MM_FACTORY`: Arg 0x00 "restore default values", 0x01 "set coding data for MM Factory Test"; keine Request-Bytes, keine Security-Angabe, keine Forenberichte.
- Lokal: `/bin/SetMMFactoryCoding` (setuid root, mode 104750) prueft den Aufrufer (`root`/`udsdiag`), kopiert `/coding/MMFactory/` (true) oder `/coding/default/` (false) nach `/coding/`, Log "Coding factory/default values requested", "DJFC"/"Diagnostic Job Factory Coding". Die vmost-Funktion 0x2AA80 (execv `/bin/SetMMFactoryCoding`) ist laut Projektanalyse keinem SID-0x31-Handler zugeordnet; der String `Diag_SetNbm_steurnCodingMmFactory` existiert intern, aber ohne oeffentliche Doku.
- Referenzvergleich 130_026: `System_Adjustment` ist in aktiv/default/MMFactory bytegleich (0x0B = 0x01). Audio_System, ExBox, HMI und Telefon_Telematik_Online unterscheiden sich zwischen default und MMFactory. Der Job wuerde in diesem Image also nicht die Hybrid-Flagge aendern und ist kein Debug-/SSH-Schalter.
- **Antwort auf "per ENET/UDS ohne Root setzbar?"**: Nicht belegt. Der SGBD-Job existiert oeffentlich; ob er ueber ENET/HSFZ ohne SecurityAccess erreichbar ist, ist unbekannt. Kein oeffentlicher PoC, kein SID-0x31-Handler, kein Forenbericht. Ein Bench-Test mit Tool32/E-Sys waere der naechste Schritt, ist aber kein belegter Stock-Zugang. Wegen des Setuid-Helfers und der Coding-Dateien vorher Backup/Recovery planen.

## 5. F028 / Linux Debug Facilities

- SGBD: `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` und `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` (Arg 0x00/0x01). Status/Stop sind gate-frei; Start `31 01 F0 28 01` braucht Session 0x60 + Level 0x15.
- Community: GRlP3n (F11, 130.026.001) hat mit einem drittseitigen `entrynav.prg` nur die Jobnamen gefunden; `31 03 28` -> `7F 31 13` (falsche Laenge), kein Aktivierungsversuch, kein Shell. Xander (F31, 110.x) berichtet Stand 25.12.2026: kein Shell, nicht passwordless; `27 01/03/05` -> `7F 27 7F` in Extended Session; Debug-Job existiert, Routine-ID nicht gepinnt; er extrahiert PSdZData fuer `entrynav.prg`/SWTL. Das deckt sich mit unserem F028/L5-Befund; kein oeffentlicher L5-Key.
- F020 ist im vmost/Gateway Servicehistory, kein Debug-Job. Die Suchphrase "F020/F028 debug" ist irrefuehrend; nur F028 ist LinuxDebugFacilities.

## 6. Andere Community-/Hardware-Wege

- **KeenLab / CVE-2018-9322:** Paper "Experimental Security Assessment of BMW Cars" (2018) zeigt Root-Shells auf HU_NBT ueber einen Firmware-Code-Signatur-Bypass; HU_ENTRYNAV erscheint nur in der Testflotte (X1 F49, MV-130.006.007), kein EntryNav-PoC. Xander (25.12.2026) bestaetigt: "Every demonstrated root shell is on HU_NBT"; die fruehere EntryNav-Behauptung ist eine Fehlinterpretation. Kein oeffentlicher PoC, keine technischen Details (responsible disclosure).
- **CVE-2018-6242 / Tegra RCM:** Fuer Tegra 2/3/4 relevant; EntryNav 1 ist Tegra-basiert. Erfordert Oeffnen, Recovery-Strap und USB-D+/D-; kein oeffentliches EntryNav-Toolchain; Bench-Kandidat, kein Netzweg und nicht fuer den Alltagsbetrieb.
- **UART:** Der Harness-"Debug UART" (Fakra Pin 11/14/16) fuehrt ueber MAX3221E zum MPC5668 (MCU), nicht zum Tegra. Auf der Baseboard gibt es keinen async UART; Tegra-Konsole/USB0/JTAG liegen an der NVIDIA-Kartenkante. Kein Tegra-Shell ueber den Harness-UART.
- **USB/WLAN/Bluetooth:** EntryNav 1 hat kein WLAN; USB ist Host-only, Updates sind signiert. Kein oeffentlicher EntryNav-1-USB- oder Bluetooth-Exploit gefunden. KeenLab betrifft NBT; der fruehere USB-Code-Signatur-Lead ist kein EntryNav-PoC.
- **SSH-Defaults:** Root-Hash `[REDACTED-ROOT-HASH]` (DES) in 130_016/130_026; kein oeffentlicher Klartext, keine Crack-DB-Treffer, GPU-Masken ohne Treffer. Oeffentliche Default-Listen (CIC/NBT/NBT EVO/EntryNav2) nennen EntryNav 1 nicht; NBT `ts&SK412`, EntryNav2 `Entry0?Evo!1` passen nicht. `u/alfiestutoring` (Reddit 1x0q2k1, Okt 2026) behauptet "Got shell root password" per UART/PSdZData, veroeffentlicht aber weder Passwort noch Details; Unit ist ein 2016er F56 Visual Boost/BIS und nicht sicher EntryNav 1. Einzelposten, kein belegter Weg.
- **Projektinterne Wege:** DLT-3490-Injection in LayerManagerService (Boot-Race) ist unter qemu belegt, aber keine oeffentliche Community-Methode; DLT CVE-2020-36244 wird ueber TCP nicht erreicht. FLIC/GStreamer (CVE-2016-9634/9635/9636) ist im Projekt offline belegt, kein oeffentlicher EntryNav-1-Report. Beide ersetzen keinen oeffentlichen Stock-Zugang.

## 7. Anwendbarkeit auf 130.026.001

- **Hybrid/DLT:** Wenn die Fahrzeug-HU bereits Coding-Gruppe 4/0x0B = 1 hat (Referenz 130_026: ja; konkrete HU nicht gelesen), ist DLT 3490 erreichbar; sonst ist kein oeffentlicher Weg bekannt, die Flagge zu setzen. `SetMMFactoryCoding` aendert `System_Adjustment` im Referenz-Image nicht.
- **Debug/SSH:** Nur F028-Start mit L5/0x15; kein oeffentlicher Key/Tool/Umgehung. Root-Passwort weiter offen.
- **Coding-Tools:** BimmerCode/E-Sys Expert Mode koennen CAFD-Funktionen; keine oeffentliche Hybrid/Debug-Option. Ein Versuch, die Gruppe 4 per FDL zu setzen, ist nicht belegt und ohne CAFD-Namen nicht anleitbar.
- **Hardware:** RCM ist der einzige oeffentliche starke Root-Kandidat, aber physisch und ohne EntryNav-Toolchain. UART/Harness gibt nur MCU-Logs.
- **Nicht anwendbar:** Bavarian SSH Client (NBT/NBT EVO, kein EntryNav), EntryNav2-Feature-Installer-Codes, BimmerCode-Standardcodings, OrangeTool/HUTool (kein EntryNav-1-SSH).

## 8. Offene Punkte

1. Ob `_STEUERN_CODING_MM_FACTORY` ueberhaupt ueber ENET/HSFZ erreichbar ist (SGBD-Job vs. interner DJFC-Pfad) und ob er auf einer realen 130.026.001-HU die Coding-Dateien aendert. Nur Bench.
2. Ob es eine versteckte CAFD-Funktion fuer `System_Adjustment`/Hybrid gibt; oeffentlich nicht benannt. E-Sys-Lesen der CAFD/NCD waere der Weg.
3. L5-Key fuer 0x15 und Root-Klartext; weiter offen.
4. RCM-Faehigkeit (Tegra 3, Recovery-Strap, USB-PID) am eigenen Board; physischer Bench.
5. `u/alfiestutoring`-Passwort/Hash-Gleichheit mit `[REDACTED-ROOT-HASH]`; ungeklaert.

## Quellen

Siehe [sources.md](sources.md) und die Auszuege unter [snapshots/](snapshots/). Projektbelege: [root-ssh-exploit](../../docs/root-ssh-exploit-2026-12-23.md), [gate-freie-routen](../../docs/gate-freie-routen-2026-12-25.md), [GESAMTSTAND](../../docs/GESAMTSTAND-2026-12-25.md), [hu-schwachstellen](../../docs/hu-schwachstellen-internet-2026-12-25.md).
