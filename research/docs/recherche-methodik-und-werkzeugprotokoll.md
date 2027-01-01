# DSH-Rechercheprotokoll & wiederverwendbares Playbook

**Zweck:** Dokumentiert, wie die Recherche zu CarPlay auf BMW EntryNav 1 im DeepSeek-Harness (DSH) durchgeführt wurde – mit exakten Tool-Namen, Parametern, Kommandos, Archiven, Fallbacks und Fehlschlägen. Andere KI-Agenten können dieselbe Methodik auf einem anderen Server auf andere Themen übertragen.

**Fallstudie:** `$WORKSPACE/carplay-f31-entrynav/`
**Stand des Protokolls:** 2026-12-20, Europe/Berlin.

---

## 0. Schnellfassung für einen anderen Agenten

1. **Plan zuerst:** Annahmen und 6–8 nicht überlappende Teilfragen in eine Datei schreiben; mit `todo_write` verfolgen.
2. **5 parallele Subagenten** per `subagent`, jeder mit Teilfrage, Suchsprachen, Quellenpriorität, Evidenzregeln und Schreibverbot (außer eigenem Zielordner). Nie ohne konkreten Auftrag laufen lassen.
3. **Mehrsprachig suchen** mit `advanced_search` (EN/DE/ZH/RU/TR je Thema), `research` für Kontext um ein Zitat, `platform_search` für Reddit/Bilibili/GitHub, `web_search` für gebündelte Queries, `video_search` für Videos. `free_search_test` vorher zur Engine-Diagnose.
4. **Primärquellen lesen**, nicht nur Snippets: `web_fetch` für HTML; bei blockierten Seiten/PDFs `curl` gegen `https://r.jina.ai/<url>`; bei Reddit die öffentlichen Archive **Arctic Shift** und **PullPush**; bei GitHub die REST-API und Codeload-Tarballs.
5. **Alles Beweismaterial unverändert archivieren** (Quelltexte, JSON, PDFs, Bilder, Binaries) unter `references/`, **jede Datei mit SHA-256** und **Datum/URL**; Analysen mit Python-Standardbibliothek, `strings`, `tarfile`, `struct`, `hashlib`.
6. **Snippets nur als Snippet kennzeichnen.** Blockierte Volltexte nicht als gelesen ausgeben. Widersprüche und „nicht geklärt“ explizit ins Archiv schreiben.
7. **Ergebnisse vom Lead verifizieren:** Datei-Hashes nachrechnen, Links prüfen, Zahlen aus Quellen gegenlesen, Subagenten-Aussagen gegen Primärquellen prüfen.
8. **Ziel-Tracking:** Bei langen Aufträgen `create_goal`; nach menschlichem „weiter“ `update_goal` mit `resume`; erst `complete`, wenn das Gesamtziel wirklich erreicht ist.

---

## 1. DSH-Tool- und Parameterreferenz (in dieser Session tatsächlich verwendet)

### 1.1 Suche und Webzugriff

| Tool | Parameter (JSON) | Zweck | Beobachtungen aus dieser Session |
|---|---|---|---|
| `free_search_test` | `engines: string[]`, optional `query` | Prüft, welche Such-Engines/API-Keys funktionieren | Nicht aufgerufen; für einen neuen Server zuerst sinnvoll. |
| `web_search` | `queries: string[]` (1–10) | Gebündelte Web-Suche | Liefert Quellenliste mit Snippets; stark von Engine-Quota/Abruf abhängig. |
| `advanced_search` | `query`, `maxResults` (5–10), optional `engine`, optional `timeRange` | Gezielte Suche mit Engine-Override/Fallback | Mehrfach genutzt, u. a. `engine:"firecrawl"`, `"tavily"`, `"parallel"`, `"exa"`, `"keenable"`, `"searxng"`, `"anysearch"`, `"you"`, `"bing"`, `"duckduckgo"`. Engine-Fallback wird transparent angezeigt. |
| `research` | `question` (String), `depth` (1–5 empfohlen; Bibliothek akzeptierte auch höher) | Ein Aufruf: Suchplan, Quellen lesen, Evidenzbericht mit URL/Datum und „evidence low/medium/high“ | Für Kontext um exakte Zitate und zum Auffinden von Primärquellen. `depth:5` war nützlich. Ergebnis enthält teils zusätzliche Snippet-Fortsetzungen (z. B. Satz nach „DUB-E100…“). |
| `multi_search` | `query`, optional `engines[]`, `maxResults` | Mehrere Engines parallel, dedupliziert | **In dieser Session zweimal mit „invalid output: value is not lossless JSON“ abgebrochen.** Nicht als tragende Säule planen; Fallback: mehrere `advanced_search`-Aufrufe. |
| `web_fetch` | `url` | HTML-Seite in Text holen | Gut für GitHub-Raw, Gist, bmwfans, car-interface. Blockiert bei Cloudflare (CarTechnology 403), Reddit-`.json` (403) und **PDFs** (`unsupported content type "application/pdf"`). |
| `platform_search` | `platform`, `query`, `maxResults` | Site-/Plattformsuche: `reddit`, `github`, `bilibili`, `x`, `youtube`, `vimeo`, `hn`, `stackoverflow`, `wikipedia`, `npm`, `juejin`, `douban`, `qiita`, `v2ex` | `reddit` mit API-Fehler HTTP 404; `x` verlangt Grok-/X-Login (nicht genutzt); `bilibili` funktionierte. |
| `video_search` | `query`, optional `source` (`bing`/`ddg`), `maxResults` | Videosuche | Lieferte für „BMW EntryNav teardown…“ Bing-Junk (Douyin) und für die chinesische Query über DDG generische CarPlay-Videos. Für Hardware-Foren meist schwächer als Text. |
| `cache_search` | `query`, `limit` | Durchsucht lokal gecachte, zuvor gefetchte Seiten | Einmal genutzt, kein Treffer. |
| `domain_search` | `engine`, `query`, `maxResults`, `yearFrom/To`, `sort`, `sources` | Vertikale Quellen (arXiv, Crossref, OpenAlex, GitHub-Releases, OSV, NVD, …) | Nicht genutzt; für wissenschaftliche/Software-Themen bereithalten. |
| `scholar_fulltext` / `scholar_citations` | `doi` / `url` / `query`, `maxChars` bzw. `direction`, `limit` | Open-Access-Volltext und Zitationsgraph | Nicht genutzt. |

**Engine-Konfiguration dieser Session:** aktiviert: `exa, tavily, keenable, firecrawl, parallel, you, bing, anysearch, ddg, ddg-lite, searxng`; SafeSearch aus; Bing-Markt `zh-CN`; Fallback-Kette: `exa -> tavily -> keenable -> firecrawl -> you -> bing -> anysearch -> ddg -> ddg-lite -> searxng`.

**Beobachtete Engine-Probleme (wichtig für andere Server):**

- `exa`: fiel mit HTTP 429/Cool-down auf Tavily zurück.
- `tavily`: zuverlässig, aber allgemeine BOLO-Query fand nur DUB-E100-Shopseiten (Semantik-Rauschen).
- `firecrawl`: gut für exakte Zitat-/Site-Suchen; lieferte teils zusätzliche Snippet-Sätze aus Threads, die direkt nicht abrufbar waren.
- `parallel`: brachte nützliche Foren-Snippets, aber fiel bei präzisen Phrasen teils auf Bing/Tavily zurück.
- `you`: 429 Rate Limit → Tavily.
- `searxng`: alle Instanzen 418/429 → Tavily.
- `bing`/`duckduckgo`-Overrides wurden verschiedentlich durch `parallel`/Tavily ersetzt. Engine-Name im Ergebnis lesen!
- `platform_search reddit` 404; `platform_search x` ohne Auth nicht nutzbar.
- **Quota-Hinweis:** Jede `advanced_search`-Engine kann unabhängig in ein Rate-Limit laufen. Breite Suchfragen zuerst mit exakten Zitaten/`site:`-Begriffen eingrenzen.

### 1.2 Dateien, Shell, Bilder, Jobs

| Tool | Parameter | Verwendung |
|---|---|---|
| `bash` | `command`, optional `workdir`, `timeoutMs`, `run_in_background` | `curl`, `tar`, `shasum`, `sh`, Python-Standardbibliothek. Ausgabe wird bis auf Ende gekürzt; bei Timeout wandert der Lauf als Background-Job weiter. Immer Exit-Code prüfen. |
| `write` | `file_path`, `content` | Neue Dateien anlegen (Doku, Patches, Skripte, Snapshots). |
| `edit` | `file_path`, `old_string`, `new_string`, `replace_all` | Gezielte Änderungen. Vorher lesen. |
| `apply_patch` | `input` (Patch-Text) | Verfügbar; in dieser Session nicht verwendet (mehrere Änderungen via Python/`edit`). Für andere Server empfehlenswert bei großen Textänderungen. |
| `read` | `file_path`, `offset`, `limit` | Dateien lesen (kein `cat` in Shell). |
| `grep` / `glob` | `pattern`, `path` | Inhalten- bzw. Dateisuche. |
| `read_image` | `file_path` | Bilder/PDF-Seiten als Bild ansehen; das Modell sieht das Bild tatsächlich. |
| `job_output` / `job_kill` | `job_id` | Background-Jobs abholen/abbrechen. |
| `present` | `files: [{path, description}]` | Finale Deliverables präsentieren. |

### 1.3 Orchestrierung, Planung, Ziel

| Tool | Parameter | Verwendung |
|---|---|---|
| `subagent` | `name`, `description`, `prompt`; optional `model`, `provider`, `reasoning_effort` | Startet einen separaten Agenten (eigener Kontext, teilt Dateisystem). Bis zu 10 gleichzeitig. Name muss kleingeschrieben, mit Buchstabe beginnen. |
| `subagent_fork` | wie `subagent`, erbt zusätzlich den Chatkontext | Nicht verwendet. |
| `send_message` | `agent`, `message` | Frühere Agenten weiterführen/zurückholen (auch inaktive), Zwischenergebnis anfordern, Fokus schärfen, Abschluss bitten. |
| `list_agents` | — | Baum, Status (`running`/`inactive`), Kapazität. `inactive` heißt nicht „fertig“, sondern „kein Turn aktiv“. |
| `wait_agent` | `timeout_ms` (max. 360000) | Auf neue Eingaben/Abschlüsse warten; kann durch User-Unterbrechung abbrechen. |
| `todo_write` | `todos: [{content, status}]` | Plan/Fortschritt. Status nur `pending`, `in_progress`, `completed`. |
| `create_goal` | `objective`, optional `max_goal_rounds` | Persistenter Auftrag, der über automatische Runden weiterläuft (hier `max_goal_rounds: 60`). |
| `get_goal` / `update_goal` | `goal_id`, `revision`, `action` | Nach jedem Session-Restart ist ein aktives Ziel „disarmed“; menschliches „weiter“ → `action:"resume"` mit aktueller Revision. `complete` erst, wenn das Gesamtziel nachweislich erreicht ist. |
| `workflow` | `script`, `meta` | Nicht verwendet; für große Fan-outs (viele Teilfragen) gedacht. |

### 1.4 Agent-Teams / Shared Task Board

In der ersten Runde waren Team-Tasks kurzzeitig verfügbar, dann nicht mehr. In der dritten Runde war die Shared Task Board nicht mehr verfügbar (`shared task board is no longer available`). Deshalb lief die Koordination über `subagent` + `send_message` + Datei-Schreibbereiche im Prompt. Kein `team_task_create` in der aktuellen Session verwendet.

---

## 2. Die Arbeitstechnik in 10 Schritten

### Schritt 0 – Auftrag, Annahmen, Entscheidungsfragen

Schreibe eine Arbeitsnotiz **bevor** du suchst. Beispiel aus dem Projekt:

- Annahme: „F31 LCI 316d 2018 mit EntryNav 1“ ist Besitzerangabe, keine gesicherte Identität.
- Unabhängige Teilfragen: (1) Generation/Fahrzeugzuordnung (2) BOLO/DUB-E100 (3) UART/Root/Dumps (4) offizielle Firmware/ABI (5) Portierung/Installer (6) Community/Forks.
- Jede Teilfrage erhält eine erwartete Evidenzform und ein Abbruchkriterium.
- Ergebnisdatei: `docs/forschungsplan-2026-12-20-runde.md`.

### Schritt 1 – Primärquellen zuerst

Priorität:

1. offizielle Dokumente/Behörden (FCC, NHTSA, BMW, Teilekatalog),
2. GitHub-Repos/Issues/Commits, Code, Release-Dateien,
3. Forenposts/Reddit von Beteiligten (klar als Bericht markiert),
4. Suchmaschinen-Snippets nur wenn Volltext blockiert (als Snippet markiert),
5. eigene Analysen/Statik mit nachrechenbaren Hashes.

### Schritt 2 – Subagenten einsetzen (Prompt-Muster, das funktionierte)

```json
{
  "name": "bolo-researcher",
  "description": "BOLO und DUB-E100 EntryNav1 recherchieren",
  "prompt": "Du bist Recherchepartner für ein technisches Archivprojekt unter <Pfad> (nur lesen, nichts schreiben). Ziel: ... Bekannter Stand: ... Rechercheauftrag: 1. ... 2. ... 5. Liefere einen kompakten Bericht auf Deutsch mit Quellen/URLs/Datum/Zitaten, Konfidenz, Widersprüchen, offenen Punkten und exakten Suchanfragen. Keine Dateien schreiben."
}
```

Regeln, die sich bewährt haben:

- **Ein Agent = eine klar abgegrenzte Teilfrage.** Keine „recherchiere alles“-Aufträge.
- Bekannte Fakten, URLs und **was schon widerlegt ist** in den Prompt; sonst fangen Agenten bei null an.
- „Nur lesend, keine Dateien schreiben“ für Rechercheure. Wenn ein Agent schreiben soll: **einen exklusiven Zielordner** nennen (z. B. `references/fcc/photos/`).
- Ausdrücklich „keine erfundenen URLs/Fakten“, „zwischen belegt/plausibel/Hypothese trennen“, „nicht abrufbare Quellen nennen“.
- Bei Bedarf per `send_message` Effizienz erzwingen: „Jetzt abschließen, in max. 1–2 Suchdurchgängen, kompakter Evidenzbrief“.
- Wenn ein Agent nur einen Nachtrag schickt, mit `send_message` den vollständigen Hauptbrief nachfordern.
- Nach Abschluss **Hauptaussagen selbst an der Primärquelle prüfen** (Beispiel: die 66-ELF-/ABI-Angaben wurden aus dem archivierten `.bin` und `upd-elf-summary.txt` gegengelesen; der FCC-Spec-Text wurde selbst gelesen).

### Schritt 3 – Suche mehrsprachig und quer über Engines

- Englisch: `"EntryNav1" SSH`, `"HU_ENTRYNAV" CarPlay`, `"DUB-E100" "EntryNav" SSH`, `"BOLO" "V850"`.
- Chinesisch: `宝马 ENTRYNAV 主机 拆解`, `宝马 小主机 CarPlay 模块`, `宝马 ENTRYNAV SSH 开通`, `宝马 主机 刷机 教程`.
- Deutsch: `BMW EntryNav 1 SSH`, `BMW F31 EntryNav 2 CarPlay`.
- Russisch/Türkisch zusätzlich in den Agentenaufträgen.
- **Konzepte übersetzen, nicht nur Wörter:** „kleines Headunit“ = 小主机; „freischalten“ = 开通/刷机; „ motherboard“ = 主板.
- Wenn ein exaktes Zitat gefunden ist, mit `research` nach Kontext fragen: „Zitiere den vollständigen Post ... was folgt nach ...“. Das deckte im Fall BOLO den Anschluss-Satz zur Quadlock-Verkabelung auf, der in keinem normalen Snippet sichtbar war.
- Nicht `query` zu breit; Suchmaschinen liefern dann DUB-E100-Produktseiten statt Forenposts. Zitate + `site:`/User-Namen helfen.

### Schritt 4 – Blockierte Seiten: erlaubte Fallbacks statt Umgehung

| Problem | Funktionierender Weg | Was nicht funktionierte |
|---|---|---|
| CarTechnology/Cloudflare 403 | Nur Suchindex-Snippets über `firecrawl`/`parallel` und `research`; exakte Phrasen; Archive (Wayback-Snippets) | `web_fetch`, direkte `curl`, `r.jina.ai`, google-translate-Proxy |
| Reddit 403/„Welcome to Reddit“ | **Arctic Shift**-API, ergänzend PullPush; Bilder direkt über `i.redd.it` | `reddit.com/...json`, `old.reddit`, `r.jina.ai`, `preview.redd.it` |
| PDF nicht via `web_fetch` | `curl -LsS "https://r.jina.ai/<PDF-URL>"` → Text; Figuren fehlen | `web_fetch` („unsupported content type“), direkter fccid.io-Abruf 403 |
| Große BMW-CDNs per curl (`HTTP2 stream INTERNAL_ERROR`) | `curl -4 --http1.1 -fsSL --retry 3 --retry-delay 2 -m 240 -o <Ziel> <URL>` (Subagent-Erfolg) | Standard-curl mit IPv6/HTTP2: Fehler 92; `wget`/Reader-Binärdateien |
| Wayback fehlt/Archive.today CAPTCHA | Andere Archive/API, Suchindex; Zitat als Snippet kennzeichnen | Archive.today, Wayback-CDX (kein Eintrag) |
| Baidu CAPTCHA | Chinesische Treffer über Brave/Tavily/Firecrawl-DSNs | Baidu-direkt |

**Merke:** `r.jina.ai` ist ein öffentlicher Reader, der PDFs zu Markdown wandelt und so manche 403-Seite zugänglich macht; er ersetzt keine Zugangsrechte. Es fehlen Bilder/Figuren; er kann keine Binärdateien liefern. `allorigins`/`codetabs` waren in dieser Session 500/521 und nicht hilfreich.

### Schritt 5 – Reddit-Archivabfragen (exakte Endpunkte)

**Arctic Shift** (`https://arctic-shift.photon-reddit.com`):

```bash
# Beitrags-Metadaten (Titel, Autor, selftext, permalink, created_utc)
curl -LfsS --max-time 30 -A 'Mozilla/5.0 research' \
  'https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1x0q2k1' -o post.json

# Kommentarbaum (verschachtelt, t1/replies; ggf. [removed]/[deleted])
curl -LfsS --max-time 30 -A 'Mozilla/5.0 research' \
  'https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1x0q2k1&limit=200' -o comments.json

# Kommentare eines Autors
curl -LfsS --max-time 30 -A 'Mozilla/5.0 research' \
  'https://arctic-shift.photon-reddit.com/api/comments/search?author=alfiestutoring&limit=100'
```

- `posts/ids` und `comments/tree` funktionierten. `author`-Suche funktionierte für `alfiestutoring` und `its-tonyy`.
- Query-Parameter `q=` ist unbekannt (HTTP 400 `Unknown query parameter: 'q'`). `body=` wurde zwar erkannt, lief aber mehrfach in Timeout/422; Engines nicht überlasten.
- `comments/tree` kann einen bereits gelöschten Kommentar als `[removed]` enthalten; PullPush lieferte ihn ebenfalls nicht. Nicht rekonstruieren.

**PullPush** (`https://api.pullpush.io/reddit/search/`):

```bash
curl -LfsS --max-time 30 -A 'Mozilla/5.0 research' \
  'https://api.pullpush.io/reddit/search/submission/?ids=1x0q2k1'
curl -LfsS --max-time 30 -A 'Mozilla/5.0 research' \
  'https://api.pullpush.io/reddit/search/comment/?q=entrynav1&size=100'
```

- Nützlich als Zweitquelle; in dieser Session häufige Timeouts, alte/leere Treffer für sehr neue IDs. User-Agent setzen, nicht zu viele parallele Calls.

**Bilder:** `https://i.redd.it/<id>.png` lieferte das Bild; der `preview.redd.it`-Link war 403. Immer als „vom Autor verlinktes Beispielbild, nicht sein eigenes Foto“ beschriften, wenn der Post das sagt.

### Schritt 6 – GitHub und Quellcode

```bash
# Repo-Metadaten/Issues/Forks
curl -LfsS -H 'Accept: application/vnd.github+json' -H 'User-Agent: curl' \
  'https://api.github.com/repos/SimonRenggli1/entrynav1-carplay/issues?state=all&per_page=20'

# Vollständigen Stand zu einem Commit (ohne .git, aber mit .gitmodules-Notiz)
curl -LfsS --max-time 90 \
  'https://codeload.github.com/deathwalker80/entry-carplay/tar.gz/637722835c5cda204836dbd355da1f1bbc888946' \
  -o /tmp/entry-carplay.tar.gz
mkdir -p /tmp/entry-carplay && tar -xzf /tmp/entry-carplay.tar.gz -C /tmp/entry-carplay --strip-components=1
```

- **`.gitmodules` lesen:** ZIPs enthalten keine Submodule. Simons `entrynav1-carplay` referenzierte `deathwalker80/entry-carplay`; deshalb wurde Upstream separat zum selben Commit geladen.
- Aktuelle GitHub-Suche: `/search/repositories?q=...&sort=updated&order=desc`; Issues/PRs/Forks über `/repos/...`.
- Lizenzen pro Verzeichnis prüfen und im Archiv vermerken: `entry-carplay`-Kern GPL-3.0-only; `hmiapp/` PolyForm-Noncommercial 1.0.0 – **nicht in GPL-Code kopieren**.

### Schritt 7 – Versions- und Update-Binaries finden und prüfen

Der Schlüssel war ein öffentlicher **Gist** (`miurhz/29d47…`) mit direktem BMW-CDNNamensschema:

```
https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/<VERSION>.bin
https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_<VERSION>_en.pdf
```

Download-Kommando, das nach anfänglichen HTTP/2-Stream-Fehlern bei einem Subagenten funktionierte:

```bash
curl -4 --http1.1 -fsSL --retry 3 --retry-delay 2 -m 240 -o UPD07041.bin \
  'https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07041.bin'
shasum -a 256 UPD07041.bin
```

Dann:

- **Original unangetastet archivieren** (`UPD07041.bin`, `UPD07044.bin`, `UPD07052.bin` unter `references/bmw-official-updates/upd07041-analysis/`).
- `SHA256SUMS.txt`, `download-metadata.txt` (Größe, Datum, Content-Type).
- **Readmes separat als Text** (`r.jina.ai`), weil `web_fetch` PDFs ablehnt. Die Readmes waren nur die Herstellerbeschreibung; erst die Manifeste im `.bin` zeigten `targetECU=99` und `name="EntryNav"`.
- **Keine Binaries ausführen.** Nur entpacken/parsen (Python `tarfile`, `io.BytesIO`, `struct`).

### Schritt 8 – Statische Analyse ohne Vendor-Ausführung

1. **Container-Struktur:** Outer GNU-tar → XML (SWIP) + `.bin` (SWUP). Jede SWUP ist ein tar mit `<name>.tar.gz`-Payloads.
2. **Sichere Extraktion nur im Speicher**:
   - `outer = tarfile.open(fileobj=io.BytesIO(d), mode='r:*')`
   - `inner = tarfile.open(fileobj=io.BytesIO(...), mode='r:*')`
   - `payload = tarfile.open(fileobj=io.BytesIO(...), mode='r:gz')`
3. **Manifeste/Configs** als Text extrahieren, in `manifests/` und `conf/` ablegen; keine Payload-ELFs in Git-Archive kopieren, außer dem unveränderten Original-Binary.
4. **ELFs statisch parsen:** ELF32-Header, Section-Header, `.dynamic` (DT_NEEDED/SONAME), `.comment`, Symbole, Import-/Exportnamen, `.ARM.attributes`:
   - Tag 4 = CPU name, Tag 5 = CPU arch (10 = ARMv7-A), Tag 6 = FP arch (4 = VFPv3-D16), Tag 28? / ABI_VFP_args (1 = Hard-Float), Tag 12 = Advanced SIMD/NEON (Fehlen ≠ zwingend kein NEON, aber kein Tag).
   - `e_flags=0x05000002` = EABI5 + HASENTRY (die Float-Bits im ELF-Header sind hier nicht gesetzt; die ABI-Info steckt in `.ARM.attributes`).
   - Interpreter `PT_INTERP` = `/lib/ld-linux.so.3`.
   - Symbolversionen `GLIBC_2.x`, `GLIBCXX_3.4.x` in `.gnu.version_r`-Strings; **nur ein Symbolbedarf**, keine Aussage über die installierte libc-Version.
5. **Strings/Regex mit Wortgrenzen**:
   - `strings -a binary | grep -iE 'carplay|airplay|iap|mfi|i2c|hidraw|...'`
   - Für ganze Payloads: Python `re` mit Negativ-Lookarounds, z. B. `(?<![A-Za-z0-9])CarPlay(?![A-Za-z0-9])`; sonst False Positives wie `iAP2` in C++-Längensuffixen (`libBMWiAP21…`).
   - FALSE POSITIVE dokumentieren: `MFi`-Rohtreffer in `DEMFileHandlerThread`; `d70f`-Zufallstreffer in einem Logstring.
6. **Matrizen/Vergleich:** Ergebnis-CSV (`upd-elf-analysis.csv`) mit einem Eintrag pro ELF (Paket, Pfad, Größe, SHA256, CPU-Tags, NEEDED) plus aggregierte Summary. So sind Korrekturen (z. B. NEON-Tag war verwechselt mit Tag 18) schnell nachvollziehbar.
7. **Eigene Skripte** (nur Standardbibliothek, keine Installation) im Archiv belassen: `references/bmw-official-updates/upd07041-analysis/analyze_updates.py`.

### Schritt 9 – Archiv- und Evidenzregeln

- **Quellenname + Abrufdatum + URL + Zugriffsstatus** in einer Tabelle; blockierte Volltexte als Snippet markieren.
- **Wörtliche Zitate** (in Blockquotes) mit Autor, Datum, Uhrzeit soweit sichtbar.
- **Evidenzstufen** konsequent verwenden: Doku/Code, Primär/verifiziert, Bericht, Statik, Snippet, Hypothese, unbelegt.
- **Widersprüche nicht glätten** (z. B. 512 MB vs. 32 GB; BOLO V850 vs. EntryNav Tegra).
- **Rohdaten** unter `references/`; **eigene Berichte** unter `docs/`; **Bilder** unter `images/` + `images/README.md`; **Skripte** unter `scripts/` + `scripts/README.md`.
- Quellen-URLs in `docs/quellen.md`; neue Runden als Nachtrag ergänzen statt alte Fassung zu überschreiben.
- Jeder Meilenstein/Einsicht ins `docs/forschungsprotokoll.md` (Chronik).
- **Relative Linkprüfung** vor Abschluss:

```python
from pathlib import Path
import re, urllib.parse
missing=[]
for p in Path('.').rglob('*.md'):
    if 'references/' in str(p): continue
    s=p.read_text(errors='replace')
    for m in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)',s):
        t=m.group(1).strip()
        if t.startswith(('http://','https://','mailto:','#')): continue
        path=urllib.parse.unquote(t.split('#',1)[0])
        if path and not (p.parent/path).resolve().exists(): missing.append((str(p),t))
print('missing local targets:',missing)
```

- **Hashes prüfen:** `(cd <dir> && shasum -a 256 -c SHA256SUMS.txt)`.
- **Skripte vor Nutzung:** `sh -n script.sh`; Smoke-Test auf dem Host (nicht Zielgerät), Ergebnis aber nicht als Hardware-Nachweis werten.

### Schritt 10 – Verdichtung für Menschen

Jede Runde endet mit:

- Kurzer Reporter (`docs/runde-...md` / Nachtrag) mit „Kernbefund, was belegt, was offen“.
- Aktualisierung von `README.md` (Warnhinweise/Status), `quellen.md`, `forschungsprotokoll.md`.
- Ggf. Aktualisierung der Ziel-/Roadmap-Doku.
- Ehrlicher „Nicht geklärt“-Abschnitt; keine Aussage „funktioniert“, ohne Test am Gerät.

---

## 3. Chronik dieser Forschung (was tatsächlich passierte)

### Runde 0 – Projektstart (20.12.2026, früh)

- GitHub-Snapshots von `SimonRenggli1/entrynav1-carplay`, `Tsherkin/bmw-entrynav-android-auto` und Reads von Issues/READMEs via GitHub API/raw; gespeichert unter `references/`.
- Forenlead CarTechnology 80075: „It's already open in BOLO … DUB-E100.“ Seite 403, Zitat über Suchindex.
- Eigene SVG-Karte (`images/entrynav1-access-map.svg`), Bildquellen versucht: EET-Bildhosts nicht per Shell ladbar; `web_fetch` erkannte PNG; FCC-Seiten 403. Diese Transportgrenzen transparent im `images/README.md` vermerkt.
- Chinesischer Teardown-Text (EET China/Eefocus) lieferte ESOC3, 1 GB DDRII, 512 MB SLC NAND; CarTech 106111 dagegen 32-GB-eMMC ⇒ Widerspruch notiert.

### Runde 1 – Deep-Research-Fan-out (5 Agenten)

**Tool-Aufruf:** fünf `subagent`-Calls in einer Nachricht (`bolo-researcher`, `uart-hardware`, `headunit-id`, `porting-plan`, `firmware-community`), nach `todo_write`/Arbeitsnotiz.

**Erkenntnisse und Abläufe:**

- **`headunit-id`:** Primärquellen: NHTSA-SIB B65 09 16 (02/2019), bmwfans-ETK F31N 316d; Cutover F31 316d: EntryNav bis 7/2017, EntryNav2 („GPS2“) ab 7/2017. Ein 2018* produzierter* F31 316d hat wahrscheinlich EntryNav2/NBT EVO. Sofortprüfung: Kartenversion ROUTE/WAY/EVO.
- **`bolo-researcher`:** BOLO = wahrscheinlich V850-Firmwarekomponente („V850 Bolo version“ in CarTech 125203, `pRoxxxDD` 97240). EntryNav 1 (Tegra) hat keinen belegten V850/Bolo; SSH-Erfolg Einzelposten. Zusatz-Snippet im BOLO-Post nach `research`: Quadlock-Ethernet-Pins nur CIC/CIC-MID.
- **`firmware-community`:** **Durchbruch:** Direktdownload der drei BMW-Binaries mit `curl -4 --http1.1` funktionierte (frühere Shell-Versuche mit Standard-curl scheiterten an HTTP/2). Manifeste: alle drei zielen auf ECU `EntryNav`. 66 ELFs statisch analysiert; ARMv7-A, Cortex-A9, VFPv3-D16, **Hard-Float**, kein NEON-Tag, `/lib/ld-linux.so.3`, GLIBC 2.4/2.7. Kein Kernel/Bootloader/libc/Rootfs, kein CarPlay/iAP2. Apple-Plugin/BMWiAP iAP1; `DRM_DEVICE=/dev/i2c-0`. Agent schrieb die Binaries/Reports in `references/bmw-official-updates/upd07041-analysis/`.
- **`uart-hardware`:** UART-Reddit (r/CarHacking 1x0q2k1) 57.600 Baud/U-Boot/„Got shell root password“ nur Einzelbehauptung; ein Kommentar `[removed]`. Foren-Volltext stützt: Visual Boost **ohne Touch** = EntryNav, **mit Touch** = EntryNav2; Autor nennt Touchstatus nicht. Kein öffentlicher UART-Pinout/Dump.
- **`porting-plan`:** Upstream-Code vollständig analysiert: generischer Kern (iAP2/AirPlay/ACP/NCM/Crypto) vs. EntryEvo-spezifische Module (`cp_display_evo`, `cp_alsa_evo`, `cp_source_evo`, `cp_knob_evo`, `cp_touch_evo`, `hmiapp`); Simons 40 HAL-Funktionen nur Mock; Entry Plus/zukica/Jiraiya43-Nutzerweg braucht Root/SSH; EntryNav1-USB-Installer nicht belegbar.
- **Lead-Verifikation:** VFPv3-D16-Korrektur (kein NEON); Hashes selbst geprüft; Link- und Dateiintegrität geprüft.
- **Weitere Artefakte:** upstream `entry-carplay` vollständig nach `references/upstream-entry-carplay/` geladen; read-only `scripts/entrynav1-inventory.sh` mit `sh -n` + macOS-Smoke-Test (Exit 0, 402 Zeilen) geschrieben.

### Runde 2 – Vier gezielte Lücken (T9–T12)

- **T9 FCC/Marelli-Spec:** `r.jina.ai` auf `fccid.io/m/...pdf` → 196.695-Byte-Volltext (145 S., Rev 1.00, 22.05.2015), archiviert unter `references/fcc/`. Figuren fehlen im Text; die **FCC-Fotos** kamen in Runde 3 über einen Wayback-Snapshot der fcc.report-PDF (direkte Portale 403). Inhalt: ESoC3, 1 GB DDRII, 512 MB SLC NAND + optional 16 GB Micron MTFC16GEK; Apple-Authentication-Chip in Basis-Tabelle; optionaler UART (Fakra-Pin 11/14) am MPC5668G/MAX3221E/RS-232, nicht Linux; 3 USB-Controller, SAF7741HV/Dirana II.
- **T10 Reddit r/MINI 1x094vg:** Post per Arctic Shift; Kommentare; Referenzbild direkt über `i.redd.it` geladen → `images/reference-mini/visual-boost-display-identical-not-own.png`. Kein Touchstatus; Bild ist nicht vom Autor.
- **T11 BOLO-Gegenprobe:** 127 Dateien aus UPD07041/44/52 dekomprimiert und durchsucht: `bolo`/`v850` = 0 Treffer. Schwächt BOLO-Hypothese. (Ausnahme-Zufallstreffer `d70f` in Log-String ausdrücklich als solcher vermerkt.)
- **T12 EntryNav2-Zweig:** In `docs/runde-2026-12-20-nachtrag.md` dokumentiert: Entry Plus/entry-carplay setzen offenes Root-SSH voraus; bei WLAN-Einheiten FSC-/Werk-CarPlay-Weg; NBT EVO eigener QNX-Weg. Nicht mit EntryNav1 vermischt.

### Runde 3 – drei gezielte Tiefenprüfungen (abgeschlossen)

- **T13 Debug-Jobs (`diag-job`):** Subagent fand die öffentliche [EdiabasX-SGBD-Doku zu `entrynav.prg`](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/) (Commit 08.02.2026, 105 Jobs). Belegt: `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` liefert einen Status (unsigned char + Text); `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` hat Argument `0/1` = AUS/EIN. **Nicht dokumentiert:** SID/RID/SecurityAccess. `31 03 28` ist nur 3 Bytes und damit formal ungültig; `7F 31 13` ist erwarteter Längenfehler und sagt nichts über Debug-Status. EntryNav2-Debug (`31 01 A0 B0`, nach `27 15/16`) ist nicht übertragbar; NBT EVO nutzt `A0B0` sogar für „Telnet aus“. Nächster risikoarmer Schritt: nur den argumentlosen Status-Job auf Bench via Tool32 ausführen und Request/Response aufzeichnen. Siehe `docs/runde-3-ergebnisse.md`.
- **T14 FCC-Fotos (`fcc-photos`):** Subagent hat das 6-seitige FCC-Exhibit „Internal photo“ (Doc-ID 2678197) **über einen Wayback-Snapshot** geladen: `https://web.archive.org/web/20250109112804id_/https://fcc.report/FCC-ID/RX2EN2/2678197.pdf`; wegen gzip-kodierter Antwort war `curl --compressed` nötig. Direkte fccid.io/fcc.report/Attachment-URLs = 403; `r.jina.ai` auf das Foto-PDF lieferte keine Bilder. Aus dem PDF wurden sechs JPEGs (1600×1200, PyMuPDF) extrahiert, SHA-256 und Bildbefunde in `references/fcc/photos/README.md`. Sichtbar: Hauptplatine mit NXP SAF7741HV/125, 2× TEF7000HN, Pulse HX1188NL; separate Laufwerksbaugruppe (ST STA1050V7, ISSI IS42S16100F, Amtek AMS810FM). **Logic Core, Tegra, RAM/NAND, Apple-Chip und UART/JTAG sind von Metallabdeckungen verdeckt**; Fotos bestätigen/widerlegen die Spec nicht. Ein label `TT+`/`TT−` auf der Laufwerksplatine ist kein UART-Header.
- **T15 Apple-Auth aus ELF (`apple-auth-re`):** Mit `xcrun llvm-objdump 17` (ARM), `nm`, Python-stdlib-Literalpool-Auswertung wurde `libBMWiAP` statisch dekodiert: `CAuthDevice` @ `0x42b20`; `0x42b8c movw r1,#0x0703` (I2C_SLAVE), `0x42b90 mov r2,#16` (0x10), `ioctl`; `i2cRead/i2cWrite` nutzen `i2c_msg.addr=0x10` und `I2C_RDWR`; Pfad `/dev/i2c-0` kommt aus `DRM_DEVICE`-Config über `ceconn` → Apple-Plugin → `InitDevice` → `StartAuth` → `CAuthDevice`. UPD07041/44 in den relevanten Bytes identisch. I²C-Adresse **0x10 hartcodiert** (7-Bit), HID-Teil über `/dev/hidraw%d`; Registerfolge/Timing und Hardwareverifikation offen. Ergebnis: `docs/apple-auth-aus-elf.md`.
- **Playbook-Lehre aus Runde 3:** Subagenten brauchen teils mehrere Anläufe; nach ~5–10 Minuten mit `send_message` einen Abschluss-Turn erzwingen. Ergebnisse werden erst nach Abschluss glaubwürdig geprüft (Korrekturen beachtet: etwa VFPv3-D16 statt VFPv3, kein NEON-Tag). Bei Reverse Engineering lohnt die genaue Tool-Angabe (Disassembler + Python-Literalparser) und die Trennung belegt/plausibel/Hypothese.


### Runde 4 – Verifikation und Portierungsabgleich

- **SGBD-Doku archiviert:** `curl -LfsS -A 'Mozilla/5.0' <URL> -o references/ediabasx/entrynav-sgbd-doc.html` (948.664 Bytes), HTML zu Text gestrippt und nach Job-/Argument-Begriffen durchsucht. Ergebnis: Debug-Job-Doku bestätigt, aber **keine Request-Bytes/SID**; 105 Jobs; keine Shell-/SSH-Route. Die eigene HTML-Kopie + SHA im README bewahrt den Stand vor Seitenänderungen.
- **Codeabgleich:** Upstream `cp_acp.c` (Apple ACP) prüft Chipversionen 0x03/0x05/0x07 und Default `/dev/i2c-0`, `0x10`; EntryNav-1-`libBMWiAP` setzt `I2C_SLAVE` auf `0x10`. Daraus folgt: Apple-Auth ist für die Portierung voraussichtlich **wiederverwendbarer Standardcode**, sofern `/dev/i2c-0` zugänglich und Chipversion kompatibel ist. Statische Ableitung, keine Hardware-Verifikation.
- **Community-Check per GitHub API:** `pushed_at`, stars/forks/issues für entry-plus, entry-carplay, Tsherkin, Simon; nur EntryNav2-Issue #3 (HUD) neu. Kein Root-/Installer-Fortschritt.
- **Dokumentation:** `docs/runde-4-ergebnisse.md`, Aktualisierung `docs/ziel-einfache-installation.md`, `docs/forschungsprotokoll.md`, `references/README.md`. Linkchecker erneut grün.


### Runde 5 – Quellenbilder, Grenzen, Kontakt-/Bench-Vorbereitung

- Der chinesische Teardown-Artikel (EET China/Eefocus) wurde per `r.jina.ai` als Text gesichert; dadurch kennt man alle Bild-URLs. **Bilder selbst blieben unerreichbar** (Timeout des Hosts, Wayback 404, Bildproxys Timeout, `r.jina.ai` auf die Bild-URL liefert nur automatisch generierte Alt-Beschreibungen, kein Bild). Diese Negativevidenz wurde dokumentiert; keine Platzhalterbilder.
- Konkrete nächste Kontakte (BOLO/W850?, UART-Pinout/Touchstatus, Reverse-Engineering-Stand) als Kopiervorlagen festgehalten, **nicht versendet**.
- Ergebnis: Weitere breite Suche bringt derzeit wenig; die Blocker sind ein Messwert am Auto (Kartenversion), zwei menschliche Antworten (Foren-/Reddit-Poster) und ein Bench-Zugang. Neue Runden sollten nur bei neuen Quellen/Kontakten oder neuen Primärdokumenten weitersuchen; sonst droht Doppelrecherche. Der nächste sinnvolle technische Schritt on-site ist ein read-only Inventar- und ein argumentloser Debug-Status-Job.


### Runde 6 – FCC-External-Photos und Quellenabschluss

- Wayback-CDX-Abfrage per Python/`urllib`: `https://web.archive.org/cdx/search/cdx?url=fcc.report/FCC-ID/RX2EN2/<doc>.pdf&output=json&filter=statuscode:200&collapse=digest&limit=5`. Ergebnis: nur 2678196 (External), 2678197 (Internal) und 2678200 (Test Report) waren im Snapshot; User-Manual/Label/BOM nicht.
- Download per `curl -LfsS --compressed 'https://web.archive.org/web/20250110040502id_/https://fcc.report/FCC-ID/RX2EN2/2678196.pdf'` (gzip-kodierte Wayback-Antwort!). Mit PyMuPDF geöffnet: 6 Seiten, je 4 Bilder, kein Textlayer; Seiten als PNG gerendert und mit `read_image` gesichtet. Labelfunde: „MAGNETI MARELLI“, „ENTRY NAV USA 5.1.1“, „129/14/EMC“, „Headunit MAGNET_1408“, Datum 18/11/2014; Rückseite mit Lüfter, FAKRA, großem Mehrfachstecker, kein USB-A-Port. **US-2014-Muster**, nicht die Ziel-Unit.
- Auch die vollständige FCC-Metadatenseite per `r.jina.ai` gelesen: Block diagram/Schematics/Operational description sind „Metadata only“; damit ist diese Quelle für UART/Logic-Core ausgeschöpft. Dokumentiert in `docs/runde-6-ergebnisse.md`.

---

## 4. Was bei dieser Recherche besonders wirksam war

1. **Primärquelle, die alle Berichte schlägt:** Das Herunterladen der echten `.bin`-Pakete und der 145-seitigen FCC-Spec lieferte ABI, ECU-ID, UART-Zuordnung, Speicher und Apple-Authentication-Chip – Dinge, die Foren nur widersprüchlich behaupteten.
2. **Subagenten für Parallelität, Lead für Verifikation:** Agenten fanden Pfade (BMW CDN per `curl -4`, Slack-Reader, GitHub-API, Reddit-Archive), der Lead prüfte Hashes/ELF-Zusammenfassungen und integrierte.
3. **Gezielte Rückfrage beim Agenten:** Nach der ersten Firmware-Meldung („UPD07041 ist abrufbar“) wurde der Agent beauftragt, **alle drei Binaries, Manifeste, Configs, ELF-Analyse und Hashes** in einen archivierten Ordner zu schreiben, statt nur zu berichten. Das machte die Arbeit dauerhaft nachvollziehbar.
4. **Präzise Suchanfragen mit Zitaten** statt generischer Keywords; `research` zum Kontexterweitern.
5. **Widerspruchsführung:** Die 512-MB/32-GB-Frage wurde nicht als „32 GB ist falsch“ abgetan, sondern mit der Spec als „512 MB SLC-NAND + optional 16 GB Managed NAND“ erklärt; 32 GB bleibt als offene spätere Variante.
6. **Negative Evidenz archivieren:** BOLO/V850 nicht in Payloads (0 Treffer), CarPlay/iAP2 nicht in Paketen, Reddit-Kommentar `[removed]`, nicht abrufbare Cloudflare-Seiten. Fehlende Treffer verhindern, dass ein späterer Agent dieselbe falsche Fährte erneut verfolgt.
7. **Kein Overclaiming:** Beim BOLO-SS H-Kommentar wurde aus einer Suchindex-Fortsetzung („Quadlock-Pins“) nicht auf EntryNav1 geschlossen; die BIS-/Visual-Boost-Diskussion wurde mit Primärquellen relativiert.

---

## 5. Fehler, Fallen und was man anders machen sollte

- **IPv6/HTTP2 vs. HTTP1.1:** `curl` scheiterte an `HTTP/2 stream ... INTERNAL_ERROR` und Timeout; `-4 --http1.1` war der entscheidende Fix. Nicht vorschnell „Datei nicht verfügbar“ schlussfolgern.
- **Rate-Limits:** Viele breite Suchanfragen mit `multi_search`/`web_search` können Quota aufbrauchen. Erst `free_search_test`; dann enge Zitate; Engine-Rotation; `research` nur gezielt.
- **`multi_search`-Bug:** invalid JSON; nicht in einen Workflow zwingend einbauen, mehrere `advanced_search`-Calls sind stabiler.
- **Falsche Engine-Anzeige:** Immer die Zeile „Search (engine)“ lesen; ein `engine`-Feld ist nur ein Wunsch, kein Versprechen.
- **PDF vs. Text:** `web_fetch` verweigert PDFs; `r.jina.ai` liefert Text ohne Figuren. Anschließend nötige Pin-/Bildfakten separat aus Bildern/FCC-Fotos oder Herstellernormen nehmen. Aus OCR/Reader-Text können Kopf-/Fußzeilen mehrfach eingefügt sein (z. B. „BBM MW W…“).
- **Bilder nicht als Beweise überdehnen:** Reddit-Beispielbild = „nicht mein Bild“, FCC-Fotos = EN2-Referenzmodule, keine Einbau-/Unit-Fotos des Zielautos. Immer Quelle und Aussagegrenze notieren.
- **Thread-Aussagen von Beteiligten sind keine Lösung:** 57.600-Baud-Behauptung, BOLO-SS H, FSC/Secret-Key-Aussagen = Berichte; keine Anleitung.
- **C++-Namensmüll:** `iAP2`/`MFi`-Regex mit Wortgrenzen; sonst false positives aus Längensuffixen/`DEMFileHandlerThread`.
- **Keine Hardwarekommandos aus Forumsthreads ungeprüft am Alltagsauto:** Kein Flashen, keine UART-Pins kurzschließen, keine fremden Tools. Die FCC-Spec zeigt zudem: der externe Fakra-UART ist **RS-232 (MAX3221E)**, nicht TTL; ein direkter USB-TTL-Adapter ist falsch. Diesen Warnhinweis immer im Dokument behalten, wenn über UART berichtet wird.
- **Generation zuerst prüfen:** Bevor teure Hardware/Arbeit in die falsche Plattform fließt: Kartenversion ROUTE/WAY/EVO, FA/SVT/vorherige Generation; bei 2018er F31 316d ist EntryNav2/NBT EVO wahrscheinlicher.
- **Archivpfade/Anker:** Nach Dokumenten-Änderungen Linkchecker laufen lassen. Ein Tippfehler in einem finalen Link (`upd07041-analytics` statt `-analysis`) passiert leicht; Linkchecker deckt lokale Fehler ab.
- **Subagenten sind nicht automatisch aktuell:** `list_agents` zeigt `inactive` auch für fertig, Abschlussmeldungen kommen als Nutzer-/Systemnachricht; mit `wait_agent`/`send_message` arbeiten. Bei „nur Nachtrag“ Vollbericht nachfordern. Ein Subagent, der zu breit sucht, bremst – früh mit Fokus/Zeitrahmen nachsteuern.
- **Schreibkonflikte:** Jeder schreibende Agent braucht einen exklusiven Ordner und darf keine bestehenden Doku-Dateien ändern; Lead integriert danach. Dateien nach Subagenten lesen/hashen, nicht blind vertrauen.
- **Keine Tricks gegen Zugriffsschranken:** Cloudflare/Reddit-Blocks wurden nur über öffentliche Indizes/Archive und `r.jina.ai` genutzt; Logins, CAPTCHA-Umgehung, gezahlte Schranken wurden nicht umgangen. Bei fehlendem Zugriff: als solches dokumentieren.

---

## 6. Template für andere Themen

### 6.1 Auftrag/Briefing für einen neuen Agenten

```text
Thema: <klare Frage>
Ziel: <was am Ende belegt/entschieden sein soll>
Umgebung: <Pfad>, nur lesend / Schreibbereich: <falls nötig>
Annahmen: <was der Mensch gesagt hat und was noch unbewiesen ist>
Bekannter Stand: <Fakten, URLs, bereits Widerlegtes>
Teilfragen (nicht überlappend):
  1. ...
  2. ...
  3. ...
Methodik:
  - Primärquellen zuerst (offizielle Dokumente, Code/Commits, Forenposts von Beteiligten).
  - Mehrsprachig suchen (EN; ZH/DE/RU, wo relevant); Konzepte übersetzen.
  - Snippets nur als Snippet kennzeichnen; blockierte Volltexte nicht behaupten.
  - Jede Kernaussage: URL + Datum + kurzes Zitat + Konfidenz.
  - Widersprüche/negative Befunde/unzugängliche Quellen explizit nennen.
  - Nichts erfinden; keine Schreibzugriffe an Hardware/Geräten.
Output: kompakter Evidenzbrief auf Deutsch mit Quellen, Konfidenz, offenen Punkten; keine Dateien schreiben.
```

### 6.2 Generischer Ablauf für eine neue Recherche (eine Nachricht = ein Durchlauf)

1. `todo_write` mit 5–8 Punkten.
2. Optional `create_goal`, falls der Auftrag länger als eine Runde läuft.
3. Arbeitsnotiz schreiben (`write`), Suchfragen.
4. `free_search_test` (Engine-Gesundheit) → 3–5 `advanced_search`-Calls parallel (unterschiedliche Sprachen/Phrasen) → Top-Quellen mit `web_fetch` lesen.
5. Für jeden größeren Zweig 1 `subagent` mit obigem Template; Schreibbereiche exklusiv.
6. Parallel lokal: Archive/Binaries holen, Hashes, Primärtexte lesen.
7. Abschlüsse einsammeln (`wait_agent`, `send_message`), Behauptungen gegen Primärquelle/Zahlen prüfen.
8. In `references/` snapshotten, in `docs/` Evidenzbericht schreiben (mit „Nicht geklärt“), `quellen.md` und `forschungsprotokoll.md` ergänzen, Linkchecker + Hashes.
9. Kurze Endantwort: Ergebnis zuerst, Datei-Links, offene Punkte.

### 6.3 Evidence-Grading (überall gleich verwenden)

- **Primär/verifiziert:** Quelle/Gesetz/Datei selbst gelesen oder Hash nachgerechnet.
- **Doku/Code:** direkt in Repo/Issue/Doku.
- **Statik:** aus ELF/Firmware abgeleitet; kein Live-Test.
- **Bericht:** Foren-/Besitzerangabe, plausibel, nicht reproduziert.
- **Snippet:** nur Suchindex, Vollseite blockiert.
- **Hypothese/Unbelegt:** nicht als Tatsache behandeln.

---

## 7. Referenz auf die konkreten Projektartefakte

- Projekt: [`carplay-f31-entrynav/README.md`](../README.md)
- Runde 1: [`docs/runde-2026-12-20-ergebnisse.md`](../docs/runde-2026-12-20-ergebnisse.md)
- Runde 2: [`docs/runde-2026-12-20-nachtrag.md`](../docs/runde-2026-12-20-nachtrag.md)
- Quellen: [`docs/quellen.md`](../docs/quellen.md)
- Chronik: [`docs/forschungsprotokoll.md`](../docs/forschungsprotokoll.md)
- ELF-/Paketanalyse: [`references/bmw-official-updates/upd07041-analysis/`](../references/bmw-official-updates/upd07041-analysis/README.md)
- FCC-Spec: [`references/fcc/README.md`](../references/fcc/README.md), Fotos: `references/fcc/photos/`
- Upstream CarPlay-Kern: `references/upstream-entry-carplay/`
- Inventarskript: [`scripts/entrynav1-inventory.sh`](../scripts/entrynav1-inventory.sh)

**Hinweis zu diesem Protokoll:** Es beschreibt die eingesetzten Werkzeuge, Methoden und tatsächlichen Befunde. Es ist keine Anleitung, fremde Zugriffsschranken zu umgehen, und enthält keine Zugangsdaten. Hardware-/Root-Aktionen am Alltagsauto sind ausdrücklich nicht Teil der bisherigen Arbeiten; es wurde nichts geflasht oder installiert.
