# EntryNav1 130.026.001 - Entwickler-Handoff

> English version: [CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md](CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md). Source list: [CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md](CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md).


**EVFS-Bootstrap, Finalize, Coding-Restore und CarPlay-Test auf einem weiteren Fahrzeug**

Stand: 2026-12-30 (CET)
Fahrzeug-Referenz: BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, CAFD 00000DED_003_015_041, 23 SVK-Eintraege.
Ausgangszustand des 26ers: Stock-EVFS, HUTR/TRACE 01, kein Root-SSH.

> **Nachtrag 2026-12-30 (Nachmittag):** Der Testclip wurde bei eingeschaltetem
> Display erneut geprueft. OMX/GStreamer dekodiert ihn (304/608 Bilder), aber
> er wird nicht sichtbar; mit gestoppter HMI ist das Display schwarz
> (Backlight an), X-Root schwarz. Der Decoder funktioniert; die sichtbare
> EGL-/X11-/ILM-Anbindung ist der offene Blocker. Siehe
> [CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md)
> und [Assessment-Review](CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md).
> Kein CarPlay installiert, kein Flash; Fahrzeug stabil.
> **Korrektur (Nacht):** Der Decoder beherrscht nur Baseline und
> Main/CAVLC; High Profile 3.1 (CABAC/8x8) bleibt schwarz. Die
> Display-/Layer-Seite ist nicht die Ursache. Siehe Nachtrag unten.
>
> **Nachtrag 2026-12-30 (Abend):** Der 130.026.001-Build wurde aus `/tmp`
> getestet. Zwei OMX-ABI-Fixes (96-Byte-`OMX_PARAM_PORTDEFINITIONTYPE`,
> Input-Buffer-Clamp 10) machen das Video-Backend `ready (800x480)`.
> USB/NCM, Pairing, iAP2/MFi und `CarPlayStartSession` funktionieren. Die
> IPv6-Firewall blockiert eingehendes AirPlay auf Port 7000; mit temporärer
> `usb0`-Regel steht die TCP-Verbindung, der verschluesselte
> AirPlay-/HAP-Handshake mit iPhone 15 Pro (iOS 27.2.1) schliesst aber nicht
> ab. Kein Install, kein Flash; Fahrzeug stabil. Siehe
> [CAR26-CARPLAY-130-PATCH-2026-12-30.md](CAR26-CARPLAY-130-PATCH-2026-12-30.md)
> und [englische Entwickler-Zusammenfassung](CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md).

> **Nachtrag 2026-12-30 (Nacht):** Der AirPlay-/HAP-Handshake ist
> abgeschlossen; RTSP `/info`, `SETUP`, `RECORD`, Displaystream (Typ 110),
> Screen-Data-TCP und der 130er-HMI-Plugin funktionieren. Der Blocker ist
> H.264: CarPlay sendet High Profile 3.1 (CABAC, 8x8). Der 26er-TVMR-Pfad
> decodiert nur Baseline und Main/CAVLC; der CarPlay-Strom ergibt
> Y=0/UV=127 (schwarz). Die OMX-ABI-Fixes und der 4-MB-Buffer-Fix sind
> erreicht, aber nicht die Endursache. Nach dem Cleanup: HMI/ceconn aktiv,
> Daemon aus, HMI-Plugin deaktiviert, keine usb0-Firewallregeln, 8
> Stock-ILM-Layer. Kein Flash, keine Installation. Siehe
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).

Ein konsolidiertes Update mit allen Flash-Problemen und Loesungen am 26er:
[UPDATE-FLASH-PROBLEME-LOESUNGEN-2026-12-30.md](UPDATE-FLASH-PROBLEME-LOESUNGEN-2026-12-30.md).

> **PRIVAT / VERTRAULICH**
> Dieses Handoff-Paket enthaelt den privaten L3-Key
> (`pkg/l3keys/l3_00001ABA.py`), die Coding-Keys
> (`pkg/installer/coding_keys.json`) und in `pkg/installer/core.py` die
> verifizierte Root-Credential. Es ist mit Modus 600 abgelegt. Nicht
> hochladen, nicht in ein oeffentliches Repo legen, nicht ungeschuetzt
> weitergeben. In Logs und Screenshots die VIN maskieren.

---

## 0. Was am 26er wirklich belegt ist - und was nicht

Dieses Dokument beschreibt den **am 26er tatsaechlich durchgefuehrten und
verifizierten** Weg. Es ist kein allgemeiner Freibrief fuer andere
Firmwarestaende.

| Punkt | Status am 26er |
|---|---|
| EVFS-Bootstrap-Flash | Erfolgreich: F15A akzeptiert, 7.403 Bloecke, 1.546,8 s, CheckMemory `71 01 02 02 01`, Reset |
| Finalize | Erfolgreich: Switch `04 86`, Stock-`debug_mode_manager-3.9.0` (`85d94a...`), Reboot, Root-SSH OpenSSH 5.2, Zustand `final` |
| Display/Backlight | Nach Cleanup wieder an; vom Nutzer bestaetigt (02:20:34) |
| Originalcodierung | NCD/CPS aus Backup zurueckgeschrieben; `/coding` aus NCD-Gruppen rekonstruiert; CAFD `00000DED_003_015_041` und NCD-Signatur wieder gueltig; HUTR 00 |
| iDrive-Menue | Vollstaendig: Multimedia, Radio, Telefon, Navigation, Kontakte, ConnectedDrive, Fahrzeuginfo, Einstellungen |
| CarPlay | **Nicht installiert** (kein Dienst, kein `/var/local/data/EntryCarPlay`); keine dauerhafte Aenderung durch die Tests |
| Apple-Auth-Chip / ACP | Verifiziert: Chip auf `/dev/i2c-0` 0x10, Version 0x03 (2.0B), Protokoll 2.0, Zertifikat 908 Bytes; NEON-freier Payload besteht ACP |
| Testclip-Sichtbarkeit | **Offen, nicht widerlegt.** Alle Testclip-Laeufe fanden statt, waehrend Display/Backlight aus war (01:38-02:15); das Display kam erst 02:20 zurueck, danach wurde kein Clip mehr getestet |
| CarPlay-Video / HMI-Integration | **Nicht erreicht.** Fuer EntryNav1 ist keine geprueftes HMI-/Layer-Plugin vorhanden; das Upstream-`EntryCarPlayDW` ist EntryNav2 |
| F101 nach Restore | 23 Eintraege inkl. CAFD; fuer `SWFL_00002465` steht noch der Platzhalter `TYPE_46_46464646_070_070_070`; offener Punkt, kein erneuter Flash dafuer |

Details:
- `EXTRAS/CAR26-FLASH-RUN-2026-12-30.md` (Abschlussbericht mit
  Korrektur-Nachtrag)
- `pkg/docs/26-FIRST-RUN-2026-12-30.md` (urspruengliches Runbook)
- [Korrektur Testclip-Evidenz](CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md)
- `pkg/docs/26-CAR-DOSSIER-2026-12-30.md` (vollstaendige Analyse)

**Kurz:** Der Flash + Finalize + Coding-Restore ist reproduzierbar und
brachte das Fahrzeug in einen stabilen Root-/SSH-Zustand mit vollem Menue.
CarPlay ist noch nicht fertig; QEMU kann das nicht ersetzen.

---

## 1. Kompatibilitaet - was das Zielauto haben muss

Nur ausfuehren, wenn **alle** Punkte erfuellt sind:

- HU_ENTRYNAV (Magneti Marelli / EntryNav1), nicht EntryNav2/EntryEvo.
- Softwarestand **130.026.001** (F101 enthaelt `FLSL_0000246E_130_026_001`).
- BTLD **00001ABA** (`BTLD_00001ABA_130_026_001`).
- EVFS-SWFL exakt `SWFL_00002465_130_026_001`.
- CAFD `CAFD_00000DED_003_015_041`.
- Stock-Zustand: F101 muss `SWFL_00002465_130_026_001` und CAFD enthalten;
  kein `TYPE_46`-Platzhalter, kein fehlendes CAFD.
- NCD-Signatur muss gueltig sein. Ist sie ungueltig, zuerst mit E-Sys
  reparieren - **nicht** flashen und nicht mit Defaults arbeiten.
- F15A: Das Tool liest den 13-Byte-Fingerprint automatisch aus dem
  F101-Header. Der 26er hatte
  `20 01 08 8a 04 d2 01 00 00 10 00 00 00`. Ein anderes Fahrzeug kann
  denselben SW-Stand, aber eine andere SVK-/F15A-Zusammensetzung haben
  (Referenzauto: 24 SVK-Eintraege, 26er: 23). Deshalb **nicht** blind den
  26er-F15A-Wert setzen.
- Kein 130.008.003-Fahrzeug, kein bereits konvertiertes Referenzgeraet,
  keine EntryNav2. Keine 08-Images, 08-Installer oder 08-Adressen auf dem
  26er oder umgekehrt.
- Fahrzeug muss dem Entwickler gehoeren bzw. ausdruecklich freigegeben sein.
  Nur im Stand, nicht waehrend der Fahrt.

Der neue Preflight-Backup-Befehl prueft BTLD, F15A, CAFD und SWFL 2465
automatisch und verweigert bei einem modifizierten F101 den Backup-Lauf
(ausser `--allow-modified-f101`, das **nur** fuer Diagnose gedacht ist).
Der Flash-Befehl bricht vor dem Loeschen ab, wenn F15A nicht mit
`6E F1 5A` bestaetigt wird. Diesen Abbruch nicht umgehen.

**Fahrzeugspezifische Codierung:** NCD/CPS und `/coding` sind pro Fahrzeug.
Niemals das Coding-Backup des 26ers auf ein anderes Auto schreiben. Jeder
Entwickler macht vor dem Flash sein eigenes Backup am eigenen Auto.

---

## 2. Was der andere Entwickler braucht

### Hardware

- Zielauto mit passendem Firmwarestand (Abschnitt 1), geparkt.
- ENET-/OBD2-Ethernet-Kabel (BMW ENET) am OBD2-Port.
- Laptop mit Ethernet-Adapter; statische Link-Local-IP im ENET-Segment.
  Beispiel 26er: Laptop `203.0.113.109`, Gateway `203.0.113.108`.
  Die HU-IP ist dynamisch (26er: `203.0.113.172`, nach jedem Reboot anders);
  die Skripte lesen sie ueber UDS `22 17 2A`.
- 12-V-Ladegeraet/Stromversorgung. Der Flasher verweigert unter 13,0 V.
  Am 26er: 14,96-14,98 V (Motor lief), Flash dauerte 1.546,8 s (ca. 26 min
  inklusive Vor-/Nachlauf). Laptop waehrend des Flashes nicht schlafen
  legen, Kabel nicht loesen, nicht unterbrechen.
- Optional, aber empfohlen: zweite EntryNav1 mit Display als Bench, um den
  ersten Lauf nicht am Alltagsauto zu machen.
- Fuer den spaeteren echten CarPlay-Test: iPhone mit Lightning-/passendem
  Kabel, entsperrt, "Vertrauen" bestaetigt, USB-Buchse in der Armlehne.
- Fuer den Testclip: **kein iPhone** notwendig.

### Software / Rechner

- macOS oder Linux mit Python 3.10+ (getestet mit Python 3.13). Die
  genannten Skripte benutzen nur die Standardbibliothek; keine pip-Pakete
  notwendig. `bash` fuer die Kommandos.
- Kein QEMU, keine Windows-VM und kein E-Sys fuer den Flash notwendig
  (der Flash ist ein nachgebautes HSFZ/UDS-Verfahren). E-Sys wird nur
  gebraucht, wenn ein F15A-Fingerprint oder eine SVK-Reparatur separat
  geklaert werden muss.
- Root-Credential: Das Paket enthaelt die am 26er verifizierte 130.026.001-
  Root-Credential in `pkg/installer/core.py`. Wenn das andere Auto ein
  anderes Passwort hat, per `--password` bzw. `ENTRYNAV_ROOT_PASSWORD`
  setzen. Schlaegt der Root-Login fehl: **nicht erneut flashen**.
- Die Coding-Keys (`pkg/installer/coding_keys.json`) und der L3-Key
  (`pkg/l3keys/l3_00001ABA.py`) sind im privaten Paket enthalten. Nicht
  separat veroefentlichen.

### Dateien

Das braucht der Entwickler aus diesem Paket:

- `pkg/firmware/swfl_00002465_patched.bin` - gepatchte EVFS-SWFL, SHA-256
  `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`
- `pkg/firmware/stock/swfl_00002465.bin.130_026_001` - Stock-Recovery-Image,
  SHA-256 `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`
- `pkg/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0` -
  Stock-Binary fuer Finalize, SHA-256
  `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- `pkg/l3keys/l3_00001ABA.py` - privater L3-Key fuer den Flash
- `pkg/installer/coding_keys.json` - private L3-/NCD-Coding-Keys fuer Restore
- `pkg/scripts/entrynav1_flash_evfs_patch.py` - EVFS-Flash
- `pkg/scripts/entrynav1_finalize_ssh.py` - Finalize (Switch + Stock-Binary)
- `pkg/scripts/entrynav1_debug_ssh.py` - Status und `--cleanup-modes`
- `pkg/scripts/entrynav1_coding_backup_restore.py` - **neu:** Preflight-Backup
  und Coding-Restore (NCD/CPS + `/coding`)
- `pkg/scripts/entrynav1_carplay_probe.py` - CarPlay-Testgates ohne Installation
- `pkg/installer/payload/en1_carplay` (SHA-256
  `1a48c6c0df9a7a993648ae59ec374eaf3bab5de21330095e3a717eef833da953`,
  Manifest 0.1.1) und `pkg/references/upstream-entry-carplay/assets/prova-schermo.h264`
- `pkg/scripts/entrynav1_carplay_install.py` - existiert, **noch nicht
  installieren**; siehe Abschnitt 6

**Nicht verwenden:** `pkg/firmware/rejected/swfl_00002465_patched.bd7346cf.corrupt.bin`.
Der alte Rebuild `bd7346cf...` hatte einen korrupten LZMA-Stream und wurde
noch nie geflasht. Der Flasher lehnt ihn ab.

Alle Dateihashes: `pkg/SHA256SUMS-VERIFIED.txt`.

### Netzwerk

- Laptop-Ethernet auf Link-Local, Beispiel:
  - macOS: `sudo ifconfig <eth> 203.0.113.109 netmask 255.255.0.0`
  - Linux: `sudo ip addr add 203.0.113.109/16 dev <eth>`
  - Interfacename und letzte Oktette anpassen; Gateway bleibt
    `203.0.113.108` (falls das Auto ein anderes Gateway meldet, dieses
    verwenden).
- Kein DHCP, kein Internet notwendig. Der Gateway ist ueber HSFZ TCP 6801
  erreichbar; die HU-IP wird ueber UDS gelesen.
- Alle Befehle in diesem Dokument mit `set -o pipefail` ausfuehren, damit
  `tee` den Exitcode nicht verschleiert.

---

## 3. Paket verifizieren und Umgebung setzen

Vom entpackten Handoff-Verzeichnis aus:

```bash
cd 26-CAR-DEVELOPER-HANDOFF-2026-12-30
shasum -a 256 -c MANIFEST.sha256
export PKG="$PWD/pkg"
export GW=203.0.113.108
export LOCAL=203.0.113.109
python3 --version
```

Vor jedem Lauf: kein `entry-carplay.service` aktiv, kein alter `/tmp`-
Teststand notwendig. Der Preflight-Backup-Befehl ist schreibfrei
(ausser Sitzungswechsel/Auth auf der HU, keine Codierung wird geschrieben).

---

## 4. Ablauf Schritt fuer Schritt

### Schritt 1 - Read-only Identitaet pruefen

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --gateway "$GW" --local-ip "$LOCAL" --key-dir "$PKG/l3keys" \
  --identify-only 2>&1 | tee 01-identify.log
```

Erwartet:

- `L3 key selftest: OK (... 1024-bit)`
- F15A-Fingerprint aus F101 (26er: `20 01 08 8a 04 d2 01 00 00 10 00 00 00`)
- BTLD `BTLD_00001ABA_130_026_001`
- `SWFL_00002465_130_026_001`, `SWFL_00002466_130_026_001`
- CAFD `CAFD_00000DED_003_015_041`
- F15A muss `6E F1 5A` beantworten; sonst bricht der Flasher vor dem Erase ab.

Wenn BTLD, SWFL 2465 oder CAFD fehlen: **STOPP**. Kein Flash auf einem
bereits modifizierten oder falschen F101.

### Schritt 2 - Preflight-Backup der eigenen Codierung (vor dem Flash!)

```bash
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  backup --backup-dir "$PWD/backups" 2>&1 | tee 02-backup.log
```

Erwartet:

- SVK-Liste, F15A, VIN
- `NCD signature valid: True; HUTR: 0x00` (am 26er)
- `BACKUP OK: .../backups/<VIN>-<YYYYMMDD-HHMMSS>`
- `NCD/CPS JSON: entrynav_original_*.json`
- `/coding files: HMI, ExBox, Audio_System, Telefon_Telematik_Online, System_Adjustment, APIX_CID`

Das Backup wird mit Modus 600/700 angelegt und enthaelt:

```text
backups/<VIN>-<timestamp>/
  entrynav_original_*.json     NCD-Gruppen 3000..3007, CPS 37FE, VIN, Signatur
  coding/                      HMI, ExBox, Audio_System, Telefon_Telematik_Online,
                               System_Adjustment, APIX_CID (aus den NCD-Gruppen)
  F101.raw / F101.hex / F101-svk.txt
  metadata.json, SHA256SUMS.txt
```

Backup pruefen und fuer den Restore merken:

```bash
BK=$(ls -dt "$PWD"/backups/*/ | head -1)
export BK
(cd "$BK" && shasum -a 256 -c SHA256SUMS.txt)
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK" --dry-run
```

Erwartet: `VIN in backup` = `dry-run target VIN`, `DRY RUN OK`. Das Backup
extern sichern (z.B. verschluesseltes Laufwerk); es ist fahrzeugspezifisch.
**Ohne gueltiges Backup nicht flashen.**

### Schritt 3 - Firmware offline validieren

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --image "$PKG/firmware/swfl_00002465_patched.bin" \
  --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 \
  --key-dir "$PKG/l3keys" --dry-run 2>&1 | tee 03-dryrun.log
```

Erwartet: `image: ... (30223722 bytes)`, SHA-256 `2e575f98...`,
`DRY RUN OK: image and key are valid; no network traffic sent`.

### Schritt 4 - EVFS-Bootstrap flashen (destruktiv, ca. 26 Minuten)

Nur mit Ladegeraet/Stromversorgung, geparktem Auto, stabilem Laptop.
`set -o pipefail` aktiv. Waehrend des Flashes nichts unterbrechen.

```bash
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --image "$PKG/firmware/swfl_00002465_patched.bin" \
  --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 \
  --key-dir "$PKG/l3keys" --yes-really-flash 2>&1 | tee 04-flash.log
```

Erwartet (26er):

- Spannungsmessung >= 13,0 V, Gate OK
- F15A auto aus F101; Antwort `6E F1 5A`
- `SWFL loaded: len=30223722 stream=30223318 desc=396`
- 7.403 Bloecke, `transferred 7403 blocks in 1546.8s`
- SWE-Descriptor: 1 Block
- CheckMemory: `71 01 02 02 01`
- Reset `11 01`, danach automatisches Post-Flash-Cleanup
- Abschluss `FLASH DONE - wait for reboot`

Bricht der Flasher vor dem Erase ab (z.B. F15A, Spannung, Signatur):
nichts wurde geschrieben; Ursache klaeren, nicht mit Gewalt wiederholen.
Bei Abbruch mitten im Flash: Ladegeraet dran lassen und Recovery-Pfad
(Abschnitt 7) verwenden.

### Schritt 5 - Finalize: Switch 04 86 + Stock-Binary + Reboot

```bash
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" \
  --yes-really-finalize --reboot --evidence "$PWD/finalize.json" \
  2>&1 | tee 05-finalize.log
```

Erwartet:

- Warten auf SSH-Fenster (26er: 61 s nach Flash, 78 s nach Reboot)
- `writing debug switch 04 86`, `switch: 0486`
- Stock-Binary wiederhergestellt, `cmp_rc=0`
- `binary: 85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- `state: "final"`, `status: "debug"`
- Reboot und erneute Pruefung

Ohne SSH-Fenster nach 5 Minuten: **nicht** erneut den Patch flashen.
Recovery-Pfad (Abschnitt 7) oder Stock-Image verwenden.

### Schritt 6 - Display/Backlight pruefen und ggf. residuale Modi loeschen

Der Flasher fuehrt das Post-Flash-Cleanup (`flash mode off`, `28 00`,
`85 01`, Default-Session) seit der Korrektur automatisch aus. Trotzdem
zuerst pruefen:

- Display/Backlight an?
- iDrive-Oberflaeche sichtbar? (Menue kann vor dem Coding-Restore
  reduziert sein - das ist die Coding-Baustelle, nicht das Backlight.)

Wenn das Display dunkel bleibt:

```bash
python3 "$PKG/scripts/entrynav1_debug_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" --cleanup-modes 2>&1 | tee 06-cleanup.log
```

Am 26er brachte genau das das Display sofort zurueck (Nutzerbestaetigung
02:20:34). Danach nicht weiter an HMI/PWM experimentieren. Erst wenn das
Display an ist, mit dem Coding-Restore fortfahren.

### Schritt 7 - Eigene Originalcodierung wiederherstellen (Pflicht!)

Der EVFS-Flash ueberschreibt `/coding` und den SVK. Ohne diesen Schritt
bleiben CAFD/NCD beschaedigt und das Menue reduziert.

```bash
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  restore --backup "$BK" 2>&1 | tee 07-restore-coding.log
```

Der Befehl macht:

1. Backup lokal pruefen (Format, NCD-Signatur, VIN gegen Zielauto; bei
   VIN-Mismatch Abbruch, ausser bewusst `--allow-vin-mismatch`).
2. NCD-Gruppen 3000..3007 + CPS 37FE schreiben, Readback, Signaturpruefung,
   CPS-Commit, Reset der HU.
3. Auf SSH warten; aktuelles `/coding` unter
   `/var/backup-coding-<timestamp>-pre-restore/` sichern.
4. Sechs `/coding`-Dateien aus den NCD-Gruppen hochladen, `chown
   coding:coding`, `chmod 0644`, `sync`, Reboot.
5. Nach dem Reboot verifizieren: CAFD vorhanden, NCD-Signatur gueltig,
   HUTR 00, NCD/CPS identisch zum Backup, `/coding` bytegleich, HMI aktiv.

Erwartet am Ende:

```text
RESTORE OK: CAFD, NCD/CPS and /coding verified; HMI active
```

und danach **Sichtpruefung** des Displays: volles iDrive-Menue mit Telefon,
Navigation, Kontakte, ConnectedDrive, Fahrzeuginfo, Einstellungen.

Hinweise:

- Am 26er wurde zuerst NCD/CPS geschrieben (die unmittelbare Verify-Phase
  lief wegen des Resets in ein Timeout; der Schreibvorgang selbst war OK),
  danach `/coding` und erneut rebootet. Der Wrapper behandelt diesen
  Reset/Timeout-Fall; er verifiziert erst nach dem Warten auf SSH.
- Der Wrapper wurde am 26er im Backup-Pfad und im Restore-**Dry-Run**
  getestet; der vollstaendige Wrapper-Restore wurde dort nicht noch einmal
  separat ausgefuehrt. Die darin verwendeten Einzelschritte
  (`coding.restore_backup`, `/coding`-Upload, Reboot, Readback) wurden am
  26er manuell erfolgreich ausgefuehrt.
- Falls der Wrapper nicht bis `RESTORE OK` kommt: Log lesen, nicht flashen.
  Pruefen: F101 enthaelt CAFD; NCD-Signatur gueltig; `/coding`-Groessen und
  -Hashes; HMI aktiv. Details in Abschnitt 7.
- **Kein `SetMMFactoryCoding`** als Ersatz: das kopiert nur generische
  Default-/MMFactory-Saetze und stellt die fahrzeugspezifische Codierung
  nicht wieder her.

### Schritt 8 - Stabilen Endzustand verifizieren

```bash
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" \
  --check-only 2>&1 | tee 08-final-check.log
```

Erwartet: `state: "final"`, `switch_hex: "0486"`, `binary_sha256:
85d94a...`, `status: "debug"`, HMI aktiv. Zusaetzlich:

- Sichtpruefung: volles Menue (siehe Schritt 7).
- `entry-carplay.service` ist **nicht** vorhanden (`unknown`); kein
  `/var/local/data/EntryCarPlay`.
- F101: CAFD vorhanden; `SWFL_00002465` ist der bekannte Platzhalter
  `TYPE_46_46464646_070_070_070` (offener Punkt, siehe Abschnitt 9).
- NCD-Signatur gueltig; HUTR 00.
- Kein erneuter Flash notwendig.

---

## 5. CarPlay-Teststrecke (ohne Installation)

**Voraussetzung:** Display/Backlight ist an, das volle Menue ist wieder da,
kein `entry-carplay.service` aktiv. QEMU kann diesen Test nicht ersetzen
(Abschnitt 6).

Die Probe laedt nur `en1_carplay` und den Testclip nach
`/tmp/entry-carplay`; sie installiert keinen Dienst und schreibt nicht nach
`/var`. Ein Neustart entfernt den Teststand.

### 5.1 Ohne iPhone: Chip, ACP und Testclip

```bash
python3 "$PKG/scripts/entrynav1_carplay_probe.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --gates i2c,acp,display --evidence "$PWD/probe-display.json" \
  2>&1 | tee 09-probe-display.log
```

Erwartet (26er):

- `i2c`: Apple-Chip auf `/dev/i2c-0` 0x10 antwortet (Version z.B. `03`);
  `/dev/i2c-0` 0x11 und andere Busse antworten nicht.
- `acp`: `version 0x03 (2.0B), protocol 2.0`, `certificate 908 bytes`,
  Exit 0.
- `display`: 10-Sekunden-Testclip, ***visuelle Bestaetigung noetig***.
  Das Skript fragt `Did the test clip appear on the head-unit screen? [y/N]`.

Der Probe wertet beim Display-Gate jetzt auch GStreamer-stderr aus:
`Output caps are unfixed`, `pipeline doesn't want to preroll` oder
`does not take pictures any more` lassen das Gate fehlschlagen, auch wenn
`en1_carplay` Exit 0 liefert. Das war beim ersten Lauf am 26er der Fall und
ist korrigiert.

**Wichtig:** Der Testclip wurde am 26er nie bei eingeschaltetem Display
gesehen, weil alle Laeufe in der Dunkelphase lagen. Ob er sichtbar ist, ist
offen. Ein sichtbarer Clip ist das Display-Gate; erst danach iPhone-Test.
Wenn kein Clip erscheint: GStreamer-stderr, X-Fensterliste und Sink
untersuchen; HMI kontrolliert stoppen und andere Sinks testen. Nicht
vorschnell ein HMI-Plugin als Ursache annehmen.

### 5.2 Mit iPhone: Scan + Video

iPhone mit Lightning-/passendem Kabel in die Armlehne, entsperren,
"Vertrauen"/CarPlay erlauben. Dann:

```bash
python3 "$PKG/scripts/entrynav1_carplay_probe.py" \
  --gateway "$GW" --local-ip "$LOCAL" \
  --gates scan,i2c,acp,display,video --evidence "$PWD/probe-video.json" \
  2>&1 | tee 10-probe-video.log
```

- `scan`: iPhone/USB-Konfigurationen; ohne iPhone scheitert dieses Gate
  (deshalb oben `i2c,acp,display`).
- `acp`: Chip-Zertifikat; `scan` und `acp` sind ohne/mit iPhone moeglich.
- `display`: Testclip (kein iPhone noetig).
- `video`: echte CarPlay-Projektion vom iPhone. Nur starten, wenn der
  Testclip sichtbar war und das Display stabil ist.

Die Payload hat **kein** iDrive-Menue-Plugin. Ein Start erfolgt ueber den
Probe-Befehl; eine dauerhafte automatische Installation ist nicht
eingerichtet.

### 5.3 Kein Service-Install jetzt

`entrynav1_carplay_install.py --install` erst verwenden, wenn:

1. der Testclip bei eingeschaltetem Display sichtbar ist,
2. der iPhone-Video-Test (mindestens Sichtbarkeit) bestanden ist,
3. die HMI-/Layer- und Alltagsintegration fuer EntryNav1 geklaert ist.

Das Upstream-`EntryCarPlayDW` ist ein **EntryNav2**-HMI-Plugin. Das im
Projekt gepruefte EntryNav1-Plugin aus `entrynav-ccap` hat eine unpassende
ABI und darf nicht geladen werden. Ein einfaches Kopieren von
`EntryCarPlayDW` ist kein EntryNav1-Fix.

---

## 6. QEMU: was geht und was nicht

| Umgebung | Was getestet wurde | Kann CarPlay-/Display-Test? |
|---|---|---|
| Windows-11-QEMU-VM auf dem Server | Installer-CMD, Demo-/Nicht-Demo-Server, FLIC-Vorbereitung | **Nein.** Keine EntryNav1, kein Apple-Chip, kein iDrive-Display, keine USB-/iAP2-Kette |
| `qemu-arm-static` | Payload startet, meldet `800x480 at 30 fps`; scheitert an fehlendem `/dev/i2c-0` | **Nein.** Kein iPhone, kein `/dev/nvhost-ctrl`, kein X11/EGL/OMX |
| `research/carplay-display-2026-12-25/qemu` | LayerManager/Xvfb-Forschung | **Nein.** Kein CarPlay-Bildtest |
| Mathis-MINI-QEMU-Harness | USB/NCM-Tests; Endpunkt `iAP2 identification and MFi absent` | **Nein.** Kein Video |

Es gibt keine vorhandene QEMU-Umgebung, in der CarPlay laeuft oder die
Testclip-Sichtbarkeit geprueft werden kann. Fuer den Testclip braucht man
die echte EntryNav1 mit Display und Root-SSH; fuer echte CarPlay-Projektion
zusaetzlich ein iPhone. Ein Tegra-/OMX-/Display-Emulator waere ein eigenes
grosses Projekt.

---

## 7. Stop-Bedingungen und Recovery

### F15A / SVK / Firmware

- **Falsche Firmware / falsches BTLD / falscher EVFS-Stand:** STOPP, nicht
  flashen. Das Image ist nur fuer SWFL 00002465 130.026.001.
- **F15A antwortet nicht `6E F1 5A`:** Der Flasher bricht vor dem Erase ab.
  Das Auto hat einen anderen SVK-/Fingerprint. F15A per E-Sys-Trace
  ermitteln und explizit setzen; nicht raten, nicht mit `--f15a` blind
  wiederholen. Ein anderer F15A kann legitim sein (z.B. 24 statt 23
  SVK-Eintraege).
- **Spannungs-Gate unter 13,0 V:** Laden, nicht mit `--skip-voltage-check`
  umgehen (nur Bench-Netzteil).
- **Flasher bricht vor dem Erase ab:** Nichts geschrieben; Ursache klaeren.

### Abbruch mitten im Flash / kein SSH

- Ladegeraet dran lassen, nicht panisch mehrfach flashen.
- Wenn die HU noch F101/BTLD beantwortet: **Stock-SWFL** `6ed24c...`
  (nicht den Patch) mit dem normalen Recovery-Flash bzw. E-Sys
  zurueckspielen. Der Stock-Recovery-Pfad ist vorbereitet, aber am 26er
  nicht ausgefuehrt; vorher `--help` und Runbook pruefen. Falls die HU
  nicht mehr weit genug bootet, um F101/BTLD zu antworten:
  `--assume-btld 00001ABA` mit **explizitem** `--f15a "<13 Bytes>"` und
  dem Stock-Image. Nur mit gespeichertem F15A; niemals raten.
- Kein SSH-Fenster nach dem Flash: bis 5 Minuten warten. Reboot-Schleife
  oder kein SSH trotz bestandenem F15A: Stock-Recovery, nicht den Patch
  erneut flashen.
- SSH-Fenster, aber Root-Login schlaegt fehl: Root-Credential pruefen
  (`ENTRYNAV_ROOT_PASSWORD`/`--password`); **nicht** erneut flashen.
- Nach Finalize: `state: final`, `switch: 0486`, Stock-Binary-Hash und
  `status: debug` pruefen. Abweichung: nicht blind rebooten; Dateien
  erneut hochladen/pruefen oder Stock-Recovery.

### Display dunkel

- Zuerst `entrynav1_debug_ssh.py --cleanup-modes` (Abschnitt 4, Schritt 6).
- Am 26er war die Ursache residualer Flash-/CommunicationControl-Zustand
  (`28 01 01`, Flash-Modus), nicht CarPlay und nicht das Backlight-PWM.
- Nicht mit HMI-Stopp/PWM-Experimenten weitermachen, solange das Display
  aus ist. Kein erneuter Flash wegen eines dunklen Displays.
- Der Flasher erledigt das Cleanup inzwischen automatisch.

### Reduziertes Menue / fehlende CAFD / ungueltige NCD

- Ursache: EVFS-Flash hat `/coding` und SVK ueberschrieben.
- Der Coding-Restore aus dem eigenen Preflight-Backup ist der Weg
  (Abschnitt 4, Schritt 7). NCD/CPS allein bringt CAFD und Signatur zurueck;
  die `/coding`-Dateien muessen zusaetzlich aus den NCD-Gruppen 3000..3005
  geschrieben werden. Erst beides zusammen brachte am 26er das volle Menue.
- Kein `SetMMFactoryCoding` als Ersatz.
- F101-Platzhalter fuer `SWFL_00002465` bleibt auch nach erfolgreichem
  Coding-Restore bestehen; CAFD/Menue sind dann korrekt. Reparatur nur
  ueber E-Sys/SVKManager, kein erneuter EVFS-Flash dafuer.

### Testclip nicht sichtbar / CarPlay-Probleme

- Display/Backlight an? `--gates i2c,acp,display` mit sichtbarer
  Bestaetigung laufen lassen.
- GStreamer-stderr pruefen (Caps, Preroll, `no picture`), X-Fensterliste
  waehrend der Wiedergabe, ggf. HMI kontrolliert stoppen.
- ACP ohne NEON ist verifiziert; der alte Payload crashte mit
  `Illegal instruction` (`vmov.i32 q8`). Der NEON-freie Payload ist im
  Paket.
- `scan` ohne iPhone scheitert erwartungsgemaess mit `no Apple device`.
- Apple-Chip: `/dev/i2c-0` 0x10. Wenn belegt, `ceconn` pruefen; nicht auf
  gut Glueck andere Adressen raten.
- Kein Service installieren, solange das Display-Gate offen ist.

---

## 8. Was der Test am 26er gezeigt hat - und was nicht

**Bestaetigt:**

- Raw-HSFZ/UDS-EVFS-Flash mit `2e575f98...` funktioniert auf dem 26er.
- F15A auto aus F101 funktioniert; 7.403 Bloecke; CheckMemory
  `71 01 02 02 01`; Reset.
- Finalize auf Switch `04 86` + Stock-Binary + Root-SSH funktioniert.
- Residualer Flash-/CommControl-Zustand kann das Backlight ausschalten;
  Cleanup bringt es zurueck.
- EVFS-Flash zerstoert `/coding` + SVK; NCD/CPS-Restore + `/coding` aus
  NCD-Gruppen stellt CAFD, NCD-Signatur und volles Menue wieder her.
- ACP funktioniert mit NEON-freiem Payload; Apple-Chip antwortet.
- QEMU ist kein Ersatz fuer Display-/CarPlay-Test.

**Nicht bestaetigt / offen:**

- Testclip-Sichtbarkeit bei eingeschaltetem Display (alle Tests waren in
  der Dunkelphase; der eine dokumentierte 01:38-Lauf scheiterte an alten
  GStreamer-Caps, der Payload-Exitcode 0 war kein Sichtbarkeitsnachweis).
- HMI-/Layer-Integration fuer CarPlay auf EntryNav1.
- iPhone-Video, Audio, Mikrofon, Touch, Knob im CarPlay-Betrieb.
- Dauerhafte Service-Installation.
- F101-Eintrag `SWFL_00002465` (Platzhalter `TYPE_46`).
- Reproduzierbarkeit auf einem zweiten Fahrzeug (dieses Handoff ist die
  Vorlage; der zweite Lauf ist der eigentliche Test).

**Nicht Teil dieses Handoffs:** das Coding-Backup des 26ers. Es ist
fahrzeugspezifisch und darf nicht auf andere Autos geschrieben werden.
Jeder Entwickler erzeugt sein eigenes Backup mit Schritt 2.

---

## 9. Offene Punkte und naechste Schritte

1. **Testclip bei eingeschaltetem Display erneut testen** (Abschnitt 5.1).
   Das ist der kleinste offene Gate und braucht kein iPhone.
2. Danach iPhone-Test `scan`/`acp`/`video` mit NEON-freiem Payload.
3. HMI-/Layer-Integration fuer EntryNav1 klaeren; `EntryCarPlayDW` ist
   EntryNav2, `entrynav-ccap`-Plugin ist ungeprueft/ABI-inkompatibel.
4. F101-SVK-Reparatur fuer `SWFL_00002465` separat per E-Sys/SVKManager.
5. Erst danach Service-Installer/Alltagsbetrieb; Rollback-Weg existiert im
   Installer (`entrynav1_carplay_install.py --rollback`), wurde aber in
   diesem Lauf nicht benoetigt.

---

## 10. Kommando-Kurzfassung

```bash
set -o pipefail
cd 26-CAR-DEVELOPER-HANDOFF-2026-12-30
shasum -a 256 -c MANIFEST.sha256
export PKG="$PWD/pkg"
export GW=203.0.113.108       # eigenes Gateway
export LOCAL=203.0.113.109     # eigene Laptop-ENET-IP

# 1 read-only identity
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --gateway "$GW" --local-ip "$LOCAL" --key-dir "$PKG/l3keys" --identify-only

# 2 own coding backup + validation
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" backup --backup-dir "$PWD/backups"
BK=$(ls -dt "$PWD"/backups/*/ | head -1)
(cd "$BK" && shasum -a 256 -c SHA256SUMS.txt)
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK" --dry-run

# 3 offline validation
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --image "$PKG/firmware/swfl_00002465_patched.bin" --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 --key-dir "$PKG/l3keys" --dry-run

# 4 flash (destructive, ~26 min, charger!)
python3 "$PKG/scripts/entrynav1_flash_evfs_patch.py" --gateway "$GW" --local-ip "$LOCAL" --image "$PKG/firmware/swfl_00002465_patched.bin" --expect-sha256 2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2 --key-dir "$PKG/l3keys" --yes-really-flash

# 5 finalize
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" --yes-really-finalize --reboot --evidence "$PWD/finalize.json"

# 6 only if display stays dark
python3 "$PKG/scripts/entrynav1_debug_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --cleanup-modes

# 7 restore own coding
python3 "$PKG/scripts/entrynav1_coding_backup_restore.py" --gateway "$GW" --local-ip "$LOCAL" restore --backup "$BK"

# 8 final check + visual full menu
python3 "$PKG/scripts/entrynav1_finalize_ssh.py" --gateway "$GW" --local-ip "$LOCAL" --stock-binary "$PKG/extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0" --check-only

# 9 CarPlay no-iPhone display/ACP probe (display/backlight ON!)
python3 "$PKG/scripts/entrynav1_carplay_probe.py" --gateway "$GW" --local-ip "$LOCAL" --gates i2c,acp,display --evidence "$PWD/probe-display.json"

# 10 only after visible clip and with iPhone
# python3 "$PKG/scripts/entrynav1_carplay_probe.py" --gateway "$GW" --local-ip "$LOCAL" --gates scan,i2c,acp,display,video --evidence "$PWD/probe-video.json"
```

---

## 11. Referenzen

- `EXTRAS/CAR26-FLASH-RUN-2026-12-30.md` - Abschlussbericht inkl.
  Korrektur-Nachtrag (Coding-Restore, Display, QEMU-Grenzen)
- `EXTRAS/CAR26-CODING-RESTORE-2026-12-30.md` - Coding-Restore-Bericht
- `EXTRAS/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md` -
  warum "Testclip nicht sichtbar" nicht belegt war
- `pkg/docs/26-CAR-DOSSIER-2026-12-30.md` - vollstaendige Analyse und
  Evidenz
- `pkg/docs/26-FIRST-RUN-2026-12-30.md` - urspruengliches Runbook
- `pkg/README-26-BOOTSTRAP.md` - Paket-Kurzanleitung
- GitHub: `https://github.com/lerngaertenforchheim/carplay-f31-entrynav`
  (HEAD bei Handoff: `6842dcd` bzw. der Commit mit diesem Handoff)

Dieses Dokument ist eine Anleitung, keine Garantie. Der zweite Lauf auf
einem weiteren Fahrzeug ist ein eigenes Risiko und muss mit eigenem Backup,
Ladegeraet und Recovery-Bereitschaft erfolgen.
