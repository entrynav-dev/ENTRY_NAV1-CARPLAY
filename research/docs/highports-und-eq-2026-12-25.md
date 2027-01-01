# High-Ports, DSI und EQ_tool - Analyse 25.12.2026

Statisch am Referenz-Image 130.026.001 und an den AFS-Binaries; keine
Live-Messung, kein Frame an ein Fahrzeug. Ergebnis: **kein belegter
Root-/Codeexec-/Dateischreib-Weg** ueber die High-Ports, 3804 oder 3806.

## 1. High-Ports (13 TCP-Ports)

Die Firewall-Profile `fw-field-mode-v4` und `fw-field-hyb-mode-v4` geben
diese Ports ohne Interface-Bindung frei; sie gelten daher auch auf
`usbDLink0`, sobald das USB-Netz existiert:

- 4x `conn-static-input`: 59524, 36682, 47925, 43100
- 8x `navigation-input`: 41984, 39370, 56366, 38707, 40440, 46329, 52668, 38559
- 1x `speech-input`: 48925

Sie sind **keine festen Dienstports**. Der Code in
`libSysMoCCAFrameworkSharedSo.so.6`
(`CHBDSITCPIPReceiverThread::bindServerSockets`, um `0x746ac`) bindet die
Sockets mit Port 0 (`bind(addr, 0)`, `listen(32)`) und fragt den
zugewiesenen Port mit `getPort()` ab. Die Ports sind damit dynamische
MoCCA-DSI-over-TCP-Ports. Die Firewall-Zahlen sind der Stand eines
Referenzboots (identisch in 010_006_019 und 130_026_001); ob sie nach jedem
Boot gleich bleiben, ist nicht belegt.

- Keine Authentisierungs-, Passwort- oder Permission-Pruefung in den
  DSI-Bibliotheken gefunden; `DSI_SB_ROOT=/run`, `SB_PATH=/servicebroker`.
  `DSI_IP_TRUSTED_ADDRESSES` ist in den Units nicht gesetzt.
- Als Prozesse kommen ConnStarter, Connectivity, dmsserver (ADDR/PIM),
  NavEntryController/HBNavigation sowie Speech/DynVocabServer/NATPAdapter
  in Frage. Die exakte Port-/PID-Zuordnung ist statisch nicht ableitbar.
- `HBSpeech.service` laeuft als `root`, `HBConnMoCCA.service` ohne eigenen
  `User=` (Default root). Welche DSI-Methoden erreichbar sind und ob ein
  Client ohne ServiceBroker-Registrierung akzeptiert wird, ist offen.
- Das ist der naechste Live-Test: `ss -lntp` auf der HU, DSI-Handshake und
  Methodenliste, besonders Speech. Kein Erfolgsnachweis und kein CVE-Treffer.

## 2. Port 3804/3806: EQ_tool, HiQNet

- `eq_tool.service` startet `/opt/system/bin/eqtool_starter` (User `audio`);
  der Starter startet `/opt/system/bin/EQ_tool-1.0.3`.
- **3804 TCP/UDP:** `EQ_tool` initialisiert `DeviceManager` mit 3804;
  `UDPChannel` und `TCPServer` (bind/listen) sind vorhanden. Protokoll ist
  HiQNet (`HiQNetMessage`, `GetAttributesMessage`, `SetAddressMessage`).
- **3806 TCP:** `EQ_downloader::init` erzeugt einen TCP-Listener auf 3806;
  ein Download-Handler fuehrt `system("zip -r /tmp/eqdata.zip /usr/share/eqdata")`
  aus und sendet das Archiv. Der Kommandozeilen-String ist konstant und
  enthaelt keinen Angreiferwert; kein RCE. Ein Upload-/Schreibzweig wurde
  nicht gefunden, ist aber nicht ausgeschlossen.
- Damit gehoert 3806 zu EQ_tool, nicht zu dmsserver/Connectivity. Die
  fruehere Vermutung ist widerlegt.
- 3804/3806 sind auf `usbDLink0` nur im Hybridprofil erlaubt; das Feldprofil
  oeffnet sie nur auf `eth0`.

## 3. Konsequenz fuer den Installer

Der Installer erkennt 3490 und die beiden EQ-Ports als offene Ports. Fuer
den Schreibzugriff bleibt der Debug-SSH-Zugang (Port 22) der belegte Weg.
Die High-Ports sind eine offene Live-Aufgabe; solange weder Dienstmethoden
noch ein Parser-/Logikfehler belegt sind, liefern sie keinen Root-Pfad.

## 4. Quellen im Repo

- `extract/afs_root/1410191851/app_fs/system/etc/fw/fw-field-hyb-mode-v4`
  (Zeilen 83-88 fuer 3804/3806, 111-123 fuer die High-Ports)
- `extract/afs_root/1410191851/app_fs/system/bin/EQ_tool-1.0.3`
- `extract/evfs_root/1608752697/ev_fs/lib/systemd/system/eq_tool.service`
- `extract/evfs_root/1608752697/ev_fs/etc/bootwart.conf`
  (`DSITCPReceive`-Eintraege)
- DSI-Bibliotheken unter `extract/afs_root/.../conn/Connectivity/` und
  `.../system/lib/` (Symbole `CHBDSITCPIPReceiverThread`)
