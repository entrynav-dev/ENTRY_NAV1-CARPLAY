# Bester Live-Lauf 2027-01-02: Audio, Lautstaerke, Bild und Eingabe

Fahrzeug: eigener BMW F31 LCI 316d (2018), HU_ENTRYNAV, Software
130.026.001, 800x480, Root-SSH. Kein Flashen, kein HU-Tausch, keine
MMI-Box. Lauf am 2027-01-02 zwischen 02:07:45 und 02:11:44 CET.

## Ergebnis

Dies ist der mit Abstand beste bisherige Versuch. Erstmals sind alle vier
Kernfunktionen gleichzeitig live belegt:

- **Audio** war hoerbar.
- Die **Lautstaerke** hat auf den Drehregler reagiert.
- Das **CarPlay-Bild** wurde aktualisiert und reagierte auf den
  iDrive-Controller; Apples Musik-App wechselte die Auswahl und zeigte
  laufend den Fortschritt des Titels.
- Der **Software-H.264-Decoder** lief mit 858 gezaehlten Frames.

Der Nutzer bewertete Fluessigkeit und Latenz als "nicht komplett" fluessig,
aber deutlich besser als alle vorherigen Versuche. Die Referenz fuer weitere
Latenz- und Durchsatzarbeit ist damit dieser Lauf, nicht die frueheren
Einzelversuche.

## Konfiguration

- Daemon: `entrynav_carplayd_entrynav.alloc4m` (maxFPS-Patch), 15 fps,
  2 Decoder-Threads, `--audio-backend alsa`, `--audio-main dev_a4a`,
  `--audio-alt null`, `--audio-mic dev_mic`, `--vmost-mode none`.
- Video-/Audio-Route: AuxIn-Ersatz `auxin24c` an FBlock `0x24` Instanz
  `0x0C`, CM Build `0x0100`, F4 CreateConnection, SourceActivity,
  F4 PhysicalAllocateEvo; AudioRoutingManager verbindet JACK selbst.
- Eingabe: RHMI-Proxy zwischen Plugin und Daemon plus dauerhaft laufender
  `vmost_bridge_be`, der die physischen E5-Controllerereignisse in die
  RHMI-FIFO schreibt. Die frueheren Laeufe ohne diese Kette hatten zwar
  ein sichtbares Bild, aber keine nachweisbare Menue-Interaktion.
- HMI: `EntryNavCarPlay` mit `CarPlay.xml`; Plugin wird beim HMI-Start
  geladen. `systemctl`-Zustand und Rueckbau sind unten beschrieben.

## Belege

### Audio und Route

- CM `BuildHighSyncConnection` (`fkt 0x0053`) wurde mit Handle `0xA5D0`
  fuer `0x0100` angenommen: ResultAck `op=0x0D`; Tabelle danach
  `0x0084/0x0085` status 2 und `0x0100` status 0.
- F4 CreateConnection lieferte echte Kanaele **`f0 f1 f2 f3`** (die
  Kanal-IDs wechseln pro Sitzung; im Lauf 20:30 waren es `3c 3d 3e 3f`).
  Der Ersatz reichte sie an den CM weiter.
- SourceActivity 2 fuehrte zu F4 PhysicalAllocateEvo; SourceActivity 0/1
  zu PhysicalDeallocate. Der Helper verarbeitete waehrend des Fensters
  auch einen Wechsel 2 -> 1 -> 2 (Pause/Fortsetzen).
- AudioRoutingManager: `Allocate Source: A4A_1_Ent_MultiMedia`,
  `Current audio source = [EAudioSource] 55`; JACK-Graph:
  `J_a4aP.<pid>.0:out_000 -> system:playback_2`,
  `J_a4aP.<pid>.0:out_001 -> system:playback_1`.
- JACK-Verbindungen waren direkt nach dem ersten Evo vorhanden; der
  manuelle Evo-Fallback wurde nicht gebraucht.

### Bild und Eingabe

Sechs X-Root-Screenshots (`xgrab`, 800x480) wurden aufgenommen: vor dem
Routenbau, direkt danach und spaet im Fenster. Vor jedem zweiten Bild jeder
Phase wurden drei Controller-Rechts-Ereignisse ueber die RHMI-FIFO
gesendet.

| Phase | Bild-Paar | Geaenderte Pixel | Anteil |
|---|---|---:|---:|
| vor Route | `pre-0` -> `pre-1` | 28.440 von 384.000 | 7,4 % |
| nach Route | `post-0` -> `post-1` | 39.124 von 384.000 | 10,2 % |
| spaet | `late-0` -> `late-1` | 141.040 von 384.000 | 36,7 % |

Inhaltlich:

- `pre-0`: Apple Music "Start" ausgewaehlt; `pre-1`: "Corpus Delicti"
  ausgewaehlt (Controller-Eingabe kam an).
- `post-0`: Now Playing, Titel "Schneewittchen", Fortschritt 0:05;
  `post-1`: gleicher Titel, Fortschritt 0:08 (Bild und Audio liefen).
- `late-0`: CarPlay-Home-Seite 1; `late-1`: Home-Seite 2 (weiterer
  Controller-Wechsel).

Die Screenshots zeigen in den Uebergaengen teilweise X-Scan-Artefakte
(Streifen), weil `xgrab` die laufende GL-Oberflaeche waehrend eines
Wechsels liest. Das ist kein Beleg fuer sichtbare Artefakte am Display.

- Decoder: `swomx: frames 300`, `swomx: frames 600`, am Ende
  `worker stopped, frames=858`.
- Pairing: Der Trust-Dialog musste in diesem Lauf noch bestaetigt werden,
  weil das vorherige Pairing durch den HU-Neustart verloren war. Danach
  wurde der Lockdown-Zustand unter `/tmp/carplay130-sw/state/lockdown`
  gespeichert (9 Dateien). Der naechste Lauf sollte ohne Trust-Dialog
  starten, solange die HU nicht neu bootet.

## Rückbau

Automatisch und verifiziert: HMI aktiv, ceconn aktiv,
`mm_auxin_usb12.service` aktiv mit beiden Stock-Prozessen (`-i 12`, `-i 13`),
Plugin-Verzeichnis entfernt, keine Testprozesse (Daemon, Helper, Bridge,
Proxy, Watchdogs) mehr. Die CM-Tabelle war nach dem Rueckbau wieder
`0x0084/0x0085` plus der inaktive Basiseintrag `0xC7`.

## Offene Beobachtungen

- Der CM-Tabelleneintrag `0x0100` war direkt nach dem Build vorhanden,
  nach dem Hoerfenster aber durch `0xC7` status 0 ersetzt. Der Helper
  hatte bis zum geordneten Cleanup keine DeAllocate-/RemoveConnection-
  Nachricht verarbeitet; HMI zeigte weiter `[EAudioSource] 55` und die
  JACK-Ports blieben verbunden. Die Bedeutung dieses Tabellenwechsels ist
  ungeklaert und soll vor einer Installer-Freigabe geklaert werden.
- Der CM-Build lieferte zwei ResultAcks (`[a5 d0]` und `[f0 f5]`). Die
  zweite Antwort ist vermutlich ein weiterer Listener; ungeklaert.
- Fluessigkeit und Latenz sind noch nicht optimal. Die 15-fps-Grenze,
  2 Decoder-Threads, ALSA/JACK-Last und die Bildausgabe konkurrieren um
  CPU. Naechste Kandidaten: 20 fps/2 Threads, 20 fps/1 Thread mit
  Low-Delay-Flag, Messung der Eingabe-zu-Bild-Latenz und Vermeidung der
  frueheren ALSA-Bildartefakte.
- Die Auto-Connect-Option ist im HMI-XML vorhanden (Action 201), aber
  nicht als klarer, zustandsanzeigender Schalter gestaltet. Das Menue
  soll intuitiver werden; Details in der Menue-Notiz.

## Evidenz

Lokal, nicht im oeffentlichen Repo:
`automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2027-01-02-real-carplay-live/run14-video-input-020745/`
mit `pre-*.ppm/png`, `post-*.ppm/png`, `late-*.ppm/png`,
`video-motion.json`, `rhmi-proxy.log`, `rhmi-bridge.log`,
`auxin24c.log`, `dlt-auxin.log`, `summary.json`.
