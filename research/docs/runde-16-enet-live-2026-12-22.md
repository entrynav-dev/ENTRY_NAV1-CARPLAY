# Runde 16 – Erster erfolgreicher ENET-Lesezugriff (22.12.2026, 19:44–19:58)

## Aufbau

OBD2-Buchse (Fahrerfußraum) → ENET-Kabel (OBD2 auf RJ45) → UGREEN USB-C→Gigabit (`AX88179B`, `en11`) → Mac. UGREEN per `networksetup -setdhcp "AX88179B"` auf DHCP zurückgestellt; der Mac bekam `203.0.113.244/16` (im Auto gibt es keinen DHCP-Server). Default-Route blieb `en0`/WLAN; ENET-Traffic wurde über die Quelladresse `203.0.113.244` gebunden. `203.0.113.1` war über `en11` nicht erreichbar (ein Ping darauf lief über WLAN zum Hausrouter).

**Gateway per UDP-Discovery (Port 6811) gefunden: `203.0.113.108`.** Gesendet wurde der 6-Byte-Frame `00 00 00 00 00 11` an `203.0.113.1:6811` (OpenNBT-Discovery, Format unverifiziert). Antwort enthielt `DIAGADR10`, MAC `XX:XX:XX:XX:XX:XX` und VIN (VIN nicht gespeichert/ausgegeben). Danach TCP 6801 auf `203.0.113.108` erreichbar.

## Werkzeug

- [OpenNBT](https://github.com/JoeeDeveloper/OpenNBT) `tools/hsfz_probe.py` (Scriptkopf: MIT; nur lesend: UDS `0x22`, OBD `01`). Kopie: `scripts/hsfz_probe.py`.
- Aufruf: `python3 hsfz_probe.py recon --gateway 203.0.113.108 --local 203.0.113.244 --yes-parked --capture-dir ../.local/captures`
- Captures: `.local/captures/capture-20261222-194601.jsonl` (recon), `capture-20261222-194656.jsonl`, `capture-20261222-194835.jsonl`, `…-194837`, `…-194839` (Spannung). VIN/Seriennummern von der Probe redigiert.
- DTC: `scripts/enet_dtc_read.py` (eigener Read-only-Client, sendet nur `19 02 FF`), Capture `.local/captures/dtc-20261222-1958.json`.

## Headunit (UDS 0x63) – DID F101, 23 Einträge

Header `01 01 00 17 20 01 08 8A 04 D2 01 00 00 10 00 00 00`; Einträge je 8 Byte.

| Rolle | SVK-Nummer | Version |
|---|---|---|
| HWEL | 000019FA | 004.003.003 |
| BTLD | 00001ABA | 130.026.001 |
| FLSL | 0000246E | 130.026.001 |
| SWFL | 0000245C | 130.026.001 |
| SWFL | 0000245D | 130.026.001 |
| SWFL | 0000245E | 130.026.001 |
| SWFL | 0000245B | 130.026.001 |
| SWFL | 0000245F | 130.026.001 |
| SWFL | 00002460 | 130.026.001 |
| SWFL | 00002461 | 130.026.001 |
| SWFL | 00002462 | 130.026.001 |
| SWFL | 00002250 | 130.026.001 |
| SWFL | 00002251 | 130.026.001 |
| SWFL | 0000246D | 130.026.001 |
| SWFL | 00002465 | 130.026.001 |
| SWFL | 00002466 | 130.026.001 |
| SWFL | 0000225E | 130.026.001 |
| SWFL | 0000225F | 130.026.001 |
| SWFL | 000022C4 | 130.026.001 |
| SWFL | 0000268D | 130.026.001 |
| IBAD | 0000246A | 130.026.001 |
| CAFD | 00000DED | 003.015.041 |
| (Rolle im Datensatz `0xA1`, wohl NAVD) | 00001DDF | ff.03.01 |

Außerdem: `22 F1 50` → `0F 1B E0`; `22 F1 87` und `22 F1 89` → NRC `0x31` (nicht unterstützt); `22 F1 8C` → Seriennummer (redigiert).

## Gateway 0x10, Kombi 0x60, DME 0x12

- **Gateway 0x10:** F101 mit 8 Einträgen – 0000079C v04.0A.14, 0000079D v04.0A.32, 0000079E v04.13.02, 00000792 v00.05.01, 00000F3A/0F38/0F3D/0F3B (jeweils vFF.FF.FF); F150 `0F 13 10`; F18C redigiert.
- **Kombi 0x60:** F101 mit 12 Einträgen – 000009C4 v02.67.01, 00000B07 v01.67.03, 000010F9 vFF.FF.FF, 00000140 vFF.FF.FF, 00001105 v02.6B.30, 00001108 v02.06.10, 0000110E v02.78.00, 00001114 v02.78.00, 00001111 v02.78.00, 0000110B v02.78.0C, 00001117 v02.78.0C, 000009C8 v08.00.14; F150 `0F 16 38`.
- **DME 0x12:** F187/F189 NRC `0x31`, F18C redigiert; OBD `01 42` (Steuergerät-Spannung) siehe unten.

## Bordspannung (DME, OBD 01 42)

| Zeit | Hex | Volt |
|---|---|---|
| 19:46:56 | `2C B0` | **11,44 V** |
| 19:48:35 | `39 E4` | **14,82 V** |
| 19:48:37 | `39 E4` | **14,82 V** |
| 19:48:39 | `39 E4` | **14,82 V** |

Zwischen den Messungen wurde geladen / der Motor lief (Nutzerangabe). 11,44 V im Stand bei Zündung an ist niedrig und macht den spontanen Headunit-Neustart (während das ENET-Kabel steckte; vom Agenten wurde nichts gesendet) als **Unterspannungs-Reset** plausibel. Danach 14,82 V.

## Fehlerspeicher (read-only `19 02 FF`, 19:56)

- **HU 0x63:** 111 Einträge – 84× Status `0x50`, 25× `0x40`, je 1× `B7F8C6` (`0x68`) und `E1C448` (`0x6C`). `19 01 FF` → `7F 19 12`.
- **Gateway 0x10:** 36 Einträge – 33× `0x40`, `CD0487` (`0x0C`), `801C10` (`0x4C`), `801C11` (`0x4C`).
- **DME 0x12:** 1 Eintrag – `279000` (`0x68`); `19 01 FF` → `59 01 FF 01 00 00`.
- **Keine Deutung:** BMW-DTC-Tabelle fehlt. Status `0x40`/`0x50` sind „test not completed“, keine akut bestätigten Fehler; `0x68`/`0x6C` haben das confirmed-Bit. Vollständige Rohdaten: `.local/captures/dtc-20261222-1958.json`.

## Bedeutung

- **Softwarestand der Unit: 130.026.001**, CAFD 003.015.041, HWEL 000019FA v4.3.3. Passt zur EntryNav-1-Familie aus den Community-Issues (GRlP3n F11: SWFL 130.026.001, CAFD 003.015.041; TedWu716: HWEL 000019FA 004.003.003).
- ENET liefert **nur Diagnose** (read-only UDS über HSFZ). Kein Shell-/Root-Zugang: XanderSDK33s Scan über den ENET-Netzweg fand 0 offene Ports, DROP-Firewall; pRoxxxDD: EntryNav geht für SSH nicht über ENET. Nützlich für Identifikation, Spannung, DTC, Abgleich mit dem Kontakt und als Kontrolle nach Tests.
- Reproduktion: UGREEN auf DHCP, ENET-Kabel stecken, Zündung an, `ifconfig en11` (169.254.x.x), Discovery auf 6811, dann TCP 6801. Bei uns: Gateway `203.0.113.108`, nicht `203.0.113.1`.
