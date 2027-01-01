# F028 SecurityAccess: RSA-Verifier, Padding und Forgeability (2026-12-26)

Projekt: `/workspace/carplay-f31-entrynav`, Ziel-Firmware BTLD 00001ABA
130_026_001. Analyse ausschliesslich statisch aus PSdZData-SWE und dem
rekonstruierten Gateway-Image. Keine Hardware, kein Frame an ein Fahrzeug.

## 0. Ergebnis

**Die 132-Byte-Antwort auf `27 16` ist ohne privaten Schluessel nicht forgebar
(nein).** Es gibt keine Padding-Luecke: Der Verifier rechnet eine **rohe
RSA-1024-Potenz mit e=3** und vergleicht das Ergebnis **vollstaendig** mit
einem 128-Bit-MD5-Digest. Es wird kein PKCS#1-v1.5-Padding geprueft und es
gibt keinen ungeprueften Restbereich, den ein e=3-Angriff (Bleichenbacher)
ausnutzen koennte.

Die konkrete Gleichung fuer Level 0x15 lautet:

```
sig^3 mod n3 == M
M = BE32(md5[0:4]) + BE32(md5[4:8])*2^32
  + BE32(md5[8:12])*2^64 + BE32(md5[12:16])*2^96
md5 = MD5(request4 || 00 00 1A BA || seed8)
```

`n3` ist der 1024-Bit-Modul bei Flash `0xE4A18` (Shadow `0x1FB018`). `M` ist
der MD5-Digest, dessen vier 4-Byte-Woerter in der Reihenfolge des Bigint-
Speichers (LSF-Limbs) verglichen werden; als 128-Bit-Big-Endian-Zahl ist das
die Wortfolge `md5[12:16] || md5[8:12] || md5[4:8] || md5[0:4]`.

Ein Angreifer braucht daher eine 1024-Bit-Zahl `sig` mit
`sig^3 mod n3 = M`. Das ist RSA-Inversion bzw. eine modulare Kubikwurzel.
Ohne Faktorisierung von `n3` oder den privaten Schluessel ist dafuer kein
Verfahren bekannt. Die fuenf Moduli sind 1024-Bit, ungerade, teilen keine
Faktoren, sind nicht ROCA-anfaellig und haben keine kleinen Faktoren
(siehe Abschnitt 7).

## 1. Gateway-Pfad: Level -> Selector -> BTLD

Die Leveltabelle des Gateway 245C (`0x148D48`) enthaelt fuer Level 0x15 den
Record `15 03 13 88 03 08 84 00`: max. 3 Versuche, Delay 0x1388 (5000 ms),
Seed-Laenge 8, Key-Laenge 0x84 (132 Byte). Der Key-Pfad waehlt den Selector
nicht aus dem Key, sondern aus dem Level:

| Stelle | Funktion |
|---|---|
| `0x14C89C` | Level 0x01 oder 0x11 -> `0x140824(selector=3, key_len, key_ptr)`; sonst `0x4D294`. |
| `0x4D294` | Level 0x13 -> `0x140824(selector=4, ...)`; Level 0x15 -> `0x140824(selector=5, ...)`. |
| `0x140824` | Argumente `(r3=selector, r4=key_len, r5=key_ptr)`. Prueft `r4 == 0x84`, kopiert den 132-Byte-Key von `r5` nach `0x4005932C`, ruft `0x4A308(seed@0x4005931D, param@0x40059325, 0x1FFE45, 0, selector, key@0x4005932C, 0)`. |
| `0x4A308` | Indirekter Callback `*(0x400033D8)+4`; reicht die sieben Argumente unveraendert weiter. Rueckgabe 0 = Erfolg. |

Der Callback erhaelt also:

```
r3 = seed pointer       (8 Byte, 0x4005931D)
r4 = request pointer    (4 Byte, 0x40059325, die vier Bytes nach 27 15)
r5 = 0x1FFE45           (4-Byte-Konstante, siehe Abschnitt 4)
r6 = 0
r7 = selector           (Level 0x15 -> 5)
r8 = key pointer        (132 Byte, 0x4005932C)
r9 = 0
```

Genau diese sieben Argumente erwartet die BTLD-Funktion `0xC1378`: sie speichert
`r6` als 0, `r7` als Selector, `r8` als Key-Pointer und `r9` als State-Pointer.
Der BTLD-interne UDS-Wrapper `0x6D850` ruft dieselbe Funktion `0xC1378` mit
lokalen Puffern (`0x400023CC`/`0x400023D4`/`0x400047A0`) und festem Selector 3
auf; das ist der BTLD-eigene Level-0x11-Pfad, nicht der Gateway-Pfad. Beide
Pfade enden in `0xC1378`. (Die Laufzeitadresse des Callback-Ziels ist indirekt;
die Argument- und Datenflussanalyse ist mit `0xC1378` konsistent und der
einzige BTLD-Verifier mit dieser Signatur.)

Wichtig fuer Level 0x15: **Selector 5, nicht 3.** Damit wird Modul Nummer 3
verwendet, nicht der erste Modul.

## 2. BTLD-Verifierkette

| Adresse | Rolle |
|---|---|
| `0xC1378` | Verifier-Einstieg. Prueft den Bigint-Count des Keys (`*r8 < 0x21`, also max. 32 Limbs), baut den MD5 ueber drei Puffer und ruft `0xC12F8(selector, 0, key, state)`. Rueckgabe 0 = Erfolg, 4 = Fehler, sonst 3/4. |
| `0xC12F8` | Selector-Schalter. 3 -> Modul `0x1FAF00`, Exponent `0x1FAF84`; 4 -> `0x1FAF8C`/`0x1FB010`; 5 -> `0x1FB018`/`0x1FB09C`; sonst Rueckgabe 3. |
| `0xC1A00` | Ruft `0xC1860(0, key, exponent, result@0x4000002C, modulus, scratch@0x4000014C, 0)`; verlangt danach **genau 4 Limbs** im Ergebnis und vergleicht mit `0xC19BC` gegen den Digest. |
| `0xC1860` | Square-and-Multiply. Ergebnis startet als Bigint `{count=1, limb=1}`; Exponenten-Laenge via `0xC1530`; Multiplikation `0xC1558`; Modulo-Reduktion `0xC1650`. Kein Padding, keine Hash-Verifikation. |
| `0xC19BC` | Vergleich von 4 Ergebnis-Limbs (je 32 Bit) gegen die 16 Digest-Bytes. Vergleicht alle 16 Bytes; bei der ersten Abweichung Rueckgabe 4, nach dem letzten Byte Rueckgabe 0. |

Der Selector-5-Zweig in `0xC12F8` (Auszug aus der Disassembly):

```
0xC1350  se_addi r4,0x10          ; r4 = 0x4000000C + 0x10 = 0x4000001C (Digest)
0xC1352  e_add16i r6,r31,0x118    ; 0x1FAF00 + 0x118 = 0x1FB018 (Modul 3)
0xC1356  e_add16i r7,r31,0x19c    ; 0x1FAF00 + 0x19C = 0x1FB09C (Exponent 3)
0xC135a  se_mr r3,r30
0xC135c  se_mtar r8,r29
0xC135e  e_bl 0xC1A00
```

`0xC1A00` (State=0-Zweig):

```
0xC1A86  r6 = 0x4000002C          ; Ergebnis-Bigint
0xC1A8A  r8 = 0x4000014C          ; Scratch
0xC1A8E  r4 = digest              ; 0x4000001C
0xC1A90  r5 = exponent
0xC1A92  r7 = modulus
0xC1A94  r9 = 0
0xC1A98  bl 0xC1860
0xC1A9C  lwz r7,0x20(r31)         ; Ergebniscount an 0x4000002C
0xC1A9E  cmpi r7,4
0xC1AA0  beq compare
0xC1AA2  li r3,4                  ; Count != 4 -> Fehler
0xC1AA6  r3 = 0x4000002C
0xC1AAA  r4 = digest
0xC1AAC  bl 0xC19BC
```

`0xC19BC` vergleicht pro Limb `i = 0..3`:

```
r30 = lwz 0x4(result + 4*i)       ; Limb i, 32 Bit, Big-Endian geladen
fuer j = 0..3:
    if digest[4*i+j] != (r30 >> (24-8*j)) & 0xFF: return 4
return 0
```

## 3. Digest-Eingabe und Reihenfolge

`0xC1378` legt auf dem Stack zwei Arrays an:

```
ptr[0] = r4, len[0] = 4
ptr[1] = r5, len[1] = 4
ptr[2] = r3, len[2] = 8
```

und ruft `0xC1FBC(0, 3, ptr, len, 0x4000001C, 0)`. `0xC1FBC` ist ein
Standard-MD5-Wrapper: `0xC1D54` initialisiert mit den RFC-1321-Konstanten
`0x67452301`, `0xEFCDAB89`, `0x98BADCFE`, `0x10325476`; die Shift-/K-Tabellen
liegen ab Flash `0xE4BD8`/`0xE4BE8`; `0xC1D98` verarbeitet die drei Puffer
sequenziell; `0xC1ED0` finalisiert und schreibt die vier State-Woerter
little-endian, also den ueblichen 16-Byte-MD5-Digest.

Fuer den Gateway-Aufruf (`r3=seed`, `r4=request`, `r5=Konstante`) ist die
Reihenfolge damit:

```
MD5( request[4] || Konstante[4] || seed[8] )
```

Nicht `seed || request || Konstante`. Die fruehere Kurzform "(Seed,
4-Byte-Request, BTLD-Konstante)" war ungenau; die tatsaechliche Reihenfolge
ist Request, Konstante, Seed.

### 3.1 Die 4-Byte-Konstante ist die BTLD-ID 00001ABA

`r5 = 0x1FFE45` ist ein Zeiger in das Daten-Shadow-Fenster. Die Shadow-Basis
ist **nicht** durchgaengig `+0x180000`; die RSA-/Tabellendaten liegen unter
`+0x116600`:

| Shadow | Flash | Inhalt |
|---|---|---|
| `0x1FAF00` | `0xE4900` | Modul 1 (Count 0x20 + 128 Byte) |
| `0x1FAF84` | `0xE4984` | Exponent `{1, 3}` |
| `0x1FB018` | `0xE4A18` | Modul 3 |
| `0x1FB09C` | `0xE4A9C` | Exponent `{1, 3}` |
| `0x1FFE45` | `0xE9845` | **`00 00 1A BA` = BTLD-ID 00001ABA** |
| `0x1DE598` | `0xC7F98` | Leveltabelle des BTLD-UDS-Handlers |

Belege: An `0xE4984`, `0xE4A10` und `0xE4A9C` stehen jeweils exakt
`00 00 00 01 00 00 00 03` (Count 1, Wert 3); die Leveltabelle bei `0xC7FA0`
enthaelt den Record `11 FF 00 00 FF 08 84 00` (Level 0x11, Seed-Laenge 8,
Key-Laenge 0x84). Die Alternative `+0x180000` wuerde `0x1FFE45` auf
`0x7FE45` legen, mitten in eine VLE-Instruktion; `0x1FAF00` auf `0x7AF00`
(Code). Das ist fuer Datenzeiger unplausibel. `0xE9845` enthaelt dagegen die
BTLD-ID; dieselbe 8-Byte-Folge `06 00 00 1A BA 82 1A 01` steht auch im
SWE-Description-Block bei `0xFFE44`. Die ID ist damit gesichert.

Die gehashten vier Bytes sind `00 00 1A BA` (Bytes, nicht als Integer
interpretiert).

## 4. Key- und Ergebnisformat (Bigint, Endianness)

Bigint-Objekt im BTLD:

```
offset 0:  uint32 count (Big-Endian, Anzahl 32-Bit-Limbs)
offset 4:  count * uint32 Limb, **least-significant limb first**
           jeder Limb selbst Big-Endian (lwz)
```

`0xC1530` (Bitlaenge) laedt den **letzten** Limb als hoechsten Limb; das
bestaetigt LSF-Reihenfolge. Der 132-Byte-Key ist daher:

```
00 00 00 20 || limb[0] || limb[1] || ... || limb[31]
```

mit `limb[0]` = niederwertigste 32 Bit. Fuer eine Standard-Big-Endian-
Signatur `S[0..127]` ist der Body also
`S[124:128] || S[120:124] || ... || S[0:4]`.

`0xC1378` laesst Counts 0..32 zu (`*key < 0x21`); der Gateway-Pfad erzwingt
vorher die Gesamtlaenge 132. Fuer eine Signatur mit voller 1024-Bit-Breite ist Count 32; der Verifier akzeptiert
aber jeden Count von 0 bis 32. Die Pruefung des **Ergebnis**-Counts ist dagegen exakt: `0xC1A00` verlangt
`count == 4`, also ein 16-Byte-Ergebnis (< 2^128). Damit werden die oberen
896 Bit des 1024-Bit-RSA-Ergebnisses auf Null geprueft.

Der Vergleich in `0xC19BC` bewertet die vier 32-Bit-Limbs in LSF-Reihenfolge
gegen `digest[0:16]`. Daraus folgt die in Abschnitt 0 angegebene
Wort-Reihenfolge; die uebliche Big-Endian-Interpretation des MD5-Digests
(`int.from_bytes(md5, 'big')`) ist **nicht** die erwartete Zahl.

Beispiel (`request = 00000000`, `seed = 0000000000000000`):

```
MD5      = 05515720295fbc034edadddb8027c737
erwartet = 0x8027c7374edadddb295fbc0305515720
```

## 5. Padding und Vergleich: keine Bleichenbacher-e=3-Luecke

- **Kein PKCS#1 v1.5.** Weder `00 01 FF ... 00` noch `DigestInfo`/ASN.1
  werden geprueft. `0xC1860` ist reine modulare Exponentiation.
- **Kein Raw-Prefix-Check.** Der Verifier vergleicht nicht nur die unteren
  Bytes. `0xC1A00` verlangt zuerst `count == 4` (die Hochbits muessen null
  sein) und `0xC19BC` vergleicht danach alle 16 Bytes.
- **Kein ungepruefter Suffix.** Es gibt keinen Bereich, in den ein
  e=3-Angreifer beliebige Bytes schreiben koennte. Der gesamte 1024-Bit-Wert
  ist auf die eine 128-Bit-Zahl festgelegt.
- **Vergleichslogik.** `0xC19BC` bricht beim ersten abweichenden Byte ab und
  liefert 4; nur nach 16 gleichen Bytes liefert es 0. Kein Prefix-Accept,
  kein `memcmp` mit zu kurzer Laenge, kein Teilvergleich.
- **Fehlerfaelle.** Count des Keys > 32 -> Rueckgabe 4; Ergebnis-Count != 4 ->
  Rueckgabe 4; Digest-Abweichung -> 4; Selector nicht 3/4/5 -> 3.

Die fehlende Polsterung ist hier **kein** Vorteil fuer den Angreifer, weil die
Nachricht nicht frei waehlbar ist und der Verifier exakt den ganzen
128-Bit-Wert prueft. Der klassische e=3-Angriff braucht eine gepruefte
Praefix-Struktur mit ungeprueftem Rest oder eine frei gewaehlte kleine
Nachricht; beides fehlt.

## 6. Forgeability: Was e=3 noch erlauben wuerde

Die einzige e=3-spezifische Abkuerzung fuer eine kleine Nachricht ist der
**Perfect-Cube-Fall**: Ist `M` eine exakte Kubikzahl als Integer, dann ist
`sig = M^(1/3)` (etwa 43 Bit) eine gueltige Signatur, weil `sig^3 = M < n`
ohne Modulo-Reduktion. Der Key-Count darf dafuer 1 oder 2 sein; `0xC1378`
akzeptiert das. Der Verifier prueft nur das Ergebnis, nicht die Groesse der
Signatur.

Fuer einen zufaelligen 128-Bit-Digest ist die Wahrscheinlichkeit, dass `M`
eine Kubikzahl ist, etwa

```
Anzahl Kubikzahlen < 2^128 = 2^(128/3) ~ 2^42.67
P ~ 2^42.67 / 2^128 = 2^-85.33
```

Ueber den 4-Byte-Request vor dem Seed gibt es nur 2^32 Moeglichkeiten; selbst
wenn der Angreifer den Seed kennen wuerde, waere die Erfolgswahrscheinlichkeit
nach 2^32 Requests nur etwa 2^-53. Der Request wird vor dem Seed gesendet und
ist damit nicht adaptiv; ein erneuter `27 15` waehrend einer offenen Challenge
wird laut Gateway-Handler `0x14AD18` mit NRC 0x24 abgelehnt. Der Seed kommt
aus dem Gateway-RNG. Ein solcher Angriff ist nicht praktikabel.

Weitere gepruefte Kandidaten:

| Kandidat | Ergebnis |
|---|---|
| Laxes PKCS#1-Padding | Nicht vorhanden; kein Prefix-Check, kein ungepruefter Rest. |
| Nur untere Bytes vergleichen | Nein; `count == 4` und alle 16 Bytes. |
| Fehlende Laengenpruefung | Nein: Gateway 132 Byte, BTLD Count <= 32, Ergebnis Count == 4, UDS-Payload 133 Byte. |
| 0/1/Negativwerte | `sig = 0` -> Ergebnis 0, Count 0; `sig = 1` -> Count 1; `0xC1A00` lehnt vor dem Vergleich ab. Count ist unsigned und auf 32 begrenzt. |
| Replay / Seed-Wiederverwendung | Seed ist 8 Byte aus TRNG + Chain; `0xC2194` setzt zusaetzlich das MSB des letzten Seed-Bytes auf 1 (63 zufaellige Bit). Kein gueltiger Response im Projekt vorhanden; Replay braucht einen solchen fuer exakt denselben Seed und Request. |
| Ausnahmen / State-Resume | `0xC1378`/`0xC1A00`/`0xC1860` haben State-Pfade, aber Gateway und BTLD-Wrapper uebergeben `state = 0`. Im State-0-Pfad wird immer `0xC1860` -> Count-Pruefung -> `0xC19BC` durchlaufen. Kein Erfolg ohne Vergleich. |
| Modul-Faktorisierung | Siehe Abschnitt 7; keine schwachen Moduli gefunden. |
| Private Key im Image | Nein; BTLD/Gateway enthalten nur die oeffentlichen Moduli/Exponenten. Der private Schluessel liegt beim Diagnose-Tester bzw. beim Hersteller. |

## 7. Modulpruefungen

Alle fuenf Moduli (Flash `0xE4900` + i*0x8C) wurden mit dem korrigierten
LSF-Limb-Parser geprueft. Ergebnis: 1024 Bit, ungerade, zusammengesetzt
(Miller-Rabin mit 15 Basen), kein Faktor <= 2.000.000 (Trial Division),
keine perfekte Potenz, Fermat 50.000 Iterationen negativ, Pollard p-1 mit
B1=200.000 negativ, ROCA-Diskretlog-Fingerprint (Primorial bis 167, exakter
Dlog-Test des crocs-muni-Detektors) negativ, paarweise GCD = 1.

Die fuenf Moduli sind in den BTLD-Versionen 010_006_018, 130_016_001 und
130_026_001 **identisch** (bei 010_006_018 liegt die Tabelle bei `0xE4070`,
sonst `0xE4900`). Ein Shared-Prime-Angriff ueber Firmware-Versionen bringt
daher nichts. Die Moduli 4 und 5 (Flash `0xE4AA4`, `0xE4B30`) werden von
`0xC12F8` nicht ueber die Selector-Zweige 3/4/5 erreicht; die Level 0x15
verwendet Modul 3.

Fuer alle Moduli gilt `n mod 3 = 1`. Fuer e=3 ist die Kubikabbildung auf
Z_n genau dann eine Bijektion, wenn `gcd(3, phi(n)) = 1`; das erfordert
**beide** Primzahlen `p == 2 (mod 3)` und `q == 2 (mod 3)` (dann ist
`n == 1 mod 3`). Der Fall beider Primzahlen `1 mod 3` ergibt ebenfalls
`n == 1 mod 3`, dann ist aber `gcd(3, phi(n)) = 3` und nur 1/9 der Digests
waeren Kubikzahlen; der Tester muesste in diesem Fall Seeds wiederholen,
bis ein signierbarer Digest kommt. Aus `n mod 3 = 1` allein ist die Frage
also nicht entscheidbar. Fuer die Forgeability macht es keinen Unterschied:
In beiden Faellen braucht der Angreifer eine Kubikwurzel modulo n fuer den
konkreten Digest; ohne Faktorisierung ist keine praktikable Methode bekannt.

## 8. Bedingungen fuer einen erfolgreichen Angriff

Ohne eine der folgenden Bedingungen bleibt der F028-Gate zu:

1. **Faktorisierung von Modul 3** (oder eines der anderen Moduli, falls
   ein anderer Weg Level 0x15 setzt) oder **privater Schluessel** aus dem
   Hersteller-/Diagnosewerkzeug. Dann ist `sig = M^d mod n` mit
   `d = 3^-1 mod phi(n)` berechenbar, und der 132-Byte-Key ist trivial.
2. **Gueltiger Response + Seed-Replay.** Dazu muesste ein legitimer
   `27 16`-Response mitgeschnitten worden sein und der Seed muesste sich
   wiederholen bzw. kontrollierbar sein. Der Seed hat 63 zufaellige Bit;
   im Projekt existiert kein solcher Response.
3. **Fault Injection / Speicherzugriff** auf die Vergleichs- oder
   Gate-Bytes (z.B. `0x4005A525 = 0x15` direkt schreiben). Das ist kein
   kryptographischer Angriff und wurde hier nicht getestet.
4. **Anderer Codeexec-/Schreibweg** in die HU, der die Gate-Bytes setzt,
   ohne `27 16` zu bestehen. Das liegt ausserhalb des Verifier-Pfads.

Nicht ausreichend: MD5-Kollisionen (man braucht eine gueltige Signatur fuer
den kollidierenden Digest), ein perfect-cube-Digest (2^-85), 0/1-Antworten,
laengere/kuerzere Keys (Laengenpruefungen), oder ein Replay ohne bekannten
gueltigen Response.

## 9. Artefakte

Unter `research/f028-crypto/`:

| Pfad | Inhalt |
|---|---|
| `bin/btld_va.bin` | 1 MiB gepaddetes BTLD-Image (0x40000 Nullbytes + 786.432 Byte Flash), direkte VA-Adressierung. |
| `bin/btld_130_026_001_flash.bin` | Rohes 786.432-Byte-BTLD-Image, SHA-256 `06b895...c896`. |
| `bin/btld_1aba_130_016_001_flash.bin`, `bin/btld_1aba_010_006_018_flash.bin` | Aeltere BTLD-Staende fuer den Shared-Prime-Vergleich. |
| `scripts/f028_verify.py` | Digest, Key-Extraktion, 132-Byte-Verifier, Trivial-Signatur-Test, Toy-RSA-Selftest. |
| `scripts/weakness_checks.py` | Miller-Rabin, Trial Division, GCD, Perfect Power, Fermat, Pollard p-1, ROCA-Dlog. |
| `analysis/` | Ghidra-/Decompiler-Logs, Extraktions- und Pruefausgaben. |
| `analysis/moduli.json` | Die fuenf Moduli in Hex. |

Beispiele:

```bash
cd /workspace/carplay-f31-entrynav/research/f028-crypto

# ID, Level-Mapping und die fuenf Moduli
python3 scripts/f028_verify.py extract

# Digest und erwartete 128-Bit-Zahl fuer Request/Seed
python3 scripts/f028_verify.py digest \
  --request 00000000 --seed 0000000000000000

# Einen 132-Byte-Response pruefen (Hex oder Datei)
python3 scripts/f028_verify.py verify --level 0x15 \
  --request 11223344 --seed 0102030405060708 --key <264-hex-chars>

# Triviale Signaturen (0, 1, kleine Werte, Perfect-Cube) testen
python3 scripts/f028_verify.py attempt \
  --request 00000000 --seed 0000000000000000

# Format-Selbsttest mit einem Toy-RSA-1024-e=3-Key
python3 scripts/f028_verify.py selftest

# Schwachstellenpruefung der Moduli
cd scripts && python3 weakness_checks.py
```

Der `selftest` erzeugt einen Toy-RSA-Key mit e=3, signiert die
wort-geordnete MD5-Zahl und prueft, dass der Verifier sie akzeptiert und
die uebliche Big-Endian-MD5-Interpretation ablehnt. Die echten Moduli
werden dabei nicht signiert; ein Toy-Key kann den Ziel-Verifier nicht
taeuschen.

## 10. Grenzen / offene Punkte

- Alle Ergebnisse sind statisch. Das Callback-Ziel hinter
  `*(0x400033D8)+4` wurde nicht zur Laufzeit gelesen; die Argument- und
  Datenflussanalyse passt exakt auf `0xC1378`. Falls dazwischen ein Thunk
  liegt, reicht er die Argumente unveraendert weiter.
- Die Shadow-Zuordnung `0x1FFE45 -> 0xE9845` ist aus den Exponenten- und
  Leveltabellen belegt, nicht aus einem Laufzeit-TLB-Dump. Die Alternative
  `0x7FE45` waere eine VLE-Instruktion mitten im Befehl und ist fachlich
  ausgeschlossen.
- Es wurde nicht bis zur Faktorisierung bewiesen, dass die Moduli sicher
  sind; 1024-Bit-RSA liegt aber oberhalb des oeffentlichen Faktorisierungs-
  records (RSA-250, 829 Bit, 2020). Ein neuer mathematischer Durchbruch
  oder ein privater Schluessel-Leak wuerde das Ergebnis aendern.
- Die BTLD-eigene Image-Signatur bei `0xFFE4C` liess sich mit den fuenf
  SecurityAccess-Moduli und einfacher Segment-MD5 nicht verifizieren; sie
  nutzt vermutlich einen anderen Schluessel/Padding-Pfad (Boot-ROM). Das
  beruehrt den `27 16`-Verifier nicht.
- Kein Test gegen Hardware, kein Frame an ein Fahrzeug, kein
  Hardware-RNG-Test, keine Fault-Injection.
