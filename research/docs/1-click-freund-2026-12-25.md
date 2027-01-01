# 1-Click-Anleitung fuer den Freund (EntryNav 1, Stand 25.12.2026)

Kurz und ehrlich: **einen vollautomatischen "Crack" gibt es nicht.** Der
SecurityAccess-Key ist eine RSA-1024-Signatur (e=3), der private Schluessel
liegt nicht in der Firmware. Das Werkzeug macht trotzdem alles, was ohne
Key geht, in einem Durchlauf: Gateway finden, Versionen lesen, Debug-Status
lesen, und mit einem Key (falls vorhanden) den Debug-Modus starten.

Noch ein Satz zum Gate: Der Start (`31 01 F0 28 01`) ist im Gateway an
Session 0x60 + Level 0x15 gebunden. Gate-frei sind nur Status (`31 03 F0 28`)
und Stop (`31 01 F0 28 00`). Wer also hofft, mit einem Bypass-Kommando allein
SSH zu bekommen: nein, das gibt es in den analysierten Images nicht.

## Was das Werkzeug kann

| Schritt | Frame | Gate | Wirkung |
|---|---|---|---|
| Gateway finden | UDP `00 00 00 00 00 11` an `203.0.113.1:6811` | keins | IP des Gateways |
| Versionen lesen | `22 F1 01` (F101) | keins | HWEL, BTLD, SWFL, CAFD |
| Debug-Status | `31 03 F0 28` | **frei** | 0 = field, 1 = debug |
| Debug stoppen | `31 01 F0 28 00` | **frei** | field mode, SSH aus |
| Session 0x60 | `10 60` | keins | noetig fuer SecurityAccess |
| Seed holen | `27 15 <4 Byte>` | keins | 8-Byte-Seed |
| Key senden | `27 16 <132 Byte>` | - | nur mit gueltigem RSA-Key |
| Debug starten | `31 01 F0 28 01` | Session 0x60 + Level 0x15 | Debug/SSH an |

## Bedienung (3 Schritte)

1. Laptop per ENET-Kabel an OBD anschliessen. Ethernet auf DHCP/link-local
   stellen (das Auto hat keinen DHCP-Server).
2. Terminal oeffnen und starten:

```bash
cd carplay-f31-entrynav/exploit
sh start_oneclick.sh
```

   macOS: Doppelklick auf `Start-OneClick.command`. Windows:
   Doppelklick auf `start_oneclick.bat`.
3. Ohne `key.bin` laeuft nur der Leseteil (Discovery, F101, Status). Liegt
   eine gueltige 132-Byte-Datei `key.bin` daneben, versucht das Skript den
   vollen Weg inklusive `10 60`, `27 15`, `27 16`, `31 01 F0 28 01`.

Optionen:

```bash
python3 entrynav1_oneclick.py --go --read-only      # nur lesen
python3 entrynav1_oneclick.py --go --stop           # field mode
python3 entrynav1_oneclick.py --go --key-file k.bin # Key als Datei
python3 entrynav1_oneclick.py --go --key-cmd './keygen.sh'  # Key per Kommando
python3 entrynav1_oneclick.py                       # nur Plan, sendet nichts
```

`--key-cmd` bekommt auf stdin `<request4-hex> <seed-hex>` und muss 132 Byte
als Hex auf stdout liefern. Das ist der Plug-in-Punkt, falls der Key doch
einmal bekannt wird.

## Neuer Weg (25.12.2026): FLIC-Datei -> Code-Ausfuehrung (nur qemu)

Der Media-Stack ist ein zweiter, gate-freier Weg: ein praepariertes FLIC-File
(`.flx`) ueber den USB-/Media-Pfad. Unter qemu-arm-static ist die Kette
bewiesen (OOB-Write in `libgstflxdec.so` -> GOT-Overwrite -> `memcpy@got ->
system` -> Kommandoausfuehrung im Media-Prozess). Der Prozess
`mm_MMP.service` laeuft laut Unit als `User=root`, `mm_auxin_usb13.service`
als `User=media`; welcher Dienst eine USB-Datei oeffnet, ist nicht
runtime-getestet. Auf der echten HU ist das **nicht** getestet: ASLR und
Heap-Layout sind dort unbekannt. Der Player-Pfad (`decodebin2`) laeuft unter
qemu inzwischen ebenfalls, wenn Blocksize und Dateigroesse mitkalibriert
werden (`PIPELINE=decodebin2`, `PAD_TO=8192`); die festen Adressen des
direkten Pfads gelten dort nicht. Generator: `exploit/flic_poc.py`, Bench:
`exploit/flx_bench.sh`, Diagnose: `exploit/flic_debug.sh`, Doku:
`docs/flic-exploit-2026-12-25.md`.

## Was der Freund wissen muss

- **Ohne Key kein Debug-Start.** `27 16` mit falschem Key kostet einen von
  drei Versuchen (NRC 0x35); nach drei Versuchen NRC 0x36 und 5 s Sperre.
  Das Skript sendet `27 16` nur, wenn eine Key-Datei vorliegt.
- **Gate-frei** sind nur Status und Stop. Status zeigt, ob Debug schon an
  ist; Stop schaltet zurueck auf field mode.
- **SSH-Passwort** auf 130_026 ist nicht geknackt (Hash `[REDACTED-ROOT-HASH]`).
  Nur der alte Stand 010_006_019 hatte `root`. Wenn die HU im Feld
  `/bin/busybox` setuid root hat (FIS sagt Mode 104755), bringt `busybox sh`
  trotzdem keinen Root: ash/sh/hush sind `_BB_SUID_DROP` und droppen auf
  ruid/rgid (qemu-Lauf als `nobody`: `uid=65534`). Nur `crontab`, `dnsd`,
  `vlock`, `wall` verlangen Root. Ein lokaler Zugang bleibt also noetig;
  der Root-Pfad ist PSM (`CreateNewUser`).
- **130_008.003** (Kontakt-HU): fuer diesen Stand fehlen die Vergleichsbytes.
  Das Skript warnt, wenn F101 etwas anderes als BTLD `130.26.1` meldet.
- **Nicht am Alltagsauto testen.** Bench-HU mit eigener 12-V-Versorgung.

## Ehrliche Einordnung

Der "1-Click-Crack" ist damit ein **1-Click-Ablauf**, kein fertiger
Schluessel. Alles, was ohne privaten RSA-Schluessel geht, ist automatisiert.
Der Rest ist Mathematik (Faktorisierung von RSA-1024) oder ein anderer
Zugangsweg (lokale Luecke, PSM, BusyBox).

Quellen: `docs/gateway-gate-und-securityaccess-2026-12-24.md`,
`docs/gateway-bypass-2026-12-25.md`,
`docs/btld-crypto-und-shadow-2026-12-25.md`.
