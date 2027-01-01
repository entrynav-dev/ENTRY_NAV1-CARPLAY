# 26er Coding-Restore nach EVFS-Flash (2026-12-30)

## Symptom

Nach dem EVFS-Bootstrap zeigte die HU nur Multimedia, Radio, BMW Services,
Vehicle information und Settings. Telefon, Navigation, Kontakte und
ConnectedDrive fehlten.

- F101: 22 Eintraege; `CAFD_00000DED_003_015_041` fehlte;
  `SWFL_00002465` war durch `TYPE_46_46464646_070_070_070` ersetzt.
- NCD-Signatur: ungueltig.
- Aktivsatz `/coding` war byteidentisch mit den Stock-Defaults.

## Ursache

Der rohe EVFS-Flash schreibt das komplette EVFS-Image und ueberschreibt damit
die fahrzeugspezifischen `/coding`-Dateien und den SVK. Ein direktes NCD-
Schreiben stellt CAFD/Signatur wieder her, aber nicht die `/coding`-Dateien.

## Fix (aus dem Backup vom 2026-12-28)

Backup: `re/car26-coding-backup-20261228/entrynav_original_20261228-174109.json`
(HUTR 00, gueltige NCD-Signatur, CPS).

1. NCD+CPS schreiben: `coding._restore_from_backup` mit Gateway
   `203.0.113.108`, Local-IP, beiden Keys, Reset. CAFD und NCD-Signatur
   waren danach wieder gueltig.
2. `/coding` aus den NCD-Gruppen rekonstruieren (gleiche Laengen und Inhalte):

   | DID | Datei | Bytes |
   |---|---|---|
   | 3000 | HMI | 152 |
   | 3001 | ExBox | 151 |
   | 3002 | Audio_System | 150 |
   | 3003 | Telefon_Telematik_Online | 150 |
   | 3004 | System_Adjustment | 150 |
   | 3005 | APIX_CID | 150 |

   Dateien als `root` schreiben, `chown coding:coding`, `chmod 644`, `sync`,
   Reboot.
3. Ergebnis: volles Menue wieder da (Screenshot
   `automotive/jobs/2026-12-30_f31-car26-bootstrap/evidence/2026-12-30-menu-after-coding-files.png`).

## Regeln fuer weitere EVFS-Flashes

- Vorher NCD+CPS **und** `/coding` sichern.
- Nach dem Flash beides wiederherstellen; `SetMMFactoryCoding` kopiert nur
  generische MMFactory-/Default-Saetze und ist kein Ersatz fuer die
  fahrzeugspezifische Codierung.
- Der SVK-Eintrag fuer SWFL 00002465 bleibt ein `TYPE_46`-Platzhalter; CAFD,
  NCD und Menue sind korrekt. Die SVK-Reparatur dieses einen Eintrags ist
  offen (E-Sys/SVKManager).
- HUTR ist wieder 00; Root-SSH ueber den Debug-Switch 04 86 bleibt aktiv.
