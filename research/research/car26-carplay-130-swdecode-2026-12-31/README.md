# 26er CarPlay: Software-H.264-Decoder mit OMX-Shim (Stand 2026-12-31)

Fahrzeug: eigener BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, 800x480, Root-SSH. iPhone 15 Pro, iOS 27.2.1.

## Kurzstand

Der Stock-TVMR-Pfad der 26er-HU decodiert den CarPlay-Strom nicht
(High Profile 3.1, CABAC, 8x8 -> schwarz). Er wird durch `libnvomx.so`
(OMX-Shim) und den statischen Helfer `h264sb` (FFmpeg 7.1.1, ARMv7
soft-float/musl) ersetzt. Der 130er-Daemon `dlopen()`t den Shim aus
`LD_LIBRARY_PATH`; keine Stock-Datei wird veraendert.

Neu gegenueber dem ersten Stand:

- Der Helfer liest ein gerahmtes Protokoll (`src/bridgeproto.h`) statt
  rohem Annex-B. Er benutzt keinen `av_parser` mehr; das entfernt den
  Parser-Lookahead (bis zu einem ganzen AU, im Trace einmal 27 s) und den
  `used==0`-Datenverlust.
- FLUSH toetet den Helfer nicht mehr. Die Referenzbilder bleiben erhalten,
  alte Generationen werden anhand des PTS verworfen, und der naechste
  Zustand ist sofort wieder dekodierbar.
- Input- und Output-Buffer haben einen Besitzerzustand. Doppelte
  `EmptyThisBuffer`-/`FillThisBuffer`-Aufrufe werden ignoriert; flush gibt
  jeden Buffer hoechstens einmal zurueck. `UseBuffer`-Speicher wird nicht
  mehr faelschlich vom Shim freigegeben.
- Fehlerhafte AUs fuehren nicht mehr zum Prozessende. Der Helfer wartet auf
  das naechste IDR, ueberspringt als korrupt markierte Frames und leert beim
  EOF sauber.
- Der maxFPS-Parser des Daemons akzeptiert 15..60 statt nur 30/60. Die
  Variable wird unveraendert gespeichert und im AirPlay-`/info` als
  `maxFPS` verwendet.
- Eine neue, explizit gegatete Audio-Bridge sendet PhysicalAllocateEvo mit
  den aus dem Firmware-Quellendienst belegten Werten (Quelle 30 / eDSP
  `0x1a`, Quelle 31 / eDSP `0x1c`).

Offline validiert ist die Videokette vollstaendig. Der Einsatz auf der
echten HU mit dem neuen Paar sowie die Audio-/Lautstaerkepruefung stehen
noch aus. Die direkte Evo-Bridge ist ein physischer Diagnosepfad; die
Lautstaerkebindung darueber ist nicht belegt. Der AudioProcess-DSI-Fokusweg
ist nur teilweise rekonstruiert; die Lautstaerkepruefung bleibt Teil des
Auto-Tests.

## Offline-Nachweis

| Pruefung | Ergebnis |
|---|---|
| Helfer, Host-Testgruppen (Protokoll, Fragmentierung, Flush/Generation, Fehler, Threads, EOF, Config-Staging, Protokollfehler) | **9/9 PASS** |
| Shim, Host-Selbsttest mit deterministischem Fake-Helfer | **4/4 PASS**: Input-Deduplizierung, Output-Deduplizierung, Flush mit Erhalt des Helfers/Verwerfen alter Generationen, Flush-Race (neu eingereichter Input der neuen Generation bleibt erhalten) |
| Shim + `h264sb`, QEMU (Cortex-A15, 800x480, 60 Frames) | **60/60 Frames**, alle 60 FNV-Hashes **identisch** zur validierten Baseline |
| QEMU-Flush-Test | Ein Helferprozess; 24/24 Inputs zurueck; 10 Outputs mit Laenge 0; 10 Frames vor Flush; nach Flush **P-Frames mitten im GOP** weiter dekodiert; nach weiterem Flush IDR-Neustart mit identischem Hash |
| maxFPS-Parser, QEMU (ARM-Linux) | 15/20/25/30/60 -> Exit 0; 10/14/61 -> `invalid --max-fps (expected 15 to 60)`, Exit 2 |
| Audio-Bridge, Host | **26/26 PASS**: exakte Evo-/Dealloc-Bytes, F4-Servermodell, Reply-Parsing, CLI-Validierung, alter `audio`-Modus sendet nichts mehr |
| Audio-Bridge, ARM | Cross-Build erfolgreich (SHA-256 unten) |

Die QEMU-Laeufe nutzen einen Alpine-ARMv7-Kernel, `qemu-system-arm -M virt
-cpu cortex-a15` und direkten statischen Link von Shim und Client. Sie
ersetzen keinen Test der dynamisch geladenen glibc-`libnvomx.so` oder der
echten iPhone-Streams. Die Logs/Ergebnisse liegen im Job-Evidenzordner
`automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-31-offline-validation/`.

## Decoder-Aufbau

`h264sb` erwartet auf stdin 24-Byte-Records `BridgeInHdr` (Magic, Typ,
Generation, Flags, Laenge, Sequenz) mit optionalem AU-Payload und schreibt
32-Byte-Records `BridgeOutHdr` (Magic, Generation, Groesse, Flags, PTS,
Sequenz) mit 576.000 Byte I420. Die vollstaendige Definition ist
`src/bridgeproto.h`; beide Seiten pruefen die Groessen per
`_Static_assert`.

- Ein Record mit `flags & 0x10` (`ENDOFFRAME`) ist eine vollstaendige AU.
  Records ohne dieses Bit werden bis zur naechsten vollstaendigen AU
  gesammelt. Der 130er-Daemon hat im Mitschnitt ausschliesslich
  vollstaendige AUs geliefert (25x `0x90` mit 32 Byte SPS/PPS, 8x `0x30`
  Keyframes, 2492x `0x10`).
- SPS/PPS-AUs ohne VCL werden gehalten und der naechsten VCL-AU
  vorangestellt; doppelte SPS/PPS werden nicht eingefuegt.
- `FLUSH` leert nur Fragment- und Config-Staging. Der Decoderzustand bleibt
  erhalten. Ein FLUSH mitten im GOP kann daher mit P-Frames weiterlaufen.
- Jede AU bekommt `pts = (generation << 32) | seq`; der Helfer gibt die
  Generation im Frame-Header zurueck. Der Shim verwirft Frames, deren
  Generation nicht mehr aktuell ist.
- VCL-Scan erkennt IDR (NAL-Typ 5). Nach Sende-/Empfangsfehlern setzt der
  Helfer `need_keyframe` und verwirft Nicht-IDR-AUs bis zum naechsten IDR.
  Frames mit `AV_FRAME_FLAG_CORRUPT` oder `decode_error_flags` werden nicht
  ausgegeben.
- `CARPLAY_SWDEC_THREADS` waehlt 1 oder 2 Threads (Default 2). Bei 1 Thread
  wird `AV_CODEC_FLAG_LOW_DELAY` gesetzt; der Host-Test zeigt sofortige
  Ausgabe nach einem Keyframe. 2 Threads haben mehr Durchsatz, liefern aber
  ein Frame spaeter. Die Entscheidung fuer den Live-Betrieb ist offen.

`libnvomx.so` behaelt die bisherige OMX-API (Portdefinitionen, 10+10 Buffer,
4-MB-Output-Buffer). Zusaetzlich:

- `BufRec` fuehrt Zustand (`client/queued/worker`), Generation und
  `owned`-Flag. Doppelte Calls werden protokolliert und ignoriert.
- `flush` erhoeht die Generation, stoppt den Feeder, wartet bis zu 5 s auf
  Reader/Feeder-Buffer, sammelt wartende Buffer, sendet den FLUSH-Record,
  gibt alle Buffer ueber ihre Callbacks zurueck und macht dann erst weiter.
  Der Helfer wird nicht beendet oder neu gestartet.
- Der Reader liest zuerst den Frame-Header und fordert erst dann einen
  Output-Buffer an. Dadurch kann er waehrend eines Flush Old-Generation-
  Payloads ohne Buffer verwerfen.
- Der FLUSH-Marker wird mit temporaer blockiertem SIGPIPE geschrieben, damit
  ein toter Helfer den Daemon-Thread nicht beenden kann.
- Hilfsfehler beim Stoppen (Idle/Loaded/FreeHandle) werden nicht mehr als
  Laufzeitfehler geloggt. Ein unerwarteter Helper-Tod beendet aktuell den
  Reader; ein automatischer Neustart ist noch nicht eingebaut.

## maxFPS im Daemon

Belegte CIC-Daten (siehe `/tmp/cic-perf-research/REPORT.md`): 25 ->
20 fps senkte die Latenz deutlich; `maxFPS` im AirPlay-`/info` wird vom
iPhone beachtet. Unser Daemon akzeptierte bisher nur 30 oder 60.

`research/car26-carplay-130-patch-2026-12-30/patch_130_daemon_maxfps.py`
ersetzt die beiden Vergleiche durch:

```
sub r2, r3, #15
cmp r2, #45
bhi error
```

r2 ist Scratch; r3 wird unveraendert in die Konfiguration geschrieben. Der
Bereich 15..60 wird akzeptiert. Ein erster Patch hatte beim `cmp` das
Rd-Feld auf 2 gesetzt (`e352202d`), was QEMU als undefinierte Instruktion
mit SIGILL quittierte. Das korrigierte Wort ist `e352002d`; der finale
Patch wurde in QEMU mit allen Grenzfaellen geprueft.

Der statisch nachvollzogene Fluss ist: Parser -> `cp_daemon_create` kopiert
den Wert aus der Aufrufer-Konfiguration (+0x117c) nach Objekt+0x11a8 ->
`cp_daemon_start` liest +0x11a8 in die AirPlay-Konfiguration ->
`cp_airplay_build_info_bplist` schreibt sie als `maxFPS`. Ein exakter
`/info`-Mitschnitt mit dem iPhone steht noch aus.

Hinweis: Die Laufzeit-`--help`-Ausgabe beider Daemon-Varianten bricht wegen
eines bereits vorhandenen NUL-Zeichens im Usage-String vor der Max-FPS-Zeile
ab. Die Fehlermeldung bei ungueltigem Wert nennt den korrekten Bereich.

Testskript-Optionen: `--max-fps {15,20,25,30,60}` und
`--decoder-threads {1,2}`. Der neue Daemon wird als
`entrynav_carplayd_entrynav.alloc4m` nach `/tmp/carplay130-sw` gestaged;
lokal liegt er als `.alloc4m.maxfps` neben dem alten `.alloc4m`.

## Audio

Fruehere Tests haben bewiesen, dass iPhone-Audio ankommt: der ALSA-Worker
schrieb ueber `tee:dev_a4a,/tmp/.../tee.raw,raw` 103 s nichtstilles PCM
(44,1 kHz, S16_LE, Stereo; korrekt little-endian gelesen RMS ca. 9240,
Peak -32768/+32767; nur ca. 0,0034 % Vollausschlag-Samples). Manuelle
`jack_connect`-Verbindungen auf `system:playback_1/2` blieben stumm; die
Lautstaerke war im CarPlay-Betrieb nicht regelbar.

Aus den Firmware-Binaeren abgeleitet:

- AudioRoutingManager (`CStbAudio_Routing_Manager`, FBlock 0xF4, Instanz 1)
  unterstuetzt PhysicalAllocateEvo als Funktion `0x0107`, Op 6, Laenge 5:
  `[handle u16 LE][source u16 LE][edspCmd u8]`. Der alte Aufruf mit
  Funktion `0x0100`, Op 0 und Laenge 1 ist ungueltig und wird mit ErrorAck
  `0x0b` bzw. `0x02` ("METHOD NO MORE SUPPORTED") abgelehnt.
- Der A4A-Quellendienst `vmostAuxInUSB` sendet fuer Quelle 30
  (`A4A_1_Ent_MultiMedia`) eDSP `0x1a` und fuer Quelle 31
  (`A4A_1_Int_Mix`/`A4A_1_Int_Abs`) eDSP `0x1c`. Die Werte stammen aus
  `CSimAuxiliaryInput::onSourceActivity_startResult`, nicht aus AudioProcess.
- Deaktivierung: Funktion `0x0101`, Op 6, Laenge 4,
  `[handle u16 LE][source u16 LE]`.
- Ein direkter Evo-Aufruf kann die physische Quelle schalten; das ist
  ausschliesslich im Auto-Test zu pruefen. Eine Lautstaerkebindung darueber
  ist nicht belegt.
- Der AudioProcess-Fokusweg ist teilweise rekonstruiert: DSI-Interface
  `AudioManagement.DMMAudioManagement`; im NavEntryController-Proxy
  Methoden-IDs 2 = RequestFocus, 4 = MakeAudible, 3 = ReleaseFocus, Payload
  `[source:i32][sink:i32]`; Kandidaten `eSRC_A4A_ENT1=90 (0x5a)` und
  `eSNK_SPEAKERS=3` aus den Enum-Tabellen. DSI-/HB-Transport,
  Komponenten-/Service-IDs, Serialisierung und der passende
  ConnectionIdTable-Eintrag sind nicht belegt; ein live-faehiger
  Fokusclient existiert nicht.

`tools/vmost_bridge` kann jetzt explizit und einmalig senden:

```
vmost_bridge <fifo|-> <exit|-> --audio-alloc 30 0x1a <handle>
vmost_bridge <fifo|-> <exit|-> --audio-dealloc 30 <handle>
```

Die alte `audio`-Positionaloption sendet nichts mehr. Kein F4-Aufruf ohne
explizites Argument. Der Handle ist ein expliziter Parameter; das
Quellendienst-Muster `getInstance() | 0x2400` bzw. `+0x10`/`+0x30` ist
dokumentiert, aber die konkrete Live-Instanz-ID nicht verifiziert. Der
Bridge-Modus ist ein Diagnosewerkzeug, keine vollstaendige Audio-Loesung.

Audioqualitaet: Der Pfad uebertraegt 16-Bit-Stereo-LPCM, kein AAC/Opus. Der
Daemon kann 44,1- und 48-kHz-Formate annehmen; der ALSA-Worker und der Stock-
JACK-Lauf sind auf 44,1 kHz (`-r44100 -p512 -n4`) konfiguriert. Bei 48-kHz-
Quelle wird daher im Daemon auf 44,1 kHz umgerechnet; die Funktion arbeitet
linear in 16 Bit mit Saettigung, ohne Antialias und ohne Dither. Das ist
nicht transparent. Bei 44,1-kHz-Quelle bleibt das PCM unveraendert. Welche
Rate das iPhone in der naechsten Session aushandelt, muss live erfasst
werden. Die vorhandene 103-s-Aufnahme zeigt keine grossflaechigen
Uebersteuerungen (0,0034 % Full-Scale-Samples), aber keine Aussage ueber die
Quellrate. Die Analyse liegt in
`automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-31-offline-validation/audio-quality/REPORT.md`.

Hinweis zur Lautstaerke: Die HMI enthaelt ein vollstaendiges A4A-Remote-App-
Framework (`CA4AAudioService`, `CRemoteApplication`, AudioManagement-
Subsystem). Der CarPlay-HMI-Plugin-Pfad nutzt es nicht, und die HMI
exportiert keine Audio-API fuer Plugins; `applicationType="Multimedia"`
allein loest keinen A4A-Fokus aus. Der vMOST-Weg ueber CreateConnection,
Bind und Volume ohne AudioProcess ist nicht belegt. Ob ein direktes Evo
fuer die physische Lautstaerkeregelung ausreicht, muss der HU-Test zeigen.
Andernfalls muss zuerst der DSI-Transport aus passivem Live-Traffic belegt
werden, bevor ein Helper gebaut wird.

## Dateien und Hashes

Aktuelle, offline validierte Artefakte:

| Datei | SHA-256 |
|---|---|
| `bin/libnvomx.so` | `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35` |
| `bin/h264sb` | `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7` |
| `pkg/carplay130-patched/entrynav_carplayd_entrynav.alloc4m.maxfps` | `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553` |
| `tools/vmost_bridge` | `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b` |

Der alte Daemon `entrynav_carplayd_entrynav.alloc4m`
(`d3a67768...`) und die alten Decoder liegen als Rollback in
`/tmp/carplay-offline-backup-20261231/`.

Wichtige Dateien:

- `src/bridgeproto.h` - Input-/Output-Recordformat.
- `src/swomx.c` - OMX-Shim.
- `src/h264sb.c` - H.264-Helfer.
- `src/omx_test.c` - AU-basierter QEMU-Client (normaler Decode).
- `src/omx_flush_test.c` - AU-basierter Flush-/Mid-GOP-Test.
- `src/qemu_init_omxtest.c` - aelterer QEMU-Init; der aktuelle generische
  Init liegt im lokalen QEMU-Harness.
- `tools/vmost_bridge.c` - E5-Bridge plus explizites Evo/Dealloc.
- `offline-tests/audio/` - Mock-`libvmostclient`, F4.01-Servermodell,
  Host-Testtreiber, Testergebnisse.

Die Build-Skripte schreiben nach `build/`; `bin/` enthaelt die lokal
eingefrorenen Artefakte. `src/build_h264sb.sh` erzeugt den Helfer, sofern
die FFmpeg-7.1.1-musl-Archive unter dem erwarteten Prefix liegen.

## Bauen

Voraussetzungen: Zig (`ZIG_BIN` bzw. der bisherige Pfad) und
FFmpeg-7.1.1-Statikbibliotheken fuer ARMv7/musl/soft-float
(`FFMPEG_MUSL_PREFIX`).

```sh
export ZIG_BIN=/path/to/zig
export FFMPEG_MUSL_PREFIX=/path/to/ffmpeg-7.1.1-musl
cd carplay-f31-entrynav/research/car26-carplay-130-swdecode-2026-12-31/src
./build_h264sb.sh
./build_swomx.sh
./build_omx_test.sh
./build_vmost_bridge.sh
```

Die Wrapper bauen Cortex-A9-kompatibel ohne NEON. `h264sb` ist statisch,
soft-float und musl; der Shim ist ARMv7 hard-float/glibc.

## Tests und Evidenz

Der QEMU-Harness liegt lokal unter `/tmp/entrynav-offline-qemu/`
(Skripte, Kernel, Baseline-Hashes). Die relevanten Laeufe:

- Offline-Evidenz: `automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-31-offline-validation/`
- Normaler QEMU-Decode: 60/60, Hashes identisch.
- QEMU-Flush/Mid-GOP: ein Helfer, Generationen 1..3, 24/24 Inputs,
  Mid-GOP-Frames nach Flush, IDR-Hash identisch.
- Helfer-Hosttests: `/tmp/h264sb-protocol/tests/RESULTS.md`.
- Shim-Hosttests: in derselben Evidenz (`shim-host/`), Quellen fuer den
  Fake-Helfer und den Selbsttest, inklusive `flush-race`.
- Audio-Bridge: 26/26 Hosttests, Logs unter `offline-tests/audio/`.
- Agentenberichte: `evidence/2026-12-31-offline-validation/analysis/`
  (Artefakt-/Restrisiko-Review, Audio-Fokus, Audioqualitaet).

## Offene Punkte

1. **HU-Live-Test des neuen Decoderpaares** (vorherige Shims/Helfer sind
   nicht mit dem neuen Protokoll kompatibel): tatsaechliche iPhone-AUs,
   sichtbare Artefakte, Latenz, Session-Resets, maxFPS-Wirkung und
   Lautstaerke.
2. **Audio-Lautstaerke:** AudioProcess-Fokus-/DSI-Client oder anderer
   belegter Weg zur Fokussierung von A4A fehlt. Die DSI-Anwendungsschicht
   ist teilweise bekannt (Interface, Methoden 2/4/3, Payload, Kandidaten
   90/3); Transport, Serialisierung und ConnectionIdTable sind offen. Die
   HMI-Plugin-API bietet keinen Audiozugang. Die direkte Evo-Bridge ist ein
   physischer Diagnosepfad; Live-Instanz-ID und Handle-Wahl sind offen.
   Auto-Test zuerst mit explizitem Evo und Lautstaerkeknopf; falls keine
   Bindung, passives DSI-Traffic-Tracing mit einem vorhandenen
   Fokus-Aufrufer und danach ein Mock-DSI-Client.
3. **Audioqualitaet:** 16-Bit-Stereo-LPCM bis ALSA/JACK ist belegt; die vom
   iPhone ausgehandelte Quellrate (44,1 oder 48 kHz) und die konkrete
   Resampling-Qualitaet sind im HU-Test zu erfassen. Keine grossflaechige
   Uebersteuerung im vorhandenen Mitschnitt.
4. **Latenz:** `maxFPS` 20 und Threads 1 gegen 2 sind live zu vergleichen.
   Stale-AU-Drop/Latest-Wins (CIC-Rang 2) ist absichtlich nicht ohne
   Messdaten eingebaut; ein Backlog-Monitor/Messlauf ist vorzubereiten.
5. **Absturz-/Reset-Verhalten:** Die Buffer-/Flush-Fehler sind behoben. Ob
   die beobachteten `CarPlayStartSession`-Flaps (Blitzer-App) damit
   verschwinden, muss der Live-Test zeigen. Ein automatischer Helfer-Neustart
   bei unerwartetem Prozessende fehlt noch. Weitere, nicht live validierte
   Restrisiken aus dem zweiten Review: Callback-Rueckgabe bei Stop/Idle,
   Recovery nach 5-s-Flush-Timeout, fehlende Multi-AU-Spaltung, verschluckte
   0-Byte-ENDOFFRAME-Records, SPS/PPS-Staging bei verworfenen Non-IDR-AUs,
   Non-IDR-"Sync" nach Flush und ein fehlender Command-Mutex.
6. **Nach dem HU-Test:** Die offline getesteten Quellen und Patchskripte
   sind im Repo vorbereitet. Live-Ergebnisse, daraus folgende Korrekturen und
   der kombinierte Testbericht muessen nachgereicht werden; Logs,
   Firmware-Binaerien, Pairingdaten und die Audio-Test-Artefakte gehoeren
   nicht hinein.
7. **Resolutionwechsel:** weiterhin nicht unterstuetzt; 800x480 ist der
   gepruefte Strom.

## Sicherheit und Grenzen

Es wird nichts geflasht und keine HU getauscht. Der Shim tauscht nur die
per `LD_LIBRARY_PATH` geladene `libnvomx.so`; der Helfer laeuft in `/tmp`.
Keine MFi-Schluessel, Pairingdaten oder iPhone-Session-Dumps gehoeren ins
Repo oder in allgemeine Logs. Die Test- und Evidenzordner enthalten lokale
Pfade und fuer die Fehlersuche noetige technische Details, aber keine
Zugangsdaten. Der maxFPS-Patch und die Audio-Bridge sind reine
Offline-/Forschungsartefakte fuer das eigene Fahrzeug.
