# Live-Test 2027-01-01: Video, Performance und Audio am F31

> **Nachtrag 2027-01-02:** Aktueller Referenzlauf mit Audio, Lautstaerke,
> bewegter Anzeige und Eingabe ist
> [LIVE-CARPLAY-2027-01-02-BEST-RUN.md](LIVE-CARPLAY-2027-01-02-BEST-RUN.md).
> Dieses Dokument bleibt als historischer Video-/Performance-Test erhalten.

> **Korrektur vom 2027-01-01 (Abend):** Die in diesem Dokument beschriebenen
> F4-`ErrorAck 0x09`-Befunde beruhten auf einem Little-Endian-Fehler unserer
> Testbridge. Die Service-Payloads sind Big-Endian; korrigierte Aufrufe
> bestaetigen Quelle 30 als bekannt und JACK als verbunden. Evo lieferte
> `ResultAck`, der AudioRoutingManager verband `J_a4aP` mit
> `system:playback_*`. Ton und Lautstaerke blieben trotzdem aus
> (ConnectionMaster-Build mit Error 7 abgelehnt). Aktueller Stand:
> [LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md).
> Die Audio-Aussagen unten sind insoweit ueberholt.

Durchgefuehrt an der eigenen F31-HU (HU_ENTRYNAV, SW 130.026.001, 800x480)
mit Test-iPhone per USB. Kein Flash, kein HU-Tausch, kein `vmost-mode auto`,
keine manuellen JACK-Verbindungen. Testdauer ca. 45 Minuten; danach wurde die
HU wieder in den Ausgangszustand versetzt (Plugin entfernt, HMI neu gestartet,
Firewall-Regeln entfernt).

Getestete Artefakte:

| Artefakt | SHA-256 |
|---|---|
| `entrynav_carplayd_entrynav.alloc4m.maxfps` | `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553` |
| `libnvomx.so` (inkl. P0-Flush-Fix) | `879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35` |
| `h264sb` | `651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7` |
| `vmost_bridge` (Stand vor dem Live-Test) | `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b` |

Der Daemon lief mit `--vmost-mode none`. Die physischen iDrive-Eingaben kamen
deshalb nur ueber `rhmi_proxy` und `vmost_bridge` an; ohne diese beiden
Komponenten war das Bild zwar da, aber nicht bedienbar. Das Plugin erhielt
keine direkten Controllerevents.

## Kurzfazit

- Video und HMI-Plugin funktionieren live: Pairing, MFi-Authentifizierung,
  `CarPlayStartSession`, AirPlay, HMI-Plugin und Softwaredecoder kamen
  zustande. Der Shim wurde ueber `LD_LIBRARY_PATH` geladen; `h264sb` lief.
- Die einzige brauchbare Video-Konfiguration war `maxFPS=20`,
  `--decoder-threads 2`, Audio-Backend `null`. Sie lieferte ein sauberes Bild
  und bedienbare Eingabe, war aber fuer Animationen nicht fluessig genug.
- 25 fps/2 Threads erzeugte beim Nutzer erneut Artefakte und stockende
  Animationen. 30 fps/2 Threads baute einen Decoder-Rueckstau auf.
  1 Thread erzeugte massive Referenzfehler/Artefakte; 3 Threads lieferte mit
  dem vorhandenen Frame-Threading initial gar kein Bild.
- Audio blieb stumm. Der direkte F4-Evo-Weg erreicht den AudioRoutingManager
  zwar nach Korrektur der Zieladresse, wird aber mit `ErrorAck 0x09`
  abgelehnt. Ein anschliessender Legacy-Diagnoseaufruf ergab ebenfalls
  `ErrorAck 0x09`. Es kam keine JACK-Verbindung von `J_a4aP` auf
  `system:playback_*` zustande. Die Quelle ist im AudioRoutingManager nicht
  registriert; der direkte Evo-Aufruf ist damit kein vollstaendiger Audio-Weg.
- Die Lautstaerkeregelung konnte nicht praktisch geprueft werden, weil kein
  Ton anlag. Der AudioProcess-/DSI-Fokusweg ist weiterhin nicht implementiert;
  die beiden in Issue #1 beschriebenen Umwege (A2DP-Loopback und
  D-Bus-Registrierung) sind noch nicht umgesetzt oder verifiziert.

## Videolaeufe

Alle Laeufe nutzten denselben finalen Shim/Helfer und die maxFPS-Daemon-Version.
`--audio-backend null` bedeutet: In diesen Laeufen wurde Audio bewusst nicht
verarbeitet; die fehlende Tonwiedergabe in den Video-Laeufen ist daher kein
Audio-Testergebnis. Nur Lauf 5 hatte das ALSA-Backend aktiv.

| Lauf | fps / Threads | Audio | Beobachtung | Bewertung |
|---|---|---|---|---|
| 1 | 30 / 2 | null | Bild da; mit direkt verbundenem Plugin keine bedienbare Eingabe | Eingabepfad fehlte, kein Decoderfehler |
| 2 | 30 / 2 | null | `rhmi_proxy` + `vmost_bridge` aktiv; Eingabe funktionierte; Trace: bis 19 Frames Rueckstau, Order-Latenz p95 ca. 899 ms | fuer niedrige Latenz ungeeignet |
| 3 | 20 / 1 | null | massive Artefakte; Helper: `reference picture missing during reorder`, `Missing reference picture` | verworfen |
| 4 | 20 / 2 | null | sauberes Bild; Nutzerfeedback: "lief echt ganz gut ... Latenz etwas hoch ... keine Artefakte diesmal" | stabilste Videooption |
| 5 | 20 / 2 | ALSA | ALSA/JACK-Backend lief, aber kein Ton und keine JACK-Verbindung; siehe Audioabschnitt | Audio ungeloest |
| 6 | 30 / 3 | null | kein CarPlay sichtbar; Helper gab mit 3 Frame-Threads bei den ersten Frames keine Outputs aus | verworfen |
| 7 | 25 / 2 | null | Nutzerfeedback: wieder Artefakte und stockende Animationen; Trace: bis 17 Frames Rueckstau | verworfen |
| 8 | 20 / 2 | null | Bild und Eingabe funktionierten; sauberer Screenshot; 3528 nicht-Config-Inputs, 3525 Outputs in 218 s | einzige brauchbare Videooption; nicht fluessig |

Die Messungen stammen aus `SWOMX_TRACE=1` im Daemon. "Rueckstau" ist die
Differenz zwischen nicht-Config-Inputs und Outputs im Shim. Die
"Order-Latenz" ordnet den n-ten Input dem n-ten Output zu; sie ist eine
Schaetzung der Decoder-/Shim-Latenz und keine gemessene Display- oder
End-to-End-Latenz. Die Trace-Werte sind deshalb nur als relative
Vergleichswerte zu lesen.

| Lauf | Inputs (ohne Config) | Outputs | Span | max. Rueckstau | Order-Latenz p50 / p95 | Output-Gaps > 0,5 s |
|---|---|---|---|---|---|---|
| 2 (30/2) | 854 | 836 | 40,9 s | 19 | 437 / 899 ms | 1 |
| 4 (20/2) | 1389 | 1388 | 150,2 s | 11 | 74 / 386 ms | 17 |
| 7 (25/2) | 735 | 731 | 37,5 s | 17 | 96 / 520 ms | 0 |
| 8 (20/2) | 3528 | 3525 | 218,2 s | 15 | 63 / 202 ms | 2 |

Die langen Output-Gaps in Lauf 4 (bis 53,3 s) waren Phasen mit pausierter
Wiedergabe/HMI-Umstellung und keine Decoderhaenger. Die grossen Gaps in den
Tracen korrelieren ueberwiegend mit Phasen ohne Eingaben; sie sind nicht als
Beweis fuer einen Decoder-Stall zu werten. Der belastbare Befund ist der
Rueckstau waehrend der Bedienung und das Nutzerfeedback zu 25/1/3 Threads.

Beobachtete Referenzfehler:

- 1 Thread: `[h264 @ ...] reference picture missing during reorder` und
  `Missing reference picture, default is 2`; die Screenshots zeigten
  grossflaechige Block- und Textartefakte. Dieser Modus wurde verworfen.
- 25 fps/2 Threads: waehrend des Laufs traten beim Nutzer erneut Artefakte und
  stockende Animationen auf. Der Helper zeigte im Umfeld der letzten Laeufe
  ebenfalls Referenzmeldungen. Diese Konfiguration ist nicht freizugeben.
- 30 fps/3 Threads: Der Helfer meldete `threads=3`, gab aber mit den ersten
  CarPlay-Frames keine Outputs aus. Das HMI zeigte kein Bild. Frame-Threading
  mit drei Threads ist in dieser Form nicht einsetzbar.

## Audio

Nur Lauf 5 hatte `--audio-backend alsa --audio-main dev_a4a` aktiv. Der Daemon
meldete `audio: backend=3 started` und registrierte die JACK-Ports
`J_a4aP.*:out_000/out_001`, `J_a4a_mixP.*:out_000/out_001` sowie
`J_micC.*:in_000/in_001`. Trotzdem kam kein Ton an.

### Direkter Evo-Aufruf

Der erste Live-Aufruf nutzte die bisherige Bridge mit `m.addr = 0`
(`F4.01.107, op 6, len 5, source 0x001e, edsp 0x1a, handle 0x7a31`). Es kam
keine F4-Antwort und es entstand keine JACK-Verbindung.

Der Grund war die Zieladresse im vMOST-Header. Echte vmostcpp-Proxies setzen
`addr` auf die Geraeteadresse des Ziel-FBlocks. Fuer F4-Meldungen ist
`0xffff` (Broadcast) der erste funktionierende Wert. Zusaetzlich muss die
Bridge F4.01 als Schatten registrieren, sonst sieht sie die Antworten nicht.
Ein lokaler Diagnose-Build mit `addr=0xffff` und Schatten fuer F4.01/F4.02
erhielt sofort Antworten:

```
F4.01.107 reply op=0x09(ErrorAck) len=4 data=[33 7a 09 01] handle=0x7a33 error=0x09
F4.01.107 reply op=0x09(ErrorAck) len=4 data=[34 7a 09 01] handle=0x7a34 error=0x09
```

Die erste Zeile gehoert zu Quelle 30 (`edsp 0x1a`), die zweite zu Quelle 31
(`edsp 0x1c`). Die Payload-Struktur der ErrorAck ist
`[handle u16 LE][error u8][info u8]`; `info=0x01` ist ein zusaetzliches Byte,
kein Teil des Fehlercodes. Der Fehlercode 0x09 kann im AudioRoutingManager
aus zwei Stellen kommen: `hasSource(source)==false` (statisch bei 0x41278)
oder ein eDSP-Mismatch im I2C-ResultAck (statisch bei 0x40650).

### Legacy-Diagnose ohne Allokation

Zur Unterscheidung wurde im laufenden 20-fps/2-Betrieb ein Legacy-Aufruf
`PhysicalAllocate` gesendet: F4.01, fkt 0x0100, op 6, len 4,
`[handle 0x7a35][source 0x001e]`, ebenfalls mit `addr=0xffff`. Antwort:

```
F4.01.100 reply op=0x09(ErrorAck) len=4 data=[35 7a 09 01] handle=0x7a35 error=0x09
```

Nach der vorlaeufigen Codezuordnung bedeutet 0x02 Quelle bekannt und JACK
verbunden, 0x09 Quelle fehlt, 0x03 JACK nicht verbunden. Der Wert 0x09 im
Legacy-Test spricht daher dafuer, dass Quelle 30 im AudioRoutingManager nicht
registriert ist; der Evo-Fehler ist in diesem Fall bereits die Folge der
fehlenden Quellenregistrierung und nicht erst ein I2C-/eDSP-Problem.

Der F4.02-Schatten lieferte waehrenddessen fremde `ResultAck`-Meldungen mit
unabhaengigen Handles; daraus laesst sich fuer unsere Quelle kein Erfolg
ableiten. Eine JACK-Verbindung von `J_a4aP` auf `system:playback_*` wurde in
keinem Audioversuch beobachtet.

### Einordnung

- Der direkte Evo-Aufruf ist so kein Audio-Weg. Die fehlende Registrierung
  der A4A-Quelle im AudioRoutingManager passt zur Beobachtung aus Issue #1,
  dass `vmostFblockRegister`/die Quellenregistrierung zur Bootzeit bzw. in
  einer bestimmten Reihenfolge erfolgen muss. Ein einfacher F4-Aufruf aus
  einem spaet gestarteten Prozess reicht nicht.
- Der AudioProcess-/HMI-A4A-Fokusweg (DSI) ist weiterhin nicht gebaut. Die
  frueheren statischen Befunde dazu bleiben gueltig; neu ist, dass der
  direkte F4-Weg live nicht ausreicht.
- Die Issue-#1-Vorschlaege bleiben relevant: A2DP-Loopback ueber das
  OEM-BT-Radio als Fallback sowie eine D-Bus- oder DSI-basierte
  Quellenregistrierung. Beides wurde nicht getestet.
- Da kein Ton anlag, wurden Lautstaerkeknopf, L/R-Reihenfolge und die
  tatsaechliche iPhone-Quellrate (44,1 versus 48 kHz) in diesem Lauf nicht
  geprueft. Die offline bekannte 48k->44,1-Linearkonvertierung ist damit
  weiterhin ein offener Qualitaetspunkt.

## Zustand nach dem Test

- Kein HU-Reboot waehrend der ca. 45 Minuten: die Uptime lief von 1030,83 s
  auf 3754,64 s weiter.
- Kein Flash, kein Tausch von Komponenten, kein `vmost-mode auto`, keine
  manuellen `jack_connect`-Verbindungen.
- Test-Plugin entfernt, HMI-Dienst wieder aktiv, ceconn aktiv,
  usb0-Firewall-Regeln entfernt. `/tmp/carplay130-sw` bleibt bis zum naechsten
  Reboot liegen.
- Der Test hat die aktive Wissensbasis im Workspace nicht geloescht oder
  ersetzt; Rohlogs und Screenshots liegen lokal im Job-Evidenzordner
  `automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2027-01-01-real-carplay-live/`.

## Offene Punkte

1. Videofluessigkeit: 20 fps/2 Threads ist die einzige brauchbare Einstellung,
   aber nicht fluessig. Fuer 25 oder 30 fps braucht der Decoder mehr
   Durchsatz (oder einen anderen Video-Pfad). 3 Frame-Threads sind mit dem
   aktuellen Helfer nicht einsetzbar; 1 Thread ist fehlerhaft.
2. Audio: Quelle 30/31 im AudioRoutingManager registrieren oder den
   AudioProcess-/DSI-Fokusweg gehen; alternativ die Issue-#1-Umwege pruefen.
   Direkter F4-Evo ist mit `addr=0xffff` zwar adressierbar, aber ohne
   Quellenregistrierung wirkungslos.
3. Die diagnostische Aenderung (`addr=0xffff` fuer F4, F4-Schatten) ist noch
   nicht in den kanonischen `tools/vmost_bridge.c` uebernommen. Der
   Diagnose-Build mit Legacy-Test lag nur lokal. Vor einer Uebernahme sollten
   die Hosttests (26/26) und die Offline-Modelle auf die neue Adresse
   angepasst und erneut ausgefuehrt werden.
4. Die Display-/End-to-End-Latenz ist nicht gemessen; die Trace-Zahlen sind
   nur Decoder-/Shim-Naeherungen.
5. Der Erfolg ist nur mit `rhmi_proxy` und `vmost_bridge` gegeben; diese
   muessen fuer eine dauerhafte Installation erhalten bleiben. Das Testsystem
   ist weiterhin `/tmp`-basiert und nicht persistent.
