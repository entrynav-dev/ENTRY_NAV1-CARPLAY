# E61 530d xDrive LCI / CIC – CarPlay, Navi-Update, Spotify: Optionen, Codierung, Projekte

Stand: 2026-11-15 · Fahrzeug: BMW E61 530d xDrive LCI mit **CIC** (Navigation Professional, S609A, 8,8"-Display, HDD)
Frage: CarPlay codieren? Navi aktuell? Spotify? Was geht per VIN-/FA-Codierung, welche Projekte gibt es?

---

## 0. TL;DR

- **CarPlay/Android Auto lässt sich beim CIC nicht codieren.** Der CIC (SH4/QNX, 2008–2010) hat keinen CarPlay-Stack à la NBT EVO. Es geht nur Zusatzhardware.
- **Beste OEM-nahe Lösung:** **Mr12Volt P3000-BMCI** (~462 €) – hängt im MOST-Lichtwellenleiter, digitales Audio ohne AUX, kabelloses CarPlay + Android Auto, iDrive-Bedienung, Werkstatt-Mikro, Kamera-Eingänge. Für Logic 7 / HiFi die klare Empfehlung.
- **Günstigste „Spotify + Freisprechen“-Lösung ohne CarPlay:** **Mr12Volt P800BM** (~203 €), ebenfalls MOST-digital, CD-Wechsler-Emulation.
- **Touchscreen + Android-Apps (Google Maps, Spotify offline, Prime etc.):** **XTRONS 12,3" QLB22CIB12E60 ab 308 €** oder 14,9" QWBX24CIB12E60 570 €; RoadTop-Linux-Screen ab ~200 USD. Audio läuft dort über AUX → AUX muss vorhanden/codiert sein.
- **Navigation:** letzte CIC-Karte ist **Road Map Europe PREMIUM 2025-2** (CIC ist EOL). Update per USB + 20-stelligem FSC; bei **Baujahr vor 03/2010** verweigert der CIC das USB-Update ohne vorheriges Firmware-Update (ISTA/P). Komplettpaket mit lebenslangem VIN-FSC ~47–62 € (z. B. navimann).
- **Echte Open-Source-Projekte für den CIC:** nativer Android-Auto-Plugin (experimentell, spezielle CIC-Firmware), iDrive-Swipe-Hack für Mr12Volt, RoadTop-Screen-Switch-Fix, FSC-/1B-Tools. CarPlay open source für CIC existiert nicht.
- **„VINcoding“:** VIN-/FA-basierte Codierung (NCS/INPA) hilft bei AUX, CD/MP3, Video-in-Motion, Disclaimer, Combox – aber **nicht** bei CarPlay.

---

## 1. Ausgangslage: Was der CIC kann – und was nicht

| Feature | CIC (E60/E61 2009–2010) |
|---|---|
| Navigation | HDD-Navi, Karten „Road Map Europe PREMIUM“, USB-/DVD-Update mit FSC |
| Bluetooth | nur Telefonie (HFP); **kein** A2DP/Streaming, **kein** CarPlay |
| USB | Musikimport auf HDD (bei 6FL), Karten-Update |
| Audio | AUX-In (bei 6FL dabei), HiFi/Harman Kardon/Logic 7 optional |
| Video | DVD/TV; Video-in-Motion per Codierung freischaltbar |
| Display | 8,8" (1280×480), **kein Touch**; Bedienung nur iDrive-Drehknopf |
| Codierbar | ja, vollständig über FA/VO (NCS Expert/INPA) |

Wichtig: **CIC HIGH** (8,8", Navi Prof) ≠ CIC MID (6,5", Business). Die Android-Auto-Projekte unten zielen auf CIC HIGH.

---

## 2. CarPlay / Android Auto – Hardware-Optionen

### 2.1 Mr12Volt P3000-BMCI – OEM-Integration über MOST (Empfehlung)

- Link: https://www.mr12volt.com/products/p3000-bmci · **461,95 €** (Shop-Preis, Versand/Zoll extra)
- Kabelloses + kabelgebundenes **Apple CarPlay und Android Auto**, Wireless MirrorLink (Android, CarLetter)
- **Digitales Audio über MOST** statt AUX → volle Soundqualität, kompatibel mit Base/HiFi/Harman Kardon (Logic 7)
- Bedienung über **iDrive**, Start über Media-Menü → CD; Werkstatt-Mikrofon (Voraussetzung: OEM-Freisprech-Bluetooth, sonst externes Mikro)
- Kameras: Rück-/Front-/Blind-Spot bis AHD 1080p; 15-Band-DSP; USB-Firmware-Updates
- Einbau: Interface hinter CIC/Display, MOST-Faser wird eingeschleift; wenn **CD-Wechsler** verbaut → deaktivieren/bypassen; bei E-Serie ggf. **CD/MP3-Codierung** vorab
- Einschränkung: **kein Touchscreen** – CarPlay wird mit dem Drehknopf bedient (hakelig bei Karten/Listen). Dafür gibt es den Community-Hack `mr12volt-idrive-swipe` (siehe 6).

### 2.2 Screen-Upgrades (Android/Linux, Touch, eigene Apps)

| Produkt | Größe | Preis | Details |
|---|---|---|---|
| [XTRONS QLB22CIB12E60](https://xtronsgermany.de/produkt/qlb22cib12e60/) | 12,3" | **307,99 €** (statt 439,99) | Android 13, 4/64 GB, kabelloses CarPlay/AA, DSP, 4G; für E60/E61 CIC |
| [XTRONS QWBX24CIB12E60](https://xtronsgermany.de/produkt/bmw-5-series-e60-e61-m5-android-os-oem-system-qualcomm-685-octa-core-8gb-ram-256gb-rom-qwbx24cib12e60/) | 14,9" | **569,99 €** | Android 14, Qualcomm 685, 8/256 GB, 4G, CarPlay/AA |
| [RoadTop Linux Screen](https://roadtop.com/products/for-bmw-5-screen) | 8,8"/10,25"/12,3" | **200–220 USD** | Linux-CarPlay, Touch; für E60 CCC **und** CIC; [Amazon 8,9" ~259 USD](https://www.amazon.com/dp/B0CP4VPW1J) |

- Original-CIC bleibt erhalten (Umschaltung zwischen OEM- und Zusatzsystem), iDrive + Touch
- **Audio läuft über AUX** in den CIC → AUX-Buchse muss vorhanden und freigeschaltet sein (sonst Nachrüstkabel + Codierung)
- Android-Screens: eigener App-Store/Play Store, Google Maps, Spotify direkt, YouTube (nur Stand/Beifahrer – §23 StVO)
- Erfahrungsbericht E60-Forum (Einbau, Logic 7): https://www.e60-forum.de/forum/index.php?thread/60139-carplay-radio-r%C3%BCckfahrkamera-einbau-im-e60-vorher-ccc/

### 2.3 Generische AUX-CarPlay-Boxen (AliExpress/eBay, 120–250 €)

- Gleiche Funktion wie Mr12Volt, aber **Audio über AUX** (Analogsignal, Qualitätseinbußen, Latenz)
- bekannte Schwächen: Umschaltung OEM-/Box-Screen, Reaktion auf iDrive-Drehungen → Fix-Projekt `AndroidAutoUnitAssist` (6.)
- brauchen zwingend AUX (codieren!) – Beispiel-Thread „kein Sound nach CarPlay-Modul“: https://www.e60-forum.de/forum/index.php?thread/60112-aux-codierung-ccc/
- Nur sinnvoll, wenn Budget klein und kein Logic-7-Anspruch.

### 2.4 Open Source: nativer Android-Auto-Plugin für CIC HIGH

- https://github.com/josemalm32/bmw-cic-androidauto (Nov 2026, PolyForm Noncommercial)
- Läuft **direkt auf dem CIC** (SH4, QNX 6.3.2), nutzt den TI-DM642-Video-DSP des CIC; **kabelgebundenes Android Auto**, Video 960×480, AA-Audio über die DSP, iDrive-Drehknopf/Push/Richtungen
- Installation per `copie_scr.sh`-USB-Stick beim CIC-Boot (gleicher Mechanismus wie 1B-Extraktion); Deinstallation möglich
- **Harte Grenzen:** nur CIC HIGH mit `HmiMain 9283417A` (Softwarestand C1A), getestet im E9x; **kein Mikro/Sprachassistent**, kein Wireless, kein CarPlay; eigener Android-Auto-Headunit-Zertifikatsschlüssel (`AAHU.CRT/KEY`) nötig; QNX-Toolchain zum Bauen oder Release-ZIP; experimentell, Flash-Eingriff
- Für einen Daily E61: nicht die erste Wahl, aber das einzige echte Open-Source-CarPlay/AA-Projekt für CIC.

### 2.5 CarPlay „ohne Einbau-Box“?

**Ohne zusätzliche Hardware (Box, Screen oder neue Headunit) ist CarPlay beim CIC nicht möglich.** Drei harte Gründe:

1. **Kein CarPlay-Stack im CIC.** Der CIC (SH4/QNX 6.3, BMW-EOL) kennt CarPlay nicht; CarPlay/der Apple-Stack kam erst mit NBT EVO (iDrive 5/6). Es gibt kein BMW-Softwareupdate für CIC, Codierung/FSC ändern daran nichts.
2. **Apple MFi-Authentifizierung.** Jede CarPlay-Headunit muss sich gegenüber dem iPhone mit einem Apple-MFi-Auth-Chip (Zertifikat, z. B. MFi 3959) ausweisen. Das ist Hardware. Selbst der einzige Open-Source-Ansatz (WirelessCarPlay/Carlink auf Raspberry Pi) braucht diesen Chip: https://github.com/signalius/WirelessCarPlay (README: „Test MFI 3959 chip“, Apple-Cert-Dump).
3. **Kein Videoeingang.** Der CIC nimmt externes Bild nur über den APIX-/LVDS-Screenlink (oder ein TV-Modul) an; iPhone liefert kein Video per USB/Bluetooth an den CIC. Deshalb sitzen alle Lösungen zwischen CIC und Display – oder ersetzen es.

Wenn „ohne Box“ = **kein Eingriff ins Armaturenbrett**:

| Weg | Aufwand | Kosten | Einschränkung |
|---|---|---|---|
| **Portables CarPlay-Display** (7–10", Saugnapf/Klebemontage, 12-V-Stecker, Audio per AUX/FM/BT) | 15–30 min, kein Codieren | **45–90 €** ([Beispiele teltarif](https://www.teltarif.de/aliexpress-carplay-androidauto-auto/news/103805.html)) | Zusatzdisplay + Kabel, kein iDrive, Audio über AUX (muss frei sein) oder FM; Mikro im Gerät |
| **Screen-Tausch** (XTRONS/RoadTop) | 1–3 h, AUX-Codierung | 200–570 € | kein Kasten hinterm CIC, aber Display-Eingriff |
| **DIY Raspberry Pi + MFi-Chip** | Tage, QNX/APIX-Bastelei | 100–250 € + MFi-Chip | Video muss in den APIX-Link → faktisch wieder eine Box, nur selbstgebaut; nicht alltagstauglich |
| **Headunit-Umbau auf NBT EVO** (CarPlay nativ) | sehr hoch, Custom-Verkabelung/Codierung | ~1.500–2.500 € | im E60 kein Plug&Play, wirtschaftlich unsinnig |

Fazit: „Ohne Box“ heißt beim CIC entweder **portables Display** (kein Eingriff, dafür Zusatzgerät) oder **Austausch statt Zusatz** (Screen/Headunit). Echte OEM-Integration ohne Zusatzhardware gibt es nicht.

---

## 3. Navigation aktuell machen

- **Letzte Kartenversion: Road Map Europe PREMIUM 2025-2** (West/East). CIC wurde mit 2025-2 offiziell EOL gesetzt (Thread-Titel „EOL 2025-2“): https://www.digital-eliteboard.com/threads/bmw-navigation-premium-cic-eol-2025-2.351574/
- Update-Ablauf (CIC): FAT32-USB mit Ordner `pkgdb` + `config.nfm` in den Handschuhfach-USB, Zündung/Motor an, 20-stelligen FSC-Code eingeben, 30–90 min nicht abziehen (Anleitung: https://driver.top/blog/697925)
- **Baujahr-Falle:** CIC vor **03/2010** kann Karten **nicht per USB** updaten (Firmware vor ISTA/P V41); USB-Stick wird ignoriert. Dann: (a) CIC-/Fahrzeug-Firmware-Update (ISTA/P, Codierer/Händler, Risiko), oder (b) DVD-Route – offizielle DVDs nur bis 2014-2, Community-3-DVD bis max. **2018-2**. Quelle: o. g. Eliteboard-Thread + https://www.bmw-syndikat.de/bmwsyndikatforum/topic370227_CIC_Navi_Prof__Kartenupdate_nicht_moeglich_Car_Hifi___Multimedia___Navigation.html
- **Komplettpaket Händler:** z. B. [navimann.de CIC PREMIUM 2025-2](https://navimann.de/products/bmw-cic-premium-2025-2-sat-nav-map-update) – **46,95 €** Download + lebenslanger VIN-FSC (Foto Kartenbildschirm + FIN nötig), 61,95 € per Post; Hinweis „vor 03/2010 ggf. Firmware-Update nötig“.
- **DIY-FSC:** 1B-Datei aus dem CIC ziehen (`copie_scr.sh`-USB-Boot-Script) + FSC-Generator mit `Lookup.xml` (Map-Eintrag für 2025-2) + VIN. Projekte/Tools: `harryzz/bmwNavCodeCalk` (Java, CIC/NBT-Map-Codes), `davidpetric/BMW_coding` (1B-Extraktion, `maps_swid.sh`, Lookup-Generator, FSC-Cert-Guide), kommerzielle „BMW FSC Generator 1.91“. Rechtlich Grauzone (Umgehung der BMW-FSC-Lizenz).
- **Perspektive:** Mit CarPlay/AA erübrigt sich das CIC-Navi (Apple/Google Maps aktuell, Stau, Radar). 2025-2 ist der letzte Stand – danach ist die Hardware generationsbedingt am Ende.

---

## 4. Spotify / Audio-Streaming ohne CarPlay

| Lösung | Preis | Weg | Bewertung |
|---|---|---|---|
| **Mr12Volt P800BM** | **202,95 €** | A2DP (SBC/AAC/aptX/aptX HD) + Freisprechen, **MOST-digital**, CD-Wechsler-Emulation, E60/E61 CIC | Beste Sound-Lösung ohne CarPlay; CD/MP3-Codierung nötig, wenn kein CDC verbaut: https://www.mr12volt.com/products/p800bm-e65 |
| **Tune2Air WMA3000B** (ViseeO) | ~80–110 € | A2DP → iPod-Emulation über USB/AUX-Y-Kabel (6FL nötig); Titelanzeige im CIC | günstig, funktioniert; Limit: iPod-Protokoll, ältere iOS-Themen |
| **CIC-HDD (Musikimport)** | 0 € | MP3 per USB auf die CIC-Festplatte, iDrive-Zugriff | kostenlos, aber kein Streaming; Musik-Backup-Tool: `x6060x/DriveMusicManagerExe` |
| Combox-Retrofit (6VC/6NF) | hoch | OEM-BT-Audio/USB | bei E60 aufwendig (F-Serien-Hardware, MOST/CAN-Verdrahtung, Codierung) – für dieses Ziel nicht wirtschaftlich |
| AUX-Box / Android-Screen | s. o. | Spotify-App bzw. CarPlay | abhängig von Lösung |

---

## 5. Codierung („VINcoding“) – was geht, was nicht

**Grundsatz:** Codierung (FA/VO, NCS Expert) ändert nur Parameter vorhandener Funktionen. Sie kann **kein CarPlay hinzufügen**, keine neue Hardware emulieren und kein Kartenmaterial freischalten (das ist FSC).

### 5.1 Sinnvolle Codierungen für dein Ziel

| Codierung | Nutzen | Voraussetzung |
|---|---|---|
| AUX aktivieren | Sound für AUX-CarPlay-Box / Screen-Upgrade / P800-Alternative | AUX-Buchse (6FL) bzw. Nachrüstkabel |
| CD/MP3 (CD-Wechsler) aktivieren | Mr12Volt P3000/P800 emulieren CDC; nötig, wenn kein CDC verbaut | NCS/FA-Codierung |
| Video-in-Motion / DVD während Fahrt | DVD/TV; nicht für CarPlay nötig | Codierung |
| Navi-Disclaimer aus | lästigen Hinweis überspringen | Codierung |
| Komfort (Spiegel anklappen, Digitaltacho, Tagfahrlicht, Autolock, Fenster per FB) | Alltag | KGM/FRM/Kombi – nicht CIC |

### 5.2 Werkzeuge / „Projekte“ für VIN-/FA-Codierung (E-Serie)

- **NCS Expert + NCS Dummy** (Windows, De-facto-Standard für E-Serie) + **INPA/EDIABAS** + **Tool32/WinKFP**; OBD-Adapter: **K+DCAN USB** (~20–30 €)
- **EdiabasLib** (Open Source, incl. Android-App „Deep OBD“): https://github.com/uholeschak/ediabaslib
- **BMW Standard Tools** (INPA/NCS/WinKFP/EDIABAS) – Community-Pakete
- Apps: Carly (E-Serie ja), BimmerCode (Schwerpunkt F/G, E-Serie nur eingeschränkt)
- Anleitungen: [bimmerguide.de/aux-codieren](https://www.bimmerguide.de/aux-codieren/), E60-Forum-Codier-Threads („Starthilfe fürs Codieren / Parameter“, „padoppeldi“)

### 5.3 FSC / Karten-Freischaltung

- FSC ist **VIN-/CIC-gebunden** (nicht FA). Wege: Händlerpaket (navimann & Co., ~47–62 € inkl. Lifetime-Code) oder DIY über 1B-Datei + Generator (Grauzone).

---

## 6. Projekte/Quellen (Stand 2026-11-15)

| Projekt | Link | Was | Status/Relevanz |
|---|---|---|---|
| Native AA für CIC HIGH | https://github.com/josemalm32/bmw-cic-androidauto | Android Auto direkt im CIC (SH4/QNX), Install per USB | experimentell, nur CIC SW C1A, wired, kein Mikro |
| AndroidAutoUnitAssist | https://github.com/asmaras/AndroidAutoUnitAssist | Fix für RoadTop-CIC-Box (Screen-Umschaltung, CAN/iDrive), ESPHome/Arduino | praktisch bei generischen AUX-Boxen |
| Mr12Volt iDrive-Swipe | https://github.com/AntonVolnyh/mr12volt-idrive-swipe | iDrive-Ruckler → Touch-Swipes in CarPlay (Mr12Volt P2000/P3000, CIC ohne Touch) | Nischen-Hack, ARM/Python |
| BMW Navi-Code-Rechner | https://github.com/harryzz/bmwNavCodeCalk | Java: CIC/NBT-Map-Codes berechnen | FSC-DIY, Lookup-Pflege nötig |
| BMW_coding (Gitea) | https://git.davidpetric.com/thepetric/BMW_coding | Guides (FSC-Cert-Extraktion, Combox-BT, CarPlay-Kompatibilitätsliste), Tools (`copie_scr.sh` für 1B, `maps_swid.sh`, Lookup-Generator PS) | beste Sammlung für CIC/FSC-Bastelei |
| EdiabasLib / Deep OBD | https://github.com/uholeschak/ediabaslib | Open-Source-EDIABAS/INPA, Android-App | Diagnose/Codierung E-Serie |
| BMWCanBridge | https://github.com/pavelmalik/BMWCanBridge | Arduino Due: VIN-codierte Module in BMW integrieren | Retrofit-/Bastelprojekt |
| E9XSim | https://github.com/Doses13/E9XSim | E9x-Modul-Simulation für CCC/CIC/Kombi-Retrofits | Entwickler-Tool |
| NBT-EVO-iDrive auf CIC | https://github.com/Ebrahim1604/CANbus_Due_bridge | NBT-EVO-Controller an altem CIC | Nische |
| MKA-Lite | https://github.com/AidFTech/MKA-Lite | CarPlay/AA für **IBus**-E-Serien (E39/E46/E53) über Videomodul-Emulation | **nicht** E60 (kein IBus) |
| RoadTop/XTRONS-Screens | s. o. | Linux/Android-Screen-Upgrades | kommerziell |
| Maps/FSC-Community | https://www.digital-eliteboard.com/threads/bmw-navigation-premium-cic-eol-2025-2.351574/ | CIC-PREMIUM-Thread, Karten, FSC | Referenz |

---

## 7. Konkreter Fahrplan

1. **FIN + Baujahr + SA-Liste** besorgen (VIN-Decoder oder Händler): relevant sind 609 (Navi Prof/CIC), 6FL (USB/AUX), 677 (Logic 7), 676 (HiFi), 6CD/672 (CD-Wechsler), 6VC/6NF (Combox).
2. **CIC-Kartenversion ablesen:** iDrive → Navigation → Optionen → Navigationssystemversion (z. B. „ECE BMW 1.5.20 Road Map Europe PREMIUM 2009-2“).
3. **Entscheidung:** OEM-Look + Sound → Mr12Volt P3000-BMCI; Touch + Apps → XTRONS 12,3"/14,9" oder RoadTop; nur Spotify → P800BM oder Tune2Air.
4. **Codierer** (NCS) organisieren für: AUX (falls nötig), CD/MP3 (Mr12Volt), ggf. Video-in-Motion/Disclaimer. K+DCAN-Kabel + NCS selbst ist bei vorhandener IT-Erfahrung machbar.
5. **Karte:** navimann-Paket mit FIN (47 €) oder DIY-FSC; bei Baujahr < 03/2010 Firmware-Update einplanen (Codierer/ISTA/P) – sonst bleibt nur DVD ≤ 2018-2.
6. **Einbau:** Mittelkonsole/Display-Verkleidung öffnen, Box hinter CIC, Kamera-Kabel durch Kofferraum (2–4 h, mit Kamera 4–6 h); Logic-7-Fahrzeuge: MOST-Faser sauber einschleifen.
7. **Test:** CarPlay/AA, Telefonie über Werkstatt-Mikro, Kamera, Umschaltung OEM ↔ CarPlay, Soundvergleich, FSC-Eingabe.

---

## 8. Risiken / Grenzen

- FSC-Generatoren/DVD-Route: Umgehung der BMW-Lizenz → Grauzone; Firmware-Flash (ISTA/P) kann selten Steuergeräte kosten – vorher Backup/Erfahrung.
- AUX-basierte Boxen: hörbare Qualitätsverluste, Latenz, Screen-Switch-Bugs; ohne AUX-Codierung kein Ton.
- CIC hat keinen Touch; CarPlay per Drehknopf ist okay für Musik/Telefon, zäh für Karten/Listen.
- Open-Source-AA-Plugin: Flash-Eingriff, nur SW-Stand C1A, kein Mikro, experimentell.
- Preise sind Shop-Snapshots (15.11.2026), Versand/Zoll/Wechselkurs können abweichen.
- Video während der Fahrt ist für den Fahrer unzulässig (§23 StVO) – CarPlay als Navi/Infotainment ist zulässig.

---

## 9. Warum CarPlay beim CIC grundsätzlich nicht geht (Technik)

CarPlay ist kein Bluetooth-/USB-Profil, das ein Gerät „sprechen“ könnte, sondern eine **zertifizierte Kombination aus Apple-Software-Stack, Sicherheitschip und Video-Pipeline**. Beim CIC fehlt jede der fünf Ebenen:

1. **Generation/Plattform.** CIC: Renesas SH-4 (32-bit), QNX 6.3.2, Marktstart 2008/EOL 2010. CarPlay: vorgestellt 2013, Start iOS 7.1 (März 2014). BMWs erster CarPlay-Support kam 2016/17 mit **NBT EVO (iDrive 5/6)**; selbst das NBT (iDrive 4, 2012–2015) hat kein CarPlay. Für den CIC gab es nie ein BMW-Update – die Software ist seit Jahren EOL.
2. **MFi-Authentifizierung (Hardware!).** Jede CarPlay-Headunit trägt einen **Apple-MFi-Authentifizierungschip** (z. B. „MFi 3959“) mit Apple-signiertem Zertifikat, angebunden per I2C. Das iPhone fordert diesen Nachweis beim Session-Aufbau und verweigert CarPlay ohne gültige Antwort. Der Schlüssel liegt im Secure Element – nicht emulierbar. Beleg: Open-Source-Projekt [signalius/WirelessCarPlay](https://github.com/signalius/WirelessCarPlay) braucht für die Pi-Lösung genau diesen Chip („Test MFI 3959 chip“).
3. **CarPlay-Stack auf der Headunit.** CarPlay = iAP2-Transport + Apple-AirPlay-Variante (H.264-Video, Audio, Input-Events) + CarPlay-UI-Framework + Audio-/Mikrofon-Routing. Der CIC hat zwar einen TI-DM642-Videodecoder (für DVD) und HMI-Plugins, aber keine CarPlay-Pipeline und kein offenes App-Framework; ausführbarer Fremdcode geht nur über den Boot-Exploit (`copie_scr.sh`) und gepatchte HMI-Plugins – ohne Apple-Stack chancenlos.
4. **Video-/Audio-Pfad.** Das Display hängt am **proprietären LVDS-/APIX-Link** des CIC; nach außen gibt es keinen Videoeingang (kein HDMI/CVBS). Audio kennt der CIC nur intern, über MOST (BMW-Geräte) oder **AUX (analog)**. Das iPhone liefert kein Bild an USB/Bluetooth des CIC. Deshalb müssen alle Lösungen den Display-Link aufbrechen (Box/Screen) oder das Display ersetzen.
5. **Lizenz/Ökosystem.** Apple vergibt CarPlay nur im MFi-Programm (NDA, Zertifizierung, Chip). Es gibt keinen legalen Open-Source-CarPlay-Sink ohne MFi-Chip; Reverse-Engineering (carplay-cast, WirelessCarPlay) funktioniert nur mit gestohlenem/gekauftem MFi-Chip und setzt ein CarPlay-fähiges Zielsystem voraus.

**Warum „einfach codieren“ nicht geht:** Codierung schreibt Konfigurationsbytes in vorhandene Steuergeräte und schaltet **vorhandene** Funktionen frei. Beim NBT EVO existieren CarPlay-Stack + MFi-Chip bereits – dort wird CarPlay per FSC/Codierung freigeschaltet. Beim CIC ist nichts zum Freischalten da: kein Stack, kein MFi-Chip, kein Videoeingang. Codierung kann Hardware nicht erschaffen.

**Theoretisch möglich, praktisch sinnlos:** eigenes Interface (FPGA/APIX-Tap) + Raspberry Pi + MFi-Chip + iDrive-CAN-Emulation + Audio via AUX/MOST. Das ist exakt die kommerzielle Box, nur selbstgebaut – gleicher Hardwareaufwand, schlechteres Ergebnis. Der Beweis, dass auf dem CIC Code laufen kann, ist das Android-Auto-Plugin – aber Android Auto braucht keinen MFi-Chip und keine Apple-Lizenz, CarPlay schon.

---

## 10. Open-Source-CarPlay-Head-Units („custom coded“) – was es gibt und warum es den CIC nicht rettet

Es gibt eine aktive Szene selbstgebauter CarPlay-Empfänger. Musikstreaming, Telefonie, Siri und Navigation gehören dort zum Funktionsumfang – das ist nicht der schwierige Teil. Der schwierige Teil bleibt: **Apple-Authentifizierung + Bild aufs Display.**

### 10.1 Dongle-basierte Receiver (CarPlay-USB-Dongle liefert MFi-Auth + H.264)

Der Dongle (Carlinkit CPC200-CCPA/CCPM/„Autokit“, ~40–70 €) enthält den Apple-MFi-Chip und macht den CarPlay-Handshake; er gibt H.264-Video + PCM-Audio über USB aus. Open-Source-Hosts:

| Projekt | Stack | Features | Lizenz |
|---|---|---|---|
| [LIVI](https://github.com/f-io/LIVI) | Rust + Slint, Linux/Pi/macOS/Android | native CarPlay wired+wireless, AA, AirPlay; Audio, Calls, Mic, Siri, Nav-Metadaten, Cluster-Video | GPL-3 |
| [FastCarPlay](https://github.com/niellun/FastCarPlay) | C++, Pi Zero 2W, HW-Decode | CarPlay + AA, **mehrkanaliges Audio (Musik + Navi-Ansagen)**, Mic/Siri, Keys, Touch | GPL-3 |
| [node-carplay](https://github.com/rhysmorgan134/node-CarPlay) | Node.js/Browser | Carlinkit-Dongle, H.264 + PCM, Mic, Touch/Maus | MIT |
| [PyCarplay](https://github.com/electric-monk/pycarplay), [carplay-receiver](https://github.com/harrylepotter/carplay-receiver), [react-carplay](https://github.com/rhysmorgan134/react-carplay), [carplay-client](https://github.com/rayphee/carplay-client) | Python/React/C | gleiche Dongle-Familie | diverse |

Wichtig: LIVI kann CarPlay auch **ohne Dongle** nativ implementieren – dann braucht es aber zwingend einen **MFi-Auth-Coprocessor** (I²C-Chip) oder den „LIVI Link“ (Netzwerk-Chip). Zitat LIVI-README: „a hardware chip that cannot be emulated and that LIVI neither ships nor bypasses“. Es gibt also keinen Weg ohne Apple-Hardware.

### 10.2 OEM-Integration auf alten BMW-Displays (der spannende Teil)

- **[CM5 NavBridge](https://github.com/DrZedEau/CM5_NavBridge)** – Raspberry Pi CM5 Trägerplatine, die sich zwischen Werkskabelbaum und **MK3/MK4-Navigationsrechner** (E46, E39, E85/E86 …) hängt: Video-DAC (ADV7125) auf das Werksdisplay, PCM2912A-Audio, I-Bus über LIN-Transceiver, ATmega32U4 für Power/Tasten/CDC-Emulation. Läuft mit **LIVI** → CarPlay/AA auf dem Serienbildschirm, getestet im Z4 E86 mit MK4.
- **[MKA-Lite](https://github.com/AidFTech/MKA-Lite)** – emuliert das Video-Modul bei **IBus**-E-Serien und bringt CarPlay/AA auf den Serienbildschirm.
- **[B5300-Reverse-Engineering](https://github.com/dan-os/B5300-reverse-engineering)** – Custom-Firmware für billige Allwinner-F133-CarPlay/AA-Head-Units (unpack/flash, Factory-Codes).

**Warum das beim CIC nicht funktioniert:** Diese Projekte setzen auf die alte Architektur mit separatem Nav-/Video-Modul, das das Display über eine eigene Videoleitung ansteuert (IBus/MK3/MK4). Beim E60-CIC sitzt die Headunit im Armaturenbrett und speist das 8,8“-Display über ihren eigenen LVDS-Link – es gibt keinen Videoeingang und kein separates Modul, das man abfangen könnte. Für den CIC müsste man den LVDS-Link selbst aufbrechen/überlagern – das ist genau die Hardware, die auch die kommerziellen Boxen enthalten. Ein öffentliches CIC-CarPlay-Projekt existiert nicht.

### 10.3 Konsequenz für den E61

- DIY-Receiver (LIVI/FastCarPlay) liefern CarPlay **inkl. Musikstreaming**, brauchen aber einen eigenen Bildschirm (HDMI/DSI/USB-Display) und eine Audio-Senke → im E61 praktisch: 7“-Monitor + AUX. Kosten ~150–250 €, schlechter integriert als ein 45–90 € portables CarPlay-Display.
- Auf den **Serienbildschirm** käme CarPlay nur mit einem CIC-Plugin (Ansatz wie `bmw-cic-androidauto`: Dongle-Protokoll + H.264 über den DM642-DSP + Audio + iDrive). Technisch plausibel, aber kein öffentliches Projekt – Monate Arbeit, Flash-Risiko, nur CIC-Firmware C1A.
- „CIC-CarPlay per Firmware/Codierung“-Angebote im Netz sind entweder NBT/EVO-Verwechslung, Box-Marketing oder Scam. Seriöse Ratgeber (z. B. [bmwwiki.cc](https://bmwwiki.cc/articles/c/ca/carplay-bmw-cic.html)) schreiben selbst, dass CIC-Firmware-CarPlay ein Mythos ist.
