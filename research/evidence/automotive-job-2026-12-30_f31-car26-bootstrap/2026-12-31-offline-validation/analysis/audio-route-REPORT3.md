# REPORT3: A4A focus and volume binding (offline closure)

## 1. Kurzfazit

**Es gibt derzeit keinen offline belegten, live-faehigen Weg zur A4A-Fokussierung ueber AudioProcess oder die HMI, der die Lautstaerkebindung sicher herstellt.** Deshalb wurde in diesem Auftrag **kein** live-faehiger Fokus-Helfer und keine Code-Aenderung gebaut. Der direkte Evo-Bridge-Weg bleibt ein physischer Diagnosepfad, keine Loesung fuer Lautstaerke.

Teilweise rekonstruiert ist die **Anwendungsschicht** des DSI-Fokus:
- Die DSI-Service-/Interface-Namen und -Methoden von AudioProcess sind belegt.
- Die Client-Proxy-Methoden in NavEntryController sind mit **Methoden-IDs 2 = RequestFocus, 4 = MakeAudible, 3 = ReleaseFocus** und dem Argumentlayout `[source:i32][sink:i32]` belegt.
- Die Kandidaten fuer die numerischen Argumente sind aus den AudioProcess-Enum-Tabellen ableitbar: `eSRC_A4A_ENT1 = 90 (0x5a)`, `eSNK_SPEAKERS = 3` (Index-Ableitung, noch nicht gegen Live-Traffic validiert).

Nicht belegt sind der **DSI-/HB-Transport** (Component-/Service-Adressierung, Registrierung, Framing, Request-Event-Serialisierung, Reply-/Session-Handling) und die endgueltige Bedeutung der Import-Registrierungsparameter. Die HMI besitzt zwar ein eigenes A4A-Remote-App-/Audio-Framework, dieses ist aber nicht ueber die vorhandene HMI-Plugin-Schnittstelle oder XML erreichbar und wurde nicht als aufrufbarer Weg belegt. Der vMOST-Weg (CreateConnection/Bind/Volume) ist als Lautstaerke-Loesung **nicht belegt** und wird verworfen.

## 2. Was konkret belegt ist

### AudioProcess: DSI-Server fuer DMMAudioManagement

In `AudioProcess` (130.026.001, `extract/appdirs/hbshare/bin/AudioProcess`) registriert die Init-Routine ab Datei-/Prozessadresse `0x73090` DSI-Exportmethoden unter der Bezeichnung `mm_audio_prj_am_CDSIAudioManagement`:
`prepareActiveSession`, `requestRegisterSourceMapping`, `requestGetSourceMapping`, `requestRegisterSinkMapping`, `requestGetSinkMapping`, `requestRequestFocus`, `requestReleaseFocus`, `requestMakeAudible`, `registerRegisterResponses`, `unregisterRegisterResponses`, `Callbacks`.
Die Servicekomponenten-Strings `AudioManagement.DMMAudioManagement`, `AudioManagement.HBRootService` und `AudioManagement.HBMOSTDevice` sind vorhanden.

Die Request-Handler von AudioProcess sind an ihren Logs erkennbar:
- `CDSIAudioManagement::requestRequestFocus - source=%d/sink=%d`
- `CDSIAudioManagement::requestRequestFocus - source=%d/sink=%d, informationStartAudio`
- `CDSIAudioManagement::requestMakeAudible - source=%d/sink=%d`
- `CDSIAudioManagement::requestReleaseFocus - source=%d/sink=%d ... removeHighSyncConnection`
- Bei nicht gefundenem Eintrag: `... not found in ConnectionIdTable, sending responseStatus`.
- `CConnectionMasterLogDev::sendBuildHighSyncConnection - connectionID=%d (0x%02X)`.
Das belegt die Semantik: RequestFocus/MakeAudible wirken auf eine ConnectionIdTable und bauen HighSyncConnections; ReleaseFocus entfernt diese. Fuer A4A muss also ein passender ConnectionIdTable-Eintrag existieren, sonst endet der Request in `not found in ConnectionIdTable`.

### Client-Proxy in NavEntryController

In `extract/appdirs/nav/bin/NavEntryController` (ARM, stripped) liegt die generierte Proxyklasse `CDMMAudioManagementProxy` samt RTTI/Typeinfo und String `AudioManagement.DMMAudioManagement` (Vaddr `0xedf07b`).

Belegte Methoden (Datei-/Vaddr; Code ist ARM):
- `0xbdc1ec`: RequestFocus. Ruft `CHBProxyBase::isRequestPossible(2, "DMMAudioManagement")`, legt ein Request-Event mit `[ev+0x40]=2`, `[ev+0x44]=8`, `[ev+0x50]=source`, `[ev+0x54]=sink`, `[ev+0x38]=sequence` an und sendet es mit `CHBProxyBase::sendRequestEvent`. Der Aufrufer bei `0x2d7ddc` loggt `%s:calling 'RequestFocus', source:%d;sink:%d`.
- `0xbdc27c`: MakeAudible. Gleiches Muster mit Methoden-ID 4, Payload-Laenge 8, source/sink; Aufrufer loggt `calling 'MakeAudible'`.
- `0xbdc30c`: ReleaseFocus. Methoden-ID 3, Payload-Laenge 8, source/sink; Aufruf bei `0x2d814c`.
- `0xbdc164`: weitere Methode mit ID 7, nur ein Argument (`[ev+0x50]`, Laenge 4); ihre Bedeutung wurde nicht gebraucht/geklaert.

Die Argumente sind also zwei 32-Bit-Werte `(source, sink)`. Ein Event enthaelt zusaetzlich eine laufende Sender-Sequenz und einen Listener-Eintrag. Die Methoden pruefen vorher, ob der Proxy verbunden ist; sonst liefern sie `-1`.

### Registrierung/Transport

In `TunerApp` (`extract/appdirs/dtuner/bin/TunerApp`) wird in `main` ab ca. `0x1bae0` ein `SHBDSIImportEntry` fuer den Namen `AudioManagement.DMMAudioManagement` konstruiert. Der Konstruktor (`0x1ca38`) erhaelt unter anderem:
- CHBString-Name,
- `int = 8`, `ushort = 1`, `ushort = 0`,
- zwei Funktionszeiger (Response-Handler, Event-Serializer).
Die genaue Bedeutung dieser drei Zahlen (z. B. Service-/Instanz-/Versions-ID) und die Regeln, wie der HB-Framework daraus eine Servicebroker-/DSI-Verbindung aufbaut, sind **nicht belegt**. Die Bibliotheken `libsys_dsi_base.so.2`, `libsys_dsi_colibry.so.3`, `libsys_dsi_servicebroker.so.2`, `libSysMoCCAFrameworkSharedSo.so` und der `servicebroker` sind im Extrakt vorhanden; die Anwendungsbinarys binden den HB-DSI-Stack jeweils statisch ein. Ein generischer DSI-Client/CLI existiert nicht.

### Numerische Source-/Sink-IDs

In `AudioProcess` liegen zusammenhaengende Zeiger-Tabellen auf Enum-Namen:
- eSRC-Tabelle ab Vaddr `0xf67e0`; `eSRC_A4A_ENT1` steht bei `0xf6948`, Index **90 = 0x5a**. Weitere: `eSRC_A4A_INT_MIX1`=86, `eSRC_A4A_INT_ABS1`=88, `eSRC_ENTERTAIN`=68.
- eSNK-Tabelle ab Vaddr `0xf69f0`; `eSNK_SPEAKERS` steht bei `0xf69fc`, Index **3**.
Die Indizes sind aus der Tabellenreihenfolge abgeleitet und sehr plausibel; der Anfangsindex 0 ist jedoch nicht gegen einen echten DSI-Traffic oder einen zweiten Decoder verifiziert. Die speziellen Eintraege `(foreground source)`, `(invalid source)`, `(any/all source)`, `source-by-ESource` stehen vor den regulaeren eSRC-Werten; fuer die eSNK-Tabelle entsprechend `(invalid sink)`, `(any/all sink)`, `sink-by-ESink`. Sie duerfen nicht mit den AudioRoutingManager-Quell-IDs 30/31 verwechselt werden.

### HMI-/Plugin-Weg

`HmiMain3D` enthaelt ein eigenes A4A-Remote-App-/Audio-Framework:
`CA4AAudioService`, `IA4AAudioService`, `CAudioManagementSubsystem`, `HmiService_A4AAudio_requestConnection`, `HmiService_A4AAudio_isHigherAudioSourceActive`, `HmiAudio_CHmiAudioSink_requestAudioSource`, `HmiAudio_CHmiAudioSink_getConnIDForAudioSource`, `[A4A] requesting connection type [EA4AConnectionType] %d` (Codebereich um `0x84573c`), `[CRHMIEntertainmentInfo::%s] Requesting audio source A4A for uuid '%s'`, `CDevConnectionMaster: Building Highsyncconnection (ID 0x%x)`.
Die HMI baut Audioverbindungen ueber `CPxyConnectionMaster`/`BuildHighSyncConnection` (vMOST), nicht ueber `CDMMAudioManagementProxy`; `DMMAudioManagement` kommt in `HmiMain3D` nicht vor. Die HMI exportiert nur 32 dynamische Text-Symbole, keines davon Audio/Fokus. Das CarPlay-Plugin (`libEntryNavCarPlay.so`) enthaelt keine Audio-/Fokus-Strings und nutzt nur RHMI/Display. Die Plugin-XML (`applicationType="Multimedia"`) allein loest keinen A4A-Fokus aus; die A4A-Remote-App-Kommunikation (u. a. `com.bmw.a4a`, A4AProxy) ist nicht ueber die Plugin-API erreichbar und wurde nicht rekonstruiert.

## 3. Warum offline nicht vollstaendig aufloesbar und was live fehlt

Es fehlen fuer einen echten Focus-Trigger:
1. DSI-/HB-Transport: Wie ein externer Prozess sich beim Servicebroker registriert/verbindet, welche Komponentenadresse und Service-IDs aus `AudioManagement.DMMAudioManagement` folgen und wie `CHBServiceRequestEvent` auf DSI-Bytes serialisiert wird.
2. Die endgueltige Bedeutung der Import-Parameter `8,1,0` in `SHBDSIImportEntry`.
3. Ein belastbarer Nachweis, dass `source=90`, `sink=3` im DSI-Request genau die A4A-Ent1-/Speaker-Kombination ist und dass die AudioProcess-`ConnectionIdTable` dafuer einen Eintrag hat.
4. Ein Nachweis, ob ein erfolgreicher DSI-RequestFocus/MakeAudible allein den A4A-Quellendienst (vmostAuxInUSB) zum Evo-Aufruf bewegt oder ob zusaetzlich HMI-A4A-/ConnectionMaster-Schritte noetig sind.

Diese Punkte sind aus den vorhandenen Binaries allein nicht sicher zu schliessen, ohne den DSI-Protokollstack bzw. die HB-Framework-Klassen komplett zu reimplementieren. Ein mit geratenen Komponenten-IDs oder geratenem Framing gebauter Helper waere nicht verantwortbar und wurde daher nicht erstellt.

## 4. Minimaler Live-Experimentplan (nur fuer spaeter; jetzt nicht ausfuehren)

**Grundsatz:** Zuerst rein passiv messen; keine DSI-/vMOST-Frames mit unbekannten IDs senden. Kein `--vmost-mode auto` (bisher mit Reboot assoziiert). Keine nativen Binaries patchen.

1. **Passive Baseline mit laufendem CarPlay und Musik**
   - DLT von `HmiMain3D`, `AudioProcess`, `vmostAuxInUSB` (falls vorhanden) und `AudioRoutingManager` aufzeichnen.
   - `jack_lsp -c` (mit vorhandener JACK-Umgebung) sichern; tatsaechliche Manager-Verbindungen von `J_a4a` nach `system:playback_1/2` pruefen (nicht die manuell von der Bridge erzeugten).
   - Erwartung ohne Fokus: keine `requestRequestFocus`/`requestMakeAudible`-Logs, keine `HmiService_A4AAudio_requestConnection`-/`Building Highsyncconnection`-Logs, kein `PhysicalAllocateEvo`/keine Manager-JACK-Verbindung; Lautstaerkeknopf ohne Wirkung.

2. **HMI-/UI-Weg (risikoarm)**
   - Im Multimedia-Menue pruefen, ob ein A4A-/CarPlay-/Externe-Quelle-Eintrag erscheint. Falls ja: ueber die UI auswaehlen und Schritt 1 wiederholen. Erwartung bei Erfolg: HMI-Logs `[A4A] requesting connection type`, `HmiService_A4AAudio_requestConnection`, ggf. `HmiService_A4AAudio_isHigherAudioSourceActive`; danach A4A-Quellendienst-Logs und `CConnectionMasterLogDev.sendBuildHighSyncConnection`.
   - Falls kein solcher Menuepunkt existiert, ist der HMI-Plugin-Weg ohne A4A-Remote-App-Implementierung blockiert.

3. **DSI-Transport verifizieren (nur mit vorhandenem DSI-Tracer/geplanter Offline-Vorbereitung)**
   - Einen vorhandenen Fokus-Aufrufer (z. B. Navigations-Sprachausgabe oder Telefonie, die `CDMMAudioManagementProxy::RequestFocus/MakeAudible` nutzt) in einer kontrollierten Sitzung ausloesen und den DSI-Socketverkehr aufzeichnen. Benoetigt werden Komponenten-/Service-IDs, Interface-ID, Methoden-ID (2/4/3) und die Request-Event-Bytes.
   - Gegenprobe zu den Kandidaten: taucht `source=90 (0x5a)` und `sink=3` in einem A4A-Request auf? Falls AudioProcess `not found in ConnectionIdTable` loggt, sind Source/Sink oder ConnectionIdTable-Mapping falsch.
   - Erst danach einen offline gegen Mock-DSI-Server getesteten Probe-Helfer bauen und beim ersten Live-Einsatz zunaechst nur RequestFocus(90,3), dann MakeAudible(90,3) senden, Antwort/Status pruefen; bei Fehler sofort ReleaseFocus(90,3) senden.

4. **Abbruch**
   - Helper beenden, `ReleaseFocus` nur mit den belegten Parametern senden, andernfalls Audioquelle ueber HMI/Radio neu waehlen und Lautstaerke pruefen. DLT-Auszug und `jack_lsp -c` sichern. Bei unklarer Wirkung HMI nicht neu starten, sondern Root Engineer informieren. Der vMOST-Bridge-Evo-Pfad bleibt bis dahin nur Diagnose.

**Risiken:** Ein falscher DSI-Request kann eine fremde Quelle stummschalten, Fokus entziehen oder eine falsche Verbindung bauen; geratene Komponenten-IDs koennten andere Dienste treffen. Direkte vMOST-`BuildHighSyncConnection`-/`Bind`-/Volume-Frames ohne belegte ConnID koennen die Audiovermittlung unerwartet umschalten. Deshalb bleibt jede aktive Fokussierung bis zur Belegung von Transport und IDs blockiert.

## 5. Code/Aenderungen

In diesem Auftrag wurden **keine** Dateien unter `tools/audio-*`, `offline-tests/audio*` oder `vmost_bridge.c` geaendert. Die bestehenden, offline getesteten Evo-Bridge-Tests aus REPORT2 (26/26) bleiben gueltig, loesen aber die Lautstaerkebindung nicht.

Evidenzdateien: `evidence/a4a-evo-call.txt` (REPORT2), `evidence/audioprocess-strings.txt`, `ap.r2`/`tuner.r2` (Analyseprojekte), sowie die in diesem Report genannten Adressen/Strings.
