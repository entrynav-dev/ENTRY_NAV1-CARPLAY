# Übergabe 22.12.2026 (Stand ~20:00) – Stand & nächste Schritte

Arbeitsstand für neue Chats. Details: [README](../README.md), [Forschungsprotokoll](forschungsprotokoll.md), [Runde 15](runde-15-usb-und-community-2026-12-22.md), [Runde 16](runde-16-enet-live-2026-12-22.md), [Runde 17](runde-17-kontakt-mp3-2026-12-22.md), [Open-Source-Index](open-source-repos.md).

## Ziel

CarPlay auf **BMW F31 LCI 316d (2018)** mit **EntryNav 1** (`HU_ENTRYNAV`, Karte `ROUTE`). Es gibt kein fertiges Software-Projekt für EntryNav 1; der Weg ist Zugang (USB-Ethernet → SSH oder Exploit) oder als Alternative MMI-Box / Headunit-Tausch. **Nichts am Fahrzeug verändert; nur gelesen.**

## Heute erreicht – ENET funktioniert (read-only)

- **Aufbau:** OBD2 → ENET-Kabel → UGREEN USB-C→Gigabit (`AX88179B`, `en11`) → Mac. UGREEN auf DHCP; Mac bekam `203.0.113.244/16`. Default-Route blieb `en0`/WLAN, ENET-Traffic per Quelladresse gebunden.
- **Gateway:** per UDP-Discovery (6811) auf **`203.0.113.108`** gefunden (nicht `203.0.113.1`); HSFZ/UDS über TCP 6801. VIN/Seriennummern redigiert.
- **Headunit (0x63) ausgelesen:** **SW 130.026.001**; **HWEL 000019FA v004.003.003**; **BTLD 00001ABA v130.026.001**; **CAFD 00000DED v003.015.041**; IBAD 0000246A v130.026.001; 17 SWFLs + FLSL 0000246E, alle 130.026.001 (Liste in Runde 16); F150 `0F 1B E0`; F187/F189 NRC 31.
- **Gateway 0x10** und **Kombi 0x60** antworten mit F101/F150.
- **Bordspannung (DME 01 42):** 19:46 **11,44 V** (`2C B0`), 19:48 **14,82 V** (`39 E4`, 3×). Der spontane Headunit-Neustart (während ENET steckte, Agent sendete nichts) ist damit plausibel als **Unterspannungs-Reset**; danach Ladebetrieb.
- **Fehlerspeicher (read-only `19 02 FF`, 19:56):** HU 111 Einträge (84× `0x50`, 25× `0x40`, `B7F8C6` `0x68`, `E1C448` `0x6C`); GW 36 (33× `0x40`, `CD0487` `0x0C`, `801C10`/`801C11` `0x4C`); DME 1 (`279000` `0x68`). Keine DTC-Tabelle, keine Diagnose. Rohdaten: `.local/captures/dtc-20261222-1958.json`.
- **Werkzeuge:** `scripts/hsfz_probe.py` (OpenNBT, nur UDS 0x22/OBD 01), `scripts/enet_dtc_read.py` (nur `19 02 FF`). Captures unter `.local/captures/`.
- **Grenzen:** ENET = nur Diagnose. Kein Root/SSH, kein Schreiben, Debug-Activation hängt an SecurityAccess (XanderSDK33-Messung; pRoxxxDD: EntryNav-SSH geht nicht über ENET).

## USB-Ethernet-Test am Auto: negativ

- **Auto-Adapter:** Usangreen **AX88772B, USB-A (Amazon B085X8BJMY, ~20 €)** in der USB-Buchse der Mittelarmlehne + LAN → UGREEN → Mac.
- **Ergebnis:** kein Ethernet-Link (`en11` inactive, `media: autoselect (none)`, keine LED), auch mit iDrive-Neustart. USB-Stick im selben Port funktioniert (MP3 + Cover).
- **Am PC** (Adapter per USB vorn am PC, LAN zum UGREEN): Link kam zustande (`10baseT/UTP full-duplex`), PC schickte aber 0 Pakete (NIC ohne IP). Adapter-PHY also OK, im Auto trotzdem kein Link.
- **Folge:** Die Forenbehauptung (nur DUB-E100/AX88772B am HU-USB-Port) ist weiter **unbestätigt**; dieser AX88772B bringt am Auto nichts. **Rückgabe empfohlen**, nicht für ENET gebraucht. Der **UGREEN AX88179B** bleibt (ENET-Adapter).

## Neuer Kontakt (Reddit → WhatsApp): MP3-Overflow – UNBESTÄTIGT

- Kontakt behauptet: Zugriff über **PSdZData + MP3-Datei** (von DeepSeek erzeugt), die die Headunit **neu startet** und „einen Bit Overflow“ macht; Unit sei **GENIVI**, nicht QNX; er will Daten + „Prompts“ heute Abend schicken; fragte nach OBD2-Adapter (ENET vorhanden) und ob wir PSdZData haben; Nachricht: *„make a file via USB, that extract all the info that is available and open for the entrynav1“*.
- **Einordnung:** GENIVI stimmt; MP3-Parser-Crash plausibel (Media-ELFs linken `libtag.so.1`, TagLib; `libtotem-plparser`); Reboot ≠ Code-Exec/Root. Kein öffentlicher EntryNav1-USB-Exploit. Datei/Log/Screenshot fehlen. **PSdZData hier nicht vorhanden** (nur UPD07041/44/52 + `entrynav.prg`-SGBD-Doku). Details/Fragen: [Runde 17](runde-17-kontakt-mp3-2026-12-22.md).
- **Unsere Daten an den Kontakt:** SW 130.026.001, HWEL 000019FA 004.003.003, CAFD 00000DED 003.015.041.

## Zwischenfall Mac-WLAN (behoben, Lehre)

- 18:25:47 wurde `networksetup -setmanual "AX88179B" 160.48.199.98 198.51.100.128 160.48.199.99` gesetzt; `AX88179B` (`en11`) steht vor `Wi-Fi 2`, Default-Route ging über `en11 → 160.48.199.99` → WLAN/Hotspot ohne Internet. Reset 18:46 (`networksetup -setdhcp "AX88179B"`).
- **Regel:** Test-IP am Mac nur **ohne Router** (`networksetup -setmanual "AX88179B" 160.48.199.98 198.51.100.128 ""`) oder für ENET auf DHCP lassen.

## Nächste Schritte

1. **Kontakt:** Daten schicken lassen (MP3 + SHA-256, SW-Stand seiner Unit, Schritte, was genau passiert, was „Prompts“ sind, was er aus PSdZData braucht). Erst Datei offline prüfen, nicht blind abspielen. Testrisiko: Bootloop/Brick; Recovery unbekannt. Danach ggf. ARMv7-Info-Dump-Payload, Shell, CarPlay-Port.
2. **ENET** bleibt als read-only Messgerät: Spannung/DTC nach jedem Test; Kabel kann stecken. Gateway `203.0.113.108`.
3. **CarPlay sofort:** MMI-Box für EntryNav 1 (HU_ENTRYNAV/ROUTE, FIN + Displayfoto + ROUTE beim Händler bestätigen; grob 250–750 €) oder Headunit-Tausch (EntryNav2/NBT EVO).
4. **Nicht nötig:** DUB-E100-Kauf (nur bei Bedarf), USB-Ethernet-Adapter zurückgeben.

## Offene Blocker

- Kein Root/SSH, kein Schreiben; kein funktionierendes CarPlay-Softwareprojekt für EntryNav 1.
- Kontakt-Behauptung unbewiesen; SW-Stand seiner Unit unbekannt.
- Passwort-Hash `[REDACTED-ROOT-HASH]` weiter ungeknackt; IP/User/Port-Hypothesen nur Foren.
- MMI-Box-Kompatibilität für F31 2018 + EntryNav 1 vor Kauf bestätigen lassen.
