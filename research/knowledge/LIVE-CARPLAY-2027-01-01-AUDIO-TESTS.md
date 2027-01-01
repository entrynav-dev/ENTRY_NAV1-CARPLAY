# Audio-Tests 2027-01-01 (Abend): Byte-Order, Evo/JACK, ConnectionMaster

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
- HMI-Tabelle in `HmiMain3D` (`getConnIDForAudioSource`, Basis `0x11f7d0c`,
  147 Zeilen x 20 Byte): EAudioSource 30 (A4A_1_Ent_MultiMedia) ->
  ConnIDs `0x0088`/`0x008C`/`0x008D` (Modi 0/1/2); Quelle 31
  (A4A_1_Int_Mix) -> `0x0088`/`0x008A`/`0x008B`.
- Die live aktiven `0x0084`/`0x0085` gehoeren zu EAudioSource 123/124,
  nicht zu A4A.

### Live-Ergebnis der Build-Versuche

| Anfrage (op 6, addr `0xffff`) | Antwort |
|---|---|
| fkt `0x0053`, `[a5 c1 00 88]` (Handle 0xA5C1, ConnID 0x0088) | `op=0x09` ErrorAck, `[a5 c1 07 02 e8 20]` |
| fkt `0x0053`, `[a5 c2 00 8c]` (Handle 0xA5C2, ConnID 0x008C) | `op=0x09` ErrorAck, `[a5 c2 07 02 e8 20]` |
| fkt `0x0053`, `[a5 c3 00 8d]` (Handle 0xA5C3, ConnID 0x008D) | `op=0x09` ErrorAck, `[a5 c3 07 02 e8 20]` |

Die HMI protokollierte jeweils `onBuildHighSyncConnectionError ... sender
handle 0xa5cX failed, error code: 7`. Die HighSync-Tabelle blieb
unveraendert `[0x0084,0x0085]`. ErrorCode 7 bedeutet nach der
EntryNav2-Semantik "Parameter nicht verfuegbar"; die genaue Bedeutung der
drei Info-Bytes `02 e8 20` und die Voraussetzung fuer einen akzeptierten
Build auf EntryNav1 sind noch nicht geklaert.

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
- `CSimAuxiliaryInput::onSourceActivity_startResult` (`0xcef44`) verarbeitet
  SourceActivity; die Zuordnung der Activity-/Local-Source-Werte zu den
  F4-Quellen 30 (eDSP 0x1a) und 31 (eDSP 0x1c) ist aus dem Binary belegt.
  Ein gezielter SourceActivity-Test auf EntryNav1 steht noch aus.
- Der AudioRoutingManager verbindet die JACK-Ports selbst; ein separater
  manueller `jack_connect` ist nicht noetig und bleibt untersagt.

## Warum kein Ton?

Mit den bisherigen Messpunkten sind mehrere Ursachen vereinbar; noch keine
ist abschliessend bewiesen:

1. Die physische JACK-Verbindung steht, aber der AudioRoutingManager hat
   keine aktive A4A-HighSync-Verbindung (`Build` mit 0x0088/0x8C/0x8D
   scheitert mit Error 7). Die Verstaerker-/Quellenaktivierung und die
   Lautstaerkebindung koennen daran haengen.
2. Es ist noch nicht separat bewiesen, dass im laufenden ALSA-Lauf
   tatsaechlich Nutz-PCM am `J_a4aP`-Port anliegt (die JACK-Verbindung
   allein zeigt nur Ports, keinen Signalpegel). Ein PCM-Mitschnitt bzw.
   eine Tee-Konfiguration oder eine andere nicht-invasive Messung steht
   aus.
3. Eine Rolle von HMI-A4A-/LUM-/Remote-App-Zustand oder AudioProcess-DSI
   ist plausibel, aber nicht belegt.

Die naechsten Tests sollen diese Punkte trennen: (a) ConnectionMaster-
Error 7 / Voraussetzungen analysieren, (b) optional SourceActivity auf
`24.0D` senden, (c) PCM-Fluss bzw. Abgriff pruefen, (d) HMI-A4A-App-
Registrierung/AudioService untersuchen. Die fruehere Behauptung, der
direkte Evo-Weg sei insgesamt wirkungslos, ist durch die korrigierte
Byte-Order ueberholt: Evo und JACK-Verbindung funktionieren; der Ton fehlt
weiterhin.

## Artefakte mit aktivem Audio-Backend

In den ALSA-Laeufen (Lauf 9: 20 fps/2 Threads; Lauf 10: 15 fps/2 Threads)
berichtete der Nutzer durchgaengig starke Bildartefakte. Im Video-Lauf mit
`--audio-backend null` bei 20 fps/2 Threads war das Bild sauber (Lauf 4).
Die Ursache (CPU-Konkurrenz zwischen Decoder und Audio/JACK, Prioritaet,
Pufferverhalten oder eine andere Wechselwirkung) ist nicht isoliert. Die
Artefakte koennen nicht als reines 15/20-fps-Problem abgetan werden.

## Einordnung der Ergebnisqualitaet

- Der fruehere `ErrorAck 0x09` war ein Testartefakt, kein Beweis fuer eine
  fehlende Quelle.
- Evo + JACK sind nun live nachgewiesen; Ton und Lautstaerke sind es nicht.
- Die AudioProcess-/DSI-Fokusstrecke ist weiterhin nicht gebaut.
- Die externe Recherche zu CIC, EntryNav2, NBT und BlueZ liegt in
  [AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md).
- Rohlogs: `automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2027-01-01-real-carplay-live/run9-audio-alsa-be/`
  und `run10-audio-altnull/` (lokal; nicht Teil des oeffentlichen Repos).
