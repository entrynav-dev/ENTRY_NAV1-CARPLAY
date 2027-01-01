# 26er CarPlay 130.026.001 - OMX-Patches, USB/iAP2, Firewall und AirPlay-Befund (2026-12-30)

Fahrzeug: eigener BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, CAFD 00000DED_003_015_041, 800x480, Root-SSH aktiv,
HMI aktiv. iPhone: 15 Pro, iOS 27.2.1.

Testobjekt: `entrynav-carplay-130_026_001-armv7.tar`
(SHA-256 `6e2b507ff016e65a65396fb34aefb515c8194bc75880e1d2d865545902e4ba4b`).
Alle Laeufe erfolgten aus `/tmp`; nichts wurde installiert oder
geflasht. Die HU wurde am Ende stabil hinterlassen: HMI/ceconn aktiv,
21 Layer, 6 Surfaces, keine usb0-Firewall-Regeln mehr, kein
CarPlay-Dienst, kein `/var/local/data/EntryCarPlay`, kein
`/aufs/kisu/entrynav_carplay`.

> **Nachtrag 2026-12-30 (Nacht):** Der AirPlay-/HAP-Handshake ist inzwischen
> geklaert: HAP, RTSP-`/info`, `SETUP`, `RECORD`, Displaystream (Typ 110),
> Screen-Data-TCP und der 130er-HMI-Plugin laufen. Der verbleibende Blocker
> ist H.264: CarPlay sendet High Profile 3.1 mit CABAC und 8x8; der
> Stock-TVMR-Pfad decodiert nur Baseline und Main/CAVLC. Fuer den
> CarPlay-Stream liefert er Y=0/UV=127 (schwarz). Der v3-Buffer-Fix (4 MB
> Ausgabebuffer) beseitigt den Bufferfehler, ist aber nicht die Ursache des
> schwarzen Bildes. Messmatrix, Apple-Anforderung und Evidenz:
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).
> Fahrzeug nach Cleanup: HMI/ceconn aktiv, Daemon aus, HMI-Plugin
> deaktiviert, keine usb0-Firewallregeln mehr, 8 Stock-ILM-Layer.

## 1. Ergebnis

Der 130.026.001-Build scheiterte am 26er zunaechst mit demselben
`video: backend unavailable (rc=-4)` wie der 010er-Daemon. Die Ursache
waren zwei OMX-ABI-Inkompatibilitaeten, nicht ILM oder EGL:

1. Der Daemon verwendet fuer `OMX_PARAM_PORTDEFINITIONTYPE` eine
   176-Byte-Struktur. Der 26er-`libnvomx` (gst-openmax 0.10.1
   nvidia-version 0.0004) erwartet die alte 96-Byte-Struktur.
   `GetParameter(OMX_IndexParamPortDefinition)` mit `nSize=176` liefert
   `0x80001005` (`OMX_ErrorBadParameter`); der Daemon bricht mit
   `rc=-4` ab.
2. Port 0 (Input) meldet `nBufferCountMin=10`. Der Daemon begrenzte
   den Input-Port auf 8 Buffer, allokierte nur 8 und der Port blieb
   `populated=0`; der Loaded->Idle-Uebergang lief in den Timeout.

Nach zwei Binary-Patches (sechs `nSize`-Werte 176 -> 96 und der
Input-Buffer-Clamp 8 -> 10) meldet der Daemon
`video: backend=1 ready (800x480)`. USB/NCM, Pairing, iAP2/MFi und
`CarPlayStartSession` funktionieren. Die IPv6-Firewall der HU blockiert
jedoch die eingehende AirPlay-Verbindung auf Port 7000. Mit einer
temporären `usb0`-Regel steht die TCP-Verbindung und bleibt bis zum
Ende des Tests bestehen. Der anschliessende verschluesselte
AirPlay-Handshake mit dem iPhone 15 Pro (iOS 27.2.1) schliesst aber
nicht ab: Das iPhone sendet etwa alle 2 s einen 86-Byte-Payload, die HU
antwortet mit 170 Bytes, es folgt kein sichtbarer Fortschritt. Das
iPhone bleibt auf dem Home-Bildschirm, das Display zeigt weiter das
iDrive-Menue. Ein sichtbares CarPlay-Bild gab es noch nicht.

## 2. Phase 1: Preflight, Dry-Run, ungepatchter Daemon

Log: [carplay130-phase1-20261230-191815.log](../research/car26-carplay-130-patch-2026-12-30/evidence/carplay130-phase1-20261230-191815.log)

- Preflight: 20 PASS, 1 WARN, 1 FAIL.
  - PASS: Kernel 3.1.10-WR3.0.2ax_standard, VFPv3-D16 ohne NEON,
    `cdc_ncm.ko`/`usbnet.ko`/`tun.ko`, glibc 2.15, libcrypto/libssl,
    libilmClient, libnvomx, libasound, libvmostclient, libEGL,
    libGLESv2, libX11, libjack, libspeexdsp, `/dev/i2c-0`,
    `ceconn custom.conf`, `/coding/HMI FDL` (0x6B=0x97, 0x6C=0x51).
  - WARN: `/var` noexec (erwartet; `.so` liegt in `/aufs/kisu`).
  - FAIL: `/aufs/kisu` ist **read-only** gemountet
    (`ro,nosuid,nodev,relatime,user_xattr,barrier=1,data=ordered`).
- `install.sh --dry-run --enable-fdl-check`: FDL-Check PASS, Dry-Run
  RC=0. Geplante Ziele: `/aufs/kisu/entrynav_carplay`,
  `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`,
  `/lib/systemd/system`. Es wurde nichts geschrieben.
- Ungepatchter 130er-Daemon (`--mode tcp --mock-mfi
  --video-backend tegra --width 800 --height 480`): OMX-Init und
  GetHandle laufen, danach `video: backend unavailable (rc=-4)`. Der
  Daemon startet danach headless und meldet `ready mode=tcp`.
- Der 130er-Paket-README ist noch die alte 010er-Anleitung
  (`010_006_019`, F18, alte Tar-Namen). Die Skripte und Binaries sind
  der 130er-Build.

## 3. Root Cause 1: OMX-Portdefinitionsgroesse 176 -> 96

Die 26er-`libnvomx` ist die alte Schnittstelle, die auch GStreamers
`nv_omx_h264dec` nutzt (gst-openmax 0.10.1 nvidia-version 0.0004). Der
Header dieser Bibliothek hat:

- `OMX_CommandStateSet = 0` (nicht 0x103)
- `OMX_IndexParamPortDefinition = 0x02000001`
- `OMX_IndexParamStandardComponentRole = 0x01000017`
- `OMX_IndexParamVideoPortFormat = 0x06000001`
- `OMX_PARAM_PORTDEFINITIONTYPE` = 96 Byte (0x60)
- `OMX_VIDEO_PORTDEFINITIONTYPE` = 0x30 Byte; `nFrameWidth` bei
  Union-Offset 0x8 (Gesamtstruktur 0x30), `nFrameHeight` bei 0x0c,
  `eCompressionFormat` bei 0x24 (Gesamtstruktur 0x4c).

Der 130er-Daemon wurde gegen eine 176-Byte-Struktur gebaut. Die
Video-Feldzugriffe passen trotzdem zur 96-Byte-Struktur; der Fehler ist
die `nSize`-Pruefung der Bibliothek.

OMX-Probe (isoliert, ohne Daemon, ohne X11):

- `OMX_Init` = 0, `OMX_GetHandle("OMX.Nvidia.h264.decode")` = 0,
  `GetState` = 0x1 (`OMX_StateLoaded`).
- `GetParameter(portdef, nSize=176, nVersion=0x20101)` -> `0x80001005`
  (`OMX_ErrorBadParameter`).
- `GetParameter(portdef, nSize=96, nVersion=0x101)` -> 0:
  - Port 0: `nBufferCountMin=10`, `nBufferCountActual=10`,
    `nBufferSize=1,566,720` (0x17e800).
  - Port 1: `nBufferCountMin=4`, `nBufferCountActual=4`,
    `nBufferSize=38,016` (0x9480).
- `nSize=96` mit `nVersion=0x20101` wurde ebenfalls akzeptiert; die
  Groesse ist der entscheidende Parameter.
- Der Daemon setzt `nVersion=0x20101` und `nSize=176` an sechs Stellen.

Patch: `mov r3, #176` (`b0 30 a0 e3`, `e3a030b0`) -> `mov r3, #96`
(`60 30 a0 e3`, `e3a03060`) an:

| Vaddr | Datei-Offset | Funktion |
|---|---|---|
| `0x1dbdc` | `0xdbdc` | `cp_hw_tegra_submit` |
| `0x1fe3c` | `0xfe3c` | `cp_hw_tegra_open` |
| `0x1fedc` | `0xfedc` | `cp_hw_tegra_open` |
| `0x1ff78` | `0xff78` | `cp_hw_tegra_open` |
| `0x20014` | `0x10014` | `cp_hw_tegra_open` |
| `0x20090` | `0x10090` | `cp_hw_tegra_open` |

Nach diesem Patch allein blieb `rc=-4` bestehen, weil der zweite Fehler
(Input-Buffer) noch nicht behoben war.

## 4. Root Cause 2: Input-Buffer-Clamp 8 -> 10

Der 130er-Daemon allokiert Input- und Output-Buffer ueber
`AllocateBuffer` (Vtable 0x38 der alten Struktur). Mit nur einem
Buffer pro Port blieb `bPopulated=0`; mit 10 Input- und 4
Output-Buffern (den `nBufferCountMin`-Werten) wechselte die Komponente
sauber nach `Idle` (Event, ca. 200 ms) und danach nach `Executing`
(ca. 100 ms).

Der Daemon liest Port 0 `nBufferCountActual` und begrenzt ihn auf 8:

- `0x1fe90`: `cmp r10, #8` (`08 00 5a e3`, `e35a0008`)
  -> `cmp r10, #10` (`0a 00 5a e3`, `e35a000a`)
- `0x1fe94`: `movge r10, #8` (`08 a0 a0 a3`, `a3a0a008`)
  -> `movge r10, #10` (`0a a0 a0 a3`, `a3a0a00a`)

Die OMX-App-Struktur des 130er-Daemons hat am Offset 36 ein
Input-Pointer-Array; das Output-Array beginnt bei Offset 76. 10
Input-Pointer passen exakt hinein (40 Byte), ohne die Output-Array zu
ueberschreiben. Der Output-Port bleibt bei maximal 16 (min=4); der
Clamp dort wurde nicht geaendert.

Nach beiden Patches:

```
video: backend=1 ready (800x480)
audio: backend=1 started
airplay: listening on 127.0.0.1:7000
ENTRYNAV_CARPLAYD_READY port=7000
ready mode=tcp port=7000 fps=30 kombi_target=REAL_HW
```

Der gepatchte Daemon lief im TCP-/Mock-Test und in den USB-Tests
stabil; die HU blieb jeweils aktiv.

## 5. EGL/GLES2 und Render-Pfad

Die isolierten Tests zeigen, dass der X11-/EGL-/GLES2-Pfad auf der
26er-HU funktioniert:

- `eglInitialize` 1.4, `eglChooseConfig` (RGBA8, ES2, Window) -> 1
  Config, `eglCreateContext`, `eglCreateWindowSurface` (auch mit
  `XCreateSimpleWindow`), `eglMakeCurrent` alle erfolgreich.
- `GL_VERSION`: `OpenGL ES 2.0 NVIDIA 15.13.04-3527320`,
  `GL_SHADING_LANGUAGE_VERSION`: `OpenGL ES GLSL 1.00`.
- Beide YUV-Shader des Daemons kompilieren und linken (0 Fehler);
  `aPos=0`, `aUV=1`; Uniform-Locations `uY/uU/uV` bzw. `uY/uUV` sind
  gueltig.

Der Fehler lag also nicht an EGL, GLES2 oder den Shadern. Ein einfaches
X11-/EGL-Fenster ist auf dieser HU weiterhin nicht sichtbar (auch nicht
bei gestoppter HMI); die HMI nutzt den ILM-/Hardware-Layer-Pfad. Der
130er-Daemon legt im USB-Test die Layer `0x800A0000` und die Surface
`0x000A0000` an (in der ILM-Liste beobachtet). Ob mit echten
CarPlay-Frames ein sichtbares Bild erscheint, ist noch nicht geprueft,
weil der AirPlay-Handshake nicht abschliesst.

## 6. USB/NCM, Pairing, iAP2/MFi, CarPlayStartSession

Logs: [USB-Test 30 s](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2040-usb-iphone-test.log),
[90 s](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2055-usb-90s.log),
[120 s](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2105-usb-120s.log),
[Firewall-Test](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2125-usb-firewall-open.log),
[RTSP-Sniff](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2135-usb-rtsp-sniff.log),
[frisches Pairing](../research/car26-carplay-130-patch-2026-12-30/evidence/2026-12-30-2145-usb-fresh-pairing-firewall.log).

Mit dem gepatchten Daemon (`--mode usb`, Hardware-ACP
`/dev/i2c-0`, `--video-backend tegra`, `--audio-backend null`,
`--vmost-mode none`, `--width 800 --height 480`):

- Hardware-ACP: `mfi: hardware ACP open on /dev/i2c-0 (proto=2.0)`.
- iPhone `05ac:12a8`; `usb: Apple ... sending 0x52 switch`; das iPhone
  wechselt von Config 2 auf Config 5.
- `usb: NCM ready on usb0`, AirPlay-Server wird auf die
  IPv6-Link-Local-Adresse `2001:db8::7000` gebunden,
  mDNS startet.
- `usbmux: version 2`; Pairing mit Trust-Dialog, Code und Face ID:
  `pair: waiting for Trust confirmation on iPhone`, danach
  `pair: paired successfully (saved to hashed dir)`. Beim ersten
  Versuch folgte `iPhone forgot host, pairing again`; mit einem
  zweiten Versuch bzw. einem frischen State-Dir wurde das Pairing
  gespeichert.
- Pairing-Dateien im State-Dir (nicht im Repo): `pair-done`,
  `pair-escrow.b64`, `pair-buid`, `pair-host-id`,
  `pair-device-cert.pem`, `pair-host-cert.pem`, `pair-host-key.pem`,
  `pair-root-cert.pem`, `pair-root-key.pem`.
- `lockdown: carkit: service port ... (TLS)`, `carkit: connected`,
  `iap2: starting wired link`, `iap2: link up`.
- `iap2: sent MFi certificate (908 bytes)`,
  `iap2: sent MFi signature (128 bytes, proto 2)`,
  `iap2: authentication succeeded`.
- `iap2: CarPlayStartSession #1 [2001:db8::c79b]:7000`;
  ohne Firewall-Regel folgten #2 bis #5 und danach
  `usb: device session ended, retrying`.

Der Daemon sendet in `0x4301 CarPlayStartSession` die Parameter 0
(wired IPv6), 2 (AirPlay-Port), 3 (DeviceIdentifier), 4 (PublicKey)
und 5 (SourceVersion `950.7.1`). Parameter 8 (`mutualAuth`) wird
nicht gesendet; Parameter 6 (`SDKVersion`) ebenfalls nicht. Externe
Implementierungen fuehren 6 und 8 als optional (siehe Quellen).

## 7. Firewall-Blocker

Die IPv6-INPUT-Policy der 26er-HU ist `DROP`. Es gibt keine
ACCEPT-Regel fuer `usb0`; der Debug-Switch `04 86` oeffnet nur
`eth0`/`usbDLink0`-Pfade, nicht `usb0`.

Der Paket-Sniffer auf `usb0` zeigte die SYNs des iPhones:

```
2001:db8::a399 -> 2001:db8::7000
```

Die HU antwortete nicht mit SYN-ACK. Mit temporär:

```
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

stand die TCP-Verbindung sofort (`ESTABLISHED`) und blieb waehrend
des gesamten Tests (40 s bzw. 90 s) bestehen. Die Regeln wurden danach
jeweils entfernt; `ip6tables -S INPUT/OUTPUT` enthielt keine
usb0-Regel mehr. Eine Installation muss eine dauerhafte, moeglichst
enge Regel vorsehen (z. B. `-i usb0 -p tcp --dport 7000 -j ACCEPT`).

## 8. AirPlay-Handshake mit iOS 27.2.1

Mit geoeffneter Firewall und gespeichertem bzw. frischem Pairing:

- Die TCP-Verbindung des iPhones zu Port 7000 bleibt `ESTABLISHED`.
- Der Daemon loggt `CarPlayStartSession #1`; danach endet die
  iAP2-/USB-Session (`usb: device session ended, retrying`), waehrend
  die AirPlay-TCP-Verbindung weiterbesteht.
- Der RTSP-/AirPlay-Sniffer zeigt keinen Klartext-RTSP-Austausch,
  sondern verschluesselte Payloads: Das iPhone sendet 86-Byte-Payloads,
  die HU antwortet mit 170-Byte-Payloads, etwa alle 2 s. Die
  Verbindung bleibt bestehen, der Handshake schliesst aber nicht ab.
- Das iPhone bleibt auf dem Home-Bildschirm; das Display zeigt weiter
  das iDrive-Menue. Der Nutzer bestaetigte: iDrive unveraendert,
  iPhone-Home-Bildschirm, kein CarPlay-Bild.
- Ein Loeschen des CarPlay-Eintrags auf dem iPhone, ein Neustart des
  iPhones und ein frischer Pairing-Store (`state-usb3`) fuehrten zum
  selben Ergebnis. Das Problem ist damit nicht ein veraltetes
  iPhone-Pairing.

Bewertung: Der Daemon und das iPhone verhandeln ueber Port 7000 einen
verschluesselten AirPlay-/HAP-Pfad (der Daemon enthaelt
`/pair-setup`, `/auth-setup`, `Pair-Setup-*` und RTSP-Code). Der
Austausch kommt nicht ueber den ersten verschluesselten
Request-/Response-Zyklus hinaus. Das ist mit hoher Wahrscheinlichkeit
eine AirPlay-2-/HAP-/iOS-27-Inkompatibilitaet oder ein Fehler im
AirPlay-Handshake des Daemons, nicht mehr OMX, USB, NCM, iAP2 oder die
Firewall. Eine belastbare Klaerung braucht den Daemon-Quellcode oder
einen Debug-Build des Entwicklers.

Externe Anhaltspunkte (nicht auf der 26er-HU getestet, nur als
Protokollreferenz):

- `0x4301`-Parameterformat: [JanRi3D/OpenAuto Iap2Messages.kt](https://github.com/JanRi3D/OpenAuto/blob/main/app/src/carplay/java/com/shilapi/xcertplay/iap2/message/Iap2Messages.kt)
- Wired-StartSession-Beispiel: [AltusRossouw/MockMFI CarPlayStart.swift](https://github.com/AltusRossouw/MockMFI/blob/main/macos/Sources/MFiKit/CarPlayStart.swift)
- Param-8-/iOS-27-Hinweise: [jjuugk/CarPToCarL CarPlayStartSessionParams.kt](https://github.com/jjuugk/CarPToCarL/blob/main/app/src/main/java/io/github/shaonialife/carptocar/carplay/iap2/CarPlayStartSessionParams.kt)
- iOS-27-USBMUX-Framing und NCM-Datenpfad: [DiPlay Issue #100](https://github.com/shihabal3amri/DiPlay/issues/100). Der Daemon kam ueber USBMUX und iAP2 hinaus; der dort beschriebene USBMUX-Trailer ist daher nicht der aktuelle Blocker, bleibt aber ein Hinweis fuer iOS 27.

## 9. Reboots und Tracer-Warnung

- Die `dlsym`-Tracer-Laeufe mit `LD_PRELOAD=wrap130.so` korrelierten
  mit HU-Reboots (19:23 und 19:34). Der Nutzer bestaetigte, dass die
  Zuendung nicht umgeschaltet wurde. Die genaue Ursache ist nicht
  isoliert; der Tracer wird nicht mehr am Fahrzeug verwendet.
- Ein `omx_probe4`-Lauf segfaultete (GetComponentVersion mit
  `pComponentUUID=NULL`); danach wurde ebenfalls ein HU-Reboot
  beobachtet. Der Segfault ist ein Fehler der Probe, nicht des
  Daemons.
- Die gepatchten Daemon-Laeufe ohne Tracer (TCP/Mock und USB) liefen
  stabil; Uptime und HMI/ceconn blieben durchgehend aktiv.
- Die Testbinaries muessen ohne NEON gebaut werden. In der
  Zig-Syntax ist `-mcpu=cortex_a9-neon` "Cortex-A9 ohne NEON";
  `-mcpu=cortex_a9` erzeugte NEON und auf der HU `SIGILL`.

## 10. Installationsziel /aufs/kisu

Der Preflight meldet `/aufs/kisu` als read-only. Der 130er-Installer
plant `/aufs/kisu/entrynav_carplay` als Ziel; ein echter Lauf wuerde
dort scheitern, solange das Mount nicht rw ist oder ein anderes
persistentes, ausfuehrbares Ziel gewaehlt wird. Das Mount wurde nicht
geaendert und nichts installiert. Vor einer Installation sind zu
klaeren:

- Kann `/aufs/kisu` auf dem 26er gefahrlos rw remountet werden?
- Falls nein: welches persistentes, exec-faehiges Ziel ist vorgesehen?
- Der 130er-Paket-README muss auf den 130er-Stand aktualisiert werden.

## 11. Naechste Schritte

1. **Entwickler:** AirPlay-Handshake fuer iOS 27.2.1 (iPhone 15 Pro)
   untersuchen. Die TCP-Verbindung zu Port 7000 steht, aber der
   verschluesselte 86/170-Byte-Austausch schliesst nicht ab. Bitte
   Quellcode oder Debug-Build des AirPlay-/HAP-Pfads, insbesondere
   `CarPlayStartSession` (Param 8 `mutualAuth`?, SDKVersion,
   PublicKey) und den ersten verschluesselten Request.
2. **Entwickler/Paket:** Die beiden OMX-Fixes in den Quellcode
   uebernehmen: 96-Byte-Portdefinition und Input-Buffer-Clamp 10.
   Der Patch ist als [patch_130_daemon.py](../../daemon-patch/patch_130_daemon.py)
   reproduzierbar.
3. **Firewall:** Eine dauerhafte Regel fuer `usb0`/Port 7000 in den
   Installer bzw. die Firewall-Konfiguration aufnehmen. Die
   Testregeln waren nur temporär und wurden entfernt.
4. **Installationsziel:** `/aufs/kisu` read-only klaeren.
5. **Display:** Nach einem erfolgreichen AirPlay-Handshake den
   ILM-Layer-/Render-Pfad mit echten CarPlay-Frames testen. Die Layer
   `0x800A0000`/Surface `0x000A0000` wurden bereits beobachtet;
   sichtbares Video ist noch nicht belegt.
6. **Am 26er:** Bis dahin nichts installieren, nicht flashen und keine
   Tracer-Tests mehr. Der stabile Stand bleibt erhalten.

## 12. Hashes, Artefakte und Quellen

- 130er-Tar: `6e2b507ff016e65a65396fb34aefb515c8194bc75880e1d2d865545902e4ba4b`
- Original-Daemon: `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`
- Gepatchter Daemon: `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`
- Patch-Skript: [patch_130_daemon.py](../../daemon-patch/patch_130_daemon.py)
- Forschungsordner mit Tools und Evidenz:
  [research/car26-carplay-130-patch-2026-12-30](../research/car26-carplay-130-patch-2026-12-30)
- Gepatchtes Testbinary (nicht installiert):
  `automotive/jobs/2026-12-30_f31-car26-bootstrap/pkg/carplay130-patched/entrynav_carplayd_entrynav`
- Der Patch-Skript-Test erzeugte exakt den gepatchten Hash und stimmte
  mit dem im Job-Ordner verwendeten Binary ueberein.
- Fuer die OMX-Analyse wurden die lokalen 130er-Binaries und der
  GStreamer-Plugin `libgstomx.so` (gst-openmax 0.10.1
  nvidia-version 0.0004, aus dem 26er-Extrakt) verwendet. Die
  Header-Werte (Strukturgroessen, Enumwerte, Kommandowerte) stammen aus
  dessen DWARF-Debug-Informationen.
