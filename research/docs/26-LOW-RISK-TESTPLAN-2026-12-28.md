# F31 130.026.001 (26) - Low-Risk-Testplan

Stand: 2026-12-28. Gilt **nur** fuer den eigenen F31 mit Software 130.026.001.
Nicht auf dem 130.008.003-Feldauto anwenden.
Die Projektprioritaet bleibt: 08 zuerst. Dieser 26-Plan ist Vorbereitung und
wird erst nach dem 08-Meilenstein ausgefuehrt.

## Warum zwei getrennte Wege

| | 08-Feldauto | 26-Zielauto |
| --- | --- | --- |
| Software | 130.008.003 | 130.026.001 |
| Root-Weg | HFS+-Workqueue auf diesem Kernel | Installer-Weg bzw. spaeter portierter HFS+-Weg |
| Installer 0.10.0 | nicht freigegeben | unterstuetzt, aber noch nicht hardwarebestaetigt |
| CarPlay | nativer/portierter Stack noetig | Installer-Ziel |

Ein 08-Stick, 08-Image oder 08-Adressen werden auf dem 26-Auto **nicht**
verwendet. Der 08-Feldtest beweist nicht, dass der Installer auf 26 scheitert;
er beweist aber auch nicht, dass er dort funktioniert.

## Ziel dieses Plans

Erst Informationen sammeln, dann den Rueckweg sichern, dann kleine
Schreibschritte einzeln testen. CarPlay wird erst getestet, wenn Root/SSH
funktioniert und alle vorherigen Gates bestanden sind. Keine Eile, ein Schritt
pro Sitzung, bei Unklarheit STOP.

## Jetzt zuerst - nur lesen

1. Stage 1: F101, DTCs, Coding und HUTR lesen; NCD-Backup mit Hash sichern.
2. Stage 2: Adapter und bekannte Ports lesen; keine Schreibaktion.
3. Stage 3: NCD-Rueckweg und gated Installer-Build pruefen.
4. Danach stoppen und die Ergebnisse dokumentieren. Stage 4 bis 6 kommen
   spaeter, jede fuer sich, nur mit eigener Freigabe.

Der gated Installer-Build existiert noch nicht. Fehlt er, bleibt es bei
Stage 1 bis 3; der released 0.10.0 wird auf 26 nicht gestartet.

## Harte Regeln

- Kein 08-Stick, kein 08-HFS+-Image, kein 08-Installer und keine 08-Adressen.
- Kein Start/Install des released 0.10.0 auf 26; das Software-Profil-Gate ist
  nur im Quellstand, nicht im EXE.
- Kein E-SYS-, Installer- oder Coding-Schreibvorgang ohne vollstaendiges
  Backup und einen dokumentierten Rueckweg.
- Kein HFS+-Experiment auf 26, bevor der Pfad fuer 130.026.001 gebaut, auf
  dem Bench/QEMU getestet und separat freigegeben ist.
- Kein F028- oder Coding-Flag-Debug-Versuch; F028 ist durch ein Session-Gate
  geschlossen, HUTR ist der Hybrid-/Field-Schalter und kein SSH-Schalter.
- Keine MMI-Box und kein Headunit-Tausch.
- Auto steht: Parkbremse, Ladegeraet, Motor aus. Keine Arbeiten waehrend der
  Fahrt.
- VIN maskieren; Backups, Logs und Fotos nur in den privaten Projektstand.
- Maximal eine geplante Schreibaktion pro Sitzung; bei Fehler, Neustart,
  Warnung oder unerwartetem Zustand sofort stoppen und dokumentieren.

## Werkzeuge und Voraussetzungen

- OBD2/ENET-Kabel, DUB-E100 (2001:3c05) oder AX88772B (0b95:772b), Laptop
  mit Ethernet, Windows-Ethernet fest auf **Private**, Firewall-Logging an.
- E-SYS im reinen Lesemodus fuer F101, CAFD/NCD und HUTR.
- Projekt-Read-only-Werkzeuge (F101/DTC/ENET-Status).
- Ein **neuer** Installer-Build mit Software-Profil-Gate, Backup, Readback,
  Rollback und Restore-Lock; Hash vorher pruefen.
- Gepruefter Rueckweg: E-SYS kann die gelesene urspruengliche NCD wieder
  schreiben; Anleitung vorher lesen.
- Kein 08-Stick im Auto, auch nicht "nur kurz".

## Gate-Uebersicht

| Gate | Test | Risiko | Erwartetes Ergebnis | STOP wenn |
| --- | --- | --- | --- | --- |
| 0 | Vorbereitung | keins | ruhiges Auto, Backup-Medium, Tools | Auto nicht stationaer, Ladegeraet fehlt |
| 1 | Read-only Identitaet | keins | F101 = 130.026.001, HUTR gelesen, NCD-Backup | Profil unklar, Backup fehlt |
| 2 | Read-only Netzwerk | keins | Adapter, Link, bekannte Ports dokumentiert | ungewoehnliche offene Ports, unklares Verhalten |
| 3 | Rueckweg pruefen | keins | NCD lesbar, E-SYS-Rueckweg klar, neuer EXE-Hash passt | Rueckweg unklar, EXE nicht gated |
| 4 | Erste Schreibaktion: HUTR 01 | gering bis mittel | HUTR 01 readback, Auto normal, DLT-Ports wie erwartet | kein Readback, Fehler, Neustart, DTC |
| 5 | Root/SSH ueber Installer-Pfad | mittel | eine Root-Shell/SSH, keine CarPlay-Installation | DLT-Fehler, Verbindungsverlust, unklarer Zustand |
| 6 | CarPlay-Installation | mittel | Display, Audio, Mic, iPhone, Rollback | Service-Test oder Installation schlaegt fehl |
| 7 | Abnahme/Rollback | keins bis gering | reproduzierbarer Zustand, Evidenz gesichert | ungeklaerter Zustand |

## Stage 0 - Vorbereitung

- Auto abstellen, Parkbremse, Ladegeraet anschliessen, Motor aus.
- Adapter und Kabel identifizieren; nichts an der HU einstecken.
- Laptop: Windows-Ethernet auf Private; Firewall-Logging aktivieren;
  `Get-NetConnectionProfile` pruefen.
- Neuen gated Installer und E-SYS vorbereiten; Hash notieren.
- Ein leeres Protokoll fuer diese Sitzung anlegen (Zeit, Ort, Zustand,
  Aktionen, Ergebnisse, Fotos). VIN nur maskiert eintragen.
- **Gate 0:** alles vorhanden und Auto ruhig; sonst Sitzung beenden.

## Stage 1 - Read-only Identitaet und Coding

Nur lesen, keine Schreiboperation, kein Start-Button.

1. F101 ueber OBD2/ENET lesen; alle Datensaetze mit Klasse, ID, Version
   speichern. Bestaetigen: BTLD 00001ABA, Softwareprofil 130.026.001 (oder
   130.016.001, falls das Auto das ist), HWEL, CAFD.
2. DTCs lesen und fotografieren; Batteriespannung notieren; Displayzustand und
   Menue fotografieren.
3. E-SYS: Coding lesen (Read Coding Data), originale NCD/CAFD sichern.
   Dateigroesse und SHA-256 notieren. NCD im CAF-Viewer oeffnen.
4. HUTR pruefen: Coding-Gruppe 4, Byte 0x0B. Wert 00 oder 01 und den
   aktuellen Zustand dokumentieren. Nichts aendern.
5. Falls vorhanden: Debug-/Switch-Zustand und bekannte Dienste nur lesen.

**Info:** exaktes Softwareprofil, CAFD, HUTR, DTCs, Backup-Hash.
**Gate 1:** Profil bestaetigt und NCD-Backup mit Hash vorhanden; sonst STOP.

## Stage 2 - Read-only Netzwerk und Adapter

1. Adapter-ID pruefen (DUB-E100 2001:3c05 oder AX88772B 0b95:772b).
2. Adapter in die Armlehne, Ethernet zum Laptop, Laptop 192.0.2.1/24.
3. Nur Ping/ARP auf 192.0.2.2 und die bekannten Ports 22, 3490, 3804,
   3806 pruefen. Kein Full-Port-Scan, kein Reset, kein DLT-Trigger.
4. Windows-Profil und Firewall-Log pruefen; Zeitstempel und Ergebnis notieren.
5. Keine Schreib- oder Debug-Aktion.

**Info:** aktueller Netzwerkzustand, erreichbare Dienste, Adapterverhalten.
**Gate 2:** Zustand dokumentiert. Kein Host/kein Port ist kein Fehler; dann
nicht zum Installer springen.

## Stage 3 - Rueckweg und Installer-Build pruefen

1. NCD-Backup erneut pruefen: lesbar, HUTR-Byte bekannt, Hash stimmt.
2. E-SYS-Rueckweg schriftlich festhalten (Original-NCD, Code NCD, Bootloader
   00001ABA, CAFD 00000DED). Keinen Schreibtest am Auto.
3. Neuen Installer-Build nur am Laptop: Version und `--self-test` pruefen;
   Hash mit dem freigegebenen Build vergleichen. Kein Start am Auto.
4. Sicherstellen, dass der Build das Software-Profil-Gate, Backup, Readback,
   Rollback und Restore-Lock hat. Der released 0.10.0 erfuellt das nicht.

**Info:** verifizierter Rueckweg und getesteter gated Build.
**Gate 3:** Backup, Rueckweg und EXE-Hash bestaetigt; sonst STOP.

## Stage 4 - Erste kleine Schreibaktion: HUTR 01

Nur wenn Gate 0-3 bestanden sind und HUTR noch 00 ist. Falls HUTR bereits 01
ist, Stage 4 ueberspringen und mit Stage 5 fortfahren, aber den Zustand vorher
noch einmal lesen.

1. Original-Backup und Hash vor der Aktion zeigen und im Protokoll ablegen.
2. HUTR 01 mit dem dokumentierten E-SYS-Ablauf setzen. Der gated Installer
   darf nur verwendet werden, wenn sein Build einen eigenen Stopp nach
   Coding/Readback anbietet; sonst E-SYS. Nicht Install CarPlay. Es wird nur
   diese eine Aenderung gemacht.
3. Readback: HUTR muss 01 sein. Auto nicht bewegen, keine DLT-Injection in
   dieser Sitzung.
4. Zustand pruefen: Display, DTCs, Startverhalten, Batteriespannung. Fotos.
5. Bei Fehler, unklarem Readback, Neustart, DTC oder seltsamem Verhalten:
   Original-NCD zurueck, Sitzung beenden, nichts wiederholen.

**Info:** funktioniert der kontrollierte Coding-Weg, oeffnet HUTR 01 die
erwarteten Hybrid-Ports, bleibt das Auto normal.
**Gate 4:** Readback 01 und Auto normal; sonst STOP und Rueckweg.

## Stage 5 - Root/SSH, ein Versuch

Nur nach Gate 4 (oder bereits vorhandenem HUTR 01) und nur mit dem gated
Installer. Kein CarPlay-Install in dieser Sitzung.

1. Backup und EXE-Hash sind vorhanden; Ladegeraet und Auto stationaer.
2. Einen kontrollierten Zugangsversuch ueber den unterstuetzten Installer-Pfad
   starten (DLT-Boot-Race, kein 08-Stick, kein HFS+-Image). Genau ein Versuch.
3. Erfolg ist nur: `id -u` liefert 0, Root-SSH/Key funktioniert und der
   Zustand ist stabil. Kein Port allein, kein Neustart, kein "fast geschafft".
4. Bei DLT-Fehler, Verbindungsverlust, unklarem Display oder fehlendem
   Root-Zugang: STOP, Logs sichern, Rueckweg pruefen, keine Wiederholung.
5. Root-Zugang dokumentieren, aber noch kein CarPlay installieren.

**Info:** funktioniert der Installer-Root-Weg auf 130.026.001?
**Gate 5:** stabile Root-Shell/SSH; sonst STOP.

## Stage 6 - CarPlay erst jetzt testen

Nur wenn Gate 5 bestanden ist, die Root-Shell/SSH stabil ist, ein aktuelles
Backup existiert und der gated Installer die Installationspruefungen anbietet.

1. Installationsbackup anlegen lassen; Hash notieren.
2. CarPlay-Installation einmal starten. Keine parallelen Aktionen.
3. Service-Test abwarten; Display, Audio, Mikrofon, Kamera/PDC, iDrive,
   Lenkradtasten und iPhone-Verbindung pruefen.
4. Bei Fehler: automatischen Rollback zulassen; wenn der Rollback nicht
   bestaetigt ist, Restore-Lock beachten und nichts wiederholen.
5. Nur bei bestandenem Service-Test und sichtbarem CarPlay-Funktionstest
   als Erfolg dokumentieren.

**Info:** funktioniert CarPlay auf diesem 130.026.001-Auto wirklich?
**Gate 6:** Service-Test und Funktionstest bestanden; sonst Rollback/STOP.

## Stage 7 - Abnahme und Aufraeumen

- Screenshots/Fotos/Logs sichern; Ergebnis im privaten Repo nachtragen.
- Zustand des Autos dokumentieren (Coding, HUTR, DTCs, Backup).
- Keine Experimente am Fahrzeug lassen; Adapter und Kabel entfernen.
- Falls CarPlay nicht funktioniert: Ursache eingrenzen, aber nicht durch
  wiederholte Blindversuche. Der 08-HFS+-Weg wird dafuer nicht auf 26 kopiert.

## Was in diesem Plan nicht vorkommt

- Kein 08-HFS+-Stick, kein 08-Image, keine 08-Adressen.
- Kein F028-SecurityAccess-Versuch.
- Kein Debug-Versuch ueber HUTR.
- Kein MMI-Box- oder Headunit-Tausch.
- Keine CarPlay-Installation vor Gate 5.

## Protokollvorlage

```text
Datum/Uhrzeit:
Auto/Profil: F31 130.026.001, VIN maskiert:
Stage und Gate:
Vorher-Zustand (HUTR, CAFD, DTCs, Batteriespannung):
Backup-Datei und SHA-256:
Installer-/E-SYS-Version und SHA-256:
Aktion (genau ein Schritt):
Ergebnis:
Abweichung/STOP-Grund:
Beweise (Fotos, Logs, Pfade):
Naechster Schritt:
```

## Quellen und naechste Dokumente

- [GESAMTSTAND-2026-12-25.md](GESAMTSTAND-2026-12-25.md)
- [NEW-FINDINGS-2026-12-27.md](NEW-FINDINGS-2026-12-27.md)
- [SSH-FREIGABE-ABGLEICH-2026-12-27.md](SSH-FREIGABE-ABGLEICH-2026-12-27.md)
- [ESYS-HUTR-GUIDE-EN.md](ESYS-HUTR-GUIDE-EN.md)
- [FINDINGS-DB-2026-12-28.md](../knowledge/FINDINGS-DB-2026-12-28.md)

## Nachtrag 28.12.2026: Ohne USB-Ethernet-Adapter

Der Adapter bleibt fuer den Installer-Pfad noetig. Als guenstiger, noch nicht
verifizierter Zwischenweg:

1. TRACE/HUTR per E-SYS lesen (`0x30040B`). `01` = hybrid, `00` = field,
   `02` = int_tracing (field laut Referenz-Binary).
2. Bei `01`: hybride Firewall erlaubt TCP 3490 auf `eth0` und `usbDLink0`
   (`fw-field-hyb-mode-v4`). Xander berichtet, die NVIDIA-OUI-Schnittstelle
   der HU sei im ENET-Segment per DHCP erreichbar (Windows ICS). Also im
   OBD2/ENET-Segment die HU-`eth0`-Adresse ermitteln (DHCP/ARP; OUI
   `00:04:4b` NVIDIA bzw. Marelli) und nur TCP 3490/3804/3806/22 pruefen.
3. Wenn 3490 auf der HU-`eth0` offen ist: DLT-Boot-Race auf diese Adresse
   umsetzen und testen (bisher nur gegen `192.0.2.2`/`usbDLink0` gebaut).
   Das kann Root/SSH ohne USB-Adapter liefern.
4. Wenn `00`: erst nach Backup/Readback-Rueckweg auf `01` schreiben, dann
   Schritt 2. Wenn `02`: stoppen.
5. Wenn die HU-`eth0` nicht erreichbar ist: Adapter beschaffen oder den
   HFS+-Workqueue-Pfad fuer 130.026.001 auf Bench/QEMU portieren. Kein
   08-Stick, kein 08-Image, keine 08-Adressen auf 26. F028/Programming
   bleiben ohne L5 bzw. ohne passende Bedingungen zu; normales Coding ist
   kein Root/SSH.

### Ergebnis 28.12.2026 (live, 26 car)

- HUTR/TRACE war `0x00`. Kontrolliertes Coding auf `0x01` mit Backup, Readback und
  NCD-Signaturpruefung war erfolgreich (Backup im privaten Repo-Evidence-Ordner
  und im Workspace; enthaelt VIN, nicht oeffentlich).
- Nach dem Coding-Reset blieb 3490 zu; erst ein voller Reboot ueber den
  Power-Knopf aktivierte die hybride Firewall. Danach: `eth0` per DHCP
  `203.0.113.10`, **TCP 3490 offen**, 3804/3806 RST, 22 zu.
- DLT-Boot-Race: OBD2/ENET-Reset akzeptiert, LayerManager-Start erkannt,
  Warmup bestaetigt, dann **libc-Leak fehlgeschlagen** (vor jedem Overflow).
  Kein Root/SSH, kein Shadow-Schreibzugriff. HU erholte sich, Display normal,
  3490 wieder offen.
- Zweiter kontrollierter Versuch 18:15-18:16 mit 8 s Leak-Timeout und 0,8 s
  Warmup-Settle: LayerManager-Start 18:16:07, Warmup-Bestaetigung 18:16:12
  (~5 s), Leak um 18:16:52 erneut fehlgeschlagen; kein Overflow, kein Root/SSH.
  HU-`eth0` fiel danach kurz aus; OBD-Reset 18:23:31 stellte den Zugang wieder
  her.
- Passiver DLT-Boot-Mitschnitt 18:24 (135.560 Frames/45 s): Die HMI verbindet
  **44 ms** nach dem LayerManager-Marker und committet die erste Surface
  **54 ms** danach; die Warmup-Bestaetigung brauchte in den beiden Versuchen
  **3-5 s**. Die Post-Marker-Sequenz Warmup -> Leak kann dieses Rennen auf der
  Hardware daher nicht gewinnen; Timeouts allein helfen nicht.
- Hybrid-Oberflaeche: nur TCP 3490 offen; 3804/3806 und alle 13 DSI-High-Ports
  RST, UDP 3804 stumm, SSH 22 zu. `dlt-system` registriert zwar 0x1001, der
  Callback ist aber nur ein Log-Stub ohne Shell-Ausfuehrung; `screenapp`
  0x2001 ist ein Screenshot-Callback als `logging`. Kein weiterer Root-Weg.
- Warmup-only-Test 18:35: OBD-Reset akzeptiert, DLT-Verbindung kam zu spaet
  (Trigger und Marker nur 0,2 ms auseinander). Eine einzelne 42-Byte-Injektion
  wurde 0,2 ms vor dem Marker gesendet, **kein Leak/Overflow**. HMI-Commit
  +9,4 ms nach Marker (late-connect-Lauf), Warmup-ACK **+1,356 s**; 3490 blieb
  offen, 3804/3806 RST, 22 zu. Kein echter Pre-Marker-Test, aber >1,3 s
  Latenz fuer einen einzelnen Warmup.
- Naechster Schritt: Post-Marker-Boot-Race und Marker-Zeit-Warmup **nicht
  wiederholen**. Fuer DLT-Root muesste zuerst ein Weg gefunden werden, vor
  LayerManager-Start zu verbinden/injizieren oder die HMI zu verzoegern;
  ansonsten HFS+-Workqueue fuer 130.026.001 portieren oder RCM-Hardwareweg.
  Ein USB-Adapter allein loest das Leak-Timing nicht; 08-HFS+-Image weiterhin
  nicht auf 26 verwenden.
