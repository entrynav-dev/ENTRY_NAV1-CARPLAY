# REPORT2 - Restrisiko-Review framed decoder/shim (read-only)

Stand: finale Quellen `src/swomx.c` sha256 7ec0fbc2..., `src/h264sb.c` 2815322c...,
`src/bridgeproto.h` 949192e0...; Builds `libnvomx.so` 32303302..., `h264sb`
651da229... (deckungsgleich mit der Offline-Evidenz). Offline belegt:
h264sb-Hosttests 9/9, Shim-Selftests Input/Output-Dedup + Flush-Generation,
QEMU normal 60/60 mit identischen Hashes, QEMU Flush/Mid-GOP mit einem Helfer
(pid 305, Generationen 1/2/3, 24/24 Inputs zurueck, P-Frames nach Flush,
IDR-Hash identisch; `serial.log`: `flush: kept helper, gen=... marker_rc=0
returned in=... timed_out=0`, `frames=29`, `RESULT PASS`). Keine Live-HU-Daten.

Kurzfazit: Die alten Hauptursachen (Helper-Neustart je Flush, Output-Queue-
Wucherung, Parser-Delay/`used==0`-Drop, doppelte Callbacks) sind im Code
adressiert und offline sauber belegt. Es bleiben konkrete Restrisiken bei
Stop/Timeout, unerwartetem Helper-Ende, Multi-AU-Annahmen und der
Fehlerentdeckung mit 2 Frame-Threads.

## (a) Ownership, Queue-Zustaende, Flush-Callbacks, State-Wechsel

Belegt sauber:
- `BufRec.state` (CLIENT/QUEUED/WORKER) + `gen`; doppelte `EmptyThisBuffer`/
  `FillThisBuffer` werden erkannt und ignoriert (swomx.c:1111-1157).
- Flush (swomx.c:757-820): Generation++, `flushing=1`, warten auf
  `in_worker==0 && out_worker==0` (5 s Deadline), Queues uebernehmen,
  Flush-Marker unter `write_lock`, Puffer-Callbacks ausserhalb des Locks,
  danach `flushing=0`. Reader verwirft waehrend Flush alte Generationen und
  liest die Payloads weiter (`read_discard`), damit der Helfer nicht am
  stdout-Pipe blockiert; Feeder wartet bei `flushing`.
- SIGPIPE ist im Flush-Marker-Schreibpfad lokal geblockt (swomx.c:711-745);
  Feeder-Null-Buffer erniedrigt `in_worker` (swomx.c:375-380). Das war der
  letzte bekannte Deadlock-/Signalpfad; im QEMU-Test 3x Flush in einem
  Helferleben mit `timed_out=0`.

Verbleibende Punkte:
0. **New-Gen-Inputs waehrend Flush werden verworfen.** `flush_worker` nimmt
   *alle* `in_head`-Eintraege als `in_left` (swomx.c:779-781), auch solche,
   die waehrend des Flush-Fensters nach `generation++` eingereicht wurden.
   Der Feeder wartet bei `flushing`, also sammeln sie sich in `in_head` und
   werden per EmptyBufferDone zurueckgegeben, ohne je zum Helfer zu gehen.
   Sind das SPS/PPS+IDR des neuen Sessions, fehlen sie dem Decoder; die
   folgenden P-Frames laufen in `need_keyframe`/Artefakte. Fix: beim Snapshot
   nur Eintraege mit `rec->gen < gen` (alte Generation) entnehmen, neue in
   der Queue lassen. Der QEMU-Client reicht erst nach Flush ein, daher
   ungetestet; im Live-Log `returned in` je Generation pruefen.
1. **Stop/Idle verliert Callbacks.** Reader-Fehler waehrend `stop` setzt den
   Puffer auf CLIENT, ruft aber kein `FillBufferDone` und legt ihn nicht in
   `out_head` zurueck (swomx.c:508-529). `stop_worker`/`shutdown_worker`
   (swomx.c:641-705) freien Queue-Nodes ohne Empty/FillBufferDone. Der Client
   bekommt diesen Ausgabepuffer nie ueber Callback zurueck; FreeBuffer ist
   wegen state=CLIENT moeglich, die OMX-Buchhaltung kann aber auf den
   Callback warten. Fuer Executing->Idle/Loaded und FreeHandle gilt dasselbe
   fuer alle noch queued Puffer. Im QEMU-Test wird nur am Ende sauber
   gestoppt; ein Stop mitten im Lesen ist nicht getestet. Fix: beim Stop
   zuerst wartende und den vom Reader gehaltenen Puffer mit nFilledLen=0
   zurueckgeben (Callbacks ausserhalb des Locks), dann Threads joinen; oder
   Stop solange aufschieben, bis der Reader seinen Puffer zurueckgegeben hat.
2. **5-s-Timeout ohne Folgehandlung.** `timed_out=1` wird nur geloggt
   (swomx.c:765-820). Danach werden nur die Queues zurueckgegeben; ein
   haengender Reader/Feeder haelt seinen Puffer weiter, `out_worker>0` bleibt,
   der Client erhaelt ihn nie. Ursache kann ein blockierter Helfer (stdout
   voll, keine Output-Puffer) oder ein reentranter Flush aus einem Callback
   sein (Flush wartet auf den eigenen Thread). Im normalen Daemon-Pfad sollte
   das nicht auftreten, ist aber ein latenter Haenger nach einem Fehler.
   Fix: bei Timeout Helper als defekt markieren, lesend beenden/restarten
   und gehaltene Puffer einsammeln, oder Flush mit Fehlerevent abbrechen.
3. **Dedup liefert E_NONE.** Wenn der Daemon wie in den alten Logs beim Flush
   doppelt requeued (out=8/12/16 bei 4 allozierten Puffern), werden die
   Duplikate still verworfen, aber als Erfolg quittiert. Der Shim erzeugt
   keine falschen Frames mehr; der Daemon koennte jedoch auf zusaetzliche
   FillBufferDone warten und sein Flush/State-Setup verspaeten. Im
   Live-Test muss geloggt werden, ob `duplicate FillThisBuffer` noch
   auftritt und ob der Daemon danach normal weiterlaeuft. Falls ja: entweder
   Fehlercode zurueckgeben oder je Duplikat genau einmal einen
   Zero-Length-FillBufferDone quittieren (mit Rekursionsschutz).
4. **Callback/FreeBuffer-Race.** State wird vor dem Callback auf CLIENT
   gesetzt; ein gleichzeitiges FreeBuffer aus einem anderen Daemon-Thread
   koennte den Header freigeben, bevor der Worker-Thread den Callback
   aufruft. Der OMX-Client sollte das nicht tun, aber FreeHandle/Stop ist
   nicht serialisiert. Command-Serialisierung (Mutex um SendCommand/State)
   und Callback-Lifetime waeren die saubere Loesung.
5. **Nicht serialisierte Kommandos.** `comp_send_command` schuetzt
   StateSet/Flush nicht gegeneinander. Der Daemon ruft sie vermutlich
   seriell auf; bei parallelem Flush+Idle sind Queue-/Callback-Races moeglich.
6. **Timestamp/Flags.** Der Reader setzt `nTimeStamp=0`, `nFlags=0`
   (swomx.c:536) trotz `oh.pts`/`oh.gen`/`oh.flags` im Bridge-Header. Kein
   Crash- oder Artefaktrisiko, aber A/V-Sync und Keyframe-Info gehen weiter
   verloren.

## (b) Unerwartetes Helper-Ende / Fehler

Es gibt keinen automatischen Neustart. Reader/Feeder setzen `helper_error`
bei stdin-/stdout-EOF oder Fehler (swomx.c:457-470, 501-520, 397-406);
danach schreibt der Feeder nichts mehr, der Reader ist beendet. Ein Flush
ruft `send_flush_marker` auf, das wegen `helper_error` -1 liefert, und
startet **keinen** Helfer (swomx.c:711-713, 757-820). Ein neuer Helfer
entsteht nur bei Executing->Idle->Executing (`start_worker`,
swomx.c:822-852, 884-890). Da der Daemon bei CarPlayStartSession nach den
alten Logs nur Flush sendet und in Executing bleibt, fuehrt ein einmal
beendeter/fehlgeschlagener Helfer (Protokollfehler, OOM, exec-Fehler,
stdout-EPIPE) zu dauerhaftem Video-Stillstand bis zu einem vollstaendigen
Daemon-/State-Neustart.

Empfehlung: **Automatischer Neustart nur bei `helper_error`/Reader-Ende,
nicht bei Flush.** Ablauf: alten Helfer reapen/Threads joinen, neuen Helfer
spawnen, Generation++, Queues leeren, alle gehaltenen/queued Puffer
zurueckgeben, ersten AU erst nach IDR (bzw. SPS/PPS+IDR) akzeptieren
(need_keyframe beim Start), PID-Wechsel und Backoff loggen (z. B. max. 3
Restarts pro 10 s, sonst Fehler-Event). Risiko: Endlosschleife bei
fehlerhaftem Protokoll/Binary, daher Backoff und Restart-Zaehler. Ohne
Neustart ist das Verhalten schlechter. Ein QEMU-Test "Helfer waehrend
Stream toeten, dann IDR einspeisen" fehlt.

Thread-Fehlerlatenz: `h264sb-host/RESULTS.md` Test 4b zeigt, dass mit
threads=2 ein korrupter AU erst beim naechsten Send erkannt wird; der
davon abhaengige Frame kann noch ungeflaggt emittiert werden. Mit
threads=1 + LOW_DELAY ist die Latch-Erkennung sofort (Test 4a). Das ist ein
verbleibendes Ein-Frame-Artefaktrisiko im 2-Thread-Betrieb.

## (c) AU-Interpretation: Multi-AU, Teilframes, Config, SPS/PPS im Key

- **Multi-AU:** h264sb behandelt jeden ENDOFFRAME-Record als genau einen
  AU/Paket (process_au, h264sb.c:492-563); es gibt keinen Split. Die alten
  Live-Traces (audio-route-run1) zeigten 2525 Eingaben, alle als einzelne
  AUs (0x10/0x30) bzw. Config-only (0x90), typisch ~3,2 KB, Keys 8-27 KB;
  der Daemon trennt SPS/PPS offenbar selbst. Die neuen Tests (omx_test/
  omx_flush_test) speisen ebenfalls nur Einzel-AUs. Damit ist "ein AU pro
  Buffer" fuer die Praxis wahrscheinlich, aber **nicht live validiert**.
  Wenn der Daemon mehrere AUs in einem Buffer (mit einem ENDOFFRAME) liefert,
  bekommt FFmpeg ein Paket mit mehreren Bildern; Ausgabe/Fehlerverhalten ist
  nicht garantiert (typisch nur ein Frame oder "SPS changed/Broken frame
  packetizing"). Kleiner Fix im Helfer: AU-Zaehler (AUD-NALs bzw. Slice-Start
  `first_mb_in_slice==0`/mehrere IDRs) und bei >1 AU am AUD splitten; sonst
  mindestens loggen und verwerfen. Im Live-Test NAL-Struktur der Inputs
  erfassen.
- **Teilframes:** Fragmentakkumulation bis ENDOFFRAME, `frag_flags |=`,
  Gen/Seq des ENDOFFRAME-Records: getestet (B2). Flush leert `frag`.
  Luecke: Feeder schickt Records mit `nFilledLen==0` gar nicht
  (swomx.c:383-...), ein 0-Byte-ENDOFFRAME-Abschluss eines Fragments geht
  verloren. Fix: bei `nFilledLen==0 && (nFlags & 0x10)` den 24-Byte-Header
  mit len=0 senden.
- **Config-only:** `hold_config`/`compact_cfg` ersetzen SPS/PPS einzeln oder
  zusammen, haengen SEI/AUD an, `build_packet` prependet vor dem naechsten
  VCL-AU und konsumiert; getestet (B1, Test 7, 8a). SPS/PPS im Keyframe:
  erkannt; bei SPS+PPS im AU wird der gehaltene Prefix verworfen. Luecke:
  Waehrend `need_keyframe` werden Non-IDR-VCL-AUs komplett verworfen
  (h264sb.c:527-537), auch wenn sie SPS/PPS tragen. Deren Parameter-Sets
  werden nicht gestaged; ein spaeterer IDR ohne eigene SPS/PPS koennte
  scheitern. Fix: SPS/PPS/SEI aus verworfenen AUs in `cfg_buf` uebernehmen.
- **Non-IDR-Sync nach Flush:** Der Helfer behaelt bewusst alte Referenzen.
  Kommt nach einem Session-/Encoder-Neustart ein 0x30-Sync, der kein IDR ist
  (NAL-Typ 1/Recovery-Point), wird er mit alten Refs dekodiert; Fehler werden
  erst ueber Flags/threads=2-Lag erkannt. Das ist das groesste verbleibende
  Artefaktrisiko bei offenem GOP. Live muessen NAL-Typen der 0x30-Buffer
  erfasst werden; bis dahin ist ein SPS-Wechsel ohne IDR als Latch-Grund
  ('need_keyframe' bei geaendertem SPS) zu erwaeagen.

## (d) CarPlayStartSession-/Flush-Flaps und Blitzer

Die neuen Fixes senken die Crash-/Reset-Anfaelligkeit des Shim-Pfads klar:
- kein Helfer-Neustart und kein Verlust von ~20 AUs/DPB je Flush,
- keine Output-Queue-Vermehrung/Double-Callbacks mehr,
- Mid-GOP-Kontinuitaet ueber Flush ist in QEMU belegt (Hash des IDR nach
  Flush identisch),
- SIGPIPE/Null-Buffer-Pfade sind abgesichert.
Das waren die Mechanismen, die im alten Stand mit jedem Flush schlimmer
wurden. Die Dedup-Logs (shim-host/output-dedup.log) zeigen zudem, dass der
Shim doppelte FillThisBuffer jetzt gar nicht mehr in die Queue laesst.

Die alten StartSession-Flaps koennen aber auch daemon-/iAP2-/USB-seitig sein:
im Bridge-run2-Log stehen mehrere `CarPlayStartSession #1`-Zeilen direkt
hintereinander vor **einem** Flush (Duplikate desselben Events), dazu
`usbmux ... reset by peer`, `usb: device session ended, retrying` und die
Proxy-Zustaende STREAMING<->IDLE. Das ist nicht durch H.264-Artefakte
erklaert und vom Shim kaum beeinflussbar. Blitzer-App-Aufrufe koennen auf
iOS einen App-/Stream-Wechsel mit neuem IDR ausloesen; ein neuer
iAP2-Sessionstart ist eher iPhone/USB-/Daemon-Verhalten. Die 2-Thread-
Decode-Last (2-Kern-A9) kann weiterhin HMI/iAP2 unter Druck setzen; ein
Threads=1-A/B (LOW_DELAY) ist deshalb auch fuer Reset-Stabilitaet sinnvoll.

Live-Logvorschlaege: Helper-PID ueber Flushes (darf sich nicht aendern),
Flush-Zaehler/`gen`/`returned in/out`/`marker_rc`/`timed_out`, doppelte
Empty-/Fill-Aufrufe, `helper_error`, StartSession-/Proxy-Zustandszeilen mit
Zeitstempel und USB-Fehlern, App-Wechsel (Blitzer), Frames pro Generation,
Key-zu-erster-Frame-Latenz, Helfer-stderr (`key`, `IDR accepted`,
`decode_errors`, `corrupt`, `flush`), CPU/loadavg und Threadanzahl sowie
eine Kontrollreihe mit abgeschaltetem Video/Dummy-Helfer, um zu trennen, ob
Resets ohne Decoder ebenfalls auftreten.

## (e) Prioritaeten

P0:
0. New-Gen-Inputs beim Flush-Snapshot nicht verwerfen, nur alte Generation
   entnehmen (a0).
1. Auto-Restart bei `helper_error`/Reader-Ende mit Generation++, IDR-Latch,
   Buffer-Rueckgabe, Backoff (b).
2. Stop-Pfad: gehaltene/queued Output- und Input-Puffer per Callback
   zurueckgeben (a1); 5-s-Timeout mit Recovery statt nur Log (a2).
3. Live-Test der NAL-Typen/StartSession-Flaps; pruefen, ob `0x30` wirklich
   IDR ist und ob der Daemon Multi-AU-Buffer liefert (c/d).

P1:
4. 0-Byte-ENDOFFRAME-Record senden (c).
5. Duplicate-Call-Buchhaltung klaeren (E_NONE vs. Fehler/Zero-Fill) (a3).
6. Multi-AU-Detector/Split im Helfer (c).
7. Threads=1+LOW_DELAY vs. 2 live A/B; bei 2 Threads Ein-Frame-Lag nach
   Korruption einkalkulieren (b).
8. SPS/PPS aus verworfenen Non-IDR-AUs stagen (c).

P2:
9. Output-Timestamps/Flags durchreichen (a6).
10. Command-Mutex, Kill/Join-Reihenfolge (SIGKILL vor Join), helper_error
    unter Lock lesen, FreeBuffer/Callback-Lifetime (a4-a6).

Offene Validierungsluecken: kein HU-Live-Lauf, kein iPhone-AU-Zuschnitt, kein
Helper-Kill/EOF-Test, kein Stop-mitten-im-Read-Test, keine Multi-AU- oder
Non-IDR-Sync-Tests, QEMU nur mit synthetischem Einzel-AU-Clip. Die
Offline-Evidenz belegt die behobenen Hauptpfade, nicht die hier genannten
Restpfade.
