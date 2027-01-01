# Abgleich lokaler Projektstand <-> GitHub-Repo (23.12.2026, abends)

Verglichen wurde der lokale Arbeitsstand `carplay-f31-entrynav` (23.12.2026
07:50) mit dem GitHub-Repo `lerngaertenforchheim/carplay-f31-entrynav`
(Commit `921de4c`, 23.12.2026 22:43). Ziel: nur Neues uebernehmen,
Widersprueche aufloesen, keine vorhandenen Dateien doppeln.

## Was gleich war

- 429 gemeinsame Dateipfade, davon 420 bytegleich.
- Neun gemeinsame Dateien unterschieden sich: `README.md`,
  `docs/benoetigte-hardware.md`, `docs/forschungsprotokoll.md`,
  `docs/hardware.md`, `docs/quellen.md`, `docs/software-und-zugang.md`,
  `references/README.md`, `references/safari-crawl/README.md`,
  `scripts/README.md`. Das waren die inzwischen ueberarbeiteten, teils
  anonymisierten Repo-Fassungen. Sie wurden beibehalten; die unten genannten
  Abend-Ergaenzungen (eigene Messung, Runden 14-20) kamen darauf.

## Was nur lokal vorlag und uebernommen wurde

Aus dem lokalen Stand kamen 72 Dateien neu ins Repo (dazu dieser Abgleich):

- 10 Dokumente: `docs/runde-14-reddit-2026-12-22.md`,
  `runde-15-usb-und-community-2026-12-22.md`,
  `runde-16-enet-live-2026-12-22.md`,
  `runde-17-kontakt-mp3-2026-12-22.md`,
  `runde-18-contact-dokumente-2026-12-23.md`,
  `runde-19-bavarian-ssh-client-2026-12-23.md`,
  `runde-20-mp4-poc-hinweis-2026-12-23.md`,
  `00_SERVER-UEBERGABE-2026-12-23.md`, `uebergabe-2026-12-22.md`,
  `open-source-repos.md`.
- 2 Skripte: `scripts/hsfz_probe.py`, `scripts/enet_dtc_read.py`.
- 6 ENET-Captures: `.local/captures/capture-20261222-*.jsonl` (5) und
  `.local/captures/dtc-20261222-1958.json`.
- 48 Safari-/Reddit-Snapshots unter `references/safari-crawl/` (u. a.
  `nw-agency-ssh-product-2026-12-22.*`, `reddit-1ypowoe-old-2026-12-22*.*`).
- 5 Upstream-Metadateien (`.gitignore`, `.gitmodules`, `.gitkeep`).
- 1 Screenshot: `references/bavarian-ssh-client-2026-12-23/poc-mp4-screenshot-2026-12-23.webp`.

Nicht doppelt angelegt wurden:

- `Contact information/` (35 Dateien): inhaltlich bytegleich mit
  `references/contact-2026-12-23/` (dort 37 Dateien).
- Drei Bavarian-Referenzdateien am alten Pfad: inhaltlich bytegleich mit
  `references/bavarian-ssh-client-2026-12-23/` (`page.html`,
  `nbtapps-download.html`, `bavarian-ssh-client-macos.zip`). Der Screenshot
  war dort nicht vorhanden und wurde ergaenzt.

Pfadverweise in den uebernommenen Dokumenten wurden auf die neue Ordnerstruktur
angepasst (`references/contact-2026-12-23/`,
`references/bavarian-ssh-client-2026-12-23/`).

## Was nur im Repo war

Der grosse Rest kam mit dem Repo und blieb unveraendert: `extract/` (10.821
Dateien Firmware-/Rootfs-Extrakte), `knowledge/` (Wissenspaket), `exploit/`
(UDS-Client, Verifizierer, Runbook), `reports/`, zusaetzliche `docs/` und
`references/` (Kontakt, Bavarian-Client, NW-Agency, Reddit, FCC, Updates).

## Korrekturen am Repo-Stand

Der Repo-Stand ging davon aus, dass der eigene F31 noch nicht gemessen sei.
Das war ueberholt:

- Eigene ENET-Messung vom 22.12.2026 (read-only) in `README.md`, in
  `knowledge/ALLES-2026-12-23.md` (neuer Abschnitt 5b) und in den betroffenen
  Dokumenten ergaenzt: HU SW 130.026.001, HWEL 000019FA 004.003.003,
  CAFD 00000DED 003.015.041, Gateway 203.0.113.108, Spannung 11,44 -> 14,82 V,
  DTC-Zaehlung, USB-Ethernet-Test negativ.
- Zehn Dateien mit der Aussage "eigener F31 noch nicht gemessen" wurden
  korrigiert (README, `docs/mp3-taglib-hmi-2026-12-23.md`,
  `docs/root-ssh-exploit-2026-12-23.md`, `reports/root-ssh-exploit-2026-12-23.md`,
  `exploit/entrynav1_ssh_exploit.md`, Master-Prompt, Kontakt-Einordnung,
  Laptop-Plan sowie die `knowledge/clean/`-Kopien); der Kommentar in
  `exploit/entrynav_uds_enet.py` ebenfalls.
- `knowledge/ALLES-2026-12-23.md` wurde zur vollstaendigen Zusammenfassung
  erweitert (394 -> 489 Zeilen): Abschnitt 5b (eigene Messung), Abschnitt 12b
  (MP4-/MP3-Behauptung), USB-Test, offene Punkte, Werkzeuge, Quellenindex,
  Groessenangabe.
- `knowledge/README.md` und `knowledge/clean/README.md` beschreiben jetzt, dass
  `clean/` der Stand mittags ist und die Abend-Dokumente nicht erneut saniert
  wurden (die Mappingdatei liegt nicht im Repo).

## Offen

- `knowledge/clean/` enthaelt keine Kopien der 10 neu uebernommenen Dokumente.
- Die fehlenden Dateien des Kontakts (28/28a-c/38), die 130_008.003-Bytes und
  die MP4-PoC-Datei fehlen weiterhin.
- Kein Laufzeittest von F028, kein Root/SSH, keine Aenderung am Fahrzeug.
