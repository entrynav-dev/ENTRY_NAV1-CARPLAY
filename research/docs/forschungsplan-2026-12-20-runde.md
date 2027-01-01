# Arbeitsnotiz / Forschungsplan – Runde 2026-12-20 (Deep Research)

## Annahmen und Auftrag

- Auftrag: EntryNav 1 CarPlay so vorbereiten, dass es für Nutzer möglichst einfach installierbar ist; alle Erkenntnisse im Projekt archivieren.
- Besitzerangabe: F31 LCI 316d (2018) mit **EntryNav 1**. Diese Annahme wird in Teilfrage 1 ausdrücklich geprüft (Baujahr-/Systemzuordnung), nicht stillschweigend übernommen.
- Bereits belegt: zwei EntryNav-1-Forschungen (`entrynav1-carplay`, `bmw-entrynav-android-auto`) ohne Zugang/Installer; EntryNav2/NBT-EVO-Projekte out of scope; kein Werk-CarPlay für EntryNav 1.
- Top-Lead: CarTechnology-Thread 80075, `pRoxxxDD`: „It's already open in BOLO, but like in CIC, you need DUB-E100.“ BOLO ungeklärt. Weitere Snippets betreffen CIC/CIC-MID direkt an Quadlock-Pins.
- Zweitrangige Leads: UART/57.600 Baud/Root-Passwort-Behauptung in r/CarHacking (Gerät evtl. Visual Boost/BIS, Gleichheit mit EntryNav 1 unklar); `u/its-tonyy` EntryNav-1-Forschung ohne ENET-Zugang; RCM/CVE-2018-6242 als Bench-Kandidat.

## Teilfragen (nicht überlappend)

1. **Fahrzeugzuordnung:** Kann ein F31 LCI 316d von 2018 tatsächlich `HU_ENTRYNAV` (EntryNav 1, ROUTE) haben – oder ist eher `HU_ENTRYNAV2`/EntryEvo (WAY) bzw. NBT EVO zu erwarten? Welche Optionen/Teilenummern/Softwarenamen identifizieren es read-only eindeutig?
2. **BOLO:** Was ist BOLO (Tool/Dienst/Modus), wer nutzt es, welche unterstützten Units, welche Voraussetzungen, Kosten, Persistenz? Belege für EntryNav 1 exklusiv bzw. Widersprüche.
3. **DUB-E100-Sequenz:** Wie würde der SSH-Zugriff auf EntryNav 1 per DUB-E100/UBS-Ethernet physisch und logisch ablaufen (Port, IP, Login, Tool)? Was ist von CIC/CIC-MID auf EntryNav 1 übertragbar, was nicht? Welche Adapter-Revision/chipsätze sind belegt?
4. **UART/Root/Passwort:** Gibt es belastbare öffentliche Belege für UART-/Seriellzugang auf EntryNav 1 (Pinout, Baudrate, Login, Root-Passwort, Bootloader-Hooks)? Ist die Visual-Boost-/F56-Behauptung dem EntryNav 1 zuzuordnen oder einem BIS/Radio-Boost-System?
5. **Dumps/Hardware:** Was ist öffentlich über Dumps, eMMC-/NAND-Varianten, SoC-Revision, Apple-Chip, Board-Fotos und FCC-Dokumente von EntryNav 1 bekannt? Primärquellen/Reparaturthreads/Teardown.
6. **Firmware/ABI:** Welche belastbaren Fakten zu EntryNav-1-Firmware/Update-Paketen (32-Bit-ARM, Kernel, libc, Float-ABI, Apple-Bibliotheken, Paketgrenzen) gibt es; sind vollständige Images oder nur Multimedia-Updates öffentlich?
7. **Software & Einfachinstallation:** Welche Teile von `entry-carplay`/`entrynav1-carplay` sind für EntryNav 1 portierbar, welche sind EntryEvo-spezifisch? Welche Installer-UX/Recovery von EntryNav2/NBT/CIC ist als Vorbild nutzbar, was fehlt für einen Ein-Klick-/Nutzer-Installer?
8. **Aktuelle Community-Lage/Kontakte:** Neue Commits/Forks/Issues, Foren-/Reddit-Aktivität, belastbare Ansprechpartner, nächste Bench-Tests; keine erfundenen Zugänge.

## Methoden

- Mehrsprachig (EN, ZH, DE; zusätzlich RU/TR soweit nötig), Primärquellen bevorzugt (GitHub, Forenposts, FCC, BMW-Dokumente, Archiv-APIs).
- Foren, die Cloudflare blocken, nur über Suchindex/Archive zitieren und das kennzeichnen.
- Subagenten liefern Evidenzbriefs mit URLs, Datum, Zitaten, Unsicherheiten; Lead prüft/führt zusammen.
- Keine Schreibzugriffe an Hardware; keine erfundenen Befunde. Widersprüche und „nicht geklärt“ explizit archivieren.

## Status-Tracking

Siehe `todo_write` in der Session; Ergebnisse werden in `docs/` und `references/` ergänzt und im `forschungsprotokoll.md` protokolliert.

## Nachtrag – Zielrunde 2 (2026-12-20, ~03:35–)

Die Generation des konkreten Autos ist noch nicht bestätigt. Deshalb vier unabhängige, nicht überlappende Prüfungen:
- **T9 FCC/Marelli-Primärquelle:** `Technical_Specifications_EN2` (RX2EN2, 145 S.) über Reader/Spiegel laden; auf UART-/Debug-Header, Tegra-Generation, Speicher, Apple-Chip prüfen.
- **T10 Reddit-Identität:** Post/Kommentare `r/MINI 1x094vg` lesen (Touchscreen? Foto? ETK-Teil?), um die UART-Relevanz für EntryNav 1 zu klären.
- **T11 BOLO in EntryNav-Firmware:** alle Member von UPD07041/44/52 nach `bolo`/`V850` durchsuchen. Kein Treffer = starkes Gegenargument zur V850-Bolo-Hypothese für EntryNav 1.
- **T12 EntryNav2-Fall:** Falls Kartenanzeige WAY/EVO ergibt, welcher konkrete einfache Installationsweg (EntryNav2/EntryEvo ab 2018) ist belegt, welche Optionen (S6CPA, WLAN-Port, Entry Plus/entry-carplay/SSH) gelten? Kurz halten; keine EntryNav-1-Vermischung.

Status: Agenten aus Runde 1 abgeschlossen und in `docs/runde-2026-12-20-ergebnisse.md` archiviert. Runde 2 lokal/parallel.

## Nachtrag – Zielrunde 3 (2026-12-20, ~03:40–)

Offene Lücken nach Runde 2: (a) Root-Zugang, (b) Apple-Chip/I²C-Adresse für HAL, (c) EntryNav-1-Board-/Debug-Pinout, (d) Generation des Autos weiter unbestätigt. Geplante Prüfungen:
- **T13:** Diagnose-Jobs `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION`/`_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION`: öffentliche Referenzen, `entrynav.prg`-Verfügbarkeit im Workspace, UDS-SecurityAccess, Alternativen; keine erfundenen SIDs.
- **T14:** FCC-Interne Fotos/Boardbilder über `r.jina.ai`/Mirror erreichbar machen, sichern; Chips, UART-Pads, Recovery testen und beschreiben.
- **T15:** `libBMWiAP`/`libApple_plugin` (UPD07041) statisch auf I²C-Gerätepfad, Slave-Adresse, Auth-Aufrufe prüfen; physische Adresse nur als Code-Evidenz, keine Hardwaremessung.

## Nachtrag – Runde 8: Erneute Netzsuche zur exakten EntryNav1-Zugangsfrage (04:30–)

Nutzerauftrag: „schau ob man noch mehr im netz zu genau dieser frage findet“. Suchfragen:
1. Neue Posts/Antworten im CarTechnology-Thread 80075 (bїшшёяSLO, pRoxxxDD) seit 16.12.2026?
2. Weitere Vorkommen von BOLO/Bolo + DUB-E100 + EntryNav/entrynav1 in Foren, Code, Reddit, Sprachen EN/DE/RU/ZH/BG/PL/TR?
3. Gibt es eine Anleitung/Erfolgsmeldung für SSH/root/Telnet auf HU_ENTRYNAV, die nicht EntryNav2/NBT EVO betrifft?
4. Neue GitHub-Issues/Code/Gists mit DUB-E100/EntryNav1 SSH/Debug-Job-Namen?
5. Neue Konten-Antworten von u/alfiestutoring oder u/its-tonyy (Reddit-Archiv)?

## Nachtrag – Runde 10 (20.12.2026, ~13:50): Netzwerkparameter/Adapter

Nutzerfragen: Wie lange Hash-Crack, wofür; IP/Benutzername/Port aus Berichten zur selben Hardware; warum alte Adapter (DUB-E100/AX88772B), warum kein moderner USB-LAN-Adapter. Prüfungen:
- CIC-DUB-E100-Berichte: IPs, Login, Ports, Kommandos (nur als Analogie, nicht EntryNav1).
- EntryNav1-spezifische Berichte zu IP/SSH/User/Port (EN/DE/ZH/RU) erneut gezielt; Firmware-Payloads auf Netzwerk-Strings (IPs, usb0/eth0, asix, ssh/dropbear, root, 22) scannen.
- Hash-Zeitabschätzung und Aussagekraft des DES-crypt-Hashes.
