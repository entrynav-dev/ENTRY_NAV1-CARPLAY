# Prüfplan & offene Fragen

Stand **20.12.2026**. Ziel: erst Fakten am richtigen Gerät, dann Risikoentscheidung. **Keine Schreibzugriffe an der täglichen Headunit.** Alles, was Flash, Debug, Exploit oder fremde Tools betrifft, gehört auf eine separate Bench-Headunit mit gesicherter Stromversorgung und Rückfahrplan.

## Gate 0 – Gerät und Variante eindeutig bestimmen (read-only)

- [ ] Fahrzeugangaben mit der Headunit abgleichen: F31 LCI 316d 2018, angeblich EntryNav 1. Kartenversion im iDrive: **ROUTE** (EntryNav 1) vs. **WAY** (EntryNav2) vs. **EVO** (NBT EVO) vs. **NEXT** (NBT). Ein Foto der Versionsseite wäre der schnellste Check.
- [ ] Mit read-only Diagnose (ENET/E-Sys/BMW-Tool) auslesen und notieren: VIN (nicht öffentlich posten), I-Step, `HWEL`, `BTLD`, `SWFL`, `CAFD`, FA/SVT, GPS-/WiFi-Optionen; Media-/Telefon-Schicht.
- [ ] Foto vom Typenschild der Headunit, Displaygröße, Audioanlage (HiFi/Harman/aktiv/passiv), vorhandene USB-/AUX-/Bluetooth-Anschlüsse.
- [ ] Ergebnis gegen die Berichtstabelle in [hardware.md](hardware.md) legen. Nicht annehmen, dass `000019FA` automatisch das eigene Gerät ist.
- **Abbruch/Weiter:** Wenn Karte WAY/EVO → dieses Projekt ist die falsche Baustelle; EntryNav2- bzw. NBT-EVO-Projekte prüfen. Wenn ROUTE → EntryNav 1 bestätigt.

## Gate 1 – BOLO-/DUB-E100-Hinweis verifizieren (Top-Priorität)

Ziel: klären, ob es einen echten SSH-Zugang auf EntryNav 1 gibt.

- [ ] Vollständigen CarTechnology-Thread lesen (die Seite blockt automatisierte Abrufe): [Thread 80075, Seite 2](https://cartechnology.co.uk/showthread.php?page=2&tid=80075) und [Thread 111203, Seite 2](https://cartechnology.co.uk/archive/index.php/thread-111203-2.html). Insbesondere die fehlende Antwort von `bїшшёяSLO` nach dem 16.12.2026 04:46.
- [ ] `pRoxxxDD` (und ggf. `bїшшёяSLO`) fragen: Was ist **BOLO**? Toolname, Version, Firmwaremodus, kostenloser/kostenpflichtiger Dienst? Wird SSH per Tool einmalig geöffnet oder ist es ab Werk offen? Welche Headunit-/Software-/HWEL-Varianten? Welcher USB-Anschluss, welche IP, welcher Benutzer/Login? Braucht es einen bestimmten DUB-E100-Revision-/Chipsatz? Ist der Zustand persistent oder nur bis Neustart? Welche Risiken/Recovery?
- [ ] **Reddit/UART gezielt nachgehen:** `u/alfiestutoring` (MINI-F56-Thread) fragen, ob die Einheit als `HU_ENTRYNAV`/`ENTRYNAV` bestätigt wurde, ob Fotos/Typenschild vorliegen, an welchen Pads der USB-TTL-Adapter hing, welche Baudrate/Login benutzt wurde und ob der Root-Zugang reproduzierbar ist. Solange Typ ≠ EntryNav 1 oder keine Details: nur als Hinweis behandeln. `u/its-tonyy` und `u/mrblahhh` (r/CarHacking) als unabhängige Forscher mit angeblich fast vollständigem Reverse Engineering kontaktieren; nach verifizierten, nicht urheberrechtlich/vertraulich geschützten Erkenntnissen fragen.
- [ ] **Achtung vor Fehlschlüssen:** „Bavarian SSH Client“ ist ein Tool für NBT/NBT EVO (auf ENET); dass es bei EntryNav 1 nicht wirkt, bestätigt nur, dass der ENET-Weg nicht passt. Der BOLO/DUB-E100-Hinweis betrifft einen USB-Ethernet-Weg. Der MINI-UART-Hinweis kann ein anderes Gerät (BIS/Visual Boost) betreffen.
- [ ] **Nur Bench:** passende gebrauchte EntryNav-1 (gleiche HWEL/SWFL idealerweise) + DUB-E100-kompatibler USB-Ethernet-Adapter (Original oder dokumentiert kompatibler ASIX; im CIC-/BMW-Umfeld ist DUB-E100 die Referenz). Zuerst Verkabelung/Ports verstehen, dann **beobachten**: USB-Link, Ethernet-Link, DHCP/ARP, TCP-Ports 22/23. Keine fremden Tools ohne Quelle ausführen.
- [ ] Falls Verbindung: **read-only** `uname -a`, `/etc/version`, Mounts, Partitionen/Flash-Typ, Prozesse erfassen; Screenshots + Logs. Erst danach über Dumps nachdenken.
- **Erfolgskriterium:** Reproduzierbarer Login/Shell auf einer Bench-EntryNav1 mit belegter Quelle für das Verfahren. **Abbruch:** kein Interface/Port, keine verifizierte Quelle, Tool nicht nachvollziehbar → nicht am Auto testen.

## Gate 2 – Falls Zugang besteht: Backup, Bestandsaufnahme, Portierung

1. **Vollständigen Dump** des Flash/eMMC/NAND anlegen, mindestens 2 Kopien, SHA-256; Größe/Partitionen dokumentieren. Recovery-/Unbrick-Weg auf Bench zeigen.
2. **Systeminventar:** Kernel-Version, libc/ABI, BusyBox/toolchain, Startmechanismen/Persistenz, vorhandene Bibliotheken (`libBMWiAP`, `libApple_plugin`, OpenMAX, GStreamer, ALSA/JACK, X11/EGL, GenIVI-LM, USB-Accessory), Apple-Chip/I²C.
3. **Hardwareinventar:** CPU/Tegra-Generation (Bootlog, `cpuinfo`, Register, ggf. PID), RAM, Speicher, LCD-Timing/Auflösung, Audio-Codec/Routing, iDrive-Tasten/Touch, Mikrofon, Kamera/PDC.
4. **HAL implementieren:** die 40 Funktionen des `entrynav1-carplay`-Mocks (Audio/PCM, Video/H.264, Display/Fokus, USB-Rollen, Input, Apple-Auth) einzeln; mit Tsherkins statischer Schnittstellensuche und `entry-carplay` (GPL) als Kern abgleichen.
5. **Sicherheits-/Fokusregeln:** Warnungen, Rückfahrkamera/PDC, Anrufe, Mikrofonfreigabe, Rückkehr zum Original-HMI, Absturzverhalten.
6. **Bench-Tests:** Kaltstart, Reboot, Stecker rein/raus, Telefonate, Siri, Mikrofon, Ton, GPS bei Navigation, Rückfahrkamera; Logs archivieren; Installer/Uninstaller testen.
7. **Erst dann:** kontrollierter Test im Fahrzeug mit Batteriestützung, Backup, Abbruchkriterien, nie während der Fahrt.

## Gate 3 – Alternative, falls Gate 1/2 scheitern

- **MMI-Box** für EntryNav 1 mit schriftlicher Kompatibilitätsbestätigung des Verkäufers (VIN, Displayfoto, ROUTE).
- **Headunit-Tausch** auf NBT EVO ID5/ID6 oder EntryNav2/EntryEvo + Aktivierung; Aufwand/Kosten/Nebenwirkungen vorher anbieten lassen.
- **Weiter beobachten:** `SimonRenggli1/entrynav1-carplay`, `Tsherkin/bmw-entrynav-android-auto`, `JayJay3071/nbt-android-auto` Issues #68/#90, CarTechnology-Thread 80075. Neue Hardware-Dumps aus der Community können Gate 1/2 schnell voranbringen.

## Offene Fragen (priorisiert)

1. Was genau ist BOLO, und gilt der Forenkommentar wirklich für die erste EntryNav-Generation (nicht EntryNav2/Marelli EN2 oder NBT EVO)?
2. Welcher EntryNav-1-Codierindex/Softwarestand der 2018er-F31-Unit? Ist `RL_EntryNav_Nav_I*` oder etwas anderes installiert?
3. Welche Tegra-Generation/SoC-Variante, RAM- und Speicherausführung (512MB NAND vs. 32GB eMMC) hat das konkrete Gerät?
4. Sind UART/Recovery-Strap/USB-D+/D− auf der Platine zugänglich? Wo? (Keine öffentlichen Fotos/Pinouts bekannt.)
5. Ist ein Apple-Authentifizierungs-Chip auf der Platine, an welchem Bus/persönlich?
6. Welche Anzeige-/Fokusrechte hat ein normaler App-Prozess? Gibt es eine HMI-/Plugin-Schnittstelle oder braucht es Patches an Start/HMI?
7. Welche H.264-/Audio-Pfade kann die Hardware in Echtzeit, und welche Latenz/Stabilität liefert sie?
8. Wie wird ein Eingriff reversibel (Dump/Recovery/Uninstaller)?
9. Kann die Community verifizierte Bench-Dumps/IDs beisteuern, ohne VIN/Credentials zu veröffentlichen?

## Sicherheits- und Risikohinweise (Fachinhalt, keine Aufforderung)

- Secure-Boot-/RCM-Eingriffe, fremde Payloads oder Löten an einer täglich genutzten Headunit können **Brick, Funktionsverlust von Audio/Kamera/Klima/Telefon, Fehlerspeicher und Garantie-/Rechtsfolgen** verursachen.
- Ein Headunit-Dump enthält fahrzeugspezifische Daten; nicht öffentlich teilen. Keine fremden Firmware-/Tool-Downloads ungeprüft ausführen.
- Der NOR-DebugMode-Tipp aus Thread 123954 ist **nicht** für EntryNav 1; das wurde im Thread bestätigt.
- Updates/Flash nie während der Fahrt oder an einem schwach versorgten Fahrzeug.
