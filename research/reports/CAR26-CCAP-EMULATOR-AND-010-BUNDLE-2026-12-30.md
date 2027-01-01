# ccap-Simulator und natives 010_006_019-CarPlay-Paket - Befund (2026-12-30)

## Kurzfassung

- `entrynav-carplay-010_006_019-armv7.tar` ist **kein QEMU-/Emulator-Image**,
  sondern ein natives CarPlay-Installationspaket fuer **F18 HU_ENTRYNAV
  010_006_019** (Daemon, USB-Switch, HMI-Plugin, Menue-XML, Installer).
- Der Ordner `entrynav-ccap` ist der **Offline-Simulator/Protokoll-Stack**
  (Python-Receiver + iPhone-Simulator + C99-Core). Er ist nicht das
  QEMU-Image und enthaelt keinen kompletten OEM-HMI-/Display-Emulator.
- Der Simulator wurde auf dem Mac getestet:
  - **150 Tests, 0 Fehler, 4 uebersprungen** (9,15 s)
  - **Protokoll-E2E bestanden**: Act 1 Wire-Vectors, Act 4 HID/Pixel-Diff,
    Act 5 Audio/Call/Mic, Act 6 Kombi/HUD, Act 7 RVC-Yield, Act 8 RHMI-Menue
  - Act 1b (Datei-MFi) uebersprungen (keine Offline-MFi-Identitaet);
    Acts 2/3 (Live-OEM-HMI + Video-Overlay) brauchen das nicht vorhandene
    Schwester-Repo `entrynav-vdev`.
- **Das Tar-Paket ist nicht fuer 130.026.001 geeignet.** Sein
  `libEntryNavCarPlay.so` ist das bekannte 010_006_019-Plugin aus
  `entrynav-ccap`; dessen hart codierte ABI ist fuer die 130.026.001-HMI
  nachweislich falsch (304 Byte statt Konstruktor-Schreibzugriff +324;
  `handleEventWithMap` Slot 24 statt 25). **Nicht auf dem 26er laden.**
- Am 26er wurde nichts installiert oder geaendert. Der ENET-Link war bei
  der Pruefung inaktiv; ein Live-Preflight war daher nicht moeglich.

## 1. Artefakte

| Artefakt | Groesse / SHA-256 | Ziel / Zweck |
|---|---|---|
| `$HOME/Downloads/entrynav-carplay-010_006_019-armv7.tar` | 380 KB, `83922406befc123dada7a0844735772f95c7ed629e010afdcac0aef9b8ffda3b` | Natives Installationspaket F18 EntryNav1 010_006_019 |
| `$HOME/Downloads/entrynav-ccap` | 1,4 MB Quellordner (Kopie der 2026-12-27-Fassung) | Offline-CarPlay-Stack + Simulator + C99-Core |
| Testkopie | `re/entrynav-ccap-downloads-20261230/` | Unveraenderte Arbeitskopie; Tests/Artefakte dort |
| Entpacktes Tar | `re/entrynav-carplay-010_006_019-armv7/` | Analysekopie, nicht installiert |

Das Tar enthaelt:

```text
install.sh, uninstall.sh, preflight-check.sh
entrynav_carplayd_entrynav        ARMv7 ELF, 280 KB, nicht gestrippt
cp_usb_switch_entrynav            ARMv7 ELF, 20 KB
libEntryNavCarPlay.so              ARMv7 Shared Object, 20 KB
EntryNavCarPlay.manifest, CarPlay.xml
entrynav-carplay.service, entrynav-ceconn-mask.service
ceconn-custom.conf.tmpl
carplay-start.sh
README-INSTALL.md, README-INSTALL-EN.md
```

Alle ELF-Dateien sind 32-bit ARM EABI5, hard-float (`/lib/ld-linux-armhf.so.3`),
GLIBC-Symbole 2.4/2.7, kein NEON. Der Daemon kennt u. a.
`--mock-mfi`, `--video-backend auto|tegra|shm|null`,
`--video-shm`, `--audio-backend auto|alsa|wav|null` und
`--rhmi-sock /tmp/entrynav-rhmi.sock`; er ist also fuer Offline-/VM-Tests
vorbereitet. Ein VM-Image oder einen Host-Runner liefert das Tar aber nicht.

## 2. Was der Simulator wirklich geleistet hat

Ausgefuehrt in `re/entrynav-ccap-downloads-20261230` mit einer lokalen
venv (`cryptography` als Backend; der ctypes-OpenSSL-Fallback abortierte
auf macOS mit "loading libcrypto in an unsafe way"):

```text
python tests/run_tests.py --json artifacts/tests.json
  Ran 150 tests in 9.152s
  OK (skipped=4)
  150 tests, 0 failed, 0 errors, 4 skipped

python scripts/carplay-e2e.py --mode protocol-only --mock-mfi \
  --out-dir artifacts/e2e-protocol
  Act 1 (nbt-aacp wire vectors): PASS
  Act 1b (file-mfi ECDSA auth): SKIP (offline-mfi not present)
  act4_hid: PASS   (8 HID events, 0 guest ZBE leaks, pixel diff 0.0205)
  act5_audio_call_mic: PASS (WAV 114092 B, 4 mic packets/2560 B, 0 decrypt errors)
  act6_kombi_hud: PASS (Kombi/HUD 0x82.00 payloads)
  act7_rvc_preemption: PASS (21 screen frames, 0 decrypt errors, RVC yield + resume)
  act8_rhmi_menu: PASS (RHMI XML valid, OPTION settings persisted)
  all_passed=True, elapsed 4.79s
```

Ergebnisse:
- `re/entrynav-ccap-downloads-20261230/artifacts/tests.json`
- `re/entrynav-ccap-downloads-20261230/artifacts/e2e-protocol/carplay-e2e-summary.json`

Das ist echte Protokoll-/Simulator-Evidenz (inkl. Pixel-Diff und
Video-Frames gegen den Python-Simulator), aber **kein** Beweis fuer:
- reales iPhone am Fahrzeug,
- sichtbares CarPlay auf dem EntryNav-1-Display,
- das Verhalten unseres `en1_carplay`-Payloads auf dem 26er.

Der ccap-README sagt selbst: alle Validierung offline/WSL2/QEMU; keine
Abnahme auf realer HU_ENTRYNAV-Hardware. Fuer den Vollmodus (Acts 2/3 mit
OEM-`HmiMain3D`, GPU-Compositor, Screenshots) fehlt das Schwester-Repo
`entrynav-vdev`; es ist weder in Downloads noch im Workspace vorhanden.
`--mode full` laeuft ohne dieses Repo nicht.

## 3. Tar-Paket: Ziel und Kompatibilitaet

Das README des Tar nennt ausdruecklich:

- **BMW F18 HU_ENTRYNAV, Firmware 010_006_019**
- FIS-geschuetzte Dateien werden nicht veraendert; Installation nach
  `/aufs/kisu/entrynav_carplay` und
  `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`, Units nach
  `/lib/systemd/system`; `entrynav-ceconn-mask.service` bind-mountet
  `custom.conf` ueber `/opt/ceconn/etc/custom.conf`.
- FDL-Voraussetzungen: `REMOTE_HMI` (byte[0x6B] & 0x10),
  `A4A` (byte[0x6B] & 0x80), `A4A_REMOTE_APPS` (byte[0x6C] & 0x01).
  Am 26er sind diese Bits im Original-`/coding/HMI` aktiv
  (byte[0x6B]=0x97, byte[0x6C]=0x51) - die FDL-Seite waere also erfuellt.
- `libEntryNavCarPlay.so` wird per `dlsym(lib, "pluginAppInfo")` geladen;
  die String-/Funktionsnamen (`entrynav_carplay_plugin.c`,
  `hook_handle_event_map`, `hook_invoke_command_map`,
  `create failed: required bmw::PluginApp symbols unresolved`) entsprechen
  dem `entrynav-ccap`-Plugin fuer 010_006_019.

Bekannter ABI-Befund aus `reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md`
(Abschnitt 5.2, im Repo bereits dokumentiert):

- `CarPlayPlugin` reserviert 304 Byte; der 130.026.001-Konstruktor schreibt
  durch `[r4,#324]` -> Mutex/Thread-Felder wuerden ueberschrieben.
- Das Plugin kopiert 27 Vtable-Slots und hookt `handleEventWithMap` auf
  Slot 24; in 130.026.001 ist Slot 24 `updateModelWithMap`, Slot 25 ist
  `handleEventWithMap`.
- Fazit dort: **"Do not load this plugin on 130_026.001."**

Hinzu kommen unterschiedliche Firmware-/Pfadannahmen:
- Tar: 010_006_019, `/aufs/kisu/entrynav_carplay`,
  `/var/opt/hmi/data/rw/Plugins`, `/opt/ceconn/etc/custom.conf`.
- 26er: 130.026.001; im EVFS-Extrakt fehlt `/aufs/kisu` (kann auf dem
  realen Geraet ein eigener Mount sein), HMI-Plugins liegen im AppFS unter
  `/opt/hmi/data/ro/Plugins`; `/var` und `/opt` sind separate Partitionen.
- Das 26er-`/coding/HMI` hat die FDL-Bits aktiv; das ist nur eine
  Voraussetzung, keine ABI-/Firmware-Freigabe.

**Entscheidung:** Das Tar darf **nicht** auf dem 26er installiert werden.
Es ist ein vielversprechender Referenzstand fuer eine spaetere Portierung
oder fuer eine 010_006_019-Bench, aber kein Drop-in fuer 130.026.001.
Der 26er bleibt unveraendert (CarPlay nicht installiert, volle Codierung,
Root-SSH, volles Menue).

## 4. Was fuer welche Stufe noetig ist

| Ziel | Voraussetzung | Status |
|---|---|---|
| ccap-Protokolltest | `entrynav-ccap` + Python-venv (`cryptography`) | erledigt, 150 Tests + E2E protocol-only OK |
| ccap-Volltest mit OEM-HMI + Video-Overlay | Schwester-Repo `entrynav-vdev` (QEMU/WSL2) | fehlt; nicht in Downloads/Workspace |
| Native 010_006_019-Installation | F18-HU mit 010_006_019, FDL-Bits, Root; Bench empfohlen | nicht vorhanden / nicht getestet |
| Portierung auf 130.026.001 | Plugin-ABI fuer 130.026.001 korrigieren, Pfade/Units/USB/ceconn pruefen, Bench-Test | offen; nicht mit diesem Tar direkt |
| Testclip-Sichtbarkeit am 26er | 26er mit Display an, Payload + Clip in /tmp, Person am Display | offen; Display war waehrend aller bisherigen Laeufe aus |
| Echtes iPhone-CarPlay am 26er | zuerst sichtbarer Testclip, iPhone, HMI-Integration | offen |

## 5. Naechster konkreter Schritt

1. Fuer den Simulator-Volltest: `entrynav-vdev` beschaffen und
   `python scripts/carplay-e2e.py --mode full` fahren; dann sind Acts 2/3
   (OEM-HMI, 60-fps-Overlay, Screenshots) pruefbar.
2. Fuer das native Tar: auf einer 010_006_019-Bench `preflight-check.sh`
   und `install.sh --dry-run` fahren; erst dann eine kontrollierte
   Installation mit `uninstall.sh`-Rueckweg.
3. Fuer den 26er: weiterhin zuerst den **Testclip bei eingeschaltetem
   Display** wiederholen; keine Installation des 010er-Pakets und kein
   Laden des 010er-Plugins auf 130.026.001.
4. Eine Portierung des nativen Pakets auf 130.026.001 waere ein eigenes
   Arbeitspaket (Plugin-ABI, Pfade, ceconn-Mask, Video-Backend) und muss
   auf einer Bench verifiziert werden, bevor der 26er angefasst wird.
