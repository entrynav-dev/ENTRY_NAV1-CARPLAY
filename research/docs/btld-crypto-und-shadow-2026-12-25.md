# BTLD-Krypto, SecurityAccess-Signatur und Shadow-Deltas (25.12.2026)

Statische Analyse der BTLD **00001ABA** (Stand 130_026_001, 786.432 Byte ab
Flash 0x40000, SHA-256
`06b89541818f26f8cc3cfcd4ef96c7e35f7788e6d1a85b924d911c15988ca896`) und des
Gateway-Images 245C/245D/245E (SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`).
Keine Hardware, kein Frame gesendet, kein Laufzeittest.

## 1. Verdikt

**Der SecurityAccess-Key ist nicht aus dem Seed berechenbar.** Die 132-Byte-
Antwort auf `27 15` ist eine **RSA-1024-Signatur mit oeffentlichem Exponenten
e = 3** ueber einen 16-Byte-MD5-Digest. Der private Schluessel liegt nicht in
der Firmware; die fuenf Moduli sind gewoehnliche 1024-Bit-RSA-Moduli ohne
gemeinsame Faktoren, ohne kleine Faktoren (getestet bis 2.000.000) und ohne
schwachen privaten Exponenten. Ein gueltiger Key erfordert Faktorisierung
oder den privaten Schluessel aus einer anderen Quelle.

Damit ist der "1-Click-Crack" fuer den SecurityAccess nicht moeglich. Was
tatsaechlich geht, steht in `docs/1-click-freund-2026-12-25.md` und
`docs/gateway-bypass-2026-12-25.md`.

**Nachtrag 26.12.2026 (Verifier vollstaendig geprueft):** Die 132-Byte-Antwort
auf `27 16` ist ohne privaten Schluessel nicht forgebar. Der Pfad ist
Gateway `0x14C89C`/`0x4D294` (Level 0x15 -> Selector 5) -> `0x140824` ->
`0x4A308`; BTLD `0xC1378` -> `0xC12F8` (Selector 5 -> Modul 3, Flash
`0xE4A18`, Exponent `0xE4A9C`, e=3) -> `0xC1A00` -> `0xC1860` -> `0xC19BC`.
Es wird rohe RSA-1024 gerechnet, das Ergebnis muss genau 4 Limbs (16 Byte)
haben und wird ueber alle 16 Bytes verglichen; es gibt kein PKCS#1-v1.5-
Padding und keinen ungeprueften Bereich. Die Hashgleichung lautet
`MD5(request4 || 00 00 1A BA || seed8)`; die 4-Byte-Konstante ist die
BTLD-ID `00001ABA` (Flash `0xE9845`), nicht Code bei `0x7FE45`. Die
MD5-Woerter werden in LSF-Limb-Reihenfolge verglichen. Der Perfect-Cube-Fall
hat nur etwa 2^-85 Wahrscheinlichkeit, der Seed kommt aus dem TRNG, und es
gibt keinen gueltigen Response zum Replay. Die fuenf Moduli sind 1024 Bit,
ohne Faktoren unter 2M, ohne Shared Primes und ROCA-negativ.
Rohbelege: `research/f028-crypto/README.md`, `scripts/f028_verify.py`.

## 2. Kette im BTLD

| Adresse | Rolle |
|---|---|
| `0x6D850` | Einstieg. Verlangt `r4 == 0x84` (132 Byte), kopiert die 132 Byte von `r5` nach `0x400047A0` (`0xC2210`) und ruft `0xC1378(r3=0x400023CC, r4=0x400023D4, r5=0x1FFE45, r6=0, r7=3, r8=0x400047A0, r9=0)`. Bei Rueckgabe 0: `0x40002C9C = 2`, Rueckgabe 0; sonst 1. |
| `0xC9A6A` | Aufrufer von `0x6D850` (`e_bl`), wertet Rueckgabe und Fehlerzaehler aus. |
| `0xC1378` | Prueft den BigInt-Count des Keys (`*r8 < 0x21`), baut den MD5 ueber drei Bloecke, legt den Digest nach `0x4000001C` und ruft `0xC12F8(3, 0, 0x400047A0, 0)`. |
| `0xC1FBC` | MD5-Wrapper: `0xC1D54` Init, `0xC1D98` Update, `0xC1ED0` Final. |
| `0xC12F8` | Schalter: 3 -> Modul `0x1FAF00`/Exponent `0x1FAF84`; 4 -> `0x1FAF8C`/`0x1FB010`; 5 -> `0x1FB018`/`0x1FB09C`; sonst Rueckgabe 3. |
| `0xC1A00` | Ruft `0xC1860(Base=0x400047A0, Exponent, Modul, Ergebnis=0x4000002C, Scratch=0x4000014C)`; verlangt Count 4 (16 Byte) und vergleicht per `0xC19BC` mit dem Digest. |
| `0xC1860` | Square-and-Multiply: `0xC1530` Bitlaenge, `0xC1558` Multiplikation, `0xC1650` Montgomery-Reduktion. |
| `0xC19BC` | Vergleich der 16-Byte-Ausgabe mit dem 16-Byte-MD5. |

MD5-Eingabe (aus dem Stacklayout in `0xC1378`): vier Byte @`0x400023D4`,
vier Byte @`0x1FFE45`, acht Byte @`0x400023CC`; Reihenfolge und Zuordnung
der Laengen 4/4/8 sind aus den Stack-Stores abgeleitet, nicht byteweise
nachverfolgt.

## 3. Oeffentliche Schluessel

Alle fuenf Objekte stehen zusammen ab Flash `0xE4900`, Stride `0x8C`:
4 Byte Limb-Count `0x20`, 1024-Bit-Modul (32 Big-Endian-Limbs), 4 Byte
Exponent-Count `0x01`, 4 Byte Exponent `0x00000003`.

| Flash-Modul | Shadow-Modul | Selektor in `0xC12F8` | Modul Anfang / Ende |
|---|---|---|---|
| `0xE4900` | `0x1FAF00` | 3 | `63 f1 8f 37 ... bc 57 c2 e9` |
| `0xE498C` | `0x1FAF8C` | 4 | `74 d9 58 75 ... b7 58 85 7d` |
| `0xE4A18` | `0x1FB018` | 5 | `32 20 20 33 ... a8 5a ea 86` |
| `0xE4AA4` | `0x1FB0A4` | kein Zweig | `db 12 06 d3 ... e1 4f 5c 19` |
| `0xE4B30` | `0x1FB130` | kein Zweig | `56 6e 36 e9 ... af 7b 19 80` |

Weitere RSA-artige Bloecke: Flash `0xE9594` (`00 00 00 20 3b 4a f0 a1 ...`)
und `0xE9844` (`06 00 00 1a ba 82 1a 01 00 00 00 20 d9 61 18 4f ...`),
Rolle nicht geklaert.

## 4. Shadow-Deltas: zwei verschiedene Basen

Frueher stand pauschal "Shadow-Basis 0x1C0000, Delta 0x180000". Das ist zu
grob: je nach TLB-Eintrag gilt ein anderes Delta.

| Shadow-Adresse | Delta | Flash-Adresse | Inhalt |
|---|---|---|---|
| `0x1FFE45` | `0x180000` | `0x7FE45` | Code-Bereich, 5 Byte vor Prolog `0x7FE50` (`18 21 06 d0`) |
| `0x1FFB94` | `0x180000` | `0x7FB94` | Code (`00 80 1b c1 ...`, Prolog-artig) |
| `0x1FB3BB` | `0x180000` | `0x7B3BB` | Code (`f1 00 04 44 44 18 21 06 f0 ...`) |
| `0x1FAF00` | `0x116600` | `0xE4900` | RSA-Modul 1 |
| `0x1FAF84` | `0x116600` | `0xE4984` | Exponent 1 |
| `0x1FB1CC` | `0x116600` | `0xE4BCC` | MD5-Shift-Tabelle |
| `0x1FB1E0` | `0x116600` | `0xE4BE0` | MD5-K-Tabelle |

Begruendung: `0xC12F8` nutzt die Modul-Adressen als Datenzeiger, `0xC1378`
nutzt `0x1FFE45` ebenfalls als Datenzeiger (4 Byte fuer den MD5). Unter
Delta `0x180000` faellt `0x1FFE45` auf `0x7FE45` im Code; unter Delta
`0x116600` faellt `0x1FAF00` auf `0xE4900` in die RSA-Tabelle. Welche 4 Byte
tatsaechlich gehasht werden (`01 c3 f1 00` bei `0x7FE45` oder `00 00 1A BA`
bei `0xE9845`), ist offen; ohne privaten Schluessel ist das fuer einen Angriff
ohne Belang, fuer eine Signaturpruefung aber relevant.

Die TLB-Eintraege in `0x6A690`/`0x47140` mappen unter anderem
`0x1000xxxx -> 0xC000500` (mit `0xFFF0xxxx`), `0x1001xxxx -> 0xC000700`,
`0x1002xxxx -> 0xC000700`, `0x1003xxxx -> 0xC000500`,
`0x1011xxxx -> 0xC000500`; `0x6A690` setzt IVPR ueber `0xE3BE0` auf
`0x180000`, nullt `0x40004620..0x4007949C` und kopiert `0x1D64` Byte von
`0x1FB3BB` nach `0x400028BF`.

## 5. Seed-Erzeugung (BTLD und Gateway)

- BTLD `0x6D7A4` (Seed-Generator, Gegenstueck zu `0x140764` im Gateway):
  kopiert 4 Byte nach `0x400023CC+8`, klemmt `r4` auf 8, zieht vier
  Zufallsworte ueber `0xCD1F8`, XORt mit der Chain `0x40000DD4`, speichert
  `0x40000494..4A0`, ruft `0xC2194(len, 0x400023CC)` und `0xC2210`.
- Gateway `0x140764` (aus `0x4D248`, Level 0x15): kopiert die 4 Request-Bytes
  nach `0x40059325`, vier Zufallswerte aus `0x156B18` (Register `0xfff3c004`),
  XOR mit Chain `0x40000DD4..DE0`, `0x4A2CC(8, 0x4005931D)`; Ergebnis in den
  Antwortpuffer; Antwortlaenge `*(byte*)(Level+5)+1` = 9 Byte; Seed auch in
  `0x4005A558`.
- Der Seed ist also echt zufaellig und wird nicht aus einer Kennung abgeleitet;
  er hilft nur beim Signieren, nicht beim Key-Berechnen.

## 6. Was das fuer den Zugang bedeutet

1. `27 16 <132 Byte>` ist ohne privaten Schluessel nicht zu bestehen. Maximal
   drei Versuche (`0x148D48`: 3, Delay 5000 ms), danach NRC 0x36 und Zustand
   `cRam4005A522 = 2` (Lockout).
2. Es gibt keinen symmetrischen Keycheck, keinen HMAC-SHA1 und keinen
   aus dem Seed abgeleiteten Schluessel - die fruehere Hypothese ist damit
   widerlegt.
3. Gateway-Bypass-Optionen (Optionsbyte != 0x01, Subfunktion 3) umgehen das
   Gate innerhalb von `0xDDBC0`; sie liefern aber nur Status/Stop und kein
   `start`. Details: `docs/gateway-bypass-2026-12-25.md`.
4. Der praktikable Root-Pfad bleibt lokal (PSM-LPE, systemd1, setuid-BusyBox)
   oder ein anderer Kanal, nicht der SecurityAccess.

## 7. Offene Punkte

- Geklaert (Nachtrag): `0xC19BC` vergleicht alle 16 Digest-Bytes; der
  Ergebnis-Count muss 4 sein.
- Geklaert (Nachtrag): Hash ist `MD5(request4 || 00 00 1A BA || seed8)`,
  Vergleic in LSF-Limb-Reihenfolge.
- Geklaert (Nachtrag): Level 0x15 nutzt Selector 5/Modul 3; der BTLD-Wrapper
  `0x6D850` nutzt Selector 3.
- Loader-Regel, die Shadow `0x1FAFxx` auf Flash `0xE49xx` abbildet, nur aus
  dem Delta `0x116600` abgeleitet; kein Boot-/Relocation-Code verfolgt.
- Geklaert (Nachtrag): rohe RSA-1024, kein Padding, voller 16-Byte-Vergleich;
  keine e=3-Padding-Luecke.
- Fuer 130_008.003 fehlen die passenden BTLD-Bytes; alle Aussagen gelten fuer
  130_026_001.
