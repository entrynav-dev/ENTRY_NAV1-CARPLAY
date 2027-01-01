# Laptop- und Auto-Vorbereitung (Stand 23.12.2026)

Ziel: Der Laptop wird auf denselben Stand gebracht wie dieses Projekt und dann
zunaechst **nur lesend** an den F31 angeschlossen. Keine Schreibzugriffe, kein
F028-Enable und kein Adapter-Experiment am Alltagsauto, solange die read-only
Basis fehlt. Der grosse englische Fragenkatalog fuer den Kontakt-Agenten liegt in
[contact-deepseek-master-prompt-2026-12-23.md](contact-deepseek-master-prompt-2026-12-23.md).

## 1. Repo und Werkzeuge auf dem Laptop

1. Privates Repo klonen (Zugang nur ueber den eigenen GitHub-Account):
   `git clone https://github.com/lerngaertenforchheim/carplay-f31-entrynav.git`
2. Werkzeuge: `python3` (3.10+), `git`, `tcpdump`/Wireshark, `ssh`, optional `nmap`
   und `hashcat`. Fuer Windows: Wireshark/Npcap und eine Python-Installation.
3. Test ohne Auto:
   `python3 exploit/verify_chain.py` muss `passed 11/11` melden.
   `python3 exploit/entrynav_uds_enet.py --help` muss die Befehle
   `status`, `enable`, `disable`, `raw` zeigen.
4. Wichtig: Das Repo enthaelt die Referenz 130_026_001 und die alten Staende,
   nicht die installierten 130_008.003-Bytes der Kontakt-HU. Die Referenz ist
   keine Messung am eigenen F31; die eigene read-only-Baseline vom 22.12.2026
   steht in `docs/runde-16-enet-live-2026-12-22.md` (F101: 130.026.001).

## 2. Vor dem Anschliessen (Auto)

- Zuerst die Generation pruefen: Karte `ROUTE` = EntryNav 1, `WAY` = EntryNav 2,
  `EVO` = NBT EVO. Die Besitzerangabe ist EntryNav 1, aber fuer einen F31 316d
  2018 ungewoehnlich; HWEL/SWFL/I-Step muessen read-only bestaetigt werden.
- Zündung an, Motor aus, kein Laden/Programmieren waehrend der Fahrt. Bei
  laengeren Aktionen stabile Stromversorgung sicherstellen.
- Laptop-WLAN und andere Netze aus, damit keine Routen/Traffic das ENET-Interface
  ueberlagern. Laptop-Ethernet und ENET-Adapter notieren.
- Vor dem Einstecken eine Aufnahme starten, die den kompletten Zeitraum abdeckt:
  `tcpdump -ni <iface> -e -w enet-baseline-$(date +%Y%m%d-%H%M%S).pcapng`
  (Windows: Wireshark/dumpcap auf dem physischen Ethernet-Interface).
- Keine fremden Tools, keine Passwortfolgen, keine FC-/E-Sys-Write-Jobs.

## 3. Read-only ENET-Baseline

1. ENET-/OBD-Kabel an OBD und Laptop-Ethernet. Das ENET-Interface ist typischerweise
   link-local; die konkrete Gateway-/HU-Adresse nicht raten, sondern aus ARP/DHCP/
   TCP-6801-Traffic der Aufnahme bestimmen. In den Kontaktberichten wurden
   203.0.113.104, 203.0.113.131 und 203.0.113.129 beobachtet; das sind
   verschiedene Endpunkte/Sitzungen, keine austauschbaren Adressen.
2. Link pruefen: `ip link`/`ip addr` (Linux) bzw. `ifconfig` (macOS), ARP ansehen,
   danach vorsichtig `ping` auf die beobachtete Adresse.
3. ENET/HSFZ: TCP 6801. Testweise nur die Frames bauen:
   `python3 exploit/entrynav_uds_enet.py --host <beobachtete-IP> --dry-run status`
4. Erster realer Request: F101 (read-only) an Ziel 0x63:
   `python3 exploit/entrynav_uds_enet.py --host <beobachtete-IP> raw "22 F1 01"`
   Rohe Antwort, Frame-Aufbau, Quell-/Zieladresse und Zeitstempel mitschneiden.
   Positiv beginnt die UDS-Antwort mit `62 F1 01`; die 23 Register in den Kontakt-
   berichten sind das Vergleichsmuster, nicht die Werte des eigenen Autos.
5. Kein `31 01 F0 28 01` (enable) senden. Ein `31 03 F0 28` (status) ist der
   naechste denkbare read-only Test, aber nur wenn die F101-Antwort sauber ist und
   der Kontakt-Agent den Aufbau vorher bestaetigt hat (HSFZ-Tester 0xF4, Ziel 0x63,
   Laenge/Kontrolle, moegliche Gateway-Weiterleitung).
6. Nach dem Abstecken die Aufnahme stoppen und SHA-256 bilden.

## 4. Was vom eigenen Auto gesammelt und zurueckgeschickt wird

- F101-Rohantwort und dekodierte 23 Register, Request/ACK/Response-Frames.
- PCAPNG (Baseline plus F101) mit SHA-256 und Uhrzeit/Zeitzone.
- VIN nur lokal/vertraulich; I-Step, HWEL, BTLD, SWFL, CAFD, FA/SVT, Produktions-
  datum, Displaygroesse und Versionsseite (`ROUTE`/`WAY`/`EVO`).
- Fotos von Typenschild/Headunit/Display ohne oeffentliche Veroeffentlichung.
- `ip addr`, `ip route`, `dmesg` (USB/Ethernet), verwendete Kabel/Adapter,
  exakte Befehle und Ausgaben.
- Keine Passwoerter, keine Keys, keine VIN in oeffentlichen Issues.

## 5. Nur Bench: F028 und USB-Adapter

- F028: Status `31 03 F0 28` zuerst. Enable `31 01 F0 28 01` erst wenn der
  Status sauber antwortet, die Version/Gate-Frage geklaert ist und ein Backup-/
  Recovery-Plan existiert. Im Linux-Handler ist kein SecurityAccess codiert; in
  der Referenz 130_026.001 prueft der vorgelagerte Gateway-Callback Session 0x60
  und Security-Level 0x15 und antwortet sonst 0x7E. Fuer 130_008.001/003 fehlen
  die Vergleichsbytes.
- Der Status-Handler fuehrt `debug_mode_manager status` aus und liefert Text aus
  `/tmp/CDC_IC_DebugStatus.txt` (`field`/`debug`). Ein Status-Request ist keine
  Garantie fuer einen SSH-Login.
- USB-Adapter: nur D-Link DUB-E100 (`2001:3c05`) oder ASIX AX88772B
  (`0b95:772b`) sind in der Referenz-udev-Regel genannt. Reihenfolge (Adapter vor
  oder nach F028) und Erreichbarkeit muessen auf einer Bench-Unit gemessen werden.
  Bei einem Fehlversuch `dmesg`/`lsusb`, VID:PID, Link-Status und die exakte
  Reihenfolge dokumentieren.
- Passwort: Der DES-Hash `[REDACTED-ROOT-HASH]` ist nicht geknackt. Der alte Stand
  010_006_019 hat `[REDACTED-USER]`/`[REDACTED-PASSWORD]`, der neue nicht. Kein Passwort-Bruteforce am Auto.

## 6. Abbruchkriterien

- Keine stabile ENET-Verbindung, kein sauberer F101-Response oder unklare
  Zieladresse -> stoppen, nur Capture/Logs sichern.
- Unerwartete Reset-/Reboot-/Fehlermeldungsmuster -> sofort abstecken, nichts
  wiederholen, Logs sichern.
- Keine Eingriffe/Writes ohne Bench-Unit und gepruefte Rueckfallstrategie.

## Secrets beim Klonen wiederherstellen

Die Zugangsdaten fuer den PSdZData-Download (qBittorrent/Mullvad) liegen im privaten Repo unter `secrets/`. Nach dem Klonen:

```bash
bash scripts/restore-secrets.sh --base /workspace --dry-run   # Ziele anzeigen
bash scripts/restore-secrets.sh --base /workspace             # kopieren, Rechte 600
```

Nur auf dem eigenen Laptop ausfuehren; nicht in oeffentliche Issues/Logs kopieren. Details: `secrets/README.md`.
