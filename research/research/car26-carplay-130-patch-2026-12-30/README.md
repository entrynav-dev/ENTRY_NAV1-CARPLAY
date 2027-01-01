# 26er CarPlay 130.026.001 - OMX-Patches, USB/iAP2, Firewall und AirPlay (2026-12-30)

Dieser Ordner enthaelt die Analyse und die nicht-persistenten Tests des
130.026.001-Builds am eigenen F31 (HU_ENTRYNAV, SW 130.026.001, 800x480,
Root-SSH). Alle Laeufe erfolgten aus `/tmp`; nichts wurde installiert
oder geflasht. Die HU blieb am Ende stabil (HMI/ceconn aktiv, 21 Layer,
6 Surfaces, Firewall unveraendert, kein CarPlay-Dienst).

Vollstaendiger Bericht:
[../../reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md](../../reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md)

Englische Entwickler-Zusammenfassung:
[../../reports/CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md](../../reports/CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md)

## Ergebnis in einem Satz

Der 130er-Daemon scheiterte am 26er mit `video: backend unavailable
(rc=-4)`, weil er `OMX_PARAM_PORTDEFINITIONTYPE` mit 176 Byte statt der
vom 26er-`libnvomx` erwarteten 96 Byte verwendete und den Input-Port
auf 8 statt der geforderten 10 Buffer begrenzte. Nach zwei
Binary-Patches meldet er `video: backend=1 ready (800x480)`. USB/NCM,
Pairing, iAP2/MFi und `CarPlayStartSession` funktionieren; die
IPv6-Firewall der HU blockierte aber die eingehende AirPlay-Verbindung
auf Port 7000. Mit temporärer `usb0`-Regel steht die TCP-Verbindung,
der verschluesselte AirPlay-Handshake mit dem iPhone 15 Pro
(iOS 27.2.1) schliesst jedoch nicht ab. Ein sichtbares CarPlay-Bild gab
es noch nicht.

## Root Causes und Patches

### 1. OMX-Portdefinitionsgroesse 176 -> 96

Der 26er-`libnvomx` (gst-openmax 0.10.1 nvidia-version 0.0004) erwartet
die alte 96-Byte-Struktur. `GetParameter(OMX_IndexParamPortDefinition)`
mit `nSize=176` liefert `0x80001005` (`OMX_ErrorBadParameter`); der
Daemon bricht mit `rc=-4` ab. Betroffen sind sechs
`mov r3, #176`-Instruktionen:

| Vaddr | Datei-Offset | Zweck |
|---|---|---|
| `0x1dbdc` | `0xdbdc` | `cp_hw_tegra_submit`: Portdef-Abfrage |
| `0x1fe3c` | `0xfe3c` | `cp_hw_tegra_open`: Port 0 GetParameter |
| `0x1fedc` | `0xfedc` | `cp_hw_tegra_open`: Port 1 GetParameter |
| `0x1ff78` | `0xff78` | `cp_hw_tegra_open`: weitere Portdef-Abfrage |
| `0x20014` | `0x10014` | `cp_hw_tegra_open`: Input-Port-Abfrage |
| `0x20090` | `0x10090` | `cp_hw_tegra_open`: Output-Port-Abfrage |

Jeweils `b0 30 a0 e3` (`e3a030b0`, `mov r3, #176`) -> `60 30 a0 e3`
(`e3a03060`, `mov r3, #96`). Die Video-Union-Feldzugriffe des Daemons
(Breite/Hoehe bei 0x30/0x34, `eCompressionFormat` bei 0x4c) passen zur
96-Byte-Struktur und mussten nicht geaendert werden.

### 2. Input-Buffer-Clamp 8 -> 10

Port 0 meldet `nBufferCountMin=10`, Port 1 `nBufferCountMin=4`. Der
Daemon begrenzte den Input-Port auf 8 Buffer; der Port blieb
`populated=0`, der Loaded->Idle-Uebergang lief in den Timeout. Die
Instruktionen `cmp r10, #8` / `movge r10, #8` bei `0x1fe90`/`0x1fe94`
wurden auf `#10` geaendert. Die Input-Pointer-Array im OMX-App-Struktur
beginnt bei Offset 36 und endet bei Offset 76; dort beginnt das
Output-Array. 10 Input-Pointer passen exakt, ohne Array-Umbau.

### Hashes

- Original `entrynav_carplayd_entrynav` (130.026.001):
  `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`
- Gepatcht (beide Fixes):
  `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`
- Patch-Skript: [patch_130_daemon.py](../../../daemon-patch/patch_130_daemon.py)
  (getestet; reproduziert exakt den gepatchten Hash)

## Tools

| Datei | Zweck |
|---|---|
| `tools/omx_probe1.c` | `OMX_Init`/`OMX_GetHandle`, GetParameter mit nSize 176 und Versionen 0x20101/0x10101/0x101/0x100/0 |
| `tools/omx_probe2.c` | GetState, VideoInit/VideoPortFormat/PortDefinition, Idle-Befehl (noch mit falschen Indexwerten) |
| `tools/omx_dump.c` | Handle-/Vtable-Dump (22 Words, libnvomx-Offsets) |
| `tools/omx_probe4.c` | SetCallbacks/GetComponentName/GetComponentVersion; **segfaultete** wegen `pComponentUUID=NULL` |
| `tools/omx_probe5.c` | GetParameter mit Groessen 96/176 und Versionen, SetParameter, SetCallbacks, Idle |
| `tools/omx_probe6.c` | korrekte Indizes 0x02000001/0x06000001, Groesse 96/176, StateSet=0 |
| `tools/omx_probe7.c` | AllocateBuffer Port 0/1 (je ein Buffer), Idle/Executing |
| `tools/omx_probe8.c` | Buffer zuerst, dann Idle/Executing |
| `tools/omx_probe9.c` | Populated-Check und laengeres Warten |
| `tools/omx_probe10.c` | 10 Input- + 4 Output-Buffer; Idle/Executing erfolgreich |
| `tools/egl_seq_test.c` | X11/EGL-Sequenztest (XCreateSimpleWindow, eglChooseConfig, Context, WindowSurface, MakeCurrent) |
| `tools/gles_shader_test.c` | beide YUV-Shader des Daemons isoliert kompilieren/linken |
| `tools/usb_sniff.c` | AF_PACKET-Sniffer fuer SYN-Pakete auf usb0 |
| `tools/usb_sniff2.c` | AF_PACKET-Sniffer mit TCP-Payload (Port 7000) |
| `tools/wrap130_dlsym_tracer.c` | dlsym-Tracer; **nicht am Fahrzeug verwenden**, siehe Warnung |

Build-Hinweis: Die Testbinaries wurden mit Zig cc gebaut:
`-target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon -mfpu=vfpv3-d16
-mfloat-abi=hard`. In der Zig-Syntax bedeutet `cortex_a9-neon`
"Cortex-A9 ohne NEON". `-mcpu=cortex_a9` erzeugt NEON-Instruktionen und
fuehrt auf dieser HU zu `SIGILL`.

## Evidenz

`evidence/` enthaelt die Logs dieser Session:

- `carplay130-phase1-20261230-191815.log`: Preflight (20 PASS, 1 WARN,
  1 FAIL: `/aufs/kisu` read-only), Dry-Run, ungepatchter Mock-Test.
- `2026-12-30-1930-egl-seq-test.log`, `1935-egl-seq-test.log`:
  EGL-Test (erster Lauf mit NEON-SIGILL, zweiter Lauf ohne NEON
  erfolgreich).
- `2026-12-30-1930-gles-shader-test.log`: beide Shader kompilieren und
  linken.
- `2026-12-30-1938-omx-probe-test.log` bis `2030-omx-probe10.log`:
  OMX-Proben.
- `2026-12-30-2010-patched130-test.log`: erster Patch (nur nSize=96),
  noch `rc=-4`.
- `2026-12-30-2035-patched130-clamp10.log`: zweiter Patch; `video:
  backend=1 ready (800x480)`.
- `2026-12-30-2040-usb-iphone-test.log` bis
  `2026-12-30-2145-usb-fresh-pairing-firewall.log`: USB-, Pairing-,
  iAP2-, Firewall-, Sniffer- und AirPlay-Laeufe.
- `2026-12-30-1923-wrap130-tegra.log` und
  `1934-wrap130-tegra-noncon.log`: Tracer-Laeufe; korrelieren mit
  HU-Reboots (leer bzw. 32 Byte, weil die SSH-Verbindung abbrach).
- `2026-12-30-2112-usb-after-iphone-restart.log` (leer, SSH-Timeout) und
  `2115-usb-netpoll.log` (`seq` fehlte) sind Fehlversuche; die
  erfolgreichen Wiederholungen liegen daneben.

## Warnungen

- **dlsym-Tracer:** Die Laeufe mit `LD_PRELOAD=wrap130.so` korrelierten
  mit HU-Reboots; der Nutzer bestaetigte, dass die Zuendung nicht
  umgeschaltet wurde. Die Ursache ist nicht abschliessend geklaert.
  Keine Tracer-Tests mehr am Fahrzeug. Der gepatchte Daemon ohne Tracer
  lief stabil (TCP- und USB-Tests).
- **`omx_probe4.c`:** `GetComponentVersion` mit `pComponentUUID=NULL`
  segfaultete; danach wurde ein HU-Reboot beobachtet. Der Segfault ist
  ein Probe-Fehler, nicht Teil des Daemons. Die uebrigen Proben liefen
  ohne Reboot.
- **Firewall:** Die Regeln `ip6tables -I INPUT 1 -i usb0 -j ACCEPT` und
  `ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT` wurden nur fuer die Tests
  gesetzt und danach entfernt. Die IPv6-INPUT-Policy ist `DROP`; ohne
  die INPUT-Regel werden die SYNs des iPhones auf Port 7000 verworfen.
  Eine spaetere Installation muss eine dauerhafte, enge Regel
  (z. B. `-i usb0 -p tcp --dport 7000 -j ACCEPT`) vorsehen.
- **Installationsziel:** `/aufs/kisu` ist auf dem 26er read-only
  (`ro,nosuid,nodev,...`); der Preflight schlaegt fehl. Eine
  Installation mit dem Paket ist damit noch nicht moeglich; das Mount
  oder das Ziel muss geklaert werden.
- **Kein Produktionsinstaller:** Das gepatchte Binary liegt nur im
  Job-Ordner (`pkg/carplay130-patched/`) und wurde nie installiert.
  Der 130er-Paket-README ist noch die alte 010er-Anleitung.
