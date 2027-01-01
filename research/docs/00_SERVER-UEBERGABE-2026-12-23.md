# Server-Uebergabe CarPlay F31 EntryNav 1 - Stand 23.12.2026 ~07:50

Alles, was der Server-Agent fuer die Weiterarbeit braucht. Zuerst diese Datei lesen. Details in den verlinkten Dokumenten und in `references/contact-2026-12-23/`.

## 0. Kernlage

- Fahrzeug: BMW F31 LCI 316d (2018), **EntryNav 1 / HU_ENTRYNAV** (Magneti Marelli, NVIDIA Tegra 3, Linux/GENIVI, ARMv7-A hard-float), Karte ROUTE.
- **Unsere HU (live, ENET read-only, 22.12.2026):** SW **130.026.001**; HWEL **000019FA 004.003.003**; BTLD **00001ABA 130.026.001**; FLSL **0000246E 130.026.001**; 17x SWFL **130.026.001** (Liste unten); IBAD **0000246A 130.026.001**; NAVD **00001DDF ff.03.01**; CAFD **00000DED 003.015.041**.
- **ENET read-only funktioniert:** Gateway `203.0.113.108` (per UDP-Discovery Port 6811; nicht `203.0.113.1`), HSFZ/UDS TCP 6801, UDS-Adresse HU `0x63`, Gateway `0x10`, Kombi `0x60`, DME `0x12`. Tools: `scripts/hsfz_probe.py`, `scripts/enet_dtc_read.py`; Captures `.local/captures/`. Details: `docs/runde-16-enet-live-2026-12-22.md`.
- **Kein Root/SSH/Zugriff bisher:** ENET ist nur Diagnose. TCP 22/23 am HU-Endpoint abgelehnt (Contact-Docs; unsere Unit nicht erneut gescannt).
- **NEU 23.12.:** 35 Kontakt-Dokumente (`references/contact-2026-12-23/`, spanisch, 300 KB, Sep-Okt 2026) + Website `https://ssh.bavarian-aa.uk` (bavarian-ssh-client) + MP4-PoC-Hinweis.
- **Wichtigster Abgleich:** Die Kontakt-Docs beschreiben als **installierte** Unit `130.008.*`. Ihre **Referenz-Firmware** ist **130.026.001** - genau unser Stand. Die dort analysierte F028/SSH-Kette ist also fuer unsere HU die passende Referenz (nicht fuer seine). Umgekehrt fehlen ihm die 130.008-Dateien.
- **PSdZData:** Der Kontakt hat Full (4.49.20 / 4.61.20 geprueft); Service-seitig wurden 4.49.20 (118 GB) geladen und 84 EntryNav-relevante Member (2.73 GiB) extrahiert (Doku 25, 26). Unsere Kiste hat **kein** PSdZData. Unsere Dateien: UPD07041/44/52 + Contact-Docs.

## 1. Unsere Live-Messungen (22.12.2026, 19:44-19:58)

- Setup: OBD2 -> ENET-Kabel -> UGREEN AX88179B (`en11`, DHCP) -> Mac. Mac: `203.0.113.244/16`; Default-Route blieb `en0` (WLAN). UGREEN per `networksetup -setdhcp "AX88179B"`.
- UDP-Discovery 6811: Gateway-Antwort `DIAGADR10`, MAC `XX:XX:XX:XX:XX:XX` (VIN nicht gespeichert). Danach TCP 6801 auf `203.0.113.108`.
- HU 0x63, DID F101: 23 Records. Header `01 01 00 17 20 01 08 8A 04 D2 01 00 00 10 00 00 00`.
  - HWEL 000019FA v004.003.003 (Recordtyp 01)
  - FLSL 0000246E v130.026.001 (07)
  - BTLD 00001ABA v130.026.001 (06)
  - SWFL v130.026.001 (08): 0000245C, 0000245D, 0000245E, 0000245B, 0000245F, 00002460, 00002461, 00002462, 00002250, 00002251, 0000246D, 00002465, 00002466, 0000225E, 0000225F, 000022C4, 0000268D
  - NAVD 00001DDF vff.03.01 (A1)
  - IBAD 0000246A v130.026.001 (0C)
  - CAFD 00000DED v003.015.041 (05)
  - F150: `0F 1B E0`; F187/F189: NRC 0x31; F18C Serial (von Probe redigiert).
- Gateway 0x10 F101 (8): 0000079C 04.0A.14; 0000079D 04.0A.32; 0000079E 04.13.02; 00000792 00.05.01; 00000F3A/0F38/0F3D/0F3B ff.ff.ff. F150 `0F 13 10`.
- Kombi 0x60 F101 (12): 000009C4 02.67.01; 00000B07 01.67.03; 000010F9 ff.ff.ff; 00000140 ff.ff.ff; 00001105 02.6B.30; 00001108 02.06.10; 0000110E/1111/1114 02.78.00; 0000110B/1117 02.78.0C; 000009C8 08.00.14. F150 `0F 16 38`.
- Spannung (DME 01 42): 19:46:56 `2C B0` = **11.44 V**; 19:48:35/37/39 je `39 E4` = **14.82 V**.
  - Spontaner Headunit-Neustart am Abend (ENET steckte, Agent sendete nichts) = plausibel Unterspannungs-Reset (11.44 V), nicht durch uns.
- DTC (read-only 19 02 FF, 19:56; `.local/captures/dtc-20261222-1958.json`):
  - HU 0x63: 111 Eintraege - 84x 0x50, 25x 0x40, 1x B7F8C6 (0x68), 1x E1C448 (0x6C). `19 01 FF` -> 7F 19 12.
  - Gateway 0x10: 36 - 33x 0x40, CD0487 (0x0C), 801C10 (0x4C), 801C11 (0x4C).
  - DME 0x12: 1 - 279000 (0x68); `19 01 FF` -> 59 01 FF 01 00 00.
  - Keine BMW-DTC-Tabelle; keine Deutung.
- USB-Ethernet-Test: AX88772B (B085X8BJMY) in Armlehne + LAN->UGREEN: **kein Link** (`en11` inactive, keine LED), auch nach iDrive-Neustart; am PC Link 10baseT. -> Adapter am Auto unbrauchbar, Rueckgabe empfohlen. USB-Stick im selben Port funktioniert. UGREEN bleibt fuer ENET.
- WLAN-Zwischenfall 22.12.: `networksetup -setmanual ... 160.48.199.99` als Gateway -> Default-Route ueber en11 -> kein Internet; 18:46 mit setdhcp behoben. Lehre: Test-IP nur ohne Router.

## 2. Was die Kontakt-Dokumente (references/contact-2026-12-23/, 35 Dateien) sagen

Grundlage: 300.499 Bytes, spanisch/englisch, Stand Sep-Okt 2026. **Ihre Unit: 130.008.\*** (BTLD 00001ABA/130.8.1, FLSL 0000246E/130.8.3, SWFL 00002466/130.8.3). **Referenz-Firmware: 130.026.001** (aus PSdZData 4.49.20). Kein Root auf ihrer HU erreicht.

- **Identifikation/ENET:** 0x63 ist HU (F101 mit 23 Records validiert; F18C Serial). Gateway (Lear) in ihren Captures `203.0.113.104`; HU-Endpunkt Marelli MAC `XX:XX:XX:XX:XX:XX`, IP `203.0.113.131`. TCP 22/23/3490 wurden mit RST/ACK abgelehnt (1000-Port-Scan: alle closed).
- **HSFZ:** Transport/Frames erforscht; UDP 6811->7811 Announcements, TCP 6801/6811; HSFZ-Header-Format, Tester 0xF4.
- **SSH im normalen Filesystem (Referenz 130.026.001):** EVFS enthaelt echten sshd, Konfiguration, PAM, Host-Keys, systemd-Link. Aber `fw-debug-mode.service` / `debug_mode_manager` schaltet Firewall/sshd; Field-Modus beendet SSH (passt zu beobachtetem geschlossenen Port 22). Debug-Modus waere aktivierbar.
- **Maintenance-Initramfs (Referenz):** systemd, Telnet via `maintenance.target.wants`; `sshd.service` vorhanden aber ohne Binary/Konfig im Inventar; `ifdeb` ist der Debug-USB-Ethernet-Interface (udev-Regeln); `startNET.sh`; **Boot in den Installer modifiziert Storage/Reboot**, daher nicht testen.
- **F028 Debug-Kette:** In 130.026.001: RID F028 ist RoutineControl 0x31. Weg: Mastercontroller -> Gateway-interner Wrapper (Tabelle {ptr32,RID16,res16}, Callback 0xDDBC0) -> prueft zwei Felder gegen 0x60/0x15 (Session/Security?) -> Event 0x4C480; Linux `vmostcdcfb` -> CCFB/Diag_HandleSidReq -> SID 0x31/DIAG_ServiceRtnCtrlExec -> Tabelle F028 -> Start/Results-Callback -> `debug_mode_manager` -> sshd/Firewall. Einige Zwischenstuecke (externer Handler, VMOST-Produzent) sind offen; MCU/Gateway Dispatch-Gate (27d) muss noch genau verglichen werden. **Kein Laufzeittest, keine Aktivierung.**
- **PSdZData:** 4.49.20 (118 GB) geladen, Hash/AV geprueft (Defender clean); 84 EntryNav-Member = 2.73 GiB extrahiert: KIS-Metadaten (20778 Records), FLSL 130.026.001 (Linux Bootloader & Maintenance, QB stage1/2, Installer-Kernel/-FS), EVFS/AppFS 130.026.001, KIS-Namen zu den 23 IDs. `00000DED` CAFD 003.015.028 exakt gefunden (nicht unser 003.015.041). 4.61.20 nur als Torrent-Metadaten angesehen.
- **NBT-Referenzen (QNX, nicht uebertragbar):** NBT_SSH.BIN ist NBT/QNX Plugin (pfctl/sshd Port 31); LP2022 unbekannt verschleiert. Fuer EntryNav ARM/Linux nicht brauchbar.
- **Empfehlung der Docs:** ENET als erster Weg; die fehlenden 130.008-Gegenstuecke (SWFL 00002465/2466/245C/245E, FLSL 0000246E...) besorgen bzw. vergleichen; kein Boot-/Installer-Test am Auto; kein UART-Senden.

Alle 35 Dateien liegen unveraendert in `references/contact-2026-12-23/` (Dateinamen 01..27d). Die dort verwiesenen Dateien 28/28a, `captures/`, `scripts/` liegen NICHT im Ordner (nur die 35 md). Das ist eine Luecke fuer den Server-Agenten (er hat vermutlich die Originalumgebung).

## 3. Neue Quelle: https://ssh.bavarian-aa.uk (bavarian-ssh-client)

- Freie Software von `[email-redacted]`, Version 0.2.3 (Stand 17.11.2026). Seite: "Connect car via ENET cable..."; "only opens SSH until reboot, nothing is persisted"; "free software, selling not permitted".
- Downloads: Windows (SHA-256 737c5f0d...0369), Android APK (b621bc40...c47), macOS zip (bbf622cd...81f1), Linux (e2ab32a7...c311). Daneben Link zu NBTApps (nbtapps.com/download).
- **Wir haben die macOS-Zip geladen** (`references/bavarian-ssh-client-2026-12-23/bavarian-ssh-client-macos.zip`, SHA-256 stimmt mit Website: `bbf622cd8a216f461c0a92d7bf9fb2edbe178dba9ae404c95cc8763de5e881f1`). **Nicht ausgefuehrt.**
- Strings im Binaer: `/nbtctl info`, `/nbtctl pair`, "hu-omap", "nbtctl", "NBTApps Agent". Das deutet auf **NBT/OMAP (NBT Evo? iDrive 4/5/6)**, nicht zwingend EntryNav 1. Auf der Website keine Modellliste. Bedienung: ENET, Auto finden, "Enable SSH", Install (nbtapp agent), Pair.
- => Auf unserer EntryNav 1 ungetestet; vor Nutzung Scope klaeren (Frage an Betreiber oder vorsichtiger Test mit ENET). Falls es nur `hu-omap` kann: fuer uns wertlos.
- Snapshots: `references/bavarian-ssh-client-2026-12-23/page.html`, `nbtapps-download.html`.

## 4. MP4-PoC (Kontakt)

- Screenshot (23.12. 07:35): Datei **`poc_frag_QUE_CRASHEO_LA_HU.mp4`**, **0,77 kB**, Typ mp4, Download-Icon. WhatsApp-Uebertragung schlug fehl; Datei fehlt noch. Screenshot archiviert: `references/bavarian-ssh-client-2026-12-23/poc-mp4-screenshot-2026-12-23.webp` (SHA-256 8deb2fb0...c70).
- Name heisst sinngemaess "PoC-Fragment, das die HU gecrasht hat". 0,77 kB = minimales MP4 (vermutlich ftyp + moov/mdat mit frag/boom). Vermutlich Media-Parser-Crash (ISO BMFF `frag`-Box / Groesse/Offset), konsistent mit "MP3/Video-Buffer Overflow"-Behauptung des Kontakts.
- **Nicht rekonstruiert** (Bytes unbekannt). Optionen: Kontakt um Hexdump/Base64 der 770 Bytes bitten (passt in Chat), oder eigenes minimales MP4 mit kaputter `frag`-Box fuzzen; erst offline analysieren, nicht am Alltagsauto ohne Risikoabschaetzung.
- Der Kontakt schickt die Datei ggf. morgen.

## 5. Naechste Schritte (Prioritaet)

1. **MP4 holen/analysieren** (Hash, Boxen, Länge der `frag`-Wildnis); gegen 130.026.001 Media-Stack (GStreamer/OpenMAX, libtag) pruefen. Erst offline.
2. **F028-Kette nutzen:** Unsere Unit = 130.026.001 = Referenz der Kontakt-Docs. Dokumente 26c/26d/27/27a/27d lesen; pruefen, ob RoutineControl F028 ueber ENET erreichbar/erlaubt ist; Session/SecurityAccess-Anforderungen aus 27a/27b/27d. Vorsicht: jede Aenderung an Session/Debug ist ein Eingriff (kein Read-only mehr); vorher Plan + Zustand dokumentieren.
3. **Kontakt-Docs mit unserer Unit abgleichen:** Welche Dateien/Ergebnisse gelten fuer 130.026.001 (uns) vs 130.008.* (Kontakt)? Die Docs sind fuer 130.026.001-Referenz; ihre fehlenden Gegenstuecke sind 130.008, also fuer uns egal. KIS-Namen fuer unsere 23 IDs aus 27b/26a uebernehmen.
4. **SSH-Client:** pruefen, ob `bavarian-ssh-client` EntryNav 1 unterstuetzt (evtl. Kontakt fragen). Nicht blind am Auto ausfuehren; wenn, dann nur mit Zustimmung/Beobachtung.
5. **PSdZData:** Zugriff auf 4.49.20-EntryNav-Auszug (84 Member, 2.73 GiB) oder Full via Kontakt/Server; wir brauchen nur die 130.026.001 SWFLs/FLSL/CAFD + Media/sshd-Dateien.
6. **Fallback:** MMI-Box fuer EntryNav 1 (ausdruecklich HU_ENTRYNAV/ROUTE bestaetigen lassen, ~250-750 EUR) oder EntryNav2/NBT-Evo-Retrofit.

## 6. Dateien/Karten (neu)

- `references/contact-2026-12-23/` - 35 Kontakt-Dokumente, unveraendert.
- `docs/runde-18-contact-dokumente-2026-12-23.md` - Einordnung/Zusammenfassung (diese Datei ist die ausfuehrliche).
- `docs/runde-19-bavarian-ssh-client-2026-12-23.md` - Website/Tool.
- `docs/runde-20-mp4-poc-hinweis-2026-12-23.md` - MP4-Screenshot.
- `references/bavarian-ssh-client-2026-12-23/` - HTML-Snapshots, macOS-Zip, Screenshot.
- `.local/captures/` - ENET-Rohdaten (capture-*.jsonl, dtc-*.json).
- `scripts/` - hsfz_probe.py, enet_dtc_read.py, entrynav1-inventory.sh.
- `docs/` - alle bisherigen Runden (14-17, 15..), `docs/quellen.md`, `docs/open-source-repos.md`, `docs/forschungsprotokoll.md`, `docs/uebergabe-2026-12-22.md`.
