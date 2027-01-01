# Update 22.12.2026 - Reddit 1ypowoe: NW-Agency-SSH-Lead und PSdZData-Root-Hinweis

Stand 22.12.2026 15:00 MEZ. Quelle: Thread r/hardwarehacking 1ypowoe ("BMW EntryNav 1 CarPlay", u/MastodonParty9065), erneut geladen ueber den neuen Share-Link https://www.reddit.com/r/hardwarehacking/s/M99UnntfYF. Direkter .json-Abruf blockiert (403); gelesen per Chromium-DOM, versteckte Antworten ueber die Kommentar-Unterthreads (/comment/<id>/?force-legacy-sct=1) nachgeladen. Neuer Stand: **13 Kommentare** (vorher 5), Post-Score 5. Archiv: references/reddit/1ypowoe-post-comments.json (13 Kommentare) und references/reddit/1ypowoe-bmw-entrynav1-carplay-reddit.md.

## 1. Was neu ist (gegenueber dem 21.12.-Stand)

| Nr | Zeit (UTC) | Autor | Inhalt (neu) |
|---|---|---|---|
| 1 | 2026-12-21 09:18 | Cosmic_Raymond | Antwort auf NIDGE11s QEMU-Empfehlung: bittet um QEMU-Tricks zur Emulation solcher Automotiv-Systeme. |
| 2 | 2026-12-21 11:05 | NIDGE11 | "Nothing past what a single google search will get you, Sorry about that!" |
| 3 | 2026-12-22 05:06 | OwnedDiesel | "is this promising or fake? it says ssh port access activation for EntryNav also" + Link auf nw-agency.de (SSH-Port-Oeffnung, Variante 47029171421518). |
| 4 | 2026-12-22 06:59 | MastodonParty9065 | Vermutet, Anbieter meint nur EntryNav 2 (aehnliche Architektur wie NBT EVO, Open-Source-Repos fuer SSH); man solle per E-Mail nach EntryNav 1 fragen. |
| 5 | 2026-12-22 12:48 | OwnedDiesel | Habe dem Anbieter geschrieben; dieser habe gesagt: SSH auf **EntryNav 1 funktioniere**, sei aber **nur bis zum Neustart offen** ("open until restart only"); sein Tool erlaube unbegrenzte Versuche. OwnedDiesel haelt es fuer vielversprechend und vermutet, der Anbieter habe die Root-Credentials. |
| 6 | 2026-12-22 13:04 | MastodonParty9065 | "So I know by know how to probably get root credentials. As far as I understand you need the pdsz data or what's it called and you can gain access through them but I don't know how exactly. I will get the examples today from someone who tested it." |
| 7 | 2026-12-22 13:25 | OwnedDiesel | Bittet um Ergebnisse; sein Emulator laufe gerade mit CarPlay-UI-Tweaks und lade schon ein eigenes Testvideo. |
| 8 | 2026-12-22 13:36 | MastodonParty9065 | Bittet um die Dateien per DM; werde "everything" vermutlich open sourcen, sobald fertig. |

Alte Kommentare (unveraendert, jetzt in der 13er-Liste): NIDGE11 20.12. 23:23 (2018 spaet fuer ROUTE; MFi-I2C-Chip fraglich; PSdZData/QEMU empfohlen), MastodonParty9065 23:11 und 23:54, NIDGE11 23:56, Cosmic_Raymond 21:45.

## 2. Die neue kommerzielle Spur: NW Agency

- Produktseite: https://nw-agency.de/products/aktivierung-ssh-port-fur-headunit-bmw-nbt-evo (Variante 47029171421518). Gespiegelt unter references/nw-agency/ (Markdown-Text + Shopify-JSON); direkter curl-Abruf lieferte HTTP 429, Inhalt ueber r.jina.ai.
- Anbieter: NW Digital Agency (nw-agency.de), unabhaengig von BMW/MINI; 40,00 EUR inkl. MwSt. fuer "Tool + Anleitung (digital per E-Mail)".
- Beworben: SSH-Port-Oeffnung fuer **NBT, NBT Evo ID4, NBT Evo ID5/ID6, EntryNav und EntryEvo**; VIN-basiert ("fahrzeugspezifischer Zugangscode" aus der 17-stelligen VIN); Kunde oeffnet den Port selbst nach Anleitung; "Reversibel".
- Shopify-Metadaten: created_at 2023-09-07, published_at 2024-06-04; Tags u.a. entrynav, entryevo, nbt, ssh open, ssh tool, telnet, putty, f20-f36, f80-f87, g01-g31.
- **Nicht auf der Seite:** welche Generation mit "EntryNav" gemeint ist (EntryNav 1 vs. EntryNav 2/EntryEvo), IP/Subnetz, Port, Benutzername, Passwort, Root-Credentials, benoetigte Hardware (ENET/OBD/USB-Ethernet), Datei-/Dump-Umfang, Laufzeitbegrenzung, Ablauf des "Neustart"-Verhaltens.
- Foren-Aussage (OwnedDiesel, 22.12. 12:48 UTC): Anbieter habe per Nachricht bzw. auf Anfrage gesagt, SSH auf EntryNav 1 funktioniere, sei aber nur bis zum Neustart offen; das Tool erlaube unbegrenzte Versuche. Das ist eine **unbestaetigte Drittaussage** (kein Kauf, kein Screenshot der Nachricht, keine HWEL/SWFL, kein Test).
- Interpretation: "open until restart only" wuerde zu einem nicht-persistenten Debug-Feature passen, aber das ist nur eine Hypothese (die SGBD-Doku nennt Debug-Fazilitaeten ohne Persistenz-Angabe). "Reversibel" und VIN-Code legen ein einmaliges Freischalten pro Fahrzeug nahe; ein Zusammenhang mit dem DES-Hash oder PSdZData ist nicht belegt.
- Risiken: kommerzieller Drittanbieter, unbekannter Mechanismus, VIN-Weitergabe an Dritte, keine oeffentliche Dokumentation; ein Test waere nur auf einer Bench-Unit zu empfehlen, nicht am Alltagsauto.

## 3. Der PSdZData-Hinweis

- MastodonParty9065 schreibt (22.12. 13:04 UTC), Root-Credentials liessen sich "probably" ueber PSdZData (Tippfehler "pdsz data") holen; er wisse aber nicht, wie genau, und bekomme heute Beispiele von einem Tester.
- Diese PSdZData-Spur existiert im Projekt bereits: u/alfiestutoring (MINI F56 Visual Boost) berichtete, er habe den Shell-Root-Passwort-Hash aus PSdZData extrahiert und das Passwort geknackt ("Got shell root password"), ohne Pinout/Details/Passwort zu nennen (docs/software-und-zugang.md, Abschnitt 3d). Die neue Aussage ist eine Absicht, kein Nachweis.
- Erwartete Pruefung, falls Beispiele eintreffen: welcher PSdZData-Stand/PRG, welche Datei/Partition, welcher Hash/Benutzer, ob der Klartext zu `[REDACTED-ROOT-HASH]` passt, ob es derselbe Root-Account wie beim SSH-Zugang ist, und ob die Methode auf EntryNav 1 mit SWFL/ROUTE (nicht EntryNav 2) reproduzierbar ist.

## 4. Einordnung und Grenzen

- **Kein neuer belegter Zugang:** weder das NW-Agency-Produkt noch die PSdZData-Aussage liefern ein Login, Passwort, IP, Port oder eine verifizierte Anleitung. Es bleiben Foren-Berichte und kommerzielle Behauptungen.
- **Neue, pruefbare Kette:** (1) NW-Agency schriftlich fragen, ob EntryNav 1 (HU_ENTRYNAV, ROUTE) gemeint ist und was genau das Tool macht (Voraussetzungen, Hardware, Persistenz, Rechte, Root-Credentials, VIN-Bindung); (2) PSdZData-Beispiele von MastodonParty9065/der getesteten Person pruefen; (3) falls belastbar: auf einer separaten Bench-Unit testen und mit dem bestehenden DUB-E100/AX88772B-Lead/ENET-Stand vergleichen.
- **Widerspruch beachten:** Die frueheren Foren-Aussagen (CarTech 80075: nur USB-Ethernet-Adapter DUB-E100/AX88772B am HU-USB-Port, ENET nicht fuer SSH) sind mit dem NW-Agency-Tool nicht abgeglichen. Wenn der Anbieter SSH ohne Adapter ueber ENET/OBD oeffnet, waere das ein neuer Mechanismus; belegt ist das nicht.
- **Emulator:** OwnedDiesels Hinweis auf einen laufenden Emulator mit CarPlay-UI-Tweaks und Testvideo ist nur eine Aktivitaetsnotiz; kein Code/Repo genannt.
- **Offene Fragen:** Was ist "EntryNav" beim Anbieter genau? Was heisst "open until restart only" konkret (bis welchem Neustart, welche Aenderung, wird sie rueckgaengig gemacht)? Werden Root-Credentials mitgeliefert oder sind sie separat? Ist der Zugang nach Neustart wieder aus und falls ja, ist er erneut aktivierbar? Welche Sicherungs-/Recovery-Pflichten? Gibt es AGB/Widerruf und was passiert bei Fehlfunktion?
