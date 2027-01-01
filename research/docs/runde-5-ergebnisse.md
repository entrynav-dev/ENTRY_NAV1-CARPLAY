# Runde 5 – Teardown-Textarchiv, Bildgrenzen, ACP-/Bench-Vorbereitung

Stand **20.12.2026**. Fortsetzung von [`runde-4-ergebnisse.md`](runde-4-ergebnisse.md).

## 1. Chinesischen Teardown-Artikel als Text gesichert

Die Artikel „BMW 的 Head Unit 主机“ (EET China, 14.06.2020) und der Eefocus-/与非网-Spiegel wurden über `r.jina.ai` als Text geladen: [`references/eet/`](../references/eet/README.md) (`eet-china-entrynav-2020-06-14-jina.txt`, 40.077 B; `eefocus-entrynav-mirror-jina.txt`, 64.795 B). Kernaussage des Artikels: **ID5 Entry Nav (~2015): nVIDIA ESOC3, 1 GB DDRII SDRAM, 512 MB SLC NAND Flash**; ab Entry Nav EVO (2016–2018) Xilinx FPGA/Intel Atom/NVIDIA GPU. Die FCC-Spec (Rev 1.00) ergänzt unabhängig **16 GB Managed NAND (Micron MTFC16GEK) für NAV**, sodass beide Speicherangaben plausibel koexistieren können.

Die sieben Artikelbilder (u. a. Blockdiagramm und Mainboard-Vorder-/Rückseite) sind weiterhin **nicht** als Dateien gesichert. Versuche: direkter Abruf über IPv4/IPv6/HTTP1.1/http (Timeout bzw. HTTP2-Stream-Fehler), Wayback (`web/2023id_/…` → 404), wsrv.nl/images.weserv.nl (Timeout), `r.jina.ai` auf die Bild-URLs (nur automatische Alt-Texte, keine Binärbilder; für `jMZJbm.png` z. B. „Two separate pictures of both aspects of led motherboard“ – maschinell, keinesfalls als Hardwarefakt verwenden). Die Figuren-/Bildlücke bleibt im Bilder-README dokumentiert.

## 2. ACP-/Bench-Vorbereitung

- **Apple-Auth:** `/dev/i2c-0`, 7-Bit `0x10` (ELF-belegt) ist derselbe Default wie in Upstream `cp_acp.c` (unterstützt Version 0x03/0x05/0x07). Erster read-only Test nach Zugang: `/dev/i2c-0` öffnen und nur die Chipversion lesen (im Prinzip `entry_carplay --i2c-probe` / `--stop-after acp`); keine Schreib-/Signaturaufrufe vor Backup.
- **ENET-/Diagnose:** Für den Debug-Status ist die passende `entrynav.prg`-Version nötig; der argumentlose Status-Job wird **nicht geraten**, sondern in Tool32/EDIABAS ausgeführt und der Hex-Request/Response mitgeschnitten (Runde 3/4). Keine Session-/Security-Experimente, keine UDS-Übertragung von EntryNav2.
- **Physische Prüfung:** Die FCC-Fotos (Runde 3) zeigen die Logic Core nicht; Apple-Chip/Tegra/SoC bleiben unter Metallabdeckungen. Die FCC-Spec nennt die Apple-Authentication-Chip-Funktion in der Basis-Tabelle und einen optionalen MPC5668-Debug-UART (RS-232) auf Fakra-Pin 11/14. Für Root ist beides ohne Schreibzugriff zu prüfen; kein UART-Kontakt an Alltagshardware.

## 3. Nächste externe Schritte

1. **Fahrzeug-Check:** Kartenversion `ROUTE/WAY/EVO`; bei ROUTE EntryNav 1, sonst Branch wechseln.
2. **Kontakt:** neutrale Anfragen an `pRoxxxDD` (Bolo/V850-Bezug, EntryNav1-HWEL, USB-Port/IP), `u/alfiestutoring` (Touchstatus, Foto, UART-Pinout/Log/Passwort-/Root-Weg), `u/its-tonyy` (öffentliche/teilbare Erkenntnisse, keine vertraulichen Dumps). Vorlagen: [`kontaktvorlagen.md`](kontaktvorlagen.md). Es wurden **keine** Nachrichten versendet.
3. **Bench:** unit mit dokumentierter HWEL/SWFL; zuerst `scripts/entrynav1-inventory.sh`; dann ggf. argumentloser Debug-Status-Job; kein Dump/Flash ohne vorherigen Plan und geprüften Rückweg.

**Unverändert:** Kein reproduzierbarer Root-/SSH-Weg auf EntryNav 1, kein EntryNav-1-Installer, kein vollständiger Dump. Der wahrscheinlichste Auto-Branch bleibt vor dem Kartencheck EntryNav 2/NBT EVO (siehe Runde 1).
