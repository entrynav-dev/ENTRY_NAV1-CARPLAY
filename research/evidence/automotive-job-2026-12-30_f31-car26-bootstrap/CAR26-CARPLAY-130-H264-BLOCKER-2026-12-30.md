# 26er CarPlay 130.026.001: H.264-Blocker - Job-Abschluss (2026-12-30)

Fahrzeug: eigener BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
800x480, Root-SSH. iPhone 15 Pro, iOS 27.2.1. Kein Flash, keine
Installation; alle Tests aus `/tmp`.

## Ergebnis

Der Stock-TVMR-/libnvomx-Pfad der 26er-HU decodiert den CarPlay-Strom
nicht. Fuer den echten iPhone-Strom liefert er schwarze NV12-Frames
(Y=0, UV=127), obwohl derselbe Keyframe mit ffmpeg ein echtes 800x480-
CarPlay-Bild ergibt. Das ist kein iPhone-, Pairing-, AirPlay-, RTSP-,
HMI-, Layer- oder Buffer-Problem.

Der iPhone-Strom ist H.264 High Profile 3.1. Direkt aus dem Keyframe
geparst: `profile_idc=100`, `level_idc=31`, CABAC=1, 8x8=1. Apple
verlangt fuer CarPlay H.264 High Profile 3.1 und Full Range
(WWDC 2016, Session 722, Folie 53).

Messmatrix des TVMR-Pfads (GStreamer nv_omx_h264dec, I420,
frame-genau gelesen):

| Teststrom | Tools | Ergebnis |
|---|---|---|
| Baseline | CAVLC, kein 8x8 | echtes Bild, Y-Mittel 125.72/125.73 |
| Main/CAVLC | CAVLC, kein 8x8 | echtes Bild, Y-Mittel 125.59/125.59 |
| Main/CABAC | CABAC, kein 8x8 | schwarz, Y=0, UV=127 |
| High/CAVLC+8x8 | CAVLC, 8x8 | schwarz, Y=0, UV=127 |
| High/CABAC+8x8 | CABAC, 8x8 | schwarz, Y=0, UV=127 |
| iPhone-CarPlay | High@3.1, CABAC, 8x8 | schwarz, Y=0, UV=127 |

Der 6.085-Byte-Keyframe wurde in drei Zeitpunkten (ca. 0,5 s, 2 s, 5 s)
identisch gesichert; ffmpeg decodiert ihn zum CarPlay-Homescreen. Der
gleiche Strom ueber die GStreamer-Referenz und ueber den Daemon ergibt
jeweils 576.000 Byte schwarzes I420. HMI an/aus und DISPLAY gesetzt/nicht
gesetzt aendern das Ergebnis nicht.

## Erreichte Fixes

- v2: `OMX_PARAM_PORTDEFINITIONTYPE` 176 -> 96 Byte an sechs Stellen;
  Input-Buffer-Clamp 8 -> 10. SHA-256
  `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`.
- v3: Erster Output-Buffer per `OMX_AllocateBuffer` 4 MB statt 38.016.
  Branch an VA `0x200cc` auf Cave `0x4a598`, dort `r3=0x00400000`, Ruecksprung
  `0x200d0`. SHA-256
  `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26`.
  Die Aenderung ist reproduzierbar ueber
  `../../../carplay-f31-entrynav/research/car26-carplay-130-patch-2026-12-30/patch_130_daemon_alloc4m.py`.
- v2/v3 beseitigen `video: backend unavailable (rc=-4)` und den
  Bufferfehler. Frames werden mit `nFilledLen=576000` ausgeliefert; der
  Inhalt ist schwarz. Die Endursache ist die H.264-Werkzeugunterstuetzung.

## Evidenz

- [Vollstaendiger Bericht](../../reports/CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md)
- [Vergleichsgrafik: iPhone-Keyframe (ffmpeg) vs. TVMR-Output (schwarz)](evidence/2026-12-30-framecap/carplay_profile_comparison.png)
- [CarPlay-Referenzbild aus dem Keyframe](evidence/2026-12-30-framecap/capture_input_frame_1.png)
- [Roher Keyframe, 6.085 Byte](evidence/2026-12-30-framecap/cap1_frame_scan_000eb588_6085.bin)
- [SPS/PPS-Auswertung](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/carplay_sps_pps_parse.txt)
- [Profil-Testlog](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst-profile-tests.log)
- [Profilgrenzen-Testlog](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst-profile-boundary.log)
- [GStreamer-Referenz mit iPhone-Keyframe](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/gst_out.log)
- [Softwaredecoder-/CPU-Check](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/software-decoder-check.log)
- [Cleanup-Log](../../research/car26-carplay-130-h264-profile-2026-12-30/evidence/cleanup-final.log)
- [v3-Daemon](pkg/carplay130-patched/entrynav_carplayd_entrynav.alloc4m)

Weitere Rohdaten (Scanner-Logs, alle Capture-Zeitpunkte, Daemon- und
RHMI-Logs, YUV-Dumps, HAP-Aufzeichnungen) liegen unter
`evidence/2026-12-30-framecap/` und
`evidence/2026-12-30-2115-hap-capture/`. HAP-Rohdaten enthalten
Sitzungsdaten und sind nicht fuer das Repo bestimmt.

Hashes: iPhone-IDR
`085d5cb03cacc5755fa3390608160afcd891fa78d5e79cf368a1c11122b7d500`;
schwarzer OMX-Output
`545658ed357663a7e813098b17d34d386433a03860d37a6bb8da01b014dd0e3a`.
Hinweis: Eine erste 30.738-Byte-Aufnahme wurde vor dem Download
versehentlich geloescht; die Beweiskette nutzt die danach gesicherte
6.085-Byte-Aufnahme und die unabhaengigen Profiltests.

## Fahrzeugzustand

HMI.service und ceconn.service aktiv; kein CarPlay-Daemon, kein
gst-launch; HMI-Plugin deaktiviert (Verzeichnis nach
`/tmp/EntryNavCarPlay.disabled.1798669153` verschoben); keine
usb0-Firewallregeln; 8 Stock-ILM-Layer, iDrive-Menue wieder normal.
Kein Flash, keine Installation. `/tmp/carplay130-patched` und der
Pairing-State sind bis zum naechsten Reboot vorhanden.

## Offen / naechster konkreter Schritt

Die CPU ist ARMv7 mit `vfpv3d16`, ohne NEON. In den geprueften
Standardpfaden der Stock-HU wurde kein Software-H.264-Decoder gefunden
(kein libavcodec, kein OpenH264, kein Software-GStreamer-H.264-Plugin).
Vor einer Integration muss ein
Machbarkeitsbenchmark auf der HU klaeren, ob 800x480 High Profile 30 fps
mit CABAC/8x8 per Software erreicht werden. Alternativ bleibt zu
pruefen, ob eine andere Nvidia-TVMR-Firmware/libnvomx diese Werkzeuge
beherrscht; die Stock-Version tut es nachweislich nicht. Der HMI-Plugin
bleibt deaktiviert, bis ein funktionierender Decoderpfad bereitsteht.

Nicht isoliert wurde, ob im High/CAVLC+8x8-Fall das 8x8, die
High-Profilkennung oder beides die Grenze bildet. Fuer CarPlay ist das
ohne praktische Bedeutung, weil CABAC und 8x8 beide gefordert sind.
Ein Baseline-Downgrade-Mechanismus wurde in den ausgetauschten
HAP-`/info`-Daten nicht gefunden.
