# Gateway-Gate und SecurityAccess im EntryNav-1-Gateway (24.12.2026)

Statische Analyse der SWFL-245C/245D/245E-Referenz **130_026_001** (Gateway, FADO,
ESOC; gemappte 1.310.720-Byte-Image ab VA 0x40000, SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`). Keine
Hardware, kein Frame an das Fahrzeug gesendet, kein Laufzeittest. Modulnamen laut
KIS (`26a_psdz_kis_static_metadata.md`): 245C Gateway, 245D Vehiclecontroller FADO,
245E Maincontroller ESOC. Alle Adressen sind VAs der Referenz.

## 1. Gate vor F028 (Callback 0xDDBC0)

- SID-0x31-Dispatch in 245C: Tabelle `0x148C18`, 16-Byte-Records, Record 8 =
  SID 0x31 -> `0x14C310`. `0x14C310` prueft Mindestlaenge 3, liest Subfunktion + RID;
  unbekannte RID -> `0x4CD2C`.
- `0x4CD2C` uebergibt Tabelle `0x4D7E0` mit 0x2A Records (Stride 8) an `0x4C530`.
  Record 32 @ `0x4D8E0` = `00 0D DB C0 F0 28 00 00` -> RID F028, Callback `0xDDBC0`.
- `0xDDBC0` (Subfunktion 1, Payloadlaenge 4, Aktivierungsbyte 1): Getter
  `0x14A09C` muss Byte `0x4005A524` = **0x60** liefern und Getter `0x14A0DC` Byte
  `0x4005A525` = **0x15**. Sonst bleibt der interne Zustand 0xF5; der gemeinsame
  Antwortbau `0x4C040` uebersetzt F5 in **NRC 0x7E** (F1->0x12, 2->0x13, 4->0x22,
  F6->0x33). Bei Erfolg: `0x4C480` setzt Event-Flag und ruft `0x77A50(0xB,4)`.
- Subfunktion 3 (Results) nimmt einen anderen Zweig (Laenge 3) ohne diese
  Byte-Paarung. Subfunktion 2 endet mit internem Zustand 0xF1.
- Getter-Fallback: ist `0x40007254` = 0, liefert `0x14A09C` Byte 1/Return 0 und
  `0x14A0DC` Byte 0.

## 2. Session (SID 0x10) und Antworttabelle

- Handler `0x14AFE8` (Tabelleneintrag SID 0x10): nur Subfunktion 1 und Laenge 1,
  sonst NRC 0x13; unbekannter Selektor -> NRC 0x12. Zustandswechsel wird ueber
  `0x14C478(aktueller Sessionbyte, neuer Selektor)` geprueft; Rueckgabe 0 oder 5 =
  erlaubt, sonst NRC 0x22. Gueltige Uebergaenge: 0x60 nur aus 1/3/0x60, 0x41 nur
  aus 3/0x41, 0x42 nur aus 2/3/0x41/0x42, 0x43 nur aus 0x41/0x43.
- Sessiontabelle `0x148D18`, 8 x 6 Byte: `01 00 13 88 00 32` / `02 00 27 10 00 5F` /
  `03 00 13 88 00 32` / `41 00 13 88 00 32` / `42 00 13 88 00 32` /
  `43 00 13 88 00 32` / `60 00 27 10 00 5F` / Null.
- Antwort 5 Byte: Subfunktion, High/Low aus Feld+4, High/Low aus (Feld+2)/10.
  Damit: `10 60` -> **`50 60 00 5F 03 E8`** (0x2710/10 = 0x03E8, 0x005F).
  `10 01` -> `50 01 00 32 01 F4`; `10 02`/`10 03` entsprechend 0x5F/0x32.
- Halter 0x4005A524 wird von SID 0x10 geschrieben; er ist Vorbedingung des
  F028-Gates. Der Level 0x15 wird erst von `0x14A110` nach erfolgreichem
  Key-Check gesetzt.

## 3. SecurityAccess (SID 0x27, Handler 0x14AD18)

- Verifier `0x14AD18` (SID-0x27-Record in `0x148C18`). Erste Abfrage bestimmt die
  Paritaet der Subfunktion (ungerade = Seed, gerade = Key). Leveltabelle
  `0x148D48`, 8 x 8 Byte: `00..` / `01 03 03 E8 03 08 84 00` / `13 03 13 88 03 08 84 00` /
  **`15 03 13 88 03 08 84 00`** / `11 ..` / `17 ..` / 2 Nullzeilen. Felder:
  Level, max. Fehlversuche 3, Delay (Big Endian, 1000 bzw. 5000), 3, Seed-Laenge 8,
  Key-Laenge **0x84 = 132**, 0.
- **Korrigierte Reihenfolge** (frueherer Zwischenstand war vertauscht):
  1. `10 60` -> `50 60 00 5F 03 E8`.
  2. `27 15 <4 Bytes>` (RequestSeed, ungerade, Payloadlaenge 5) -> `67 15` + 8-Byte-Seed.
  3. `27 16 <132 Byte Key>` (SendKey, gerade, Payloadlaenge 133) -> `67 16`.
  4. `31 01 F0 28 01`.
- Seed-Zweig: Levelbyte muss ungerade sein; aktuelle Session muss in `0x148D18`
  stehen. Ist der Level noch nicht entsperrt, werden die 4 Request-Bytes nach
  `0x4005A558` kopiert und `0x14C86C(level, 8, buf)` gerufen; das geht fuer
  0x15 ueber `0x4D248` -> `0x140764`. `0x140764` kopiert die 4 Bytes nach
  `0x40059325`, zieht vier Zufallswerte aus `0x156B18` (Register 0xfff3c004,
  `<<8 | <<0`), XORt mit der Chain `0x40000DD4..DE0`, ruft `0x4A2CC(8, 0x4005931D)`
  (= erster Zeiger in `0x180C40`) und kopiert das Ergebnis in den Antwortpuffer.
  Antwort: `*(byte*)(Level+5)+1` = 9 Byte; Seed auch in `0x4005A558`.
- Key-Zweig: Laenge muss `KeyLaenge+1` = 133 sein, und Subfunktion - Level == 1.
  `0x14C89C` -> `0x4D294` -> `0x140824(5, Key, 132)`; `0x140824` akzeptiert nur
  0x84 Bytes, kopiert nach `0x4005932C` und ruft
  `0x4A308(seed@0x4005931D, 4-Byte-Param@0x40059325, 0x1FFE45, 0, Level, Key, 0)`
  = zweiter Zeiger in `0x180C40`. Rueckgabe 0 = Erfolg.
- Erfolg: Zaehler `0x40007B39` = 0, `0x14A110(Levelbyte)` schreibt
  **`0x4005A525` = Level**; Antwort `67 16` (Laenge 1). Fehlschlag: Zaehler++,
  NRC 0x35; Zaehler == Max (3) -> NRC 0x36, Zustand `cRam4005A522` = 2; bei
  `0x4005A522` != 0 -> NRC 0x37; bei `0x4005A523` != 0 -> NRC 0x22.
- Weitere NRCs: 0x24 (u. a. Seed-Anfrage waehrend offener Challenge oder falsche
  Paritaet), 0x12 (unbekannter Selektor), 0x13 (Laenge), 0x31 (Sonderzweig der
  Level-Pruefung), 0x22/0x35/0x36/0x37 wie oben. Fuer den 0x60-Zugang ist 0x15
  der passende ungerade Level; nur das entsperrt das F028-Gate.

## 4. Offene Punkte / nicht belegt

- Seed-/Key-Algorithmus: `0x433D8` ist eine **Tabelle mit zwei Funktionszeigern**
  (`0x180C40` und `0x180C50`), nicht der Zeiger selbst. Die Zeiger stehen in
  RAM/IVPR; die eigentlichen Callbacks sind **BTLD-Code** (Shadow-Adressen, siehe
  `docs/btld-crypto-und-shadow-2026-12-25.md`): `0x1FFE45` = Flash `0x7FE45`,
  `0x1FFB94` = Flash `0x7FB94`, `0x1FB3BB` = Flash `0x7B3BB` (Shadow-Basis
  Datei-Sicht `0x1C0000` = Flash-Delta `0x180000`; die RSA-Tabellen unter
  `0x1FAF00` etc. liegen dagegen unter Delta `0x116600`, siehe BTLD-Bericht).
  Die BTLD-Pruefung
  `0x6D850` (Aufrufer `0xC9A6A`) kopiert 132 Byte nach `0x400047A0` und ruft
  `0xC1378`. Die Kette `0xC1378`/`0xC12F8`/`0xC1A00`/`0xC1860` ist eine
  **RSA-1024-Signaturpruefung mit e=3** (kein symmetrischer Keycheck, kein
  HMAC-SHA1): `0xC1860` = modulare Exponentiation, `0xC1A00` vergleicht die
  16-Byte-MD5 ueber (Seed, 4-Byte-Request, `0x1FFE45`) mit dem Ergebnis. Die
  fuenf 1024-Bit-Moduli stehen in BTLD ab Flash `0xE4900` (Abstand 0x8C, jeweils
  e=3 direkt danach). **Der Key ist damit nicht aus dem Seed berechenbar**; der
  private Schluessel liegt nicht in der Firmware. Einzelheiten im
  [BTLD-Bericht](btld-crypto-und-shadow-2026-12-25.md).
- `0x1FFE45` im Aufruf `0x4A308`: **kein** 245E-Zeiger, sondern der BTLD-Code bei
  Flash `0x7FE45` (5 Byte vor dem Funktionsprolog `0x7FE50`). Die 245E-Adresse
  `0x17FE45` (Blob nach `MostDiagnosticsDeviceList`) ist eine zufaellige
  Koinzidenz und nicht gemeint.
- 2460 ist **kein** Krypto (Sub-Layout der MP3-Daten, kein Code).
- Getestet ist nichts: weder 0x60 noch 0x15 wurden je gesendet; alle Frames sind
  aus dem Code abgeleitet. Die Bytes fuer 130_008.001/130_008.003 fehlen.
- Kontakt-Dokumente 28a/28b/28c/38 liegen uns nicht vor; 27d beschreibt nur die
  Gate-Logik, nicht den Key-Algorithmus.

## 5. Einordnung fuer die Findings

- Fuer die "neue Nutzer anlegen"-Luecke (PSM `CreateNewUser`/`DeleteUser`) ist
  das Gateway-Gate nicht noetig, aber es ist der Weg zu den Debug-Ports 1038,
  3490, 20000/20002 und 65200: erst `10 60`, dann `27 15`/`27 16` -> 0x15, dann
  F028. Der Seed/Key-Pfad ist damit die letzte offene Stelle vor F028.
- Quellen: `docs/sicherheitsbefunde-2026-12-24.md` (S3), `docs/root-ssh-exploit-2026-12-23.md`,
  `references/contact-2026-12-23/27d_entrynav_mcu_f028_dispatch_gate.md`.
