> **Stand 20.12.2026, nach Safari-Durchlauf:** Die meisten P0/P1-Seiten wurden inzwischen direkt im Safari des Nutzers geladen und als Text/AX-Baum archiviert (`references/safari-crawl/README.md`). Diese Liste bleibt als Herkunftsnachweis der Anforderung; offene Restpunkte: eefocus-Bild/Artikel (Captcha), EET-Bilder als Dateien, private Antworten/DMs. Die hervorgehobene Seite 80075 Seite 1 ist erledigt.

# Export-/Zugriffsliste für die vom Nutzer zu öffnenden Seiten

Stand **20.12.2026**. Diese Liste enthält alles, was ich im Rahmen der Recherche **nicht oder nur als Suchsnippet/Archivkopie lesen konnte** und was für die EntryNav-1-Software-/SSH-Frage relevant sein kann. **Am wertvollsten sind P0-Punkte.** Mir ist klar, dass niemand „das ganze Internet“ lesen kann; das ist auch nicht behauptet. Die Recherche war eine gezielte, mehrsprachige Suche mit Quellen-/Archivarbeit, mit Deckungslücken durch Cloudflare, Anmeldungen, Suchmaschinen-Ratelimits, Sprachen und nicht indexierte Inhalte.

## Bereits vollständig/ausreichend vorhanden – bitte nicht erneut exportieren

- **CarTech 80075, Seite 2:** vollständiges PDF + Text (vom Nutzer bereitgestellt), `references/cartechnology-80075/`.
- **FCC EN2-Spezifikation:** Textauszug (145 S.) und Original-PDF mit Figuren (146 S.) vorhanden; Figuren am 26.12.2026 ausgewertet.
- **FCC Internal Photos, External Photos:** PDF + JPEGs (aus Wayback), `references/fcc/photos/`.
- **Reddit-Threads:** 1x0q2k1, 1ycdyte, 1yj6161, 1x094vg inkl. Kommentare in `references/reddit/` (Arctic-Shift-Archiv).
- **Offizielle BMW-Updatepakete** UPD07041/44/52, Manifeste, Configs, ELF-Analyse: `references/bmw-official-updates/upd07041-analysis/`.
- **GitHub-Repos** Simon, Tsherkin, upstream entry-carplay, READMEs von EntryNav2/NBT-EVO: `references/`.

## P0 – entscheidend für SSH/Login/Zugang

| Seite / Was | URL / Zugang | Warum |
|---|---|---|
| ~~**CarTech Thread 80075, Seite 1**~~ **erledigt 20.12. über Safari** | https://cartechnology.co.uk/showthread.php?tid=80075 | Seite 1 per CUA im echten Safari gelesen: `references/cartechnology-80075/page1-visible-text.txt` (2023er NBT-Kontext, clear_v850, L5-Key; keine EntryNav-1-Prozedur). |
| **Alle Beiträge von `bїшшёяSLO`** (Profil: https://cartechnology.co.uk/member.php?action=profile&uid=99232 – bitte prüfen) und **`pRoxxxDD`** (im Thread 80075 auf Namen klicken → „Find all posts“/„Find all threads“) | Profil → Beiträge anzeigen; Liste als PDF/HTML exportieren, mindestens Titel + URLs; besonders zu EntryNav, Linux, SSH, USB, Bolo, DUB-E100 | bї nennt die Adapter und den Hash; er hat vielleicht eine eigene Anleitung/Logs oder kennt pRoxxxDDs BOLO-Workflow. pRoxxxDD kennt BOLO. |
| **CarTech 13732** | https://cartechnology.co.uk/showthread.php?tid=13732 | CIC+DUB-E100-IP-/Subnetz-Bericht; nur Snippet „160.48.199.98, SM 198.51.100.128, DG 160.48.199.99“. |
| **CarTech 111203** „OrangeTool for BMW HU“, insbes. Seite 2 | https://cartechnology.co.uk/showthread.php?tid=111203 · Archiv: https://cartechnology.co.uk/archive/index.php/thread-111203-2.html | pRoxxxDD-Originalpost: EntryNav brauche DUB-E100; OrangeTool-Unterstützung. Volltext/PNs könnten BOLO erklären. |
| **CarTech 97240** „Anybody dump V850 D70F3366GJ CIC E-series?“ | https://cartechnology.co.uk/showthread.php?tid=97240 | Bolo-/V850-Bezug von pRoxxxDD; klären, ob „BOLO“ dort dieselbe Bedeutung hat. |
| **CarTech 125203** „NBT EVO retrofit – Component Protection … SSH …“ | https://cartechnology.co.uk/showthread.php?tid=125203 | Snippet „V850 Bolo version: 20051B“; Kontext könnte BOLO einordnen. |
| **MHH AUTO – „BMW CIC FTP How to“** | https://mhhauto.com/Thread-BMW-CIC-FTP-How-to | CIC-IP/root-Zugang/Password-Berichte; nur Suchsnippet/403; Analogie. |

## P1 – wichtig für Hardware, Fehlersuche, Kontext

| Seite / Was | URL / Hinweis |
|---|---|
| **CarTech 123954** „BMW Entrynav 1 dump files“ | https://cartechnology.co.uk/showthread.php?tid=123954 – DebugMode war Enavevo, aber evtl. Dumps/Links. |
| **CarTech 106111** „Entrynav (1) EMMC 32GB Dumpfile“ | https://cartechnology.co.uk/showthread.php?tid=106111 |
| **CarTech 125088** „Entrynav wlan usb port open ssh“ | https://cartechnology.co.uk/showthread.php?tid=125088 |
| **CarTech 59090** „NBT, NBTevo, EntryNav1, EntryNav2 ToolKit Reader v2.2“ | https://cartechnology.co.uk/showthread.php?tid=59090 – vermutlich nur Diagnose, aber prüfen. |
| **CarTech 36761** / **35773** CIC-FTP/Zugang | https://cartechnology.co.uk/showthread.php?tid=36761 · https://cartechnology.co.uk/showthread.php?tid=35773 – CIC-Analogie (IPs/Passwörter; nicht übertragen ohne Test). |
| **FCC RX2EN2 – fehlende Anhänge** (auf fccid.io mit normalem Browser oft direkt): **User Manual 2678195**, Declaration 2678194, **Label 2678198**, Test Setup 2678199, **Test Report 2678200**, **Parts List/BOM 2678189**, Antenna spec 2678187 | Die FCC-Liste: https://fccid.io/RX2EN2 ; die Spezifikation als Original-PDF mit **Figuren**: https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf **ist seit 26.12.2026 vorhanden** (SHA-256 `9f4f94e9...a79a9d`; lokal `/workspace/reports/entrynav-manual-2026-12-26/manual.pdf`; Analyse in `reports/MANUAL-*.md`). „Block diagram“, „Schematics“, „Operational description“ sind bei fcc.report „Metadata only“ – nicht exportierbar. |
| **EET-China/Eefocus-Artikelbilder** (7 Bilder; Host aus meiner Umgebung nicht erreichbar): | `https://static.mianbaoban-assets.eet-china.com/2020/6/BrEjAb.png` · `…/EBVzmq.png` · `…/jMZJbm.png` · `…/EBfUva.png` · `…/MBNj6j.jpeg` · `…/Z32eYf.png` · `…/aYvye2.png` (jeweils Base `https://static.mianbaoban-assets.eet-china.com/2020/6/`). Im Browser speichern (Originaldateiname); besonders **`jMZJbm.png`** = Mainboard vorn/hinten. |
| **Reddit direkt** (Archiv habe ich; gelöschter Kommentar in 1x0q2k1 vom 11.10.2026 ist im Archiv `[removed]`) | https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/ · https://www.reddit.com/r/CarHacking/comments/1ycdyte/bmw_entrynav_1_magneti_marelli_looking_for_help/ · https://www.reddit.com/r/CarHacking/comments/1yj6161/wired_carplay_for_bmw_entryna2_entryevo_with_no/ · https://www.reddit.com/r/MINI/comments/1x094vg/modifying_mini_visual_boost_software/ – nur nötig, falls im eingeloggten Zustand mehr sichtbar ist. |
| Drive2-Erfahrungsberichte (nur Suchsnippets/Bewertung, nicht vollständig gelesen) | https://www.drive2.ru/l/614693796331918466/ (CarPlay/Android-Box am EntryNav) · https://www.drive2.ru/l/10044520/ (EntryNav mit Navi S606A) · https://www.drive2.ru/l/724742540766493002/ (EntryNav-1-Ende) |
| BimmerFest FlashXTool Reader | https://www.bimmerfest.com/threads/nbt-nbtevo-entrynav1-entrynav2-flashxtool-reader-v8.1413299/ |

## P2 – was Suchmaschinen/Portale blockierten (manuelle Suche im eingeloggten Browser kann helfen)

- **Google/Baidu/Yandex:** automatisierte Abfragen CAPTCHA/429; ich konnte nur Brave/Bing/Tavily/Firecrawl/Parallel/Exa-Fallbacks nutzen. Bitte manuell in Google/Baidu/Yandex eingeben und die **Top-Treffer als PDF** sichern:
  - `"160.48.199.99" "EntryNav"` bzw. `"160.48.199.99" ENTRYNAV1`
  - `"ibCivcU3uiaE"` (Hash; falls jemand ihn bereits geknackt hat)
  - `"EntryNav1" SSH OR Telnet OR "DUB-E100" OR "AX88772B"`
  - `"EntryNav" "160.48.199.98"`
  - Chinesisch: `宝马 ENTRYNAV 一代 主机 SSH 密码 160.48.199.99`; `宝马 小主机 DUB-E100 刷机`
  - Russisch: `BMW EntryNav1 SSH DUB-E100 root пароль`
- `grep.app` (öffentliche Code-Suche) lief aus meiner IP in HTTP 429; eine Suche nach `160.48.199.99`, `ibCivcU3uiaE`, `DUB-E100 EntryNav` könnte Code/Skripte finden.
- **Foren-PNs:** bї und pRoxxxDD können nicht per Seite exportiert werden. Falls du dort angemeldet bist: im Thread 80075 antworten/PN mit den Fragen (unten). Keine Zugangsdaten hierher kopieren; ein Screenshot/PDF der Antwort genügt. CarTech-Registrierung kostet derzeit 30 € und garantiert keine Antwort.

## P0-Fragen, die ein Export oder eine Antwort klären müssten

1. **Hat bїшшёяSLO oder jemand anderes sich tatsächlich per SSH verbunden?** Welcher Adapter (genaue Revision/Chip), welche IP/Subnetzmaske, welcher Benutzer, welcher Port, welcher Befehl?
2. **Was heißt „BOLO“** in pRoxxxDDs Satz? Tool, Firmwarezustand, Menü, Zauberwort? Welcher Schritt passiert genau nach dem Anstecken des Adapters?
3. **Woher stammt der DES-Hash `[REDACTED-ROOT-HASH]`** (welche Datei/Partition, welcher Benutzer), und kennt jemand das Klartext-Passwort?
4. **Welche EntryNav-1-HWEL/SWFL/I-Step** hatte derjenige, bei dem die Adapter laufen sollten? Gibt es einen Erfolgsbericht oder nur Kernel-/Treibervermutung?
5. Bei wem lief **DUB-E100** (welche Revision; graue B1?) und bei wem **AX88772B**? Wurde USB-Stromversorgung/Hub gemessen?

## So exportieren

- Auf dem eigenen Rechner im Browser (nicht mit mir) öffnen; **Strg/Cmd+P → „Als PDF speichern“**; Dateiname z. B. `cartech-80075-p1.pdf`, `cartech-97240.pdf`, `mhh-cic-ftp.pdf`.
- Listen/„Find all posts“ ebenso als PDF; die Links der Treffer sind wichtiger als die Formatierung.
- Bilder per Rechtsklick → „Bild speichern unter“ mit Originalnamen.
- Dateien in `$HOME/Downloads/` ablegen oder hier anhängen; ich übernehme sie ins Projekt. **Keine VIN, keine Passwörter, keine Cookies/Logins in Exporte** (VIN/Mail schwärzen). Bei privaten Nachrichten nur den technischen Inhalt ohne persönliche Daten.
- **Priorität:** P0-Seiten zuerst; P1-Bilder/FCC nur, wenn es nicht zu viel Aufwand ist. Alles muss nicht sein.

## Grenzen meiner Recherche – ehrlich

- Ich habe **nicht das ganze Internet** durchsucht; das ist mit Suchindizes nicht möglich. Ich habe mehrere Runden mit 8 Subagenten, mehrsprachigen Queries (EN/DE/ZH/RU/TR), Suchindex-Fallbacks, Archiven (Arctic Shift/PullPush/Wayback), GitHub-API, `r.jina.ai`-PDF-Extraktion, Firmware- und ELF-Statik durchgeführt. Die Funde sind in `docs/quellen.md`, Chronik in `docs/forschungsprotokoll.md`, Methodik in `docs/recherche-methodik-und-werkzeugprotokoll.md`.
- **Nicht gesehen:** geschlossene Foren-/Loginbereiche, private Nachrichten, Bezahlschranken, nicht indexierte Posts, Discord/Telegram, viele fremdsprachige Nischenforen; dynamische Seiten blockten meine Abrufe. Exporte von dir können genau diese Lücken schließen.
- Aktueller Engpass ist nicht weitere öffentliche Software, sondern **bestätigter SSH-Zugang/Passwort**; das Auto muss für den Ein-Test minimal bewegt werden – alles andere lässt sich vorher mit deinen Exporten und den archivierten Binarys vorbereiten.
