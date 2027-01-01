# MP3-/TagLib-/HMI-Decoder: Pruefung der Opus-4.8-Hinweise (23.12.2026)

Status: rein statische Pruefung am vorhandenen Extrakt (Referenzstand 130_026_001; die HU des Kontakts meldet 130_008_003, der eigene F31 meldet per ENET-F101 (22.12.2026, read-only) 130.026.001; siehe `kontakt-2026-12-23-einordnung.md`). Extrakt: `extract/afs_root/1410191851/app_fs`, `extract/appdirs`. Keine Hardware, kein Fuzzing, kein MP3 an ein Geraet geschickt. Die Hinweise sind teilweise richtig, aber die wichtigsten Versions- und Pfadannahmen passen nicht zur Referenz-AFS `130_026_001`.

## Was stimmt

- **Generation:** Das analysierte Fahrzeug ist EntryNav 1 (Tegra/GENIVI, Linux 3.1.10), nicht EntryNav 2 (TI DRA72x, Linux 3.12.25). Die oeffentliche EntryNav-2-Forschung ist nur Muster, kein direkter Rezeptpfad.
- **Impact der 2026er localsearch-CVEs:** Die NVD-/Red-Hat-Beschreibungen nennen Heap-Overflow/Out-of-bounds-Read mit DoS/Info-Leak, nicht bestaetigte Code-Ausfuehrung. Die CVEs sind real, aber der von Opus beschriebene RCE-Sink liegt nicht in `tracker-extract-mp3` selbst.
- **HMI-Bilddecoder als Kandidat:** Im HMI-Extrakt gibt es tatsaechlich einen Bilddecoder-Pfad. `HmiMain3D` (19.018.668 Bytes, sha256 `005c406bf77c6157bcb28d5aa98d37531677f3e2d0879dfd4d26bac93e18acc0`, Build `EntryNav_3D1611_Release ... 2017-01-10`) importiert `ilLoadImage`, `ilLoadL`, `ilConvertImage`, `ilInit` aus `libDevIL.so` und enthaelt Cover-Art-Handler (`queryCoverArt`, `updateCoverArt`, `onCoverArt`). `libDevIL.so` (487.428 Bytes, sha256 `9463af1319cbe29c46d8047aaf05cd84264db5eb7d6c09355cb43b23776b2aec`) ist **DevIL 1.7.8** mit eingebettetem **libpng 1.4.3**; JPEG-Code ist ebenfalls enthalten. Das ist ein konkreterer Decoder-Kandidat als die allgemeine "libpng/giflib"-Annahme, aber die Erreichbarkeit ueber MP3-APIC ist nicht nachgewiesen.

## Was nicht stimmt

### 1. `libtag.so.1.14.0` ist nicht TagLib 1.11.1, sondern TagLib 1.9.1

- TagLib 1.9.1 setzt laut `CMakeLists.txt`: `TAGLIB_SOVERSION_CURRENT=15`, `REVISION=0`, `AGE=14`. Daraus folgt SONAME `libtag.so.1.14.0` (15-14=1, 14, 0).
- TagLib 1.11.1 setzt `CURRENT=18`, `REVISION=0`, `AGE=17` -> `libtag.so.1.17.0`.
- Die Produktionsdatei `extract/afs_root/1410191851/app_fs/media/lib/libtag.so.1.14.0` (875.584 Bytes, sha256 `f096e3736503801902d16cc926d6941da4188fd5597997659c5e43224bdbc469`) traegt genau SONAME `libtag.so.1`.
- **CVE-2017-12678** betrifft `rebuildAggregateFrames` in 1.11.1. Die Funktion wurde erst nach 1.9.1 eingefuehrt (in 1.10 vorhanden, in 1.9.1 nicht). Der Produktionsbuild ist daher **nicht** von diesem Bug betroffen. Die Funktion ist im TagLib-1.9.1-Quellstand nicht vorhanden.

### 2. Tracker 0.9.19 ist nicht in der Produktions-AFS

- Die Produktions-AFS `SWFL 00002466` Stand `130_026_001` enthaelt **keine** Tracker-Bibliotheken und kein `libextract-mp3.so` (Suche in `media/bin`, `media/lib`, `media/libexec` und im gesamten AFS/App-Extrakt negativ).
- `libextract-mp3.so` (69.844 Bytes, sha256 `4ad37f6d4332e0fa157c956ef17712a39242234b85361628e585ee7850ec1018`) sowie `libtracker-*` liegen nur im offiziellen Update **UPD07041** (Medien-Payload) vor, nicht im analysierten Produktions-AFS.
- Die 2026er localsearch-CVEs betreffen den Tracker-3.x-Extractor. Selbst wenn ein Fahrzeug UPD07041 installiert hat, sind es andere Quellen/Pfade; die Produktions-AFS 130_026_001 ist davon nicht direkt betroffen.
- Die alten Tracker-Units (`mm_tracker.service` usw.) existieren nur im EVFS-Stand `010_006_019` (2013); die EVFS-Staende `130_016_001`/`130_026_001` enthalten sie nicht.

### 3. Der tatsaechliche Produktions-Metadatenpfad ist TagLib ueber vmost

- `extract/afs_root/1410191851/app_fs/media/bin/vmostMMP` importiert `extractTaglibMetadata` (nicht TagLib direkt).
- Definiert ist `extractTaglibMetadata` in `extract/afs_root/1410191851/app_fs/media/lib/libauxin-generic-language.so.0.0.1` (70.412 Bytes, sha256 `696a897260c01f500b7e6501ac4fdbe08c439b5eb9f72a66f18696149184cfcd`). Sie nutzt `TagLib::FileRef`, `FileRef::tag`, `String`.
- Weitere TagLib-Nutzer: `vmostAuxInBT`, `vmostAuxInAnalog`, `vmostAuxInVoiceNotes`, `libmtp-utils`, `libbullet-*`, `libauxin-mcm`.
- `libid3tag.so.0.3.0` (ID3 Tag Library 0.15.1 beta) ist vorhanden, aber kein extrahiertes ELF verlinkt dynamisch dagegen; sie ist fuer den aktuellen Pfad nachrangig.

## Offen

- Ob `extractTaglibMetadata` oder ein anderer TagLib-Aufruf Cover-Art-APIC-Bytes an `HmiMain3D`/DevIL weiterreicht, ist nicht belegt. Die HMI-Cover-Art-Routine sieht nach einem separaten (evtl. Datei-/Cover-Art-Verzeichnis-)Pfad aus.
- DevIL 1.7.8 ist alt und hat bekannte Decoder-Schwaechen; ein Angriff braucht aber einen erreichbaren Pfad von Nutzereingaben in `ilLoadImage`/`ilLoadL`. Das ist nicht verifiziert.
- Die aufgefuehrten CVE-Beschreibungen sind aus NVD/Red Hat/GNOME-Localsearch-Issues (Stand 2026); eigene Tests oder PoCs wurden nicht ausgefuehrt.

## Quellen

- TagLib-1.9.1-CMakeLists: https://github.com/taglib/taglib/blob/v1.9.1/CMakeLists.txt (SOVERSION 15/0/14 -> 1.14.0)
- TagLib-1.11.1-CMakeLists: https://github.com/taglib/taglib/blob/v1.11.1/CMakeLists.txt (SOVERSION 18/0/17 -> 1.17.0)
- TagLib-1.11.1 `rebuildAggregateFrames`: https://github.com/taglib/taglib/blob/v1.11.1/taglib/mpeg/id3v2/id3v2framefactory.cpp#L330
- GNOME localsearch CVE-2026-1764/1766/1767: https://gitlab.gnome.org/GNOME/localsearch/-/issues/425 , /428
- NVD CVE-2017-12678: https://nvd.nist.gov/vuln/detail/CVE-2017-12678
- Red Hat CVE-2026-1764: https://access.redhat.com/security/cve/cve-2026-1764
