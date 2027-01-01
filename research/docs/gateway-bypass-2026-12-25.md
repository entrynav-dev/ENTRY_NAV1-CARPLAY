# Gateway-Bypass: F028 ohne Session 0x60 / Level 0x15 (25.12.2026)

Statische Analyse des Gateway-Images 245C/245D/245E (Stand 130_026_001,
1.310.720 Byte ab VA 0x40000, SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`).
Keine Hardware, kein Frame an das Fahrzeug, kein Laufzeittest.

## 1. Verdikt

**Bypass JA, aber nur fuer Status und Stop.** Der F028-Callback `0xDDBC0`
prueft Session `0x60` und Level `0x15` **nur** im Zweig
"Subfunktion 1, Laenge 4, Optionsbyte 0x01". Zwei unabhaengige Wege umgehen
diese Pruefung:

1. **Optionsbyte ungleich 0x01** (z. B. `31 01 F0 28 00`): Der Handler springt
   an den Gettern `0x14A09C`/`0x14A0DC` vorbei auf Status 0 und ruft `0x4C480`.
2. **Subfunktion 3 mit Laenge 3** (`31 03 F0 28`): eigener Zweig, Status 0,
   `0x4C480`, keine Getter.

In beiden Faellen wird `0x40006B0E = 1` gesetzt, der Kontextzeiger in
`0x40006B10` abgelegt und ueber Event `0x77A50(0xB, 4)` die IPC-/Worker-Kette
angestossen. Die Session-/Level-Getter werden nie ausgefuehrt.

**Was der Bypass nicht liefert:** `31 01 F0 28 01` (Debug starten) bleibt
gegated. Der Bypass erreicht im Linux-Handler `0x2AE14` nur die Zweige
Optionsbyte 0 (Stop) und Status (Subfunktion 3); Optionsbyte 1 ist der
einzige Start-Zweig und der ist im Gateway an 0x60/0x15 gebunden. Ein
Gate-freier Weg zu `debug_mode_manager start` existiert in den analysierten
Images nicht.

## 2. Request-Format und Bedingungen

| Offset | Bedeutung | Beispiel `31 01 F0 28 00` |
|---|---|---|
| 0 | Subfunktion (`cRam40007aca`) | `01` |
| 1-2 | RID (BE16, `uRam40007acc`) | `F0 28` |
| 3 | Optionsbyte (nur Subfunktion 1, Laenge 4) | `00` |
| - | Subfunktion 3: RID, Laenge 3, kein Optionsbyte | `31 03 F0 28` |

`0x14C310` (SID-0x31-Handler): Mindestlaenge 3, liest Subfunktion und RID;
fuer RID `0xF028` kein Spezialzweig, also `0x14CD2C` ->
`0x4C530(param_1, 0x4D7E0, 0x2A, 0, 0)`. Tabelle `0x4D7E0` (42 Eintraege,
Stride 8): Eintrag #32 @`0x4D8E0` = `00 0D DB C0 F0 28 00 00` -> RID F028,
Callback `0xDDBC0`.

### Gate in `0xDDBC0`

```
if (subfunc == 1) {
    if (len == 4) {
        if (option == 0x01) {
            if (get_session() == 0x60 && get_level() == 0x15) status = 0;
            else status = 0xF5;                 /* -> NRC 0x7E */
        } else goto bypass;                     /* Status 0 */
    } else status = 2;                          /* -> NRC 0x13 */
} else if (subfunc == 2) status = 0xF1;         /* -> NRC 0x12 */
else if (subfunc == 3) {
    if (len == 3) goto bypass;                  /* Status 0 */
    else status = 2;
} else status = 0xF1;
```

### Falltabelle

| Request | Bedingung | Ergebnis |
|---|---|---|
| `31 01 F0 28 00` | Option 00 | **Bypass**, Status 0, `0x4C480`, keine Getter |
| `31 01 F0 28 02` | Option 02 | **Bypass**, Status 0, `0x4C480`, keine Getter |
| `31 01 F0 28 01` | Option 01 | Gate: nur mit Session 0x60 + Level 0x15; sonst `7F 31 7E` |
| `31 03 F0 28` | Subfunktion 3, Laenge 3 | **Bypass**, Status 0, `0x4C480` |
| `31 03 F0 28 xx` | Laenge != 3 | Status 2 -> NRC 0x13 |
| `31 02 F0 28 ...` | Subfunktion 2 | Status 0xF1 -> NRC 0x12 |
| `31 01 F0 28` | Laenge 3 | Status 2 -> NRC 0x13 |

### Getter

- `0x14A09C(out)`: nur wenn `cRam40007254 == 0`; liest `0x4005A524` (Session);
  Vergleich exakt `== 0x60`.
- `0x14A0DC()`: liefert nur bei `0x40007254 == 0` den Wert `0x4005A525`
  (Level); Vergleich exakt `== 0x15`.
- Schreiber: Level `0x4005A525` nur ueber `0x14A110` (aus `0x14AD18` nach
  erfolgreichem Key), Session `0x4005A524` ueber `0x149FD8` (setzt Level 0).
  Byte-Scan ueber Displacements `0xa524`/`0xa525` fand keine weiteren Stores.

### Antwort

`0x4CD2C` und `0xDDBC0` setzen Antwortlaenge 3; positives Format ist
SID+0x40 (`0x71`) + 3 Payload-Bytes (Subfunktion + RID), kein Statusbyte:

| Request | Positive Antwort |
|---|---|
| `31 01 F0 28 00` | `71 01 F0 28` |
| `31 01 F0 28 02` | `71 01 F0 28` |
| `31 01 F0 28 01` (Gate offen) | `71 01 F0 28` |
| `31 03 F0 28` | `71 03 F0 28` + 1 Byte Modus (0 field, 1 debug, 0xFF undefined) |

Negativfall: `31 01 F0 28 01` ohne Session/Level -> `0xF5` -> `0x4C040` ->
`7F 31 7E`.

Die Antwortbytes sind aus Laengenfeld und Format abgeleitet, nicht am Decoder
`0x4C83C` byteweise verifiziert.

## 3. Linux-Handler `0x2AE14` (vmostcdcfb)

- Liest das erste Payload-Byte (Optionsbyte). `0x00` -> Stop-argv
  (`0xA11C0 = {debug_mode_manager, stop, 0}`); `0x01` -> Start-argv
  (`0xA11CC = {debug_mode_manager, start, 0}`); sonst Fehler 0x0C.
- Prueft `/bin/debug_mode_manager` per xstat; fehlt sie -> Fehler 9.
- Fork+execv, waitpid; kein setuid, laeuft als Aufruferkontext `udsdiag`.
- Status `0x2B118`: fuehrt `debug_mode_manager status` aus, schreibt stdout
  nach `/tmp/CDC_IC_DebugStatus.txt`, liest 10 Byte, vergleicht die ersten
  5 Byte: `field` -> 0, `debug` -> 1, sonst 0xFF; Antwortlaenge 1 Byte.

## 4. IPC-Kette nach `0x4C480`

- `0x4C480(param_1)`: `0x40006B0E = 1`, `0x40006B10 = param_1`, `0x77A50(0xB, 4)`.
- `0x77A50(eventId, mask)`: inkrementiert `0x40006763`, baut Eventmaske
  (`0x40003018`/`0x4000301C`, `ec68+event*4 |= mask`) bzw. `0x165660(...)`.
- Worker `0x123FF0` -> `0x124A74`: holt `0x4C7FC()` (Zeiger `0x40006B10`) und
  `0x4BFC4()` (`0x40006B0C`), prueft `cRam4000718A == 1`, `0x124990` sucht
  die Queue nach `F0 03`, `0x124920` baut die IPC-/Messagestruktur.
- `0x124C20` -> `0x124C00`: `0x40007A18 = ...`, `0x4000718A = 1`,
  registriert `0x1249F0` via `0x4C474` in `0x40006B08`.
- `0x4C530` liest `cRam40006B0E` am Ende und baut nur bei `== 0` die normale
  Antwort ueber `0x4C040`; bei 1 bleibt der Eventpfad aktiv.

**Nicht abschliessend geklaert:** welcher konkrete HU-/Linux-Prozess den
Event `0x77A50` bzw. die IPC-Struktur aus `0x124920` entgegennimmt und ob der
Zeiger `0x40006B10` den Prozess ueberquert. Die Zustellung an den Linux-
Handler `0x2AE14`/`0x2B118` ist statisch naheliegend, aber nicht bis zur
Antwort verfolgt. Kein Callback der RID-Tabelle startet direkt einen Prozess
oder schreibt eine Datei.

## 5. Weitere Setzer von `0x40006B0E = 1`

- `0x4FA1D0` aus `0xFA230`/`0xFA254` (RIDs F017/F022 in `0x4D7E0`).
- Callback `0xDAF34` (Zeile `0xDAF5C`, RID F1F).
- `0xDB11C` (RID F021, Option 2 -> `0x4C480`).
- `0xDB50C` (RID F026, Subfunktion 1 -> `0x4C480`).

Keiner davon startet einen Prozess oder schreibt eine Datei; F028 bleibt der
einzige Weg zu `debug_mode_manager`.

## 6. RID-Tabelle `0x4D7E0` (42 Eintraege, Stride 8)

Format: Callback u32 (BE), RID u16, Pad u16. Relevante Eintraege:

| # | Callback | RID | Bedeutung |
|---|---|---|---|
| 31 | `0xDB50C` | F026 | setzt Antwortlaenge 3, Subfunktion 1 -> `0x4C480` |
| 32 | `0xDDBC0` | F028 | Gate + `0x4C480` |
| 24 | `0xDB11C` | F021 | Option 2 -> `0x4C480` |
| 40 | `0xFA230` | F017 | setzt `0x40006B0E = 1` |
| 41 | `0xFA254` | F022 | setzt `0x40006B0E = 1` |

Die vollstaendige 42er-Tabelle und die Details der Analyse stehen in den
Arbeitsberichten der Analyse (nicht im Repo) bzw. in
`docs/gateway-gate-und-securityaccess-2026-12-24.md`.

## 7. Offene Punkte

1. Serielle Antwortbytes final gegen `0x4C83C`/`0x4CD7C`/`0x4C594`/`0x4C5A8`
   byteweise verifizieren.
2. HU-/Linux-Senke der Event-/IPC-Kette zuordnen.
3. `0x14AFE8` (SID 0x10) und indirekte Session-Aenderung ueber `0x14C478`.
4. Ghidra-Treffer `0x149D30` (`0x4005A524`) gegen Byte-Scan aufloesen.
5. Fuer 130_008.003 fehlen die Bytes; alle Aussagen gelten fuer 130_026_001.
