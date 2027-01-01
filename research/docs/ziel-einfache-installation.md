# Zielbild: CarPlay für EntryNav 1 – so einfach wie möglich installierbar

> **Nachtrag 26.12.2026:** Root-Passwort verifiziert: `[REDACTED-ROOT-PASSWORD]` (Hash `[REDACTED-ROOT-HASH]`). Der Installer nutzt es automatisch bei offenem SSH 22. Es oeffnet SSH 22 nicht; HUTR=0 braucht weiter den FLIC-Trigger. Siehe [ROOT-CREDENTIAL-2026-12-26.md](ROOT-CREDENTIAL-2026-12-26.md).

> **Generation bestätigt (Besitzerangabe, 20.12.2026): Karte `ROUTE` → EntryNav 1.** Die EntryNav-1-Roadmap gilt. Der EntryNav2-/NBT-EVO-Zweig ist nur noch Abgrenzung. Die Kombination 2018er F31 316d + ROUTE ist selten; `HWEL`/`SWFL`/Produktionsdatum read-only dokumentieren. Siehe [Rundenergebnis](runde-2026-12-20-ergebnisse.md).

Stand **20.12.2026**. Dieses Dokument richtet die Forschung auf das Endziel aus: CarPlay auf **EntryNav 1** (F31 LCI 316d 2018, `HU_ENTRYNAV`, ROUTE) so installieren, dass es ein normaler Nutzer sicher und ohne Spezialwissen schafft. Es existiert derzeit **kein** solcher Installer.

## Was „einfach“ konkret bedeuten muss

Ein akzeptabler Ein-Klick-/Assistenten-Weg für Nutzer hätte:

1. **Kein Löten, kein Öffnen der Headunit, keine BootROM-/UART-Prozedur.**
2. **Automatische Vorprüfung** von Headunit-Familie (`HU_ENTRYNAV`, nicht EntryNav2/NBT EVO), Hardware-/Softwarestand und Display; klare Abbruchmeldung bei unbekannter Variante.
3. **Einmaligen Zugang** selbst herstellen oder voraussetzen (z. B. vorhandenes SSH per Kabel/Tool), **ohne** manuelle Befehle, Secrets oder fremde Rechner.
4. **Vollständiges Backup** (mind. aller geänderten Dateien/Partitionen, idealer vollständiger Dump), Prüfsumme und **automatische Wiederherstellung**.
5. **Transparente Installation:** Standard-HMI/Radio/Telefon/Kamera bleiben; Rückfahrkamera und Warnungen haben Vorrang; Uninstaller stellt den Originalzustand wieder her.
6. **Robuste Wiederholbarkeit:** Kaltstarts, Telefonate, Siri, Mikrofon, Audio, iDrive-/Lenkradsteuerung, Displayrückgabe; keine Brick-Gefahr durch unbekannte Hardware.
7. **Keine laufenden Kosten/Abos**, kein Root-Passwort in Logs oder im Klartext, reproduzierbare Quellen.

Heute gibt es weder den Zugang noch die EntryNav-1-Hardwareimplementierung. Die Reihenfolge ist deshalb: **Zugang → Dump/Hardwarefakten → HAL → Installer/Recovery → einfacher Nutzerweg**.

## Mögliche Wege – nach Einfachheit


**Vollständiger Forenthread (PDF des Nutzers, 20.12.2026):** CarTechnology 80075, Seite 2, #11–#20; [PDF/Text/Quellen](../references/cartechnology-80075/README.md).

- `pRoxxxDD` (#13, **15.12.2026 16:14**): „It's already open in BOLO, but like in CIC, you need DUB-E100.“ – **BOLO** ist weiterhin ungeklärt.
- `claw` (#15): Quadlock-Ethernet-Pins/Betriebsfunk gelten CIC/CIC-MID; bei EntryNav 1 hat er es nie probiert. **Dieser Satz ist NICHT von pRoxxxDD.**
- `pRoxxxDD` (#16): „It's not about eth pins, it's about system setup. In entrynav1 Linux btw.“
- `bїшшёяSLO` (#17): EntryNav-1-Linux unterstütze **nur** zwei USB-Ethernet-Adapter: **D-Link DUB-E100** und **ASIX AX88772B**. Sie kommen an den **HU-USB-Port** (beim F31 die serienmäßige USB-Datenbuchse, meist Mittelarmlehne). Dann könne man sich per SSH verbinden; vermutlich sei noch das Passwort nötig.
- `bїшшёяSLO` (#19/#20): Passwort unbekannt; geposteter **DES-crypt-Hash `[REDACTED-ROOT-HASH]`** (Salt `/i`), er habe keine ausreichende GPU zum Lösen. **Hash nicht geknackt** (eigene Hashcat-Tests, siehe [Runde 9](runde-9-volltext.md)).

**Was fehlt:** Kein Beitrag nennt IP, Subnetz, Port, Benutzername oder einen erfolgreichen Login. „Already open in BOLO“ ist keine Anleitung. Der Hash ist kein Klartext; niemand hat bestätigt, dass es der SSH-Root-Passworthash ist.

**Konsequenz:** Der Weg ist deutlich konkreter als zuvor, aber **noch nicht reproduziert**. Nächster bezahlbarer Test: DUB-E100 oder AX88772B-Adapter besorgen, an die HU-USB-Datenbuchse anschließen, Ethernet-Seite zum Laptop; zuvor mit `bїшшёяSLO`/`pRoxxxDD` IP, Benutzer, Port und BOLO klären. Keine Passwort-/Tool-Experimente am Alltagsauto; nur Bench.

### B. UART/Konsole – weiter unklar; der öffentliche Radio-UART ist nur MPC5668-Debug (RS-232)

- **FCC-Spec EN2:** optionaler UART auf Fakra-Pin 11 (RX)/14 (TX), über MAX3221E (RS-232) mit dem Sekundär-MCU MPC5668 — „Log & Trace“, **nicht Linux/Tegra**. Drei UARTs liegen am internen DB-MB-Connector.

Der MINI-F56-Reddit-Bericht nennt **57.600 Baud** und U-Boot `init=/bin/sh` sowie passwortgeschützten Login; der Autor will das Root-Passwort erlangt haben. Ohne bestätigte Gerätegleichheit (`Visual Boost` evtl. BIS, nicht EntryNav1), Pinout, Fotos und Reproduktion ist das kein Nutzerweg. Selbst mit bestätigten Pads bleibt Löten an der täglichen Headunit zu invasiv für einen einfachen Installer – als Bench-Forschungszugang aber wertvoll.

### C. Tegra-BootROM (RCM/CVE-2018-6242) – nur Forschungs-Bench

Der in Issue #90 beschriebene Kandidat wäre selbst mit funktionierendem Exploit ein Hardware-Eingriff (Gehäuse öffnen, Recovery-Strap/USB-Pins). Nicht alltagstauglich, hohes Brick-Risiko. Der Maintainer von `entrynav1-carplay` plant diesen Weg ausdrücklich **nicht**.

### D. Hardware-Fallback – sofort einfach, aber nicht Software-CarPlay

- **MMI-Box** für EntryNav 1 (Originaldisplay/-controller bleiben, Einbau in den Audio-/Display-Pfad, Umschaltung per MENU-Taste). Für Nutzer die einzige derzeit wirklich einfache Lösung.
- **Headunit-Tausch** auf NBT EVO ID5/ID6 oder EntryNav2/EntryEvo (Kosten, Codierung, teils WLAN/Featurecode/SSH). OEM-näher, aber größerer Eingriff.

## Was ein einfacher Software-Installer noch bräuchte

| Baustein | Status für EntryNav 1 | Nächster Nachweis |
|---|---|---|
| Zuverlässiger Root-/SSH-Zugang | **Passwort geklaert:** `[REDACTED-ROOT-PASSWORD]` (Hash `[REDACTED-ROOT-HASH]`). DUB-E100/AX88772B am HU-USB-Port → SSH; noch kein Login-/IP-Beleg. HUTR=0 weiter ueber FLIC-Trigger. | Adapter + Laptop, Bench-Test mit Mitschnitt; IP/Netz pruefen. |
- **Diagnose-Debug-Jobs:** `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION`/`_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` in SGBD-Doku belegt (Argument 0=AUS/1=EIN), **keine SID/RID/SecurityAccess-Angabe**; `31 03 28` war formal ungültig. | Passendes `entrynav.prg` zur Bench-Unit; argumentlosen Status-Job senden, Request/Response protokollieren. Keine geratenen Frames. |
| Vollständiger Dump + Recovery | **nicht vorhanden** | eMMC/NAND-Dump, SHA-256, erfolgreicher Restore |
| Kernel/libc/ABI/Toolchain | offen (32-Bit-ARM, ARMv7 vermutet; hart/weich float, glibc-Version unklar) | `file`/`readelf` aus Dump und Update-ELFs |
| Apple-Authentifizierung | **FCC-Spec EN2 führt den Apple-Authentication-Chip als Basis-Feature.** UPD07041/44 `libBMWiAP`: `/dev/i2c-0` aus Config, **7-Bit-Slave-Adresse `0x10` hartcodiert** (`CAuthDevice` @ 0x42b20, I2C_SLAVE/I2C_RDWR); HID-Pfad `/dev/hidraw%d`. Upstream `cp_acp.c` nutzt ebenfalls Default `/dev/i2c-0`, `0x10`. | Auf Bench read-only öffnen/Version lesen; Rechte, Bus, Chipversion, Timing. Keine Schreibprobe vor Backup. |
| Display/H.264-Layer | unbekannt (Tegra-Decoder/OpenMAX vermutet) | Testclip auf Bench, Fokus/Bildrückgabe |
| Audio/Mikrofon/Fokus | unbekannt (ALSA/JACK vermutet) | Messung, Routing, Anruf-/Warnung-Priorität |
| iDrive-/Lenkrad-Eingabe | unbekannt | Events auf Bench, Rückgabe an Stock-HMI |
| HAL-Code (40 Funktionen) | Mock in `entrynav1-carplay`; 0 echte EntryNav1-Funktionen | Quellcode + Bench-Tests |
| Installer/Uninstaller | nicht vorhanden | Backup, Rollback, Uninstaller am Bench testen |
| Nutzerdokumentation | nicht vorhanden | einfacher Ablauf mit Abbruchkriterien |

## Leitlinie

Keine Abkürzung, die Nutzer später bricked oder unklare Sicherheitsfolgen hat. Ein „einfacher“ Installer wird erst realistisch, wenn ein **reproduzierbarer Zugang ohne Löten** existiert; der BOLO/DUB-E100-Lead ist dafür der entscheidende nächste Test. Bis dahin ist die MMI-Box die einzige empfehlbare Sofortlösung.
