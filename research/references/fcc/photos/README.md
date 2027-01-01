# FCC-Internal-Photos RX2EN2 (Magneti Marelli / Marelli Europe EN2)

**Abruf und Auswertung: 2026-12-20.** Alle Dateien in diesem Ordner stammen aus dem öffentlichen FCC-Exhibit **„Internal photo“, Document ID 2678197**, zu **FCC ID RX2EN2** (Applicant: Marelli Europe S.p.A., früher Magneti Marelli S.p.A.; Produktcode EN2; Equipment Class „Bluetooth Module“). Es sind **keine** Fotos der 145-Seiten-Spezifikation und keine neuen Messungen.

## Quelle und Beschaffungsweg

- FCC-OET-Exhibitliste (öffentlich, erreichbar):
  <https://apps.fcc.gov/oetcf/eas/reports/ViewExhibitReport.cfm?mode=Exhibits&RequestTimeout=500&calledFromFrame=N&application_id=FxYpVW4vym4wbiJxUAOtYw%3D%3D&fcc_id=RX2EN2>
- Exhibit-Metadatenseite: <https://fccid.io/RX2EN2/Internal-Photos/Internal-photo-2678197>
  – 6 Seiten, PDF 3.983.906 Bytes, erstellt 2015-07-02, eingereicht 2015-07-14, verfügbar 2016-01-11; SHA-256 laut Portal: `a3a7686bfa6d57590cbe761b56144db76ca78b0fe20abf7caba54de0d23da504`.
- **Tatsächlich geladene Datei:** Wayback-Snapshot von fcc.report:
  <https://web.archive.org/web/20250109112804id_/https://fcc.report/FCC-ID/RX2EN2/2678197.pdf>
  (Original-URL <https://fcc.report/FCC-ID/RX2EN2/2678197.pdf>, CDX-Snapshot 2025-01-09; Abruf 2026-12-20). Der Wayback-Response war gzip-kodiert; mit `curl --compressed` kommen exakt 3.983.906 Bytes an.
- **Direktzugriffe:** `fccid.io`-Seiten/PDFs, `fcc.report` und `apps.fcc.gov/eas/GetApplicationAttachment.html?id=2678197` lieferten per curl **HTTP 403** (Cloudflare/Akamai). Die fccid.io-Metadatenseite war zeitweise über `web_fetch` bzw. `https://r.jina.ai/<URL>` lesbar. `r.jina.ai` auf das gescannte Foto-PDF lieferte nur Metadaten und „keine Bilder“ – keine Bild-URLs.
- Die fccid.io-Exhibitliste führt zusätzlich „Block diagram“ und „Schematics“ als **Metadata only**; die 145-Seiten-Spec lag nur als Textauszug vor. **Figuren (ESoC3-Blockdiagramm, MAX3221E-Schaltung, Connector-Pinout) wurden daher nicht geborgen.**

Lokale PDF: 6 Seiten, 640×480 pt, **sechs eingebettete JPEGs mit je 1600×1200 px**, kein Textlayer; Erstellungszeit im PDF `D:20150702163217+02'00'`, Producer „Adobe Acrobat 8.0 Image Conversion Plug-in“. Die sechs JPEGs wurden mit PyMuPDF verlustfrei aus dem PDF extrahiert (keine Skalierung, kein Re-Encoding). SHA-256 der PDF: `49ea614b70e53f751e7e867d10ce31fa1c6f73bb9c9a9fd355f863a3b2b24926` – weicht vom fccid.io-Portalwert ab, bei identischer Dateigröße; welcher Grund die Abweichung hat, wurde nicht geklärt. Die Bildinhalte sind vollständig lesbar.

## Dateien

| Datei | Inhalt | Maße / Orientierung | Bytes |
|---|---|---|---:|
| `RX2EN2_Internal-Photos_2678197.pdf` | Original-Exhibit, 6 Seiten | 640×480 pt/Seite | 3.983.906 |
| `RX2EN2_internal_p1_2678197.jpeg` | Laufwerks-/Mechanikbaugruppe, Übersicht | 1600×1200, EXIF-Orientierung 6 (Anzeige 1200×1600) | 613.749 |
| `RX2EN2_internal_p2_2678197.jpeg` | dieselbe Baugruppe, andere Hälfte/Seite | 1600×1200 | 590.422 |
| `RX2EN2_internal_p3_2678197.jpeg` | Hauptplatine, Gesamtübersicht auf Schneidmatte | 1600×1200 | 709.435 |
| `RX2EN2_internal_p4_2678197.jpeg` | Hauptplatine, Close-up NXP SAF7741HV/125 + 2× TEF7000HN | 1600×1200 | 832.967 |
| `RX2EN2_internal_p5_2678197.jpeg` | Close-up Pulse HX1188NL am Flachbandstecker | 1600×1200 | 554.069 |
| `RX2EN2_internal_p6_2678197.jpeg` | Close-up Spannungsversorgung/Induktoren/QFN | 1600×1200 | 639.027 |

SHA-256 der JPEGs (Reihenfolge p1–p6):

```
8eea45de32e313f2eebc8dd02bc6de964c858a9729b1775036d3953177bf2ff4  p1
bbd35a64e7167b8c9ee99a8ceb3e0cd9c562c976f559a48d8653d161055f3bee  p2
1f9425b6a394ba34aee7bd14a6a1a0f1b20dd5e9f9f7b6bb7452375ab90a0309  p3
0b75dee4b61cea46e6d0d003f9579d3a492d49df8bfe522cad9d9ba2df5491e6  p4
413024544f169264706835c6444ef6c0337e47ef49a4e9f101cee9bb61107096  p5
c5b14cb91e2e01f3469c88d506c4e6379149c1589983c740900a037ffb351d46  p6
```

## Bildbefunde (nur sichtbare Aufdrucke/Strukturen)

### p1–p2: kleine Mechanik-/Laufwerksbaugruppe

- Aussehen: grüne Platine mit orangefarbenem Pickup-Flex und weißem Stecker (p1), großer runder Metall-Motor-/Spindelbaugruppe mit drei weißen Kunststoffteilen, daneben ein schwarzer Flachband-/Steckerbereich. p2 zeigt die andere Platinenseite/Hälfte mit Kabeln an Lötflächen und einem Flachbandstecker.
- **ST `STA1050V7`** (großer TQFP; weitere Aufdrucke u. a. `402770P10x33`, `AAAAA VG`, `TWN 22 41b` – Lotcode nur teilweise scharf).
- **ISSI `IS42S16100F-7TLI`** (TSOP; Lot `P34009900AX1 · 1408`). Datenblattdaten: 16-Mbit-SDRAM, 1M×16, 3,3 V – also **nicht** der 1-GB-Hauptspeicher.
- **Amtek `AMS810FM L/F`** (SOIC-artig, Lot `GD540002`).
- Silkscreen p1: `E131175`, `TC-2B`, `94V-0`, Ziffern `1`, `3`; p2: **`MB/EN`**, **`6BP32X32212K02X`** (auf dem Kopf gelesen, deshalb im Bild scheinbar `XZL...`), gelbe Klebefahne.
- QR-Aufkleber: `012091 033`, `4226 43B`, `008423`, `5813401209`.
- An der rechten Kante (p2) verlötete Drahtpaare auf großen Lötflächen mit Aufdruck **`TT+` / `TT−`** (rot/schwarz) und weitere weiß umrandete Lötflächen mit gelb/rot bzw. braun/schwarz Drähten (Beschriftung im Foto nicht durchgehend lesbar). Das sind keine als UART/Console/JTAG beschrifteten Pads; Funktion nur aus dem Foto nicht ableitbar.
- Einordnung: Die Baugruppe hat eindeutig Laufwerkscharakter (Pickup-Flex, Spindelmotor); die Fotos 3–6 zeigen dagegen die große Hauptplatine. Eine FCC-Textzuordnung zu „CD-Mechanik“ gibt es im Foto-Exhibit nicht, das ist eine visuelle Einordnung.

### p3: Hauptplatine, Übersicht

- Grüne Leiterplatte auf grüner Schneidmatte mit cm-Raster. Oben eine Reihe **neun farbcodierter, FAKRA-artiger Hochfrequenzstecker** (3 kleine links: rosa/schwarz/weiß; 4 größere Mitte: blau/grün/weiß/weinrot; 2 rechts: beige/blau). Darunter ein breiter zweigeteilter schwarzer Mehrfachstecker.
- Links ein großer geschirmter Metall-Mehrfachstecker, darunter weiße Stecker (u. a. 4-polig mit zwei schwarzen Leitungen), daneben zwei hochkant stehende schmale Buchsenleisten; weiter unten ein weißer Flachbandstecker. Kein USB-Aufdruck, kein als USB identifizierbarer Standardport.
- Linke Platinenhälfte: **NXP `SAF7741HV/125`** (Audio-DSP, QFP), darüber **zwei NXP `TEF7000HN`** (Tuner, QFN mit sichtbaren Pins).
- Rechte Platinenhälfte: großflächig von **zwei genoppten/gebuckelten Metallabdeckungen** verdeckt, mit Schrauben und einem grünen Punkt. Ein oranges Flachbandkabel mit Aufdruck **`08`** läuft von einem oberen Stecker über die Abdeckungen zu einem Stecker unten rechts. Oben rechts ein kleines QFN; darunter die abgedeckte Fläche. Ein QR-Aufkleber sitzt am Rand der linken Abdeckung.
- Die Metallabdeckungen sind **nicht abgenommen**; ein SoC, RAM- oder NAND-Chip ist dort nicht sichtbar.

### p4: NXP-Bereich (Close-up)

- **NXP `SAF7741HV/125`**, Zeilen `S3R77.1`, `ZSD14321`, `07`, in QFP mit sichtbaren Pins.
- Zwei **NXP `TEF7000HN`**, Markierung u. a. `TSDCW151`, `TSD14323`, `04`.
- Links zwei schmale, offene schwarze Steckleisten ohne sichtbare Beschriftung; daneben weiße Aufkleber **`0427`** und angeschnitten `TSA...`.
- Unten links ein kleines QFN mit Aufdruck **`SMS4C`** (Foto p4 unten links, unscharf). Rechts randständig die metallene Abdeckung mit Schraubdom.
- Keine UART-, JTAG- oder Recovery-Beschriftung im Bild.

### p5: Ethernet-Magnetics

- **Pulse `HX1188NL`** (`1425-PP CHINA`), 16-pin-SOIC-Bauform, direkt unter dem breiten Flachband-/FPC-Stecker mit der Prägung `2-14315 FF` (bzw. `42-14315 FF`). Das Bauteil ist ein Ethernet-Übertrager (Magnetics), kein Debug-Header. Schwarzer Steckverbinder und oranges Flexkabel sonst wie p3.

### p6: Versorgungsbereich

- Schwarz umspritzte Drossel **`R22 JM4 C`**, daneben ein grauer quadratischer Schirminduktor (Markierung `R47`), ein schwarzes 2-poliges Bauteil **`S104 M48`**, viele MLCCs und ein kleines QFN mit unleserlicher/fast unleserlicher Beschriftung. Darunter die genoppte Metallabdeckung mit QR-Aufkleber `S9G03M49M`.
- Der QFN-Aufdruck ist zu schwach für eine belastbare Identifikation; **kein Apple-/MFi-Schriftzug erkennbar**.

## Was die Fotos NICHT zeigen (Negativevidenz)

- Kein sichtbarer **nVIDIA ESoC3/Tegra**, keine 1 GB DDRII, kein 512-MB-SLC-NAND, kein Micron **MTFC16GEK** (16 GB), kein eMMC: Der Bereich unter den großen Metallabdeckungen auf p3 ist nicht fotografiert/geöffnet. Die Spec-Angaben werden durch diese Fotos also **weder bestätigt noch widerlegt**.
- Kein **Apple-Authentication-Chip/MFi-IC** mit lesbarer Kennzeichnung. Ein solcher könnte unter einer Abdeckung liegen; aus den Fotos folgt dazu nichts.
- Kein beschrifteter **UART-/Console-Header**, keine Serien-/Baudratenangabe, kein JTAG-, SWD- oder Boot-Recovery-Jumper/Testpunkt. Die einzigen klar beschrifteten Lötflächen sind `TT+`/`TT−` auf der Laufwerksplatine (p2), die keine UART-Bezeichnung tragen. Die zwei offenen Steckleisten neben dem SAF7741 (p3/p4) sind undefinierte Board-Stecker, keine belegten Debug-Ports.
- Keine Rückseitenfotos, keine Demontage der Schilde, kein vollständiger Schaltplan, keine Blockdiagramme/Figuren.

**Fazit:** Die sechs Originalfotos sind geborgen und auswertbar. Sie belegen Hauptplatinen-Aufbau und sichtbare Chips (NXP SAF7741HV/125, 2× TEF7000HN, Pulse HX1188NL) sowie eine separate Laufwerksbaugruppe (ST STA1050V7, ISSI IS42S16100F, Amtek AMS810FM). Für Tegra-Generation, Hauptspeicher/NAND, Apple-Auth-Chip und UART/JTAG/Recovery liefern die Fotos keine direkte Evidenz, weil die relevanten Bereiche verdeckt bzw. nicht abgebildet sind.

## Nachtrag 2026-12-20 (Runde 6): External Photos – Doc-ID 2678196

- Zusätzlich geborgen: **FCC-Exhibit „External photo“, Doc-ID 2678196**, 6 Seiten, 852 KB: `RX2EN2_External-Photos_2678196.pdf` (SHA-256 `ab7eaf14bc45d876991435f65ee2a6bd5f3e64c12db89b803110e0697de91c36`), aus Wayback: `https://web.archive.org/web/20250110040502id_/https://fcc.report/FCC-ID/RX2EN2/2678196.pdf`. FCC-Liste nennt es „External photo“ (PDF 851.8 KB).
- Geprüft mit PyMuPDF: 6 Seiten, 4 Bilder/Seite (kein Textlayer); Seiten 1–3 als Renders gesichtet.
  - **S. 1 (Gehäuse-Label):** Aufdrucke **„MAGNETI MARELLI“**, **„ENTRY NAV USA 5.1.1“**, „MAGNETI MARELLI 129/14/EMC“, „EC 00056“, „Marelli S.p.A.“, „7 layers Headunit MAGNET_1408“; Herstellungsdatum **18/11/2014**; FCC/IC-/CE-/RoHS-/Laser-Label. Das ist ein **US-EntryNav-Muster von 2014** (FCC-Modulakte RX2EN2) und **nicht die EU-2018-Unit des Projektfahrzeugs**.
  - **S. 2–3:** geschlossenes Stahlgehäuse, Rückseite mit Lüfter, Kühlrippen, farbcodierten FAKRA-Buchsen (u. a. blau/grün/weiß/weinrot/beige/schwarz/rosa), schwarzen Mehrfachsteckern; ein großes schwarzes Steckerfeld (40-polig?) und diverse kleine Stecker. Kein USB-A-Standardport an der Rückseite sichtbar; der Kunden-USB läuft bei EntryNav über den Fahrzeugkabelbaum/Quadlock (vgl. Spec: USB1/2 „customer“).
- Weitere Wayback-CDX-Prüfung: **keine** Captures für User-Manual 2678195/2678194, Label 2678198, Test-Setup 2678199, BOM 2678189 und die Spec-PDF. Im CDX vorhanden waren Internal 2678197, External 2678196 und Test-Report 2678200 (Snapshot 2025-01-09; Test-Report wurde nicht gespeichert).
- FCC-Metadatenseite (via Jina) führt zusätzlich als **Metadata only**: Block diagram (35.6 KB), Schematics (1.4 MB), Operational description (28.7 KB), Short product description (248.6 KB) – also nicht öffentlich abrufbar. Kein neuer UART-/Debug-Pinout.
