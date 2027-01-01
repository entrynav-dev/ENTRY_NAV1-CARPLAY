# Update: Flash-Probleme am 26er und ihre Loesungen (2026-12-30)

Fahrzeug: eigener F31 LCI 316d, HU_ENTRYNAV, SW 130.026.001,
23 SVK-Eintraege. Stand: 2026-12-30 nach dem EVFS-Bootstrap.

Dieses File listet **jedes bekannte Problem** rund um den 26er-EVFS-Flash
mit **Symptom, Ursache, Loesung und Status**. Es ergaenzt
[CAR26-FLASH-RUN-2026-12-30.md](CAR26-FLASH-RUN-2026-12-30.md),
[CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md](CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md),
[CAR26-CODING-RESTORE-2026-12-30.md](CAR26-CODING-RESTORE-2026-12-30.md) und
[CAR26-DEVELOPER-HANDOFF-2026-12-30.md](CAR26-DEVELOPER-HANDOFF-2026-12-30.md).
Alle Loesungen sind am 26er umgesetzt; die Tool-Fixes stehen in den Skripten.

## Kurzfassung (6 Probleme, alle geloest)

| # | Problem | Loesung | Status |
| --- | --- | --- | --- |
| 1 | Falscher/fehlender F15A-Fingerprint | F15A automatisch aus F101-Header | geloest, im Flasher |
| 2 | BTLD-Vergleich schlug fehl | numerischer Vergleich | geloest, im Skript |
| 3 | Korrupte Patch-SWFL (`bd7346cf...`) | validen Rebuild `2e575f98...` nutzen | geloest, gesperrt |
| 4 | Spannung unter 13 V | Ladegeraet/Motor; Gate bricht ab | geloest |
| 5 | Display/Backlight nach Flash aus | `post_flash_cleanup` / `--cleanup-modes` | geloest, automatisch |
| 6 | Menue reduziert, CAFD weg, NCD ungueltig | NCD+CPS und `/coding` aus Backup | geloest |

## 1. F15A passt nicht / Flash bricht vor dem Loeschen ab

- **Symptom:** Flasher bricht vor `Erase` ab, weil F15A nicht `6E F1 5A`
  antwortet; die Referenz-Fingerprints `2e f1 5a 26 12 29 8f ...` gehoeren
  zum Referenzauto, nicht zum 26er.
- **Ursache:** Der 13-Byte-F15A-Fingerprint ist fahrzeug-/SVK-abhaengig und
  wurde vorher fest aus dem Referenzlauf gesendet.
- **Loesung:** `--f15a auto` (Default) liest den 13-Byte-Fingerprint aus dem
  F101-Header (`body[4:17]`). Am 26er:
  `20 01 08 8a 04 d2 01 00 00 10 00 00 00`. Der Flasher sendet ihn und bricht
  vor dem Erase ab, wenn keine `6E F1 5A`-Bestaetigung kommt.
- **Fallback bei fehlendem F101:** `--assume-btld 00001ABA` zusammen mit
  explizitem `--f15a "<13 Bytes>"` und **nur** dem Stock-Recovery-Image
  (`6ed24c...`). Niemals blind raten oder mit `--f15a` wiederholen.
- **Status:** geloest, im Flasher. Details:
  [BOOTSTRAP-CORRECTION](CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md) Abschnitt 1.

## 2. BTLD-Vergleichsbug in Stage 0

- **Symptom:** Stage 0 bricht ab, obwohl BTLD `00001ABA` passt.
- **Ursache:** `expect_btld.upper().lstrip("0X")` entfernte auch die
  fuehrenden Nullen (`00001ABA` -> `1ABA`).
- **Loesung:** numerischer Vergleich `int(str(expect_btld), 16)`.
- **Status:** geloest, im Skript `entrynav1_debug_ssh.py`.

## 3. Korrupte Patch-SWFL (`bd7346cf...`) nicht flashbar

- **Symptom:** `xz -t` und Python-LZMA melden `Compressed data is corrupt`.
- **Ursache:** Der Builder nutzte `lzma.compress(..., FORMAT_ALONE)` mit
  EOS-Marker und schrieb danach die Groesse in den Header um; dieser
  Header-Rewrite machte den Stream ungueltig.
- **Loesung:** Korrigierter Builder `build_evfs_patched_swfl_fixed.py` mit
  liblzma LZMA1EXT ohne EOPM ueber `tools/lzma1_noeos.c`. Gueltiger Rebuild:
  - Patch-SWFL `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`
  - UBI `4ca5737b7bf913d0e171063ad4bcc33260137965f9cd5c25b0cae78158bf89bc`
  - Patch-ELF `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0`
  - Stock-ELF `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- **Schutz:** `bd7346cf...` ist im Flasher gesperrt (`REJECTED_IMAGES`).
  Die 631 Nullbytes Padding sind beabsichtigt; `xz -t` (One-Shot) lehnt sie
  ab, der Streaming-Decoder (Bootloader-Pfad) liefert `eof=True` und die
  UBI `4ca5737b...` korrekt.
- **Status:** geloest. Details:
  [BOOTSTRAP-CORRECTION](CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md) Abschnitt 3.

## 4. Spannungs-Gate

- **Symptom:** Flash startet nicht; Abbruch bei 11,80 V.
- **Ursache:** Zwei DME-Messungen (OBD `01 42`) im Abstand von 2 s; unter
  13,0 V wird vor jeder Session-Aenderung abgebrochen.
- **Loesung:** Ladegeraet anschliessen oder Motor laufen lassen (am 26er
  14,90-14,96 V bei ca. 925 U/min). `--skip-voltage-check` nur fuer Bench.
- **Status:** geloest. Verlauf: [FLASH-RUN](CAR26-FLASH-RUN-2026-12-30.md).

## 5. Display/Backlight nach dem Flash aus

- **Symptom:** HU bootet, HMI rendert, aber Display/Backlight bleibt dunkel;
  `m_eStatusPowerMode=0`.
- **Ursache:** Der Raw-EVFS-Flash hinterlaesst E-Sys-Prepare-for-Flash-Zustand
  (`flash mode`, `28 01 01` CommunicationControl Rx an/Tx aus), der nicht
  zurueckgenommen wurde.
- **Loesung:** Cleanup-Sequenz `flash mode off` (`31 01 0F 0C 00`),
  `comm normal 68 00` (`28 00 01`), `DTC on c5 01` (`85 01`),
  Rueckkehr in Default-Session. Am 26er kam das Display sofort zurueck
  (02:20:34, Nutzer bestaetigt).
- **Automatisiert:** `scripts/entrynav1_flash_evfs_patch.py` fuehrt den
  Cleanup nach dem Reset automatisch aus (`post_flash_cleanup`).
  Manuell: `python3 scripts/entrynav1_debug_ssh.py --gateway <gw>
  --local-ip <ip> --cleanup-modes`.
- **STOP:** Kein HMI-/PWM-Experiment und kein erneuter Flash bei dunklem
  Display; zuerst Cleanup.
- **Status:** geloest. Details: [FLASH-RUN](CAR26-FLASH-RUN-2026-12-30.md)
  Abschnitt 1 und [FIRST-RUN](../docs/26-FIRST-RUN-2026-12-30.md) 5b.

## 6. Menue reduziert, CAFD fehlt, NCD ungueltig

- **Symptom:** Nach dem Flash nur Multimedia, Radio, BMW Services,
  Vehicle information, Settings; F101 22 statt 23 Eintraege; CAFD
  `00000DED_003_015_041` fehlt; SWFL 00002465 durch
  `TYPE_46_46464646_070_070_070` ersetzt; NCD-Signatur ungueltig; `/coding`
  ist der generische Defaultsatz.
- **Ursache:** Der rohe EVFS-Flash ueberschreibt die fahrzeugspezifische
  `/coding`-Ablage und den SVK. NCD-Schreiben allein stellt CAFD/Signatur
  wieder her, aber nicht die `/coding`-Dateien.
- **Loesung (Reihenfolge):**
  1. NCD + CPS aus dem Backup vom 2026-12-28 schreiben
     (`coding._restore_from_backup`; alle DIDs 3000..3007, Signatur, CPS,
     Reset).
  2. `/coding` aus den NCD-Gruppen rekonstruieren:
     3000->HMI 152 B, 3001->ExBox 151 B, 3002->Audio_System 150 B,
     3003->Telefon_Telematik_Online 150 B, 3004->System_Adjustment 150 B,
     3005->APIX_CID 150 B; `chown coding:coding`, `chmod 0644`, `sync`,
     Reboot.
  - Gefuehrt ueber `scripts/entrynav1_coding_backup_restore.py restore
    --backup <BK>`; `SetMMFactoryCoding` ist **kein** Ersatz.
- **Wichtig fuer jeden weiteren Flash:** Vorher NCD/CPS **und** `/coding`
  sichern (`scripts/entrynav1_coding_backup_restore.py backup`); danach
  beides zurueckschreiben.
- **Offen:** Der F101-SVK-Eintrag fuer `SWFL_00002465` bleibt der
  `TYPE_46`-Platzhalter; CAFD und Menue sind wieder korrekt. Reparatur des
  einen SVK-Eintrags nur ueber E-Sys/SVKManager; kein erneuter EVFS-Flash.
- **Status:** geloest. Details: [CODING-RESTORE](CAR26-CODING-RESTORE-2026-12-30.md).

## Weitere Flash-Begleiter (kein Fehler des Flashes, aber wichtig)

- **CheckMemory `71 01 02 02 01`:** erwartete Mismatch-Antwort, weil der
  Stock-SWE-Descriptor erhalten bleibt. Kein Fehler.
- **ACP-Crash `Illegal instruction` (`vmov.i32 q8`):** NEON auf Cortex-A9
  ohne NEON; NEON-freier Rebuild besteht ACP (Chip 0x03/2.0B, Zertifikat
  908 B). Kein Flash-Problem.
- **Testclip-Sichtbarkeit:** Alle Tests liefen, waehrend das Display aus war;
  die fruehere "keine HMI-Anbindung"-Erklaerung ist nicht belegt. Erst bei
  eingeschaltetem Display neu testen; `EntryCarPlayDW` ist EntryNav2.
- **Kein SSH-Fenster nach dem Flash:** bis 5 Minuten warten. Reboot-Schleife
  oder kein SSH trotz `6E F1 5A`: Stock-Recovery `6ed24c...`, nicht erneut
  den Patch flashen.
- **Flasher bricht vor dem Erase ab:** nichts geschrieben; Ursache klaeren.
- **Kein Root-Login bei SSH-Fenster:** Root-Credential pruefen
  (`--password`/`ENTRYNAV_ROOT_PASSWORD`), nicht erneut flashen.

## Aktueller Zustand des 26ers (nach dem Flash-Lauf)

- HUTR 00 (nach Coding-Restore), NCD gueltig, CAFD vorhanden, volles Menue,
  `/var/opt/firewall/switch = 04 86`, Stock-Binary `85d94a...`,
  Root-SSH (OpenSSH 5.2), status `debug`, Zustand `final`.
- Display/Backlight an (bestaetigt).
- CarPlay nicht installiert; kein `entry-carplay.service`, kein
  `/var/local/data/EntryCarPlay`.
- IP aendert sich bei jedem Boot (zuletzt 203.0.113.172).
- Kein erneuter EVFS-Flash notwendig.

## Evidenz

- [FLASH-RUN-2026-12-30.md](CAR26-FLASH-RUN-2026-12-30.md)
- [BOOTSTRAP-CORRECTION-2026-12-30.md](CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md)
- [CODING-RESTORE-2026-12-30.md](CAR26-CODING-RESTORE-2026-12-30.md)
- [DEVELOPER-HANDOFF-2026-12-30.md](CAR26-DEVELOPER-HANDOFF-2026-12-30.md)
- [26-FIRST-RUN-2026-12-30.md](../docs/26-FIRST-RUN-2026-12-30.md)
- Logs/Evidenz im Flash-Lauf: `logs/stage2-flash-20261230-010819.log`,
  `logs/flash-cleanup-20261230-022034.log`,
  `evidence/2026-12-30-final-display-restored.json`,
  `evidence/2026-12-30-menu-after-coding-files.png`.
