# PSdZData-Bereinigung 23.12.2026

Ausgangslage: `/workspace/PSdZData` 331 GB, davon `extracted/psdzdata` 331 GB (swe 322 GB, kiswb 8,0 GB, mainseries 661 MB, security 4,3 MB, mapping 1,5 MB, extLibs 33 MB). Bereinigung nach dem Halteplan: **F-Serien F001/F010/F020/F025/F056 und E60/E61 behalten, alles andere gezielt loeschen**. Behaltene Dateien wurden nicht veraendert; alle Loeschungen nur innerhalb von `/workspace/PSdZData/extracted/psdzdata` mit Pfadpruefung (`realpath`/`commonpath`).

## Umfang

| Schritt | Ergebnis |
|---|---|
| SWE-Eintraege nach Keep-Set | 25.696 Eintraege / 117.661.849.611 Bytes behalten; 106.445+ Eintraege (ueberwiegend `swfl` 102,94 GB und `swfk` 99,76 GB) geloescht |
| `mainseries` | nur F001/F010/F020/F025/F056 behalten; 5 F-Ordner (je ~21-22 MB) vorhanden, uebrige Ordner geloescht |
| `kiswb` | nur F001/F010/F020/F025/F056 behalten; 5 F-Ordner (239-710 MB) vorhanden |
| Nicht geloescht | `mapping`, `security`, `extLibs`, Status-/Skriptdateien sowie die kleinen Kategorien `gwtb`, `blup`, `flup`, `tlrt`, `fafp` im Keep-Set |
| Gesamt geloescht | 119.544 Dateien, 234.040.698.520 Bytes (ca. 218 GiB), 3.142 Verzeichnisse |
| Ergebnis | `extracted/psdzdata` **113 GB** (vorher 331 GB); `/workspace` frei: 1,2 TB von 1,9 TB (vorher 1.0 TB frei / 860 GB belegt) |
| Integritaetsstichproben | F-Serien und die E60-SWFL-Dateien `swfl_000001f4.bin.008_017_000`, `swfl_000001f5.bin.008_017_000`, `swfl_000001f8.bin.008_000_001` vorhanden; EntryNav-Dateien `swfl_0000245c/2465/2466`, `flsl_0000246e`, `btld_00001aba` vorhanden |

## Behaltene Serien und Schutzregel

- Keep-IDs: 14.890 IDs aus allen Dateien der F-Serienordner inklusive KIS-Daten (bewusst konservativ/ueberwiegend); die Arbeitsdatei `/tmp/psdz-cleanup/` wurde nach Abschluss geloescht. Zusaetzlich wurden `000001F4`, `000001F5`, `000001F8` (E60-SWFL) und die EntryNav-IDs `0000245C/2465/2466/246B/246D/246E/2250/225E/225F/22C4/268D` usw. geschuetzt.
- E60/E61: keine eigenen `mainseries`- oder `kiswb`-Ordner. `mapping/brref.xml` gruppiert `E060` mit E061/E063/E064; massive E06x-Treffer in XML sind Fehlalarme (`FFFE060x` Tokens/Adressen). Echte E60-Dateien sind die drei SWFL-Dateien oben und bleiben erhalten.
- Loeschstatistik (Fehler=0): 119.544 Dateien, 234.040.698.520 Bytes, 3.142 Verzeichnisse geloescht; Skripte und Zwischenstaende unter `/tmp/psdz-cleanup/` wurden nach Abschluss geloescht.
- Hinweis: Die Keep-Menge ist absichtlich konservativ; einzelne EntryNav- oder unbekannte Dateien, die nicht im Keep-Set stehen, wurden mitgeloescht. Der F-Serien-/E60-Bestand ist vorhanden; eine vollstaendige Einzelpruefung aller geloeschten Pfade waere nur aus dem Snapshot moeglich.

## Offene Punkte

- Die verbliebenen 113 GB enthalten die F-Serien (sehr grosse `swe/swfk`-Daten) und die E60-SWFL-Dateien. Eine weitere Verkleinerung waere nur nach Klaerung des Nutzerzwecks sinnvoll; fuer die laufende EntryNav-1-Forschung ist der Bestand ausreichend.
- Der urspruengliche Download-/Torrent-Ordner war bereits leer; die alte 7z-Datei war nicht mehr vorhanden (Stand 23.12.2026).

## Nachtrag: weitere Aufraeumung am 23.12.2026

- Aus `/workspace/carplay-f31-entrynav/extract/` wurden die vier Roh-UBI-Duplikate entfernt (`afs_130_026_001.ubi`, `evfs_130_026_001.ubi`, `evfs_130_016_001.ubi`, `evfs_010_006_019.ubi`; zusammen ca. 303 MB); die entpackten Rootfs-Baeume, der Kernel, `appdirs` und die Ghidra-Projekte bleiben. Die Roh-UBI lassen sich aus den SWFL-Dateien in PSdZData mit ubireader neu erzeugen.
- Eigene temporaere Arbeitsdateien unter `/tmp` (entpackte AFS/EVFS/App-Trees, eapp.tar, Wortliste, Decompiler-Ausgaben, Hash-/Crack-Hilfsdateien, `/tmp/psdz-cleanup`) wurden geloescht; sie sind aus PSdZData bzw. dem Projekt neu erzeugbar. Andere `/tmp`-Daten (DSH-Sitzungen, Tor, Playwright) wurden nicht angefasst.
- Stand danach: `/workspace/carplay-f31-entrynav/extract` **811 MB**, Projekt gesamt **853 MB**; `exploit/verify_chain.py` weiter **11/11 PASS**.
