# Open-Source-Repos & Werkzeuge (Stand 22.12.2026)

Kurzer Index für die weitere Arbeit. Details/Bewertung: [Projekte & Vergleich](projekte.md), [Runde 15](runde-15-usb-und-community-2026-12-22.md), [Runde 16](runde-16-enet-live-2026-12-22.md). Lizenzen laut GitHub-API am 22.12.2026; vor Übernahme selbst prüfen.

## EntryNav 1 (HU_ENTRYNAV, Magneti Marelli, Tegra, Linux/GENIVI)

- **[SimonRenggli1/entrynav1-carplay](https://github.com/SimonRenggli1/entrynav1-carplay)** – GPL-3.0, 5★, Stand 18.12.2026. CarPlay-Prototyp für EntryNav1 (40 HAL-Funktionen als Mock, `cp_usb`, Aufbau auf entry-carplay). Issues: [#1 Hardware-Identifikation F30 ROUTE](https://github.com/SimonRenggli1/entrynav1-carplay/issues/1), [#2 CIC Studio / Firmware 130.026.001 / QEMU-HmiMain3D](https://github.com/SimonRenggli1/entrynav1-carplay/issues/2).
- **[Tsherkin/bmw-entrynav-android-auto](https://github.com/Tsherkin/bmw-entrynav-android-auto)** – GPL-3.0, 10★. Offline-Prototyp Android Auto für EntryNav1; keine Installations-/Root-Lösung. Fork: [lucasdessy](https://github.com/lucasdessy/bmw-entrynav-android-auto).
- **[XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering)** - keine Lizenzangabe, 6Stars, Commit `2434a803` (22.12.2026), README 427 Zeilen + 7 Bilder. Teardown (VCM `900-60852` auf Yamaichi `AK 22 15366 FF`, Baseboard-Chips), Header-Messung mit 307,7-kHz-Bus, UDS-Messungen (`7F 27 7F`, `50 03 00 32`), RCM-Werte, HUD FBlock `0x82`, 21-SWFL-Manifest und Appendix A (Andream-Box, SPHE8388). Gemessene Sackgassen: ENET tot, Debug-Access zu, USB nur Host-Media. Offene Wege: Tegra-RCM (CVE-2018-6242) ueber VCM-Kartenkante, USB-/Update-Parser-Bug, EntryNav2-Retrofit. Snapshot `references/xander-sdk33-2026-12-24/`; unsere Analyse: [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md). [Issue #1 Wired CarPlay](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1) (offen, 4 Kommentare): TedWu716 (F30 320i, non-nav, 130_008.003, `MED_US_10DF_12`, 18 SWFL), mahmoodali-01 (eigenes Repo), GoelBiju (Reddit-Thread 1ypowoe, DES-Hash, Frage "root via shell already possible? passwordless?").
- **[mahmoodali-01/entrynav1-carplay](https://github.com/mahmoodali-01/entrynav1-carplay)** - MIT, 2Stars, Commit `b635db6` (23.12.2026). Experimenteller C++-Receiver fuer den Carlinkit CPC200-CCPA (nur Simulation, kein Installer, keine BMW-Firmware; F48-X1-Basis). `docs/CAPABILITY-AUDIT.md` (USB-Rollentausch-Gate, Apple-Auth, Video Baseline, Audio-PCMs), `docs/STATIC-ANALYSIS.md` (Tegra-2-Indizien, Terminal-UI/Remote-HMI), `docs/HARDWARE.md`. Snapshot `references/mahmoodali-entrynav1-carplay-2026-12-24/`; Einordnung in der [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md).

## EntryNav2/EntryEvo, NBT, CIC – nur Referenz (andere Plattform)

- **[deathwalker80/entry-carplay](https://github.com/deathwalker80/entry-carplay)** – 8★. Wired Apple CarPlay für EntryNav2 (EntryEvo), ohne Werk CarPlay; CarPlay-Kern (u. a. Quellenbasis für `entrynav1-carplay`). Lizenz: Kern GPL-3.0-only, `hmiapp/` PolyForm-Noncommercial (siehe `references/web-snapshots/deathwalker80-entry-carplay-README.md`).
- **[oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)** – GPL-3.0, 128★. CarPlay über USB/WLAN für EntryNav2.
- **[Jiraiya43/EntryNav2-Android-Auto](https://github.com/Jiraiya43/EntryNav2-Android-Auto)** – 192★. Android Auto (USB/WLAN) für EntryNav2; braucht offenes SSH.
- **[zukica/Entrynav2-wired-carplay-no-wifi-port](https://github.com/zukica/Entrynav2-wired-carplay-no-wifi-port)** – Wired CarPlay auf EntryNav2 ohne WLAN-Chip (Write-up + Patches).
- **[deathwalker80/entry-plus](https://github.com/deathwalker80/entry-plus)** – Windows-Installer für EntryNav2 (Android Auto/CarPlay).
- **[CallMeLewis/EntryNav-Apps](https://github.com/CallMeLewis/EntryNav-Apps)** – MIT, 26★. Apps für EntryNav2 (BoostDeck, ShiftDeck, …).
- **[JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)** – 747★. Android Auto/CarPlay für NBT (QNX); viele Portierungs-/Reverse-Engineering-Notizen in Issues (#68, #90 zu EntryNav1).
- **[f-io/LIVI](https://github.com/f-io/LIVI)** – GPL-3.0, 1.397★. Generischer CarPlay/Android-Auto-Stack (Rust/Slint), nicht EntryNav-spezifisch.

## ENET / Diagnose / HSFZ

- **[JoeeDeveloper/OpenNBT](https://github.com/JoeeDeveloper/OpenNBT)** – Read-only-first Diagnose für NBT; `tools/hsfz_probe.py` (Scriptkopf MIT) ist unser `scripts/hsfz_probe.py`; nur UDS `0x22`/OBD `01`. Auf EntryNav1 getestet (Runde 16): Recon ging; F187/F189 bei HU/DME NRC 31.
- **[HadiCherkaoui/klartext](https://github.com/HadiCherkaoui/klartext)** – AGPL-3.0, 23★. Rust-Tool für UDS über HSFZ (ENET), Read-Stack an F20 bestätigt; read-only MCP-Server.
- **[rawmind0/rawenet](https://github.com/rawmind0/rawenet)** – MIT. HSFZ-Protokolldoku (`docs/hsfz-protocol.md`): ZGW TCP 6801, Link-Local 169.254.x.x, Discovery UDP 6811, Tester 0xF4.
- **[secdev/scapy](https://github.com/secdev/scapy)** – GPL-2.0; `contrib/automotive/bmw/hsfz.py` (HSFZ/HSFZSocket für ENET).

## USB-Ethernet / VID-PID-Whitelists / Analogien (nicht EntryNav)

- **[jilleb/mib2-toolbox Wiki: Alternative network adapters](https://github.com/jilleb/mib2-toolbox/wiki/Alternative-network-adapters)** – VW MIB2: `usblauncher.lua` mit VID/PID-Liste (DUB-E100 `2001:3c05`/`2001:1a02`, AX88178 `0b95:1780`, AX88179 `0b95:1790`); spätere Firmware auch AX88178/79.
- **[golfmk7-Thread: Convert $5 USB-to-Ethernet adapter into D-Link DUB-E100](https://www.golfmk7.com/forums/index.php?threads/convert-5-usb-to-ethernet-adapter-into-d-link-dub-e100-for-mib2-hacking.387291/)** – EEPROM-VID/PID-Umschreiben (ASIX → DUB-E100) für MIB2.
- **[KeenLab: Experimental Security Assessment of BMW Cars (2018)](https://keenlab.tencent.com/en/whitepapers/Experimental_Security_Assessment_of_BMW_Cars_by_KeenLab.pdf)** – NBT (hu-intel/QNX) unterstützt bestimmte USB-Ethernet-Adapter (`/opt/sys/etc/umass-enum.cfg`), feste IP 192.0.2.1. **NBT, nicht EntryNav.**
- **[CarTech 80075, Seite 2](https://cartechnology.co.uk/showthread.php?page=2&tid=80075)** – `bїшшёяSLO`: EntryNav1-Linux unterstütze nur D-Link DUB-E100 und ASIX AX88772B am HU-USB-Port; nur Forenbehauptung, kein Erfolgsbericht.

## USB-Gadget / USB-Stick-Emulation (Medien, nicht Root)

- **[MPunktBPunkt/esp32.pidrive](https://github.com/MPunktBPunkt/esp32.pidrive)** – ESP32-S3 als USB-MSC-Medien-Gadget (erscheint als Massenspeicher, z. B. für NBT Evo).
- **[car-mp3-sync (Raspberry Pi als USB-Stick)](https://relit.ca/car-mp3-sync-raspberry-pi/)** – Pi Zero gibt sich als USB-Stick fürs Autoradio aus.
- **[raspberrypi/rpi-usb-gadget](https://github.com/raspberrypi/rpi-usb-gadget/)** – USB-ECM/RNDIS-Ethernet-Gadget.
- Für EntryNav1 kein Root-Weg bekannt: HU-USB ist Host-Media-Port, Updates signiert (XanderSDK33).
