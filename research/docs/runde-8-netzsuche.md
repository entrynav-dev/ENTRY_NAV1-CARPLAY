# Runde 8 – Erneute Netzsuche zur exakten EntryNav-1-Zugangsfrage

Stand **20.12.2026**. Auftrag: „schau ob man noch mehr im netz zu genau dieser frage findet.“ Ergebnis: **keine neuen substanziellen Belege.**

## Geprüfte Suchwege

- `web_search` (8 Queries zu EntryNav/DUB-E100/BOLO/SSH): **Exa 429 Rate Limit**; parallel `advanced_search`.
- `advanced_search` mit `firecrawl`/`tavily`/`parallel`:
  - `"It's already open in BOLO" OR "in BOLO" "DUB-E100" entrynav1`: nur bekannte D-Link-Produktseiten/Shop-Treffer; Firecrawl 429, Tavily-Fallback → **keine neuen Quellen**.
  - `"entrynav1" SSH OR Telnet OR root OR "DUB-E100" -EVO -EntryNav2`: nur bekannte GitHub-Issues #68/#90, Reddit 1ycdyte, EntryNav2 SSH-Angebote (MapManager, BimmerFlash, Navi4Bimmer) → nichts EntryNav-1-Spezifisches.
  - `"HU_ENTRYNAV" SSH OR root OR "DUB-E100" OR BOLO`: **0 neue Treffer**; generisches DUB-E100-Rauschen.
  - Reddit-/Bimmerpost-/MHH-/BimmerScene-Site-Query: nur bekannte Troubleshooting-Threads, EntryNav2-SSH, NBT-CIC-Themen.
  - Chinesisch (`ENTRYNAV 一代...`) und erneut Englisch/Russisch (u. a. `EntryNav1 SSH DUB-E100 BOLO UART root`): nur EntryNav2/EntryEvo-Anbieter und bekannte Issue-Treffer.
  - `pRoxxxDD entrynav1 BOLO DUB-E100 CarTechnology`: nur D-Link-Produktseiten; CarTech-Seite 403.
- **CarTechnology 80075:** Suchindex zeigt weiterhin nur pRoxxxDDs Statement „It's already open in BOLO … DUB-E100“; **keine neue Antwort von bїшшёяSLO oder Dritten** auffindbar. Volltext nach wie vor 403.
- **GitHub-API:** Issues/Repos `DUB-E100 entrynav` = 0, `BOLO entrynav` = 0, `LINUX_DEBUG_FACILITIES_ACTIVATION` = 0; `entrynav1 ssh` findet nur #68/#90. Keine neuen Repos/Code-Treffer.
- **Reddit-Archiv (Arctic Shift, erneut):**
  - 1x0q2k1 (MINI/„Got shell root password“): letzter Kommentar 12.10.2026, unverändert.
  - 1ycdyte (`u/its-tonyy`): letzter Kommentar 05.12.2026, unverändert; keine Antwort auf Fragen.
  - 1yj6161: letzter 13.12.2026.
  - 1x094vg (r/MINI): letzter 08.10.2026.
  - `u/alfiestutoring`/`its-tonyy`: keine neuen technischen Kommentare nach dem 13.12.
- **Bereits versorgte Primärquellen:** EdiabasX SGBD-Seite (05.2026), FCC-EN2-Spec (2015) und Fotos (2015) sind vollständig im Projekt; Wayback-CD-X für FCC-Attachments geprüft (nur Internal/External/Test-Report vorhanden; User-Manual/Label/BOM/Spec-PDF nicht).

## Einordnung

Die Frage „Wie bekommt man auf EntryNav 1 (HU_ENTRYNAV, erste Generation, ROUTE) SSH/Root?“ ist im öffentlichen Netz **weiter offen**. Es existiert nur:
1. ein Foren-Einzelposten (pRoxxxDD, BOLO/DUB-E100 – Bedeutung ungeklärt, EntryNav-1-Bezug unbelegt),
2. eine unbestätigte Reddit-Behauptung (UART, 57.600 Baud, Root-Passwort),
3. die SGBD-Doku zu Debug-Jobs (ohne SID/RID/SecurityAccess),
4. die EntryNav2-Doku (Feature-Installer/SSH) – **nicht übertragbar**.

**Keine Anleitung, kein Erfolgsbericht, kein UDS-Byte, kein Root-/Dump-Beleg für EntryNav 1 gefunden.** Weitere identische Suchläufe sind voraussichtlich unproduktiv; neue Erkenntnisse erfordern Kontakt zu den Postern, eine Bench-Unit oder ein neues Primärdokument.
