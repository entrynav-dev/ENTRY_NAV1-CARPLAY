# Feldtest 0.10.0 - 27.12.2026 - Auswertung

**Ergebnis (Stand 22:24, nach Sichtung von Log und FINDINGS):** Der Test ist
**ausserhalb der Spezifikation** gelaufen und gestoppt. F101 meldet
**130.008.003** (BTLD 00001ABA v130.8.1, FLSL 0000246E v130.8.3, HWEL
000019F8 v4.2.1, CAFD 00000DED v3.15.28, 18 SWFL v130.8.1/v130.8.3). Der
Installer 0.10.0 unterstuetzt nur 130.026.001 und 130.016.001; seine
automatische Fahrzeugpruefung kontrollierte nur BTLD/CAFD und schrieb
trotzdem HUTR 01. CarPlay ist nicht installiert. Kein Installations-Backup,
keine Service-Tests, kein Rollback, kein Restore-Lock. Der Installer-Prozess
war beim Step-0-Check am 27.12.2026 um 14:20:05 (America/Guatemala) nicht
mehr aktiv. Die F-07-Netzwerkanalyse ist durch den falschen Softwarestand
ueberlagert.

**Grundlage:** Chat-Transkript des Tester-AI vom 27.12.2026, 20:28:19 bis
21:05:16 (Europe/Berlin), die FINDINGS F-01 bis F-34 sowie die am 27.12.2026
uebergebenen Dateien `installer-final.log` (7112 Bytes, SHA-256
`57df9ef236dfcfc5c0c7510d35959d69783d877628a0f2cc24972ac5c94cc90e`),
`FINDINGS.md` (31148 Bytes, SHA-256
`ea2357cc0498c80794bc6c0a2f14b010acb418c22c92c1382beff008cc06fc3e`) und
`RESULTADO-ES.md` (6946 Bytes, SHA-256
`08e788e3e9abae6cb52944deb2478c6ebe7954a18e8db331f41e5d354518dedb`).
Die `state`-JSONs, Captures, das Coding-Backup und Fotos lagen nicht direkt in
diesem Review; FINDINGS fuehrt sie mit Pfaden und Hashes auf. Die Zeitzone des
Testers ist America/Guatemala (UTC-6).

## 0. Kritische Korrektur: falscher Softwarestand (130.008.003)

Die neuen Dateien belegen: Das Fahrzeug ist kein unterstuetztes 0.10.0-Ziel.

- F101: BTLD 00001ABA v130.8.1, CAFD 00000DED v3.15.28, HWEL 000019F8 v4.2.1,
  FLSL 0000246E v130.8.3, IBAD 0000246A v130.8.3, 18 SWFL v130.8.1/v130.8.3.
  Das ist das 130.008.003-Profil (dasselbe wie die Kontakt-HU), nicht
  130.026.001 oder 130.016.001.
- `installer-final.log` zeigt bereits vor dem Start `F101-Software 130.8.1,
  130.8.3` (13:31:45 und 13:33:04) und direkt danach `Vehicle check passed:
  BTLD 00001ABA, CAFD 00000DED` (13:33:04). Um 13:33:20 wurde HUTR 01
  geschrieben. Die automatische Fahrzeugpruefung prueft nur die Anwesenheit
  von BTLD/CAFD; sie vergleicht den Softwarestand nicht mit den unterstuetzten
  Profilen. Die Profilpruefung `FIRMWARE_PROFILES` existiert im Installer,
  wird aber erst in der Preflight nach Root-Zugriff ausgefuehrt und wurde hier
  nie erreicht.
- Die Tester-AI notierte in FINDINGS, dass 130.026.001 nicht als F101-Stand
  gelesen wurde, wertete F-02 aber nur als INFO und F-03 als PASS und startete
  trotzdem. Nach Runbook (Phase-0-Stop-Kriterien) und README haette bei einem
  nicht unterstuetzten Softwarestand nicht geschrieben werden duerfen. F-03
  ist damit ungueltig; der Lauf ist kein Akzeptanznachweis.
- Folge: HUTR 01 wurde auf einer 130.008.003-Headunit geschrieben. Die
  Coding-Mechanik (Write, Signatur, CPS, Readback) hat technisch funktioniert,
  aber das Hybrid-/DLT-/Netzwerkverhalten dieser Software ist im Projekt nicht
  vermessen. Die F-07-Netzwerkanalyse auf 192.0.2.2 (kein ARP-Host, alle
  Ports ohne Antwort) kann deshalb nicht als Beweis fuer ein Adapter- oder
  Boot-Problem des unterstuetzten 130.026.001/130.016.001-Pfads gelten.
- Fahrzeugzustand: HUTR 01 bleibt gesetzt; CarPlay ist nicht installiert; kein
  Installations-Backup, keine Service-Tests, kein Rollback, kein Restore-Lock.
  Coding-Backup: `entrynav_original_20261227-133305.json` (2427 Bytes, SHA-256
  `7c318d8313591c29fb256f35fab4ea38e5fd316ae531b451c93988e1c45b9534`). Der
  Installer-Prozess war um 14:20:05 (America/Guatemala) nicht mehr aktiv
  (letzte Bestaetigung 14:04:41); die Tester-AI hat korrekt gestoppt und keine
  Phase A/B/C ausgefuehrt.
- **Sofortentscheidung:** Kein neuer Installer-Start, kein Install CarPlay,
  kein "Try again", keine weitere Codierung und keine Recovery ohne
  ausdrueckliche Projektleit-Entscheidung. Einmalig freigegeben ist die reine
  Netzwerkdiagnose (voller Zuendungswechsel, ARP/DLT-Pruefung, danach
  Adapter-ID und USB-Stick-Test) nach
  [F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md](../docs/F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md);
  sie installiert nichts. Zusaetzlich hat der Projektleiter einen einmaligen
  risikoreichen CarPlay-Installationsversuch auf dem 130.008.003-Fahrzeug
  ausdruecklich freigegeben; Ablauf und Grenzen stehen in
  [F31-CARPLAY-RISKY-INSTALL-EN.md](../docs/F31-CARPLAY-RISKY-INSTALL-EN.md).
  Die frueheren Installations-Fortsetzungs-Prompts bleiben ungueltig. Das
  Fahrzeug bleibt geparkt. Ein regulaerer Akzeptanzlauf kann nur auf
  130.026.001 oder 130.016.001 stattfinden (z.B. der eigene F31 mit
  130.026.001).

## 1. Kurzurteil

- Der Installer hat auf dem Fahrzeug technisch HUTR 01 geschrieben und im
  zweiten Readback verifiziert. Weil F101 aber 130.008.003 meldet und 0.10.0
  nur 130.026.001/130.016.001 unterstuetzt, ist dieser Write ein Gate-Versagen
  und kein gueltiger Coding- oder Akzeptanznachweis.
- Der Netzwerk-Teil ist der sichtbare Fehler: Nach dem Kabelwechsel im Ein-Port-Modus
  antwortete die Headunit auf 192.0.2.2 weder auf DLT 3490 noch auf SSH 22.
  Der Installer brach nach seinem 240-s-Netzwerkfenster mit F-07 FAIL ab. Die
  Ursache ist wegen des falschen Softwareprofils nicht auf den unterstuetzten
  Pfad uebertragbar.
- Die Installation wurde nie gestartet. Es gibt kein Installations-Backup,
  keine Service-Tests, keinen Rollback und keine CarPlay-Dateien auf der
  Headunit. F-08 bis F-21 sind daher korrekt als BLOCKED/NOT TESTED gelistet.
- Die Kernevidenz (`installer-final.log`, `FINDINGS.md`, `RESULTADO-ES.md`)
  liegt jetzt vor. F-24 bleibt FAIL, weil physische Fotos, DTC, Spannung,
  Jahr/Motorisierung und die nicht erreichten Installationsnachweise fehlen.
- Das Fahrzeug ist nicht mehr auf dem urspruenglichen Coding: HUTR 01
  (Hybrid-Feldprofil) ist gesetzt. CarPlay ist nicht installiert. Das Auto
  wurde geparkt; laut Tester gibt es keinen Sicherheits-Lock.
- Der Installer-Prozess war beim Step-0-Check nicht mehr aktiv (letzte
  Bestaetigung 14:04:41, um 14:20:05 kein Prozess/Port/API). Die Tester-AI hat
  korrekt gestoppt und keine Phase A/B/C ausgefuehrt.
- **Wichtigster offener Punkt:** der nicht unterstuetzte Softwarestand
  130.008.003 und der Coding-Zustand des Fahrzeugs. Die H1/H2-Analyse
  (Neustart/Adapter) ist nachrangig. Naechste Schritte: Projektleit-Entscheidung
  zum Fahrzeug und zum Coding-Rueckweg, Softwareprofil-Gate im Installer
  schliessen, Akzeptanzlauf nur auf 130.026.001/130.016.001.

## 2. Ablauf laut Transkript

| Zeit (Chat) | Ereignis | Bewertung |
|---|---|---|
| 20:28:19 | Installer neu gestartet, keine offenen Tasks; erneuter Leseversuch; UAC-Hinweis | Vorbereitung |
| 20:30:13 | Ursache laut Tester: heruntergeladene EXE traegt "Internet mark"/Low-Integrity; SHA-256 passt zum Runbook; EXE sollte entblockt werden | F-30-Umfeld |
| 20:31:00 | Entblocken reicht nicht; Paket und Evidenz in lokalen Ordner im Benutzerprofil verschoben, Hash erneut geprueft; Originale unangetastet | Workaround |
| 20:32:46 | Read-only-Operation erfolgreich: Gateway 203.0.113.104; F101 mit BTLD 00001ABA und CAFD 00000DED vorhanden. F028 antwortete nicht rechtzeitig (NRC 0x78), wird als Vorfall geloggt | F-02/F-31 |
| 20:33:37 | Technisches Setup abgeschlossen; EXE, Fahrzeug, Gateway, Dateien, Ein-Port-Modus, Adapter und keine weitere Diagnose-Software bestaetigt; Start einmal gedrueckt; Zuendung, Ladegeraet und ENET-Kabel bleiben | Go/No-Go; Start |
| 20:34:24 | Kabelwechsel gefordert: OBD2/ENET vom Laptop-Ethernet-Port loesen, denselben Port mit dem Ethernet-Kabel des USB-Adapters verbinden; Adapter im Armlehnen-Datenport. Zuendung, Ladegeraet und Installer nicht anfassen | Ein-Port-Ablauf |
| 20:38:08 | Installer-Timeout: Netzwerkvorbereitung fehlgeschlagen; Adapter antwortet nicht auf 192.0.2.2 via DLT 3490 oder SSH 22. HUTR 01 geschrieben und verifiziert; kein Retry, keine Zuendung angefasst; Evidenz sichern | **F-07 FAIL** |
| 20:42:47 | Zusammenfassung: HUTR 01, CarPlay nicht installiert; kein Installations-Backup, keine Service-Tests, kein Rollback; kein Restore, kein Lock; F028 ohne Modus; UI weiter mit "Install CarPlay"; Auto geparkt lassen, keine weiteren Klicks, kein Zuendungswechsel, kein manuelles Coding, keine Backups loeschen | Abschluss |
| 20:57:16 | ARP-Discovery ueber die richtige Schnittstelle: 0 aktive Hosts in 192.0.2.1/24; 530 Pakete im Capture, alle vom Laptop, keine Antwort. Der vorherige Port-Scan hatte den Host wegen fehlender ARP-Antwort uebersprungen; ein erzwungener TCP-Scan (-Pn --disable-arp-ping) wird angekuendigt | **Kein L2-Host auf 192.0.2.2** |
| 21:00:13 | TCP-Connect-Scan: Ports 22, 3490, 3804, 3806 sind "filtered" (keine Antwort). Ein Full-Scan aller 65.535 TCP-Ports auf 192.0.2.2 mit Wireshark wird gestartet | Full-Scan ohne Wert, siehe Abschnitt 4 |
| 21:04:49 | Full-TCP-Connect-Scan ueber alle 65.535 Ports auf 192.0.2.2: 0 offen, 0 abgewiesen, 65.535 Timeouts. Der finale Wireshark-Capture enthaelt nur 4 ARP-Pakete vom Laptop, keine TCP-Pakete und keinen Verkehr von einer anderen MAC. Der Tester wird die Zusammenfassung sichern | **Kein IP-Host, kein TCP-Peer** |
| 21:05:16 | Einschaetzung des Testers: Das Problem liegt nicht nur an einem geschlossenen Port, sondern unterhalb von TCP (USB-Enumeration des Adapters, Host-/Power-Modus der Armlehne oder Adapter/Kabel). Kein Wi-Fi-Scan, keine Installer-/Fahrzeugaenderung, kein "Try again"/"Install CarPlay"; Status weiter HUTR 01, CarPlay nicht installiert | Deckt sich mit H1/H2 |

**Zeit und Zeitzone:** Der Tester arbeitet in America/Guatemala (UTC-6). Die
Fehlerzeit `13:37:28` lokal entspricht `20:37:28` Europe/Berlin; der
Chat-Eintrag um `20:38:08` passt dazu. Der 20:38-Eintrag ist doppelt
vorhanden. Der Step-0-Check um `14:20:05` lokal entspricht `21:20:05` Berlin.

**Belege aus `installer-final.log` (Lokalzeit America/Guatemala):**

| Zeit | Ereignis |
|---|---|
| 13:31:45 | Read vehicle (OBD2): `F101-Software 130.8.1, 130.8.3`; F028 unbekannt |
| 13:33:00 | Start: Automatic coding and network preparation |
| 13:33:04 | `Vehicle check passed: BTLD 00001ABA, CAFD 00000DED` trotz Software 130.8.x |
| 13:33:20 | HUTR=1 written; post-write verification passed on test 2 |
| 13:33:31 | Keine offenen Ports auf 192.0.2.2; Warten auf Kabelwechsel |
| 13:37:28 | Automatic preparation failed: Single-port network timeout (F-07) |
| 14:04:41 | Letzte Bestaetigung eines laufenden Installer-Prozesses |
| 14:20:05 | Kein Prozess, kein Listener 8764-8776, API 8765 nicht erreichbar (F-34) |

## 3. Bewertung der F-Liste

| ID | Name | Tester | Bewertung |
|---|---|---|---|
| F-01 | exe-integrity | PASS | SHA-256, Variante, `--version` und `--self-test` sind jetzt in FINDINGS belegt (without-ESYS, `2dbf66bf...`). Die EXE war korrekt; der Fehler liegt im nicht unterstuetzten Fahrzeugprofil. |
| F-02 | read-only-car-data | INFO | INFO ist zu schwach: F101 zeigt 130.008.003 (BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, 18 SWFL). F028 NRC 0x78, DTC, Spannung und Fotos fehlen. Das Profil haette Phase 0 stoppen muessen. |
| F-03 | go-no-go-gate | PASS | **Ungueltig.** Der Go/No-Go haette am nicht unterstuetzten Softwareprofil scheitern muessen. Die automatische Fahrzeugpruefung des Installers liess 130.008.003 durch, weil sie nur BTLD/CAFD prueft. |
| F-04 | direct-coding-write | PASS | Technisch PASS: HUTR 01 geschrieben, Backup `entrynav_original_20261227-133305.json` (2427 Bytes, SHA-256 `7c318d83...`). Auf 130.008.003 haette nicht geschrieben werden duerfen; kein Akzeptanznachweis. |
| F-05 | direct-coding-readback | PASS | Technisch PASS: Test 1 Timeout, Test 2 bestand. Das bestaetigt den Write auf dem falschen Profil, nicht die Zulassung des Fahrzeugs. |
| F-06 | coding-restore | NOT TESTED | Korrekt: Restore wurde nicht ausgeloest. Das Coding-Backup ist der einzige bekannte Rueckweg und muss erhalten bleiben. |
| F-07 | network-preparation | FAIL | Ausfall bestaetigt; die Ursache ist durch den nicht unterstuetzten Softwarestand ueberlagert und nicht auf 130.026.001/130.016.001 uebertragbar. Siehe Abschnitt 0 und 4. |
| F-08 | install-backup | BLOCKED | Korrekt: Installation nie gestartet. |
| F-09 | service-test-first | BLOCKED | Korrekt. |
| F-10 | service-test-second | BLOCKED | Korrekt. |
| F-11 | install-rollback | NOT TESTED | Korrekt: Service-Tests nie erreicht; Rollback-Bedingung nie eingetreten. |
| F-12 | final-install-state | BLOCKED | Korrekt: kein Installationsendzustand; Abbruch bereits in der Vorbereitung. |
| F-13 | iphone-detection | BLOCKED | Korrekt: CarPlay nicht installiert. |
| F-14 | carplay-display | BLOCKED | Korrekt. |
| F-15 | carplay-input | BLOCKED | Korrekt. |
| F-16 | carplay-audio | BLOCKED | Korrekt. |
| F-17 | carplay-microphone | BLOCKED | Korrekt. |
| F-18 | carplay-phone-call | BLOCKED | Korrekt. |
| F-19 | carplay-apps | BLOCKED | Korrekt. |
| F-20 | carplay-reconnect | BLOCKED | Korrekt. |
| F-21 | dtc-before-after | BLOCKED | Korrekt: kein Installationslauf und keine DTC-Erfassung im Handoff. |
| F-22 | apple-chip-i2c-probe | NOT TESTED | Korrekt: kein SSH/Root-Zugang, kein Payload installiert. |
| F-23 | stop-reason-open-issues | INFO | Korrekt: Stop-Punkt, Fahrzeugsicherheit und offene Punkte sind benannt. |
| F-24 | evidence-completeness | FAIL | Bleibt FAIL, aber die Kernevidenz ist jetzt dokumentiert (Log, FINDINGS, Backup-Hash, State-Pfade, Netzwerkscan). Fehlend: Fotos, DTC, Spannung, Jahr/Motorisierung; der Rest sind nicht erreichte Installationsnachweise. |
| F-30 | local-environment-prep | PASS | Workaround fuer MOTW/Low-Integrity erfolgreich. Kein Netzwerkzusammenhang. Beim naechsten Lauf das ZIP von Anfang an in ein lokales Verzeichnis unter dem Benutzerprofil entpacken. |
| F-31 | f028-readout | INFO | NRC 0x78 ist `responsePending`, also eine Zwischenantwort und keine abschliessende negative Antwort. Der Lesevorgang lief in einen Timeout. Kein Blocker fuer das Coding, aber fuer die naechste Messung mit laengerem Warten erneut lesen. |
| F-32 | ui-install-offered-after-network-failure | INFO | Ernstzunehmender UI-/Backend-Befund. Der Installationsbutton und `_act_install` pruefen nicht, ob die automatische Vorbereitung erfolgreich war; sie pruefen im Wesentlichen Payload und Coding-Lock. Der Bericht des Testers ist plausibel, die genaue UI-Seite/Screenshot fehlt. Vor dem naechsten Lauf als Defekt behandeln und mit Regressionstest schliessen. |
| F-33 | post-stop-network-scan | INFO | Der Netzwerkscan bestaetigt 0 ARP-Hosts, 0 offene Ports und 65.535 Timeouts. Das ist konsistent mit "kein IP-Host" und bestaetigt nur noch einmal, dass der Vollscan auf 192.0.2.2 nicht weiterhilft. |
| F-34 | restart-check-step0-installer-gone | BLOCKED | Korrekt: Der Installer-Prozess war um 14:20:05 lokal nicht mehr aktiv; die Tester-AI hat keine Phase A/B/C ausgefuehrt und keine neue Instanz gestartet. |
| F-35 | software-profile-unsupported | FAIL | **Kritisch:** F101 meldet 130.008.003, das Paket unterstuetzt nur 130.026.001/130.016.001. Der Test haette nie starten duerfen. |
| F-36 | auto-profile-gate-missing | FAIL | **Produktfehler:** `_auto_validate_vehicle` prueft nur BTLD/CAFD und nicht das Softwareprofil vor dem HUTR-Write. Ein Quellstand-Fix ist vorbereitet und mit Tests abgesichert, aber nicht gebaut oder ausgeliefert. |

**Gesamtbild:** Der Lauf ist wegen 130.008.003 **kein gueltiger
Akzeptanztest**. Die Coding-Mechanik hat auf dem fremden Profil technisch
funktioniert, aber der Gate-Fehler (F-35/F-36) macht den Lauf ungueltig.
F-07 ist fuer den unterstuetzten Pfad nicht interpretierbar. Die Installation
wurde nie gestartet (F-08 bis F-21 ungetestet). Die Kernevidenz ist
weitgehend vorhanden; F-24 bleibt wegen Fotos, DTC, Spannung und
Jahr/Motorisierung offen.

## 4. F-07: Was bekannt ist und was die Ursache sein kann

**Vorbemerkung:** Diese Analyse ist durch Abschnitt 0 ueberlagert. Das
Fahrzeug ist 130.008.003; der unterstuetzte Pfad ist 130.026.001/130.016.001.
Die H1/H2-Fragen (Neustart, Adapter) sind fuer das beobachtete Symptom auf
diesem Fahrzeug weiter denkbar, aber kein gueltiger Test des freigegebenen
Profils. H0 (falsches Profil) ist jetzt belegt.

### 4.1 Beobachtete Fakten

- Ein-Port-Modus; der OBD2/ENET-Port des Laptops wurde nach dem Coding auf
  den Adapter umgesteckt.
- HUTR 01 wurde geschrieben; die Readback-Pruefung bestand im zweiten
  Versuch. Die erste Pruefung lief in einen Timeout. Der Tester berichtet,
  das Display sei nach dem Reboot zurueckgekommen.
- Der Adapter (laut Tester "ASIX AX88772B") steckte im Armlehnen-Datenport;
  der Ethernet-Link am Laptop war laut Tester mit 100 Mbps aktiv.
- Ueber etwa 240 s (das Netzwerkfenster des Installers) waren weder DLT 3490
  noch SSH 22 auf 192.0.2.2 erreichbar. Der Installer brach mit einer
  klaren F-07-Meldung ab.
- Der Tester hat weder "Install CarPlay" noch "Try again" gedrueckt und die
  Zuendung nicht gewechselt. Es gab keinen manuellen Neustart nach dem
  Coding.
- Die ARP-Discovery fand im gesamten 192.0.2.1/24 keinen aktiven Host; das
  Capture enthielt 530 Pakete, alle vom Laptop, ohne eine einzige Antwort. Ein
  erzwungener TCP-Connect-Scan auf 192.0.2.2 zeigte die Ports 22, 3490, 3804
  und 3806 als "filtered" (keine Antwort). Der anschliessende Full-Scan ueber
  alle 65.535 TCP-Ports ergab 0 offene Ports, 0 abgewiesene Verbindungen und
  65.535 Timeouts; der finale Capture enthielt nur 4 ARP-Pakete vom Laptop,
  keine TCP-Pakete und keinen Verkehr von einer anderen MAC-Adresse. Damit
  ist bestaetigt: Es gibt auf 192.0.2.2 keinen erreichbaren IP-Host.
- Belegt ist jetzt: F101-Software 130.8.1/130.8.3 (130.008.003), Log und
  FINDINGS, Backup-Hash und Prozessende. Nicht belegt sind: exakte USB-ID des
  Adapters, Einsteckzeitpunkt des Adapters relativ zum Reset, tatsaechliche
  Tiefe des Resets, Interface-/IP-Konfiguration im Detail, Fotos, DTC und
  Batteriespannung. Eine Zuendungsrunde nach dem Coding wurde nicht
  ausgefuehrt.

### 4.2 Was der 100-Mbps-Link beweist - und was nicht

Der Link ist die Ethernet-PHY-Strecke zwischen Laptop-Netzwerkkarte und dem
Adapter. Er beweist nicht, dass die Headunit den Adapter ueber USB erkennt,
ihn als `usbDLink0` benennt, `192.0.2.2/24` aufbringt oder
`firewall-field-hyb` den Port 3490 oeffnet. Je nach Adapter koennen PHY/Link
auch ohne vollstaendige USB-Erkennung zustande kommen. Der Link darf daher
nicht als "Netzwerk bereit" gewertet werden.

### 4.3 Ursachenhypothesen

| # | Hypothese | Dafuer | Offen / dagegen |
|---|---|---|---|
| H0 | **Nicht unterstuetzter Softwarestand 130.008.003**: Das Hybrid-/DLT-/Netzwerkverhalten dieses Profils ist im Projekt nicht vermessen; der Installer haette hier nicht schreiben duerfen. | F101: BTLD 130.8.1, FLSL 130.8.3, HWEL 000019F8, CAFD 3.15.28, 18 SWFL 130.8.1/130.8.3. README/Plan/`FIRMWARE_PROFILES` nennen nur 130.026.001 und 130.016.001. Der Installer schrieb trotzdem HUTR 01; die Profilpruefung kam nie. | **Belegt.** Die konkrete Ursache des fehlenden ARP-Hosts auf 130.008.003 ist damit nicht geklaert, aber der Test ist fuer den unterstuetzten Pfad ungueltig. |
| H1 | Kein vollstaendiger Hybrid-Boot mit HUTR 01: Die Headunit lief nach dem Coding-Reset nicht mit geladenem Hybrid-Feldprofil und erkannte den Adapter deshalb nicht. | Der Coding-Reset ist als best-effort `11 01` implementiert. Die Projektunterlagen sagen ausdruecklich, dass offen ist, ob die ganze Headunit (Tegra/Linux) oder nur Gateway/MCU neu startet. Der HUTR-Leitfaden verlangt nach dem Coding einen Headunit-Neustart und danach den DLT-3490-Test. Der Ein-Port-Ablauf der automatischen Vorbereitung fordert keinen Neustart an; der manuelle Neustart erscheint erst im Install-Schritt, der wegen F-07 nie erreicht wurde. | Der Readback-Test bestand nach einem Verbindungs-Timeout, und das Display kam zurueck. Das belegt einen Reset, aber nicht dessen Tiefe. Der 100-Mbps-Link koennte bei manchen Adaptern fuer eine USB-Erkennung sprechen; das ist ohne USB-ID nicht entscheidbar. |
| H2 | Der Adapter wird von der Headunit nicht als passende `usbDLink0`-Hardware erkannt (falsche USB-ID, Klon, defekter Adapter oder falscher Port). | Die udev-Regel erwartet exakt D-Link DUB-E100 (`2001:3c05`) oder ASIX AX88772B (`0b95:772b`), benennt das Interface `usbDLink0` und startet `startNET.sh` mit 192.0.2.2/24. Der Tester nennt nur den Produktnamen "ASIX AX88772B", nicht die USB-ID. Ein frueherer eigener Test am F31 (22.12.2026, vor dem HUTR-01-Schreiben) mit einem AX88772B in der Armlehne ergab keinen Link; ein USB-Stick im selben Port funktionierte. | Der Link ist diesmal aktiv; das kann je nach PHY-Verhalten auch ohne volle USB-Erkennung passieren. Der Adapter war laut Tester "ready"; die exakte Einsteckzeit vor oder nach dem Reset ist unklar. Der fruehere Fehlschlag ist kein Beweis gegen den Typ, weil HUTR 01 damals noch nicht aktiv war. |
| H3 | Fahrzeug-Softwarestand 130.016.001 statt 130.026.001; das Hybrid-/DLT-Verhalten ist fuer 130.016.001 nicht belegt. | Der Runbook laesst beide Staende zu. Die Projektprofile nennen den DLT-Injectionspfad ausdruecklich 130.026.001-only; 130.016.001 ist fuer andere Pfade statisch kompatibel, nicht fuer DLT. | H3 ist fuer dieses Fahrzeug gegenstandslos (es ist 130.008.003). Fuer einen spaeteren Lauf auf 130.016.001 bleibt der DLT-Pfad vor jedem Installationsversuch zu klaeren. |
| H4 | Laptop-Netzwerkkonfiguration, falsches Interface, Firewall oder falsche Schnittstellenauswahl. | Ohne `state`-JSON und `ipconfig` nicht auszuschliessen; im Ein-Port-Modus kann bei mehreren Ethernet-Interfaces die falsche Karte ausgewaehlt worden sein. | Die Fehlermeldung spricht vom Adapter auf 192.0.2.2, nicht von einem Konfigurationsfehler. Der Installer probiert TCP 3490/22 direkt; ausgehende Verbindungen blockiert die Windows-Firewall normalerweise nicht. Wahrscheinlichkeit geringer als H1/H2. Ohne State nicht abschliessend. |

**Einordnung:** H0 ist belegt und ueberlagert alles. Auf der Gegenseite
antwortet kein IP-Host, auch nicht auf ARP; der Full-Scan ueber alle 65.535
Ports lieferte nur Timeouts, und der Capture sah nur 4 ARP-Pakete vom Laptop.
Das ist mehr als ein geschlossener DLT-Dienst. Die Erklaerung H1 (Hybrid-Profil
nicht aktiv) oder H2 (Adapter nicht als `usbDLink0` erkannt) bleibt fuer dieses
Fahrzeug moeglich, aber nicht entscheidbar; auf dem nicht vermessenen
130.008.003-Profil kann auch das Hybrid-/DLT-Verhalten selbst abweichen.
H3 ist gegenstandslos, H4 (Laptop-Konfiguration) verliert weiter an Gewicht.
Die Einschaetzung des Testers, das Problem liege unterhalb von TCP, trifft den
Befund, aendert aber nichts daran, dass zuerst der Softwarestand zu klaeren
ist. Der Full-Scan muss nicht wiederholt werden.

## 5. Der entscheidende naechste Test (einmalige Netzwerkdiagnose)

**Nachtrag 22:40 - Netzwerkdiagnose freigegeben:** Der Netzwerk-/Neustarttest
ist auf 130.008.003 als einmalige Read-only-Diagnose erlaubt, um zu klaeren,
ob HUTR 01 plus Adapter ueberhaupt einen Host auf 192.0.2.2 erzeugen. Ablauf
und Grenzen stehen in
[F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md](../docs/F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md).
Kein Installer-Start, kein Install CarPlay, kein "Try again", keine
DLT-Injection und keine Codierung. Die frueheren Fortsetzungsanweisungen
(`CONTINUE-FIELD-TEST-0.10.0-EN.md`, `...-STEP-2-EN.md`, `...-COMBINED-EN.md`)
bleiben fuer dieses Fahrzeug ueberholt. Das entscheidende Ergebnis ist:
Antwortet 192.0.2.2 nach dem Neustart, oder nicht; danach entscheidet der
Projektleiter ueber Coding-Rueckweg und weiteres Vorgehen.

**Wichtig:** Das ist kein neuer Installationslauf. Der Test klaert nur, ob
DLT 3490 nach einem vollstaendigen Headunit-Neustart mit HUTR 01 und
angeschlossenem Adapter aufgeht. Er darf nur vom Projektleiter freigegeben
und vom Tester-AI begleitet werden. Kein Start, kein Install CarPlay, kein
Try again, kein Coding, kein E-SYS, kein DTC-Loeschen.

Voraussetzungen: Fahrzeug geparkt und gesichert; Ladegeraet angeschlossen und
eingeschaltet; Zuendung an, Motor aus; Adapter im Armlehnen-Datenport; sein
Ethernet-Kabel mit dem Laptop-Ethernet-Port verbunden; Laptop-NIC auf
192.0.2.1/24, kein weiteres Interface mit 192.168.0.x; Adapter bleibt
waehrend des gesamten Tests stecken. Kein OBD2/ENET-Kabel am Laptop
erforderlich.

Ablauf:

1. Zuerst den aktuellen Zustand pruefen: DLT 3490 und SSH 22 auf 192.0.2.2
   (nur pruefen, nicht einloggen).
2. Falls beide geschlossen sind: **einen** vollstaendigen Neustart der
   Headunit durchfuehren, d.h. Zuendung aus, kurz warten, Zuendung wieder an
   (Motor aus), Adapter und Laptop-Kabel bleiben gesteckt.
3. Danach bis zu 300 s alle 2-5 s DLT 3490 (und SSH 22) auf 192.0.2.2
   pruefen. Link-Status, IP-Konfiguration und Port-Ergebnisse mitschreiben
   bzw. fotografieren.
4. Keine weiteren Neustarts, keinen zweiten Adapter im selben Lauf, keine
   Installation. Nach dem Ergebnis den Tester-AI informieren und die
   Rohdaten sichern.

Entscheidung:

| Ergebnis | Aussage | Konsequenz |
|---|---|---|
| DLT 3490 oeffnet nach dem vollen Neustart mit demselben Adapter | Der Adapter und HUTR 01 sind im Prinzip in Ordnung; der Hybrid-Boot mit HUTR 01 war die fehlende Bedingung (H1). | Ein-Port-Auto-Pfad muss den Neustart selbst anfordern und danach erneut warten. Kein Install in diesem Lauf. |
| DLT 3490 bleibt zu; Adapter hat nicht `0b95:772b` oder `2001:3c05` | Der Adapter passt nicht zur udev-/Feldprofil-Kette (H2). | Passenden Adapter mit belegter USB-ID besorgen und den Test mit diesem Adapter wiederholen. |
| DLT 3490 bleibt zu; USB-ID passt, Softwarestand 130.026.001 | H1 oder tieferes Hybrid-/Netzwerkproblem; Adapter allein erklaert es nicht. | Keinen weiteren Installationsversuch; zuerst Interface-/Treibernachweis oder Bench-Klaerung. |
| DLT 3490 bleibt zu; Softwarestand 130.016.001 | H3 ist zu klaeren; der DLT-Pfad ist fuer 130.016.001 nicht belegt. | DLT-Profil fuer 130.016.001 klaeren oder auf 130.026.001 wechseln, bevor Installationsschritte geplant werden. |

## 6. Evidenzstand und noch fehlende Belege

**Vorhanden (Stand 22:24):**
- `installer-final.log` (61 Zeilen; relevant sind 27.12. 13:31:33 bis 13:37:28
  lokal; die frueheren Zeilen vom 26.12. sind fruehere Versuche/FLIC und nicht
  Teil dieses Laufs).
- `FINDINGS.md` mit F-01 bis F-34, Evidenzindex und den Pfaden der State-Dateien,
  Screenshots, Backups und Netzwerk-Captures unter
  `%USERPROFILE%\F31-CarPlay-Evidence\2026-12-27\`.
- `RESULTADO-ES.md` mit der Zusammenfassung des Testers.
- Coding-Backup `entrynav_original_20261227-133305.json` (2427 Bytes, SHA-256
  `7c318d8313591c29fb256f35fab4ea38e5fd316ae531b451c93988e1c45b9534`), lokaler
  Pfad und Kopie in der Evidenz.
- Die Netzmessungen (ARP, 65.535-Port-Scan, Wireshark) sind in F-33 und
  `02-coding/network-scan/` dokumentiert.
- F-34 belegt das Ende des Installer-Prozesses um 14:20:05 lokal.

**Noch offen (nicht mehr testentscheidend):**
- Fotos, DTC vor/nach, Batteriespannung, Modell/Baujahr/Motorisierung; diese
  fehlen fuer eine formale Akzeptanz.
- Adapter-VID:PID, USB-Stick-Test und ein Zuendungszyklus nach dem Coding
  wurden nicht ausgefuehrt; sie sind mit dem Softwareprofil-Befund nachrangig.
- Es gibt keinen frischen `/api/state` nach 14:20, weil der Prozess beendet
  war. Die letzte Evidenz ist der Stand von 13:37:28.
- Die State-JSONs, Captures und das Coding-Backup liegen laut FINDINGS im
  privaten Evidence-Ordner; in diesem Review lagen nur die drei uebergebenen
  Dateien vor.

**Datenschutz:** EXE, Coding-Backup, VIN, Schluessel, Passwoerter und
komplette Logs nicht in oeffentliche Dienste oder Gruppenchats hochladen.
Nur ueber den privaten Kanal an den Projektleiter.

## 7. Vorschlaege fuer einen naechsten Build

Im Quellstand vorbereitet und mit Unit-Tests abgesichert (174 Tests gruen):
Softwareprofil-Gate, Install-Sperre, Ein-Port-Neustartmeldung,
Evidenz-Logging. Es gibt keine neue EXE und keine Auslieferung; das
vorhandene 0.10.0-Paket enthaelt diese Aenderungen nicht.

**Sofort (P0): Softwareprofil-Gate.** Vor jedem automatischen HUTR-Write
muessen die F101-Versionen von BTLD/FLSL/SWFL exakt 130.026.001 oder
130.016.001 sein. 130.008.003 muss vor Backup und Schreiben mit klarer
Meldung abbrechen. Im Quellstand umgesetzt in `App._f101_software_profile`,
`_auto_validate_vehicle` und `_act_install`; die Fahrzeugpruefung laeuft vor
dem Coding, die Install-Sperre greift zusaetzlich bei vorhandenem F101-State.
Das Runbook muss den exakten F101-Stand im Go/No-Go hart pruefen.

1. **Ein-Port-Auto-Pfad: Neustart anfordern.** Wenn im
   `_auto_wait_network_one_port`-Warten das OBD2-Kabel weg ist, der Link
   aktiv ist und DLT/SSH nach einer definierten Frist (z.B. 20-30 s) nicht
   antworten, muss die UI ausdruecklich einen einmaligen vollstaendigen
   Headunit-Neustart (Zuendung aus/ein) anfordern und danach das
   Netzwerkfenster neu starten. Das entspricht dem HUTR-Leitfaden und
   vermeidet den Widerspruch, dass der manuelle Neustart erst im
   Installationsschritt verlangt wird, obwohl die automatische Vorbereitung
   vorher DLT 3490 braucht.
2. **Installations-Button hart sperren (F-32).** Sowohl in der UI als auch
   in `_act_install` muss im automatischen Modus gelten: kein "Install
   CarPlay", solange die automatische Vorbereitung nicht nachweislich
   abgeschlossen ist. Nach einem F-07-Fehler darf nur "Try automatic
   preparation again" nach Log-Review oder ein Abbruch angeboten werden.
   Regressionstest fuer den Zustand "Aufgabe mit Fehler, kein Root, kein
   DLT" ergaenzen.
3. **Netzwerk-Evidenz automatisch erfassen.** Beim Warten auf DLT/SSH
   Interfacename, Link-Geschwindigkeit, IPv4-Adressen, ausgewaehlte
   Schnittstelle, Zeitstempel und die exakten TCP-Probe-Ergebnisse in
   `installer.log` und einen `state`-Snapshot schreiben. Beim F-07-Timeout
   diesen Snapshot automatisch im Datenordner ablegen. Das wuerde die
   Trennung H1/H2 beim naechsten Mal ohne Handarbeit erlauben.
4. **Softwareprofil vor DLT-Pfad pruefen.** Bei 130.016.001 den
   DLT-Injectionspfad nicht mit den 130.026.001-Adressen starten, sondern
   vorher stoppen und das Profil klaeren. Der Installer sollte den
   erkannten Softwarestand im UI und Log deutlich anzeigen.
5. **Runbook und Testplan nachziehen.** Adapter muss beim Hybrid-Boot
   stecken; im Ein-Port-Modus gehoert der manuelle Neustart in die
   automatische Vorbereitung, nicht erst in den Installationsschritt.
   Zusaetzlich: Pflicht-Evidenzliste am Ende maschinell pruefen und die
   fehlenden Dateien namentlich ausgeben; Zeitzone und Uhrenabgleich im
   Evidence-Ordner festhalten.
6. **F028-Timeout praezisieren.** NRC 0x78 als `responsePending` behandeln
   und mit laengerem Warten bzw. erneutem Polling abschliessen; kein
   endgueltiges "F028 failed" daraus machen.

7. **Fahrzeug-Rueckweg klaeren.** Das Freundes-Fahrzeug ist auf HUTR 01
   (130.008.003) modifiziert. Das Coding-Backup ist vorhanden; 0.10.0 hat
   keine manuelle UDS-Restore-Oberflaeche. Der Projektleiter muss entscheiden,
   ob und mit welchem geprueften Verfahren das Original-Coding zurueckgeschrieben
   wird. Bis dahin kein weiterer Test und keine ad-hoc-UDS-Schreibzugriffe.
   Fuer einen erneuten Akzeptanzlauf muss ein Fahrzeug mit 130.026.001 oder
   130.016.001 verwendet werden.

## 8. Was jetzt nicht passieren darf

- Kein "Install CarPlay", kein "Try again", kein erzwungener "Next"-Schritt,
  kein neuer "Start" ohne Freigabe und ohne geklaerte Ursache.
- Keinen weiteren Full-Port-Scan auf 192.0.2.2 starten, solange dort kein
  ARP-Host sichtbar ist; der Scan bringt keine neue Information und kostet nur
  Zeit.
- Kein Zuendungswechsel und kein manueller Headunit-Neustart ausser dem
  einmaligen Netzwerkdiagnose-Zyklus aus
  [F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md](../docs/F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md).
- Kein manuelles Coding, kein E-SYS, kein anderer Diagnose-Tool-Einsatz,
  keine Firmware-Aenderung, kein DTC-Loeschen.
- Kein Loeschen oder Ueberschreiben des Coding-Backups, der Logs, der
  State-Dateien oder des Evidence-Ordners.
- Keine Installation auf 130.008.003 ausser dem in
  [F31-CARPLAY-RISKY-INSTALL-EN.md](../docs/F31-CARPLAY-RISKY-INSTALL-EN.md)
  ausdruecklich freigegebenen einmaligen Risikoversuch. 130.016.001 nur,
  nachdem der DLT-Pfad dafuer geklaert ist.
- Kein neuer Installer-Start auf dem Freundes-Fahrzeug ausser fuer den
  freigegebenen Risikoversuch; keine Verwendung der frueheren
  Fortsetzungs-Prompts (`CONTINUE-FIELD-TEST-0.10.0-EN.md`,
  `...-STEP-2-EN.md`, `...-COMBINED-EN.md`) auf diesem Fahrzeug.
- Keine oeffentliche Veroeffentlichung von EXE, Backups, VIN, Schluesseln
  oder Passwoertern.

Das Fahrzeug bleibt bis zur Projektleiter-Freigabe geparkt. Der weiterhin
angebotene "Install CarPlay"-Button nach dem Fehler ist ein UI-Fehler und
kein Beleg dafuer, dass die Vorbereitung erfolgreich war.

**Nachtrag 2 (Projektleiter, 27.12.2026, 22:24):** Die zuvor erteilte
Freigabe zur kontrollierten Fortsetzung (Neustart-/ARP-/DLT-Test, Retry,
Install) ist mit dem Softwareprofil-Befund fuer dieses Fahrzeug **aufgehoben**.
Die Dateien `CONTINUE-FIELD-TEST-0.10.0-EN.md`, `...-STEP-2-EN.md` und
`...-COMBINED-EN.md` duerfen auf dem Freundes-Fahrzeug nicht verwendet werden.
Eine neue Freigabe setzt eine Projektleit-Entscheidung zum Coding-Rueckweg
und ein Fahrzeug mit 130.026.001/130.016.001 voraus. Der Hinweis auf den
weiterhin angebotenen "Install CarPlay"-Button bleibt gueltig.

**Nachtrag 3 (22:40):** Davon unabhaengig ist die einmalige, reine
Netzwerkdiagnose nach
[F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md](../docs/F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md)
freigegeben. Sie endet nach der Messung und dem Hardware-ID-/USB-Stick-Test;
kein Installer, kein Install.

**Nachtrag 4 (Projektleiter, Risiko-Freigabe):** Der Projektleiter hat
zusaetzlich einen einmaligen risikoreichen CarPlay-Installationsversuch auf
dem 130.008.003-Fahrzeug freigegeben. Ablauf:
[F31-CARPLAY-RISKY-INSTALL-EN.md](../docs/F31-CARPLAY-RISKY-INSTALL-EN.md).
Der Versuch umfasst Adapter-ID, einen vollen Zuendungszyklus, bei offenem
DLT 3490/SSH 22 eine neue Installer-Session, Auto-Prep (bereits hybrid) und
Install CarPlay. Die DLT-Injection mit den 130.026.001-Adressen auf
130.008.003 wird bewusst riskiert. Kein zweiter Installationsversuch, keine
Recovery ohne neue Projektleit-Freigabe. Die vorstehenden Verbote gelten
weiter, soweit sie diesem Versuch nicht ausdruecklich widersprechen.

**Nachtrag 5 (Projektleiter, SSH first):** Aktueller Fokus ist **Root-SSH**,
nicht die Installation. Ablauf und Grenzen stehen in
[F31-CARPLAY-SSH-ACCESS-EN.md](../docs/F31-CARPLAY-SSH-ACCESS-EN.md):
Adapter-ID, ein voller Neustart und DLT-/SSH-Pruefung; wenn DLT 3490 offen
ist, eine neue Installer-Session und nur die `access`-Aktion; bei Aufforderung
ein zweiter Neustart fuer den DLT-Boot-Race; bei Erfolg `state.access.root`
und optional ein SSH-Login. Kein Install CarPlay. Der Risiko-Installationsversuch
ist bis nach erfolgreichem SSH zurueckgestellt.

## 9. Quellen im Projekt

- [REAL-HEADUNIT-TEST-0.10.0-EN.md](../docs/REAL-HEADUNIT-TEST-0.10.0-EN.md)
- [HUTR-INSTALLER-TECHNISCH-2026-12-27.md](../docs/HUTR-INSTALLER-TECHNISCH-2026-12-27.md)
- [obd2-enet-und-stock-2026-12-26.md](../docs/obd2-enet-und-stock-2026-12-26.md)
- [GESAMTSTAND-2026-12-25.md](../docs/GESAMTSTAND-2026-12-25.md)
- [00_SERVER-UEBERGABE-2026-12-23.md](../docs/00_SERVER-UEBERGABE-2026-12-23.md)
- [ENTRYNAV-PROFILES-2026-12-26.md](../docs/ENTRYNAV-PROFILES-2026-12-26.md)
- [installer/core.py](../installer/core.py) und
  [installer/web/index.html](../../installer/web/index.html)
- Testerbericht und Rohlog (am 27.12.2026 uebergeben): `FINDINGS.md`
  (SHA-256 `ea2357cc...`), `installer-final.log` (SHA-256 `57df9ef2...`),
  `RESULTADO-ES.md` (SHA-256 `08e788e3...`)
- Fruehere Fortsetzungs-Prompts, fuer dieses Fahrzeug ueberholt:
  [CONTINUE-FIELD-TEST-0.10.0-EN.md](../docs/CONTINUE-FIELD-TEST-0.10.0-EN.md),
  [CONTINUE-FIELD-TEST-0.10.0-STEP-2-EN.md](../docs/CONTINUE-FIELD-TEST-0.10.0-STEP-2-EN.md),
  [CONTINUE-FIELD-TEST-0.10.0-COMBINED-EN.md](../docs/CONTINUE-FIELD-TEST-0.10.0-COMBINED-EN.md)
- Aktueller Netzwerkdiagnose-Prompt:
  [F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md](../docs/F31-CARPLAY-NEXT-TEST-NETWORK-ONLY-EN.md)
- Aktueller Risiko-Installations-Prompt:
  [F31-CARPLAY-RISKY-INSTALL-EN.md](../docs/F31-CARPLAY-RISKY-INSTALL-EN.md)
- Aktueller SSH-Access-Prompt:
  [F31-CARPLAY-SSH-ACCESS-EN.md](../docs/F31-CARPLAY-SSH-ACCESS-EN.md)
