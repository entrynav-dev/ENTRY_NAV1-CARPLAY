# Audio-Tests 2027-01-01 (Abend): Byte-Order, Evo/JACK, ConnectionMaster

> **Nachtrag 2027-01-02:** Der AuxIn-Ersatz wurde live getestet. Mit
> RHMI-Proxy und dauerhafter Controller-Bridge sind Ton, Lautstaerkeregler,
> bewegtes Bild und iDrive-Eingabe gleichzeitig belegt. Der aktuelle Stand
> steht in [LIVE-CARPLAY-2027-01-02-BEST-RUN.md](LIVE-CARPLAY-2027-01-02-BEST-RUN.md).
> Die Aussagen "kein Ton" und "Live-Test steht aus" unten sind historisch.

Zwischenstand der Audio-Tests am eigenen F31 (HU_ENTRYNAV, SW 130.026.001).
Die Tests laufen am 2027-01-01 abends; dieser Stand ersetzt die
Audio-Aussagen der ersten Live-Notiz, soweit sie auf dem falsch dekodierten
`ErrorAck 0x09` beruhen.

## Korrektur: Big-Endian, nicht Little-Endian

Die vMOST-Service-Payloads sind auf EntryNav1 **Big-Endian**. Belege:
`libvmostcpp 1.5.8`, `writeUInt16` bei `0x6567c` (High-Byte zuerst),
`readUInt16` bei `0x641c8`; `writeSvcUWord`/`readSvcUWord` rufen diese
Funktionen auf. Unser erster Diagnose-Build benutzte Little-Endian:

- Payload `[33 7a 1e 00 1a]` wurde vom Manager als Handle `0x337a`,
  Source `0x1e00` (7680), edsp `0x1a` gelesen. Daher kam `ErrorAck 0x09`
  ("unbekannte Quelle") zustande. Die fruehere Schlussfolgerung, Quelle 30
  sei nicht registriert, ist **widerrufen**.
- Ein Legacy-Payload `[35 7a 1e 00]` war entsprechend ebenfalls falsch.

Mit Big-Endian korrigierte Payloads:

| Test | F4-Funktion / Laenge | Payload (hex) | Antwort |
|---|---|---|---|
| Legacy `PhysicalAllocate` | fkt `0x0100`, op 6, len 4 | `7a 35 00 1e` | `ErrorAck` op 0x09, `[7a 35 02 01]` = Fehler `0x02`, Info `0x01` |
| `PhysicalAllocateEvo` | fkt `0x0107`, op 6, len 5 | `7a 41 00 1e 1a` | `ResultAck` op 0x0D, `[7a 41 00 1e]` |
| `PhysicalDeallocate` | fkt `0x0101`, op 6, len 4 | `7a 41 00 1e` | `ResultAck` op 0x0D, `[7a 41 00 1e]` |

Legacy `ErrorAck 0x02` bedeutet nach der Codeanalyse: Quelle 30 ist bekannt
und JACK ist verbunden; nur die Legacy-Funktion wird nicht mehr unterstuetzt.
Der Evo-Aufruf mit Quelle 30 (eDSP `0x1a`) wurde anschliessend
akzeptiert. Der AudioRoutingManager protokollierte:

```
Received PhysicalAllocateEvo - SenderHandle/SourceId/Edsp Command: ... 30 26
Received SendI2CCommand.resultAck - SenderHandle/ecmd: ... 26
Send PhysicalAllocateEvo.resultAck - SenderHandle: ...
Allocate Source: A4A_1_Ent_MultiMedia
active allocations = 30
```

Die Dekodierung der ErrorAck-/ResultAck-Payloads ist ebenfalls Big-Endian:
`[handle u16 BE][error u8][info u8]` fuer ErrorAck; `[handle u16 BE]` fuer
ProcessingAck; `[handle u16 BE][value u16 BE]` fuer ResultAck.

## JACK-Zuordnung

Beim ersten ALSA-Lauf (Daemon mit `--audio-alt dev_a4a_mix`) legte der
Daemon drei ALSA-JACK-Clients an:

```
alsa-jack.J_a4aP.<pid>.0:out_000/out_001
alsa-jack.J_a4a_mixP.<pid>.1:out_000/out_001
alsa-jack.J_micC.<pid>.2:in_000/in_001
```

Die DLT-Ausgabe des AudioRoutingManagers zeigte nach Evo:

```
Allocate Source: A4A_1_Ent_MultiMedia
mapping ports, found more than 2 ports for J_a4a
active allocations = 30
```

Der Manager sucht offenbar nach `J_a4a`-Portnamen und zaehlte auch die
`J_a4a_mixP`-Ports mit. Beim naechsten Lauf wurde der Daemon mit
`--audio-alt null` gestartet. Danach existierten nur noch
`alsa-jack.J_a4aP.<pid>.0:out_000/out_001` und `J_micC.*` im JACK-Graphen.

Der Evo-Aufruf war erneut erfolgreich (`ResultAck`), aber der Manager
konnte noch nicht verbinden:

```
Cannot connect ports owned by inactive clients: "alsa-jack.J_a4aP.<pid>.0" is not active
Failure to connect: ...
```

Nachdem das HMI-Plugin installiert und die CarPlay-Session aktiv war, wurde
der JACK-Client aktiv. Ein erneuter Evo-Aufruf fuehrte zu:

```
Connected:  alsa-jack.J_a4aP.<pid>.0:out_000 system:playback_2
Connected:  alsa-jack.J_a4aP.<pid>.0:out_001 system:playback_1
JACK graph: system:playback_1 <- J_a4aP.out_001
            system:playback_2 <- J_a4aP.out_000
```

Die Kanalreihenfolge ist damit gegen die haeufige Erwartung
`out_000 -> playback_1` vertauscht; ob das die Kanaele L/R tauscht, muss mit
Links-/Rechts-Testtoenen geprueft werden. Ein PCM-Ton war jedoch trotz
dieser JACK-Verbindungen nicht zu hoeren, und der Lautstaerkeknopf hatte
keine Wirkung.

## ConnectionMaster

FBlock `0x03`, Instanz `0x00` ist auf EntryNav1 vorhanden und wurde live
abgefragt:

- `Get f03.00.0c03 op=1 len=2 payload 0000` -> `Status op=0x0C len=8
  data=[00 00 00 84 02 00 85 02]`: aktive Verbindungen `0x0084` und
  `0x0085`, jeweils Status 2.
- Funktionen (aus `CPxyConnectionMaster::init`): `0x0053`
  BuildHighSyncConnection, `0x0054` RemoveHighSyncConnection, `0x0402`
  MoveBoundary, `0x0C03` TableExt, `0x0C05` ConnectionControl, `0x0C20`
  SourceOfChannels, `0x0C30` AdditionalSinkList, `0x0C33`
  AdditionalSink_Control (die letzten nicht alle live geprueft).
- Build/Remove-Payload: `[SenderHandle u16 BE][ConnID u16 BE]`, op 6.
- **Korrektur der A4A-Zuordnung:** Die in der HMI-Tabelle vorhandenen
  Verbindungen `0x0088`/`0x008C`/`0x008D` gehoeren zu `RSE_USB`, nicht zu
  A4A. Die HMI-Quellen 30/31 sind `CDevExternalUSBFond`; ihre Nummern sind
  unabhaengig von den gleichlautenden F4-Quellen 30/31. Die live aktiven
  `0x0084`/`0x0085` sind ebenfalls keine A4A-Verbindungen.
- Echte EntryNav1-A4A-Verbindungen (AudioProcess-`ConnectionIdTable`
  VA `0xf5fa8` ff. plus HMI-Tabelle): `0x0100` A4A_1_Ent_MultiMedia,
  `0x0110` A4A_2_Ent_MultiMedia, `0x0103` A4A_1_Int_Mix, `0x0106`
  A4A_1_Int_Abs, `0x0109` Already_Mixed, `0x0119` A4A_2_Mixed; die
  Radio-Verbindungen sind `0x0124`/`0x0127`/`0x012A`/`0x012D`.

### Live-Ergebnis der Build-Versuche

| Anfrage (op 6, addr `0xffff`) | Antwort |
|---|---|
| fkt `0x0053`, `[a5 c1 00 88]` (Handle 0xA5C1, ConnID 0x0088, RSE_USB) | `op=0x09` ErrorAck, `[a5 c1 07 02 e8 20]` |
| fkt `0x0053`, `[a5 c2 00 8c]` (Handle 0xA5C2, ConnID 0x008C, RSE_USB) | `op=0x09` ErrorAck, `[a5 c2 07 02 e8 20]` |
| fkt `0x0053`, `[a5 c3 00 8d]` (Handle 0xA5C3, ConnID 0x008D, RSE_USB) | `op=0x09` ErrorAck, `[a5 c3 07 02 e8 20]` |
| fkt `0x0053`, `[a5 04 01 00]` (Handle 0xA504, ConnID 0x0100) | nur ProcessingAcks (op 0x0A); Client nach 6 s beendet; Tabelle unveraendert |
| fkt `0x0053`, `[a5 05 01 09]` (Handle 0xA505, ConnID 0x0109) | ProcessingAcks; HMI: `onBuildHighSyncConnectionError ... handle 0xa505 failed, error code: 32`; Tabelle unveraendert |
| fkt `0x0053`, `[a5 06 01 00]` (Handle 0xA506, ConnID 0x0100) | 11x ProcessingAck, dann `op=0x09` ErrorAck `[a5 06 20 c3]` = Error `0x20`, Info `0xC3`; Tabelle unveraendert |

Fuer die zuerst getesteten RSE_USB-IDs protokollierte die HMI jeweils
`onBuildHighSyncConnectionError ... sender handle 0xa5cX failed, error
code: 7`. Die echten A4A-IDs werden dagegen angenommen und angestossen
(`ProcessingAck`): `0x0109` endete mit HMI-Error 32, `0x0100` nach etwa
11 s mit `ErrorAck 0x20`, Info `0xC3`. Die HighSync-Tabelle blieb in allen
Faellen `[0x0084,0x0085]`.

### Direkter Nachweis in Lauf 11 (ohne Evo-Vorallokation)

Am 2027-01-01 gegen 16:25 UTC wurde der Build `0x0100` mit Handle `0xA507`
wiederholt, nachdem Daemon und HMI-Plugin mit ALSA liefen, aber **keine**
manuelle F4-Evo-Allokation fuer Quelle 30 gesendet worden war. Ergebnis
identisch: 11x ProcessingAck, dann `ErrorAck` `[a5 07 20 c3]`; Tabelle
unveraendert. Der volle DLT-Mitschnitt (`run11-no-prealloc/dlt-noevo.log`)
zeigt an der AuxIn-Quelle:

```
USBC ... onAllocate_startResult @ 3476 - ubSourceNr = 3 (A4A_1_Ent_MultiMedia) - sender = 256
USBC ... onAllocate_startResult @ 3485 error: Allocate received before device ready
```

Das kam viermal. Die vorherige Evo-Vorallokation war also **nicht** die
Ursache. Der ConnectionMaster nimmt den Build fuer `0x0100` an; er scheitert
an der AuxIn-Quelle `24.0C`, die kein bereites Geraet hat. Error `0x20` ist
laut MOST-Liste "function specific"; `0xC3` ist der CM-Detailcode. Die
fruehere Einordnung ueber Error 7 und eine falsche A4A-ID ist damit erledigt.

Im selben Zeitraum zeigte DLT unter anderem:

```
[A4A LUM] Activating LUM, app: 'EntryNavCarPlay'
isA4ABlockingSourceActive(0xC) = false
```

## AuxiliaryInput/A4A und Quellen

- AuxiliaryInput ist FBlock `0x24`. Registrierte Instanzen (DLT):
  `vmostAuxInAnalog` -> `24.0B`; `vmostAuxInUSB` PID 639 (`-i 12`) ->
  `24.0C` (HMI: "KuZu"); `vmostAuxInUSB` PID 640 (`-i 13`) -> `24.0D`
  (HMI: "SIA"); `vmostAuxInBT` -> `24.0E`; `vmostAuxInVoiceNotes` ->
  `24.80`.
- `vmostAuxInUSB` besitzt die AuxIn-Handler `0x101` Allocate, `0x102`
  DeAllocate und `0x103` SourceActivity. Die EntryNav2-Funktion `0xCE5`
  RequestConnection wurde in EntryNav1-`vmostAuxInUSB` nicht gefunden; das
  EntryNav2-Protokoll ist daher nicht 1:1 uebertragbar.
- **Warum `24.0C` den Allocate ablehnt (statische Analyse):**
  `CSimAuxiliaryInput::onAllocate_startResult` (`0xcdd00`) prueft
  `hasDevice()` und `usbDevice()->isReady()`. Der Geraetezustand ist
  prozesslokal und wird nur ueber CEConn-D-Bus-Ereignisse gesetzt; CEConn
  hat keine AddDevice-/Simulate-Methode, und Signale anderer Absender
  ignoriert `vmostAuxInUSB`. Fuer Quelle 3/5 muss `usbDevice()->type()`
  zusaetzlich `1` (Apple) oder `9` (AndroidA4A) sein; USB-Stick/MTP fallen
  durch, ein Hub wird nicht getrackt. Das iPhone im CarPlay-Modus (cfg 5)
  hat keine HID-Schnittstelle und wird deshalb nicht als Apple erkannt;
  cfg 2 waere der iPod-Modus, nicht CarPlay. Eine reine D-Bus-Injektion
  scheidet damit aus.
- **Stock-Allocate-Kette (bytegenau, REPORT4):**
  `onAllocate_startResult` sendet an den AudioRoutingManager selbst
  F4.01.103 CreateConnection (Op 6, 6 Byte: eigener Handle BE, SourceId
  `0x001E`, SourceNr `0x03`, Bandwidth 0) und wartet auf dessen ResultAck.
  Genau: `F4 01 103 Op6 Payload 24 3C 00 1E 03 00`; der ResultAck
  (Op `0x0D`) ist `[Handle 0x243C][A u8][B u8][roher Kanal-Stream]` ohne
  Laengenbyte. Die CM-Antwort ist Result (Op `0x0C`) mit
  `[SourceNr 03][B][roher Kanal-Stream]`. Die frueheren Dummy-Kanaele
  `01 02` waren kein Stock-Verhalten. CreateConnection wird einmal gesendet;
  Duplikate waehrend des Wartens werden ignoriert, nach Erfolg mit dem
  gecachten Result beantwortet.
- **SourceActivity/DeAllocate:** Bei neuer Activity sendet Stock zuerst CM
  Processing (Op `0x0B`), dann F4.01.107 PhysicalAllocateEvo (Handle
  `0x240C`, SourceId `0x001E`, edsp `0x1A`) fuer Activity 2 (on) bzw.
  F4.01.101 PhysicalDeallocate (Handle `0x241C`) fuer 0/1 (off/pause).
  Das CM-Result `[Source][Activity]` folgt erst nach dem F4-Result/Error.
  Bei gleicher Activity kommt sofort das CM-Result ohne F4. DeAllocate
  sendet Processing, dann F4.01.104 RemoveConnection (Handle `0x244C`,
  SourceId, SourceNr), dann CM-Result `[Source]`. F4-Create-Error wird als
  CM-Error (Op `0x0F`) weitergegeben; ein lokaler F4-Timeout (8 s) setzt
  nur den Zustand zurueck und schweigt.
- **Ersatzquelle:** Das Hilfsprogramm liegt in
  `automotive/jobs/2026-12-30_f31-car26-bootstrap/tools/auxin24c/`
  (`vmost_auxin_source.c` mit Protokollmodul). Die F4-Kette ist
  implementiert; Host-Protokolltest und Host-Zustandsmaschinentest sind
  gruen, zusaetzlich besteht ein End-to-End-Hosttest des gebauten Host-Helfers
  gegen eine Mock-`libvmostclient` inklusive Duplikat- und Cleanup-Modus; der
  ARM-Cross-Build ist erstellt. Der Orchestrator
  `test_auxin_24c.py` und ein Sicherheits-Timer sind vorbereitet. Es gab
  nach der Nutzerfreigabe-Anforderung keinen HU-Zugriff und keinen
  Live-Test; dieser wartet auf das ausdrueckliche Go.
- Der AudioRoutingManager verbindet die JACK-Ports selbst; ein separater
  manueller `jack_connect` ist nicht noetig und bleibt untersagt.

## Warum kein Ton?

Stand 2027-01-01 17:45 UTC:

1. **Belegter Blocker:** Der CM-Build `0x0100` scheitert am Allocate an
   `vmostAuxInUSB` `24.0C`, weil dort `hasDevice`/`isReady` false sind
   ("Allocate received before device ready"). Es folgen 11 s Wartezeit und
   Error `0x20`/Info `0xC3`; die HighSync-Tabelle bleibt `[0x0084,0x0085]`.
   Ohne eine gueltige AuxIn-Quelle gibt es keine A4A-HighSync-Route.
2. **Halbe Kette Live bewiesen:** Evo weist Quelle 30 dem
   AudioRoutingManager zu und verbindet `J_a4aP` mit `system:playback_2/1`.
   Das allein aktiviert aber keine CM-Route und keine Kanaele.
3. **Vollstaendige Kette braucht:** AuxIn-Allocate mit echtem F4-Channel-
   Stream (`F4.01.103 CreateConnection`), CM-ResultAck und Tabelleneintrag
   `0x0100`, F4.01.107 Evo fuer Quelle 30 (im Stock durch CM-SourceActivity
   ausgeloest), JACK-Links und schliesslich PCM am JACK-Port. Erst dann ist
   mit Ton zu rechnen.
4. **Lautstaerke:** Der CM-Grant/aktive A4A-Route sollte die Verstaerker-
   und Lautstaerkebindung herstellen. EntryNav2- und entry-carplay-Logs
   zeigen Ton und Lautstaerkeknopf mit eigener AuxIn-Quelle + CM-Grant ohne
   DSI-Fokus. Fuer EntryNav1 ist das nicht live bewiesen; der DSI-Fokus
   bleibt der naechste Untersuchungspunkt, falls Ton oder Lautstaerke nach
   der vollstaendigen F4-Kette fehlen.
5. **PCM-Nachweis offen:** Die JACK-Verbindung allein beweist kein
   Nutzsignal. Ein nicht-invasiver Mitschnitt (z.B. ALSA-`tee` am Daemon)
   steht fuer die neue Kette noch aus.

Die fruehere Behauptung, der direkte Evo-Weg sei insgesamt wirkungslos,
ist durch die korrigierte Byte-Order ueberholt: Evo und JACK-Verbindung
funktionieren. Die fehlende AuxIn-/F4-Kette ist die jetzt belegte Luecke.

## Artefakte mit aktivem Audio-Backend

In den ALSA-Laeufen (Lauf 9: 20 fps/2 Threads; Lauf 10: 15 fps/2 Threads)
berichtete der Nutzer durchgaengig starke Bildartefakte. Im Video-Lauf mit
`--audio-backend null` bei 20 fps/2 Threads war das Bild sauber (Lauf 4).
Die Ursache (CPU-Konkurrenz zwischen Decoder und Audio/JACK, Prioritaet,
Pufferverhalten oder eine andere Wechselwirkung) ist nicht isoliert. Die
Artefakte koennen nicht als reines 15/20-fps-Problem abgetan werden.
In Lauf 11 (16:25 UTC) meldete der Nutzer waehrend des fehlgeschlagenen
CM-Builds ein stehendes Bild ("Bild ist nicht bewegt"). Der Test wurde
sofort abgebrochen, das HMI-Plugin entfernt und das HMI neu gestartet.
Ein Zusammenhang mit der etwa 11 s langen CM-Wartezeit ist plausibel,
aber nicht isoliert.

## Einordnung der Ergebnisqualitaet

- Der fruehere `ErrorAck 0x09` war ein Testartefakt, kein Beweis fuer eine
  fehlende Quelle.
- Evo + JACK sind live nachgewiesen; Ton und Lautstaerke sind es nicht.
- Der CM-Timeout `0x20` ist auf die fehlende Geraetebereitschaft der
  Stock-AuxIn-Quelle `24.0C` zurueckgefuehrt. Die Ersatzquelle ist
  implementiert und host-getestet; der Live-Test steht aus.
- Die AudioProcess-/DSI-Fokusstrecke ist nicht gebaut. Nach externer
  EntryNav2-Erfahrung ist sie fuer den ersten vollstaendigen CM-/F4-Test
  voraussichtlich nicht noetig.
- Die externe Recherche zu CIC, EntryNav2, NBT und BlueZ liegt in
  [AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md).
- Rohlogs: `automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2027-01-01-real-carplay-live/run9-audio-alsa-be/`,
  `run10-audio-altnull/` und `run11-no-prealloc/` (lokal; nicht Teil des
  oeffentlichen Repos).
