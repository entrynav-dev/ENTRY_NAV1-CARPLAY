# Korrektur: Testclip-Evidenz am 26er (2026-12-30)

## Kurzfassung

Die fruehere Aussage, der Testclip sei auf der HU "nicht sichtbar" gewesen
und die fehlende HMI-/Layer-Anbindung sei die Ursache, ist so **nicht
belegt**. Alle Display- und Testclip-Versuche fanden statt, waehrend
Display/Backlight nach dem Flash aus war. Das Display kam erst um 02:20:34
zurueck; danach wurde kein Testclip- oder CarPlay-Lauf mehr gemacht. Die
Sichtbarkeit des Testclips bei funktionierendem Display ist damit offen,
nicht widerlegt.

## Was belegt ist

- Der NEON-freie Payload besteht ACP: Chip-Version `0x03`, Protokoll 2.0,
  Zertifikat 908 Bytes (`logs/stage4-probe-i2c-acp-newpayload-20261230-014850.log`).
- Der Lauf um 01:38 scheiterte **nachweisbar** an unvollstaendigen
  H.264-Caps. GStreamer brach vor dem Preroll ab:
  `Output caps are unfixed` / `pipeline doesn't want to preroll`.
  Der Payload wurde trotzdem mit Exitcode 0 beendet; das Probe-Skript
  meldete deshalb `probe summary: all passed`
  (`logs/stage4-probe-display-20261230-013838.log`,
  `evidence/2026-12-30-probe-display.json`).
- Der Abschlussbericht haelt fest, dass der Testclip nach dem Caps-/
  Blocksize-Fix bis EOS durchlief. Ein gespeichertes GStreamer-stderr zu
  diesem spaeteren Lauf liegt nicht vor. Die Ausgabe
  `display: 304 pictures ... shown` zaehlt die vom Payload **gesendeten**
  Frames, nicht die decodierten oder sichtbaren Bilder: Im 01:38-Lauf
  waren es 304 gesendete Frames, obwohl GStreamer nach drei Sekunden mit
  `no picture` abbrach.
- Display/Backlight war ab dem Flash aus. Der Nutzer bestaetigte das
  Wiedereinschalten unmittelbar nach dem Cleanup um 02:20:34
  (`logs/flash-cleanup-20261230-022034.log`; vom Nutzer bestaetigt).

## Was nicht belegt ist

- "Kein Bild auf der HU sichtbar" bei eingeschaltetem Display.
- "Auch nicht mit gestoppter HMI oder `nv_omx_videosink`": dazu gibt es
  keine gespeicherten Logs oder Screenshots waehrend einer Wiedergabe;
  die Versuche lagen ebenfalls in der Dunkelphase.
- "Ursache ist die fehlende HMI-/Layer-Anbindung (`EntryCarPlayDW`)".
  Das ist eine Hypothese. `EntryCarPlayDW` aus dem Upstream ist ein
  EntryNav2-/EntryEvo-HMI-Plugin. Das im Projekt gepruefte
  EntryNav1-Plugin aus `entrynav-ccap` hat eine unpassende ABI und darf
  nicht geladen werden.

Die Screenshots `evidence/2026-12-30-lm-screen-converted.png` (01:57) und
`evidence/2026-12-30-xroot.png` (02:15) zeigen die reduzierte
iDrive-Oberflaeche der HMI. Sie entstanden in der Dunkelphase und belegen
nicht, dass keine Videoebene gerendert wurde: LayerManager- und
X-Screenshots erfassen nur die jeweilige Ebene, keine separate
Hardware-/EGL-Videoebene.

## Zeitleiste

| Zeit | Vorgang |
|---|---|
| 01:08-01:34 | EVFS-Flash, 7.403 Bloecke, Reset |
| 01:35-01:41 | Finalize; Display bleibt dunkel |
| 01:38 | Display-Probe mit altem Payload/alten Caps: GStreamer-Fehler, Exit 0 |
| 01:48 | ACP mit NEON-freiem Payload: erfolgreich |
| 01:57, 02:15 | LM-/X-Screenshots: nur HMI-Ebene, reduziertes Menue |
| 02:20:34 | Cleanup (`flash mode off`, `28 00`, `85 01`); Display sofort wieder an |
| 02:23 | Abschlussbericht committet; Displaytests waren bereits vorbei |
| 02:25-02:38 | Menue-Restore (Coding) |

## QEMU: was dort geht und was nicht

- **Windows-11-QEMU-VM (Server):** Dort laeuft der Windows-Installer
  (CMD, Demo-/Nicht-Demo-Server, FLIC-Prep). CarPlay selbst laeuft dort
  nicht: keine EntryNav1-Hardware, kein Apple-Auth-Chip, kein iDrive-Display,
  keine USB-/iAP2-Kette. Die VM testet den Installer, nicht das Fahrzeug.
- **`qemu-arm-static`:** Der Payload startet, meldet `800x480 at 30 fps`,
  scheitert dann an fehlendem `/dev/i2c-0`; ohne iPhone und ohne
  `/dev/nvhost-ctrl`/X11/EGL/OMX gibt es kein CarPlay-Bild
  (`reports/EMULATOR-AND-QEMU-TESTS-2026-12-26.md`).
- **`research/carplay-display-2026-12-25/qemu`:** LayerManager-/Xvfb-
  Forschung, kein CarPlay-Bildtest.
- **Mathis-MINI-QEMU-Harness:** USB/NCM-Tests, Endpunkt `iAP2 identification
  and MFi absent`, kein Video.

Es gibt also keine vorhandene QEMU-Umgebung, in der CarPlay laeuft oder die
Sichtbarkeit des Testclips geprueft werden koennte. Dafuer braucht es die
echte EntryNav1 mit Display, Apple-Auth-Chip und - fuer echte CarPlay-
Projection - ein iPhone mit Lightning-Kabel. Ein vollstaendiger Tegra-/OMX-/
Display-Emulator waere ein eigenes grosses Projekt.

## Was fuer den naechsten Test gebraucht wird

Fuer den Testclip (ohne CarPlay-Installation, ohne iPhone):

- der 26er im aktuellen stabilen Zustand mit eingeschaltetem Display
  (Switch `04 86`, Root-SSH, HMI aktiv),
- der NEON-freie Payload `1a48c6c0...` und `prova-schermo.h264` im
  `/tmp`-Teststand,
- eine Person, die auf das Display schaut; zusaetzlich GStreamer-stderr
  und waehrend der Wiedergabe `xwininfo -root -tree` bzw. ein Screenshot.

Ablauf: 10-Sekunden-Lauf `--show`; im Probe-Skript ist der GStreamer-Fehler
jetzt ein Fehlschlag (siehe unten). Sichtbarer Clip = Display-Gate bestanden.
Kein Clip = Decoder/Sink/Fenster-Stacking debuggen; dabei HMI kontrolliert
anhalten und andere Sinks testen. Erst danach iPhone-Test mit `--display`.

Fuer echte CarPlay-Projektion zusaetzlich:

- iPhone mit Lightning-Anschluss, entsperrt, "Vertrauen" bestaetigt;
  USB-Buchse in der Armlehne,
- danach die HMI-Menue-/Lebenszyklus-Integration fuer EntryNav1. Das
  Upstream-`EntryCarPlayDW` ist EntryNav2; das bekannte EntryNav1-Plugin
  ist ungeprueft/ABI-inkompatibel. Fuer einen ersten Sichtbarkeitstest ist
  es nicht noetig; fuer eine taegliche Installation schon.
- Optional ein EntryNav1-Bench mit Display, um den 26er zu schonen.

## Korrektur im Probe-Skript

`scripts/entrynav1_carplay_probe.py` wertet beim Display-Gate jetzt
zusaetzlich das GStreamer-stderr aus. Marker wie `Output caps are unfixed`,
`pipeline doesn't want to preroll` oder `does not take pictures any more`
lassen das Gate fehlschlagen, auch wenn `en1_carplay` selbst Exit 0 liefert.
Die visuelle Bestaetigung bleibt erforderlich; `--non-interactive` ersetzt
sie nicht.

## Nachtrag 2026-12-30, 14:38-15:25 CET: Testclip bei eingeschaltetem Display

Der Testclip wurde am Nachmittag bei eingeschaltetem Display und aktivem
iDrive-Menue erneut getestet. Ergebnis: Der OMX-/GStreamer-Pfad dekodiert den
Clip (304 Bilder, PREROLLED/PLAYING/EOS), aber das Bild wird **nicht
sichtbar**. Mit gestoppter HMI bleibt das Display schwarz (Backlight an);
der X-Root ist schwarz. Auch `nv_omx_overlaysink` und ein eigenes
EGL-/X11-Rotfenster bleiben unsichtbar. Damit ist die Aussage "Sichtbarkeit
offen" praezisiert: Der Decoder funktioniert, die sichtbare Ausgabe ist der
Blocker. Details:
[CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md).
