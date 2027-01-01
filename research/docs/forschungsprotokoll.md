# Forschungsprotokoll (Chronik)

Zweck: laufende Recherche und Erkenntnisse archivieren, damit der Stand reproduzierbar bleibt. Neueste Einträge unten anhängen.

## 2026-12-20 – Projektstart

- Projekt `carplay-f31-entrynav` angelegt; Ziel F31 LCI 316d 2018 mit EntryNav 1 (`HU_ENTRYNAV`), CarPlay, möglichst einfache Nutzerinstallation.
- Unveränderte Snapshots von `SimonRenggli1/entrynav1-carplay` (Commit `65d494a736a34c15d68a7163cd90b93fb477a883`), `Tsherkin/bmw-entrynav-android-auto` (`64bf0cf25234ee77a965b7f7810b86a3f4ac2832`) und relevante README-/Issue-Stände erstellt: `references/`.
- Kernaussagen: zwei Forschungsprojekte, nur Offline-Prototypen; kein veröffentlichter Root-/SSH-/Installer-Weg; EntryNav2/NBT-EVO-Projekte lehnen EntryNav 1 ab; Hardwareberichte: NVIDIA Tegra, 32-Bit-ARM-Linux/GENIVI, X11/EGL/OpenGL ES, OpenMAX H.264, ALSA/JACK, USB-Host; Speicherwiderspruch 512 MB NAND vs. 32 GB eMMC.
- Forenlead dokumentiert: CarTechnology 80075: „It's already open in BOLO, but like in CIC, you need DUB-E100.“ Ungeklärt: „BOLO“. CarTechnology blockte automatisierte Vollabrufe.
- Bilder: eigene `images/entrynav1-access-map.svg`; zwei EntryNav2-Referenzscreenshots von `oguzkarcan/EntryNav2-CarPlay` gespeichert; chinesische EET-Boardfotos als URLs dokumentiert (Host aus Shell nicht ladbar); FCC-Akte RX2EN2 per 403 blockiert.
- Erste Fassung der Dokumente: `hardware.md`, `software-und-zugang.md`, `projekte.md`, `loesungen.md`, `pruefplan.md`, `quellen.md`.

## 2026-12-20 – Reddit-/Archivspur

- Reddit blockte direkte Abrufe. Über **Arctic Shift** und **PullPush** öffentlich archivierte Beiträge/Kommentare geladen und in `references/reddit/` gesichert.
- **r/CarHacking 1x0q2k1** (8.10.2026): MINI F56 „Visual Boost“; Autor berichtet nach PSdZData-Analyse über zwei UART-Wege (U-Boot `init=/bin/sh`, serieller Login 57.600 Baud); Update 12.10.2026: „Got shell root password“. Keine Details zu Pinout/Passwort/Beleg; Typ evtl. BIS statt EntryNav 1. Händlerangaben zufolge gibt es bei MINI u. a. BIS01 (2018–2021) und Radio Boost (2014–2018) als eigene Systeme – die Gleichheit mit `HU_ENTRYNAV` ist offen. Ein Kommentar vom 11.10.2026 ist `[removed]`. Als unbestätigten UART-Lead dokumentiert.
- **r/CarHacking 1ycdyte** (4.12.2026): `u/its-tonyy` forscht an EntryNav 1 („original EntryNav, 2016“); kein Zugang über ENET oder Bavarian SSH Client; sucht UART/NAND-/eMMC-Infos; behauptet, fast das gesamte System reversed zu haben. Kommentar `mrblahhh`: Programmänderungen bereit, aber ohne BMW-Secret-Key nicht flashbar. `iGalati`: übliche NBT-FSC-Generatoren gehen bei EntryNav-Karten nicht. Keine Dateien/Details veröffentlicht.
- **r/CarHacking 1yj6161** (12.12.2026): EntryNav2-CarPlay-Erfahrungsbericht; `its-tonyy` fragt am 13.12. nach Root-SSH auf EntryNav 1; Antwort von `Kindly_Tooth6678`: anderes Verfahren, noch niemand habe es auf EntryNav 1 gemacht. Dokumentiert.
- `software-und-zugang.md` um Abschnitte 3d/3e erweitert; `quellen.md` um 3b; `references/README.md` ergänzt.

## 2026-12-20 – Offizielle BMW-Update-Readmes

- Offizielle Readmes `UPD07041`, `UPD07044`, `UPD07052` über `r.jina.ai` gelesen (direkte PDF-/BIN-Downloads von `static.bmw.com` aus der Shell: Timeout/HTTP2). Textauszüge in `references/bmw-official-updates/` archiviert; Quellen und Versionsdaten in `quellen.md` Abschnitt 7b.
- Erkenntnis: BMW beschreibt die Pakete als **Software Update for External Devices – Multimedia and Telephone**. Zielstände MV/TV/HV; Update über USB im Mittelarmrest, Menü Software Update, Restore-Funktion. **Kein Headunit-OS-/Root-/CarPlay-Update; kein vollständiges Geräteimage.** Verbleibende Nutzung: statische Analyse von ELF-Bibliotheken (32-Bit-ARM, `libBMWiAP`, `libApple_plugin` laut Issue-Berichten), keine Installation.

## 2026-12-20 – Weitere Snippets zum BOLO-Post

- Erweiterter Suchindex zeigt unmittelbar nach pRoxxxDDs BOLO/DUB-E100-Aussage: „On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock“. Das betrifft ausdrücklich **CIC/CIC-MID**; keine belegte EntryNav-1-Anleitung. Vermutlich eine Ergänzung zur CIC-Hardware, nicht zum EntryNav.
- Die nachfolgende Antwort von `bїшшёяSLO` und der Volltext des Posts bleiben ohne Login/Cloudlösung nicht abrufbar. Quellenindex-Snippets in `quellen.md` ergänzt.
- Thread **CarTechnology 125088** „Entrynav wlan usb port open ssh“ (23.11.2026, `bkmhh`) laut Forenindex **0 Antworten**; behandelt „ottocast aibox“/USB-Port-„unlock“; keine Root-/CarPlay-Lösung.
- Ziel erreicht für diesen Durchgang: keine neue belegte Zugriffsmethode; BOLO bleibt Top-Lead. Einfachinstallations-Zielbild als `docs/ziel-einfache-installation.md` schriftlich fixiert.

## Nächste Prüfungen (offen)

1. BOLO-Bedeutung, genaue Schritte, Supportmatrix, Persistenz, Kosten, Quellen beim Forenposter/Thread klären.
2. Reddit-Kontakte (`u/alfiestutoring`, `u/its-tonyy`, `u/mrblahhh`) nach Gerätegleichheit, Pinout, Root-Passwort-Quelle und reproduzierbaren Schritten fragen.
3. Bench-EntryNav-1 mit passender HWEL/SWFL; DUB-E100-Test und Netzwerkmitschnitt; zuerst ohne Schreibzugriff.
4. Falls Zugang: Dump, ABI/glibc/Kernel, Apple-Chip/I²C, Display-/Audio-/Inputpfade messen; dann 40 HAL-Funktionen portieren.
5. Installer/Uninstaller/Recovery und Nutzerablauf erst nach erfolgreichen Bench-Tests.

## 2026-12-20 – Zielrunde 1 (Deep Research): Arbeitsplan und Vorbereitung

- Arbeitsnotiz mit Annahmen und 8 Teilfragen angelegt: `docs/forschungsplan-2026-12-20-runde.md`. Neu geprüft wird insbesondere die Besitzerangabe „EntryNav 1“ für einen F31 LCI 316d 2018 (EntryNav2/WAY-/NBT-EVO-Alternativen).
- Fünf parallele Rechercheaufträge (nur lesend): BOLO/DUB-E100; UART/Root/Dumps; Fahrzeug-/Headunit-Zuordnung; Portierung/Installer; Firmware/Community. Keine Schreibkonflikte; Ergebnisse werden nach Abschluss zusammengeführt.
- **Upstream `deathwalker80/entry-carplay` vollständig gesichert** (`references/upstream-entry-carplay/`, Commit `637722835c5cda204836dbd355da1f1bbc888946`, 18.138 Zeilen in `src/`, inkl. `hmiapp/` unter PolyForm-Noncommercial und upstream QNX-Dateien). Simon Rengglis `.gitmodules` referenziert dieses Repo; der ZIP-Snapshot von Simon enthielt das Submodul nicht. Lizenzhinweis in `references/README.md` ergänzt.
- **Read-only Bestandsaufnahme** `scripts/entrynav1-inventory.sh` + `scripts/README.md` angelegt. Sammelt nach Zugang Kernel/ABI, SoC/Device-Tree, Speicher/Mounts, Grafik, ALSA, Input/I²C, USB, passive Netzwerk-Sockets, Bibliotheken, Prozesse/Dienste, HMI-/Plugin-Pfade und Toolverfügbarkeit. Keine Schreib-/Flash-/Scan-Aktionen. `sh -n` OK; Smoke-Test auf macOS-Shell: Exit 0, 402 Zeilen, alle `/proc`/`/sys`-Pfade fehlten erwartungsgemäß. Ungetestet auf der echten Unit.
- `README.md`/`references/README.md` um die neuen Artefakte ergänzt.

## 2026-12-20 – Zielrunde 1 (Deep Research): Ergebnisse

Vollständiger Bericht mit Quellen/Unsicherheiten: [`runde-2026-12-20-ergebnisse.md`](runde-2026-12-20-ergebnisse.md).

- **Generation – kritischer Befund:** Für einen **2018 produzierten** F31 LCI 316d mit S606A ist EntryNav 1 (ROUTE) nach BMW-SIB B65 09 16, F31N-316d-B47-ETK (Basic GPS bis Jul'17, GPS2 ab Jul'17, S6CPA erst dort) und BimmerTech unwahrscheinlich; erwartet wird **EntryNav 2/EntryEvo (HU_ENTRYNAV2, WAY)**, bei S609A **NBT EVO (HU_NBT2, EVO)**. EntryNav 1 bleibt möglich bei Produktion vor Juli 2017/2018 zugelassen, Tausch-Unit oder Verwechslung. Read-only-Schnelltest: NAV → Option → „Navigation system Version“: ROUTE/WAY/EVO. **Vor weiterer EntryNav-1-Beschaffung klären.** (Primärquellen im Ergebnisbericht.)
- **BOLO:** Neue Suchindex-Belege: „V850 Bolo version“ neben „V850 App version“ (CarTech 125203, 27.11.2026) und pRoxxxDD in V850-Thread 97240 (4.4.2025): „BOLO/app“. → Bolo ist plausibel eine **V850-Firmwarekomponente**; EntryNav 1 (Tegra/Marelli) hat keinen belegten V850-/Bolo-Block. SSH-Erfolg auf EntryNav 1 via BOLO/DUB-E100 bleibt Einzelposten mit niedriger Konfidenz, keine unabhängige Meldung/Anleitung. CIC/CIC-MID-Quadlock-Pins betreffen weiterhin nicht EntryNav 1. Kontaktfragen an pRoxxxDD präzisiert.
- **Offizielle BMW-Updates:** `UPD07041/44/52.bin` jetzt erfolgreich geladen (2.775.040 / 11.100.160 / 9.164.800 Bytes; SHA-256 im Archiv). Manifeste: alle drei `targetECU=99` und jeder SWUP `<ECU address="99" name="EntryNav"/>`. **66 ELF-Objekte** statisch analysiert: alle ELF32 ARM EABI5, ARMv7-A, Cortex-A9, **VFPv3-D16, Hard-Float**, **kein NEON/Advanced SIMD**, Executables mit `/lib/ld-linux.so.3`, referenziert GLIBC 2.4/2.7 und GLIBCXX bis 3.4.14. Inhalt nur App-/Middleware-Payloads (Media/Connectivity/CEConn/HMI-Lizenz/Boot-Config), **kein Kernel/Bootloader/libc/Rootfs/Partitionslayout**, kein CarPlay-/iAP2-/AirPlay-Stack. Apple-Plugin/BMWiAP = iAP1-Lingos; Config `APPLE=YES`, `DRM_DEVICE=/dev/i2c-0`, `COMMAND_CHANNEL=hidraw`, `AUDIO_OUT=/dev/snd/pcmC0D1p` → I²C-/HID-basierter Apple-Auth-Softwarepfad, physischer Chip/Adresse/Bestückung weiter ungemessen. Updates nicht installiert/ausgeführt. Vollständige Belege unter `references/bmw-official-updates/upd07041-analysis/` (README, Manifeste, Configs, `analyze_updates.py`, Reports, Hashes).
- **UART:** Foren-Volltext (minif56.com 89173, Wayback 13.09.2026, Posts #30/#34/#35, 30.10.2021): Visual Boost 6,5″ **ohne Touch = EntryNav 1**, **mit Touch = EntryNav2/EntryEvo**. Reddit-Autor `u/alfiestutoring` (2016er F56, Visual Boost, kein Navi) nennt Touch-Status und Pinout nicht; Chance auf EntryNav 1 damit gestiegen, aber nicht bewiesen. UART 57.600 Baud / U-Boot init=/bin/sh / „Got shell root password“ bleibt unbelegt; ein Kommentar `[removed]`. Kein zweiter unabhängiger UART-/Root-Bericht. BOLO/SSH getrennt davon.
- **Hardware/Speicher:** Marelli „EN2“ = EntryNav laut Marelli-Konformitätsdokument (nur Index-Snippet); FCC-Spezifikation „BMW EntryNav – Head Unit EN2“ = Scribd „Manual para referencia EN2“ (145 S.) weiter nicht geladen. 512 MB NAND (EET 2020) vs. 32 GB Micron eMMC (CarTech 106111, Mai 2025) ungelöst. Kein öffentlicher UART-Pinout/Dump.
- **Portierung:** Upstream `entry-carplay` vollständig archiviert (18.138 Zeilen in `src/`, GPL-3.0-only; `hmiapp/` PolyForm Noncommercial). Protokollkern (iAP2, ACP, AirPlay, NCM, Crypto) nutzbar; EntryEvo-spezifisch: `cp_display_evo.c` (libxsvideo/IVA-HD/omapdrm/Wayland/LayerManager), `cp_alsa_evo.c` (Dirana-DSP), `cp_source_evo.c` (vMOST/CARPLAY-Routen), `cp_knob_evo.c` (FBlock 0xE5), `cp_touch_evo.c` (UDP 30567), `hmiapp`. Simons 40 HAL-Funktionen sind nur Host-Mock. Installer-Muster (Entry Plus, zukica, Jiraiya43, max-screen-nbt, CIC) setzen voraus: Root/SSH bzw. anderer HMI-Mechanismus; ein EntryNav-1-USB-Autoinstaller ist heute nicht begründbar. Read-only `scripts/entrynav1-inventory.sh` als nächstes Messwerkzeug angelegt.
- **Community:** Simon-Repo unverändert (Issue #1 offen, 0 Kommentare, 0 Forks); Tsherkin unverändert, neuer Fork `lucasdessy`/PR #1 nur CI. Keine neuen First-Gen-Repos/Root-Erfolge. `u/its-tonyy` behauptet weitgehendes Reverse Engineering, ohne ENET-Zugang; `u/mrblahhh` ohne BMW-Secret-Key keinen Flash. Keine Belege/Dateien veröffentlicht.
- **Offen:** Generation des konkreten Autos; Antwort pRoxxxDD/BOLO; UART-Pinout/Touchstatus/Root bei alfiestutoring; Hardwarechip/Adresse; Dump/Recovery; HAL-Implementierung; Installer. Kein Root, keine CarPlay-Lauffähigkeit, kein Installationsweg belegt.

## 2026-12-20 – Zielrunde 2: T9–T12

- **T9 Marelli/FCC-Spec:** `Technical_Specifications_EN2` Rev 1.00 (22.05.2015, 145 S.) über `r.jina.ai` geborgen; Text unter `references/fcc/` (SHA-256 im dortigen README). Belegt: nVIDIA ESoC3; 1 GB DDRII; **512 MB SLC Raw NAND (DB) + optional 16 GB Micron MTFC16GEK (NAV)** (erklärt Koexistenz, 32-GB-Thread bleibt Variante); **Apple Authentication-Chip in Basis-Tabelle**; optionaler UART nur für Log&Trace am **MPC5668/MAX3221E RS-232** (Fakra-Pins 11 RX/14 TX, Proposal-Stand) – kein Linux-UART; 3 USB-Host-Controller (USB1 Kunde Base, USB2 optional, USB3 NAD/Combox), 100-Mbit-Ethernet, SAF7741HV/Dirana II, Spartan-3E. RFQ-Stand, Figures fehlen im Text.
- **T10 Reddit r/MINI 1x094vg:** Post/Kommentare + Beispielbild gesichert (Bild nicht vom Autor, aber „identical display“); Autor: 2016er F56, Visual Boost, kein Navi, **Touchstatus und HWEL/SWFL nicht genannt**. Community-Zuordnung „Visual Boost ohne Touch=EntryNav1, mit Touch=EntryNav2“ bleibt unbelegte Einzelmeinung; UART-Hinweis nicht durch FCC-UART erklärt und weiter unbestätigt. Siehe `docs/runde-2026-12-20-nachtrag.md`, `images/reference-mini/`.
- **T11 BOLO-Gegenprobe:** 127 dekomprimierte Dateien (68,8 MB) aus UPD07041/44/52: **0 Treffer für `bolo`/`v850`**, ein Zufalls-`d70f` in Log-String; UART-Treffer nur in Code-/Lizenz-Kontext (plus `dmesg > /dev/ttyS0` in `earlystarter`). Kein V850-/Bolo-Block in den EntryNav-Anwendungspaketen; Hypothese BOLO=V850-Komponente wird für EntryNav1 weiter geschwächt (Bootloader nicht in Paketen, daher nicht absolut).
- **T12 EntryNav2-Fall:** Bei Kartenanzeige WAY/EVO ist die EntryNav-1-Bahn gegenstandslos. Für EntryNav2: `Entry Plus`/`entry-carplay` braucht bereits offenes Root-SSH; ohne WLAN-Port wired CarPlay beta, mit WLAN üblicher FSC-/Werk-CarPlay-Weg; NBT EVO eigener QNX-Weg. Details im Nachtrag; erst nach Generationcheck weiterverfolgen.
- **Bilder/Belege:** `references/fcc/` (Text + README), `references/reddit/1x094vg-…`, `images/reference-mini/visual-boost-display-identical-not-own.png`. `hardware.md`, `software-und-zugang.md`, `quellen.md`, `README.md` aktualisiert; alle neuen relativen Links geprüft.

## 2026-12-20 – Zielrunde 3: Debug-Jobs, FCC-Fotos, Apple-Auth

Vollbericht: [`runde-3-ergebnisse.md`](runde-3-ergebnisse.md); Methodik/Playbook: [`recherche-methodik-und-werkzeugprotokoll.md`](recherche-methodik-und-werkzeugprotokoll.md).

- **Debug-Jobs:** Öffentliche SGBD-Doku zu `entrynav.prg` gefunden (EdiabasX, Stand 06.02.2026). Beide `LINUX_DEBUG_FACILITIES`-Jobs dokumentiert: Status ohne Argument; Steuerung mit `0x00` AUS/`0x01` EIN; **keine SID/RID-/SecurityAccess-Angabe**. `31 03 28` ist formal ungültig (7F 31 13 erwartbar) und beweist nichts. EntryNav2-Debug-Routinen `A0B0/A0FC/A0FD` und `27 15/16` nicht übertragbar (NBT EVO: `A0B0` = Telnet aus). Nächster Schritt: argumentloser Status-Job auf Bench, Request/Response protokollieren; keine geratenen Frames.
- **FCC-Fotos:** 6-seitiges Exhibit Doc-ID 2678197 (PDF + 6 JPEGs) über Wayback-Snapshot der fcc.report-PDF geborgen (`curl --compressed` nötig), unter `references/fcc/photos/` mit README/Hashes. Bildbefunde: NXP SAF7741HV/125, 2× TEF7000HN, Pulse HX1188NL, Laufwerksplatine ST STA1050V7/ISSI IS42S16100F/Amtek AMS810FM; Logic Core mit Tegra/RAM/NAND/Apple-Chip unter Metallabdeckung nicht sichtbar; kein UART-/JTAG-Header. Frühere FCC-403 besteht für Direktzugriffe fort.
- **Apple-Auth statisch geklärt:** In `libBMWiAP` (UPD07041/44 identisch in relevanten Funktionen) `CAuthDevice` @ 0x42b20: `ioctl(fd, I2C_SLAVE=0x703, 0x10)`, `i2cRead`/`i2cWrite` mit `i2c_msg.addr=0x10`, `I2C_RDWR`; `/dev/i2c-0` kommt aus `DRM_DEVICE`-Config. HID-Teil `/dev/hidraw%d`. Damit ist ein zentraler HAL-Parameter belegt (7-Bit-Adresse 0x10, Pfad /dev/i2c-0), aber Hardware/Registerfolge noch offen. Vollanalyse: `docs/apple-auth-aus-elf.md`.
- **Meta:** Ausführliches Methodik-/Werkzeugprotokoll für andere Server erstellt: `docs/recherche-methodik-und-werkzeugprotokoll.md` (DSH-Toolnamen, JSON-Parameter, Archive/Reader-Fallbacks, Reddit-APIs, Codeload, ELF-Parsing, Subagenten-Prompts, Fehlerfallen, Chronik).

## 2026-12-20 – Zielrunde 4: SGBD-Doku, ACP-Portierbarkeit, Community

- **EdiabasX-`entrynav`-SGBD-Referenz** (105 Jobs) als HTML archiviert (948.664 Bytes, SHA-256 im `references/ediabasx/README.md`). Bestätigt die Debug-Jobs samt Argument 0=AUS/1=EIN; **keine SID/RID-/SecurityAccess- oder Request-Byte-Angabe**. Weitere Jobs (Master-Reset FADO/Tegra, ESOC-Reset, Trace-DLT, GPIO-Bootkonfiguration) ergeben keinen Shell-/SSH-Zugang. Nächster Schritt bleibt der argumentlose Status-Job auf Bench mit passendem PRG.
- **Apple-ACP:** Upstream `cp_acp.c` nutzt bereits `/dev/i2c-0`/7-Bit `0x10`, `I2C_SLAVE`/`I2C_RDWR`, liest Version/Zertifikat und unterstützt 2.0B/2.0C/3.0; EntryNav-1-`libBMWiAP` verwendet denselben Pfad/Adresswert (aus Config/ELF). Damit ist die Apple-Auth für die Portierung voraussichtlich **kein neuer HAL-Block**, sondern mit Zugriffsrechten/Version/Koexistenz am Bench zu prüfen. Nur statisch, nicht auf Hardware.
- **GitHub-Update:** entry-plus unverändert (Push 18.12.), entry-carplay nur neues Issue #3 „No directions in HUD“ (EntryNav2), Simon/Tsherkin unverändert; keine neue EntryNav-1-Root-/Installer-Meldung.
- Doku: `docs/runde-4-ergebnisse.md`; `docs/ziel-einfache-installation.md` um BOLO-Gegenprobe, UART-Spec, Apple-Adresse, Debug-Jobs aktualisiert.

## 2026-12-20 – Zielrunde 5: Teardown-Text, Bildgrenzen, Kontakt-/Bench-Vorbereitung

- EET-China-/Eefocus-Artikel „BMW 的 Head Unit 主机“ (14.06.2020) als Text über `r.jina.ai` gesichert: `references/eet/` (40.077 B + 64.795 B). Kernbehauptung: ID5 Entry Nav ~2015 mit nVIDIA ESOC3, 1 GB DDRII, 512 MB SLC NAND; ab Entry Nav EVO andere Plattform. FCC-Spec ergänzt 16 GB Managed NAND (NAV), womit sich die 512-MB-/eMMC-Beschreibungen als koexistierende Speicher erklären.
- Artikelbilder (u. a. `jMZJbm.png` = Mainboard vorn/hinten) weiter nicht ladbar: direkte Hosts Timeout/HTTP2, Wayback 404, wsrv/weserv Timeout, `r.jina.ai` auf Bild-URLs nur automatische Alt-Texte („Two separate pictures …“). Nichts erfunden; Bildlücke in `references/eet/README.md` und `images/README.md` festgehalten.
- ACP-/Bench-Vorbereitung in `docs/runde-5-ergebnisse.md`; konkrete, nicht versendete Kontaktvorlagen in `docs/kontaktvorlagen.md` (pRoxxxDD, u/alfiestutoring, u/its-tonyy, u/mrblahhh).
- Keine neuen Root-/SSH-/Installer-Belege. Der Auto-Generationstest (ROUTE/WAY/EVO) bleibt erste Priorität; BOLO-Kontakt und UART-/Touchstatus sind die nächsten externen Schritte.

## 2026-12-20 – Zielrunde 6: FCC-External-Photos und Quellenabschluss

- FCC-External-Photos (Doc-ID 2678196) über Wayback geborgen: 6-seitiges PDF (852 KB, SHA-256 im `references/fcc/photos/README.md`). Gehäuselabel „MAGNETI MARELLI / ENTRY NAV USA 5.1.1 / 129/14/EMC / Headunit MAGNET_1408“, Datum 18/11/2014; Rückseite mit Lüfter, Kühlrippen, FAKRA-Buchsen, großem Mehrfachstecker, kein USB-A-Port sichtbar. US-2014-Muster, nicht EU-2018-Zielauto; keine Tegra-/Apple-/Debug-Fakten.
- Wayback-CDX: nur Internal-2678197 und External-2678196 (und ein Test-Report-2678200) waren archiviert; User-Manual/Label/BOM/Spec-PDF fehlten. FCC-Metadatenseite listet Block diagram/Schematics/Operational description nur als „Metadata only“ – nicht öffentlich. Quelle für Root/HAL damit ausgeschöpft.
- Dokumente: `docs/runde-6-ergebnisse.md`, `references/fcc/photos/README.md` ergänzt. Kein neuer Root-/SSH-/Installer-Fortschritt; nächste Schritte bleiben Fahrzeug-Kartenversion, Kontaktaufnahmen, Bench-Messungen.

## 2026-12-20 – Bestätigung durch den Besitzer

- **Kartenversion `ROUTE`** am Fahrzeug genannt → **EntryNav 1 (`HU_ENTRYNAV`) bestätigt** (Besitzerangabe). Der EntryNav2/NBT-EVO-Zweig ist damit für dieses Fahrzeug erledigt und bleibt nur als Abgrenzung dokumentiert. Die ungewöhnliche Kombination mit Baujahr 2018 wird als mögliche frühere Produktion/getauschte Unit/abweichende Angabe geführt; `HWEL`/`SWFL`/I-Step werden noch read-only ausgelesen.
- Arbeitsfokus: (1) Root-/SSH-/Debug-Zugang (BOLO/Bolo, UART, Debug-Jobs), (2) Build-Target-Fix für den EntryNav-1-Mock (siehe `docs/runde-7-build-befund.md`: `/lib/ld-linux.so.3` statt `armhf`-Interpreter, NEON-/glibc-Guess), (3) Kontaktaufnahme zu Foren-/Reddit-Beteiligten, (4) Bench-Dump/Recovery/HAL.

## 2026-12-20 – Zielrunde 7/8: Build-Target-Befund und erneute Netzsuche

- **Build-Target-Befund** (`docs/runde-7-build-befund.md`): Der EntryNav-1-Mock von Simon Renggli setzt `arm-linux-gnueabihf.2.15`/`cortex_a9-neon`; `TESTING.md` nennt den Interpreter `/lib/ld-linux-armhf.so.3`, während alle 66 offiziellen EntryNav-1-ELFs `/lib/ld-linux.so.3` tragen. Außerdem fordern die offiziellen ELFs kein NEON (VFPv3-D16, Hard-Float) und referenzieren max. GLIBC_2.7. Vor einem Unit-Test sind Interpreter, NEON-Features und glibc-Ziel zu verifizieren/korrigieren. Kein Build möglich (kein `ziglang` installiert), nichts am Snapshot geändert.
- **Netzsuche Runde 8** (`docs/runde-8-netzsuche.md`): erneute Query-Serie via `advanced_search` (firecrawl/tavily/parallel, EN/DE/ZH/RU; Exa 429), GitHub-Issues/Repos-Suche, Arctic-Shift-Reddit-Aktualisierung, Suchindex zu CarTechnology 80075. **Kein neuer Treffer**: keine weitere Antwort auf BOLO/DUB-E100, keine EntryNav-1-SSH-Anleitung, keine neuen Reddit-/GitHub-Aktivitäten; nur bekannte EntryNav2/NBT-EVO-Angebote und D-Link-Produktseiten. Kein Root-/Dump-/Installer-Beleg.

## 2026-12-20 – Runde 9: Foren-Volltext durch PDF des Nutzers

- Nutzer stellte die PDF von CarTechnology-80075 Seite 2 bereit; archiviert unter `references/cartechnology-80075/` (PDF + Text + SHA-256). **Korrektur:** Der Satz zu CIC/CIC-MID-Quadlock-Pins stammt von `claw` (#15), nicht pRoxxxDD; pRoxxxDD sagt, es gehe um „system setup. In entrynav1 Linux btw.“
- **Neue Kernaussagen:** `bїшшёяSLO` (#17): EntryNav-1-Linux unterstützt nur zwei USB-Ethernet-Adapter – **D-Link DUB-E100** und **ASIX AX88772B**; an den **HU-USB-Port** anschließen; dann SSH möglich, vermutlich Passwort nötig. #19: Passwort unbekannt. #20: DES-crypt-Hash **`[REDACTED-ROOT-HASH]`** (Salt `/i`), vermeintlich zu langsam ohne gute GPU zu knacken. Datumskorrektur: pRoxxxDD-Antwort 15.12.2026 16:14, nicht 16.12.
- **Einordnung:** Stärkste bisherige Zugangsbeschreibung, aber weiterhin nur Forenbehauptung: kein erfolgreicher Login, keine IP/Port/Benutzer, keine BOLO-Definition, keine Anleitung. BOLO bleibt ungeklärt; V850-Hypothese nicht bestätigt.
- **Passwort-Hash:** Lokale Hashcat-8.1.0-Versuche (Apple M1 Pro, Mode 1500, ca. 17,3 MH/s): Top-10-Mio-Pwdb/Xato, RockYou (14,3 Mio), Best66-Regeln, Web2, domänenspezifische Varianten, 7-/8-stellige Ziffern, 6 Kleinbuchstaben und 8 Hex-Zeichen ohne Treffer; hashes.com 0 found; langsame Masken 6 Lower+Digits/7 Lower abgebrochen. **Nicht geknackt.** Keine Passwortversuche gegen SSH/Fahrzeug.
- Vollständige Doku: `docs/runde-9-volltext.md`; `software-und-zugang.md` Abschnitt 2 neu geschrieben; `quellen.md`, `README.md`, `ziel-einfache-installation.md` korrigiert/aktualisiert. Browser (Playwright Chromium) für CarTechnology getestet: Cloudflare blockt weiterhin; PDF des Nutzers war der Schlüssel.

## 2026-12-20 – Runde 10: Netzwerkparameter/Adapter/Hash-Aufwand

- **EntryNav-1-Firmware-Fund:** In UPD07044/52 `conn/Connectivity/Connectivity` (18.421.220 B) stehen `/fs/usb0/`, `127.0.0.1;160.48.199.99` sowie Ifconfig-/DhcpcOn-Strings. CIC-Analogie (klien.net 2014, CarTech 13732): DUB-E100 am CIC → HU `160.48.199.99/198.51.100.128`, Laptop `160.48.199.98`; CIC root alt `cic0803`/neu `Hm83stN`; beides gegen `[REDACTED-ROOT-HASH]` getestet = kein Treffer. EntryNav1-Netzwerkkonfiguration nicht direkt aus Update-Paketen ableitbar; Hypothese, kein Beleg. Dokument `docs/netzwerk-login-recherche.md`.
- **CIC-Revision:** klien-Autor bestätigt graue DUB-E100 Rev. B1; neuere schwarze funktionierten nicht. bї nennt für EntryNav1 DUB-E100/AX88772B ohne Revision; AX88772B (Chipsatz) ist die klarere Auto-Seiten-Anforderung, UGREEN USB-C-Gigabit (B07M8GSLQB) nur Laptop-Seite. Alte 10/100-Treiber im älteren Linux; moderne Gigabit-Chips (RTL8153/AX88179) wahrscheinlich nicht unterstützt.
- **Hash:** Zweck nur Klartext für SSH-Login; DES-crypt ignoriert Zeichen ab 9. Bei 17,3 MH/s auf M1 Pro: 8 Ziffern ~6 s, 8 Hex ~4 min, 8 Kleinbuchstaben ~3,4 h, 8 Lower+Digits ~45 h, 8 volles Alnum ~146 Tage; geliehene GPU 10–100× schneller. Kein Treffer in getesteten Listen/Masken; Hash nicht geknackt.
- **Testhypothese:** Laptop `160.48.199.98/25`, Gateway/HU `160.48.199.99`, SSH Port 22, User `root` (nur Testkandidaten, unbestätigt). Zuerst Link/ARP/DHCP-Pakete beobachten; keine Passwortfolgen am Auto.

## 2026-12-20 – Runde 11: Export-/Zugriffsliste und Abgleich nach Schlaf

- Nutzer fragt nach ehrlicher Abdeckung („ganze Internet“?) und Liste der geblockten Seiten zum Export. Antwort: **Nein, keine vollständige Internetabdeckung**; gezielte mehrsprachige Recherche mit 8 Subagenten, Suchindex-Fallbacks, Archiven, GitHub-API, r.jina.ai, Firmware-/ELF-Statik; Lücken dokumentiert.
- `docs/export-anfrage.md` angelegt: P0 (CarTech 80075 Seite 1; alle Posts/Profile von bї/pRoxxxDD; 111203, 97240, 125203, 13732, MHH CIC FTP), P1 (weitere CarTech-Threads, FCC-Anhänge/BOM/PDF mit Figuren, EET-Bilder-URLs, Reddit, Drive2), P2 (manuelle Google/Baidu/Yandex-Queries, grep.app). Enthält P0-Fragen (getesteter SSH-Login? IP/Port/User? BOLO? Herkunft/Passwort des Hashes? HWEL/SWFL?) und Exportanleitung.
- **Netzwerk-Fund:** In `conn/Connectivity/Connectivity` aus UPD07044/52 (18.421.220 B) stehen `/fs/usb0/`, `127.0.0.1;160.48.199.99`, Ifconfig-/DhcpcOn-Strings. CIC-Berichte (klien.net 2014, CarTech 13732, MHH) nennen DUB-E100/CIC-IP `160.48.199.99/198.51.100.128`, Laptop `.98`. Daraus Testhypothese für EntryNav 1: Auto `.99/25`, Laptop `.98/25`, Gateway `.99`, User `root`, Port 22 (SSH); **unbestätigt**. CIC-Passwörter `cic0803`/`Hm83stN` gegen den EntryNav-1-Hash getestet: kein Treffer.
- **Amazon-Abgleich:** B085X8BJMY = USB-A-Variante AX88772B (erste Wahl Auto-Seite); B0863YJB8W = USB-A-Variante ca. 19,58 € (Alternative); B085X89HXW = Type-C-Variante (passt nicht direkt); UGREEN B07M8GSLQB = Laptop-Seite. Details `docs/benoetigte-hardware.md`.

## 2026-12-20 – Exporter gelöscht, Safari-Steuerung erfolgreich getestet

- Nutzer wünschte Löschung des Cookie-/Exporter-Wegs („cookie fehler“) und Test, ob sein normaler Browser gesteuert werden kann. Entfernt: `export-sources.mjs`, `export-targets.json`, `scripts/node_modules`, `package*.json`, Export-Abschnitt in `scripts/README.md`, `references/user-exports/`, `.tools/research-browser-profile/`, `.tools/npm-cache/`; hängender Login-Prozess/Chrome beendet. Chromium-Runtime `.tools/ms-playwright` blieb für DSH-Browsertools.
- **CUA-Check:** `cua.getCapabilities()`: macOS, Accessibility true, ScreenRecording true, systemInput false, app-level keyboard available, session unlocked. Safari per `app.activate()` in Vordergrund geholt, Fenster/AX-Baum gelesen, neuer Tab per Cmd+T, URL per Cmd+L + typeText geladen.
- **Ergebnis:** `https://cartechnology.co.uk/showthread.php?tid=80075` lud in Safari **als Gast** (Login/Register-Links sichtbar) ohne Cloudflare-Block. Seite-1-AX-Baum (76.321 B) und lesbarer Text (6.412 B) gesichert unter `references/cartechnology-80075/page1-ax.txt` / `page1-visible-text.txt`.
- Inhalt: 2023er NBT-SSH-Diskussion, `clear_v850`-Job/L5-Key; **keine EntryNav-1-Prozedur**. Bestätigt pRoxxxDDs V850-Wortfeld, nicht EntryNav-1-Hardware. Seite 2 bleibt die bekannte PDF.
- Nach der Aktion wechselte der Nutzer zurück; Safari-Fenster liegt auf anderem Space. Der von uns geöffnete neue Tab bleibt vorerst offen (Safari ist auf der CarTech-Seite). Vor weiterer Safari-Steuerung Nutzer bestätigen/weiterhin erlauben; dann können die P0/P1-Seiten direkt über den echten Safari gelesen/gespeichert werden.

## 2026-12-20 – Runde 12: Safari-Feldzug (nach Nutzerfreigabe)

- Cookie-Profil-/Exporter-Weg gelöscht; danach CUA: Safari steuerbar (Accessibility). 41 Seiten/Treffer als `.ax.txt`, `.text.txt`, `.meta.json` in `references/safari-crawl/` gesichert; der geöffnete Tab per Cmd+W geschlossen, ursprünglicher OpenCode-Tab blieb.
- **Neue Primärbelege:** CarTech 80075 Seite 1 (NBT-2023, `clear_v850`, L5, keine EntryNav-Prozedur); pRoxxxDD 20.10.2025 in 111203-p2: EntryNav funktioniert nicht über ENET, braucht USB↔Ethernet DUB-E100 für SSH; 125203: „V850 Bolo version: 20051B“ (NBT EVO); EntryNav-Spec: V850/BOLO 0×, MPC5668 14×. 31757 Archiv: 06.10.2026 fragt RomeyRome nach SSH auf altem EntryNav – keine Antwort; 125088 (Nov 2026) keine Antwort. 123954: Vias' NOR-DebugMode-Tipp galt Enavevo, nicht EntryNav.
- **Reddit direkt:** 1x0q2k1: `alfiestutoring` habe Shell-Passwort aus **PSdZData** geknackt (UART/57.600-Baud-Bericht), ständen aber vor Port-22-Problem; „Got shell root password“; `_Blikje_Cola_` hat einen SSH-Hash ohne Bruteforce-Hardware. Kein Klartext veröffentlicht. 1ycdyte/1yj6161: its-tonyy hat (nach eigener Aussage) fast alles reversed engineered, aber keinen Zugang; Kindly_Tooth6678: EntryNav1-Root-SSH noch von niemandem gesehen. r/hardwarehacking-Crosspost: neue Antwort braucht ebenfalls SSH-Weg.
- **Weitere Volltexte:** MHH CIC-FTP (Root-Passwörter alt/neu, IP .99/25 – nur CIC); Drive2-Erfahrungen (Aftermarket-CarPlay-Box; Linux-Touchscreen; Navi-Retrofit); Bimmerfest/MiniF56 (ToolKit/EntryNav2-Aktivierung, kein ENET-Root); EET-Artikel; FCC-Spec-PDF 143 k Text. Kein neues öffentliches Passwort/SSH-Erfolg.
- **Nächster sinnvoller Schritt:** Reddit-DM an `alfiestutoring` (bzw. `its-tonyy`/`_Blikje_Cola_`) nur nach Nutzer-Go; fragen, ob der geknackte Shell-Root-Passwort-Klartext identisch mit `[REDACTED-ROOT-HASH]` ist, welcher Hash/Benutzer/Port und ob das Passwort auch für SSH über DUB-E100 gilt. Keine Nachricht wurde versendet, kein Posteingang gelesen.


## 2026-12-20 – Runde 13: Marelli-Geschwister, SMEG+, Giulia, LIVI/EntryNav2

- Nutzer lieferte LIVI, EntryNav2-CarPlay (1yihnux), EntryNav2-HUD (1yjzzaa) und bat um Vergleich mit anderen Magneti-Marelli-Geräten/SoC/Lockdown/RE-Fortschritt.
- **Herkunft:** Harman+Marelli 2010 für BMWs Entry-Level mit NVIDIA-SoC (Europa=Marelli, Asien=Harman); Wind River/Marelli 2011 GENIVI-Linux für BMW Entry/Mid; NVIDIA 2011 Tegra für BMW/MINI. **SMEG+** (PSA) = Marelli, MPC5121e/VxWorks 6.7; sehr tiefes RE, Update-Contract RSA-OAEP mit Privatexponent im Image→Re-Seal auf HW bestätigt. **SMEG+ iV2** = laut Forum i.MX6/VxWorks 6.9/U-Boot, Secure Boot aus (unverifiziert). **Giulia ETM** = Marelli GENIVI/Linux, Foren-HW-RE: ETMv2 Pins/JTAG, i.MX-Fuse blown, kein Rootbericht. Kein NVIDIA-Marelli-Geschwister mit besserem RE gefunden.
- **LIVI** = generischer CarPlay/AA-Stack (Rust/Slint; MFi Coprocessor/Cert-Import), kein Marelli/Root. **EntryNav2-CarPlay** nutzt LIVI-Kern, C++11, setzt Root-SSH voraus; **EntryNav2-HUD** ebenfalls. Nicht auf EN1 übertragbar.
- Dokument `docs/marelli-vergleich.md`; Bewertung: nur Prinzipien/Update-Audit übertragbar, kein Code. Nächste Kontakte: alfiestutoring/its-tonyy via Reddit (nicht gesendet), bїs Adaptertest.

## 2026-12-21 – Reddit-Post r/hardwarehacking 1ypowoe geprueft

- Nutzer verwies auf den eigenen Post `https://www.reddit.com/r/hardwarehacking/s/3GqdgD7stQ` (1ypowoe, 20.12.2026 20:59 UTC, u/MastodonParty9065). Direkter Abruf per curl/JSON blockiert (403); per Playwright/Chromium als DOM gelesen und in `references/reddit/1ypowoe-*` archiviert (5 Kommentare).
- Inhalt deckt die bekannten offenen Punkte ab: Root/SSH-Zugang, DUB-E100/AX88772B, BOLO, DES-Hash `[REDACTED-ROOT-HASH]`, SID/RID/SecurityAccess, Dump/Recovery, Boardfotos/Bootlog.
- Kommentare: NIDGE11 haelt 2018 fuer spaet fuer EntryNav/ROUTE und bezweifelt den MFi-I2C-Chip bei OG-EntryNav (Datei-Weg trotzdem moeglich), empfiehlt PSdZData/QEMU; Cosmic_Raymond fragt nach CarPlay-Option (Antwort: nein, MFi vorhanden, keine WLAN-Antenne).
- Keine neuen technischen Belege, Dateien oder Logins. Offen bleibt die im Thread erwaehnte Zusage eines Dritten, reverse-engineerte Dateien zu liefern.

## 2026-12-22 - Reddit 1ypowoe Update: NW-Agency-SSH-Lead, PSdZData-Root-Hinweis

- Nutzer verwies auf den aktualisierten Thread-Link (`https://www.reddit.com/r/hardwarehacking/s/M99UnntfYF`, gleicher Post 1ypowoe). Direkter Abruf per Chromium-DOM; 13 Kommentare (10 in Hauptansicht, 3 versteckt per Kommentar-Unterthread nachgeladen), archiviert in `references/reddit/1ypowoe-*`.
- **NW-Agency** (`nw-agency.de`, Produkt-ID 8520181481806, 40 EUR, VIN-basiertes Tool + Anleitung) bewirbt SSH-Port-Oeffnung fuer NBT, NBT Evo ID4-ID6, EntryNav und EntryEvo. Seite/JSON gespiegelt nach `references/nw-agency/` (direkter curl-Abruf HTTP 429, ueber r.jina.ai). Keine technischen Details (kein Port/User/Passwort, keine EntryNav-1-Abgrenzung).
- **OwnedDiesel** (22.12.2026 12:48 UTC): Anbieter habe per Nachricht gesagt, SSH auf EntryNav 1 funktioniere, sei aber nur bis zum Neustart offen; Tool erlaube unbegrenzte Versuche; er vermutet Root-Credentials beim Anbieter. Unverifizierte Drittaussage.
- **MastodonParty9065** (22.12.2026 13:04 UTC): Root-Credentials angeblich ueber PSdZData ermittelbar ("probably get root credentials ... pdsz data ... don't know how exactly"); Beispiele von einem Tester fuer heute angekuendigt. **OwnedDiesel** (13:25 UTC) hat einen Emulator mit CarPlay-UI-Tweaks und Testvideo laufen; **MastodonParty9065** (13:36 UTC) bittet per DM um Dateien und will "everything" open sourcen.
- Einordnung: neue kommerzielle Spur und ein PSdZData-Hinweis, beide unbestaetigt; keine neuen Hard-/Firmware-Fakten, kein Passwort/Login. Naechster Schritt: NW-Agency-JSON/Seite auf Generation und technischen Ablauf pruefen (keine Details oeffentlich), ggf. neutral nachfragen (EntryNav 1 vs EntryNav 2, benoetigte Hardware, Root-Credentials, VIN-Bindung, Reversibilitaet); PSdZData-Ansatz (analog alfiestutoring) im Projekt gegenpruefen.

## 2026-12-23 - PSdZData-Bereinigung und Root-/SSH-Befundkette

- PSdZData von 330 GB auf 113 GB reduziert: F-Serien F001/F010/F020/F025/F056 und E60-Dateien behalten, 119.544 Dateien / 234.040.698.520 Bytes geloescht; `mainseries`/`kiswb` nur noch F-Ordner; `mapping`/`security`/`extLibs` unveraendert. Details: `docs/psdzdata-bereinigung-2026-12-23.md`.
- Statische Root-/SSH-Kette aus EVFS/AFS belegt (Routine F028, setuid `debug_mode_manager`, udev `usbDLink0`, Debug-Firewall Port 22, sshd Passwort-Auth); `exploit/verify_chain.py`: 11/11 PASS. Root-Hash `[REDACTED-ROOT-HASH]` per GPU (GTX 1070) nicht geknackt; keine Live-Verifikation am Fahrzeug, kein Passwort-Klartext. Details: `docs/root-ssh-exploit-2026-12-23.md`.
- **MP3/TagLib/HMI (23.12.2026):** Opus-4.8-Hinweise geprueft. Produktions-TagLib `libtag.so.1.14.0` = TagLib 1.9.1 (nicht 1.11.1); `rebuildAggregateFrames`/CVE-2017-12678 fehlt in 1.9.1. Tracker 0.9.19/`libextract-mp3.so` nur im offiziellen UPD07041, nicht in der Produktions-AFS 130_026_001. HMI-Bilddecoder-Kandidat: `HmiMain3D` -> `libDevIL.so` 1.7.8 (libpng 1.4.3) mit Cover-Art-Handlern; Erreichbarkeit ueber APIC nicht verifiziert. Doku: `docs/mp3-taglib-hmi-2026-12-23.md`.

## 2026-12-23 - Kontaktunterlagen und Bavarian SSH Client

- **Kontakt (37 Dateien):** `references/contact-2026-12-23/`; F101 der Kontakt-HU = 130_008_003 (23 Eintraege), nicht 130_026_001. F028 = SID 0x31/RID F028, Tabelle ab 0xA3830, Eintrag 0xA3B90, Stop NULL. Referenz-Gateway 245C verlangt Session 0x60 + Security-Level 0x15 (sonst 0x7E). Maintenance-Initramfs: Telnet/ifdeb, kein sshd. UPD07032: A4A=Android, kein CarPlay-Stack. Einordnung: `docs/kontakt-2026-12-23-einordnung.md`.
- **Bavarian SSH Client:** Website + Linux-ELF + alle Client-Pakete nach `references/bavarian-ssh-client-2026-12-23/` gespiegelt; Hashes stimmen mit der Seite/`SHA256SUMS` ueberein. Rust-Tool (russh, `bavarian-hsfz`), Seite: ENET/HSFZ, SSH bis Neustart; `nbtagent`/NBTApps. Keine EntryNav-1-Zusage, kein F028-Request, keine Klartext-Credentials. Die frueher notierte "Bavarian = nur NBT" Einschaetzung bleibt: keine EntryNav-1-Bestaetigung.

## 2026-12-24 - Kontaktbehauptungen zu FLIC-PoC geprueft

- Kontakt (2 Nachrichten, spanisch/englisch) behauptet: FLIC-File per USB -> Decoder-Adressfehler -> OOB-Write -> Media-Prozess stirbt -> HU rebootet (nur DoS, kein Root). GOT-Redirect/gezielte Writes nur im Emulator; auf Hardware ASLR + NX + "keine Gadgets"; ueber USB kein ASLR-Kanal; Root von niemandem erreicht. Nichts davon ungeprueft uebernommen.
- Statisch belegt: `libgstflxdec.so` (GStreamer 0.10.31, SHA-256 `5c3b987b...`) in `media/lib/gstreamer-0.10`; `flx_decode_delta_fli` ohne Bounds-Check; Plugin registriert, Typefind `video/x-fli`, `libauxin-player` nutzt `filesrc`+`decodebin2`, geladen ueber `createMediaPlayer` aus `libauxin-generic`; Aufrufer `vmostMMP` (Service `User=root`, `WatchdogSec=30`, `OnFailure=msr-fake-action@`) und `vmostAuxInUSB` (`User=media`). Entspricht CVE-2016-9634/9635/9636/9807 (SA-2016-0002).
- Gegenpruefung: "keine Gadgets" falsch (320 in `libgstflxdec`, 9.846 in `vmostMMP`, 19.082 in `vmostAuxInUSB`); `.got` writable ohne RELRO, `vmostMMP` ET_EXEC (nicht PIE); NX-Merkmal GNU_STACK RW gesetzt; ASLR/NX-Laufzeit nicht gemessen; "Root unmoeglich" nicht bewiesen, nur kein PoC bekannt. Details: `docs/flic-dos-pruefung-2026-12-24.md`.

## 2026-12-24 - CVE-Liste Medien-/Systembibliotheken geprueft

- Kontakt lieferte CVE-Liste (expat, libarchive, flxdec, TagLib, matroska, libxml2, libpng, libexif, zlib, OpenSSL, pkexec) und bat um Push inkl. Pruefung. Statisch gegen AFS/EVFS 130_026_001 geprueft.
- Belegt betroffen: expat 2.0.1 (`libexpat.so.1.5.2`, SHA-256 `0a739644...`) bei CVE-2009-3720, 2015-1283, 2016-0718, 2016-4472, 2019-15903, 2022-40674; flxdec 0.10.31 (9634/9635/9636); libgstmatroska 0.10.31 (2022-1922, GStreamer-SA-2022-0002); TagLib 1.9.1 (`libtag.so.1.14.0`) Code-Muster zu 2018-11439; libxml2 2.7.7 (2011-3919, 2012-5134, 2015-8317, 2016-1834/-1838/-1839); libpng 1.2.50 (2015-8126); libexif 0.6.15/0.6.16 (2016-6328, 2018-20030, 2020-13112); OpenSSL 1.0.1c (Heartbleed 2014-0160, CCS 2014-0224); zlib 1.2.3 mit Vorbehalt (CVE-Texte nennen 1.2.8; inflateMark/crc32_big fehlen).
- **Nicht anwendbar auf libarchive 2.8.4:** CVE-2016-1541 (AppleDouble-Funktion erst ab 3.1.0), CVE-2016-4300 (7zip fehlt), CVE-2016-4302 (RAR, nicht CAB; RAR-Reader fehlt), CVE-2016-8687 (bsdtar 3.2.1, kein bsdtar im Image). libarchive 2.8.4 ist aber im Root-Agenten `kisuswagnt` gelinkt; Expat liefert nur dessen XAR-Reader.
- **Korrekturen:** CVE-2016-4302 ist RAR, nicht CAB. WPL geht in totem-pl-parser 2.32.6 an `totem_pl_parser_add_smil` (xine-XMLParser), nicht an libxml2; libxml2s XSPF/CXMLParser-Pfade sind Bluetooth/UPnP. libexif hat im Scan von 3.362 ELFs **keinen** DT_NEEDED-Nutzer.
- PwnKit CVE-2021-4034: `/usr/bin/pkexec` 0.97, FIS `104755` (setuid), `main` ohne argc<1-Pruefung, glibc 2.15 + gconv vorhanden; statischer Fingerabdruck, kein lokaler/usb-seitiger Weg belegt. Doku: `docs/cve-medien-bibliotheken-2026-12-24.md`.

## 2026-12-24 - Gesamtstand konsolidiert

- Abschlussbericht `docs/gesamtstand-2026-12-24.md`: Fahrzeug/Generation, eigene read-only ENET-Messung (130.026.001), F028-/SSH-Kette, USB-/ENET-Lage, FLIC- und MP4-Befunde, CVE-Pruefung, weitere Punkte, offene Punkte und ausdrueckliche Nicht-Behauptungen. In README verlinkt.
