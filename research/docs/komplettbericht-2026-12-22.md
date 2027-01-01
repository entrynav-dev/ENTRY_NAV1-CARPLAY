# BMW F31 LCI 316d (2018) - CarPlay mit EntryNav 1: kompletter Projektbericht

Stand: 22.12.2026. Quelle: Projektordner /workspace/carplay-f31-entrynav (431 Dateien, ca. 42 MB), archivierte Dokumente, Referenzen, Firmware-Analysen, Forumssnapshots, Reddit-Archiv. Dies ist ein Recherche- und Vorbereitungsbericht, keine Einbauanleitung. Es wurde nichts am Fahrzeug geaendert, kein Code auf einer Headunit ausgefuehrt, kein Installer getestet.

## 0. Status in einem Satz

Es gibt fuer EntryNav 1 (HU_ENTRYNAV, Karte ROUTE) derzeit keinen funktionierenden Software-Weg zu CarPlay, keinen Installer, keinen belegten Root-/SSH-Zugang, keinen oeffentlichen Firmware-Dump und keine belegte Aenderung am Zielauto. Sofort praktikabel ist nur eine MMI-Box oder ein Headunit-Tausch. Die Forschung ist so weit, dass der CarPlay-Protokollkern als Offline-Mock existiert, die Apple-Authentifizierung im Code verstanden ist und ein konkreter, aber unverifizierter USB-Ethernet-SSH-Lead vorliegt.

## 0a. Nachtrag 22.12.2026 - neue Funde aus dem Reddit-Thread (nur Neues)

Quelle: https://www.reddit.com/r/hardwarehacking/s/M99UnntfYF (gleicher Thread 1ypowoe, Stand 22.12.2026 15:00 MEZ; 13 Kommentare statt 5). Detail: docs/runde-2026-12-22-update.md; NW-Agency-Archiv: references/nw-agency/.

- **NW-Agency-SSH-Produkt:** nw-agency.de verkauft fuer 40 EUR (Tool + 1:1-Anleitung, VIN-basierter Zugangscode) eine SSH-Port-Oeffnung fuer NBT, NBT Evo ID4-ID6, **EntryNav** und EntryEvo. Keine technischen Details auf der Seite (kein Port/User/Passwort, keine Abgrenzung EntryNav 1 vs. 2). Betreiber: NW Digital Agency.
- **OwnedDiesel** (22.12.2026 12:48 UTC): Der Anbieter habe per Nachricht gesagt, SSH auf **EntryNav 1 funktioniere**, sei aber **nur bis zum Neustart offen** ("open until restart only"); das Tool erlaube unbegrenzte Versuche; er vermutet Root-Credentials beim Anbieter. Unbestaetigte Drittaussage, kein Kauf/Test.
- **MastodonParty9065** (22.12.2026 13:04 UTC): Root-Credentials liessen sich vermutlich ueber **PSdZData** ermitteln ("pdsz data ... don't know how exactly"); Beispiele von einem Tester angekuendigt. Er bittet OwnedDiesel um per DM zugesandte Dateien und will "everything" open sourcen.
- **OwnedDiesel** (22.12.2026 13:25 UTC): hat einen Emulator mit CarPlay-UI-Tweaks und eigenem Testvideo laufen. **NIDGE11/Cosmic_Raymond** (21.12.): kurzer QEMU-Austausch ohne Details.
- **Einordnung:** zwei neue, unbestaetigte Spuren (kommerzielles VIN-Tool, PSdZData-Hinweis). Kein Login, kein Passwort, keine IP, kein Port, keine neuen Firmware-/Hardware-Fakten. Geprueft werden muss: Generation (EntryNav 1 vs. 2), Mechanismus/Hardware des Tools, was "Neustart" konkret rueckgaengig macht, Root-Credentials, VIN-Bindung/Rechte. Widerspruch zum DUB-E100/AX88772B-USB-Ethernet-Lead bleibt offen.

## 1. Fahrzeug und Generation

Zielauto laut Besitzerangabe: BMW F31 LCI 316d, Baujahr/Zulassung 2018, Headunit HU_ENTRYNAV (EntryNav 1, erste Generation, Magneti Marelli), Kartenfamilie ROUTE. Diese Angabe ist Besitzerangabe; die exakte Headunit-ID, HWEL, SWFL, I-Step und das Produktionsdatum stehen noch aus.

Warum die Kombination ungewoehnlich ist:
- Der F31N/316d-B47-Teilekatalog fuehrt "Head unit, basic with GPS" (EntryNav, ROUTE) bis etwa Juli 2017 und "Head unit, basic with GPS2" (EntryNav 2, WAY) ab Juli 2017. Erst die GPS2-Seite zeigt S6CPA (Vorbereitung Apple CarPlay).
- BMW NA Service Information B65 09 16 (Februar 2019) nennt EntryNav/ROUTE fuer F30/F31 von 7/2014 bis 7/2017; Entry EVO (HU-B2, Alpine) folgt ab 7/2017; NBT EVO ID5 ab 7/2016, ID6 ab 3/2017.
- BimmerTech beschreibt EntryNav fuer F30/F31 11/2014 bis 02/2017, danach EntryNav Evo. Karte ROUTE = EntryNav, Karte WAY = EntryNav Evo.

Moegliche Erklaerungen fuer ein 2018er Auto mit ROUTE: fruehere Produktion und spaetere Zulassung (z.B. 2017 gebaut, 2018 zugelassen), getauschte Headunit, Verwechslung (z.B. HU_ENTRYNAV2 als HU_ENTRYNAV gelesen) oder abweichende Angabe. Ein 2018 produzierter 316d hat nach Quellenlage eher EntryNav 2/NBT EVO.

Generation eindeutig pruefen (read-only, Minuten):
1. Zuendung an, NAV, Optionen, ganz unten "Navigation system Version" (auch Navigation, Einstellungen, Navigationssystem-Version).
   - ROUTE = EntryNav 1 (HU_ENTRYNAV)
   - WAY = EntryNav 2 / EntryEvo (HU_ENTRYNAV2)
   - EVO = NBT EVO (HU_NBT2)
   - NEXT = NBT (nicht Ziel)
2. Mit Diagnose read-only auslesen: HU-Typschluessel, HWEL, BTLD, SWFL, CAFD, I-Step, FA/SVT, Produktionsdatum. Nichts codieren/schreiben.

Bei WAY oder EVO ist die EntryNav-1-Forschung die falsche Baustelle. Dann sind EntryNav2- bzw. NBT-EVO-Wege relevant (SSH/Feature-Installer/FSC, deutlich besser dokumentiert). Bei ROUTE gilt die EntryNav-1-Bahn.

## 2. Was der SSH-Lead konkret sagt

Quelle: CarTechnology-Thread 80075 "NBT enable SSH Telnet via OBD", Seite 2, vom Nutzer als PDF bereitgestellt. Archiv: references/cartechnology-80075/ (PDF, Textextraktion, README). Seite 1 wurde am 20.12.2026 ueber den Safari des Nutzers gelesen (NBT-Kontext 2023, Job clear_v850, L5-Key, keine EntryNav-1-Prozedur).

Zeitachse Seite 2 (Posts #11 bis #20):
- #11, 16.06.2023, Wibbles: "No one is going to share a L5 key on a public forum, end of." (NBT-Kontext)
- #12, 15.12.2026 11:25, bSLO (Foren-Handle mit kyrillischen Zeichen; hier ASCII transkribiert): "can anyone help me activate SSH Telnet on entrynav1?"
- #13, 15.12.2026 16:14, pRoxxxDD: "It's already open in BOLO, but like in CIC, you need DUB-E100."
- #14, 16.12.2026 04:46, b (bSLO): "Is there a password to enter?"
- #15, 16.12.2026 10:14, claw: "On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock. And if the car is late 2009+, you can connect on OBD port. On entrynav1 i don't know if eth pins are connected, never tried."
- #16, 16.12.2026 10:23, pRoxxxDD: "It's not about eth pins, it's about system setup. In entrynav1 Linux btw."
- #17, 16.12.2026 10:44 (geaendert 10:45), b (bSLO): "Linux in Entrynav1 has support for a specific USB to Ethernet adapter. But only these two: D-Link DUB-E100 / ASIX AX88772B. You connect it to the HU USB port. Then you can connect to SSH. But probably still need the password."
- #18, 10:55, claw: "Same adapters as CIC. Difficult to find. Didn't knew Entrynav1 was Linux. Password is not know?"
- #19, 11:03 (11:10), b (bSLO): "As of now, it is not known" (Passwort)
- #20, 19:44 (19:54), b (bSLO): "DES crypt hash of the password is [REDACTED-ROOT-HASH] But I dont have a good enough GPU to solve this in a short time"

Korrekturen gegenueber frueheren Fehlzuordnungen:
- Der Satz zu Ethernet-Pins am Quadlock (CIC/CIC-MID) stammt von claw (#15), nicht von pRoxxxDD. pRoxxxDD widersprach ausdruecklich: es gehe nicht um Ethernet-Pins, sondern um "system setup"; EntryNav 1 sei Linux.
- Die Zeitangabe fuer #13 ist 15.12.2026 16:14, nicht 16.12.
- Der Satz "EntryNav funktioniert nicht ueber ENET, braucht USB-Ethernet fuer SSH" steht bereits in einem aelteren pRoxxxDD-Post vom 20.10.2025 in Thread 111203 ("OrangeTool for BMW HU"): "EntryNav doesn't work over Enet cable, it wants USB<->Ethernet (DUB-E100, for example) for SSH."

Was belegt ist und was nicht:
- Belegt: Zwei Forenteilnehmer behaupten uebereinstimmend, dass EntryNav 1 Linux ist und SSH ueber einen unterstuetzten USB-Ethernet-Adapter am HU-USB-Port erreichbar sein soll; zwei Adapter werden genannt (D-Link DUB-E100, ASIX AX88772B); ein DES-crypt-Hash eines Passworts wurde gepostet.
- Nicht belegt: kein einziger Erfolgsbericht ueber einen SSH-Login; keine IP-Adresse, kein Subnetz, kein Port, kein Benutzername, kein Kommando, kein Nachweis, dass der SSH-Dienst nach Anstecken des Adapters laeuft; keine Aussage, ob der Adapter an der konkreten 2018er-EntryNav-1-Unit funktioniert.

Was ist BOLO?
- In NBT-EVO-Kontexten ist "Bolo" eine V850-Firmware-/App-Komponente: u.a. Thread 125203 (27.11.2026) "V850 Bolo version: 20051B / V850 App version: 20051B"; Thread 97240 (04.04.2025) pRoxxxDD "BOLO/app".
- In den offiziellen EntryNav-1-Updatepaketen UPD07041/44/52 (alle 127 dekomprimierten Dateien, ca. 68,8 Mio. Bytes) kommen "bolo" und "v850" 0-mal vor (case-insensitive). Ein Zufallstreffer "d70f" in einem Log-String ist kein V850-Hinweis. Die EntryNav-Spec RX2EN2 nennt keinen V850, sondern MPC5668.
- Damit ist "BOLO" fuer EntryNav 1 ungeklaert und die V850-Deutung nach Hardwarebild unwahrscheinlich. Es bleibt offen, ob pRoxxxDD eine andere Komponente meint, einen Firmwarezustand/Tool, einen Tippfehler oder ob eine Verwechslung mit CIC/NBT-EVO vorliegt. "already open in BOLO" ist keine nachvollziehbare Anleitung.

Praktischer Testaufbau (nur Bench, nicht am Alltagsauto schreiben):
- Benoetigte Hardware: D-Link DUB-E100 (Original) oder USB-LAN-Adapter mit ASIX AX88772B (USB-A, 10/100 Mbit). Laut Forum nur diese zwei Chipsaetze; ein moderner Realtek-/AX88179-Gigabit-Adapter ist nicht belegt.
- Laptop-Seite: RJ45-Buchse oder USB-C auf Ethernet (z.B. UGREEN USB-C Gigabit, ca. 10 EUR; B07M8GSLQB) - dieser Adapter ist nur fuer die Laptop-Seite, nicht fuer die Auto-Seite.
- Verbindung: HU-USB-Datenbuchse (F31 meist Mittelarmlehne) -> DUB-E100/AX88772B -> RJ45-Patchkabel -> Laptop.
- ENET/OBD-Kabel ist fuer diesen Weg nicht noetig; es bleibt fuer read-only Diagnose und den Debug-Status-Job relevant.
- Vorgehen: Adapter direkt anstecken (kein Hub), Laptop-Interface beobachten (tcpdump, ip link, dmesg), DHCP-/ARP-Traffic ansehen, dann kontrolliert Ping/ARP/Port-Checks. Keine Passwort-Bruteforce gegen das Fahrzeugnetz.

IP-/Netz-Hypothese (nicht verifiziert):
- In den offiziellen Connectivity-Binaries von UPD07044/07052 steht die Zeichenkette "127.0.0.1;160.48.199.99" (Offset 0xf00621, Kontext CBrowserConfig/lokale Browser-/Proxy-Konfiguration) sowie "/fs/usb0/" (Offset 0xed2a82) und Ifconfig-/DHCP-Strings.
- Aus CIC-Berichten (nicht EntryNav 1): feste IP 160.48.199.99 mit Netzmaske 198.51.100.128 (/25), Laptop z.B. 160.48.199.98/25, Gateway 160.48.199.99; alte graue DUB-E100-Revision B1 funktionierte, neuere schwarze nicht. Benutzername dort root, Passwoerter cic0803 / Hm83stN (beide gegen den EntryNav-Hash getestet, kein Treffer; nicht uebertragen).
- Kandidat fuer EntryNav 1: Auto 160.48.199.99/25, Laptop 160.48.199.98/25, User root, Port 22 (SSH), Fallback 23 (Telnet). Belegstaerke: mittel fuer die IP (Firmware-Konstante plus CIC-Analogie), niedrig fuer Benutzer und Port; am EntryNav 1 nicht bestaetigt.

## 3. Der Passwort-Hash [REDACTED-ROOT-HASH]

- Format: DES-crypt (crypt(3)), 13 Zeichen, Salt "/i". bSLO (Foren-Handle mit kyrillischen Zeichen; hier ASCII transkribiert) nennt ihn "DES crypt hash of the password"; fuer welchen Benutzer und aus welcher Datei/Partition er stammt, sagt er nicht. Es ist kein Klartext und kein Login.
- Eigene Pruefungen am 20.12.2026 (Hashcat 8.1.0, Mode 1500, Apple M1 Pro, ca. 17,3 MH/s): Top-10-Mio.-Listen (Pwdb/Xato), RockYou (14,3 Mio.), Best64-Regeln darauf, Web2-Woerterbuch, domaenenspezifische Varianten (EntryNav, BMW, Magneti, Tegra, Bolo, DUB-E100 mit Ziffern-/Jahresanhaengen), 7-/8-stellige Ziffernmasken, 6 Kleinbuchstaben, 8 Hex-Zeichen: kein Treffer. hashes.com: 0 found. Langsame Masken (6 Kleinbuchstaben+Ziffern, 7 Kleinbuchstaben) wurden abgebrochen. Der Hash ist nicht geknackt.
- Grobe Zeitabschaetzung bei 17,3 MH/s: 8 Ziffern ca. 6 s; 8 Hex ca. 4 min; 8 Kleinbuchstaben ca. 3,4 h; 8 aus Kleinbuchstaben+Ziffern ca. 45 h; 8 gemischte Alnum ca. 146 Tage; 8 druckbare ASCII ueber 10 Jahre. Mit 10- bis 100-fach schnellerer GPU entsprechend kuerzer, aber ohne Zeichensatzkenntnis keine serioese feste Zeit.
- Der Hash ist derzeit kein sinnvoller Engpass vor dem Adaptertest. Erst wenn klar ist, dass SSH ueberhaupt erreichbar ist und Passwort-Authentifizierung nutzt, lohnt weiteres Cracking mit groesseren Listen/GPU.

## 4. Der UART-/Konsolen-Lead (unbestaetigt)

Quelle: Reddit r/CarHacking 1x0q2k1 "Hacking 2016 F56 MINI Head Unit", u/alfiestutoring, 08.10.2026, plus r/MINI 1x094vg vom 07.10.2026, plus minif56.com-Thread 89173 (Wayback-Snapshot 13.09.2026).

Behauptung:
- Fahrzeug: MINI F56 von 2016, "Visual Boost", kein Navi, kein Touchscreen genannt. Der Autor analysierte PSdZData und haelt die Unit fuer Linux/X-Server.
- "Claude" habe zwei Wege zur Shell gefunden: (1) U-Boot init=/bin/sh, ohne Passwort, aber nur wenn der Bootloader unterbrechbar ist (bootdelay=0 vermutet); (2) serieller Login an einem COM-Port mit 57600 Baud, passwortgeschuetzt; Hashcat mit Ziffern/Kleinbuchstaben erfolglos.
- Kommentar am 12.10.2026: "Update: Got shell root password". Kein Pinout, kein Foto, kein Passwort, kein Bootlog, keine Methode, keine unabhaengige Bestaetigung.
- Ein Kommentar von [deleted] vom 11.10.2026 ist im Archiv [removed], Inhalt nicht verfuegbar.
- Ein Kommentator fragte, ob es eine BIS-Headunit sei; der Autor ist selbst unsicher: Geraet heisse "Visual Boost", werde online aber auch "EntryNav" genannt; Ausbau/Foto fehlt.

Zuordnung Visual Boost:
- minif56.com-Thread 89173, Posts #30/#34/#35 vom 30.10.2021 (sb2002): "if you have visual boost without a touchscreen, you have an entrynav headunit ... the original entrynav cannot [CarPlay]" und mit Touch = EntryNav2/EntryEvo. Ein 2016er F56 "Visual Boost ohne Navi" ist damit wahrscheinlich EntryNav 1, aber ohne Touch-Status/Foto/HWEL des Autors nicht gesichert. Ein Autor-Kommentar im r/MINI-Post: "there's no navigation on my one".
- Der Autor verlinkte ein Beispielbild (nicht sein Auto, aber identisches Display): images/reference-mini/visual-boost-display-identical-not-own.png, Quelle i.redd.it/0tp2c41n54uh1.png.

Gegenprobe ueber die FCC-Spec EN2 (Rev 1.00, 22.05.2015):
- Der dort beschriebene optionale UART ist ein RS-232-Debug-/Log-UART des Sekundaer-Mikrocontrollers MPC5668G ueber MAX3221E (3,3 V), nicht der Linux-/Tegra-Konsole. Er liegt im Vorschlag auf dem 40-Pin-Fakra-Radio-Stecker Pin 11 = UART_RX, Pin 14 = UART_TX ("Debug UART interface", Proposal-Stand). Drei UARTs liegen am internen DB-MB-Connector.
- Die Reddit-Behauptung (U-Boot init=/bin/sh, 57600 Baud, Root-Passwort) wird durch diesen oeffentlichen Radio-UART nicht erklaert; sie koennte auf internen DB-UART-Pads, einem anderen Pinout oder einer Fehlangabe/Verwechslung beruhen. Ohne Fotos, Pinout, Log oder unabhaengige Reproduktion bleibt sie unbestritten, aber unbestaetigt.

## 5. Debug-Jobs aus der SGBD-Doku

Quelle: oeffentliche EdiabasX-Doku zu entrynav.prg, https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/ (Datenstand 06.02.2026, Commit 08.02.2026; aus einer entrynav.prg generiert; 105 Jobs, 335 Tabellen; "Entry HeadUnit mit und ohne NAV", Diagnoseadresse 63, Revision 24.000, Package 1.57). HTML archiviert unter references/ediabasx/entrynav-sgbd-doc.html (948.664 Bytes, SHA-256 27df3cefb4088861e37344f2f11af2d9b9f75303d68c2962ab18140559113919). Es ist eine generierte Doku, kein PRG und kein ausfuehrbarer Code.

Dokumentiert:
- _STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION: keine Argumente; liefert STAT_LINUX_DEBUG_FACILITIES_ACTIVATION (unsigned char, "Hex value of status") und Text; Beschreibung: Aktivierungs-/Deaktivierungsstatus der Debug-Fazilitaeten.
- _STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION: Argument ARG_LINUX_DEBUG_FACILITIES_ACTIVATION (unsigned char); 0x00 = AUS, 0x01 = EIN, 0xFF undefiniert; Beschreibung: aktiviert/deaktiviert die Debug-Fazilitaeten.
- NICHT dokumentiert: SID/RID, SecurityAccess, benoetigte Session. Es gibt keine belegte konkrete UDS-Bytefolge.

Einordnung:
- 31 = RoutineControl; Subfunktion 01 Start, 02 Stop, 03 RequestResults; danach folgen 2 Byte RID. Ein Request "31 03 28" ist nur 3 Bytes und formal ungueltig; die Antwort 7F 31 13 (incorrectMessageLengthOrInvalidFormat) ist genau der erwartete Formatfehler und sagt nichts ueber Debug-Status, Existenz oder Sperre.
- Strukturell denkbar, aber unbelegt: 31 03 28 00 (RID 0x2800), 31 03 03 28 (RID 0x0328), ggf. Steuerung mit Option 00/01; auch ein Weg ueber Read/Write-DID (22/2E) ist nicht ausgeschlossen.
- EntryNav2/NBT-EVO-Routinen (A0B0/A0FC/A0FD, 27 15/16 RSA) sind nicht uebertragbar; im NBT-EVO-SGBD bedeutet 0xA0B0 sogar "Telnet aus". EntryNav 2 (TI DRA72x) und EntryNav 1 (NVIDIA ESoC3) sind verschiedene Plattformen.
- Naechster risikoarmer Schritt: passende entrynav.prg-Version zur Bench-Unit identifizieren, in Tool32/EDIABAS nur den argumentlosen Status-Job ausfuehren und Request/Response protokollieren. Keine geratenen Frames, keine SecurityAccess-/Session-Experimente.

## 6. Apple-Authentifizierung aus den ELFs

Quelle: docs/apple-auth-aus-elf.md. Rein statische Analyse der Original-ELFs aus UPD07041/44 (xcrun llvm-objdump 17, nm, Python-Literalpool-Parser); nichts ausgefuehrt. Adressen sind ELF-VMAs (= Dateioffsets im ersten LOAD-Segment).

Befund in libBMWiAP (UPD07041 und UPD07044 in den relevanten Funktionen byte-identisch):
- CAuthDevice::CAuthDevice(std::string) @ 0x42b20: oeffnet den uebergebenen Pfad mit O_RDWR (open @ 0x25a04), setzt I2C_SLAVE (0x703) per ioctl mit r2 = 16 (0x10) @ 0x42b90, Log "Opened I2C DRM device" bzw. "An error occured setting the I2C device". Die Slave-Adresse 0x10 ist hartcodiert.
- CAuthDevice::i2cRead @ 0x42ca4: baut zwei struct i2c_msg (addr=0x10, flags=0x4000 len 1; addr=0x10, flags=1 I2C_M_RD), ioctl(fd, I2C_RDWR=0x707, ...), Fehlerlog "CAuthDevice::i2cRead - ioctl error"; Rueckgabe 6.
- CAuthDevice::i2cWrite @ 0x42e70: prueft len <= 128, ein i2c_msg addr=0x10, flags 0, len=len+1, Puffer [reg, data...], ioctl I2C_RDWR.
- Weitere Register-API: OnReadRegister @ 0x42db4, OnWriteRegister @ 0x43010, OnGetDeviceinfo @ 0x42a08, OnReadTargetversion @ 0x42a28, OnReset @ 0x42a30; Wrapper target_auth_device_* @ 0x4da70-0x4db50. Keine HID-Report-IDs im Auth-Pfad.
- Pfadherkunft: ceconn liest DRM_DEVICE aus custom.conf/platform.conf (C_Configuration::GetDrmDevice, Key @ 0x118f58) und gibt ihn als Parameter 1 an das Apple-Plugin; libApple_plugin::Init (0x17708) prueft per open(path, O_RDONLY) und letztem Zeichen '0' (Check l_drm_path FAIL sonst) und uebergibt an libBMWiAP::InitDevice (0x3cf9c) -> CiAP::InitDevice -> StartAuth -> CAuthDevice. Der Pfad /dev/i2c-0 steht nicht als String in den Plugins, sondern kommt aus der Config.
- HID-Pfad: CDevice::Create @ 0x44584 formatiert /dev/hidraw%d mit strtol(parameter0) und oeffnet O_RDWR; CHIDReports parst den Deskriptor. Auth und iPod-Datenverkehr sind getrennte Transporte.
- Interpretationshinweis: I2C_SLAVE erwartet die 7-Bit-Adresse 0x10; auf dem Bus erscheint sie als 0x20 (Write) / 0x21 (Read). Das ist plausibel die uebliche MFi-Auth-Adresse, aber am realen Geraet ungemessen. Kein String 0x11, 0x48 oder /dev/i2c-1 in den Apple-Plugins.

FCC-Spec-Stuetze:
- Table 5 (S. 16) fuehrt den "Apple Authentication-Chip" als Basis-Feature (HU_HWAPPLEAUTH, x x). Das belegt Software-/Designpfad und Basisspezifikation, nicht die Bestueckung/Busadresse des konkreten Boards.
- Config-Werte (07041/07044 identisch): APPLE=YES, APPLE_PATH=/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so, DRM_DEVICE=/dev/i2c-0, AUDIO_OUT=/dev/snd/pcmC0D1p, COMMAND_CHANNEL=hidraw, DTC_APPLE_DRM_CODE=0xB7F8DA.

Upstream-Passung:
- deathwalker80/entry-carplay, src/cp_acp.c, nutzt ebenfalls I2C_SLAVE/I2C_RDWR mit Default /dev/i2c-0 und 7-Bit 0x10; unterstuetzte Chipversionen 0x03 (ACP 2.0B, RSA-1024/SHA-1, typ. Zertifikat 908 B), 0x05 (2.0C), 0x07 (3.0); --i2c-probe liest nur. Die Apple-Authentifizierung waere damit voraussichtlich kein neuer HAL-Block, aber nur statisch belegt und nicht auf EntryNav-1-Hardware getestet.
- Offen: ob /dev/i2c-0 auf der Unit existiert und 0x10 antwortet (z.B. Read Register 0x00/0x01, nur read-only), Rechte, Busverhalten, Registerfolge/Timing, Chipversion, Koexistenz mit dem iAP1-Dienst, Herkunft der HID-Nummer (parameter0).

## 7. Offizielle BMW-Updatepakete und ELF-/ABI-Befund

Die Pakete wurden am 20.12.2026 direkt von static.bmw.com geladen, gehasht und statisch ausgewertet; nichts installiert, nichts ausgefuehrt, nichts geflasht. Archiv: references/bmw-official-updates/upd07041-analysis/ (Originale, Manifeste, Configs, Analyze-Skript, CSV, Logs).

| Paket | Bytes | SHA-256 |
|---|---:|---|
| UPD07041.bin | 2.775.040 | 6669a51c8b75cb50d42256cf23735f11f8bafbd115a991d7116cf19b95a2a693 |
| UPD07044.bin | 11.100.160 | 15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a |
| UPD07052.bin | 9.164.800 | a1469047115a455a18d19bbfc04a7ac538f24f24f173efb83afb770b157c915f |

Aufbau und Ziel:
- Alle drei sind GNU-tar-Container mit XML-Manifest (SWIP) und mehreren SWUP-Dateien; jede SWUP traegt <ECU address="99" name="EntryNav"/>, targetECU=99. Es sind SWIP/SWUP-Anwendungsupdates auf der Headunit-ECU EntryNav, nicht nur Zubehoer-Firmware.
- Inhalte: Multimedia/Media (u.a. vmostAuxInUSB, vmostMMP, Tracker 0.9.19, TagLib 1.14), Connectivity (u.a. libphoneservice.so, libdsiservice.so, libdmlservice.so in 07041; in 07044/52 ein 18.421.220-Byte-Connectivity-Binary, ConnStarter, XMLs), CEConn (ceconn, libApple_plugin, libBMWiAP, libAndroid_plugin, libMtp_plugin, libMassStorage_plugin, libDummy_plugin), HMI-Lizenz (hmi/data/ro/license.txt), Boot-Konfiguration (earlystarter, systemd-Units, post_inst.scr), FIS-Integritaets-XMLs.
- Kein Kernel, kein Bootloader, keine libc, kein Rootfs, keine Partitionstabelle, kein vollstaendiges Geraeteimage. Kein "CarPlay"/"carplay"/"AirPlay"/"FairPlay"/"H264"/"libavcodec" in den dekomprimierten Payloads. Die Apple-Bibliotheken sind iAP1/iPod (SimpleRemote, DigitalAudio, DisplayRemote, Storage, Metadaten, Artwork, TUI-Funktionen), kein CarPlay-faehiger Stack.
- UPD07052 enthaelt nur Connectivity und HMI-Lizenz, kein Apple-Plugin/libBMWiAP.
- Paket-Signaturen: SWIP rsa-sha256, FIS rsa-sha1 (Integritaet der Pakete; kein Beleg fuer Secure-Boot-Umgehung oder Root).
- BMW-Readmes nennen sie "Software Update for External Devices - Multimedia and Telephone"; Zielversionen z.B. UPD07041 MV 110.005.011 & TV 110.005.030 & HV 130.017.032 (Readme (c)2018), UPD07044 TV 130.025.041 & MV 130.008.020 & HV 130.025.041 (c)2019, UPD07052 TV 130.027.051 & HV 130.027.051 (c)2019. Installation laut BMW: .bin ins USB-Hauptverzeichnis, USB in die Mittelarmlehne, My Vehicle -> iDrive settings -> Software update; Restore-Option dokumentiert.

ELF-/ABI-Befund (alle 66 ELF-Objekte der drei Pakete, upd-elf-analysis.csv):
- 66x ELF32 Little-Endian, EM_ARM, EABI5, e_flags=0x05000002; 47 ET_DYN, 19 ET_EXEC.
- Alle 66: .ARM.attributes Tag_CPU_name Cortex-A9 (DYN) bzw. 7-A (EXEC); CPU-Architektur ARMv7-A; FP-Architektur VFPv3-D16; Tag_ABI_VFP_args=1 (Hard-Float, AAPCS-VFP); Tag_ABI_HardFP_use=3; Tag 12 (Advanced SIMD/NEON) fehlt in allen 66 (keine NEON-Anforderung belegt; nicht bewiesen, dass die CPU kein NEON kann).
- Alle 19 Executables: PT_INTERP = /lib/ld-linux.so.3.
- Compiler-Comment: crosstool-NG 1.16.0, GCC 4.5.3 20110406 (prerelease).
- GLIBC-Symbolversionen: UPD07041 alle ELF nur GLIBC_2.4; UPD07044/52 je ein Connectivity-Binary zusaetzlich GLIBC_2.7; keine hoehere als 2.7 referenziert. GLIBCXX bis 3.4.14. Das ist Symbolbedarf, keine Aussage ueber die installierte libc.
- Typische NEEDED: libc.so.6, libm.so.6, libstdc++.so.6, libgcc_s.so.1, libpthread.so.0, librt.so.1, libz.so.1, libusb-0.1.so.4, Boost 1.43, libvmost*, libglib-2.0.so.0, libdlt.so.2, libdbus-1.so.3, libicu*.so.46, libsystemd-daemon.so.0, libtag.so.1.
- libApple_plugin NEEDED: libBMWiAP.so.0, libusb-0.1.so.4, libboost_system.so.1.43.0, libstdc++.so.6, libm.so.6, libc.so.6, libgcc_s.so.1.
- Wichtig: Diese ABI-Fakten stammen aus den Update-ELFs, nicht aus einem Dump der eingebauten Unit; Kernel, installierte libc und tatsaechliche Binary-Pfade sind unbekannt.

## 8. Hardware und FCC-Spezifikation RX2EN2

Quelle: FCC-ID RX2EN2 (Marelli Europe S.p.A., Produktcode EN2, eingereicht 2015-07-16, Equipment Class "Bluetooth Module"). Die 145-seitige Technical_Specifications_EN2 ist als Textauszug ueber r.jina.ai geladen (196.695 Bytes, 3678 Zeilen, SHA-256 53ce27cdd836842fb4bf208a222a07fbec061902eee15dc3a7741e7670ee1d7b), abgelegt unter references/fcc/. Es ist Rev 1.00 vom 22.05.2015, Ref. BMW_LH_HU_Entry_Nav, ein RFQ-/Proposal-Stand ("proposal", "final pin assignment will be fixed upon agreement with customer"); Figuren/Bilder fehlen im Textauszug. Die Spezifikation ist keine Messung der konkreten Unit.

Wesentliche Inhalte:
- SoC/Optionen: nVIDIA ESoC3 (S. 54-55), alternativ in der Feature-Tabelle "Tunnel Creek + ConneXt". Welche Variante verbaut ist, entscheidet die Unit; Foren/OUI/Updatepakete (tegra-ehci.0/2) sprechen fuer NVIDIA.
- Speicher: 1 GB DDRII SDRAM (8 Chips Micron MT47H64M16); auf dem Daughter Board/Logic Core 512 MB SLC Raw NAND (Fast-Boot fuer Hauptapplikationen); fuer NAV zusaetzlich auf der Main-Board-Seite 16 GB Managed NAND, Micron MTFC16GEK (S. 15-17, 54-56, 63-64). Beide koennen existieren. Der 32-GB-eMMC-Reparaturthread (CarTech 106111, 2025) ist damit nicht dasselbe; 32 GB bleibt als spaetere Revision/Variante oder abweichende Angabe offen.
- Apple-Chip: in Table 5 (S. 16) als "iPOD DRM Chip / HU_HWAPPLEAUTH: Apple Authentication-Chip" mit x x (Basis) gefuehrt.
- UART: Option "UART for Log & Trace"; Abschnitt 4.6.4 (S. 62-63): verbunden mit dem Sekundaer-MCU MPC5668G ueber RS-232-Transceiver MAX3221E (3,3 V), nicht mit dem NVIDIA-SoC/Linux. 40-Pin-Fakra-Radio-Konnektor (Molex, Proposal): Pin 11 = UART_RX (Input), Pin 14 = UART_TX (Output), "Debug UART interface". DB-MB fuehrt 3 UARTs intern.
- USB: 3x USB-2.0-Host-Controller; USB1 Kundenport (Base), USB2 optional (HU_HW2USB), USB3 nur fuer NAD/Combox (optional); 5 V/750 mA, Ueberstrom-/Kurzschlussschutz. Ethernet 100 Mbit Base.
- Audio/Video: LVDS-Ausgang zum Central Display (Single-SPI auf LVDS-Sideband, S. 17); Audio-DSP NXP SAF7741HV (Dirana II); Endstufe TDA7569; Xilinx Spartan-3E XA3S100E fuer Audio-Routing; Mikrofoneingaenge; optional MOST.
- Architektur: vier PCB-Gruppen (Logic Core/Daughterboard, Main Board, Power Board, Multimedia Board), DB-MB ueber 230-Pin-MXM-Connector.

FCC-Fotos (aus Wayback, references/fcc/photos/):
- Internal Photos, Doc-ID 2678197: 6-seitiges PDF (3.983.906 Bytes) + 6 JPEGs (1600x1200). Sichtbar: grosse Hauptplatine mit NXP SAF7741HV/125, 2x NXP TEF7000HN, Pulse HX1188NL Ethernet-Trafo, neun farbcodierte FAKRA-artige Hochfrequenzstecker, breiter schwarzer Mehrfachstecker, oranges Flexkabel, zwei genoppte Metallabdeckungen ueber der rechten Platinenhaelfte. Kleine Laufwerks-/Mechanikbaugruppe: ST STA1050V7, ISSI IS42S16100F-7TLI (16-Mbit-SDRAM, nicht Hauptspeicher), Amtek AMS810FM; Loetflaechen TT+/TT- ohne UART-Bezeichnung. Die Logic Core (Tegra, RAM, NAND/eMMC, Apple-Chip) ist unter Metallabdeckungen verborgen; kein Tegra/ESoC3, kein Apple-Chip, kein UART-/JTAG-Header mit lesbarer Beschriftung sichtbar. Schematics/Block diagram/BOM sind bei der FCC "Metadata only".
- External Photos, Doc-ID 2678196: US-EntryNav-Muster von 2014, Gehaeuselabel "MAGNETI MARELLI", "ENTRY NAV USA 5.1.1", "Headunit MAGNET_1408", Datum 18/11/2014; geschlossenes Stahlgehaeuse mit Luefter; kein USB-A-Port an der Rueckseite erkennbar (Kunden-USB ueber Fahrzeugkabel/Quadlock). Keine Aussage zu Tegra/Apple-Chip/Debug der EU-2018-Unit.

Chinesischer Teardown-Artikel (EET China 14.06.2020, Spiegel Eefocus/ESSGOO; Text unter references/eet/):
- "ID5 Entry Nav" ca. 2015: CPU NVIDIA ESOC3, 1 GB DDRII SDRAM, 512 MB SLC NAND Flash.
- Ab "Entry Nav EVO" (nicht EntryNav 1): Xilinx FPGA, Intel Atom CPU, NVIDIA GPU. Das ist Abgrenzung, nicht das gesuchte Geraet.
- Die 7 Artikelbilder (u.a. Blockdiagramm, Mainboard vorn/hinten) konnten nicht als Dateien gesichert werden; URLs: https://static.mianbaoban-assets.eet-china.com/2020/6/BrEjAb.png , .../EBVzmq.png , .../jMZJbm.png , .../EBFvUva.png , .../MBNj6j.jpeg , .../Z32eYf.png , .../aYvye2.png

Berichtete Geraete-IDs (nicht als universelle Liste lesen, keine ist die FIN des Zielautos):
- F31 330d, 10/2015, EU, Navi ECE (Issue #68, XanderSDK33 12.12.2026): BMW P/N 9399436; Typ NAV ECE 01DF; Produktlinie EN1; Magneti Marelli 10/2015 Slowakei; MM-P/N 503551172133; HWEL 000019FA 004.002.001; BTLD 00001ABA 110.003.005; CAFD 00000DED 003.015.007; SWFL-Familie 00002250; IBAD 0000246A; FLSL 0000246E; NAVD 00001DDF; I-Step/SW F020-15-07-501; NIC NVIDIA-OUI 00:04:4b.
- F30, 05/2015, Business-Navigation (Issue #68 OP): Karte Road Map Europe ROUTE 2015-1, Software RL_EntryNav_Nav_F14421A.
- F11 2016, Basis ohne Navigation (Issue #90): HWEL 000019F7 004.002.001; BTLD 00001ABA 130.026.001; SWFL 00002466 130.026.001; CAFD 00000DED 003.015.041; Softwarename TEGRA_R19064A; MV/TV 130.026.001.
- F30 2014, nachgeruestetes EN2/MED, Basic Media ohne Navi (Issue #15): BMW P/N 65126821151; Marelli P/N 503551691805; HW 004.003.003; FCC RX2EN2; MV/TV 130.006.007.
- F30 2015, original 8.8 Zoll nachgeruestet/codiert (Issue #1): HWEL 000019FA 004.002.001; BTLD 00001ABA 130.020.001; SWFL 0000245C 130.020.001; CAFD 00000DED 003.015.039; Software RL_EntryNav_Nav_I16293A; Karte EUROPE WEST ROUTE 2025.

## 9. Softwareprojekte und Portierung

Alle Repos sind unveraenderte Snapshots unter references/; nichts wurde auf einer Headunit installiert oder am Geraet getestet.

| Projekt | Ziel | Was es ist | Fuer EntryNav 1? |
|---|---|---|---|
| SimonRenggli1/entrynav1-carplay, Commit 65d494a736a34c15d68a7163cd90b93fb477a883 (18.12.2026), GPL-3.0-only | EntryNav 1 | Forschung + Offline-Prototyp; CarPlay-Kern als 32-Bit-ARM-Linux mit 40 HAL-Funktionen nur als Mock; "Nothing here runs on a head unit, and nothing here should be installed on one." | Nur Code-/Recherchebasis; kein Root, kein Installer, kein Betrieb. |
| Tsherkin/bmw-entrynav-android-auto, Commit 64bf0cf25234ee77a965b7f7810b86a3f4ac2832 (09.12.2026) | EntryNav 1 | unabhaengige Android-Auto-Forschung, Offline-Prototypen, Firmware-/Architekturanalyse; "not a working retrofit. No installer, verified phone interoperability, SSH-enabling method or vehicle deployment" | Referenz fuer Plattform/HAL; kein CarPlay, nichts installierbar. |
| deathwalker80/entry-carplay, Commit 637722835c5cda204836dbd355da1f1bbc888946 (20.12.2026), Kern GPL-3.0-only, hmiapp/ PolyForm Noncommercial 1.0.0 | EntryNav2/EntryEvo | Wired CarPlay ueber USB und Apple-Chip; 18.138 Zeilen src; auf EntryNav2 erprobt | Nein; Protokollkern als Vorlage nutzbar, Hardwarelayer nicht. |
| oguzkarcan/EntryNav2-CarPlay, Commit c6c75ae3fad2505fec74f674e8d9ea390193227c | EntryNav2 | CarPlay USB/wireless, setzt Root-SSH voraus; Maintainer lehnt EntryNav1 in Issue #15 ausdruecklich ab ("different hardware, OS, HMI internals, port not feasible and out of scope") | Nein. |
| deathwalker80/entry-plus, Commit 2610cc688ea38e4f99079a4d54b7f41b352f09ca | EntryNav2 | Windows-ENET-Wizard/Installer; "First-generation EntryNav units are refused too" | Nein. |
| bw0711/nbt-evo-wired-carplay, Commit 308694767d6785623a451f6bc34e4097ce4941f0 | NBT EVO ID6 | wired USB CarPlay ueber eingebauten Empfaenger, getestet auf NBTevo_N18032I | Nein. |
| dommett/bmw-cic-carplay, wdijahah/bmw-cic-mmi, CIC-Projekt (separates E61-Projekt) | CIC HIGH (QNX) | HmiMain/REMOTE_HMI, MFi-Identitaet, USB-Script | Nein; EntryNav 1 ist kein CIC. |
| JayJay3071/nbt-android-auto | NBT/NBT EVO/EntryNav2 | Issues #68/#90 sind offene EntryNav-1-Forschungsfragen, kein Support | Nein; nur Diskussion. |

Portierbarkeit von entry-carplay:
- Ueberwiegend Protokollkern (AirPlay, iAP2, A2I, NCM, ACP, Crypto, BPlists): potenziell nutzbar.
- Nicht uebertragbar: cp_display_evo.c (libxsvideo/IVA-HD/omapdrm/Wayland/LayerManager), cp_alsa_evo.c (Dirana-DSP), cp_source_evo.c (vMOST/CARPLAY-Audioquellen), cp_knob_evo.c (vMOST FBlock 0xE5), cp_touch_evo.c (Touchscreen via UDP 30567), hmiapp/ (EntryEvo-HMI-Plugin, PolyForm Noncommercial, nicht in GPL-Kern mischen).
- cp_usb_linux.c ist generischer Linux-usbfs-Transport, aber fuer EntryNav 1 ungetestet; cp_screen.c endet in EntryEvo-/NBT-Ausgabepfaden; cp_audio.c/cp_mic.c mischen NBT-A2I-, FIFO- und ALSA-Backends.
- Simons 40 HAL-Funktionen: 7 Display, 13 Audio, 10 Routing/Source, 10 Knob/Touch; nur Host-Mock. Sie verdrahten cp_acp.c, cp_usb_linux.c, cp_panel.c und machen die offenen Fragen praezise: ABI/Loader, USB-Host/usbfs/udev, Apple-Chip-Bus/Adresse, Display-/Video- und Audio-/Fokuspfade, iDrive-/Lenkrad-/Touch-Input, Schreibbarkeit/Persistenz/Recovery.

Build-Befund (docs/runde-7-build-befund.md):
- Der Mock-Makefile nutzt TARGET ?= arm-linux-gnueabihf.2.15, MCPU ?= cortex_a9-neon, Linkbefehl ohne --dynamic-linker.
- TESTING.md nennt den letzten ARM-Build als ELF32 ARM EABI5 mit Interpreter /lib/ld-linux-armhf.so.3; er wurde nie auf der Zielhardware ausgefuehrt.
- Die 66 offiziellen EntryNav-1-ELFs tragen alle /lib/ld-linux.so.3 und kein NEON-Tag. Risiko: /lib/ld-linux-armhf.so.3 fehlt auf der Unit -> Start scheitert mit "No such file or directory"; NEON-Flag erzeugt unnoetige Anforderung; Ziel-glibc 2.15 ist unnoetig hoch gegenueber maximal 2.7 benoetigten Symbolen.
- Empfehlung: -Wl,--dynamic-linker=/lib/ld-linux.so.3 setzen, ohne NEON bauen (genaue Zig-Syntax im Build pruefen), konservatives glibc-Ziel 2.7 testen, readelf -l/-A/-V pruefen.
- Submodul upstream/entry-carplay fehlt im GitHub-ZIP; vollstaendiger Upstream liegt unter references/upstream-entry-carplay (Commit 6377228...). Upstream-deps (lwIP, Monocypher, Mbed TLS) fehlen im Snapshot und muessen geladen werden. Kein Buildversuch (Zig nicht installiert), keine Ausfuehrung.

Was fuer einen Installer noetig waere:
- Zuverlaessiger Root-/SSH-Zugang ohne Loeten (ungeloest; SSH-Lead der einzige konkrete Kandidat).
- Vollstaendiger Dump + SHA-256 + getesteter Restore (nicht vorhanden).
- Kernel/libc/ABI/Toolchain aus Dump (offen; nur Update-ELF-Statik).
- Apple-Auth read-only verifizieren (Chip/Bus/Timing; Adresse 0x10 aus ELF, nicht am Geraet).
- Display/H.264-Layer, Audio/Mikrofon/Fokus, iDrive-/Lenkrad-Input, i2c-Pfad: unbekannt.
- HAL-Code (40 Funktionen; 0 echte EntryNav-1-Implementierungen).
- Installer/Uninstaller mit Backup, Trockenlauf, Readback, Rollback; Nutzerdokumentation mit Abbruchkriterien (nicht vorhanden).
- Vorbilder: Entry Plus (setzt Root-SSH voraus, EntryNav1 abgelehnt), zukica (scp + install.sh/uninstall.sh fuer EntryNav2), Jiraiya43 (signierte USB-Updates), CIC (FAT32-Stick, QNX/HmiMain/REMOTE_HMI). Fuer EntryNav 1 fehlt der erste ausfuehrbare Code-/Installationspfad.

## 10. Nachruestloesungen und Abgrenzung

Was bei EntryNav 1 nicht geht:
- Werkseitige CarPlay-Aktivierung per Codierung/FSC: EntryNav 1 hat keinen CarPlay-Empfaenger. BimmerRoute: "CarPlay only exists on NBT EVO and newer. NBT (NEXT) and EntryNav (ROUTE) can never run it." FSC 143, CarPlay-Code, Feature-Installer, WLAN-Port-Nachruestung betreffen EntryNav2/EntryEvo oder NBT EVO.
- EntryNav2-/NBT-EVO-Softwareprojekte: nicht uebertragbar.
- NOR-DebugMode-Tipp aus Thread 123954 (Bytes BD 4A C3 A6, Adressen 0x03EC0100/0x03FC0100): laut Thread-Korrektur fuer Enavevo/EntryEvo, nicht EntryNav 1. Nicht anwenden.
- OrangeTool: unterstuetzt fuer EntryNav laut Forenliste nur "f5c short code generation"; CarPlay auf EntryNav 1 ist damit nicht belegt und ohne Empfaenger auch nicht zu erwarten.

MMI-Box (sofort praktikabel):
- Wird in den Audio-/Display-Pfad eingeschleift, bringt eigenen CarPlay-/Android-Auto-Empfaenger, nutzt Originaldisplay und iDrive-Controller, Umschaltung typischerweise langer MENU-Druck; kein Root, keine Softwareaenderung an der Headunit.
- Belege/Berichte: Drive2 F30 2013 mit EntryNav, chinesische Box, wireless CarPlay/Android Auto, Front-/Rueckkamera, USB, HDMI, Umschaltung langer MENU-Druck; BimmerTech-Blog beschreibt ENTRYNAV als Zielgruppe fuer MMI-Prime (Anbietertext). Preise grob 250-750 EUR je nach Anbieter/Ausstattung (keine Offerte von hier).
- Vor dem Kauf klaeren: ausdrueckliche EntryNav-1-/HU_ENTRYNAV-/ROUTE-Unterstuetzung (nicht EntryNav2/WAY/EVO), Displaygroesse/Aufloesung nach FIN, Audioanlage (HiFi/Harman/aktiv/passiv, MOST, AUX/USB), Mikrofon/Lenkradtasten/Rueckfahrkamera/PDC/Telefonprioritaet, Umtausch/Rueckgabe.
- Grenzen: zusaetzliches Geraet, kein serienmaessiges iDrive; Klang/Mikrofon/Kamera je nach Ausstattung schlechter; manche Boxen brauchen AUX.

Headunit-Tausch (teurere Alternative):
- Wechsel auf NBT EVO ID5/ID6 (WLAN-Antenne/Port, FSC/Codierung je nach Aktivierung) oder EntryNav2/EntryEvo (HU_ENTRYNAV2, Karte WAY, WLAN-Port/Feature-Installer/SSH). Danach sind die bekannten EntryNav2-/NBT-EVO-Wege nutzbar.
- Aufwand: gebrauchte Headunit, Display (oft 8.8/10.25), ggf. Controller/Touch, Adapterkabel, MOST-/Audio-Konfiguration, Codierung/FA, Navigationskarten-FSC, ggf. Komponentenschutz; leicht vierstellig, kein reines Plug and Play.

Entscheidungsmatrix:
| Wunsch | MMI-Box EntryNav 1 | Headunit-Tausch NBT EVO/EntryNav2 | Software-Hack EntryNav 1 |
|---|---|---|---|
| Sofort nutzbar | Ja, wenn Kompatibilitaet bestaetigt | Nein, Bastel-/Codierprojekt | Nein |
| Originaldisplay bleibt | Ja | Nein (meist anderes Display) | Ja |
| OEM-CarPlay-Optik | Nein, eigene Oberflaeche | Ja | Ja (falls je fertig) |
| Hardwareeingriff/-codierung | Einbau in Audio/Display-Pfad | Ja | Nein |
| Root/SSH noetig | Nein | Ja | Ja (ungeloest) |
| Kosten | mittel | hoch | unklar (Forschung) |
| Verfuegbarkeit heute | hoch | mittel | null |

## 11. Pruefplan und Gates

Gate 0 - Geraet und Variante read-only bestimmen:
- Kartenversion im iDrive ablesen: ROUTE = EntryNav 1, WAY = EntryNav2, EVO = NBT EVO, NEXT = NBT. Foto der Versionsseite.
- Mit read-only Diagnose (ENET/E-Sys/BMW-Tool): VIN (nicht oeffentlich posten), I-Step, HWEL, BTLD, SWFL, CAFD, FA/SVT, GPS-/WLAN-Optionen, Media-/Telefon-Schicht; Produktionsdatum; Typenschild/Fotos; Displaygroesse; Audioanlage; USB-/AUX-/Bluetooth-Anschluesse.
- Ergebnis gegen die Berichtstabelle legen; 000019FA nicht als automatisch eigenes Geraet annehmen.
- Abbruch/Weiter: WAY/EVO -> falsche Baustelle, EntryNav2-/NBT-EVO-Wege pruefen. ROUTE -> EntryNav 1 bestaetigt.

Gate 1 - SSH-/UART-Leads verifizieren:
- CarTech 80075 Seite 1/2 und 111203 lesen; Kontakt zu bSLO (Foren-Handle mit kyrillischen Zeichen; hier ASCII transkribiert) und pRoxxxDD: Was ist BOLO? Tool/Firmwaremodus/Abkuerzung? Wird SSH durch ein Tool einmalig geoeffnet oder ist es ab Werk offen? Welche HWEL/SWFL? Welcher USB-Port? IP/Subnetz/User/Port? Welche DUB-E100-Revision? Persistent ueber Neustart? Quelle des Hashes, fuer welchen Benutzer, Klartext bekannt? Wie getestet, gibt es einen Erfolgsbericht?
- u/alfiestutoring fragen: Touchscreen vorhanden? Welche Unit (HU_ENTRYNAV?) HWEL/SWFL/Foto? Welche UART-Pads, TTL oder RS-232, Stock-Header oder interne Pads? Baudrate/Login? Bootlog? Ist der Root-Zugang reproduzierbar? (Kontaktvorlagen in docs/kontaktvorlagen.md, nicht versendet.)
- u/its-tonyy und u/mrblahhh fragen: welche Erkenntnisse sind teilbar, je ein Shell-Login und ueber welche Schnittstelle, HWEL/SWFL, was blockiert der BMW-Secret-Key beim Flashen; u/its-tonyy hat laut eigener Aussage fast das System reversed, aber keinen ENET-Zugang und etwa 3 Monate Stillstand.
- Bench-Test: separate EntryNav-1-Unit mit passender HWEL/SWFL, DUB-E100 oder AX88772B, RJ45, Laptop. Adapter an HU-USB, Ethernet-Link beobachten, ARP/DHCP/TCP-Ports 22/23 pruefen. Keine fremden Tools ohne Quelle, keine Passwortserien am Auto.
- Falls Verbindung: read-only uname, /etc/version, Mounts, Partitionen/Flash-Typ, Prozesse erfassen; Logs/Screenshots. Erfolgskriterium: reproduzierbarer Login/Shell mit belegter Quelle. Abbruch: kein Interface/Port, keine verifizierte Quelle, Tool nicht nachvollziehbar -> nicht am Auto testen.

Gate 2 - Falls Zugang besteht:
- Vollstaendiger Dump von Flash/eMMC/NAND, mindestens 2 Kopien, SHA-256, Groesse/Partitionen; Recovery-/Unbrick-Weg zeigen.
- Systeminventar: Kernel, libc/ABI, BusyBox/Toolchain, Startmechanismen/Persistenz, Bibliotheken (libBMWiAP, libApple_plugin, OpenMAX, GStreamer, ALSA/JACK, X11/EGL, GenIVI-LM, USB-Accessory), Apple-Chip/I2C.
- Hardwareinventar: CPU/Tegra-Generation (Bootlog, cpuinfo, Register, ggf. USB-PID), RAM, Speicher, LCD-Timing/Aufloesung, Audio-Codec/Routing, iDrive/Touch, Mikrofon, Kamera/PDC, UART/Pads/Recovery-Strap.
- HAL implementieren: 40 Funktionen einzeln; mit Tsherkins Schnittstellensuche und entry-carplay (GPL) abgleichen.
- Sicherheits-/Fokusregeln: Warnungen, Rueckfahrkamera/PDC, Anrufe, Mikrofonfreigabe, Rueckkehr zum Original-HMI, Absturzverhalten.
- Bench-Tests: Kaltstart, Reboot, Stecker rein/raus, Telefonate, Siri, Mikrofon, Ton, GPS bei Navigation, Rueckfahrkamera; Logs; Installer/Uninstaller testen. Erst dann kontrollierter Fahrzeugtest mit Batteriestuetzung, Backup, Abbruchkriterien, nie waehrend der Fahrt.

Gate 3 - Alternative, falls Gate 1/2 scheitern:
- MMI-Box fuer EntryNav 1 mit schriftlicher Kompatibilitaetsbestaetigung (VIN, Displayfoto, ROUTE).
- Headunit-Tausch auf NBT EVO ID5/ID6 oder EntryNav2/EntryEvo mit Aktivierung.
- Weiter beobachten: SimonRenggli1/entrynav1-carplay, Tsherkin/bmw-entrynav-android-auto, JayJay3071/nbt-android-auto Issues #68/#90, CarTech 80075.

Risiko-/Sicherheitshinweise (Fachinhalt, keine Aufforderung):
- Secure-Boot-/RCM-Eingriffe (CVE-2018-6242, Tegra-RCM), fremde Payloads oder Loeten an einer taeglich genutzten Headunit koennen Brick, Funktionsverlust von Audio/Kamera/Klima/Telefon, Fehlerspeicher und Garantiefolgen verursachen. Nur Bench mit gesicherter Stromversorgung und Rueckfahrplan.
- Ein Headunit-Dump enthaelt fahrzeugspezifische Daten; nicht oeffentlich teilen. Keine fremden Firmware-/Tool-Downloads ungeprueft ausfuehren.
- Updates/Flash nie waehrend der Fahrt oder an schwach versorgtem Fahrzeug.
- Keine Passwort-Bruteforce gegen das Fahrzeugnetz, keine Schreibzugriffe an der Alltags-Headunit.

## 12. Offene Fragen (priorisiert)

1. Was ist BOLO, und gilt der Forenkommentar wirklich fuer EntryNav 1 (nicht EntryNav2, EN2 oder NBT EVO)? Gibt es einen nachvollziehbaren Ablauf und einen unabhaengigen Erfolgsbericht?
2. Welche Kartenversion, HWEL, SWFL, I-Step, Produktionsdatum hat die konkrete 2018er-F31-Unit? Ist RL_EntryNav_Nav_I* installiert?
3. Welche Tegra-Generation/SoC-Variante, RAM- und Speicherausfuehrung (512 MB NAND plus 16 GB eMMC oder 32 GB) hat die Unit?
4. Sind UART-/Recovery-Strap-/USB-Pads zugaenglich; wo? Kein oeffentlicher Teardown/Pinout bekannt. Erklaert der Reddit-UART-Befund (57600 Baud, init=/bin/sh) eine Realitaet oder eine Verwechslung?
5. Ist der Apple-Authentifizierungs-Chip bestueckt, an welchem Bus, welcher Adresse, mit welcher Chipversion? Statik: /dev/i2c-0, 7-Bit 0x10. Messung fehlt.
6. Welche Anzeige-/Fokusrechte hat ein normaler App-Prozess; gibt es eine HMI-/Plugin-Schnittstelle oder braucht es Patches an Start/HMI?
7. Welche H.264-/Audio-Pfade schafft die Hardware in Echtzeit, welche Latenz/Stabilitaet?
8. Wie wird ein Eingriff reversibel (Dump, Recovery, Uninstaller)?
9. Kann die Community verifizierte Bench-Dumps/IDs beisteuern, ohne VIN/Credentials zu veroeffentlichen?
10. Was ist aus der im Reddit-Thread 1ypowoe erwaehnten Zusage geworden, jemand habe das System komplett reverse engineered und wolle die Dateien geben?

## 13. Quellen, Archive und Werkzeuge

Projektstruktur (Stand 22.12.2026):
- README.md; docs/ mit 27 Dokumenten (u.a. hardware.md, software-und-zugang.md, projekte.md, loesungen.md, pruefplan.md, ziel-einfache-installation.md, forschungsprotokoll.md, quellen.md, recherche-methodik-und-werkzeugprotokoll.md, apple-auth-aus-elf.md, marelli-vergleich.md, netzwerk-login-recherche.md, benoetigte-hardware.md, kontaktvorlagen.md, export-anfrage.md, runde-*.md, forschungsplan-2026-12-20-runde.md, komplettbericht-2026-12-22.md).
- scripts/entrynav1-inventory.sh: read-only Bestandsaufnahme fuer eine Bench-Unit (Kernel, libc, Partitionen, Grafik, Audio, Input, I2C/USB, Sockets, Bibliotheken, Prozesse, Dienste, Werkzeuge). Keine Schreibzugriffe, kein Dump, kein Netzwerkscan. Ungetestet auf EntryNav 1. Aufruf: sh entrynav1-inventory.sh > /tmp/entrynav1-inventory.txt 2>&1
- images/: eigene Evidenzkarte entrynav1-access-map.svg, EntryNav2-Referenzscreenshots (klar als EntryNav2 markiert), MINI-Visual-Boost-Beispielbild.
- references/: upstream- und Projekt-Snapshots (SimonRenggli1, Tsherkin, upstream-entry-carplay, Issues #68/#90/#15/#1, READMEs von EntryNav2/NBT EVO/entry-plus), bmw-official-updates (UPD07041/44/52 + Analyse), fcc/ (Spec-Text, Internal-/External-Photos, READMEs), ediabasx/ (entrynav.prg-SGBD-Doku), cartechnology-80075/ (PDF Seite 2, Text, Seite-1-Safari-AX), safari-crawl/ (41 Aufnahmen), reddit/ (1x0q2k1, 1ycdyte, 1yj6161, 1x094vg, 1ycdz28, 1ypowoe), eet/, web-snapshots/, upstream-entry-carplay/.
- Letzte Ergaenzung 21.12.2026: Reddit-Post 1ypowoe (Nutzeraccount u/MastodonParty9065, 20.12.2026 20:59 UTC) archiviert: references/reddit/1ypowoe-bmw-entrynav1-carplay-reddit.md und 1ypowoe-post-comments.json. 5 Kommentare, keine neuen technischen Belege. NIDGE11: 2018 spaet fuer EntryNav/ROUTE, MFi-I2C-Chip bei OG-EntryNav fraglich (Datei-Weg trotzdem moeglich), PSdZData/QEMU empfohlen. Cosmic_Raymond fragt nach CarPlay-Option; Antwort: nein, Apple-MFi verbaut, aber keine WLAN-Antenne.

Wichtigste URLs:
- CarTech 80075: https://cartechnology.co.uk/showthread.php?tid=80075 und Seite 2 (PDF des Nutzers, im Archiv)
- CarTech 111203: https://cartechnology.co.uk/showthread.php?tid=111203 ; Archiv https://cartechnology.co.uk/archive/index.php/thread-111203-2.html
- CarTech 125203: https://cartechnology.co.uk/showthread.php?tid=125203
- CarTech 97240: https://cartechnology.co.uk/showthread.php?tid=97240
- CarTech 123954: https://cartechnology.co.uk/showthread.php?tid=123954
- CarTech 106111: https://cartechnology.co.uk/showthread.php?tid=106111
- CarTech 125088: https://cartechnology.co.uk/showthread.php?tid=125088
- CarTech 13732: https://cartechnology.co.uk/showthread.php?tid=13732
- CarTech 36761: https://cartechnology.co.uk/showthread.php?tid=36761
- CarTech 35773: https://cartechnology.co.uk/showthread.php?tid=35773
- MHH CIC FTP: https://mhhauto.com/Thread-BMW-CIC-FTP-How-to
- Reddit UART: https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/
- Reddit r/MINI: https://www.reddit.com/r/MINI/comments/1x094vg/modifying_mini_visual_boost_software/
- Reddit EntryNav1: https://www.reddit.com/r/CarHacking/comments/1ycdyte/bmw_entrynav_1_magneti_marelli_looking_for_help/
- Reddit EntryNav2 wired: https://www.reddit.com/r/CarHacking/comments/1yj6161/wired_carplay_for_bmw_entryna2_entryevo_with_no/
- Reddit eigener Post: https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/
- GitHub Simon Renggli: https://github.com/SimonRenggli1/entrynav1-carplay
- GitHub Tsherkin: https://github.com/Tsherkin/bmw-entrynav-android-auto
- GitHub deathwalker80 entry-carplay: https://github.com/deathwalker80/entry-carplay
- GitHub deathwalker80 entry-plus: https://github.com/deathwalker80/entry-plus
- GitHub oguzkarcan: https://github.com/oguzkarcan/EntryNav2-CarPlay (Issue 15 out of scope)
- GitHub bw0711: https://github.com/bw0711/nbt-evo-wired-carplay
- GitHub JayJay3071: https://github.com/JayJay3071/nbt-android-auto (Issues 68, 90)
- GitHub zukica: https://github.com/zukica/entry-carplay (EntryNav2 HUD)
- GitHub LIVI: https://github.com/f-io/LIVI
- EdiabasX entrynav.prg: https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/
- EdiabasX enavevo: https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/enavevo/
- EdiabasX nbtevo: https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/nbtevo/
- HCXI2000 en2-ssh-research: https://github.com/HCXI2000/en2-ssh-research
- BMW UPD07041/44/52: https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07041.bin (analog UPD07044.bin, UPD07052.bin)
- BMW Readmes: https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07041_en.pdf (analog 07044, 07052)
- BMW-SIB B65 09 16: https://static.nhtsa.gov/odi/tsbs/2018/MC-10154755-9999.pdf
- BMW-SIB B65 13 12: https://static.nhtsa.gov/odi/tsbs/2017/MC-10136361-9999.pdf
- F31N/316d Teilekatalog: https://www.bmwfans.info/parts-catalog/F31N/Europe/316d-B47/browse/audio_navigation_electronic_systems/head_unit_basic_with_gps (und .../head_unit_basic_with_gps2)
- BimmerTech: https://www.bimmer-tech.net/blog/item/101-basic-bmw-navigation und https://www.bimmer-tech.net/blog/item/49-how-to-retrofit-carplay
- BimmerRoute: https://bimmerroute.com/free-carplay-compatibility-check/
- F30 EN2/MED nachgeruestet: https://www.drive2.ru/l/614693796331918466/ (CarPlay/AndroidAuto am EntryNav), https://www.drive2.ru/l/10044520/ (EntryNav mit Navi S606A), https://www.drive2.ru/l/724742540766493002/ (EntryNav 1 Ende)
- minif56 Visual Boost: https://www.minif56.com/threads/entrynav2-carplay-finally-activated.89173/
- FCC RX2EN2: https://fccid.io/RX2EN2 , Spec-PDF: https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf , Scribd-Spiegel: https://www.scribd.com/document/647946071/Manual-para-referencia-EN2
- FCC Internal Photos: https://fccid.io/RX2EN2/Internal-Photos/Internal-photo-2678197 (Wayback: https://web.archive.org/web/20250109112804id_/https://fcc.report/FCC-ID/RX2EN2/2678197.pdf)
- FCC External Photos: https://web.archive.org/web/20250110040502id_/https://fcc.report/FCC-ID/RX2EN2/2678196.pdf
- EET China: https://www.eet-china.com/mp/a19216.html ; Eefocus: https://www.eefocus.com/article/467746.html ; ESSGOO: https://essgoo.com/blogs/news/the-bmws-head-unit-host
- Marelli/SMEG+: https://github.com/KRoperUK/smeg-plus-patches ; https://github.com/vidarrt9/smeg-rce ; https://github.com/bousqi/SMEG_PLUS ; SMEG+ iV2-Forum: https://www.forum-peugeot.com/Forum/threads/smeg-iv2-reverse-engineering.129289/ ; Giulia: https://www.giuliaforums.com/threads/hacking-giulia-some-more-hardcore-reverse-engineering.56834/
- SMEG+ MEDIA_PROTECTION: https://github.com/KRoperUK/smeg-plus-patches/blob/main/docs/MEDIA_PROTECTION.md

Werkzeuge/Methodik:
- Analyse: xcrun llvm-objdump 17, nm, Python-stdlib-Literalpool-Parser; ELF-Felder/Tag-Parsing; Hashcat 8.1.0 Mode 1500.
- Web: web_search, advanced_search, research, web_fetch, r.jina.ai, Wayback Machine, Arctic Shift API (arctic-shift.photon-reddit.com/api/posts/ids, /api/comments/tree), PullPush, GitHub-API/raw/codeload, Safari-CUA des Nutzers (41 Augenschein-/Textaufnahmen), Chromium/Playwright-DOM fuer Reddit.
- Vollstaendige Methodik und Fehlerfallen: docs/recherche-methodik-und-werkzeugprotokoll.md.

## 14. Was ausdruecklich nicht behauptet wird

- Kein Root-/SSH-Zugang zu EntryNav 1 ist belegt; der DUB-E100-/AX88772B-Lead ist eine Forenbehauptung ohne Loginbericht.
- Der Hash [REDACTED-ROOT-HASH] ist nicht geknackt und nicht als Zugang zu behandeln.
- BOLO ist fuer EntryNav 1 nicht geklaert; die V850-Deutung passt nicht zu den EntryNav-Daten.
- Die UART-/57600-Baud-/Root-Passwort-Behauptung ist unabhaengig nicht bestaetigt und die Geraetegleichheit (MINI Visual Boost vs EntryNav 1) ist offen.
- Die FW-Konstante 160.48.199.99 und die CIC-IP-Analogie sind keine Messung am EntryNav 1.
- Die Apple-Adresse 0x10 und der Pfad /dev/i2c-0 sind aus Update-ELFs/Config belegt, nicht am Geraet gemessen; physischer Chip und Bestueckung des konkreten Boards sind offen.
- Die 66 ELFs belegen ABI-Eigenschaften der Update-Pakete, nicht Kernel/installierte libc der Unit.
- Die Updatepakete sind kein OS-Image, kein Dump, kein Root-/CarPlay-Weg; nichts wurde installiert oder ausgefuehrt.
- Die FCC-Spec ist ein RFQ-/Proposal-Stand von 2015 und keine Serienmessung.
- Kein Installer existiert; MMI-Box und Headunit-Tausch sind die einzigen heute praktikablen Loesungen.
- Der gesamte oeffentliche Wissensstand ist auf das Datum 22.12.2026 begrenzt; spaetere Antworten von bSLO (Foren-Handle mit kyrillischen Zeichen; hier ASCII transkribiert), pRoxxxDD, u/alfiestutoring, u/its-tonyy oder neue Commits koennen das Bild aendern.
