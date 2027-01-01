# OBD2/ENET, ECUReset und Stock-Boot-Race - 26.12.2026

Stand: Installer 0.6.3. Statische Analyse und Unit-Tests; kein Test am
Fahrzeug. Die Hardware-Fragen sind am Ende offen benannt.

## Ergebnis

- Der Installer kann zusaetzlich zum HU-Ethernet ein OBD2-auf-Ethernet-Kabel
  am Laptop nutzen: F101 (Softwarestand), F028-Status (Feld/Debug) und
  UDS-ECUReset `11 01` an die Headunit.
- `11 01` ist im HU-Gateway 245C ohne Session- oder Security-Pruefung
  erreichbar (Record `0x148C28`, Handler `0x14C7F8`). Erwartet wird `51 01`;
  danach setzt die Headunit neu auf. Der SGBD-Job heisst
  `STEUERGERAETE_RESET`. Hardwaretest offen.
- Der Installer startet die Headunit damit im Hybrid-Boot-Race automatisch
  neu, statt auf einen manuellen Neustart zu warten. Ist zunaechst weder SSH
  noch DLT offen, versucht er denselben Weg als Stock-Boot-Race und wartet
  direkt auf DLT 3490 und den frischen LayerManager-Start.
- Der Stock-Versuch ist kein neuer Root-Pfad. Er greift nur, wenn die
  Headunit im Hybrid-Feldmodus bootet (HUTR=1) und der USB-Ethernet-Adapter
  beim Boot erkannt wird. F028-Start, Coding und SecurityAccess bleiben
  gesperrt; ein nicht unterstuetzter Adapter bleibt nicht unterstuetzt.

## 1. OBD2/ENET im Installer

`installer/obd.py`:

- Discovery per UDP 6811 an `203.0.113.1` mit `000000000011`; Antwort
  enthaelt Gateway und Fahrzeugkennung.
- HSFZ auf TCP 6801, Tester `0xF4`, Headunit `0x63`; F101 `22 F1 01`,
  F028-Status `31 03 F0 28`.
- Kandidaten sind aktive Ethernet-Interfaces mit Link-Local-Adresse
  (`169.254.x.x`); die fuer die HU gewaehlte Schnittstelle wird nicht
  ausgeschlossen. Das HU-Netz bleibt `192.0.2.1/24`.
- Im Hybrid-Weg sendet `reset_headunit()` `11 01`. Es wird getrennt gemeldet,
  ob das Senden geklappt hat (`sent`) und ob `51 01` zurueckkam (`ok`).
  Wird die Verbindung ohne Antwort abgebaut, kann der Reset trotzdem
  laufen; der Installer wartet dann auf den DLT-Port.

Die Oberflaeche hat dafuer die Karte "Fahrzeug (OBD2/ENET)" und den Knopf
"Fahrzeug lesen (OBD2)". Ein F028-Start oder Coding wird nicht angeboten.

## 2. UDS 0x11 im Gateway 245C

Belegt in `research/obd-reset-2026-12-25/FINDINGS.md` (130.026.001):

- SID-Tabelle `0x148C18`, Record 1 `0x148C28`: SID `0x11`, Handler `0x14C7F8`.
- Der Handler prueft weder Session `0x60` noch SecurityLevel `0x15`, nimmt
  genau ein Payload-Byte an und kennt die Reset-Typen `01` (HardReset), `04`
  und `0A`.
- Request: `00 00 00 04 00 01 F4 63 11 01` (HSFZ an TCP 6801, Ziel 0x63);
  erwartete Antwort `51 01`, danach Verbindungsabbruch/Neustart.
- Der HardReset-Pfad `0x5A944 -> 0x59220 -> 0xA06A0` ist bis zum Timer-/Queue-
  Pfad verfolgt, nicht bis zu einem Reset-Register. Offen ist, ob die gesamte
  Headunit (Tegra/Linux) oder nur der Gateway-/MCU-Teil neu startet.
- Der EntryNav-SGBD-Job `STEUERGERAETE_RESET` entspricht diesem UDS-Request.
- Reserve, nicht eingebaut: RID `0209` in `vmostcdcfb` (`31 01 02 09 00 00`)
  startet `StopHeartBeat.service` und damit einen System-Reboot. Die
  Weiterleitung dieses RID durch das Gateway ist nicht belegt.

## 3. Boot-Race mit automatischem Reset

Im Hybrid-Feldmodus (DLT 3490 offen, SSH zu) bleibt die Reihenfolge:

1. DLT-Verbindung pruefen; Guards und Kommandos vorbereiten.
2. OBD2/ENET versuchen. Positive `51 01` -> automatischer Neustart. Sonst
   Hinweis auf manuellen Neustart.
3. Warten, bis Port 3490 schliesst. Schliesst er nach 15 s nicht, Hinweis
   auf manuellen Neustart; weiter warten (insgesamt 300 s).
4. Sobald 3490 wieder offen ist, sofort verbinden und bis zu 25 s auf die
   Startlogzeile "Initialization complete success" warten.
5. Nur bei diesem Marker: Warmup senden und bis zu 8 s auf den Ack warten.
   Erst danach folgen der 0x1001-Leak, Root-Kommando, temporaerer Root-Hash,
   Debug-Start, SSH-Schluessel, Hash-Wiederherstellung und HMI-Neustart.
6. Ohne Startmarker oder Warmup-Ack wird kein Overflow gesendet.

Der Reset wird nur versucht, wenn das OBD2-Kabel eine passende
Link-Local-Schnittstelle hat. Fehlt es, bleibt der bisherige manuelle Weg.
Der Installer behauptet nach `51 01` nicht, dass Linux sicher neu startet;
die 15-s-Meldung und der Porttest sind die Laufzeitpruefung.

## 4. Stock-Boot-Race ohne anfangs offene Ports

Wenn weder SSH 22 noch DLT 3490 offen sind, ruft `_act_install` nicht mehr
sofort einen Fehler, sondern `AccessManager.acquire_stock_attempt()`:

1. OBD2-Gateway suchen und `11 01` senden. Ohne positive Bestaetigung bricht
   der Versuch mit einer OBD2-Fehlermeldung ab.
2. Direkt auf DLT 3490 und den LayerManager-Start warten. Auf den
   Port-Schluss wird nicht gewartet, weil der Port vorher zu war.
3. Startlog, Warmup, Leak, Root-Kommando und SSH folgen wie in Abschnitt 3.

Der Weg ist absichtlich auf den Hybrid-Feldmodus beschraenkt. Er kann
insbesondere nicht:

- einen nicht unterstuetzten USB-Adapter erkennen (DUB-E100 `2001:3c05`
  oder AX88772B `0b95:772b` sind die bekannten IDs),
- HUTR=0 in Debug oder Hybrid umschalten (dafuer waeren Session 0x60 +
  SecurityLevel 0x15 noetig),
- den F028-Schluessel ersetzen.

Falls DLT nach dem Reset nicht kommt, laeuft der DLT-Verbindungsversuch in
das Zeitlimit (180 s) und die Installation endet mit einer klaren
Fehlermeldung. Das Fahrzeug bleibt in diesem Fall unveraendert; es wurde
nur die Headunit neu gestartet.

## 5. HUTR, Hybrid und Debug-Persistenz

Aus der statischen Auswertung des Referenz-Images 130.026.001:

- Der Hybrid-Schalter ist HUTR/HURT in `/coding/System_Adjustment`, Offset
  0x0B: `0x01` = Hybrid. Im CAFD 00000DED heisst die Funktion `TRACE`
  (Gruppe 3004 `SYSTEM_EINSTELLUNGEN`) mit `00=nicht_aktiv`,
  `01=ext_tracing`, `02=int_tracing`; siehe
  `knowledge/CAFD-TRACE-HUTR-2026-12-28.md`. Der Wert ist in der Referenz, in
  `/coding/default`, in `/coding/MMFactory` und in den Staenden 130_016.001
  sowie 010_006.019 `0x01`. `debug_mode_manager` liest ihn ueber
  `CCodeDataMgrReaderInterface::GetValue` (nur Wert 1 -> Hybrid; 00 und 02 ->
  Feld). Debug/SSH kommt aus der Switch-Datei oder `start`, nicht aus diesem
  CAFD-Byte.
- Bei HUTR=1 laedt der Feldmodus `asix.ko`/`edimax_asix.ko` und aktiviert
  `firewall-field-hyb.service` mit TCP 3490, 3804, 3806 auf `eth0`/
  `usbDLink0`. SSH bleibt aus.
- `2E 40 21 01/00` (MMFactory-Coding) ist der einzige UDS-Setzweg fuer
  `/coding`; er verlangt Session 0x60 und SecurityLevel 0x15. `0x2AA80`
  fuehrt lokal `/bin/SetMMFactoryCoding` aus; ein gate-freier Weg ist nicht
  belegt. Die uebrigen DIDs 0x3000-0x37FE schreiben nur RAM.
- `debug_mode_manager start` schreibt den Debug-Key
  (`617*(rand()%105)+541`; 541 allein ist Feld) nach
  `/var/opt/firewall/switch` (0600) und `sync`t. `/var` ist die persistente
  ext4-Partition; F021 loescht den Pfad nicht. Der Boot-Service
  `fw-debug-mode.service` startet `automatic` und liest denselben Key; Debug
  bleibt daher ueber einen Neustart erhalten. Ein Wasserstand/Reset von
  `/var` oder ein geloeschter Switch wuerde auf Feld zurueckfallen.
- Der Referenzstand ist damit voraussichtlich ein Hybrid-Geraet; die konkrete
  Fahrzeug-HU ist nicht gelesen. Laufzeittest: Port 3490 auf 192.0.2.2
  nach dem Boot. Ist er zu, ist der Stock-Boot-Race ueber OBD2/ENET allein
  chancenlos.

## 6. Was am Fahrzeug zu testen ist

1. OBD2-Kabel: Interface mit `169.254.x.x`, Gateway-Discovery, F101/F028.
2. `11 01` senden und messen: Antwort `51 01`, Verbindungsabbruch,
   Linux-/DLT-Neustart, Dauer bis DLT 3490 wieder offen, Zustand des
   ENET-Gateways nach dem Reset.
3. Hybrid-HU mit erkanntem DUB-E100/AX88772B kalt booten: kommt DLT 3490
   frueh genug fuer den Boot-Race? Wird der Adapter mit HUTR=1 im Boot
   geladen? Kommt LayerManager, bevor der Installer verbunden ist?
4. Falls `11 01` nur den Gateway-/MCU-Teil resettet: RID 0209 als Reserve
   pruefen.
5. Ein-Port-Modus auf der echten HU mit einem Laptop-Port testen:
   `203.0.113.253/16` muss neben `192.0.2.1/24` erscheinen, der
   Kabelwechsel auf den mittleren USB-Adapter muss vor der Installation
   erfolgen; danach muss der manuelle Headunit-Neustart den Boot-Race
   ausloesen. Der OBD2-Reset muss im Ein-Port-Modus ausbleiben.

## 7. Dateien

- `installer/obd.py` - Discovery, HSFZ, F101/F028, `reset_headunit()`.
- `installer/core.py` - `_try_obd_reset`, `acquire_stock_attempt`,
  `_dlt_bootstrap(reset=False)`.
- `installer/web/index.html` - OBD2-Karte, Stock-Bestaetigung, Hybrid-
  Hinweise.
- `installer/tests/test_installer.py` - OBD2-Parser, `11 01`, Stock-Weg,
  Boot-Race ohne Port-Schluss-Warten.

## 8. Ein-Port-Modus (zweistufig, 0.6.3)

Fuer Laptops mit nur einem Ethernet-Port. Die Oberflaeche ist englisch; eine
Kurzanleitung steht in [QUICKSTART-EN.md](QUICKSTART-EN.md). In "Adapters &
Network" oder direkt auf der Installationsseite laesst sich der Ein-Port-Modus
einschalten. Er legt auf der gewaehlten Schnittstelle gleichzeitig die
HU-Adresse `192.0.2.1/24` und die OBD2-Adresse `203.0.113.253/16` an.

**Ablauf mit Zeit fuer den Kabelwechsel:**

1. **Schritt 1 - OBD2/ENET am Laptop.** Das OBD2/ENET-Kabel steckt im einzigen
   Laptop-LAN-Port. Optional "Read vehicle (OBD2)" druecken; das liest
   F101/F028 und sendet weder `11 01` noch einen anderen Reset.
2. **Schritt 2 - Kabel umstecken, dann installieren.** Das Ethernet-Kabel vom
   OBD2-Kabel auf den mittleren USB-Adapter (DUB-E100/AX88772B) umstecken.
   Danach "Install CarPlay" druecken. Der Installer prueft die
   HU-Schnittstelle und ob noch ein OBD2-Gateway antwortet; wenn ja, bricht er
   mit "Ethernet cable is still in the OBD2 adapter" ab. Im Ein-Port-Modus sendet er
   keinen OBD2-Reset.
3. **Warten und manuell neu starten.** Der Installer beginnt mit dem
   DLT-Polling. Ist DLT 3490 noch offen, wartet er zuerst auf das Schliessen;
   sonst wartet er sofort auf das Oeffnen. Der Assistent zeigt dann "Restart
   the radio now (ignition off/on)". Die Headunit bootet dabei mit dem
   angeschlossenen USB-Adapter; das ist dieselbe Boot-Bedingung wie beim
   automatischen OBD2-Reboot im Zwei-Schnittstellen-Betrieb, sodass der Adapter
   erkannt wird. Dafuer bleibt Zeit (DLT-Wartefenster 180 s; bei offenem
   Alt-Port 15 s bis zum Hinweis und weitere 285 s). Erst nach dem manuellen
   Neustart folgen Startlog, Warmup, Leak, Root-Hash, Debug-SSH und Schluessel.
4. Ist SSH 22 bereits offen, braucht der Installer keinen Neustart; er nutzt
   den normalen SSH-Weg.

Der fruehere Ein-Port-Ablauf mit OBD2-Reset und sofortigem Kabelwechsel ist
bewusst ersetzt: Der Wechsel lag dort im Boot-Fenster der Headunit und war
kaum zuverlaessig zu schaffen. Der automatische `11 01`-Reset bleibt dem
Zwei-Schnittstellen-Betrieb vorbehalten. Der manuelle Neustart uebernimmt im
Ein-Port-Modus genau die Aufgabe, die dort der OBD2-Reset hat: Die Headunit
startet mit angeschlossenem USB-Adapter, damit dieser im Boot erkannt wird.
Im Ein-Port-Modus ist der OBD2-Schritt eine optionale Pruefung; die
eigentliche Installation arbeitet mit dem manuellen Neustart.

Technisch:

- Windows: `windows_add_ip_script` setzt beide Adressen in einem
  PowerShell-Lauf (zwei UAC-Aktionen waeren sonst noetig); Marker
  `F31_ALIAS_ADDED`.
- Linux: `ip addr replace 192.0.2.1/24` plus `ip addr replace
  203.0.113.253/16`; `ip addr del` beim Trennen.
- macOS: `ifconfig ... inet ... alias`; Ruecknahme per `-alias` mit
  `delete`-Fallback.
- Die Einstellung wird in `network/settings.json` gespeichert. Wird sie erst
  nach dem Verbinden aktiviert, ergaenzt `ensure_link_local()` die Adresse
  bei der naechsten Aktion.
- `AccessManager.acquire_stock_attempt(one_port=True)` prueft zunaechst per
  Discovery, ob das Kabel noch am OBD2-Adapter steckt, und ruft dann
  `_dlt_bootstrap(reset=True, one_port=True)` auf. Dieser Pfad sendet keinen
  OBD2-Reset, sondern wartet auf DLT 3490 und fordert den manuellen Neustart
  an. Bei bereits offenem DLT wartet er auf das Schliessen des Ports.
- `AccessManager.acquire(..., one_port=True)` reicht den Modus auch im
  Hybrid-Fall (DLT offen, SSH zu) an den manuellen Neustart weiter.
- Die Installationsseite zeigt den aktuellen Wartebaustein live an; dafuer
  synchronisiert `App.snapshot()` den Access-Zustand mit.

**Grenzen:** Ein-Port-Modus ist kein neuer Root-Pfad. Der Boot-Race braucht
weiterhin HUTR=1 und einen erkannten DUB-E100/AX88772B. Die 25-s-
Startlogwartezeit bleibt; wird der Startlog nach dem manuellen Neustart
verpasst, sendet der Installer keinen Overflow. Der Modus ist unter Windows,
Linux und macOS nur per Unit-Tests geprueft, nicht am Fahrzeug.
