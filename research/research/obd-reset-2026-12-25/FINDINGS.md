# OBD2/ENET: UDS ECUReset (0x11) und gate-freie Root-Pfade - Zwischenstand

Stand: 2026-12-25. Statische Analyse, keine Hardware, kein Frame gesendet.

## Kurzantwort

- **UDS 0x11: JA, statisch belegt** - der HU-Diagnose-Stack (Gateway-SWFL
  0000245C, Referenz 130.026.001) hat einen eigenen SID-0x11-Handler, ohne
  Session-0x60-/SecurityAccess-0x15-Pruefung. `11 01` (hardReset) wird
  angenommen und positiv beantwortet (voraussichtlich `51 01`). Ob der Pfad
  die gesamte HU (Tegra/Linux) oder nur den Gateway-/MCU-Teil neu startet,
  ist statisch nicht bis zur Hardware durchverfolgt und nicht am Fahrzeug
  getestet.
- **Gate-freier Schreib-/Exec-Pfad fuer Stock-Root: NEIN** - keiner gefunden.
  Gate-frei sind nur F028-Status, F028-Stop (feste Kommandos), F021
  (Loeschen fester Persistenzpfade) und ggf. RID 0209 (Reboot). F028-Start
  bleibt an Session 0x60 + Security-Level 0x15 gebunden.

## 1. SID 0x11 in 245C

Image: `extract/`-Referenz 130.026.001, SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`
(nachgebaut aus PSdZData SWFL 245C/245D/245E, Basis-VA 0x40000).

SID-Dispatch-Tabelle `0x148C18`, 16-Byte-Records; Record 1 @ `0x148C28`:

```
00 11 00 00  00 14 c7 f8  3f 7f 01 00 00 00 00 01
   SID 11    Handler 0x14C7F8
```

Handler `0x14C7F8`:
- liest Session (`0x14A09C`), prueft aber **keine** Session und kein
  SecurityAccess (der einzige Session-Vergleich haengt an einem Rueckgabewert,
  den `0x4CB58` immer als 0 liefert).
- akzeptiert nur Payloadlaenge 1; sonst NRC 0x13 (`7F 11 13`).
- setzt `DAT_40007aca = Payload[0]` (Reset-Typ) und ruft `0x4CB58` ->
  `0x4DBE38` -> `0x4C040` (Antwort).
- Reset-Typen: `01` -> `0x5A944` (HardReset), `04` -> `0x5A76C`,
  `0A` -> `0x5A858`. Positive Antwortlaenge 1, d. h. `51 <Reset-Typ>`.

Pfad HardReset (`11 01`):
- `0x5A944` setzt bei `DAT_40006c94 == 1` den ausstehenden Zustand
  `_DAT_40006c64 = 0` und loggt.
- Nach der Antwort (`0x14A7EC` -> `0x14C6BC`, SID 0x11) ruft `0x13F10C` ->
  `0x4CC04` -> `0x4DBEE0(Reset-Typ)`; Typ 1 -> `0x5A9A8` ->
  `0x59220` -> `0xA06A0`.
- `0x5A9A8` ist der gemeinsame Ausfuehrungspfad fuer den ausstehenden
  Zustand 0 (HardReset); er loggt, ruft `0x59220` und setzt den Zustand
  auf 4. Die weitere Kette (`0xA06A0` -> `0xA55F4`, Timer-/Queue-Pfad)
  wurde nicht bis zu einem Reset-Register oder -Befehl verfolgt.

SGBD-Doku `entrynav.prg` (EdiabasX, Datenstand 06.02.2026) fuehrt beide
Jobs mit genau diesem UDS:
- `STEUERGERAETE_RESET`: `UDS $11 ECUReset`, `UDS $01 HardReset`, Modus Default.
- `SLEEP_MODE`: `UDS $11 ECUReset`, `UDS $04 EnableRapidPowerShutDown`, Default.

Damit: `11 01` ist fachlich der BMW-Reset-Job fuer die HU. `11 04` ist
kein Reboot, sondern Rapid Power Shutdown (HU schlaeft; Aufwecken noetig).

### Request/Response (abgeleitet)

HSFZ an TCP 6801, Source F4, Target 0x63 (HU; Gateway 0x10 ist die
ENET-Gegenstelle):

```
00 00 00 04 00 01 F4 63 11 01      # 11 01 hardReset
```

Erwartet: `51 01` (UDS-Payload), danach Verbindungsabbruch/Neustart.
Fehler: `7F 11 13` bei falscher Laenge; `7F 11 11` falls nicht unterstuetzt
(laut Referenz nicht erwartet). **Nicht am Fahrzeug verifiziert.**

## 2. Alternativer gate-freier Reboot (nur Kandidat)

- `vmostcdcfb` (130.026.001, SHA-256
  `24432367dea6be03737635d4c9647690c57465e8e39c248e4cc5d9c92f4cb964`)
  RID-Tabelle 0xA3830: RID `0209` = SteuernWatchdogTriggerStop, Handler
  `0x2A948`. Er liest zwei Payload-Bytes (Big Endian) als Sekunden und ruft
  `0x61088`; bei Wert 0 fuehrt `0x61088` (0x611e8..0x611f0)
  `system("systemctl start StopHeartBeat.service")` aus.
- `StopHeartBeat.service` (EVFS):
  `Description=This service stops the heartbeat between TEGRA and FADO
  (gpio switch), causing a reboot of the system`.
- Request-Kandidat: `31 01 02 09 00 00` (6 Byte UDS; Parameter 00 00).
- **Unsicher:** RID 0209 steht nicht in der 42er-Gateway-Tabelle; ob die
  unknown-RID-Weiterleitung im Gateway (0x4C530 -> 0x4C480) diesen RID
  zuverlaessig an Linux zustellt, ist nicht bis zur Antwort verfolgt.
  Daher nur Reserve, nicht Hauptweg.

## 3. Gate-freie Schreib-/Exec-Pfade

Kein Pfad mit Angreiferkontrolle gefunden:
- F028-Status (`31 03 F0 28`) schreibt nur den festen Output von
  `debug_mode_manager status` nach `/tmp/CDC_IC_DebugStatus.txt`; Inhalt
  nicht steuerbar, kein Root.
- F028-Stop (Option != 01, z. B. `31 01 F0 28 00`) ruft fest
  `debug_mode_manager stop`; kein Angreifer-Argument, kein Exec-Primitive.
- F028-Start (`31 01 F0 28 01`) bleibt an Session 0x60 + Security-Level
  0x15 gebunden; Bypaesse (Option != 01, Subfunktion 3) starten nicht.
- F021 PersistencyClear loescht feste Pfade (`rm -rf` zweier Verzeichnisse),
  kein Schreiben, kein Code-Ausfuehren.
- SID 0x2E setzt nur RAM-Flags; 0x3E/0x85/0x86 sind IO-/Event-Steuerung;
  WriteMemoryByAddress (0x3D) fehlt im Service-Record.
- Uebrige RID-Handler (Radio/Navi/BT/USB/HMI) ohne `execv/system/popen`
  und ohne dateibasierte Schreibprimitive (Stand 25.12., vmostcdcfb).

Der DLT-Boot-Race (`LayerManagerService`, Hybrid-Feldmodus) bleibt der
einzige bekannte Root-Pfad; er setzt weiterhin einen HU-Neustart voraus.
Die Automatisierung dieses Neustarts ist mit `11 01` statisch plausibel,
muss aber auf der HU verifiziert werden (Antwort, Neustartzeit, DLT-3490-
Fenster, Zustand des ENET-Gateways).

## 4. Offene Punkte

1. `11 01` auf der Referenz-HU senden: Antwort `51 01`, TCP-Abbruch,
   Linux-/DLT-3490-Neustart und ENET-Rueckkehr messen. Vorher Backup/Zustand.
2. Falls `11 01` nur 245C/245D/245E resettet und Linux weiterlaeuft:
   RID 0x0209 (`31 01 02 09 00 00`) als Reboot testen; Gateway-Weiterleitung
   vorher an `31 03 F0 28` (Antwort) und DLT gegenpruefen.
3. 130_008.003 (Kontakt-HU) fehlen die Vergleichsbytes; alle Aussagen
   gelten fuer 130_026.001.
