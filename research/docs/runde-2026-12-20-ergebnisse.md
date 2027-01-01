# Rundenergebnis 20.12.2026 – Generation, BOLO, Firmware, UART, Portierung

Evidenzstufen: **primär/verifiziert** = Quelle selbst gelesen bzw. Datei gehasht und statisch ausgewertet; **Bericht** = Foren-/Besitzerangabe; **Snippet** = nur Suchindex, Vollseite blockiert; **Hypothese**.

## 1. Wichtigster Befund: Die EntryNav-1-Annahme für einen 2018er F31 316d ist fraglich

**Quellenbefund (primär/verifiziert):**

- BMW NA Service Information **B65 09 16** (02/2019), S. 13–20, gelesen als PDF-Text: „ENTRY – Head Unit Basic HU-B1 Entry Media or Entry Navigation by Magneti Marelli“ mit Karte **ROUTE** für **F30/F31 von 7/2014 bis 7/2017**. „Entry EVO / HU-B2“ (Alpine) folgt bei F30/F31 **ab 7/2017**. NBT EVO (`HU-H2`, EVO) liegt bei F31 als ID5 ab 7/2016, ID6 ab 3/2017. Quelle: https://static.nhtsa.gov/odi/tsbs/2018/MC-10154755-9999.pdf (über `r.jina.ai` gelesen).
- BMW-Teilekatalog-Spiegel **F31N/Europe/316d-B47**: „Head unit, basic with GPS“ (EntryNav) endet **Jul'17**; „Head unit, basic with GPS2“ beginnt **Jul'17**; Austauschteil „Exch. Headunit Basis navigation 2“. Erst die GPS2-Seite filtert **S6CPA Preparation Apple CarPlay**. Quellen: https://www.bmwfans.info/parts-catalog/F31N/Europe/316d-B47/browse/audio_navigation_electronic_systems/head_unit_basic_with_gps und `…/head_unit_basic_with_gps2` (beide gelesen).
- BimmerTech (20.10.2020): EntryNav für F30/F31 11/2014–02/2017, EntryNav Evo ab 03/2017; **ROUTE = EntryNav**, **WAY = EntryNav Evo**.
- Besitzer-Gegencheck (Bericht): F30 316d, Produktion 12/2017, S606, 6,5″ ohne Touch, iDrive-Controller, laut Besitzer `HU_ENTRYNAV2`/EntryNav2 (Reddit r/F30 `1luku9h`, 08.07.2025).

**Bewertung:** Die Umstellung für den F31 316d erfolgte laut ETK im **Juli 2017** (NA-SIB Juli 2017; BimmerTech nennt EU März 2017 für andere Länder/Modelle). Ein **2018 produzierter** F31 LCI 316d mit Geschäftsnavigation hat daher sehr wahrscheinlich **EntryNav 2/EntryEvo (`HU_ENTRYNAV2`, Maps WAY)**, mit Professional Navigation **NBT EVO (`HU-NBT2`, EVO)**. EntryNav 1 bleibt denkbar, wenn das Auto **2017 vor der Umstellung gebaut** und erst 2018 zugelassen wurde, wenn eine **ältere Headunit getauscht** wurde oder wenn eine **Verwechslung** (z. B. `HU_ENTRYNAV2` als `HU_ENTRYNAV` gelesen) vorliegt. Das ist am Fahrzeug in Minuten read-only prüfbar.

**Schnellster Check ohne Werkzeug:** Zündung an → **NAV** → **Options-Taste** → ganz unten **„Navigation system Version“** (auch: Navigation → Einstellungen → Navigationssystem-Version). Anzeige: `… ROUTE …` = EntryNav 1, `… WAY …` = EntryNav 2/EntryEvo, `… EVO …` = NBT EVO. Kein Navi/Menü: als Nächstes FA/SVT read-only lesen.

**Wenn E-Sys/ISTA read-only verfügbar:** exakte ECU-Typschlüssel `HU_ENTRYNAV` vs. `HU_ENTRYNAV2` vs. `HU_NBT2`, FA-Optionen **S606A** (Business Navigation) / **S609A** (Professional Navigation) / **S6CPA** (Prep CarPlay), SVT mit `HWEL`, `BTLD`, `SWFL`, `CAFD`, I-Step; Produktionsdatum und VIN. Nichts codieren/schreiben. **Konsequenz:** Bei `HU_ENTRYNAV2` ist die EntryNav-1-Forschung die falsche Baustelle; dann sind `entry-carplay`, `EntryNav2-CarPlay`, `EntryPlus`, `Jiraiya43` und SSH-Aktivierung über ENET/Feature-/FSC-Weg die relevante, deutlich einfachere Familie. Bei NBT EVO: QNX/ID5/ID6-Weg. Das wird in diesem Projekt nicht mit EntryNav-1-Mitteln vermischt.

## 2. BOLO – wahrscheinlich V850-Firmwarebegriff, EntryNav-1-Bezug unbelegt

> **Korrektur 20.12.2026 (später):** Der vollständige Thread (PDF vom Nutzer) zeigt: Der Satz zu CIC/CIC-MID-Quadlock-Pins stammt von `claw`, nicht pRoxxxDD. `bїшшёяSLO` nennt zwei unterstützte USB-Ethernet-Adapter (DUB-E100, ASIX AX88772B), Anschluss am HU-USB-Port, SSH, Passwort nötig; später postet er den DES-Hash `[REDACTED-ROOT-HASH]`. Der Lead ist damit konkreter; „BOLO“ bleibt ungeklärt. Aktueller Stand: [software-und-zugang.md](software-und-zugang.md#2-der-ssh-lead-bolo--usb-ethernet-dub-e100-oder-ax8872b), Volltext unter `references/cartechnology-80075/`. Die folgenden Absätze sind der ältere, teils überholte Stand.

- **Neue Belege (Snippet):** CarTechnology-Thread **125203** (27.11.2026) listet eine NBT-EVO-Unit mit „V850 **Bolo** version: 20051B / V850 App version: 20051B“. `pRoxxxDD` schreibt in Thread **97240** (04.04.2025, V850 D70F3366GJ/CIC-Dumps): „… it includes a **BOLO/app** … erase and write segments with programmer …“. Weitere CIC-Zitate sprechen von „app/bolo“. → **Bolo=V850-Firmwarekomponente** (mittel–hoch), nicht öffentlicher Toolname. Ob „Bootloader“ wörtlich zutrifft, ist offen.
- **Für EntryNav 1:** Keine Quelle zeigt einen V850-/Bolo-Block auf der Tegra/Marelli-Einheit. pRoxxxDD nutzt den Begriff nachweisbar im V850-/CIC-Umfeld. Sein Satz „It's already open in BOLO, but like in CIC, you need DUB-E100“ ist daher entweder ungenau/auf falscher Annahme gebaut, meint einen anderen Zustand, oder EntryNav 1 hätte einen bislang unbekannten Bolo-Block. **SSH-Erfolg auf EntryNav 1: niedrige Konfidenz, Einzelposten.** Keine unabhängige Erfolgsmeldung, keine IP, kein Port, kein Login, keine Anleitung.
- Der Zusatz „On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock“ betrifft ausdrücklich CIC/CIC-MID, nicht EntryNav 1. Der alte Oktober-2025-Post desselben Users bleibt die zweite Quelle für DUB-E100 an EntryNav („doesn't work over Enet cable, wants USB<->Ethernet … for SSH“).
- **Konsequenz:** Vor einer Beschaffung von DUB-E100 oder Bench-Unit gezielt `pRoxxxDD` fragen: (1) Was heißt „in BOLO“? (2) Hat EntryNav 1 einen Bolo/V850-Block? (3) konkrete HWEL/SWFL, USB-Port, IP/Ports/Login, Persistenz. Die Suchindex-Reste und fehlende Antwort von `bїшшёяSLO` bleiben offen.

## 3. Offizielle BMW-Updatepakete – primär verifiziert und archiviert

Die Binaries liegen unter [`references/bmw-official-updates/upd07041-analysis/`](../references/bmw-official-updates/upd07041-analysis/) (SHA-256 selbst geprüft):

| Paket | Bytes | SHA-256 |
|---|---:|---|
| UPD07041.bin | 2.775.040 | `6669a51c8b75cb50d42256cf23735f11f8bafbd115a991d7116cf19b95a2a693` |
| UPD07044.bin | 11.100.160 | `15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a` |
| UPD07052.bin | 9.164.800 | `a1469047115a455a18d19bbfc04a7ac538f24f24f173efb83afb770b157c915f` |

Quelle: `https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/<VERSION>.bin` (Abruf 20.12.2026; zuvor war der Host aus der Shell nicht erreichbar, jetzt erfolgreich; Arbeitsanalyse in `upd07041-analysis/`, Skript `analyze_updates.py`; Logs `upd-package-summary.txt`, `upd-elf-summary.txt`, `upd-elf-analysis.csv`, `upd-string-hits.txt`, extrahierte Manifeste/Configs unter `manifests/`/`conf/`).

**Manifeste:** Alle drei Pakete sind SWIP-Container mit äußerem GNU-Tar; `<sweHeader CreatedBy="MM">`, `targetECU=99`, und **jede** SWUP trägt `<ECU address="99" name="EntryNav"/>`. (UPD07041: „Software Update 10/2018“, 2018-10-11; UPD07044: 12/2018, 2018-12-12; UPD07052: 03/2019, 2019-03-18.) Das ist also ein BMW-seitig für **ECU `EntryNav`** gepacktes Update. Die BMW-Readmes nennen es „Software Update for External Devices – Multimedia and Telephone“; technisch ist es ein App-Middleware-Update **auf der Headunit**, aber **kein Betriebssystem-/Kernel-/Rootfs-Image**: keine Kernel-, Bootloader-, libc-, Rootfs-/Partitionstabellen-Funde in den Paketmitgliedern (OS-Marker-Scan: NONE).

**UPD07041-Inhalt (Auszug):** Multimedia (`vmostAuxInUSB`, `vmostMMP`, Tracker/TagLib/MP3-Extraktion), Connectivity (`libphoneservice.so`, `libdsiservice.so`, `libdmlservice.so`, `WL_EntryNav_Conn_17505A`), CEConn (`ceconn`, `libApple_plugin.so.0.0.1`, `libBMWiAP.so.0.0.1`, `libAndroid_plugin`, `libMtp_plugin`, `libMassStorage_plugin`, `libDummy_plugin`, `custom.conf`, `platform.conf`), HMI-Lizenzdatei, Boot-Konfiguration (`earlystarter`, systemd-Units, `post_inst.scr`). Zielpfade u. a. `/opt/media`, `/opt/conn`, `/opt/ceconn`, `/opt/hmi`; `post_inst.scr` arbeitet in `/aufs/kisu/install_area/`. **FIS-Integritäts-DBs** (`.xml`) listen Zielpfade, Rechte, Owner; Signaturen RSA-SHA256/SHA1 laut SWIP/FIS-Struktur.

**ELF/ABI (alle 66 ELF-Objekte aus drei Paketen statisch geparst):**

- **66/66:** ELF32 Little-Endian, `EM_ARM`, **EABI5**, `e_flags=0x05000002`; **ARMv7-A**, CPU-Attribut **Cortex-A9**, **VFPv3-D16**, **Hard-Float (`Tag_ABI_VFP_args=1`)**; keine Advanced-SIMD-Anforderung (Tag 12 unset). Kein Objekt braucht mehr als `GLIBC_2.7`; UPD07041 nur `GLIBC_2.4`; zwei `Connectivity`-Binaries (UPD07044/52) referenzieren `GLIBC_2.7`. Compiler-Comments u. a. crosstool-NG 1.16.0, GCC 4.5.3 (2011). 4/13/2 Executables in 41/44/52 mit Interpreter `/lib/ld-linux.so.3`.
- **Apple/Devices:** `ceconn` Config: `APPLE=YES`, `APPLE_PATH=/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so`, **`DRM_DEVICE=/dev/i2c-0`**, `AUDIO_OUT=/dev/snd/pcmC0D1p`, `COMMAND_CHANNEL=hidraw`, USB-Pfade `tegra-ehci.0/usb1` (KDZ) und `tegra-ehci.2/usb2` (SIA). `libBMWiAP` enthält `CAuthDevice::i2cRead/i2cWrite`, „Opened I2C DRM device“, `/dev/hidraw%d`; `libApple_plugin` initialisiert Apple-DRM-Auth (`PostAuthInit`, `StartAuth`). Das belegt einen **I²C-/HID-basierten Apple-Authentifizierungs-Softwarepfad** mit `/dev/i2c-0` für den iAP1-/iPod-Pfad; **physischer Chip, Bestückung und konkrete I²C-Adresse sind damit nicht gemessen** und aus den Strings nicht ablesbar. **Kein CarPlay/iAP2/AirPlay:** Strings `CarPlay`/`carplay`/AirPlay in UPD07041: 0; `libApple_plugin` exportiert iAP1-Lingos (SimpleRemote, DigitalAudio, DisplayRemote, Storage…). CarPlay-Protokollkern und iAP2 fehlen in diesen Paketen. Die Paket-Metadaten sagen nichts über die Video-Decoder-/HMI-Pfade (H.264/X11/EGL/OpenMAX) oder Root-Zugang.

**Konsequenz:** Wir haben jetzt harte ABI- und Apple-Auth-/USB-Hinweise für EntryNav 1 aus offiziellen Paketen; das ist wertvoll für die HAL. Es ist **kein Installationsweg** und **kein komplettes Gerätebackup**. (Die alte Annahme, es handle sich nur um „externe Geräte“, ist damit präzisiert: Paket zielt auf ECU `EntryNav`, ändert aber nur App-/Middlewareschichten.)

## 4. UART/Visual Boost/Root

- **Visual Boost ohne Touch = EntryNav (1. Gen.), mit Touch = EntryNav2/EntryEvo**: Foren-Volltext minif56.com Thread 89173 (#30/#34/#35, 30.10.2021; Wayback-Snapshot), `sb2002`: „if you have visual boost without a touchscreen, you have an entrynav headunit … the original entrynav cannot [CarPlay]“. Der Reddit-Autor `u/alfiestutoring` (2016er F56, kein Navi, „Visual Boost“) gibt **Touch-Status/Pinout/Foto nicht an**; damit ist seine Unit **wahrscheinlich EntryNav 1, aber unbewiesen**. Sein UART-Bericht (U-Boot `init=/bin/sh`, COM **57.600 Baud**, Passwort/Hash, Update „Got shell root password“, Kommentar `[removed]`) bleibt **unbelegt**; es gibt keinen zweiten unabhängigen Bericht und keine Details. Falls die Unit keinen Touch hat, ist das der direkteste konkrete Root-Lead; sonst (Touch/EntryNav2) nicht übertragbar. **Nächste Aktion:** `u/alfiestutoring` nach Foto/HWEL/SWFL, Touchstatus, UART-Pads, Bootlog, Root-Weg fragen.
- **Kein öffentlicher UART-Pinout/Dump** für EntryNav 1 gefunden. `CarTechnology #123954` NOR-DebugMode war ausdrücklich **Enavevo/EntryEvo**. `#106111` (32-GB-Micron-eMMC) vs. EET-China-Board (1 GB DDRII + 512 MB SLC NAND) bleibt als Varianten-/Quellenwiderspruch offen.
- **BOLO-getrennt:** Bolo/V850 passt nicht zum Tegra-EntryNav1-Bild; siehe Abschnitt 2.

## 5. Portierung/Installer – was der Code wirklich hergibt

- **Upstream `entry-carplay`** (vollständig gesichert unter [`references/upstream-entry-carplay/`](../references/upstream-entry-carplay/), Commit `6377228…`, 18.138 Zeilen in `src/`): AirPlay/iAP2/A2I/NCM/ACP/Crypto/BPlists sind überwiegend Protokollkern. **Nicht übertragbar** sind `cp_display_evo.c` (libxsvideo/IVA-HD/omapdrm/Wayland/LayerManager), `cp_alsa_evo.c` (Dirana-DSP), `cp_source_evo.c` (vMOST/CARPLAY-Audioquellen), `cp_knob_evo.c` (vMOST FBlock 0xE5), `cp_touch_evo.c` (Touchscreen via UDP 30567), `hmiapp/` (EntryEvo-HMI-Plugin, zusätzlich **PolyForm Noncommercial 1.0.0**, nicht in GPL-Kern mischen). `cp_usb_linux.c` ist generischer Linux-usbfs-Transport, aber für EntryNav1 ungetestet; `cp_screen.c` endet in EntryEvo-/NBT-Ausgabepfaden; `cp_audio.c`/`cp_mic.c` mischen NBT-A2I-, FIFO- und ALSA-Backends.
- **Simons 40 HAL-Funktionen** (7 Display, 13 Audio, 10 Routing/Source, 10 Knob/Touch) existieren nur als Host-Mock; sie sind kein Nachweis für ALSA, Auflösung `1280x480`, HMI-Fokus oder Decoder. Der Mock verdrahtet aber die Kernobjekte (inkl. `cp_acp.c`, `cp_usb_linux.c`, `cp_panel.c`) und setzt damit die offenen Hardwarefragen präzise: ABI/Loader, USB-Host/usbfs/udev, Apple-Chip-Bus/Adresse, Display-/Video- und Audio-/Fokuspfade, iDrive-/Lenkrad-/Touch-Input, Schreibbarkeit/Persistenz/Recovery.
- **Installer-Vorbilder:** Entry Plus (Windows-Wizard über ENET, setzt aber offenes Root-SSH voraus; EntryNav1 ausdrücklich abgelehnt); zukica (SCP-Shell + `install.sh`/`uninstall.sh` für EntryNav2); Jiraiya43 (signierte USB-Updates ab hs. Version, setzt installierte HMI-App voraus); `max-screen-nbt` (Ein-Klick-Tool für NBT, von CIC-USB-Installer inspiriert); CIC (`bmw-cic-mmi`) mit Auto-Installation per FAT32-Stick, aber CIC/QNX/HmiMain/`REMOTE_HMI`. **Für EntryNav1 fehlt der erste ausführbare Code-/Installationspfad**: Root/SSH/Boot-Konsole und ein von der Unit ausführbarer Installer/HMI-Start. Ein „einfacher“ Desktop-Wizard (Fingerprint → Backup/SHA-256 → Trockenlauf → atomare Dateisetzung → Readback → HMI-/Audio-/USB-Test → Rollback) ist erst nach reproduzierbarem Zugang begründbar. Der BOLO-/DUB-E100-Lead bleibt der Hebel; ein USB-Autoinstaller ist heute nicht belegbar.

## 6. Community-Lage (20.12.2026, ~03:30 UTC)

- SimonRenggli1/entrynav1-carplay: unverändert `65d494a…`; Issue #1 offen, 0 Kommentare, **0 Forks**; keine neuen PRs/Branches.
- Tsherkin/bmw-entrynav-android-auto: unverändert `64bf0cf…`; neuer Fork `lucasdessy/…`, offener PR #1 nur CI (synthetischer Offline-Testlauf, keine Fahrzeug-/Firmware-/Root-Funktion).
- GitHub-Suche: keine weiteren First-Gen-Repos/Erfolgsmeldungen; alle neuen Repos betreffen EntryNav2/EntryEvo/NBT EVO/MGU.
- `u/its-tonyy` (r/CarHacking 1ycdyte, 4.12.2026) sagt, er habe „almost all the system reversed engineering“, aber ohne ENET-Zugang; `u/mrblahhh` spricht von Flash-Blocker durch BMW-Secret-Key; keine Dateien/Methode veröffentlicht. `Kindly_Tooth6678` (EntryNav2-Entwickler): EntryNav1-Root-SSH sei ein anderes Verfahren, noch von niemandem gesehen.

## 7. Konsequenzen für die nächste Runde (Priorität)

1. **Generation sofort verifizieren:** am Zielauto `NAV → Option → Navigation system Version` ablesen (ROUTE/WAY/EVO) und FA/SVT/Produktionsdatum read-only sichern. Bei WAY/EVO: EntryNav-1-Projekt pausieren und passendes EntryNav2-/NBT-EVO-Verfahren wählen. Wenn ROUTE: EntryNav 1 bestätigt, mit den neuen Firmware-Fakten weiter.
2. **EntryNav1-Zugang:** `pRoxxxDD` zu BOLO/V850, EntryNav1-Tauglichkeit, DUB-E100-Port/Login befragen; `u/alfiestutoring` zum UART-Hinweis (gemeinsam mit Touch-Status/Fotos/HWEL/SWFL); `u/its-tonyy` nach seinen Reverse-Engineering-Artefakten/Secret-Key-Blocker fragen. Keine Kauf-/Schreibaktion ohne diese Antworten.
3. **Bench-/Backup-Plan:** separate EntryNav-1-Einheit mit gleicher HWEL/SWFL; read-only `scripts/entrynav1-inventory.sh`; vor Schreibzugriff vollständiger Dump + getesteter Restore.
4. **HAL-Portierung:** mit den nun belegten ABI-Fakten (ARMv7-A, EABI5, VFPv3-D16 hard-float, `/lib/ld-linux.so.3`, glibc ≥2.4) und Apple-Pfad `/dev/i2c-0`/`/dev/hidraw*` planen; EntryEvo-spezifische Module (`cp_*_evo.c`, `hmiapp`) durch EntryNav1-spezifische Implementierungen ersetzen; Upstream-Protokollkern GPL-konform nutzen, `hmiapp` wegen PolyForm-Noncommercial getrennt halten.
5. **Offene Primärquellen:** FCC-/Marelli-Spezifikation `Technical_Specifications_EN2` (`RX2EN2`) und Fotos (UART/Debug-Pins, Speicher, SoC); vollständige UPD07041/44/52-Metadaten sind jetzt da. Keine Belege für Root/BOLO auch in diesen Paketen.

## 8. Verbleibende Unsicherheiten

- Keine physische Prüfung des Zielautos; EntryNav 1 ist nur dann gesichert, wenn `ROUTE`/`HU_ENTRYNAV`/Produktionsdatum passen. Ein „2018er“ kann ein 2017 gebautes Fahrzeug sein (dann EntryNav 1 möglich); ein 2018 gebauter 316d hat nach Quellenlage EntryNav 2/NBT EVO.
- BOLO ist als V850-Komponente nur snippet-belegt; die EntryNav-1-Anwendbarkeit ist nicht nur unbelegt, sondern nach Hardwarebild unwahrscheinlich.
- UART/57.600 Baud/Root-Passwort stammen aus einer einzigen Reddit-Behauptung ohne Details/Foto/Log; die Zugehörigkeit der Visual-Boost-Unit bleibt offen (Touch-Status).
- ELF-/ABI-Analyse stammt aus Updatepaketen, nicht aus einem Dump der eingebauten Unit; Float-ABI/Glibc sind für die Paket-ELFs bewiesen, nicht für zwingend jedes installierte Programm.
- Updatepaket heruntergeladen/ausgewertet, **nicht installiert, nicht ausgeführt**; der behauptete Root-/Update-Mechanismus bleibt unberührt.
