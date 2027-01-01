# Gesamtstand und Verstaendnis - Abschluss 24.12.2026

Konsolidierte Zusammenfassung alles dessen, was im Projekt verstanden und
statisch bzw. read-only belegt wurde. Keine Aenderung am Fahrzeug, kein
getesteter Root-/SSH-PoC, keine Hardware-Inbetriebnahme. Alle Aussagen sind
Datei-/Bausteinbefunde oder als Bericht/Behauptung markiert.

## 1. Fahrzeug, Generation, Referenz

- Ziel: BMW F31 LCI 316d (2018), Besitzerangabe **EntryNav 1** (`HU_ENTRYNAV`,
  Kartenfamilie **ROUTE**). EntryNav 2/EntryEvo/NBT EVO sind andere Plattformen
  und nicht anwendbar.
- Eigene read-only ENET-Messung (22.12.2026): HU 0x63, SWFL/BTLD/FLSL/IBAD
  **130.026.001**; HWEL `000019FA 004.003.003`; CAFD `00000DED 003.015.041`;
  Gateway `203.0.113.108` (UDP-Discovery 6811, HSFZ/UDS TCP 6801).
  Spannung 11,44 V -> 14,82 V; DTC HU 111 / GW 36 / DME 1. Kein Schreibbefehl,
  kein F028.
- Kontakt-HU meldet **130_008_003** (F101 23 Eintraege); die Vergleichsbytes
  (v. a. Gateway-Callback) fehlen. Referenz-Extrakte: AFS/EVFS 130_026_001,
  aeltere Staende 010_006_019 und 130_016_001.

## 2. Root-/SSH-Kette (statisch, nicht am Auto verifiziert)

- UDS-Routine **F028** in `vmostcdcfb` (Tabelle ab 0xA3830, Eintrag 0xA3B90,
  Start-Handler 0x2AE14, Stop NULL) ruft `/bin/debug_mode_manager` (setuid
  root, gid 2002). Debug-Mode startet `sshd`, laedt ASIX-Treiber und setzt
  Debug-Firewall (TCP 22 auf `usbDLink0`/`eth0`).
- Vorgelagertes Gateway-Gate der Referenz 245C: Session 0x60 + Security-Level
  0x15, sonst 0x7E; fuer 130_008.001/003 fehlen die Bytes. Gate-frei sind
  Status (`31 03 F0 28`) und Stop (`31 01 F0 28 00`); der Start bleibt
  gegated (Stand 25.12.2026).
- udev `96-ethDLink.rules`: DUB-E100 (2001:3c05) oder AX88772B (0b95:772b) ->
  `usbDLink0`, `192.0.2.2`.
- Root-Hash in `/etc/shadow`: `[REDACTED-ROOT-HASH]` (DES) in 130_016/130_026; nicht
  geknackt. Kein Klartext-Passwort, kein Login.
- Verifikation: `exploit/verify_chain.py` 11/11 PASS (Statik);
  Vorgehen: `exploit/entrynav1_ssh_exploit.md`.

## 3. Netzwerk und USB

- ENET bleibt reines Diagnose-/UDS-Netz; kein Shell-/Root-Zugang darueber.
- USB-Ethernet-Lead (Forenbericht, unverifiziert): DUB-E100 oder AX88772B am
  HU-USB-Port, dann SSH mit Passwort. Eigener Test mit AX88772B: kein Link,
  keine LED. DUB-E100 nicht getestet. Kein Benutzername, keine IP, kein Port,
  kein Erfolgsbericht belegt.
- NW-Agency (kommerziell, VIN-basiert) bewirbt SSH auf EntryNav; keine
  technischen Details, EntryNav-1-Zusage nicht unabhaengig bestaetigt.

## 4. Kontaktbehauptungen zu FLIC (nicht uebernommen)

- Behauptet: FLIC-Datei per USB -> Decoder-Adressfehler -> OOB-Write ->
  Media-Prozess stirbt -> HU rebootet (nur DoS); GOT-Redirect nur im Emulator;
  Hardware ASLR + NX + "keine Gadgets"; kein USB-Kanal gegen ASLR; Root nicht
  erreicht.
- Statisch: `libgstflxdec.so` = GStreamer 0.10.31 (SHA-256 `5c3b987b...`),
  ungepatchte `flx_decode_delta_fli` (CVE-2016-9634/9635/9636/9807), Plugin
  registriert (`video/x-fli`), Player-Pfad `filesrc` + `decodebin2` ueber
  `createMediaPlayer` (`libauxin-generic` -> `libauxin-player`). Aufrufer:
  `vmostMMP` (Service `User=root`, `WatchdogSec=30`, `OnFailure=msr-fake-action@`)
  und `vmostAuxInUSB` (`User=media`). Welcher Prozess eine USB-Datei oeffnet,
  ist nicht runtime-getestet.
- Gegenprobe: "keine Gadgets" falsch (320 in `libgstflxdec`, 9.846 in
  `vmostMMP`, 19.082 in `vmostAuxInUSB`); `.got` writable, kein GNU_RELRO;
  `vmostMMP` ET_EXEC (nicht PIE); GNU_STACK RW = NX-Merkmal; ASLR/NX-Laufzeit
  nicht gemessen. "Root unmoeglich" ist nicht bewiesen, nur kein PoC bekannt;
  die DoS-Beschreibung ist mit Service-/Watchdog-Konfiguration vereinbar.
- Details: `docs/flic-dos-pruefung-2026-12-24.md`.

## 5. MP4-PoC (statisch)

- `poc_frag_QUE_CRASHEO_LA_HU.mp4`, 771 B, SHA-256
  `2428f284b0fde04c670e16716b05afc2f4b54efe3ddef4bacce83b56f921c804`.
- Fragmented MP4 mit `trun sample_count=0xFFFFFFF8`; 16 + 0xFFFFFFF8 = 8 (32
  Bit) -> qtdemux 0.10.31 Heap-Overflow, Muster CVE-2024-47537 (GHSL-2024-094).
  Nicht ausgefuehrt. Doku: `docs/poc-frag-mp4-2026-12-23.md`.

## 6. CVE-Liste des Kontakts (Pruefung 24.12.2026)

- **Betroffen:** expat 2.0.1 (`libexpat.so.1.5.2`, SHA-256 `0a739644...`) bei
  CVE-2009-3720, 2015-1283, 2016-0718, 2016-4472, 2019-15903, 2022-40674;
  flxdec 0.10.31 (2016-9634/35/36); libgstmatroska 0.10.31 (2022-1922);
  libxml2 2.7.7 (2012-5134, 2011-3919, 2015-8317, 2016-1834/-1838/-1839);
  libpng 1.2.50 (2015-8126); OpenSSL 1.0.1c (2014-0160, 2014-0224); TagLib
  1.9.1 (Code-Muster 2018-11439); libexif 0.6.15/16 (2016-6328, 2018-20030,
  2020-13112), aber **kein ELF-Nutzer** im Scan von 3.362 ELFs.
- **Nicht anwendbar auf libarchive 2.8.4:** CVE-2016-1541 (AppleDouble-Funktion
  erst ab 3.1.0), 2016-4300 (kein 7zip), 2016-4302 (betrifft RAR, nicht CAB;
  kein RAR-Reader), 2016-8687 (bsdtar, nicht vorhanden). libarchive 2.8.4 ist
  aber im Root-Agenten `kisuswagnt` gelinkt (mit Expat-XAR-Pfad).
- **Korrekturen:** CVE-2016-4302 = RAR; `.wpl` geht in totem-pl-parser 2.32.6
  an SMIL/xine-XMLParser, nicht an libxml2; libxml2-XSPF/CXMLParser ist ein
  anderer Pfad; zlib 1.2.3: CVE-Texte nennen 1.2.8, `inflateMark`/`crc32_big`
  fehlen als Exporte (Uebertragbarkeit offen).
- **PwnKit-Fingerprint:** `/usr/bin/pkexec` 0.97, FIS-Modus 104755 (setuid),
  `main` ohne argc<1-Pruefung, glibc 2.15 mit gconv; statisch konsistent,
  aber kein lokaler/USB-Weg belegt.
- **SSH-Host-Keys** in allen drei EVFS-Staenden bytegleich (RSA/DSA/SSH1),
  keine `authorized_keys`; Host-Keys sind kein Login. Details:
  `docs/ssh-host-keys-2026-12-23.md`.
- Details: `docs/cve-medien-bibliotheken-2026-12-24.md`.

## 7. Weitere gepruefte Punkte

- Bavarian SSH Client: ENET/HSFZ-Client fuer NBT/NBT EVO, SSH laut Website
  bis Neustart, keine EntryNav-1-Zusage, keine F028-Bytes im Binary.
- PSdZData von 330 GB auf 113 GB bereinigt (F-Serien und E60 behalten).
- Maintenance-Initramfs: Telnet/ifdeb, kein sshd; UPD07032 Android, kein
  CarPlay-Stack.
- MP3/TagLib: Produktions-TagLib 1.9.1 (nicht 1.11.1), Tracker nur im
  UPD07041; HMI-Bilddecoder-Kandidat DevIL 1.7.8, Erreichbarkeit offen.

## 8. Offene Punkte (priorisiert)

1. **`/bin/busybox` im Feld pruefen**: FIS Mode 104755 (setuid root), BusyBox
   1.18.4 ohne `/etc/busybox.conf`. Wenn aktiv, ist `busybox sh` trivialer
   Root und alle anderen Wege nur Reserve.
2. PSM-"neue Nutzer anlegen" (`CreateNewUser`/`DeleteUser`, root per D-Bus aus
   `media`/`udsdiag`, **wollen wir nutzen, falls sinnvoll**) auf der Bench
   testen; schreibt `/etc/passwd`, `/etc/shadow`, `/etc/group` (FIS-getrackt).
3. Gateway-F028-Gate (0x60/0x15): Sequenz steht (Session 0x60, dann `27 15`
   Seed, `27 16` 132-Byte-Key). Der Key-Algorithmus ist geklaert (25.12.2026):
   RSA-1024-Signatur mit e=3 ueber 16-Byte-MD5, Callbacks im BTLD, fuenf
   Moduli ab Flash 0xE4900, privater Schluessel nicht in der Firmware. Der Key
   ist nicht aus dem Seed berechenbar; fuer den Debug-Start gibt es keinen
   Gate-freien Weg (Status/Stop sind gate-frei). Siehe
   [BTLD-Krypto](btld-crypto-und-shadow-2026-12-25.md) und
   [Gateway-Bypass](gateway-bypass-2026-12-25.md).
4. Fehlende 130_008_003-Bytes besorgen (enthalten die Seed-/Key-Logik ggf.).
5. Root-Hash `[REDACTED-ROOT-HASH]` klaeren (nur Hash bekannt).
6. DUB-E100-Test + Netzwerkmitschnitt auf Bench-Unit; welcher Prozess oeffnet
   USB-Medien (`vmostMMP` root vs. `vmostAuxInUSB` media).
7. FLIC-/MP4-Exploitabilitaet nur offline/QEMU/Bench testen (Heap-Layout,
   GOT-Ziele, Info-Leak); kein Test am Alltagsauto.
8. Apple-Auth/HAL: 40 HAL-Funktionen des CarPlay-Kerns implementieren, sobald
   Zugang/Dump vorliegt.
9. Falls kein Software-Weg: MMI-Box oder Headunit-Tausch auf EntryNav2/NBT EVO.

## 9. Was ausdruecklich nicht behauptet wird

- Kein funktionierender Root-/SSH-Exploit, kein CarPlay auf EntryNav 1.
- Keine Laufzeiterkenntnis zu ASLR, NX-Durchsetzung, Heap-Verhalten oder
  Erreichbarkeit konkreter Dateien an der HU.
- Keine Uebernahme von Kontaktaussagen als Tatsache; Berichte sind so markiert.
- Keine personenbezogenen Daten, Passwoerter, Tokens oder privaten Schluessel
  in dieser Datei; nur Rollenbezeichnungen.

## 10. Dateien und Hashes (Auswahl)

- `docs/flic-dos-pruefung-2026-12-24.md` - FLIC-Gegenpruefung
- `docs/xander-sdk33-analyse-2026-12-24.md` - Xander-Teardown, RCM, HUD, SWFL-Rollen
- `docs/sicherheitsbefunde-2026-12-24.md` - konsolidierter Sicherheitsindex
- `docs/gateway-gate-und-securityaccess-2026-12-24.md` - SID-Dispatch, Session-/Level-Tabellen, SecurityAccess 0x27, F028-Gate 0xDDBC0
- `docs/alternativen-ssh-cve-und-psm-2026-12-24.md` - OpenSSH-CVEs, Debug-Ports, PSM-LPE (neue Nutzer anlegen)
- `docs/cve-medien-bibliotheken-2026-12-24.md` - CVE-Bericht
- `docs/poc-frag-mp4-2026-12-23.md` - MP4-PoC
- `docs/ssh-host-keys-2026-12-23.md` - Host-Keys
- `knowledge/ALLES-2026-12-23.md` - Wissensbasis
- `exploit/verify_chain.py` - statischer Verifizierer

## 11. Nachtrag 24.12.: Xander-Repo und Firmware-Karten

Spaet am 24.12. kamen zwei weitere Quellen dazu, beide als Snapshot in
`references/`:

- **XanderSDK33** (Commit `2434a803`, 6 Stars, keine Lizenz): Teardown
  (VCM `900-60852` mit Tegra + Micron-NAND, Sockel Yamaichi `AK 22 15366 FF`,
  Baseboard mit SPC5668/APiX2/EPM570/CDCE937/THGBM4G6/W25Q32/ADV7180/TEF7000/
  SAF7741/u-blox/HM11PNL/TLF4277), Header-Messung (C 2x12, B 2x20, A 1x5; kein
  async-UART; 307,7-kHz-Bus C4b/C5o; MHz-Bus C7o/C6o; B20o = 8,2 V), UDS-Messung
  (`10 03` -> `50 03 00 32 01 F4`, `22 F186` -> `03 81`, `27` -> `7F 27 7F`,
  `31 03 28` -> `7F 31 13`), RCM-Werte (`0x2 -> 0x7000E450`, `0x10 ->
  0x7000E400`), HUD FBlock `0x82`, Manifest 21 SWFL, Andream-Box (SPHE8388,
  root-frei, unsigniert). Details: `docs/xander-sdk33-analyse-2026-12-24.md`.
- **mahmoodali-01** (MIT, Commit `b635db6`): Carlinkit-CPC200-CCPA-Receiver,
  nur Simulation; `CAPABILITY-AUDIT.md` (USB-Rollentausch als erstes Gate,
  Apple-Auth, Video Baseline, Audio) und `STATIC-ANALYSIS.md` (Tegra-2-Indizien,
  Terminal-UI, Remote-HMI).
- **Unsere Gegenproben:** PMC-Adressen gegen Linux `pmc.c` bestaetigt;
  `0955:7820` = T20 (nicht T30); T20 ohne klassisches Fusee Gelee; SWFL-XMLs
  signiert (RSA-1024/MD5), nicht verschluesselt; IKCONFIG stammt aus dem
  Maintenance-Kernel 246E, Produktions-APPKERN 246D ist ZV-komprimiert und
  offen; Tegra 2 (unsere Dateien) vs. Tegra 3 (Xander) offen; USB-Gadget-
  Konfiguration offen (unterschiedliche Images).
- **Sicherheitsbefunde** jetzt als Index: `docs/sicherheitsbefunde-2026-12-24.md`
  (S1 PSM-LPE "neue Nutzer anlegen", S2 Debug-Ports, S3 F028, S4 Hash, S5 OpenSSH, S6 Medien-Parser,
  S7 Bibliotheks-CVEs, S8 PwnKit, S9 RCM, S10 Andream, S11 earlystarter/kmem,
  S12 busybox setuid-Frage, S13 systemd1 ohne polkit).

## 12. Nachtrag 24.12.: Gateway-Gate und SecurityAccess (245C/245D/245E)

Statische Analyse an 130_026_001 (Image-SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`);
Details: `docs/gateway-gate-und-securityaccess-2026-12-24.md`.

- **SID-Dispatch** `0x148C18`, 16-Byte-Records: 0x10 -> 0x14AFE8, 0x27 ->
  0x14AD18, 0x31 -> 0x14C310, 0x3E -> 0x14B0E0, 0x85 -> 0x14B140.
- **Session:** Tabelle `0x148D18`; `10 60` -> `50 60 00 5F 03 E8`, `10 02` ->
  `50 02 00 5F 03 E8`. Uebergaenge ueber `0x14C478`: 0x60 nur aus 1/3/0x60,
  0x41 nur aus 3/0x41, 0x42 nur aus 2/3/0x41/0x42, 0x43 nur aus 0x41/0x43.
- **SecurityAccess 0x27:** Leveltabelle `0x148D48` (3 Versuche, 5000 ms,
  Seed 8, Key 132 = 0x84). **Korrigierte Sequenz:** `27 15 <4>` ->
  `67 15` + 8-Byte-Seed, `27 16 <132>` -> `67 16`. Erfolg setzt `0x4005A525`
  ueber `0x14A110`; NRC 0x13/0x22/0x24/0x31/0x35/0x36/0x37.
- **F028-Gate 0xDDBC0:** Sessionbyte 0x60 + Level 0x15, sonst F5 -> `0x4C040`
  -> **NRC 0x7E**. Antwortmapping F1->0x12, 2->0x13, 4->0x22, F6->0x33.
- **Seed-/Key-Algorithmus (25.12.2026):** `0x433D8` ist eine Tabelle mit zwei
  Funktionszeigern; die Callbacks sind BTLD-Code (`0x1FFE45` = Flash `0x7FE45`,
  Shadow-Delta `0x180000`; RSA-Tabellen unter Delta `0x116600`). Die Kette
  `0x6D850` -> `0xC1378` -> `0xC12F8` -> `0xC1A00` ist eine **RSA-1024-Signatur
  mit e=3** ueber 16-Byte-MD5; fuenf Moduli ab Flash `0xE4900`. Der private
  Schluessel liegt nicht in der Firmware, der Key ist **nicht aus dem Seed
  berechenbar**. Details: [BTLD-Krypto](btld-crypto-und-shadow-2026-12-25.md).
- **Gateway-Bypass (25.12.2026):** `31 03 F0 28` (Status) und `31 01 F0 28 00`
  (Stop, Optionsbyte != 0x01) passieren `0xDDBC0` ohne Session/Level;
  `31 01 F0 28 01` bleibt gegated. Details:
  [Gateway-Bypass](gateway-bypass-2026-12-25.md). Kein Test, 130_008 fehlt.
