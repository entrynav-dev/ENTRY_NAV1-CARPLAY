# Runde 20 - MP4-PoC-Hinweis des Kontakts (23.12.2026, 07:35)

## Was vorliegt

- Screenshot einer WhatsApp-Datei: **`poc_frag_QUE_CRASHEO_LA_HU.mp4`**, **0,77 kB**, Dateityp mp4, Download-Symbol.
- Die Datei selbst fehlt (WhatsApp-Uebertragung fehlgeschlagen); der Kontakt schickt sie ggf. morgen.
- Screenshot: `references/bavarian-ssh-client-2026-12-23/poc-mp4-screenshot-2026-12-23.webp` (746x156; SHA-256 8deb2fb0e65bd883608b2115f6afbc793b199e8a17713fda00fc23cad86ffc70).
- Aussage des Nutzers: Kontakt hat die Datei gebaut, um den Overflow herzustellen ("MP vier Datei ... um diesen Overflow herzustellen").

## Einordnung (Spekulation, nicht verifiziert)

- Name: "poc_frag_QUE_CRASHEO_LA_HU" = PoC-`frag` (Fragment), der die HU gecrasht hat. 0,77 kB sind ein minimales MP4 (z.B. ftyp + moov/mdat oder nur wenige Boxen).
- `frag` ist die ISO-BMFF `movie fragment`-Box (`moof`/`frag`/`traf`...). Ein malformed `frag`-Kopf (Groesse/Offset/Subbox-Zaehler) kann im Media-Parser (GStreamer? NVIDIA-OpenMAX? eigene Loader) zu Crash/Reboot fuehren.
- Konsistent mit Kontakt-Behauptung "MP3/Buffer Overflow + Reboot" (Parser-Crash). Ein Crash = DoS; kontrollierter Code-Exec/Root noch unbewiesen.
- Kontakt-Docs (19, 18, 26c) zeigen Media-Pfade mit X11/Phonon/GStreamer/OpenMAX; `libtag.so.1` in Media-ELFs der UPD-Pakete (ID3/Metadaten).
- **Nicht selbst herstellbar ohne Bytes**: 770 Bytes = evtl. wenige Boxen; wir koennten minimales MP4 mit boesen `frag`/`moov`-Feldern bauen, aber ohne Kenntnis des Bugs ist das Blindraten und am Alltagsauto riskant (Bootloop).

## Naechster Schritt

- Vom Kontakt die Datei/Hash oder als Hex/Base64 (0.77 kB passt in eine Nachricht) anfordern; dann offline parsen (Box-Baum, Laengen, Strings) und erst danach ueber einen Test entscheiden.
- Falls Sendung morgen: solange keine Tests mit unbekannten MP4s am Auto.

## Nachtrag 23.12.2026 abends: Datei erhalten und analysiert

- Die Datei ist eingetroffen: **771 Bytes**, SHA-256
  `2428f284b0fde04c670e16716b05afc2f4b54efe3ddef4bacce83b56f921c804`;
  abgelegt unter `references/poc-mp4-2026-12-23/` (dazu `box-tree.txt`,
  `SHA256SUMS` und `scripts/mp4_trun_inspect.py`).
- Vollstaendige Analyse: [poc-frag-mp4-2026-12-23.md](poc-frag-mp4-2026-12-23.md).
- Kurz: zwei `trun` in einem `moof`; `sample_count` 16 und **0xFFFFFFF8**.
  `16 + 0xFFFFFFF8 = 8` in `guint32`; qtdemux 0.10.31 reallociert auf 8 Samples
  und schreibt ab Index 16 bis zu 4,29 Mrd. 32-Byte-Records -> Heap-OOB-Write
  (Muster CVE-2024-47537 / GHSL-2024-094). Die `libgstisomp4.so` im
  Referenz-AFS traegt die Version `0.10.31`.
- Die Spekulationen oben zu einer "frag"-Box sind ueberholt: ISO-BMFF kennt
  keine solche Box; gemeint ist das Fragment (`moof`/`traf`/`trun`).
- Laufzeittest steht aus; Kontaktbericht (Crash der HU) ist statisch plausibel,
  Code-Exec/Root aber nicht bewiesen. Kein Test am Alltagsauto.
