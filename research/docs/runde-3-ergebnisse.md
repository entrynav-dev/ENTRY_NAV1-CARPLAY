# Runde 3 – Debug-Jobs, FCC-Fotos, Apple-Auth aus ELF

Stand **20.12.2026**. Ergänzt [`runde-2026-12-20-ergebnisse.md`](runde-2026-12-20-ergebnisse.md) und [`runde-2026-12-20-nachtrag.md`](runde-2026-12-20-nachtrag.md). Nichts am Fahrzeug, keine Binaries ausgeführt, keine UDS-Frames geraten.

## 1. Debug-Jobs nun öffentlich dokumentiert – aber noch kein UDS-Weg

Quelle: [EdiabasX-Dokumentation zu `entrynav.prg`](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/) (Datenstand 06.02.2026, Commit 08.02.2026; aus einem `entrynav.prg` generiert; Abruf 20.12.2026). INFO: „Entry HeadUnit mit und ohne NAV“, Diagnoseadresse `63`, Revision 24.000, Package 1.57, 105 Jobs/335 Tabellen. Welcher SWFL-/I-Stufe der PRG entspricht, ist **nicht** belegt.

**Belegt in der SGBD-Doku:**

- `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION`: keine Argumente; Rückgaben `STAT_LINUX_DEBUG_FACILITIES_ACTIVATION` (unsigned char, „Hex value of status“) und `STAT_LINUX_DEBUG_FACILITIES_ACTIVATION_TEXT`; Beschreibung: liefert Aktivierungs-/Deaktivierungsstatus der Debug-Fazilitäten.
- `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION`: Argument `ARG_LINUX_DEBUG_FACILITIES_ACTIVATION` (unsigned char), Werte **`0x00` = AUS, `0x01` = EIN**, `0xFF` = nicht definiert; Beschreibung: aktiviert/deaktiviert die Debug-Fazilitäten.
- **Nicht dokumentiert:** SID/RID, SecurityAccess, benötigte Session. Daher ist **keine konkrete UDS-Bytefolge** belegt; die Doku beschreibt nur Job-Ein-/Ausgaben, nicht die Request-Bytes.

**UDS-Einordnung (Standardwissen, keine EntryNav-Messung):**

- `31` = RoutineControl; Subfunktion `01` start, `02` stop, `03` requestResults; danach folgt eine **2-Byte-RID**. `31 03 28` ist damit nur 3 Bytes lang und ungültig → `7F 31 13` (`incorrectMessageLengthOrInvalidFormat`) ist genau das erwartete Formatfehler-Ergebnis und sagt **nichts** über Debug-Status, Existenz oder Sperre.
- Rein strukturell denkbare Formen (Hypothesen, nicht belegt): `31 03 28 00` (RID `0x2800`), `31 03 03 28` (RID `0x0328`); ggf. Steuerung mit Option `00`/`01`. Auch eine Umsetzung über Read/Write-DID (`22`/`2E`) ist nicht auszuschließen.
- **SecurityAccess (0x27) für EntryNav 1:** keine öffentliche Doku, kein Seed/Key-Verfahren, kein Hinweis, dass die Debug-Jobs geschützt sind. Fehlen eines Hinweises ist kein Gegenbeweis.

**EntryNav2-/NBT-EVO-Vergleich (nicht übertragbar):**

- ENAVEVO-SGBD: `DEBUG_MODE_ON` = Routine `0xA0B0` („Aktivierung des Zugangs zum seriellen Zugang“), `DEBUG_MODE_OFF` = `0xA0FC`, `DEBUG_MODE` (Status) = `0xA0FD`, Dienst `31`, DTC `B7F8E5` „Debug Mode aktiv“.
- `Entry Plus` (nur EntryNav2): Status `31 03 A0 FD`, Schließen `31 01 A0 FC` ohne SecurityAccess, Öffnen `31 01 A0 B0` **erst nach `27 15/16` mit RSA-Signatur**; Schlüssel nicht öffentlich.
- `HCXI2000/en2-ssh-research` (EntryNav2, TI DRA72x): ohne `27 15/16` auf `A0B0` → `7F 31 33`; Freischaltung nur per kostenpflichtigem VIN-/Feature-Installer-Code (Community-Bericht). 
- **Gegen Übertragung:** Im NBT-EVO-SGBD bedeutet `0xA0B0` `TELNET_ZUGANG_AUS` – dieselbe ID hat dort die umgekehrte Bedeutung; RIDs sind plattform-/lieferantenspezifisch. EntryNav 2 (TI DRA72x) und EntryNav 1 (NVIDIA ESoC3) sind verschiedene Plattformen.

**Nächster risikoarmer Schritt:** passende `entrynav.prg`-Version/Prüfsumme zur Bench-Unit identifizieren; in Tool32/EDIABAS **nur den argumentlosen Status-Job** ausführen und `_REQUEST`/`_RESPONSE` mitschreiben. Nur wenn der Status-Job sauber antwortet, über eine Aktivierung nachdenken; solange keine Bytefolge belegt ist, **keine geratenen UDS-Frames senden**, keine Session-/Security-Experimente, keine `A0B0`-Übertragung. Kein öffentlicher Roh-PRG-Download ohne Login; keine Screenshots/Erfahrungsberichte zur Aktivierung gefunden.

## 2. Apple-Authentifizierung aus UPD07041/44 – I²C-Adresse `0x10` instruktionsscharf belegt

Vollständige Analyse: [`apple-auth-aus-elf.md`](apple-auth-aus-elf.md). Methode: `xcrun llvm-objdump` (ARM), `nm`, Python-stdlib-Literalpool-Auswertung; keine Ausführung. UPD07041/44 sind in den relevanten Funktionen byte-identisch.

- **`libBMWiAP` `CAuthDevice::CAuthDevice(std::string)` @ `0x42b20`:** öffnet den als Argument übergebenen Pfad mit `O_RDWR`; `0x42b8c movw r1,#0x0703` (`I2C_SLAVE`), `0x42b90 mov r2,#16`, `0x42b94 ioctl`. → **Slave-Adresse `0x10` ist als Immediate hartcodiert.**
- **`i2cRead` @ `0x42ca4` / `i2cWrite` @ `0x42e70`:** bauen `struct i2c_msg` mit `addr=0x10`; `ioctl(fd, 0x0707 /*I2C_RDWR*/, …)`; Write = `[reg, data…]`, max. 128 Datenbytes. Keine HID-Report-IDs im Auth-Pfad.
- **Pfadherkunft:** `ceconn` liest `DRM_DEVICE=/dev/i2c-0` aus `custom.conf`/`platform.conf` (Key `0x118f58`) und reicht ihn als Parameter 1 an das Apple-Plugin; `C_ApplePlugin::Init` prüft ihn (`open` + letztes Zeichen `'0'`) und ruft `libBMWiAP::InitDevice` → `CiAP::InitDevice` → `StartAuth` → `CAuthDevice`. Der Pfad steht nicht im Plugin-String, sondern kommt aus der Config.
- **HID-Pfad:** `/dev/hidraw%d` in `CDevice::Create` @ `0x44584`; Nummer via `strtol(parameter0)` (Plugin-Parameter `PLUGIN_APPLE_IPOD_DEVICE`/Parameter0). `COMMAND_CHANNEL=hidraw` wird in diesem Pfad nicht ausgewertet.
- **Interpretation:** `I2C_SLAVE` erwartet die 7-Bit-Adresse; auf dem Bus erscheint `0x10` als Write `0x20`/Read `0x21`. Hardware noch ungemessen. Damit ist ein zentraler HAL-Parameter (Apple-Auth-Chip-Adresse) für den iAP1-Pfad bekannt: `/dev/i2c-0`, 7-Bit `0x10`.
- **Offen:** ob `/dev/i2c-0` auf der konkreten Unit so heißt/erreichbar ist, Busverhalten, Registerfolge/Timing, Herkunft von `parameter0`; nur read-only prüfen.

## 3. FCC-Internal-Photos RX2EN2 geborgen

Quelle/Details: [`references/fcc/photos/README.md`](../references/fcc/photos/README.md). Abruf 20.12.2026: 6-seitiges FCC-Exhibit „Internal photo“ (Doc-ID 2678197) als PDF (3.983.906 Bytes, 6 JPEGs à 1600×1200) plus sechs extrahierte JPEGs unter [`references/fcc/photos/`](../references/fcc/photos/README.md). Beschaffung: **Wayback-Snapshot vom 09.01.2025** der `fcc.report/FCC-ID/RX2EN2/2678197.pdf`; direkte Zugriffe auf fccid.io/fcc.report/FCC-Attachment lieferten 403. Wayback lieferte gzip-kodiert; `curl --compressed` nötig.

**Sichtbare Befunde:**

- **p3–p6 Hauptplatine:** NXP **SAF7741HV/125** (Audio-DSP), **2× NXP TEF7000HN** (Tuner), **Pulse HX1188NL** (Ethernet-Trafo), neun farbcodierte FAKRA-artige Hochfrequenzstecker, diverse interne Stecker, kleine QFN im Versorgungsbereich. Große Metallabdeckungen über der rechten Platinenhälfte (Logic Core) **nicht geöffnet**.
- **p1–p2 separate Laufwerksbaugruppe:** ST **STA1050V7**, ISSI **IS42S16100F-7TLI** (16-Mbit-SDRAM, nicht Hauptspeicher), **Amtek AMS810FM L/F**; beschriftete Lötflächen `TT+`/`TT−` (mit Drähten) haben **keine** UART-Bezeichnung; kein Debug-Header erkennbar.
- **Negativbefund:** Kein Tegra/ESoC3, kein RAM/NAND/eMMC, kein Apple-Auth-Chip, kein UART-/JTAG-Header mit lesbarer Beschriftung fotografiert. Die FCC-Fotos bestätigen oder widerlegen die Spec-Angaben zu Tegra/Speicher/Apple-Chip **nicht**, weil die Logic Core unter Metallabdeckungen verborgen ist. Figuren/Blockdiagramme der Spec (ESoC3, MAX3221E) wurden nicht geborgen; FCC führt „Block diagram“/„Schematics“ nur als Metadata-only.

## 4. Stand nach Runde 3

| Bereich | Belegter Stand | Offen |
|---|---|---|
| Fahrzeuggeneration | F31 316d 2018 produziert eher EntryNav2/NBT EVO; ROUTE/WAY/EVO read-only prüfbar | Kartenversion des Autos; Produktionsdatum; FA |
| Zugang | ENET read-only; SSH/Telnet refused; BOLO/V850 in EntryNav-Paketen nicht vorhanden | BOLO-Definition für EntryNav1; reproduzierbarer SSH/Root-Weg |
| UART | Spec: optionaler MPC5668-Debug-UART RS-232 auf Fakra-Pin 11/14 (Proposal), kein Linux-Port; interner DB-MB: 3 UART | interner UART/Pads; Reddit-Behauptung 57600/root nicht belegt |
| Debug-Jobs | SGBD-Doku: Status- und Steuerjob mit Argument 0/1 off=0/on=1, aber ohne SID/RID/Security | konkrete Request-Bytes; Tool32-Statuslauf auf Bench; passende PRG-Version |
| Apple-Auth | `/dev/i2c-0` aus Config, 7-Bit-Adresse `0x10` hartcodiert in `libBMWiAP`; HID `/dev/hidraw%d` | Hardware-/Busverifikation; Registerfolge; physischer Chip |
| Firmware/ABI | UPD07041/44/52: ECU EntryNav, 66 ELF, ARMv7-A/hard-float, keine OS-/CarPlay-Bestandteile | Kernel/installierte libc; vollständiges Image/Dump |
| Installer | Kein EntryNav1-Installer; EntryNav2-Installer brauchen SSH | Root + Dump + HAL + Installer/Unrollback |
