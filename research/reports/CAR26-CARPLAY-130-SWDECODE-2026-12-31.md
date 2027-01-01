# 26er CarPlay: Software-H.264-Decoder und OMX-Shim (2026-12-31)

Fahrzeug: eigener BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, 800x480, Root-SSH. iPhone 15 Pro, iOS 27.2.1.
Teststand: 2026-12-31, ca. 00:20-01:45 CET. Kein Flash.

## 1. Ergebnis

Der Stock-TVMR-Pfad des 26er kann den CarPlay-H.264-Strom nicht decodieren
(High Profile 3.1, CABAC, 8x8; Y=0/UV=127). Dieser Blocker ist durch
Softwaredecoding auf der vorhandenen HU umgangen:

- `h264sb` ist ein statischer ARMv7-Soft-Float-Helfer (musl, FFmpeg 7.1.1,
  libavcodec/parser, 2 Threads). Eingabe: Annex-B-H.264 auf stdin.
  Ausgabe: rohe I420-Frames, 800x480 = 576.000 Byte.
- `libnvomx.so` ist ein minimaler Ersatz fuer
  `OMX.Nvidia.h264.decode`. Der unveraenderte 130er-Daemon laedt ihn per
  `dlopen()` ueber `LD_LIBRARY_PATH` anstelle der Stock-`libnvomx.so`.
  Keine Stock-Datei wird ueberschrieben oder gepatcht.
- Der Shim reicht Input-Buffer an `h264sb` weiter und liefert die
  Software-Frames ueber den bestehenden OMX-`FillBufferDone`-Pfad an den
  GLES-Renderer des Daemons. Dieser nutzt fuer `eColorFormat=0x13` den
  planaren I420-Pfad.

Verifiziert:

| Test | Ergebnis |
|---|---|
| Softwaredecoder-Benchmark auf der HU, 800x480 High Profile, 60 Frames | low-motion 42,4 fps (1 Thread) / 61,2 fps (2 Threads); `testsrc2` 25,7 / 41,0 fps |
| `h264sb` unter QEMU ARM (High/CABAC/8x8, 60 Frames) | Exit 0, exakt 34.560.000 Byte |
| Shim + Helfer unter QEMU (musl-Direktlink, 800x480) | 60/60 Frames, je 576.000 Byte, sauberer Teardown |
| Shim + Helfer auf der echten HU (High-Testclip) | 60/60 Frames, je 576.000 Byte, Exit 0; Frame-Hashes identisch zum QEMU-Lauf |
| Sichtpruefung der HU-Frames 0 und 30 | echtes Testbild (Farbbalken, Zeitanzeige, Diagonale), kein schwarzer Frame |
| Echter 130er-Daemon v3 auf der HU, Shim aktiv, ohne iPhone/Plugin | laedt `/tmp/carplay130-sw/libnvomx.so`, 10 Input- + 10 Output-Buffer, startet `h264sb`, `video: backend=1 ready (800x480)`, sauberer Stopp |

Nicht abgeschlossen (Stand 01:45 CET): Die echte iPhone-Session mit dem
130er-Daemon, dem 130er-HMI-Plugin und sichtbarer Wiedergabe auf dem
Display. Das iPhone war zuletzt nicht am USB angeschlossen.

## 2. Benchmark auf der HU

Statischer FFmpeg 7.1.1 (ARMv7, musl, soft-float, ohne NEON/VFP),
High-Profile-Clips mit CABAC/8x8, 800x480, 60 Frames, `-f null`.

| Clip | Threads | rtime | effektive Bildrate | max. RSS |
|---|---:|---:|---:|---:|
| Low-Motion (CarPlay-UI-nah) | 1 | 1,415 s | 42,4 fps | 7.564 KiB |
| Low-Motion (CarPlay-UI-nah) | 2 | 0,981 s | 61,2 fps | 10.552 KiB |
| `testsrc2` (hohe Bewegung) | 1 | 2,334 s | 25,7 fps | 7.832 KiB |
| `testsrc2` (hohe Bewegung) | 2 | 1,464 s | 41,0 fps | 10.888 KiB |

Die 2-Thread-Werte liegen fuer den UI-nahen Clip ueber den fuer CarPlay
relevanten 30 fps. `h264sb` nutzt dieselbe libavcodec und ebenfalls zwei
Threads; der benchmarkte FFmpeg-CLI-Lauf ist jedoch nicht identisch mit dem
Helferprozess unter der vollen HMI-/Daemon-Last. Dazu kommt die spaetere
Messung mit dem echten iPhone-Strom.

Logs: `../../automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-31-softdecode-bench/`
(via relativem Pfad
[Softdecode-Bench-Evidenz](../evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-softdecode-bench)).

## 3. OMX-Shim: Vertrag und Umsetzung

Der Daemon ist nicht gestrippt; die OMX-Aufrufe wurden mit Ghidra aus den
Original- und Patch-Binaerbildern rekonstruiert. Der Shim bildet genau
diesen Vertrag nach:

- `OMX_GetHandle("OMX.Nvidia.h264.decode", pAppData, &cbs)` mit den
  Callbacks in der Reihenfolge EventHandler, EmptyBufferDone,
  FillBufferDone. Der EventHandler wird mit fuenf Argumenten aufgerufen.
- Methodentabelle: `SendCommand` +0x14, `GetParameter` +0x18,
  `SetParameter` +0x1c, `GetExtensionIndex` +0x28, `GetState` +0x2c,
  `UseBuffer` +0x34, `AllocateBuffer` +0x38, `FreeBuffer` +0x3c,
  `EmptyThisBuffer` +0x40, `FillThisBuffer` +0x44, `SetCallbacks` +0x48.
- 96-Byte-Portdefinition (die 26er-`libnvomx`-ABI): Input-Port 0 mit
  `nBufferCountMin=10`, `nBufferSize=1.566.720`; Output-Port 1 mit
  `nBufferCountMin=4`, `nBufferSize=4.194.304`; Breite 800, Hoehe 480,
  Stride 800, SliceHeight 480, `eColorFormat=0x13` (I420).
- Die beiden Vendor-Indizes
  `OMX.Nvidia.index.param.h264disabledpb` und
  `OMX.Nvidia.index.param.vdecfullframedata` werden beantwortet.
- Zehn Input- und zehn Output-Buffer (der Daemon hebt Output auf die
  Input-Anzahl), je 4 MB Output. `AllocateBuffer` legt die Buffer selbst
  an; `FreeBuffer` gibt sie frei.
- `SendCommand(StateSet)` Idle/Executing/Loaded wird quittiert. Beim
  Wechsel nach Executing startet der Shim `h264sb` und zwei Threads
  (Feeder, Frame-Reader); beim Verlassen von Executing werden Helfer und
  Threads beendet. Aufrufe in den Daemon erfolgen nie unter dem internen
  Shim-Lock.

Der `shm`-Videobackend-Pfad ist kein Softwaredecode-Eingang: Er legt nur
einen NV12-Shared-Memory-Ring an und wird vom Daemon fuer Ausgabe/
Simulator-Bruecken benutzt. Der Tegra-Pfad bleibt daher der Integrations-
punkt; der Shim taeuscht dort die alte NVIDIA-OMX-Komponente.

Der Renderer liest die Formatfelder aus dem Output-Port und nutzt bei
`eColorFormat != 0x15` den planaren Pfad: Y-Textur aus `pBuffer`,
U aus `pBuffer + stride*sliceHeight`, V aus dem darauffolgenden
`(stride/2)*(sliceHeight/2)`. Fuer 800x480/800/480 sind das die Offsets
0, 384.000 und 480.000. Genau so schreibt `h264sb` die Ebenen.

## 4. Integrationstest

### 4.1 QEMU

Mit einem statischen musl-Direktlink (`omx_test_musl`, gleicher Shim-Code)
wurden im `qemu-system-arm`-Gast (Cortex-A15, Alpine-`linux-virt`) 60
Frames eines High-Profile-Testclips durch den OMX-Shim und `h264sb`
geschickt. Ergebnis: 60/60 Frames mit `nFilledLen=576000`,
`fill_error=0`, sauberer Idle/Loaded-Teardown. Der Lauf befindet sich in
[evidence/qemu-omxtest-run.log](../research/car26-carplay-130-swdecode-2026-12-31/evidence/qemu-omxtest-run.log).

### 4.2 Standalone auf der HU

Derselbe Shim wurde als ARMv7-Hardfloat-`libnvomx.so` gebaut und mit
`LD_LIBRARY_PATH=/tmp/carplay130-sw:...` in einem eigenen Testclient auf
der 26er-HU geladen. Der Client bildet die Daemon-Reihenfolge nach
(Portdef, SetParameter, AllocateBuffer, Idle, Executing,
FillThisBuffer, EmptyThisBuffer, Idle, FreeBuffer, FreeHandle).

- 60/60 Frames, je 576.000 Byte, Exit 0.
- Die FNV-1a-Hashes der 60 Frames sind identisch mit dem QEMU-Lauf.
- Die gedumpten Frames 0 und 30 zeigen das echte Testbild. Die PNGs:
  [Frame 0](../research/car26-carplay-130-swdecode-2026-12-31/evidence/frame-0000.png),
  [Frame 30](../research/car26-carplay-130-swdecode-2026-12-31/evidence/frame-0030.png).
- Testclient, Helfer und Shim lagen ausschliesslich unter `/tmp/carplay130-sw`.
  HMI, USB, Firewall und `/aufs` wurden nicht veraendert.

Log und Hashes:
[Standalone-Log](../research/car26-carplay-130-swdecode-2026-12-31/evidence/hu-standalone-run.log),
[Hashtabelle](../research/car26-carplay-130-swdecode-2026-12-31/evidence/hu-standalone-hashes.txt).

### 4.3 Daemon-Vorabtest auf der HU

Der echte Daemon wurde aus dem v3-Binary
(`entrynav_carplayd_entrynav.alloc4m`, SHA-256
`d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26`)
mit `LD_LIBRARY_PATH=/tmp/carplay130-sw:...` gestartet. Weil das iPhone
fehlte, wurde das 130er-HMI-Plugin noch nicht installiert und die HMI
nicht neu gestartet. Der Daemon:

- oeffnete die Hardware-MFi-`/dev/i2c-0` (ACP 2.0),
- lud den Shim (`swomx: GetHandle`, Mapping in `/proc/<pid>/maps`),
- allokierte 10 Input- und 10 Output-Buffer,
- startete `h264sb` als Kindprozess,
- meldete `video: backend=1 ready (800x480)` und
  `ready mode=usb port=7000 fps=30`.

Fuer den Test wurden temporaer `ip6tables`-Regeln fuer `usb0` gesetzt; sie
wurden danach wieder entfernt. Der Daemon und der Helfer wurden ueber die
exakte Kommandozeile beendet. Danach: HMI/ceconn `active`, kein
CarPlay-Daemon, kein `h264sb`, keine `usb0`-Regeln, HMI-Plugin-Verzeichnis
weiterhin nicht vorhanden.

## 5. Offene Punkte

1. **Echter iPhone-Lauf:** Nach Anschluss und Entsperren des iPhones
   muss der Daemon die USB-Konfiguration umschalten, Pairing/Trust,
   iAP2-Authentifizierung und `CarPlayStartSession` durchlaufen. Danach
   wird das 130er-HMI-Plugin nach `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`
   installiert und die HMI neu gestartet. Der Nutzer oeffnet CarPlay im
   iDrive; erwartet werden `swomx: frames 300` im Daemon-Log und ein
   sichtbares CarPlay-Bild. Die Automatisierung liegt in
   [test_130_carplay_real.py](../evidence/automotive-job-2026-12-30_f31-car26-bootstrap/test_130_carplay_real.py).
2. **Dauerhafte Installation:** Die getesteten Dateien lagen in `/tmp`
   (tmpfs, 32 MB, nach Reboot leer). Fuer die Produktinstallation muss
   ein persistenter, ausfuehrbarer Pfad gewaehlt werden. Mounts auf der
   HU (Stand 2026-12-31):
   - `/` ist `ubi0:ev_fs` UBIFS, **rw**, ca. 23 MB frei;
   - `/aufs/kisu` ist eMMC-ext4, **ro** (386 MB, 356 MB frei), nicht
     beschreibbar;
   - `/var` ist eMMC-ext4, **rw, noexec** (772 MB frei);
   - `/tmp` ist tmpfs (32 MB, rw/exec, fluechtig).
   Ein 26er-Installer muss daher entweder einen neuen Pfad auf `/`
   (z.B. `/lib/entrynav_carplay`) oder eine Kombination aus `/var`-Ablage
   und `/tmp`-Kopie beim Start verwenden. Das `/aufs/kisu`-Layout des
   010er-Bundles traegt auf diesem Fahrzeug nicht. Zusaetzlich muessen
   Startdienst/RHMI-Plugin und die schmale `usb0`-Firewallregel dauerhaft
   eingerichtet werden; die 26er-HMI hat das Plugin bisher nur manuell
   getestet.
3. **Leistung mit echtem Strom:** Der UI-nahe Benchmark liegt bei 61 fps
   (2 Threads); mit HMI/GLES-Last und echtem iPhone-Strom ist die
   tatsaechliche Bildrate noch zu messen. Im Shim ist kein
   Dropped-Frame-Zaehler und kein Laufzeit-Resolutionwechsel implementiert.
4. **Weitere Formate:** Der Shim ist auf 800x480 und I420 festgelegt.
   `1280x480` oder ein Midstream-Formatwechsel brauchen Anpassungen.
   Fuer CarPlay High Profile 3.1 ist das fuer den ersten Betrieb nicht
   erforderlich.

## 6. Fahrzeugzustand nach den Tests

Stand nach dem letzten Cleanup (01:45 CET):

- `HMI.service` und `ceconn.service`: `active`.
- Kein `entrynav_carplayd`, kein `h264sb`, kein `omx_test`.
- HMI-Plugin-Verzeichnis `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`
  nicht vorhanden; iDrive normal.
- Keine `usb0`-Regeln in `ip6tables INPUT`/`OUTPUT`.
- Keine Dateien unter `/aufs/kisu`, keine Codierung, kein Flash, keine
  Aenderung an `/opt`.
- Testdateien nur unter `/tmp/carplay130-sw`; `/tmp` wird beim Reboot
  geleert. Das iPhone war nicht angeschlossen.

## 7. Artefakte

- Forschungsordner:
  [car26-carplay-130-swdecode-2026-12-31](../research/car26-carplay-130-swdecode-2026-12-31/README.md)
  mit Quellen, validierten Binaerdateien und Build-Skripten.
- Validierter Shim: SHA-256
  `a1fb20850f6839a95cc31c7aaa689d2596a9282feb3a551ec35337d43ab29dee`.
- Validierter Helfer: SHA-256
  `4dc3b3d3885e41b68a70e297aee7001a352fdc820682a6d108ec9cd1a7b1c7e2`.
- Standalone-Testclient: SHA-256
  `eeecbef620d0b74e043a816c77befe8aeebe34e71f4509b7a25a5d5e624b9a6e`.
- v3-Daemon: SHA-256
  `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26`.
- Softwaredecoder-Benchmark:
  [Tools](../../automotive/jobs/2026-12-30_f31-car26-bootstrap/tools/bench_swdecode.py),
  [Evidenz](../evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-softdecode-bench).
- Standalone-Automation:
  [test_130_swomx_standalone.py](../evidence/automotive-job-2026-12-30_f31-car26-bootstrap/test_130_swomx_standalone.py).
- Echter-Session-Automation:
  [test_130_carplay_real.py](../evidence/automotive-job-2026-12-30_f31-car26-bootstrap/test_130_carplay_real.py).

## 8. Quellen

- Apple WWDC 2016, Session 722, "Developing CarPlay Systems, Part 1",
  Folie 53: H.264 High Profile 3.1, Full range. PDF:
  <https://devstreaming-cdn.apple.com/videos/wwdc/2016/722x2eefo3u2rp8k8qs/722/722_developing_carplay_systems_part_1.pdf?dl=1>
- Eigene Messungen an der 26er-HU, 2026-12-30/31:
  [H.264-Blockerbericht 2026-12-30](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).
- Eigene Dekompilation des 130er-Daemons (Ghidra) und der
  Shim-/Daemon-Testlauf auf der HU, 2026-12-31.
