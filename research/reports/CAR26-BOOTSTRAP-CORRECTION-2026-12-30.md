# 26er EVFS-Bootstrap: Korrekturen an Tools und SWFL (2026-12-30)

Scope: eigener F31, HU_ENTRYNAV 130.026.001, 23 SVK-Eintraege, OBD2/ENET
live verbunden. Der Referenz-Report vom 2026-12-30 belegt den EVFS-Weg auf
einem anderen 130.026.001-Fahrzeug. Dieser Report haelt fest, was beim
Abgleich mit dem 26er und dem Bootstrap-Paket korrigiert werden musste.

## 1. F15A kommt aus dem F101-Header

Der E-Sys-Trace vom 2026-12-29 zeigt F101 mit Header
`01 02 00 17 26 12 29 8f 04 d2 01 00 00 10 00 00 00` und den spaeteren
F15A-Write `2e f1 5a 26 12 29 8f 04 d2 01 00 00 10 00 00 00`. Die 13 Bytes
ab Body-Offset 4 sind identisch und werden im Trace als
`Long fingerprint detected, size=13` bezeichnet.

Der 26er liefert in F101:
`01 01 00 17 20 01 08 8a 04 d2 01 00 00 10 00 00 00`.
Der F15A-Record ist damit `20 01 08 8a 04 d2 01 00 00 10 00 00 00`.
Derselbe Fingerprint steht in den F101-Antworten von Gateway, Headunit und
Kombi vom 22.12.2026. Der Flasher liest ihn jetzt mit `--f15a auto` aus
F101; der Referenzwert `26 12 29 8f ...` waere fuer den 26er falsch.

## 2. BTLD-Vergleichsbug

`scripts/entrynav1_debug_ssh.py` verglich
`expect_btld.upper().lstrip("0X") != btld_hex`. `lstrip("0X")` entfernt
auch fuehrende Nullen, sodass `00001ABA` zu `1ABA` wird und Stage 0
faelschlich abbricht. Fix: `int(str(expect_btld), 16) != btld_num`.

## 3. Korrupter SWFL-Rebuild und gueltiger Ersatz

Die im Paket gelieferte `swfl_00002465_patched.bin` mit
SHA-256 `bd7346cf...` ist nicht flashbar: `xz -t` und Python-LZMA melden
`Compressed data is corrupt`. Ursache ist der Builder: Er schrieb mit
`lzma.compress(..., FORMAT_ALONE)` einen EOS-Marker und die Groesse
`FF..FF` und ersetzte danach `compressed[5:13]` durch die bekannte Groesse.
Dieser Header-Rewrite macht den Stream ungueltig.

Der korrigierte Builder `scripts/build_evfs_patched_swfl_fixed.py` nutzt
liblzma LZMA1EXT (`ext_flags=0`, kein EOPM) ueber `tools/lzma1_noeos.c`.
Build:

```sh
clang -O2 -Wall -Wextra -I/opt/homebrew/include -L/opt/homebrew/lib \
  -Wl,-rpath,/opt/homebrew/lib -llzma tools/lzma1_noeos.c -o tools/lzma1_noeos

python3 -m venv /tmp/ubienv
/tmp/ubienv/bin/pip install ubi_reader python-lzo

/tmp/ubienv/bin/python scripts/build_evfs_patched_swfl_fixed.py \
  --swfl /path/swfl_00002465.bin.130_026_001 \
  --out swfl_00002465_patched.bin
```

Ergebnis fuer den 26er:

| Artefakt | SHA-256 / Groesse |
|---|---|
| Stock SWFL | `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7` (30.223.722 B) |
| Patch-UBI | `4ca5737b7bf913d0e171063ad4bcc33260137965f9cd5c25b0cae78158bf89bc` |
| Valide Patch-SWFL | `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2` (30.223.722 B) |
| Patch-ELF | `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0` |
| Stock-ELF | `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4` |

Die valide SWFL enthaelt 30.222.687 Bytes LZMA-Nutzdaten und 631 Nullbytes
Padding auf die feste Stock-Laenge 30.223.318. Der Streaming-Decoder
(Bootloader-Pfad) liefert `eof=True` und die UBI `4ca5737b...`; `xz -t`
lehnt das Padding im One-Shot-Modus ab. Der UBI-Diff gegen Stock umfasst
658 Bytes, ausschliesslich Data-Node und Index-Node; der SWE-Descriptor ist
byteidentisch. Die alte Datei `bd7346cf...` ist gesperrt (`REJECTED_IMAGES`
im Flasher); die Referenz-SWFL `a44b39fb...` ist nicht verfuegbar.

## 4. Spannungs-Gate und Stock-Recovery

Der Flasher prueft vor jeder Session-Aenderung DME OBD 01 42 zweimal im
Abstand von 2 s und bricht unter 13,0 V ab (`--min-voltage`,
`--skip-voltage-check` nur fuer Bench). Live am 26er: 11,80 V -> Abbruch vor
L3/Session. Mit laufendem Motor: 14,96 V -> Gate OK.

Die Stock-SWFL `swfl_00002465.bin.130_026_001` (`6ed24c...`) liegt aus
PSdZData vor und ist als Recovery-Image im Flasher bekannt. Recovery nutzt
denselben HSFZ/UDS-Weg. Falls die Headunit nach einem Bootfehler nicht mehr
auf F101/BTLD antwortet, werden der bekannte BTLD und der gespeicherte
F15A-Wert explizit gesetzt:

```
--f15a "20 01 08 8a 04 d2 01 00 00 10 00 00 00" --assume-btld 00001ABA
```

`--assume-btld` ist nur mit dem Stock-Recovery-Image `6ed24c...` und
explizitem `--f15a` zugelassen.

## 5. Live-Baseline 26er (2026-12-30, vor dem Flash)

- Gateway `203.0.113.108`, HU `203.0.113.14`, Laptop `en11 203.0.113.109`.
- F101: 23 SVK, BTLD `00001ABA_130_026_001`, EVFS `SWFL_00002465_130_026_001`,
  AppFS `00002466_130_026_001`, Kernel `0000246D_130_026_001`, CAFD
  `00000DED_003_015_041`, HWEL `000019FA_004_003_003`.
- Debug-Status `00`, DLT 3490 offen, SSH 22 zu.
- Spannung 11,78-11,86 V bei Motor aus; 14,90-14,96 V bei ca. 925 U/min.

Der Flash-Verlauf und die anschliessenden Gates stehen im Job-Report unter
`automotive/jobs/2026-12-30_f31-car26-bootstrap/REPORT-2026-12-30.md`.

## 6. Ergebnis des 26er-Laufs (2026-12-30)

- Flash erfolgreich: F15A `6E F1 5A`, 7.403 Bloecke in 1.546,8 s,
  CheckMemory `71 01 02 02 01`, Reset.
- Finalize erfolgreich: Switch `04 86`, Stock-Binary `85d94a...`, Root-SSH,
  Status `debug`, Zustand `final`.
- Display-/Backlight-Ausfall nach dem Flash: residualer Flash-Modus und
  CommunicationControl `28 01 01`; `cleanup-modes` (`flash mode off`,
  `comm normal 68 00`, `DTC on c5 01`) hat das Display sofort zurueckgebracht.
  Der Flasher erledigt das jetzt automatisch.
- ACP-Crash (`undefined instruction`, `vmov.i32 q8`) kam von NEON auf einer
  Cortex-A9 ohne NEON; NEON-freier Rebuild (`make MCPU=cortex_a9-neon`)
  besteht ACP (Chip 0x03/2.0B, Zertifikat 908 B).
- CarPlay nicht installiert; kein iPhone-Test. Vollstaendiger Verlauf:
  [CAR26-FLASH-RUN-2026-12-30.md](CAR26-FLASH-RUN-2026-12-30.md).
