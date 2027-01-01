# 26er CarPlay 130.026.001: H.264-High-Profile-Blocker (2026-12-30)

> **Nachtrag 2026-12-31:** Der hier belegte Stock-TVMR-Blocker ist durch
> einen Software-H.264-Decoder (`h264sb`) plus OMX-Shim (`libnvomx.so`)
> umgangen. Auf der HU wurden damit 60/60 High-Profile-Frames mit echtem
> Bildinhalt decodiert; der echte 130er-Daemon laedt den Shim und startet
> den Helfer. Der echte iPhone-/HMI-Anzeigelauf steht noch aus. Siehe
> [CAR26-CARPLAY-130-SWDECODE-2026-12-31.md](CAR26-CARPLAY-130-SWDECODE-2026-12-31.md).

Fahrzeug: eigener BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, CAFD 00000DED_003_015_041, 800x480, Root-SSH, HMI aktiv.
iPhone: 15 Pro, iOS 27.2.1. Testzeitraum: 2026-12-30, ca. 21:00-22:30 UTC.
Alle Tests liefen aus `/tmp`; kein Flash, keine dauerhafte Installation.

## 1. Ergebnis

**Der Stock-TVMR-/libnvomx-H.264-Pfad der 26er-HU kann den CarPlay-Bildstrom
nicht decodieren.** Fuer den echten iPhone-Strom liefert er nur schwarze
NV12-Frames (Y=0, UV=127). Der schwarze Bildschirm ist kein iPhone-,
Pairing-, AirPlay-, RTSP-, HMI-, Layer- oder Buffer-Problem.

Belegt ist:

- Der iPhone-CarPlay-Strom ist **H.264 High Profile 3.1**. Direkt aus dem
  gesicherten Keyframe geparst: `profile_idc=100`, `level_idc=31`,
  `entropy_coding_mode_flag=1` (CABAC), `transform_8x8_mode_flag=1`,
  8 Bit, 4:2:0 (`carplay_sps_pps_parse.txt`).
- Apple verlangt fuer CarPlay-Displays H.264-Hardwaredecoding mit
  **High Profile 3.1** und Full-range-Flag (WWDC 2016, Session 722,
  Folie 53).
- Genau dieser 6.085-Byte-Keyframe decodiert mit ffmpeg zu einem echten
  800x480-CarPlay-Bild (Homescreen-Hintergrund und fuenf Seitenpunkte).
  Derselbe Strom ergibt ueber `nv_omx_h264dec`/TVMR einen schwarzen
  576.000-Byte-I420-Frame.
- Der 26er-TVMR-Pfad decodiert **Baseline** und **Main/CAVLC** mit echten
  Bilddaten. **Main/CABAC**, **High/CAVLC+8x8** und **High/CABAC+8x8**
  bleiben schwarz. CarPlay benoetigt CABAC und 8x8.

Damit ist die Decoder-Grenze die Ursache. Ein weiterer Test desselben
iPhone-Stroms ueber den Stock-TVMR-Pfad ist nicht sinnvoll: Das Ergebnis
ist bereits mehrfach reproduziert.

## 2. Was funktioniert

- USB/NCM, Lockdown-Pairing, iAP2/MFi-Authentifizierung und
  `CarPlayStartSession` funktionieren.
- Der verschluesselte AirPlay-/HAP-Handshake ist abgeschlossen. RTSP
  `/info`, `SETUP`, `RECORD`, der Display-Stream-SETUP (Typ 110), die
  Screen-Data-TCP-Verbindungen und der H.264-Empfang laufen.
- Der 130er-HMI-Plugin startet die CarPlay-App per RHMI. Menueeintrag,
  Launch und App-Start funktionieren; der schwarze App-Screen kommt von
  den schwarzen Videoframes.
- Der iPhone liefert vollstaendige H.264-Zugriffseinheiten. Der
  gesicherte 6.085-Byte-Keyframe besteht aus SPS (20 Byte), PPS
  (4 Byte), IDR-Slice (6.043 Byte) und AUD (2 Byte).
- Die OMX-ABI-Fixes (v2) und der 4-MB-Output-Buffer-Fix (v3) beseitigen
  die frueheren Start- und Bufferfehler. Frames werden an den Daemon
  ausgeliefert (`nFilledLen=576000`), sind aber schwarz.

Die sichtbare Wirkung des HMI-Plugins mit einem funktionierenden Decoder
ist nicht direkt getestet: Es gab auf der HU nie einen decodierten
CarPlay-Frame. Die Kette bis zur Frame-Ausgabe ist jedoch funktionsfaehig
und nicht der Ursprung des schwarzen Bildes.

## 3. Messmatrix: was der 26er-Decoder daraus macht

Testaufbau: Die Testclips wurden mit ffmpeg/libx264 erzeugt (800x480,
30 fps, 60 Frames, Level 3.1, keine B-Frames). `gst-launch-0.10` fuehrte
`fdsrc ! video/x-h264,stream-format=byte-stream,alignment=au ! nv_omx_h264dec
! video/x-raw-yuv,format=(fourcc)I420 ! filesink` aus. Ein eigener
`read_frames`-Helfer las nach fuenf verworfenen Frames exakt zwei
576.000-Byte-Frames. `GST_RC=141` in den Logs ist das erwartete SIGPIPE
des Helfers nach zwei Frames, kein Decoderfehler.

| Teststrom | SPS | Tools | Ergebnis im TVMR-Pfad | Y-Mittel der zwei Frames |
|---|---|---|---|---|
| iPhone-CarPlay-IDR | High, `profile_idc=100`, Level 3.1 | CABAC, 8x8 | schwarz | 0.0 / 0.0 |
| `gen_baseline` | Constrained Baseline | CAVLC, kein 8x8 | echtes Bild | 125.72 / 125.73 |
| `gen_main_cavlc` | Main, `profile_idc=77` | CAVLC, kein 8x8 | echtes Bild | 125.59 / 125.59 |
| `gen_main_cabac_no8x8` | Main, `profile_idc=77` | CABAC, kein 8x8 | schwarz | 0.0 / 0.0 |
| `gen_high_cavlc_8x8` | High, `profile_idc=100` | CAVLC, 8x8 | schwarz | 0.0 / 0.0 |
| `gen_high` | High, `profile_idc=100` | CABAC, 8x8 | schwarz | 0.0 / 0.0 |

Alle schwarzen Ausgaben haben Y=0, U=V=127 und enthalten 576.000 Byte.
Die Baseline- und Main/CAVLC-Ausgaben enthalten in allen 384.000
Y-Pixeln Bilddaten. Zusaetzlich wurde ein High-Clip mit CAVLC und 8x8
getestet; er bleibt schwarz. Die CarPlay-Streambeschreibung verlangt
CABAC und 8x8; die direkte PPS-Analyse des iPhone-Frames bestaetigt
beides.

Der Y-Wert allein unterscheidet nicht zwischen "dunkles UI" und
"schwarz": Bei den fehlerhaften Faellen ist der gesamte Frame exakt Null
(Y=0, UV=127), also ein initialisierter, leerer I420-Puffer und kein
dunkles CarPlay-Bild.

### 3.1 iPhone-Stream direkt und ueber zwei Wege

- Der im Daemon gespeicherte 6.085-Byte-Keyframe liefert mit ffmpeg ein
  echtes 800x480-Bild (siehe `carplay_reference_frame.png`).
- Der OMX-Output desselben Frames ist komplett schwarz; drei
  Aufnahmezeitpunkte (ca. 0,5 s, 2 s und 5 s) liefern jeweils denselben
  Input- und Output-Hash.
- Dieselbe 6.085-Byte-Zugriffseinheit ueber die GStreamer-Referenz
  `nv_omx_h264dec ! video/x-raw-yuv,format=(fourcc)I420` ergibt
  ebenfalls 576.000 Byte mit Y=0 (Log `gst_out.log`). Der Fehler sitzt
  also in `libnvomx`/TVMR, nicht im Daemon-Wrapper.
- HMI an/aus und `DISPLAY` gesetzt/nicht gesetzt aendern daran nichts.
  Die Anzeige-/Layer-Kette ist nicht die Ursache.

### 3.2 Was die GStreamer-Referenz zeigt

Bei Baseline- und Main/CAVLC-Testclips liefert derselbe
`nv_omx_h264dec`-Pfad mit System-Memory-Readback echte Bilder. Das
schliesst einen generell defekten Readback oder eine falsche
Framegroesse aus. Der Decoder kann also Bilder ausgeben, aber nicht mit
den fuer CarPlay noetigen Werkzeugen.

## 4. Buffer- und ABI-Fixes: erreicht, aber nicht die Endursache

Der Weg bis zur reproduzierbaren Frame-Ausgabe bestand aus drei
Korrekturen:

1. **OMX-Portdefinition**: Der Daemon nutzte 176 Byte, die alte
   26er-`libnvomx` erwartet 96 Byte. Sechs `mov r3,#176`-Stellen wurden
   auf `#96` geaendert: VAs `0x1dbdc`, `0x1fe3c`, `0x1fedc`, `0x1ff78`,
   `0x20014`, `0x20090`.
2. **Input-Buffer-Clamp**: Port 0 meldet `nBufferCountMin=10`; der
   Daemon begrenzte auf 8. `0x1fe90`/`0x1fe94` wurden von 8 auf 10
   geaendert.
3. **Output-AllocateBuffer**: Der Output-Port meldet
   `nBufferSize=38.016`. Ein groesseres `SetParameter` liefert zwar
   `rc=0`, wird von der alten Bibliothek aber ignoriert. Dagegen
   akzeptiert `OMX_AllocateBuffer` groessere Puffer. Der v3-Patch an VA
   `0x200cc` springt in eine Code-Cave bei `0x4a598`, setzt
   `r3=0x00400000` und springt nach `0x200d0` zurueck. Die Cave
   ueberschreibt die 12 Byte des `--video-shm`-Strings; der
   Tegra-Videopfad nutzt ihn nicht.

Die Binaries:

| Datei | SHA-256 |
|---|---|
| v2-Daemon (`entrynav_carplayd_entrynav`) | `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695` |
| v3-Daemon (`.alloc4m`) | `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26` |
| HMI-Plugin `libEntryNavCarPlay.so` | `4ea712edaf4d1f43e024f465e58b9522997663811417c6170752aacd8b5402ec` |

Die v3-Aenderung ist reproduzierbar in
[patch_130_daemon_alloc4m.py](../research/car26-carplay-130-patch-2026-12-30/patch_130_daemon_alloc4m.py).
Sie setzt den v2-Daemon voraus; Eingabe- und Ausgab-Hash werden
geprueft. Ein Test erzeugt byte-identisch den vorhandenen v3-Daemon.

Diese Fixes erklaeren den frueheren Fehler `video: backend unavailable
(rc=-4)` und den Bufferfehler. Sie erklaeren nicht das schwarze Bild:
Der v3-Daemon liefert 576.000-Byte-Frames, deren Inhalt vollstaendig
schwarz ist. Der Buffer ist also ausreichend gross, der Decoder fuellt
ihn aber mit Null-/Neutralwerten.

## 5. CarPlay-Anforderung und Profilaushandlung

Apple, WWDC 2016, Session 722, "Additional Display Requirements",
Folie 53:

> 24-bit color
> 30 Hz refresh rate (60 Hz recommended)
> Hardware support for H.264 video decoding
> - High Profile 3.1
> - Full range flag

Der iPhone-Stream erfuellt High Profile 3.1. Die zusaetzlichen
Stream-Eigenschaften (CABAC, 8x8-Transform, keine B-Bilder, ein Slice pro
Bild, Full Range BT.601) sind in der CarPlay-Streambeschreibung
dokumentiert und fuer CABAC/8x8 direkt im PPS des iPhone-Frames belegt.

In den gespeicherten HAP-`/info`-Daten bewirbt das iPhone unter anderem
`h.264Level5.1` und `hevc`. Ein Mechanismus, mit dem der Empfaenger den
Sender auf Baseline umstimmt, wurde nicht gefunden. Fuer CarPlay ist
High Profile 3.1 vorgeschrieben; ein Baseline-Downgrade waere keine
CarPlay-konforme Loesung. Die genaue Sicherheit, dass iOS einen solchen
Downgrade grundsaetzlich nie anbietet, ist nicht abschliessend belegt
(siehe Abschnitt 9).

## 6. Naechster technischer Weg

Die Projektvorgaben schliessen HU-Tausch und MMI-Box aus. Auf der
vorhandenen Hardware bleiben daher zwei technische Ansaetze:

1. **Softwaredecoder auf der HU**: Ein H.264-High-Decoder muss CABAC,
   8x8 und Full Range koennen und die Frames in den vorhandenen
   ILM-/EGL-Pfad liefern. In den geprueften Standardpfaden der Stock-HU
   wurden keine passenden Software-Bibliotheken gefunden: kein `libavcodec`, kein
   `libopenh264`, kein Software-H.264-Plugin in GStreamer. Die CPU ist
   ein ARMv7 mit `vfpv3d16`, **ohne NEON** (2x Cortex-A9); ein
   Softwaredecoder dafuer ist nicht gebaut und nicht benchmarkt.
   Vor einer Integration muss ein Machbarkeitsbenchmark auf der HU
   zeigen, ob 800x480 High Profile 30 fps mit CABAC/8x8 ueberhaupt
   erreicht werden. Das ist der naechste konkrete Messpunkt.
2. **Andere Nvidia-TVMR-Firmware/libnvomx**: Eine 26er-Version, die
   CABAC/8x8 kann, wurde nicht gefunden. Die vorhandene Firmware und
   Bibliothek sind die getestete Stock-Version. Dieser Weg ist offen,
   aber ungeprueft.

Der Stock-TVMR-Pfad bleibt fuer CarPlay unbrauchbar, solange kein
Decoder mit diesen Werkzeugen dahinterliegt. Ein erneuter Test mit dem
iPhone liefert nur wieder Schwarz. Der HMI-Plugin sollte deaktiviert
bleiben, bis ein funktionierender Decoderpfad bereitsteht; sonst
verdeckt der schwarze App-Screen das iDrive-Menue.

## 7. Evidenz

Die evidenztragenden Dateien liegen in
[research/car26-carplay-130-h264-profile-2026-12-30](../research/car26-carplay-130-h264-profile-2026-12-30):

- [carplay_profile_comparison.png](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/carplay_profile_comparison.png) -
  links der mit ffmpeg decodierte iPhone-Frame, rechts der schwarze
  TVMR-Output desselben Frames.
- [carplay_reference_frame.png](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/carplay_reference_frame.png) -
  vollstaendiges 800x480-CarPlay-Bild aus dem 6.085-Byte-Keyframe.
- [carplay_idr_6085.h264](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/carplay_idr_6085.h264) -
  der gesicherte Zugriffsstrom.
- [carplay_sps_pps_parse.txt](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/carplay_sps_pps_parse.txt) -
  direkte SPS-/PPS-Auswertung.
- [gst-profile-tests.log](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst-profile-tests.log),
  [gst-profile-boundary.log](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst-profile-boundary.log) -
  Baseline/Main/High- und Profilgrenzen-Tests.
- [gst_out.log](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst_out.log) -
  GStreamer-Referenz mit dem iPhone-Keyframe.
- [software-decoder-check.log](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/software-decoder-check.log) -
  CPU-Merkmale, Speicher, vorhandene Decoder-Bibliotheken.
- [cleanup-final.log](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/cleanup-final.log) -
  Fahrzeugzustand nach dem Test.
- [captured-hashes.txt](../research/car26-carplay-130-h264-profile-2026-12-30/evidence/captured-hashes.txt) -
  Hashes der Rohdaten.

Die gesamten Rohdaten (unter anderem Scanner-Logs, alle drei
Capture-Zeitpunkte, Daemon- und RHMI-Logs, YUV-Dumps) liegen lokal unter
`automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-30-framecap/`.
HAP-/RTSP-Rohdaten mit Sitzungsdaten sind absichtlich nicht im Repo.

Reproduzierbare Hashes:

| Material | Groesse | SHA-256 |
|---|---|---|
| iPhone-IDR | 6.085 Byte | `085d5cb03cacc5755fa3390608160afcd891fa78d5e79cf368a1c11122b7d500` |
| OMX-Output (schwarz) | 576.000 Byte | `545658ed357663a7e813098b17d34d386433a03860d37a6bb8da01b014dd0e3a` |

Hinweis zur Evidenzkette: Eine erste 30.738-Byte-Aufnahme aus dem realen
Launch wurde vor dem Download versehentlich geloescht. Die belastbare
Beweiskette stuetzt sich auf die danach vollstaendig gesicherte
6.085-Byte-Aufnahme (dreifach identisch) und die unabhaengigen
Profilmessungen. Die im Puffer-Experiment mit 4 MB erzeugten Frames
waren ebenfalls schwarz; der Output-Buffer ist also nicht die Ursache.

## 8. Fahrzeugzustand nach dem Test

Stand nach dem letzten Cleanup und den Profiltests:

- HMI.service und ceconn.service: `active`. Kein
  `entrynav_carplayd`, kein `gst-launch`, kein `read_frames`.
- HMI-Plugin deaktiviert: `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`
  existiert nicht; das Verzeichnis wurde nach
  `/tmp/EntryNavCarPlay.disabled.1798669153` verschoben. Kein
  CarPlay-Menueeintrag mehr.
- ILM: 8 On-Screen-Layer (Stock-iDrive). Das Display zeigt wieder das
  normale iDrive-Menue.
- IPv6-Firewall: keine `usb0`-Regeln mehr (`NO_USB_INPUT`,
  `NO_USB_OUTPUT`).
- Keine Installation, kein Flash, `/aufs/kisu` unveraendert.
- `/tmp/carplay130-patched` mit Daemon, HMI-Plugin und Pairing-State
  bleibt bis zum naechsten Reboot bestehen. Danach ist auch ein erneutes
  iPhone-Trust/Pairing noetig. `/tmp` ist nicht persistent.

## 9. Nicht geklaert

- Die genaue Grenze innerhalb der H.264-Werkzeuge: CABAC allein
  (Main/CABAC ohne 8x8) scheitert; High/CAVLC+8x8 scheitert ebenfalls.
  Ob beim High-Fall das 8x8, die High-Profilkennung oder beides die
  Ursache ist, wurde nicht isoliert. Fuer CarPlay ist das ohne
  praktische Bedeutung, weil CABAC und 8x8 beide gefordert sind.
- Ob eine andere Nvidia-TVMR-Firmware/libnvomx fuer Tegra 2 CABAC/8x8
  unterstuetzt. Die Stock-Version tut es nachweislich nicht.
- Softwaredecoder-Leistung auf dem ARMv7 ohne NEON; nicht gebaut, nicht
  benchmarkt. Kein passender Software-H.264-Decoder war auf der HU
  vorhanden.
- Ob iOS in einem anderen USB-/CarPlay-Setup einen Baseline- oder
  Main-Stream senden wuerde. Fuer das vorliegende USB-Setup mit
  iPhone 15 Pro/iOS 27.2.1 wurde kein solcher Mechanismus gefunden und
  der gesendete Strom ist High@3.1.

## Quellen

- Apple WWDC 2016, Session 722, "Developing CarPlay Systems, Part 1",
  Folie 53, S. 53/185: "Hardware support for H.264 video decoding -
  High Profile 3.1 - Full range flag". PDF:
  https://devstreaming-cdn.apple.com/videos/wwdc/2016/722x2eefo3u2rp8k8qs/722/722_developing_carplay_systems_part_1.pdf?dl=1
- CarPlay-Videobeschreibung (externe, nicht-offizielle Notizen):
  "800x480, High profile, CABAC, 8x8 transform, no B pictures, one slice
  per picture. Full range colours, BT.601 matrix.":
  https://github.com/cluth17/window-ce-mips-carplay-starter/blob/main/docs/CARPLAY.md
- Eigene Messungen und Primaerdaten auf der 26er-HU, 2026-12-30;
  Details in der Evidenzliste oben.
