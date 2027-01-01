# 26er CarPlay-Display-Diagnose (2026-12-30, 14:38-15:25 CET)

Fahrzeug: eigener BMW F31 LCI 316d, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, 800x480, Root-SSH aktiv, HMI aktiv, iPhone angeschlossen.
CarPlay war zu keinem Zeitpunkt installiert; alle Tests liefen aus `/tmp`.
Kein Flash, keine dauerhafte Datei auf der HU, kein Dienst.

> **Korrektur 2026-12-30 (Nacht):** Die Aussage "der Decoder
> funktioniert" ist widerlegt. Der 26er-TVMR-Pfad decodiert nur
> Baseline und Main/CAVLC; Main/CABAC und High liefern Y=0/UV=127
> (schwarz), CarPlay sendet High Profile 3.1. Der 130er-HMI-Plugin
> und die ILM-/Layer-Anbindung sind nicht die Ursache des schwarzen
> Bildes. Siehe
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).

## 1. Ergebnis in kurz

- Der vorhandene NEON-freie Payload dekodiert den 800x480-Testclip mit
  `nv_omx_h264dec` erfolgreich (GStreamer bis PLAYING/EOS, 304 bzw. 608
  Bilder). **Sichtbar wurde er nicht.**
- Der Testclip bleibt unsichtbar, solange die HMI laeuft (iDrive-Menue
  bleibt); mit gestoppter HMI ist das Display schwarz, Backlight an. Der
  X-Root-Screenshot ist in beiden Faellen schwarz.
- Auch `nv_omx_overlaysink` und ein minimales eigenes EGL-/X11-Rotfenster
  werden nicht sichtbar (auch nicht bei gestoppter HMI).
- Der native 010_006_019-Daemon startet auf der 26er-HU; **alle ILM-Aufrufe
  funktionieren** (Layer `0x800A0000`, Surface `0x000A0000`, Render-Order,
  Commit, Abbau). `OMX_Init` und `OMX_GetHandle` liefern 0. Erst danach
  scheitert der Video-Backend-Start mit `rc=-4` (Decoder-Konfiguration/State).
- Mit `--video-backend shm` meldet der native Daemon `ready` und legt
  `video.shm` an.
- Der oeffentliche X11/EGL/ILM-Surface-Adapter baut und laeuft auf der HU;
  ILM-Setup und 160 Frames sind erfolgreich, das Bild bleibt aber schwarz.
- Das zweite 010-Tar aendert nur AirPlay-/Daemon-Start-Code; der
  Video-Backend-Code ist unveraendert.
- **Sichtbares CarPlay ist damit noch nicht erreicht.** Der Decoder und die
  ILM-Schicht funktionieren; der Blocker ist die sichtbare EGL-/X11- bzw.
  Video-Backend-Anbindung.

## 2. Testumgebung

| Punkt | Wert |
|---|---|
| HU-IP waehrend der Tests | `203.0.113.127` (nach Reboot `203.0.113.170`) |
| Mac-ENET | `en11`, `203.0.113.2` |
| Gateway | `203.0.113.108` |
| iPhone | `05ac:12a8` an `/sys/bus/usb/devices/1-1`, Config 2 |
| HMI | `HMI.service=active`, `ceconn.service=active` |
| CarPlay | `entry-carplay.service` unbekannt, kein `/var/local/data/EntryCarPlay` |
| Display | 800x480, Backlight an, iDrive-Menue sichtbar |

## 3. Testmatrix

| Test | Kommando / Aufbau | Ergebnis |
|---|---|---|
| iPhone-Scan | `en1_carplay --scan` | iPhone erkannt, 4 Configs, aktiv Config 2, noch keine CarPlay-Config |
| ACP | `--stop-after acp` | Chip `0x03` (2.0B), Protokoll 2.0, Zertifikat 908 B, Exit 0 |
| Testclip HMI an | `en1_carplay --no-audio --show prova-schermo.h264 --seconds 10` | 304 Bilder, PREROLLED/PLAYING/EOS; iDrive-Menue bleibt |
| Testclip HMI aus | HMI gestoppt, Clip 20 s | 608 Bilder; Display schwarz, Backlight an; X-Root schwarz |
| Overlay-Sink | `EN1_DISPLAY_PIPELINE="... nv_omx_h264dec ! nv_omx_overlaysink"`, HMI aus | 456 Bilder; schwarz |
| EGL/X11 rot | eigenes X11-Fenster + EGL/GLES2, `glClearColor(1,0,0,1)` | HMI an: Menue bleibt; HMI aus: schwarz; X-Root schwarz |
| Nativer Daemon v1 | `--mode usb --video-backend tegra ...` | Video-Backend `rc=-4`; iPhone Config 2->5; `cdc_ncm` Timeout; HU-Reboot |
| Nativer Daemon v2 | wie v1 | gleiches Video-Verhalten |
| Nativer Daemon shm | `--video-backend shm --video-shm ...` | `backend=2 ready`, `video.shm` 1.728.064 B |
| ILM-Probe | eigene dlopen-Probe | `ilm_init`, 800x480, Layer `0x800A0000`, Surface `0x00100000`, Add/Rects/Vis/Commit/Remove alle 0 |
| Surface-Adapter | `cp_ilm_adapter --backend ilm` | Setup OK, 160 Frames; schwarz; X-Root schwarz |

## 4. Details

### 4.1 Testclip / OMX

Mit dem vorhandenen Pipeline-String:

```text
fdsrc fd=0 blocksize=4096 ! video/x-h264,stream-format=byte-stream,alignment=au,
width=800,height=480,framerate=30/1 ! nv_omx_h264dec ! nv_gl_eglimagesink
```

lief die Pipeline mit HMI an bis `PLAYING`, zeigte 304 Bilder und EOS. Mit
gestoppter HMI liefen 608 Bilder in 6 Passes. Die OMX-Logs zeigten
`NvMMLiteOpen`, `NvAvpOpen`, `TVMRFrameDelivery`, `BeginSequence 800x480`,
`Allocating new output: 800x480 (x8)` und `EOS detected`. Der Payload-Exitcode
war 0.

Die X-Root-Aufnahme waehrend des Clips (HMI aus) war **komplett schwarz**
(mean 0.0, max 0, nonblack 0%). Der Clip wurde also nicht in den sichtbaren
X-Root gezeichnet.

### 4.2 X11/EGL-Rotfenster

Eigenes 800x480-X11-Fenster mit EGL 1.4 und GLES2
(`OpenGL ES 2.0 NVIDIA 15.13.04-3527320`), roter Clear mit Alpha 1.0,
`eglSwapBuffers` 300x. Bei aktiver HMI blieb das iDrive-Menue sichtbar;
bei gestoppter HMI war das Display schwarz und der X-Root-Screenshot
ebenfalls schwarz. Ein drittanbieter-Eigenfenster wird auf diesem Stack
also nicht sichtbar.

### 4.3 ILM-Probe

`libilmClient.so` der 26er-HU: SHA-256
`2571f4a23a3fb7b726aa1a82bad9252aabf85d4b70519bc2e7ff2f1fa5719164`
(010: `7ebb176a67c02e4f924d46b6084d0f3f62cc1c220de5c86bc2e26daf0a6458f9`).
`libnvomx.so` und `libEGL.so` sind zwischen 010 und 130 identisch;
`libGLESv2.so` unterscheidet sich.

Live auf der 26er-HU:

- `ilm_init` -> 0; `getScreenResolution(0)` -> 800x480.
- `getLayerIDsOnScreen(0)` -> 8 Layer: `0x80010000`, `0x80020000`,
  `0x80090000`, `0x80030000`, `0x80070000`, `0x80060000`, `0x80040000`,
  `0x80000000` (HMI).
- `ListAllSurfaceIDS`: `0`, `131072`, `196609`, `458752`, `589824`,
  `589825`.
- `layerCreateWithDimension(0x800A0000, 800, 480)` -> 0.
- `surfaceCreate(nh=0, 800, 480, RGBA8888, sid=0)` -> 1,
  `LayerManagerService returned error: Resource already in use` (Surface 0
  gehoert der HMI).
- Mit `sid=0x00100000` -> 0; `layerAddSurface`, Source-/Dest-Rect,
  Sichtbarkeit, Commit und Remove -> alle 0. HMI blieb aktiv.
- Ein Test-Surface auf der HMI-Layer machte das Display schwarz; nach dem
  Entfernen der Surface war das Menue wieder da.
- Ein Test-Layer `0x800A0000` auf Top-Position (Render-Order) mit dem
  Surface-Adapter blieb schwarz.

### 4.4 Nativer 010_006_019-Daemon

Paket v1: `83922406befc123dada7a0844735772f95c7ed629e010afdcac0aef9b8ffda3b`
Daemon v1: `4e7d31dc3b76f1ab070aa9b9250baca1afe7cfe8aee1373ab2240c0ee81cecc6`

Paket v2: `e997f668e45cf004bf8eb3c2066a2014dfe54fd9d52e52254a4834fe0abf05b2`
Daemon v2: `85e909bd1678c6a10d69abb413a31a9d013da71790ec2414cfb0fe7113c75421`

V2-Unterschiede (Symbolgroessen): `ap_client_thread` (+4 B),
`cp_airplay_build_info_bplist` (+0x7C), `cp_airplay_cfg_defaults` (-8 B),
`cp_airplay_create` (+0x30), `cp_daemon_start.part.0` (+0x2C). Der
Video-Backend-Code (`cp_hw_tegra_open`, `ilm_setup_layer_and_surface`) ist
unveraendert.

Start v1 (aus `/tmp`, danach HU-Reboot):

```text
[entrynav_carplayd] mfi: hardware ACP open on /dev/i2c-0 (proto=2.0)
NvxLiteH264DecoderInit : Opening TVMR H264 block  (3x)
[entrynav_carplayd] video: backend unavailable (rc=-4), continuing headless
[entrynav_carplayd] usb: Apple 0x05ac:0x12a8 sending 0x52 switch
[entrynav_carplayd] usb: cdc_ncm netdev timed out (cfg=5)
```

Waehrend des Tests wechselte das iPhone auf Config 5; `cdc_ncm` lieferte
kein Netzwerk-Device. Danach rebootete die HU (Uptime ~73 s); nach dem
Reboot waren HMI, `ceconn`, Codierung und Menue wieder sauber, iPhone
zurueck auf Config 2. Die genaue Reboot-Ursache ist nicht isoliert.

Mit `--video-backend shm --video-shm ... --video-notify ...` wird der Daemon
`ready` und legt `video.shm` an; es wurde kein AirPlay-/iPhone-Test damit
gefahren.

### 4.5 ILM-Wrapper und OMX-Wrapper

Ein LD_PRELOAD-Wrapper um `libilmClient.so` protokollierte alle ILM-Aufrufe
des Daemons:

```text
ilm_init -> 0
getScreenResolution(0) -> 0 800x480
layerCreateWithDimension(in=0x800A0000,w=800,h=480) -> 0
layerSetSource/DestinationRectangle(0x800A0000, 0,0,800,480) -> 0
layerSetOpacity(0x800A0000,1.00) -> 0
layerSetVisibility(0x800A0000,0) -> 0
surfaceCreate(nh=0xE00001,w=800,h=480,fmt=2) -> 0 sid=0x000A0000
surfaceSetSource/DestinationRectangle(0x000A0000, 0,0,800,480) -> 0
surfaceSetOpacity(0x000A0000,1.00) -> 0
surfaceSetVisibility(0x000A0000,1) -> 0
layerAddSurface(layer=0x800A0000,surface=0x000A0000) -> 0
layerSetRenderOrder(0x800A0000,count=1) -> 0
ilm_commitChanges -> 0
```

Ein Wrapper um `libnvomx.so` zeigte:

```text
OMX_Init -> 0
OMX_GetHandle('OMX.Nvidia.h264.decode') -> 0 handle=0xe3260
OMX_FreeHandle(0xe3260) -> 0
OMX_Deinit -> 0
```

Danach folgte `surfaceRemove`, `layerRemove` und
`video: backend unavailable (rc=-4)`. Der Fehler liegt damit **nach**
erfolgreichem Handle-Erzeugung in der OMX-Konfiguration/State-Initialisierung,
nicht in ILM/Layer-ID oder `OMX_GetHandle`.

### 4.6 Surface-Adapter

Quelle: `https://github.com/alpgucuk/entrynav1-surface-adapter` (GPL-3.0,
upstream ausdruecklich nicht auf Hardware getestet). Fuer den Test lokal:

- Surface-ID von 0 auf `0x00100000` geaendert (0 ist auf der 26er-HU von
  der HMI belegt).
- Layer-ID-Parsing von `atol` auf `strtoll`/64-Bit umgestellt; auf 32-Bit-ARM
  wurde `0x80000000` sonst zu 0.
- Schritt-Logging ergaenzt.

Ergebnis: `ilm_init`, EGL-Fenster, `ilm_surfaceCreate`, Rect-Setup,
`ilm_layerAddSurface`, `ilm_commitChanges` und 160 Frames liefen durch;
Display und X-Root blieben schwarz. Der Adapter verwendet
`override_redirect=True` und setzt die Layer nicht selbst sichtbar. Das ist
ein Kandidat fuer die Ursache, wurde aber nicht mehr getestet, weil die
ENET-Verbindung danach nicht mehr verfuegbar war.

### 4.7 Assessment

Externe Datei:
`ENTRYNAV-130.026.001-CarPlay-Assessment-EN.md`,
SHA-256 `cd82eaf495d12b0223e36ec262fe71b9131a067497aee0a5b6123878b2090031`.
Einordnung und Korrekturen:
[CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md](CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md).
Die Datei ist eine statische Designanalyse, kein Hardware-Nachweis.

## 5. Bewertung

- **Decoder und Protokoll:** Der OMX-Decoder ist funktionsfaehig; unser
  Payload dekodiert den Clip und ACP funktioniert. Der native Daemon scheitert
  erst in seiner eigenen OMX-Konfiguration nach `OMX_GetHandle`.
- **ILM:** Layer/Surface-Erzeugung, Sichtbarkeit und Render-Order sind auf
  der 26er-HU nutzbar; HMI blieb bei unseren ILM-Proben stabil.
- **Sichtbarkeit:** Ein normales EGL-/X11-Fenster erscheint auf dieser HU
  nicht. Entweder braucht es einen speziellen X-/ILM-/XComposite-Pfad oder
  eine HMI-/Layer-Integration. Die reine Existenz eines X-Windows reicht
  nicht.
- **Naechster konkreter Test:** X11-Fenster ohne `override_redirect` mit
  passendem Visual, Alpha 1.0, `XMapWindow`/`XSync`, `XComposite`-Pfad und
  sichtbarer ILM-Layer; parallel GStreamer-Pfad mit
  `gst_x_overlay_set_window_handle` und `nv_omx_videomixer` pruefen.
- **Native-Daemon-Alternative:** Quellcode oder 130.026.001-Build noetig,
  um die OMX-Konfiguration nach `OMX_GetHandle` zu fixen; `shm`-Backend ist
  funktionsfaehig und koennte mit einem Renderer kombiniert werden.
- **Keine weiteren nativen USB-Tests am 26er ohne Bench**, da der letzte
  Test mit iPhone-Config-5/`cdc_ncm`-Timeout und HU-Reboot endete.

## 6. Nicht bewiesen / offen

- Welcher OMX-Aufruf nach `OMX_GetHandle` exakt `rc=-4` erzeugt.
- Ob ein X11-Fenster mit korrektem Visual/XComposite/Alpha auf dem 26er
  sichtbar wird.
- Ob `gst_x_overlay_set_window_handle` + `nv_omx_videomixer` den Clip sichtbar
  macht.
- Ob der native 010-Daemon mit `shm` und realem iPhone bis zum Video kommt.
- Reboot-Ursache waehrend des nativen USB-Tests.
- HMI-Plugin/RVC-Integration auf 130.026.001 (nur Design, nicht getestet).
- Ein oeffentliches Quell-Repo fuer den nativen 010-Daemon wurde nicht
  gefunden; der Surface-Adapter ist oeffentlich, aber upstream ungetestet.

## 7. Fahrzeugzustand am Ende

- HMI `active`, `ceconn` `active`; iPhone `05ac:12a8` Config 2.
- `entry-carplay.service` unbekannt; kein `/var/local/data/EntryCarPlay`.
- Keine Test-Layer/-Surfaces mehr in der LayerManager; `/tmp`-Testreste
  entfernt.
- Kein Flash, keine dauerhafte Installation; Root-SSH/Switch `04 86`
  unveraendert.
- Die ENET-Verbindung war beim abschliessenden Check (16:05 CET) nicht
  verbunden; seitdem keine weiteren Fahrzeugtests.

## 8. Evidenz und Tools

- Evidenzlogs und Screenshots:
  `research/car26-carplay-display-2026-12-30/evidence/`
- Diagnosequellen:
  `research/car26-carplay-display-2026-12-30/tools/`
- Fruehere CarPlay-/010-Bundle-Analyse:
  `reports/CAR26-CCAP-EMULATOR-AND-010-BUNDLE-2026-12-30.md`
- Testclip-Korrektur:
  `reports/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md`
- Assessment-Einordnung:
  `reports/CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md`

## 9. Quellen

- Lokale 26er-Images:
  `extract/evfs_root/1608752697/ev_fs` und `extract/afs_root/1410191851/app_fs`
- `libilmClient.so`/`libnvomx.so`/EGL/GLES2 aus dem 130.026.001-EVFS.
- 010-Bundle:
  `entrynav-carplay-010_006_019-armv7.tar` (v1) und `-2.tar` (v2).
- `entrynav-ccap` (Downloads; Python-Stack/Plugin-Quelle).
- `alpgucuk/entrynav1-surface-adapter` (GPL-3.0).
- Externe Assessment-Datei (siehe 4.7).
